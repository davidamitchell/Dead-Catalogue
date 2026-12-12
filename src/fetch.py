"""Polite HTTP fetcher: cache, per-host throttle, robots.txt, and response-driven pacing.

The rules come from the `remote-client-etiquette` skill; the project's constants and choices are
in ADR-0010. In short: server signals first, then our 1.5 second floor, then jittered backoff
only when a retryable status carries no usable signal.
"""

from __future__ import annotations

import hashlib
import json
import logging
import random
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx

from src.runlog import event

log = logging.getLogger(__name__)
# httpx logs every full URL at INFO, which would put credentials in the run log; our own
# `request` events carry a redacted URL instead.
logging.getLogger("httpx").setLevel(logging.WARNING)

DEFAULT_INTERVAL = 1.5
BACKOFF_BASE = 2.0
BACKOFF_CAP = 60.0
MAX_WAIT = 300.0
DEADLINE = 900.0
JITTER_CAP = 5.0
RETRY_BURST = 10
RETRY_RATIO = 0.1
CIRCUIT_THRESHOLD = 10
CIRCUIT_COOLOFF = 300.0
# statuses that mean the server is refusing us, not that a page is missing
BLOCK_STATUSES = frozenset({401, 403})
ROBOTS_TTL = 86400.0
ROBOTS_FAILED_TTL = 60.0
DEFAULT_TTL = 86400.0
LOW_QUOTA_FRACTION = 0.1
LOW_QUOTA_FLOOR = 2
MAX_REDIRECTS = 5
WAIT_STATUSES = {429, 503}
RETRY_STATUSES = {429, 500, 502, 503, 504}
# Query parameters that carry credentials. Some APIs accept a key only in the URL, so the fetcher
# keeps it out of logs, errors and the cache.
SECRET_PARAMS = re.compile(
    r"(?i)([?&](?:api_?key|api_sig|apikey|key|token|access_token|sk)=)[^&#]*"
)


