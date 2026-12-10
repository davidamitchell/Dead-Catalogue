---
title: "ADR-0011: Stored state is the committed exports; the database is rebuilt from them"
status: "Accepted"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision", "storage", "scheduling"]
supersedes: ""
superseded_by: ""
---

## Status

Items 3, 5 and 6 were amended by [ADR-0022](0022-on-demand-runs-and-git-as-history.md) (on-demand runs, no change history) and item 7 by [ADR-0023](0023-resumable-batches.md).


Accepted. Resolves assumption A7 and backlog item W-0019.

## Context

Gap-filling and change detection (W-0022) need last week's data. A scheduled workflow starts on an empty runner. Workflows never push to `main`; they open pull requests. A run can fail, be cancelled, or never be reviewed, and none of those may damage the stored copy.

Size estimate: about 2,300 shows, with setlists from up to four sources and a handful of recordings each. At 50 to 100 facts per show that is 100,000 to 250,000 rows. As sorted CSV that is roughly 10 to 30 MB; git stores it compressed, and a weekly change touches few rows because exports are deterministic and sorted. These are estimates and are checked in W-0026.

## Decision

1. **The committed exports are the stored state.** CSV and JSON files in `data/` on `main` hold every table, including the append-only facts and the observation history (W-0022). They are deterministic, so a diff shows exactly what changed.
2. **The SQLite file is a build product.** Each run rebuilds the database from `data/`, runs the load on top, and writes new exports. The `.db` file is never committed. A test must show that loading the exports into an empty database and exporting again gives identical files (the round trip).
3. **Publication is a pull request from one fixed branch.** A run that passes its checks pushes `data/weekly` and opens or updates the single PR from it. The workflow runs in one concurrency group, so two runs never publish at once, and it pushes only if the branch head is the one it started from (`--force-with-lease`).
4. **Unmerged work is built on, not discarded.** A run starts from `data/weekly` when that branch exists and descends from `main`, otherwise from `main`. Observations in an unmerged PR therefore survive the next run. Closing the PR without merging and deleting the branch is the deliberate way to discard them. If `main` has moved (the PR was merged, or someone changed exports), the run rebuilds from the new `main`, then applies the same load; the append-only facts make a union of observations safe and all derived tables are regenerated, never merged by text.
5. **A failed or cancelled run leaves `main` and `data/weekly` as they were.** Nothing is pushed until the run's checks pass. Logs are uploaded as an artifact in a step that runs `if: always()`; a hard runner loss can still lose them, so a missing weekly PR or run record is itself the alert (W-0023, W-0024). The checks run inside the weekly workflow, so correctness does not depend on PR CI, which GitHub may hold for approval when the PR is opened with `GITHUB_TOKEN`. The human merging reads those results.
6. **History is change-only.** A fact records when it was first seen and when a complete snapshot stopped showing it (W-0022); an unchanged week adds no rows. A run ledger (`exports/runs.csv`) gets one row per run, so the same run id on the same inputs gives identical exports. W-0022 reconciles its wording with this.
7. **The response cache is not stored in git.** It is kept in the GitHub Actions cache as a best-effort saving. If it is evicted the run revalidates only entries that still exist and otherwise fetches at the normal pace. Correctness never depends on the cache. A cold-cache full load must fit the job's time and request budget, measured in W-0026; if it does not, W-0033 (checkpointed batches) is required before the schedule is enabled.
8. **A SQLite snapshot may be attached to a GitHub release** as an optional extra. It is not an input to any run.
9. **This amends ADR-0002.** The database is no longer the source of truth between runs; the committed exports are. The schema and any derived tables are rebuilt by code on every run.

## Consequences

### Positive

- **POS-001**: The history of the data is the history of the repository. A bad data PR is corrected by a reviewed corrective PR that regenerates exports from the last good state and keeps later valid observations; a plain `git revert` would drop them.
- **POS-002**: There is no artifact or cache expiry that can lose state, because state is in git.
- **POS-003**: Review is possible: the PR diff lists the rows added or changed.

### Negative

- **NEG-001**: Exports must be a lossless image of the database. That is a requirement on W-0020 and W-0022 and is enforced by the round-trip test.
- **NEG-002**: Repository size grows with every change, and history merged into `main` cannot be shrunk without rewriting it. W-0026 measures growth with CSV, JSON, the history table and conflicts, sets a threshold, and decides the migration (for example moving exports to a separate data repository) before it is reached.
- **NEG-003**: A human has to merge the data PR for it to become stored state on `main`. Until then the pending branch carries it.
- **NEG-004**: Rebuilding the database costs time on every run. At this size it is seconds; W-0026 measures it.

## Alternatives Considered

### Commit the SQLite file

- **ALT-001**: **Description**: Keep the `.db` in git or on a data branch.
- **ALT-002**: **Rejection Reason**: A binary file gives no readable diff and adds a full copy to history on each change.

### Workflow artifact or Actions cache as the only store

- **ALT-003**: **Description**: Upload the database each run and download it the next.
- **ALT-004**: **Rejection Reason**: Artifacts expire after 90 days by default and caches are evicted, so a quiet period could lose all state.

### GitHub release asset as the store

- **ALT-005**: **Description**: Publish the database as a release asset and fetch it next run.
- **ALT-006**: **Rejection Reason**: It works, but changes are not reviewable and recovery needs manual asset handling. Kept only as the optional snapshot in decision 8.

## Implementation Notes

- **IMP-001**: W-0020 defines the export layout under `data/` and the loader that reads it back. W-0024 builds the workflow and the single-PR publication.
- **IMP-002**: Success criteria: the round-trip test passes (database to exports to database to exports, with A to B to A, withdrawal and partial-fetch cases); a dry run with a failing step leaves both branches unchanged and still uploads logs; tests cover merge-during-run and overlapping runs.
- **IMP-003**: A sub-agent challenge of the first draft changed decisions 3 to 7; see `learnings.md`.

## References

- **REF-001**: ADR-0002 (SQLite with CSV and JSON export), ADR-0009 (append-only facts), ADR-0010 (conditional requests).
- **REF-002**: `BACKLOG.md` W-0019, W-0022, W-0024, W-0026.
