---
title: "ADR-0008: httpx as the HTTP client"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "dependencies"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted

## Context

Collection fetches JSON from APIs and HTML from pages. The scaffold listed `httpx` in `pyproject.toml`, while the original plan was `requests`, and the repo should carry one client only. Tests must run offline (ADR-0006), so the client has to be replaceable with canned responses without patching internals. Sources are polite-throttled and cached, so the client is wrapped by our own fetch layer and its feature set matters little.

## Decision

We will use `httpx` as the only HTTP client. Fetch code takes an `httpx.Client` as a parameter, and tests pass one built on `httpx.MockTransport` that serves saved fixtures. `requests` is not added.

## Consequences

### Positive

- **POS-001**: `httpx.MockTransport` serves fixtures with no network and no monkeypatching.
- **POS-002**: One client means one set of timeouts, headers, and error types to learn.
- **POS-003**: It is already a declared dependency, so nothing new is installed.

### Negative

- **NEG-001**: `requests` is more widely known, so some examples and snippets need translating.
- **NEG-002**: The client is not yet used by any code. Until W-0005 lands it is a declared but unused dependency.

## Alternatives Considered

### requests

- **ALT-001**: **Description**: Use `requests` with `requests-mock` or `responses` in tests.
- **ALT-002**: **Rejection Reason**: It needs an extra test library to run offline, and it was the original plan only by habit.

### Standard library urllib

- **ALT-003**: **Description**: Use `urllib.request` and no third-party client.
- **ALT-004**: **Rejection Reason**: It has no connection reuse and no transport that can be swapped for canned responses in tests.

## Implementation Notes

- **IMP-001**: The first fetch code (W-0004 and W-0005) accepts an `httpx.Client`.
- **IMP-002**: Success criterion: no module imports `requests`, and every fetch test runs with a `MockTransport`.

## References

- **REF-001**: [ADR-0006](0006-polite-fetching-offline-tests.md)
- **REF-002**: `BACKLOG.md` item W-0002.
