---
title: "ADR-0005: Never overwrite; record provenance and conflicts"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "data-quality"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted

## Context

Several sources describe the same shows and will disagree, for example on venue or setlist order. A later analysis phase needs to know which source said what, and where they differ. If a loader keeps whichever value arrives first, or the last, the difference disappears and the result depends on load order. That is also not repeatable if sources run in a different order.

## Decision

We will record the source of every fact, and we will never overwrite a stored value with a different one. When a second source supplies a different value for the same fact, both values and both sources are written to a conflicts table. The mechanism that chooses what to load when values differ, including whether and how a canonical value is shown in exports, is a separate decision and is not made here.

## Consequences

### Positive

- **POS-001**: No source data is lost, so the analysis phase can apply any resolution rule later.
- **POS-002**: Results do not depend on the order in which sources run.
- **POS-003**: The conflicts table is a direct measure of how much sources disagree.

### Negative

- **NEG-001**: Every fact carries a source reference, which adds a column or a table and storage for each row.
- **NEG-002**: Consumers of the exports have to handle conflicts, or wait for a resolution rule that does not yet exist.
- **NEG-003**: Loading with `INSERT OR IGNORE` is ruled out where it would drop the second value silently. The replacement load rule is still to be chosen (W-0002, before W-0007).

## Alternatives Considered

### First source wins

- **ALT-001**: **Description**: Load with `INSERT OR IGNORE` so the first value stays.
- **ALT-002**: **Rejection Reason**: The winner depends on run order and the disagreement is not recorded.

### Last source wins or a ranked source order

- **ALT-003**: **Description**: Overwrite with the newest value, or prefer sources by a fixed ranking.
- **ALT-004**: **Rejection Reason**: Either way a value is discarded before there is evidence about which source is more reliable. A ranking can be applied later from the stored data.

## Implementation Notes

- **IMP-001**: Facts store a source identifier. The conflicts table stores the fact identity, both values, and both sources.
- **IMP-002**: W-0007 gate: differences land in the conflicts table and nothing is overwritten.
- **IMP-003**: Success criterion: loading the same two sources in either order gives the same facts and the same conflicts.

## References

- **REF-001**: [ADR-0004](0004-event-key-date-and-show-number.md)
- **REF-002**: [ADR-0002](0002-sqlite-with-csv-json-export.md)
- **REF-003**: `BACKLOG.md` items W-0002 and W-0007.
