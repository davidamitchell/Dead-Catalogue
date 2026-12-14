---
title: "ADR-0023: Resumable batches"
status: "Accepted"
date: "2026-12-10"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-10. The owner said resumability "must be robust" (W-0033). Amends ADR-0011 item 7, which made checkpointed batches conditional.

## Context

A live run can fail on one fetch, be cancelled, hit the job time limit or lose its runner. The stored state is the committed exports (ADR-0011), and a runner's database does not outlive the job. Research found the conventional pattern: one transaction per batch, a completion marker committed in that same transaction, and files published by writing a temp file beside the target and replacing it (`os.replace`). GitHub sends SIGINT, then SIGTERM about 10 seconds later, then kills the process tree, so the job must be safe to stop anywhere.

## Decision

1. **A batch is one month of one run.** It is built, then loaded together with a marker row (`runs`, status `batch`, note `YYYY-MM`, keyed by run id) in one transaction (`src/batches.py`). A batch is fully loaded with its marker or not at all.
2. **A batch that fails on a fetch, a changed source layout or invalid data is recorded and the run goes on** (amended 2026-12-13; any other exception is a bug and fails the run with its traceback). The run exits non-zero. A fetch failure is never treated as removed data and never marks a batch complete.
3. **Resume is by run id.** Re-dispatching with `resume_run` downloads that run's output, restores from it, and skips batches already marked. A new run id checks everything again, so ordinary runs are never silently skipped.
4. **Markers are removed when the run succeeds.** They exist only for resume, so committed data does not carry them.
5. **Exports are written atomically.** Each file is written to a temp file, flushed, fsynced and replaced, so a kill leaves each file whole (old or new).
6. **SIGTERM is turned into an interrupt.** The open batch rolls back, finished batches stay, the log records `interrupted`.
7. **The workflow uses a concurrency group with `cancel-in-progress: false`.** Runs queue; a half-done run is never killed by a new dispatch.

## Consequences

- **Positive**: any stop leaves a consistent state; resume costs only the unfinished batches.
- **Negative**: resume depends on the earlier run's artifact (90 days). Directory-level atomic swap is not done; the committed `data/` is only changed by a PR from a successful run (W-0024).

## Alternatives Considered

- Always re-run with the fetch cache: needs the cache to persist; rejected (ADR-0011 item 7).
- Markers kept in committed data: noise, and a same-named later run would skip work.

## References

- ADR-0011, ADR-0021, ADR-0022; sqlite.org atomic commit; GitHub workflow-cancellation docs.

## Amendment 2026-12-11: time budget and automatic continuation

The first full run was cancelled at the job's `timeout-minutes` (330, set by this project under GitHub's 360-minute hosted limit). The limit is known, so the run now stops itself: `BUDGET_MINUTES` (290) is a deadline checked before each batch; at the deadline no new batch starts, the run writes `build/populate/continue` and exits 0, and a final workflow step starts the next leg with `resume_run` set to this run. A failed batch stops the chain (exit 1), so a persistent failure does not loop. The first run's id is kept across legs (`run_id.txt`).

Follow-up the same day: the owner wanted feedback within minutes, so the budget is the `budget_minutes` input (default 10) and `timeout-minutes` is 60. A leg ends at most one batch after the budget.

Each leg also commits its exports straight onto the branch the run started from (`scripts/publish.py`), so finished months are in git, not only in an artifact. A data refresh needs no pull request and no separate branch; run from `main` and the data lands on `main`. This is the owner's decision and replaces the "workflows open PRs" rule for data refreshes only. If the branch moved during a leg, the commit is rebased onto it before the push.

## Amendment 2026-12-14: every run leaves a ledger row

The ledger row used the chain id (`RUN_ID`, the first leg's run), so it named a run that did not write the data, and a failed, interrupted or time-limited leg left no row. Now each leg writes one row with `run_id` `populate-<GITHUB_RUN_ID>`, status `ok`, `failed`, `cancelled` (interrupt or SIGTERM) or `continued` (time budget used), and a note holding the selection, the chain id when it differs, and the run's URL. The chain id still keys the resume markers. The exports are rewritten with the row before the leg's publish step, so the row is committed with the months that finished.

Limits: a lost runner or a SIGKILL leaves no row, because no code runs. A restore that fails leaves no row, so the committed files are not replaced. The log and artifact still expire after 90 days; the row keeps the URL, not the log, and logs are not committed (ADR-0021). A run whose rerun check fails after its `ok` row is written still has status `ok`.
