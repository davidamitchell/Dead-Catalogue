---
title: "ADR-0022: On-demand runs, and git is the history"
status: "Accepted"
date: "2026-12-10"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-10 by the project owner ("I don't think we care about change history since we have git"; "No weekly, on demand only"). It amends ADR-0011 items 3, 5 and 6. The rest of ADR-0011 stands.

## Context

ADR-0011 planned a weekly scheduled run and a change history inside the data: when each fact was first seen and when a complete snapshot stopped showing it (W-0022). The committed exports are already the stored state and are deterministic, so a git diff of `data/` shows exactly what changed between any two runs. A second history inside the tables would repeat what git holds, and it needs a definition of a "complete snapshot" per source that is hard to get right.

## Decision

1. **Runs happen on demand only.** The workflow is started by hand (`workflow_dispatch`) with its inputs. There is no cron trigger and no weekly cadence. ADR-0011's weekly wording is replaced by this.
2. **Git is the history of the data.** The tables keep no first-seen or withdrawn records. A source that changes a value still adds a new fact beside the old one (ADR-0009), and a source that stops returning a fact leaves its stored facts in place; the diff between two commits of `data/` is the record of change.
3. **The run ledger stays.** One `runs` row per run (ADR-0021) ties a commit to the run that made it. It is not a history of facts.
4. **Publication is unchanged in principle.** (Superseded by ADR-0023: a run now commits `data/` onto the branch it was started from, with no pull request.) A run that passes its checks opens or updates a pull request from a fixed branch and never pushes to `main`. The branch is named for the run purpose, not for a week.

## Consequences

### Positive

- **POS-001**: W-0022 is dropped; no per-source snapshot definition to maintain.
- **POS-002**: No schedule to monitor for silent disabling after repository inactivity.
- **POS-003**: Less state in the tables, so fewer ways for exports to differ on re-run.

### Negative

- **NEG-001**: A fact a source later withdrew cannot be told from one it still shows, except by comparing commits.
- **NEG-002**: Someone has to start every run.
- **NEG-003**: Which version of a corrected setlist is current is no longer answered by history; it needs an explicit rule (W-0048).

## Alternatives Considered

- **ALT-001**: Build W-0022 as written. Rejected: git already holds the change record.
- **ALT-002**: Keep a weekly schedule alongside manual runs. Rejected by the owner.

## References

- **REF-001**: ADR-0009, ADR-0011, ADR-0021.
- **REF-002**: BACKLOG W-0022 (archived), W-0024, W-0048.
