"""Polite HTTP fetcher: cache, per-host throttle, robots.txt, and response-driven pacing.

Order of authority when deciding how long to wait (ADR-0010):
1. What the server says: Retry-After on 429/503, then RateLimit headers, then robots.txt Crawl-delay.
2. Our own default interval (1.5 seconds between requests to a host).
3. Exponential backoff, only when a retryable status carries no usable header.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx

log = logging.getLogger(__name__)

DEFAULT_INTERVAL = 1.5
BACKOFF_BASE = 2.0
BACKOFF_CAP = 60.0
MAX_WAIT = 300.0
MAX_REDIRECTS = 5
WAIT_STATUSES = {429, 503}
RETRY_STATUSES = {429, 500, 502, 503, 504}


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


def _number(headers: httpx.Headers, *names: str) -> float | None:
    for name in names:
        raw = headers.get(name)
        if raw is None:
            continue
        try:
            return float(raw.split(",")[0].split(";")[0].strip())
        except ValueError:
            continue
    return None


def rate_limit_wait(headers: httpx.Headers, now: float | None = None) -> float | None:
    """Seconds to pause when RateLimit headers say the quota is spent, else None.

    Reads the IETF draft names (RateLimit-Remaining, RateLimit-Reset) and the common
    X-RateLimit-* names. A reset value above 1e9 is an epoch timestamp, otherwise it is
    seconds from now.
    """
    remaining = _number(headers, "ratelimit-remaining", "x-ratelimit-remaining")
    if remaining is None or remaining > 0:
        return None
    reset = _number(headers, "ratelimit-reset", "x-ratelimit-reset")
    if reset is None:
        return None
    if reset > 1e9:
        return max(0.0, reset - (time.time() if now is None else now))
    return reset


def backoff(attempt: int) -> float:
    return float(min(BACKOFF_CAP, BACKOFF_BASE * 2**attempt))


class Fetcher:
    def __init__(
        self,
        client: httpx.Client,
        cache_dir: Path,
        *,
        interval: float = DEFAULT_INTERVAL,
        max_retries: int = 5,
        max_wait: float = MAX_WAIT,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.client = client
        self.cache_dir = cache_dir
        self.interval = interval
        self.max_retries = max_retries
        self.max_wait = max_wait
        self._sleep = sleep
        self._clock = clock
        self._next_ok: dict[str, float] = {}
        self._robots: dict[str, RobotFileParser | None] = {}
        self._delay: dict[str, float] = {}

    # --- public ---------------------------------------------------------

    def get(self, url: str, *, check_robots: bool = True) -> Page:
        cached = self._read_cache(url)
        if cached:
            return cached
        if check_robots and not self.allowed(url):
            raise RobotsDisallowedError(url)
        page = self._request(url, check_robots)
        self._write_cache(url, page)
        return page

    def allowed(self, url: str) -> bool:
        host = _origin(url)
        if host not in self._robots:
            self._robots[host] = self._load_robots(host)
        parser = self._robots[host]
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

    def _request(self, url: str, check_robots: bool) -> Page:
        for _hop in range(MAX_REDIRECTS + 1):
            response = self._send(url)
            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("location")
                if not location:
                    raise FetchError(
                        f"redirect without Location: {url} status {response.status_code}"
                    )
                url = urljoin(url, location)
                if check_robots and not self.allowed(url):
                    raise RobotsDisallowedError(url)
                continue
            if 200 <= response.status_code < 300:
                if is_challenge(response):
                    raise ChallengeError(f"{url} returned a verification challenge, not content")
                return Page(
                    url,
                    response.status_code,
                    {k.lower(): v for k, v in response.headers.items()},
                    response.content,
                    False,
                )
            raise FetchError(f"{url} status {response.status_code}", response.status_code)
        raise FetchError(f"too many redirects: {url}")

    def _send(self, url: str) -> httpx.Response:
        host = _origin(url)
        last = "no attempt"
        for attempt in range(self.max_retries + 1):
            self._wait_turn(host)
            try:
                response = self.client.get(url, follow_redirects=False)
            except httpx.TransportError as exc:
                last = f"{type(exc).__name__}: {exc}"
                self._hold(host, backoff(attempt), "transport error")
                continue
            self._after_response(host, response)
            if response.status_code not in RETRY_STATUSES:
                return response
            last = f"status {response.status_code}"
            if attempt == self.max_retries:
                break
            asked = None
            if response.status_code in WAIT_STATUSES:
                asked = parse_retry_after(response.headers.get("retry-after"))
            if asked is None:
                asked = rate_limit_wait(response.headers)
            wait = asked if asked is not None else backoff(attempt)
            self._hold(
                host,
                wait,
                f"{response.status_code} " + ("server asked" if asked is not None else "backoff"),
            )
        raise FetchError(f"{url} gave up after {self.max_retries + 1} attempts, last {last}")

    # --- pacing ---------------------------------------------------------

    def _wait_turn(self, host: str) -> None:
        pause = self._next_ok.get(host, 0.0) - self._clock()
        if pause > 0:
            self._sleep(pause)

    def _after_response(self, host: str, response: httpx.Response) -> None:
        gap = max(self.interval, self._delay.get(host, 0.0))
        quota = rate_limit_wait(response.headers)
        if quota is not None:
            gap = max(gap, quota)
        self._set_next(host, gap)

    def _hold(self, host: str, seconds: float, why: str) -> None:
        if seconds > self.max_wait:
            raise FetchError(
                f"{host} asked for {seconds:.0f}s ({why}), above the {self.max_wait:.0f}s limit"
            )
        log.info("waiting %.1fs for %s: %s", seconds, host, why)
        self._set_next(host, max(seconds, self.interval, self._delay.get(host, 0.0)))

    def _set_next(self, host: str, gap: float) -> None:
        self._next_ok[host] = max(self._next_ok.get(host, 0.0), self._clock() + gap)

    # --- cache ----------------------------------------------------------

    def _path(self, url: str) -> Path:
        return (
            self.cache_dir
            / hashlib.sha256(url.encode()).hexdigest()[:2]
            / hashlib.sha256(url.encode()).hexdigest()
        )

    def _read_cache(self, url: str) -> Page | None:
        meta, body = self._path(url).with_suffix(".json"), self._path(url).with_suffix(".body")
        if not (meta.exists() and body.exists()):
            return None
        info = json.loads(meta.read_text(encoding="utf-8"))
        return Page(info["url"], info["status"], info["headers"], body.read_bytes(), True)

    def _write_cache(self, url: str, page: Page) -> None:
        base = self._path(url)
        base.parent.mkdir(parents=True, exist_ok=True)
        base.with_suffix(".body").write_bytes(page.body)
        meta = {"url": page.url, "status": page.status, "headers": page.headers}
        base.with_suffix(".json").write_text(
            json.dumps(meta, indent=1, sort_keys=True), encoding="utf-8"
        )


def _origin(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}"


def _allow_all() -> RobotFileParser:
    parser = RobotFileParser()
    parser.parse([])
    return parser
