---
title: "ADR-0009: Append-only facts with derived conflicts"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "loading", "data-quality"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted

## Context

ADR-0005 forbids overwriting and requires conflicts to be recorded. It left open how rows from several sources are loaded. `INSERT OR IGNORE` keyed on event and field would keep whichever source loaded first and drop the rest, so the result would depend on load order. Loads also have to be idempotent: running the same input again must change nothing.

## Decision

We will make facts append-only and derive conflicts from them. A fact's primary key is event, field, source, value, and source reference. `INSERT OR IGNORE` is then safe, because it skips only an exact duplicate and a different value always inserts a new row. After every load, in the same transaction, the conflicts table is deleted and rebuilt from the facts: any two rows for the same event and field with different values produce one conflict row, ordered so that the pair is stored one way. A source that later reports a different value for a fact adds a row and a conflict against its own earlier value. Input is validated before anything is written, so a bad record loads nothing.

## Consequences

### Positive

- **POS-001**: The final facts and conflicts do not depend on the order in which sources load. A test loads two sources in both orders and compares the tables.
- **POS-002**: Re-running a load adds nothing, and no value is ever lost.
- **POS-003**: The conflicts table is always consistent with the facts because it is rebuilt from them, not maintained by hand.

### Negative

- **NEG-001**: The facts table keeps every value ever reported, so it grows when a source's pages change. Nothing is pruned.
- **NEG-002**: A source's own change of mind shows as a conflict, so consumers need to tell source-versus-source from source-versus-itself by comparing the two source columns.
- **NEG-003**: Rebuilding conflicts on every load costs a self-join over facts. This is acceptable at the expected size and should be revisited if loads slow down.
- **NEG-004**: There is no canonical value per fact. Choosing one is left to the analysis phase.

## Alternatives Considered

### INSERT OR IGNORE on event and field

- **ALT-001**: **Description**: One row per event and field, first insert wins.
- **ALT-002**: **Rejection Reason**: The first source wins silently and the outcome depends on run order.

### Upsert, last write wins

- **ALT-003**: **Description**: Replace the stored value on conflict and note the change.
- **ALT-004**: **Rejection Reason**: It overwrites, which ADR-0005 forbids, and the winner again depends on run order.

### Write conflicts at load time

- **ALT-005**: **Description**: Compare each incoming fact with stored facts and insert conflict rows as it goes.
- **ALT-006**: **Rejection Reason**: Correct only if every load sees every earlier fact, and it is order-dependent in subtle cases. Deriving from the full table removes that class of bug.

## Implementation Notes

- **IMP-001**: Implemented in `src/db.py` (`load_dataset`, `rebuild_conflicts`).
- **IMP-002**: Tests in `tests/test_db.py` cover idempotence, both values kept, load-order independence, a source changing its value, and rejection of bad input.
- **IMP-003**: Success criterion: `python -m src.main check tests/fixtures/dummy.json` reports identical rows and exports on the second run.

## References

- **REF-001**: [ADR-0005](0005-never-overwrite-conflicts-table.md)
- **REF-002**: [ADR-0002](0002-sqlite-with-csv-json-export.md)
- **REF-003**: `BACKLOG.md` items W-0002 and W-0007.
