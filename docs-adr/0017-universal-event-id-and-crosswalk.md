---
title: "ADR-0017: One universal event id, with a crosswalk from each source's own reference"
status: "Proposed"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision", "schema"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed. If accepted it replaces the show-number rule in ADR-0004 (the rule that venue is never part of the key stays).

## Context

Sources identify and number shows differently, and the same string or number in two sources does not mean the same show. Sources also disagree on how many shows a date had, and some datasets copy another's identifiers, so agreement between them is not independent evidence. How each source does this is documented in its connector page under `docs/connectors/`. ADR-0004 keys an event by date plus a show number supplied by a source, which only means something inside that source.

The architecture ([`docs/architecture.md`](../docs/architecture.md)) keeps every source-specific detail inside its connector. The common stage therefore needs an identity that no source defines.

## Decision

1. An event has one universal id, minted by us, carrying no meaning and no dependence on any source. Once minted it is kept and never reused or changed.
2. A connector reports, for each record, its own opaque reference, the date, and any within-date discriminator it can determine (for example early or late, or its own ordinal), each stated as that connector's claim. The connector does all source-specific interpretation.
3. The common stage stores a crosswalk: `source`, `source_reference`, `event_id`, `match_rule`, `evidence`. A reference with no evidence for a match stays unmatched with the reason; it is never forced.
4. The deduplicate step matches records from different connectors using only normalised fields, in this order, each recorded as `match_rule`:
   - `shared_reference`: a connector declares that its reference is another source's reference.
   - `single_show_date`: each side reports one show on the date.
   - `multi_show_date`: matched on the same ordered setlist, else on an agreed discriminator. If neither fits, unmatched.
5. A date that only one source reports is accepted as a new event only if its connector marks it as a concert and its ordered setlist is not equal to another date's setlist. A repeated setlist on two dates is flagged for review.
6. Venue is never part of identity. Date and show number remain attributes.

## Consequences

### Positive

- **POS-001**: A source can be added or switched (ADR-0016) without touching identity or the common stage.
- **POS-002**: A wrong source reference costs one crosswalk row, not a wrong event.
- **POS-003**: Matching rules are explicit and testable on fixtures.

### Negative

- **NEG-001**: A new persistent table, and ids committed in `data/`.
- **NEG-002**: Multi-show dates that cannot be matched stay unmatched until evidence is added.
- **NEG-003**: Existing stored events need ids assigned once, by migration.

## Alternatives Considered

### Date plus show number (ADR-0004)

- **ALT-001**: **Description**: Key on date and a source-supplied number.
- **ALT-002**: **Rejection Reason**: Sources do not number alike.

### Adopt one source's existing id

- **ALT-003**: **Description**: Reuse an identifier already carried by many datasets.
- **ALT-004**: **Rejection Reason**: It makes one source authoritative and does not cover shows only other sources hold.

## Implementation Notes

- **IMP-001**: Open for the owner: whether the id is a random UUID or a stable hash, and whether the crosswalk is committed under `data/`.
- **IMP-002**: Source-against-source evidence comes from `python -m scripts.compare_sources`; findings are in `learnings.md`.

## References

- **REF-001**: [ADR-0004](0004-event-key-date-and-show-number.md), [ADR-0016](0016-local-seed-then-source-by-configuration.md).
- **REF-002**: `BACKLOG.md` W-0040, W-0043.
