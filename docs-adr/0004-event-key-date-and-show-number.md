---
title: "ADR-0004: Event key is date plus show number"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "schema"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted

Amended in part by [ADR-0027](0027-shows-only-recordings-removed.md) on 2026-12-14: recordings are no longer stored, so POS-003 and NEG-002 (attaching recordings by date) no longer apply.

## Context

Every source describes the same performances, and each fact has to attach to one event. The sources disagree on venue: the same show can carry different venue names or spellings across sources. Some dates have two shows, such as the early and late shows on 1970-02-14, and these must be two events. A key that includes the venue would split one real show into several events, or merge nothing, whenever sources spell the venue differently.

## Decision

We will identify an event by its date plus a show number within that date. The show number is 1 for a single show and 1, 2, and so on for a date with several. The venue is an attribute of an event, recorded per source, and is never part of the key.

## Consequences

### Positive

- **POS-001**: Venue disagreement between sources becomes a row in the conflicts table instead of duplicate events.
- **POS-002**: Early and late shows on one date are separate events by construction.
- **POS-003**: The key can be computed from a date alone, which lets archive_org recordings attach to an event before any venue data is loaded.

### Negative

- **NEG-001**: Show numbers must be assigned consistently across sources. A source that does not label early and late shows needs a rule to map its data to a show number.
- **NEG-002**: A recording that does not say which show of the day it covers cannot be attached with certainty and needs a flagged, unresolved state.

## Alternatives Considered

### Date plus venue

- **ALT-001**: **Description**: Key an event by date and venue name.
- **ALT-002**: **Rejection Reason**: Sources disagree on venue, so one show would become several events.

### Source-specific identifiers

- **ALT-003**: **Description**: Use one source's own show ID as the key.
- **ALT-004**: **Rejection Reason**: It makes that source authoritative and the other sources need a mapping table to attach. Not every source has such an ID.

## Implementation Notes

- **IMP-001**: The Stage 0 schema (W-0002) uses a composite key of `show_date` and `show_number`.
- **IMP-002**: W-0007 must produce two events for 1970-02-14.
- **IMP-003**: Success criterion: two sources that name the venue differently load onto the same event, with the difference recorded as a conflict.

## References

- **REF-001**: [ADR-0005](0005-never-overwrite-conflicts-table.md) records how differing venue values are kept.
- **REF-002**: `BACKLOG.md` items W-0002 and W-0007.
