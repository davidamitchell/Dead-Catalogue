---
title: "ADR-0010: Obey server signals first, back off only when they are missing"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "fetching"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. Extends [ADR-0006](0006-polite-fetching-offline-tests.md); it does not replace it.

## Context

ADR-0006 sets a fixed 1.5 second throttle, a cache, and robots.txt. It says nothing about how to read a response. Servers tell clients how fast to go through status codes and headers, and a fixed delay either ignores those signals or wastes time when they are generous. Some sources will not follow the standards cleanly, so a plan that only works with well-behaved servers is not enough.

## Decision

`src/fetch.py` follows the `remote-client-etiquette` skill (server signals first, then our floor, then jittered backoff, bounded retries, robots.txt, conditional requests). This ADR records only the project's choices:

- **Floor:** 1.5 seconds between requests to a host. No header lowers it.
- **Backoff:** 2 seconds doubling to a 60 second cap, with full jitter. A server-requested wait gets up to 10% jitter (at most 5 seconds) added on top, never subtracted.
- **Bounds:** up to 5 retries per request, a 900 second deadline per request, a shared retry budget of 10 plus 10% of requests made, and a circuit that opens for 300 seconds after 10 consecutive failures from a host.
- **Wait cap:** a requested wait above 300 seconds stops the run with an error.
- **Rate-limit headers:** both draft syntaxes and the legacy `X-RateLimit-*` names. Quota at or below 10% of the limit (or 2 when the limit is unknown) spreads the remaining requests over the reset time.
- **Cache:** successful responses only, with `ETag` and `Last-Modified` revalidation. `Cache-Control` is honoured (`no-store` is not stored, `no-cache` always revalidates); with no directive an entry is fresh for 24 hours. robots.txt is held for 24 hours.
- **User-Agent:** the client refuses to start without a contact (an email or URL) in it.
- **Challenge pages:** a 2xx Turnstile or interstitial page (or `cf-mitigated: challenge`) raises `ChallengeError` and is not cached. We stop and record it.
- **Recording signals:** `Fetcher.signals` lists the limit-related headers each host sent; spikes copy them into `docs/sources.md`.

## Consequences

### Positive

- **POS-001**: Servers that publish limits are respected exactly, including when they are stricter than 1.5 seconds.
- **POS-002**: Servers that send 429 with no header, or a malformed one, still get backed off.
- **POS-003**: Every rule is covered by offline tests using a mock transport and a fake clock.

### Negative

- **NEG-001**: The header names are a convention, not a standard in every case. A source with its own scheme needs a spike note and a small extension.
- **NEG-002**: Failing on a long `Retry-After` means a blocked run needs a human decision and a later retry.

## Alternatives Considered

### Fixed delay only

- **ALT-001**: **Description**: Keep ADR-0006's 1.5 seconds and retry on error.
- **ALT-002**: **Rejection Reason**: It ignores explicit instructions from the server.

### A retry library

- **ALT-003**: **Description**: Use tenacity or an httpx transport plugin.
- **ALT-004**: **Rejection Reason**: It adds a dependency for about 100 lines, and the header rules above are specific to this project.

## Implementation Notes

- **IMP-001**: Each source spike records which of these headers the source actually sends, and any it sends that this list misses.
- **IMP-002**: Success criterion: the offline suite in `tests/test_fetch.py` covers each rule above and each line of the skill's section 4 and 5.

## References

- **REF-001**: RFC 9110 section 10.2.3 (Retry-After); RFC 9309 (robots.txt); IETF draft RateLimit header fields.
- **REF-002**: `src/fetch.py`, `tests/test_fetch.py`.
