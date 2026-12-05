---
title: "ADR-0006: Polite fetching with offline tests"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "fetching", "testing"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted

## Context

The sources are public sites run by volunteers or small operations. Collection will make many requests and will be re-run many times while parsers are developed. Hitting the same pages repeatedly is both rude and slow, and tests that depend on live sites break when a site is down, changes, or blocks the runner.

## Decision

We will cache every response, throttle requests to one per 1.5 seconds by default, and respect robots.txt. A source whose robots.txt disallows the path we need is not fetched. Tests run offline against saved fixtures and make no network calls. Each source spike saves the fixtures its tests use.

## Consequences

### Positive

- **POS-001**: Re-running a job after the first fetch costs no requests, so development does not load the sites.
- **POS-002**: Tests are fast, repeatable, and run in CI without network access.
- **POS-003**: A robots.txt refusal is found during the spike and not after a block.

### Negative

- **NEG-001**: A full first run is slow. At 1.5 seconds per request, 1,000 requests take about 25 minutes.
- **NEG-002**: Cached and fixture data can go stale. A cache needs a way to be cleared or refreshed on purpose.
- **NEG-003**: Fixtures can drift from the live site, so a parser can pass tests and fail in production. Spikes and the May 1977 run (W-0013) are the checks.

## Alternatives Considered

### Fetch live with no cache

- **ALT-001**: **Description**: Request pages each run and test against live sites.
- **ALT-002**: **Rejection Reason**: It multiplies load on small sites and makes tests depend on external availability.

### Throttle only, ignore robots.txt

- **ALT-003**: **Description**: Rely on rate limiting alone.
- **ALT-004**: **Rejection Reason**: robots.txt states what the operator allows. Ignoring it is not an acceptable default for a project that depends on goodwill from its sources.

## Implementation Notes

- **IMP-001**: The throttle default is 1.5 seconds and is configurable per source.
- **IMP-002**: Each spike records the source's robots.txt position and saves fixtures.
- **IMP-003**: Success criterion: the full test suite passes with the network disabled.

## References

- **REF-001**: `BACKLOG.md` spikes W-0004, W-0006, W-0008, W-0009, W-0010.
- **REF-002**: [ADR-0003](0003-deterministic-extraction-no-llm.md) makes parsers deterministic, which is what lets fixtures stand in for live pages.
