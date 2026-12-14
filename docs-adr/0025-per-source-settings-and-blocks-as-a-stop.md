---
title: "ADR-0025: Per-source settings, and a refusal is a stop for that host"
status: "Accepted"
date: "2026-12-12"
authors: "David Mitchell"
tags: ["architecture", "decision", "fetching"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-12. Follows a populate run in which one source answered 403 to every request and failed every remaining month.

Amended in part by [ADR-0027](0027-shows-only-recordings-removed.md) on 2026-12-14: the disabled recordings source of point 5 is removed, with its code and configuration entry.

## Context

A source that refuses us failed whole months and stopped the chain of runs. The owner asked for sources to be turned on and off and tuned individually. The `remote-client-etiquette` skill and ADR-0010 say a refusal or challenge is a stop, and no other 4xx is retried. Skipping a failing source must not turn into asking it again every month.

## Decision

1. Each entry in `config/sources.yaml` may set `enabled`, `years`, `on_error` (`fail` or `skip`) and `recheck_weeks`. Defaults keep today's behaviour.
2. In `src/fetch.py` a 401, a 403 or a verification challenge opens the circuit for that host until the cool-off ends. Further requests to the host fail at once without being sent; after the cool-off one request probes it.
3. With `on_error: skip`, a source's failure for a month is reported as a skip, the other sources still load, and a `partial` row naming the source and month is written to the run ledger. Unlike batch markers it stays after the run, so a later run can refill the month.
4. Publishing a leg starts from the remote branch and copies the leg's whole files over it, retrying the push, instead of rebasing.
5. Recording sources are out of scope for the catalogue and `archive_org` is disabled.

## Consequences

- **POS-001**: A block costs one request per cool-off, not one per month, and is visible in the ledger.
- **POS-002**: Sources can be tuned or removed by configuration.
- **NEG-001**: A single 403 on one page pauses that host for the cool-off, so other months in that window fail or skip that source and are refilled later.
- **NEG-002**: `partial` rows are not cleared when a later run fills the month; git history and the later run show the fill.

## Alternatives

- **ALT-001**: Skip silently and keep asking. Rejected: it ignores the server's refusal.
- **ALT-002**: Fail the month on any source error. Rejected: it stopped the chain for hours.

## References

- **REF-001**: [ADR-0010](0010-obey-server-signals-then-back-off.md), [ADR-0023](0023-resumable-batches.md).
