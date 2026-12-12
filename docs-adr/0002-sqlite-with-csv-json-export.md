---
title: "ADR-0002: SQLite storage with CSV and JSON export"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "storage"]
supersedes: ""
superseded_by: ""
---

> Update 2026-12-12: the JSON export was dropped. It duplicated the CSV files and passed the 100 MB file limit. The CSV files are the export.

## Status

Accepted. Amended by [ADR-0011](0011-state-lives-in-committed-exports.md): between runs the committed exports, not the database file, are the stored state.

## Context

Phase 1 collects Grateful Dead performance data from several sources and keeps it for a later analysis phase. The data is relational: events, recordings, sources, facts, and conflicts between sources. The collector runs on a laptop and in GitHub Actions with no hosted infrastructure. Re-running a job must give the same rows and the same exports, so the store needs unique constraints and the exports need a stable row order. The data has to be readable by people and tools that know nothing about this repo.

## Decision

We will store all collected data in a single SQLite database file and export it as CSV and JSON. The database is the source of truth. The exports are generated from it, sorted by primary key, with stable column order and formatting, so that identical data produces byte-identical files.

## Consequences

### Positive

- **POS-001**: Unique constraints and transactions enforce idempotent loading in the store itself, not in application code.
- **POS-002**: SQLite ships with Python's standard library, so it adds no dependency and needs no service.
- **POS-003**: CSV and JSON exports are readable without this repo and diff cleanly in git.

### Negative

- **NEG-001**: A binary database file does not diff in git, so changes are reviewed through the exports.
- **NEG-002**: SQLite allows one writer at a time, so parallel collection jobs must write through one process or merge afterwards.
- **NEG-003**: Exports must be deterministic. Any unordered query or unstable float formatting breaks the identical-exports rule.

## Alternatives Considered

### Flat CSV or JSON files only

- **ALT-001**: **Description**: Write each source's data straight to files with no database.
- **ALT-002**: **Rejection Reason**: Idempotence, foreign keys between events and recordings, and conflict lookups would all need hand-written code.

### Hosted database such as PostgreSQL

- **ALT-003**: **Description**: Run Postgres locally and in Actions.
- **ALT-004**: **Rejection Reason**: It adds a service to run and secure for a dataset of a few hundred thousand rows at most. Phase 1 has no concurrent readers or writers.

## Implementation Notes

- **IMP-001**: The Stage 0 item (W-0002) defines the schema and the export job.
- **IMP-002**: Exports sort by primary key and use a fixed column order.
- **IMP-003**: Success criterion: two runs on dummy data give identical rows and byte-identical exports.

## References

- **REF-001**: `BACKLOG.md` item W-0002.
- **REF-002**: [ADR-0004](0004-event-key-date-and-show-number.md) defines the event primary key.
- **REF-003**: [ADR-0005](0005-never-overwrite-conflicts-table.md) defines how conflicting values are stored.
