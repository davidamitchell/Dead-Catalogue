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

The fetcher in `src/fetch.py` reads every response, status and headers first, and decides the wait in this order:

1. **The server's instruction.** On 429 and 503, `Retry-After` as delta-seconds or an HTTP-date (RFC 9110). When a response reports a spent quota (`RateLimit-Remaining` or `X-RateLimit-Remaining` at 0), wait for `RateLimit-Reset` or `X-RateLimit-Reset`, read as seconds or, above 1e9, as an epoch time. A robots.txt `Crawl-delay` raises that host's interval.
2. **Our default interval**, 1.5 seconds between requests to a host, never lowered by a header.
3. **Exponential backoff**, 2 seconds doubling to a 60 second cap, only for a retryable status (429, 500, 502, 503, 504) or a transport error that carries no usable header.

Further rules:
- Other 4xx responses are not retried. A 4xx robots.txt means no restrictions; a robots.txt that cannot be fetched (5xx) means the host is treated as disallowed (RFC 9309).
- Redirects are followed by hand, up to 5 hops, and robots.txt is checked again on each hop.
- A requested wait above 300 seconds stops the run with an error instead of holding a CI job open.
- A 2xx response that is a human-verification page (Cloudflare Turnstile or interstitial, or `cf-mitigated: challenge`) is an error and is not cached. We stop and record it; we do not try to pass the check.
- Only successful responses are cached. The cache keeps the body, status and headers.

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
- **IMP-002**: Success criterion: the offline suite covers Retry-After (seconds and date), RateLimit headers, header-less 429, over-limit waits, transport errors, robots.txt cases and redirects.

## References

- **REF-001**: RFC 9110 section 10.2.3 (Retry-After); RFC 9309 (robots.txt); IETF draft RateLimit header fields.
- **REF-002**: `src/fetch.py`, `tests/test_fetch.py`.
