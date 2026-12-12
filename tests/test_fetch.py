"""Offline tests for the polite fetcher. No network: httpx.MockTransport and a fake clock.

Map from the `remote-client-etiquette` section 5 checklist to tests:
- One component for all calls: test_only_the_fetcher_uses_httpx_get
- User-Agent with a contact: test_user_agent_must_name_a_contact
- robots.txt obeyed: test_robots_*, test_crawl_delay_*, test_redirect_is_followed_and_rechecked
- Status and headers read first: the 429, ratelimit and Retry-After tests
- Server signals override defaults, floor never lowered: test_429_obeys_*, test_server_wait_gets_jitter_*,
  test_low_quota_slows_the_next_request, test_crawl_delay_raises_the_interval
- Malformed signals fall back to a conservative wait: test_malformed_retry_after_backs_off_and_logs
- Retries bounded by attempts, deadline and budget, GET only: test_gives_up_*, test_deadline_*,
  test_retry_budget_*, test_circuit_*
- Waits capped and fail loudly: test_retry_after_above_limit_raises
- Offline with an injected clock: every test uses `Clock`
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest

from src.fetch import (
    CIRCUIT_COOLOFF,
    ChallengeError,
    Fetcher,
    FetchError,
    RobotsDisallowedError,
    backoff,
    freshness,
    parse_retry_after,
    rate_limit_pace,
    rate_limit_wait,
    redact_url,
)

ROBOTS_OK = httpx.Response(404)
UA = "test-bot/1.0 (+mailto:test@example.com)"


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

    client = httpx.Client(transport=httpx.MockTransport(wrapped), headers={"user-agent": UA})
    return (
        Fetcher(
            client,
            tmp_path / "cache",
            sleep=clock.sleep,
            clock=clock.time,
            wall=clock.time,
            **{"rng": lambda: 1.0, **kw},
        ),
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
    assert any(11 <= s <= 11 + 1.2 for s in clock.sleeps)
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
    with pytest.raises(FetchError, match="blocked"):
        f.get("https://a.test/q")
    assert seen.count("/p") == 1 and "/q" not in seen


def test_cf_mitigated_header_is_a_challenge(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return httpx.Response(200, text="x", headers={"cf-mitigated": "challenge"})

    f, _, _ = make(tmp_path, handler)
    with pytest.raises(ChallengeError):
        f.get("https://a.test/p")


# --- remote-client-etiquette checklist additions (W-0018) -------------------


def _routes(**paths):
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return paths[r.url.path](r) if callable(paths[r.url.path]) else paths[r.url.path]

    return handler


def test_user_agent_must_name_a_contact(tmp_path: Path) -> None:
    client = httpx.Client(headers={"user-agent": "python-httpx"})
    with pytest.raises(ValueError, match="contact"):
        Fetcher(client, tmp_path)


def test_server_wait_gets_jitter_on_top_never_below(tmp_path: Path) -> None:
    for rng, expect in ((lambda: 0.0, 11.0), (lambda: 1.0, 12.1)):
        calls = {"n": 0}

        def handler(r: httpx.Request, calls: dict[str, int] = calls) -> httpx.Response:
            if r.url.path == "/robots.txt":
                return ROBOTS_OK
            calls["n"] += 1
            return httpx.Response(429, headers={"Retry-After": "11"}) if calls["n"] == 1 else ok()

        f, clock, _ = make(tmp_path / str(expect), handler, rng=rng)
        f.get("https://a.test/p")
        assert any(abs(s - expect) < 0.01 for s in clock.sleeps)


def test_backoff_uses_full_jitter(tmp_path: Path) -> None:
    assert backoff(2, 0.5) == 4.0
    calls = {"n": 0}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        calls["n"] += 1
        return httpx.Response(500) if calls["n"] == 1 else ok()

    f, clock, _ = make(tmp_path, handler, rng=lambda: 0.5)
    f.get("https://a.test/p")
    # 0.5 * 2s = 1s, below the 1.5s floor, so the floor applies and the wait is never shorter
    assert not any(s < 1.49 for s in clock.sleeps)


def test_malformed_retry_after_backs_off_and_logs(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    calls = {"n": 0}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        calls["n"] += 1
        return httpx.Response(429, headers={"Retry-After": "soon"}) if calls["n"] == 1 else ok()

    f, clock, _ = make(tmp_path, handler)
    with caplog.at_level("WARNING"):
        f.get("https://a.test/p")
    assert "malformed Retry-After" in caplog.text
    assert any(s >= 2.0 for s in clock.sleeps)


def test_current_draft_ratelimit_header_spent_and_low() -> None:
    spent = httpx.Headers({"RateLimit": "limit=100, remaining=0, reset=30"})
    assert rate_limit_wait(spent) == 30
    structured = httpx.Headers({"RateLimit": '"default";r=0;t=12'})
    assert rate_limit_wait(structured) == 12
    low = httpx.Headers({"RateLimit": "limit=100, remaining=5, reset=50"})
    assert rate_limit_wait(low) is None
    assert rate_limit_pace(low) == 10
    plenty = httpx.Headers({"RateLimit": "limit=100, remaining=50, reset=50"})
    assert rate_limit_pace(plenty) is None
    assert rate_limit_pace(httpx.Headers({"RateLimit-Remaining": "1", "RateLimit-Reset": "8"})) == 8


def test_low_quota_slows_the_next_request(tmp_path: Path) -> None:
    f, clock, _ = make(
        tmp_path,
        _routes(
            **{
                "/1": ok(**{"RateLimit": "limit=100, remaining=5, reset=50"}),
                "/2": ok(),
            }
        ),
    )
    f.get("https://a.test/1")
    f.get("https://a.test/2")
    assert any(abs(s - 10) < 0.01 for s in clock.sleeps)


def test_deadline_stops_a_slow_request(tmp_path: Path) -> None:
    f, _, _ = make(
        tmp_path,
        _routes(**{"/p": httpx.Response(503, headers={"Retry-After": "100"})}),
        deadline=150,
    )
    with pytest.raises(FetchError, match="deadline"):
        f.get("https://a.test/p")


def test_retry_budget_is_shared_across_requests(tmp_path: Path) -> None:
    f, _, _ = make(tmp_path, _routes(**{"/p": httpx.Response(500)}), max_retries=3)
    f._retries = 100  # the client has already retried far more than a tenth of its traffic
    with pytest.raises(FetchError, match="budget"):
        f.get("https://a.test/p")


def test_circuit_opens_after_repeated_failures_then_recovers(tmp_path: Path) -> None:
    state = {"up": False}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return ok() if state["up"] else httpx.Response(500)

    f, clock, seen = make(
        tmp_path, handler, max_retries=1, circuit_threshold=2, circuit_cooloff=100
    )
    with pytest.raises(FetchError, match="gave up"):
        f.get("https://a.test/p")
    n = seen.count("/p")
    with pytest.raises(FetchError, match="circuit open"):
        f.get("https://a.test/q")
    assert seen.count("/p") == n and "/q" not in seen
    clock.now += 101
    state["up"] = True
    assert f.get("https://a.test/q").status == 200


def test_robots_txt_is_refetched_after_24_hours(tmp_path: Path) -> None:
    f, clock, seen = make(tmp_path, _routes(**{"/1": ok(), "/2": ok()}))
    f.get("https://a.test/1")
    f.get("https://a.test/2")
    assert seen.count("/robots.txt") == 1
    clock.now += 86401
    f.allowed("https://a.test/3")
    assert seen.count("/robots.txt") == 2


def test_cache_control_rules() -> None:
    assert freshness("max-age=60", 5) == 60
    assert freshness("no-cache", 5) == 0
    assert freshness("no-store", 5) is None
    assert freshness(None, 5) == 5
    assert freshness("max-age=abc", 5) == 5


def test_stale_entry_is_revalidated_with_etag(tmp_path: Path) -> None:
    sent: list[httpx.Headers] = []

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        sent.append(r.headers)
        if r.headers.get("if-none-match") == '"v1"':
            return httpx.Response(304, headers={"ETag": '"v1"'})
        return ok("body", ETag='"v1"')

    f, clock, _ = make(tmp_path, handler, default_ttl=10)
    first = f.get("https://a.test/p")
    assert f.get("https://a.test/p").from_cache and len(sent) == 1  # fresh: no request
    clock.now += 11
    again = f.get("https://a.test/p")
    assert len(sent) == 2 and again.from_cache and again.body == first.body
    assert sent[1]["if-none-match"] == '"v1"'


def test_no_store_response_is_not_cached(tmp_path: Path) -> None:
    f, _, seen = make(tmp_path, _routes(**{"/p": ok("x", **{"Cache-Control": "no-store"})}))
    f.get("https://a.test/p")
    f.get("https://a.test/p")
    assert seen.count("/p") == 2


def test_limit_headers_seen_are_recorded(tmp_path: Path) -> None:
    f, _, _ = make(tmp_path, _routes(**{"/p": ok(**{"X-RateLimit-Limit": "9", "ETag": '"a"'})}))
    f.get("https://a.test/p")
    assert {"x-ratelimit-limit", "etag"} <= f.signals["https://a.test"]


def test_only_the_fetcher_uses_httpx_get() -> None:
    root = Path(__file__).resolve().parent.parent
    offenders = [
        str(p.relative_to(root))
        for folder in ("src", "scripts")
        for p in (root / folder).glob("*.py")
        if p.name != "fetch.py" and "httpx.get(" in p.read_text(encoding="utf-8")
    ]
    assert offenders == []


def test_huge_quota_reset_fails_loudly_instead_of_sleeping(tmp_path: Path) -> None:
    f, clock, _ = make(
        tmp_path,
        _routes(
            **{"/1": ok(**{"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "3600"}), "/2": ok()}
        ),
    )
    f.get("https://a.test/1")
    with pytest.raises(FetchError, match="above the"):
        f.get("https://a.test/2")
    assert not any(s > 300 for s in clock.sleeps)


def test_tightest_ratelimit_policy_governs() -> None:
    h = httpx.Headers({"RateLimit": '"burst";r=0;t=5, "daily";r=500;t=80000'})
    assert rate_limit_wait(h) == 5


def test_epoch_reset_uses_the_injected_clock(tmp_path: Path) -> None:
    f, clock, _ = make(
        tmp_path,
        _routes(
            **{
                "/1": ok(**{"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1000000030"}),
                "/2": ok(),
            }
        ),
    )
    clock.now = 1000000000.0
    f.get("https://a.test/1")
    f.get("https://a.test/2")
    assert any(27 < s <= 30 for s in clock.sleeps)  # 30s epoch reset minus the 1.5s robots pause


def test_failed_robots_fetch_is_retried_soon_not_after_a_day(tmp_path: Path) -> None:
    state = {"up": False}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return httpx.Response(200 if state["up"] else 503, text="")
        return ok()

    f, clock, _ = make(tmp_path, handler, max_retries=0)
    with pytest.raises(RobotsDisallowedError):
        f.get("https://a.test/p")
    state["up"] = True
    clock.now += 61
    assert f.get("https://a.test/p").status == 200


def test_reuse_window_skips_a_repeat_request_even_when_the_server_says_revalidate(
    tmp_path: Path,
) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return ok("x", **{"cache-control": "max-age=0, must-revalidate"})

    f, clock, seen = make(tmp_path, handler, reuse_for=600.0)
    f.get("https://a.test/p")
    clock.now += 599
    assert f.get("https://a.test/p").from_cache
    assert seen.count("/p") == 1
    clock.now += 2
    f.get("https://a.test/p")
    assert seen.count("/p") == 2


def test_without_a_reuse_window_max_age_zero_is_asked_again(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return ok("x", **{"cache-control": "max-age=0"})

    f, _, seen = make(tmp_path, handler)
    f.get("https://a.test/p")
    f.get("https://a.test/p")
    assert seen.count("/p") == 2


SECRET_URL = "https://api.test/2.0/?method=x&api_key=SECRETKEY&user=me"


def test_redact_url_hides_credentials_and_keeps_the_rest() -> None:
    shown = redact_url(SECRET_URL)
    assert "SECRETKEY" not in shown
    assert "method=x" in shown and "user=me" in shown
    assert redact_url("https://a.test/p?q=1") == "https://a.test/p?q=1"


def test_a_credential_in_the_url_reaches_neither_the_log_nor_the_cache(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    f, _, _ = make(tmp_path, lambda r: ROBOTS_OK if r.url.path == "/robots.txt" else ok("x"))
    with caplog.at_level("INFO"):
        f.get(SECRET_URL, check_robots=False)
        f.get(SECRET_URL, check_robots=False)  # a cache hit is logged too
    on_disk = "".join(
        p.read_text(errors="ignore") for p in (tmp_path / "cache").rglob("*") if p.is_file()
    )
    logged = caplog.text + "".join(str(getattr(r, "event_fields", "")) for r in caplog.records)
    assert "SECRETKEY" not in on_disk and "SECRETKEY" not in logged


def test_a_credential_in_the_url_is_not_in_the_error(tmp_path: Path) -> None:
    f, _, _ = make(tmp_path, lambda r: httpx.Response(403))
    with pytest.raises(FetchError) as err:
        f.get(SECRET_URL, check_robots=False)
    assert "SECRETKEY" not in str(err.value)


def test_a_403_stops_requests_to_that_host_until_the_cool_off(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        return ROBOTS_OK if r.url.path == "/robots.txt" else httpx.Response(403)

    f, clock, seen = make(tmp_path, handler)
    with pytest.raises(FetchError, match="status 403"):
        f.get("https://a.test/p")
    with pytest.raises(FetchError, match="blocked"):
        f.get("https://a.test/q")
    assert "/q" not in seen
    clock.sleep(CIRCUIT_COOLOFF + 1)
    with pytest.raises(FetchError, match="status 403"):
        f.get("https://a.test/q")
    assert seen.count("/q") == 1


def test_a_403_on_one_host_does_not_stop_another(tmp_path: Path) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        return httpx.Response(403 if r.url.host == "a.test" else 200, text="ok")

    f, _, _ = make(tmp_path, handler)
    with pytest.raises(FetchError):
        f.get("https://a.test/p")
    assert f.get("https://b.test/p").text == "ok"
