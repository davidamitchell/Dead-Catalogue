"""Offline tests for the polite fetcher. No network: httpx.MockTransport and a fake clock."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest

from src.fetch import (
    ChallengeError,
    Fetcher,
    FetchError,
    RobotsDisallowedError,
    backoff,
    parse_retry_after,
    rate_limit_wait,
)

ROBOTS_OK = httpx.Response(404)


class Clock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


def make(
    tmp_path: Path, handler, clock: Clock | None = None, **kw
) -> tuple[Fetcher, Clock, list[str]]:
    clock = clock or Clock()
    seen: list[str] = []

    def wrapped(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        return handler(request)

    client = httpx.Client(
        transport=httpx.MockTransport(wrapped), headers={"user-agent": "test-bot"}
    )
    return (
        Fetcher(client, tmp_path / "cache", sleep=clock.sleep, clock=clock.time, **kw),
        clock,
        seen,
    )


def ok(body: str = "hello", **headers: str) -> httpx.Response:
    return httpx.Response(200, text=body, headers=headers)


def test_retry_after_seconds_and_date() -> None:
    assert parse_retry_after("7") == 7
    now = datetime(2026, 1, 1, 0, 0, 0, tzinfo=UTC)
    assert parse_retry_after("Thu, 01 Jan 2026 00:00:30 GMT", now) == 30
    assert parse_retry_after("Wed, 31 Dec 2025 00:00:00 GMT", now) == 0
    assert parse_retry_after("soon") is None
    assert parse_retry_after(None) is None


def test_rate_limit_headers() -> None:
    spent = httpx.Headers({"RateLimit-Remaining": "0", "RateLimit-Reset": "12"})
    assert rate_limit_wait(spent) == 12
    assert (
        rate_limit_wait(httpx.Headers({"X-RateLimit-Remaining": "3", "X-RateLimit-Reset": "12"}))
        is None
    )
    epoch = httpx.Headers({"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1000000100"})
    assert rate_limit_wait(epoch, now=1000000000) == 100
    assert rate_limit_wait(httpx.Headers({"RateLimit-Remaining": "0"})) is None


def test_backoff_doubles_and_caps() -> None:
    assert [backoff(n) for n in range(7)] == [2, 4, 8, 16, 32, 60, 60]


def test_throttles_between_requests_to_same_host(tmp_path: Path) -> None:
    f, clock, _ = make(tmp_path, lambda r: ROBOTS_OK if r.url.path == "/robots.txt" else ok())
    f.get("https://a.test/1")
    f.get("https://a.test/2")
    assert clock.sleeps == [pytest.approx(1.5), pytest.approx(1.5)]


def test_cache_hit_makes_no_request(tmp_path: Path) -> None:
    f, _, seen = make(tmp_path, lambda r: ROBOTS_OK if r.url.path == "/robots.txt" else ok("x"))
    first = f.get("https://a.test/p")
    again = f.get("https://a.test/p")
    assert not first.from_cache and again.from_cache and again.body == b"x"
    assert seen.count("/p") == 1


def test_429_obeys_retry_after_over_backoff(tmp_path: Path) -> None:
    calls = {"n": 0}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        calls["n"] += 1
        return httpx.Response(429, headers={"Retry-After": "11"}) if calls["n"] == 1 else ok()

    f, clock, _ = make(tmp_path, handler)
    assert f.get("https://a.test/p").status == 200
    assert 11 in [pytest.approx(s) for s in clock.sleeps] or any(
        abs(s - 11) < 0.01 for s in clock.sleeps
    )
    assert 2.0 not in clock.sleeps


def test_429_without_header_falls_back_to_backoff(tmp_path: Path) -> None:
    calls = {"n": 0}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        calls["n"] += 1
        return httpx.Response(429) if calls["n"] < 3 else ok()

    f, clock, _ = make(tmp_path, handler)
    assert f.get("https://a.test/p").status == 200
    assert [round(s) for s in clock.sleeps if s >= 2] == [2, 4]


def test_ratelimit_headers_pace_the_next_request(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return ok(**{"RateLimit-Remaining": "0", "RateLimit-Reset": "20"})

    f, clock, _ = make(tmp_path, handler)
    f.get("https://a.test/1")
    f.get("https://a.test/2")
    assert any(abs(s - 20) < 0.01 for s in clock.sleeps)


def test_retry_after_above_limit_raises(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        return (
            ROBOTS_OK
            if r.url.path == "/robots.txt"
            else httpx.Response(503, headers={"Retry-After": "86400"})
        )

    f, _, _ = make(tmp_path, handler)
    with pytest.raises(FetchError, match="above the"):
        f.get("https://a.test/p")


def test_gives_up_after_max_retries(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        return ROBOTS_OK if r.url.path == "/robots.txt" else httpx.Response(500)

    f, _, seen = make(tmp_path, handler, max_retries=2)
    with pytest.raises(FetchError, match="gave up"):
        f.get("https://a.test/p")
    assert seen.count("/p") == 3


def test_other_4xx_is_not_retried(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        return ROBOTS_OK if r.url.path == "/robots.txt" else httpx.Response(404)

    f, _, seen = make(tmp_path, handler)
    with pytest.raises(FetchError) as err:
        f.get("https://a.test/p")
    assert err.value.status == 404 and seen.count("/p") == 1


def test_transport_error_is_retried(tmp_path: Path) -> None:
    calls = {"n": 0}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        calls["n"] += 1
        if calls["n"] == 1:
            raise httpx.ConnectError("boom")
        return ok()

    f, _, _ = make(tmp_path, handler)
    assert f.get("https://a.test/p").status == 200


def test_robots_disallow_blocks_without_fetching(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /private/\n")
        return ok()

    f, _, seen = make(tmp_path, handler)
    with pytest.raises(RobotsDisallowedError):
        f.get("https://a.test/private/x")
    assert "/private/x" not in seen
    assert f.get("https://a.test/public").status == 200


def test_robots_server_error_is_treated_as_disallowed(tmp_path: Path) -> None:
    f, _, _ = make(tmp_path, lambda r: httpx.Response(503), max_retries=1)
    with pytest.raises(RobotsDisallowedError):
        f.get("https://a.test/p")


def test_crawl_delay_raises_the_interval(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nCrawl-delay: 9\n")
        return ok()

    f, clock, _ = make(tmp_path, handler)
    f.get("https://a.test/1")
    f.get("https://a.test/2")
    assert any(abs(s - 9) < 0.01 for s in clock.sleeps)


def test_redirect_is_followed_and_rechecked(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /blocked\n")
        if r.url.path == "/old":
            return httpx.Response(301, headers={"Location": "/new"})
        if r.url.path == "/hop":
            return httpx.Response(301, headers={"Location": "/blocked"})
        return ok("new")

    f, _, _ = make(tmp_path, handler)
    assert f.get("https://a.test/old").text == "new"
    with pytest.raises(RobotsDisallowedError):
        f.get("https://a.test/hop")


def test_challenge_page_is_an_error_and_not_cached(tmp_path: Path) -> None:
    page = '<html><div class="cf-turnstile"></div></html>'

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return httpx.Response(200, text=page, headers={"content-type": "text/html"})

    f, _, seen = make(tmp_path, handler)
    with pytest.raises(ChallengeError):
        f.get("https://a.test/p")
    with pytest.raises(ChallengeError):
        f.get("https://a.test/p")
    assert seen.count("/p") == 2


def test_cf_mitigated_header_is_a_challenge(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return httpx.Response(200, text="x", headers={"cf-mitigated": "challenge"})

    f, _, _ = make(tmp_path, handler)
    with pytest.raises(ChallengeError):
        f.get("https://a.test/p")
