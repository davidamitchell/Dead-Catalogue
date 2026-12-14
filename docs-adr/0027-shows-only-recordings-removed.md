---
title: "ADR-0027: The catalogue holds shows only; recordings are removed"
status: "Accepted"
date: "2026-12-14"
authors: "David Mitchell (owner, decision 2026-12-11); agent (record)"
tags: ["architecture", "decision", "schema"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-14. Records the owner's decision of 2026-12-11 that the catalogue is of shows, not recordings, and its implementation in W-0058 part 1. Supersedes in part [ADR-0004](0004-event-key-date-and-show-number.md) (recording attachment), [ADR-0012](0012-typed-setlist-tables-from-source-versions.md) (`recording_facts`), [ADR-0015](0015-fetch-side-dedupe-by-stored-data.md) (recording-driven refetch), [ADR-0019](0019-connector-port-and-registry.md) (the `recordings` kind and `new_dates`) and [ADR-0025](0025-per-source-settings-and-blocks-as-a-stop.md) (the disabled recordings source).

## Context

The catalogue stored recordings beside shows: the `recordings` and `recording_facts` tables, filled by the archive_org connector and by the archive links on jerrybase event pages, and attached to events by the matching rules in `src/matching.py`, which recorded each decision as a `recording_attachment` fact under the `catalogue` source. The owner decided on 2026-12-11 that the catalogue is of shows. The archive_org connector was switched off then, but its code, the tables and the stored rows stayed.

What stayed cost something. The recording tables and the attachment facts were a large part of the committed files. The port carried a second connector kind, a `new_dates` call every connector had to answer, and recording ids on every `ShowRef`. The "only event on the date" rule depended on which shows were loaded first. No show fact depended on a recording: before the removal every event held a fact other than an attachment, or a setlist.

## Decision

We will hold shows only.

1. The tables `recordings` and `recording_facts` are retired. Schema version 5 lists them with the retired tables of ADR-0026: `connect` drops them from an existing database, `import_all` does not read their files, and `export_all` deletes their files.
2. The archive_org connector, its configuration entry and fixtures, and the matching rules are removed. The jerrybase connector no longer reads the recordings table of an event page.
3. The connector port has one kind of connector. `Kind`, `new_dates`, `ShowRef.label`, `ShowRef.recording_ids`, `Stored.recordings` and `ReadContext.attach_dates` are removed. Connectors run in configured order, each seeing the shows of the ones before it. A stored page is skipped unless the rolling recheck makes it due.
4. The stored data is rebuilt by code: `scripts/drop_recordings.py` imports `data/`, deletes the `recording_attachment` facts, the unattached rows of the recordings source and the source rows nothing cites any more, derives again and exports. Every event, every other fact, every setlist version and every performance is kept unchanged.
5. The catalogue's curated song aliases keep the `catalogue` source id. Only the attachment facts are gone.

The deletion of attachment facts is a one-off script, not part of the import, because it removes values, not structure: the migration of ADR-0026 retires tables and columns, and a rule that drops one field's rows on every import would stay in the core for data that exists only in the history.

## Consequences

### Positive

- **POS-001**: The committed files lose the recording tables and attachment facts, which moves them away from GitHub's file limit (W-0058 part 3).
- **POS-002**: The port and the pipeline lose a kind, a call and an ordering rule; the order dependence of the "only event on the date" rule goes with it.
- **POS-003**: Older databases and exports still load; their recording tables are dropped on the way.

### Negative

- **NEG-001**: Links from a show to its recordings are no longer kept. A later wish for them means a new decision and a new source, not a switch in configuration.
- **NEG-002**: An older export still holding `recording_attachment` facts keeps them on import until `scripts/drop_recordings.py` is run on it.

## Alternatives Considered

### ALT-001: Keep the code and tables, disabled

- **Description**: Leave the connector switched off and the stored rows in place.
- **Rejection Reason**: The stored rows and the port's second kind keep costing size and complexity for data the catalogue does not hold.

### ALT-002: Drop attachment facts in the import

- **Description**: Have `import_all` skip facts whose field is `recording_attachment`.
- **Rejection Reason**: It adds a permanent value-level rule to the core for a one-off repair; the import's retirement rules are structural.

## Implementation Notes

- **IMP-001**: `src/schema.py` `RETIRED_TABLES` names `recordings` and `recording_facts`; `SCHEMA_VERSION` is 5.
- **IMP-002**: `src/detach.py` `RECORD_TABLES` and `src/show_numbers.py` `KEYED_TABLES` no longer list `recordings`.
- **IMP-003**: `tests/test_db.py` checks that a database and an export holding the recording tables load and export without them; `tests/test_data_invariants.py` checks that no retired table's file is committed and that every event holds a record.

## References

- **REF-001**: [ADR-0004](0004-event-key-date-and-show-number.md), [ADR-0012](0012-typed-setlist-tables-from-source-versions.md), [ADR-0015](0015-fetch-side-dedupe-by-stored-data.md), [ADR-0019](0019-connector-port-and-registry.md), [ADR-0025](0025-per-source-settings-and-blocks-as-a-stop.md), [ADR-0026](0026-derived-event-id-show-of-the-day.md).
- **REF-002**: [`docs/architecture.md`](../docs/architecture.md), [`docs/connectors/jerrybase.md`](../docs/connectors/jerrybase.md).
- **REF-003**: `BACKLOG.md` W-0058, W-0031.