class FetchError(Exception):
    """The request failed for a reason retrying will not fix, or retries ran out."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class RobotsDisallowedError(FetchError):
    """robots.txt does not allow this URL for our user agent."""


class ChallengeError(FetchError):
    """The site answered with a human-verification page. We stop; we do not try to pass it."""


def is_challenge(response: httpx.Response) -> bool:
    """True for a 2xx that is a bot-check page (Cloudflare Turnstile or interstitial)."""
    if response.headers.get("cf-mitigated", "").lower() == "challenge":
        return True
    if "html" not in response.headers.get("content-type", "").lower():
        return False
    head = response.text[:20000].lower()
    return any(
        marker in head
        for marker in ("cf-turnstile", "challenges.cloudflare.com", "just a moment...")
    )


@dataclass(frozen=True)
class Page:
    url: str
    status: int
    headers: dict[str, str]
    body: bytes
    from_cache: bool

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", errors="replace")


def redact_url(url: str) -> str:
    return SECRET_PARAMS.sub(r"\1REDACTED", url)


def parse_retry_after(value: str | None, now: datetime | None = None) -> float | None:
    """Return seconds to wait from a Retry-After value (delta-seconds or HTTP-date)."""
    if not value:
        return None
    value = value.strip()
    if value.isdigit():
        return float(value)
    try:
        when = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    return max(0.0, (when - (now or datetime.now(UTC))).total_seconds())


def _fields(value: str) -> dict[str, float]:
    """Read numbers from a RateLimit value in either draft syntax.

    Handles `limit=100, remaining=50, reset=60` and `"default";r=50;t=60`. A parameter that
    is not a number is skipped.
    """
    out: dict[str, float] = {}
    for key, num in re.findall(r"([A-Za-z]+)\s*=\s*(-?\d+(?:\.\d+)?)", value):
        out[key.lower()] = float(num)
    return out


def rate_state(headers: httpx.Headers) -> tuple[float | None, float | None, float | None]:
    """Return (limit, remaining, reset) from whichever rate-limit headers the server sent."""
    limit = remaining = reset = None
    combined = headers.get("ratelimit")
    if combined:
        # Structured syntax can list several policies: the tightest one (lowest remaining) governs.
        items = combined.split(",") if ";" in combined else [combined]
        for item in items:
            f = _fields(item)
            rem = f.get("remaining", f.get("r"))
            if rem is None:
                continue
            res = f.get("reset", f.get("t"))
            if (
                remaining is None
                or rem < remaining
                or (rem == remaining and (res or 0) > (reset or 0))
            ):
                limit, remaining, reset = f.get("limit", f.get("l")), rem, res
    policy = headers.get("ratelimit-policy")
    if limit is None and policy:
        limit = _fields(policy).get("q")
    for name, slot in (("limit", 0), ("remaining", 1), ("reset", 2)):
        for prefix in ("ratelimit-", "x-ratelimit-"):
            raw = headers.get(prefix + name)
            if raw is None:
                continue
            try:
                num = float(raw.split(",")[0].split(";")[0].strip())
            except ValueError:
                log.warning("malformed %s%s header: %r", prefix, name, raw)
                continue
            if slot == 0 and limit is None:
                limit = num
            elif slot == 1 and remaining is None:
                remaining = num
            elif slot == 2 and reset is None:
                reset = num
    return limit, remaining, reset


def _reset_seconds(reset: float, now: float | None) -> float:
    if reset > 1e9:
        return max(0.0, reset - (time.time() if now is None else now))
    return reset


def rate_limit_wait(headers: httpx.Headers, now: float | None = None) -> float | None:
    """Seconds to pause when the headers say the quota is spent, else None.

    A reset value above 1e9 is an epoch timestamp, otherwise it is seconds from now.
    """
    _limit, remaining, reset = rate_state(headers)
    if remaining is None or remaining > 0 or reset is None:
        return None
    return _reset_seconds(reset, now)


def rate_limit_pace(headers: httpx.Headers, now: float | None = None) -> float | None:
    """Seconds to space the next request when quota is low but not spent, else None.

    Low means at most a tenth of the limit (or two requests when the limit is unknown).
    The remaining quota is spread across the time to reset.
    """
    limit, remaining, reset = rate_state(headers)
    if remaining is None or remaining <= 0 or reset is None:
        return None
    low = max(LOW_QUOTA_FLOOR, LOW_QUOTA_FRACTION * limit) if limit else LOW_QUOTA_FLOOR
    if remaining > low:
        return None
    return _reset_seconds(reset, now) / remaining


def backoff(attempt: int, jitter: float = 1.0) -> float:
    """Capped exponential delay. `jitter` in [0, 1] scales it (full jitter); 1.0 is no reduction."""
    return float(min(BACKOFF_CAP, BACKOFF_BASE * 2**attempt)) * jitter


def freshness(cache_control: str | None, default_ttl: float) -> float | None:
    """Seconds a response may be reused without asking. None means do not store it."""
    if not cache_control:
        return default_ttl
    directives = {d.strip().lower() for d in cache_control.split(",")}
    if "no-store" in directives:
        return None
    if "no-cache" in directives:
        return 0.0
    for d in directives:
        if d.startswith("max-age="):
            try:
                return max(0.0, float(d.split("=", 1)[1].strip('"')))
            except ValueError:
                log.warning("malformed Cache-Control max-age: %r", cache_control)
    return default_ttl


class Fetcher:
    def __init__(
        self,
        client: httpx.Client,
        cache_dir: Path,
        *,
        interval: float = DEFAULT_INTERVAL,
        max_retries: int = 5,
        max_wait: float = MAX_WAIT,
        deadline: float = DEADLINE,
        default_ttl: float = DEFAULT_TTL,
        reuse_for: float = 0.0,
        circuit_threshold: int = CIRCUIT_THRESHOLD,
        circuit_cooloff: float = CIRCUIT_COOLOFF,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
        wall: Callable[[], float] = time.time,
        rng: Callable[[], float] = random.random,
    ) -> None:
        agent = client.headers.get("user-agent", "")
        if "@" not in agent and "://" not in agent:
            raise ValueError("User-Agent must name the client and a contact (email or URL)")
        self.client = client
        self.cache_dir = cache_dir
        self.interval = interval
        self.max_retries = max_retries
        self.max_wait = max_wait
        self.deadline = deadline
        self.default_ttl = default_ttl
        # a page fetched this recently is not requested again, whatever its Cache-Control
        self.reuse_for = reuse_for
        self.circuit_threshold = circuit_threshold
        self.circuit_cooloff = circuit_cooloff
        self._sleep = sleep
        self._clock = clock
        self._wall = wall
        self._rng = rng
        self._next_ok: dict[str, float] = {}
        self._robots: dict[str, tuple[float, RobotFileParser | None]] = {}
        self._delay: dict[str, float] = {}
        self._requests = 0
        self._retries = 0
        self._failures: dict[str, int] = {}
        self._open_until: dict[str, float] = {}
        self._open_why: dict[str, str] = {}
        # Limit-related headers each host has sent (ADR-0010 asks us to record them).
        self.signals: dict[str, set[str]] = {}

    # --- public ---------------------------------------------------------

    def get(self, url: str, *, check_robots: bool = True) -> Page:
        entry = self._read_cache(url)
        if entry and (
            self._wall() < entry[0]["expires_at"]
            or self._wall() - entry[0].get("fetched_at", float("-inf")) < self.reuse_for
        ):
            event(log, "cache_hit", url=redact_url(url))
            return entry[1]
        if check_robots and not self.allowed(url):
            event(log, "robots_refused", url=redact_url(url))
            raise RobotsDisallowedError(redact_url(url))
        validators: dict[str, str] = {}
        if entry:
            if etag := entry[1].headers.get("etag"):
                validators["If-None-Match"] = etag
            if modified := entry[1].headers.get("last-modified"):
                validators["If-Modified-Since"] = modified
        page = self._request(url, check_robots, validators)
        if page.status == 304:
            if not entry:
                raise FetchError(f"{redact_url(url)} answered 304 to an unconditional request", 304)
            merged = {**entry[1].headers, **page.headers}
            kept = Page(entry[1].url, entry[1].status, merged, entry[1].body, True)
            self._write_cache(url, kept)
            return kept
        self._write_cache(url, page)
        return page

    def allowed(self, url: str) -> bool:
        host = _origin(url)
        held = self._robots.get(host)
        ttl = ROBOTS_TTL if held and held[1] is not None else ROBOTS_FAILED_TTL
        if held is None or self._clock() - held[0] >= ttl:
            held = (self._clock(), self._load_robots(host))
            self._robots[host] = held
        parser = held[1]
        if parser is None:
            return False
        return parser.can_fetch(self.client.headers.get("user-agent", "*"), url)

    # --- robots ---------------------------------------------------------

    def _load_robots(self, origin: str) -> RobotFileParser | None:
        """4xx means no restrictions; unreachable (5xx) means treat as disallowed (RFC 9309)."""
        try:
            page = self._request(f"{origin}/robots.txt", check_robots=False)
        except FetchError as exc:
            if exc.status is not None and 400 <= exc.status < 500:
                return _allow_all()
            log.warning("robots.txt unavailable for %s: %s", origin, exc)
            return None
        parser = RobotFileParser()
        parser.parse(page.text.splitlines())
        agent = self.client.headers.get("user-agent", "*")
        delay = parser.crawl_delay(agent)
        if delay:
            self._delay[origin] = float(delay)
        return parser

    # --- request loop ---------------------------------------------------

    def _request(
        self, url: str, check_robots: bool, validators: dict[str, str] | None = None
    ) -> Page:
        for _hop in range(MAX_REDIRECTS + 1):
            response = self._send(url, validators or {})
            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("location")
                if not location:
                    raise FetchError(
                        f"redirect without Location: {redact_url(url)} status {response.status_code}"
                    )
                url = urljoin(url, location)
                if check_robots and not self.allowed(url):
                    event(log, "robots_refused", url=redact_url(url))
                    raise RobotsDisallowedError(redact_url(url))
                continue
            if response.status_code == 304 or 200 <= response.status_code < 300:
                if response.status_code != 304 and is_challenge(response):
                    event(log, "challenge", level=logging.WARNING, url=redact_url(url))
                    self._block(_origin(url), "verification challenge")
                    raise ChallengeError(
                        f"{redact_url(url)} returned a verification challenge, not content"
                    )
                return Page(
                    url,
                    response.status_code,
                    {k.lower(): v for k, v in response.headers.items()},
                    response.content,
                    False,
                )
            if response.status_code in BLOCK_STATUSES:
                self._block(_origin(url), f"status {response.status_code}")
            raise FetchError(
                f"{redact_url(url)} status {response.status_code}", response.status_code
            )
        raise FetchError(f"too many redirects: {redact_url(url)}")

    def _send(self, url: str, validators: dict[str, str]) -> httpx.Response:
        host = _origin(url)
        if self._open_until.get(host, 0.0) > self._clock():
            raise FetchError(f"circuit open for {host}: {self._open_why.get(host, 'cooling off')}")
        start = self._clock()
        last = "no attempt"
        for attempt in range(self.max_retries + 1):
            self._wait_turn(host)
            if self._clock() - start > self.deadline:
                raise FetchError(f"{host} request deadline of {self.deadline:.0f}s exceeded")
            self._requests += 1
            try:
                response = self.client.get(url, headers=validators, follow_redirects=False)
            except httpx.TransportError as exc:
                last = f"{type(exc).__name__}: {redact_url(str(exc))}"
                event(
                    log,
                    "request",
                    host=host,
                    url=redact_url(url),
                    status=None,
                    error=type(exc).__name__,
                )
                self._failed(host)
                if attempt == self.max_retries:
                    break
                self._hold(host, backoff(attempt, self._rng()), "transport error", start, None)
                continue
            event(log, "request", host=host, url=redact_url(url), status=response.status_code)
            self._after_response(host, response)
            if response.status_code not in RETRY_STATUSES:
                self._failures[host] = 0
                return response
            last = f"status {response.status_code}"
            self._failed(host)
            if attempt == self.max_retries:
                break
            asked = self._asked_wait(response)
            if asked is not None:
                wait = asked + self._rng() * min(JITTER_CAP, asked * 0.1)
            else:
                wait = backoff(attempt, self._rng())
            self._hold(
                host,
                wait,
                "server asked" if asked is not None else "backoff",
                start,
                response.status_code,
            )
        raise FetchError(
            f"{redact_url(url)} gave up after {self.max_retries + 1} attempts, last {last}"
        )

    def _asked_wait(self, response: httpx.Response) -> float | None:
        asked = None
        raw = response.headers.get("retry-after")
        if response.status_code in WAIT_STATUSES and raw is not None:
            asked = parse_retry_after(raw, datetime.fromtimestamp(self._wall(), UTC))
            if asked is None:
                log.warning(
                    "malformed Retry-After %r from %s; backing off",
                    raw,
                    redact_url(str(response.url)),
                )
        if asked is None:
            asked = rate_limit_wait(response.headers, self._wall())
        return asked

    def _block(self, host: str, why: str) -> None:
        """A refusal or challenge is a stop: no more requests to the host until the cool-off."""
        self._open_until[host] = self._clock() + self.circuit_cooloff
        self._open_why[host] = f"blocked ({why}), cooling off"
        log.error("blocked by %s: %s", host, why)

    def _failed(self, host: str) -> None:
        self._failures[host] = self._failures.get(host, 0) + 1
        if self._failures[host] >= self.circuit_threshold:
            self._open_until[host] = self._clock() + self.circuit_cooloff
            self._open_why[host] = "repeated failures, cooling off"
            log.error("circuit opened for %s after %d failures", host, self._failures[host])

    # --- pacing ---------------------------------------------------------

    def _wait_turn(self, host: str) -> None:
        pause = self._next_ok.get(host, 0.0) - self._clock()
        if pause > 0:
            self._sleep(pause)

    def _after_response(self, host: str, response: httpx.Response) -> None:
        for name in response.headers:
            if name.lower() in _SIGNAL_HEADERS or name.lower().startswith(
                ("ratelimit", "x-ratelimit")
            ):
                self.signals.setdefault(host, set()).add(name.lower())
        gap = max(self.interval, self._delay.get(host, 0.0))
        now = self._wall()
        for extra in (
            rate_limit_wait(response.headers, now),
            rate_limit_pace(response.headers, now),
        ):
            if extra is None:
                continue
            if extra > self.max_wait:
                # Fail loudly on the next call instead of sleeping for an hour.
                self._open_until[host] = self._clock() + extra
                self._open_why[host] = (
                    f"server asked for {extra:.0f}s, above the {self.max_wait:.0f}s limit"
                )
                return
            gap = max(gap, extra)
        self._set_next(host, gap)

    def _hold(self, host: str, seconds: float, why: str, start: float, status: int | None) -> None:
        if seconds > self.max_wait:
            raise FetchError(
                f"{host} asked for {seconds:.0f}s ({why}), above the {self.max_wait:.0f}s limit"
            )
        if self._clock() + seconds - start > self.deadline:
            raise FetchError(f"{host} request deadline of {self.deadline:.0f}s would be exceeded")
        self._retries += 1
        if self._retries > RETRY_BURST + RETRY_RATIO * self._requests:
            raise FetchError("retry budget exhausted: too many retries for the requests made")
        event(log, "throttle", host=host, wait=round(seconds, 1), why=why, status=status)
        self._set_next(host, max(seconds, self.interval, self._delay.get(host, 0.0)))

    def _set_next(self, host: str, gap: float) -> None:
        self._next_ok[host] = max(self._next_ok.get(host, 0.0), self._clock() + gap)

    # --- cache ----------------------------------------------------------

    def _path(self, url: str) -> Path:
        digest = hashlib.sha256(url.encode()).hexdigest()
        return self.cache_dir / digest[:2] / digest

    def _read_cache(self, url: str) -> tuple[dict[str, Any], Page] | None:
        base = self._path(url)
        meta, body = base.with_suffix(".json"), base.with_suffix(".body")
        if not (meta.exists() and body.exists()):
            return None
        info = json.loads(meta.read_text(encoding="utf-8"))
        info.setdefault("expires_at", 0.0)
        return info, Page(info["url"], info["status"], info["headers"], body.read_bytes(), True)

    def _write_cache(self, url: str, page: Page) -> None:
        ttl = freshness(page.headers.get("cache-control"), self.default_ttl)
        if ttl is None:
            return
        base = self._path(url)
        base.parent.mkdir(parents=True, exist_ok=True)
        base.with_suffix(".body").write_bytes(page.body)
        meta = {
            "url": redact_url(page.url),
            "status": page.status,
            "headers": page.headers,
            "fetched_at": self._wall(),
            "expires_at": self._wall() + ttl,
        }
        base.with_suffix(".json").write_text(
            json.dumps(meta, indent=1, sort_keys=True), encoding="utf-8"
        )


_SIGNAL_HEADERS = {"retry-after", "cache-control", "etag", "last-modified", "expires", "age"}


def _origin(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}"


def _allow_all() -> RobotFileParser:
    parser = RobotFileParser()
    parser.parse([])
    return parser
