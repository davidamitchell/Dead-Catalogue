# Learnings

A living document of patterns, root causes, and discoveries a future agent should know before touching related work. Append only; one dated section per session that surfaces something new. `PROGRESS.md` records what was done; this file records what was learned.

---

## 2026-12-05 — Initial setup

- Nothing learned yet beyond the scaffolding itself. The `backlog-worker` skill appends here at the end of each cycle.

## 2026-12-05 — Planning pass

- The Python 3.11 pin was copied from the sibling repos, not chosen. Version settings live in five places (`.python-version`, `requires-python`, ruff, mypy, devcontainer image) and must change together, because CI reads `.python-version`.
- The Research repo's `sync-skills` workflow pushes straight to `main`. This repo's version opens a PR instead, to respect the no-direct-commits rule.
- Two design risks are recorded in the backlog before any schema exists: the event key must exclude the venue, and `INSERT OR IGNORE` would let the first source win silently.
- When stacked PRs are unmerged, branch from the latest stacked branch and say so in the PR.

## 2026-12-05 — ADRs and MCP

- The first planning pass wrote only one ADR, reading "decisions actually made" too narrowly. Decisions stated in the brief count as made. Write the ADR when the decision is stated, and leave open only what is open.
- Config copied from a sibling repo needs a named need in this repo. The MCP set had none, so it was removed.
- A decision needs one owning item. The load rule was noted in two items and owned by neither; it now lives in W-0002 only, and W-0007 depends on it.
- The backlog format cannot express dependencies. Hold an item with unmet dependencies at `needing_refinement` and name the blockers in its notes, so `ready` always means startable.

## 2026-12-05 — Stage 0

- `INSERT OR IGNORE` is safe once the primary key includes the value and the source. It then skips only exact duplicates, and a differing value always inserts. The earlier worry applied to keys of event and field alone.
- Deriving conflicts from the facts table after each load is simpler and order-independent compared with writing them during load.
- A `workflow_dispatch` workflow cannot be run until its file is on the default branch, so manual-run gates can only close after merge.
- The cloud environment used for this work has no outbound network, so source spikes that need live requests cannot run there.

## 2026-12-06 — GitHub data source audit

- Most public Dead datasets descend from a few roots (deadlists.com, jerrybase, setlist.fm, CMU archive, GratefulStats). Agreement between copies is not independent evidence.
- A consensus spine (shows present in at least 4 of 9 datasets) is a usable proxy for truth; 1975 correctly shows only 4 shows.
- Several repos document columns that are empty (maximinus BPM, gdql rating). Check non-null rates before trusting a schema.
- `matthewepler/deadlists` carries personal e-mail addresses; never ingest the caretaker field.
- `gh search` hits rate limits quickly; space queries out.

## 2026-12-06 — Wider sweep

- Keyword search for "grateful dead" misses most data repos; `gh search code` on song-title strings and source names (jerrybase, deadlists, headyversion) finds far more. Topic and name variants add the rest.
- Three more upstream sources exist: gratefulsets.net, jerrygarcia.com, deadiverse.com. A jerrybase SQLite dump (including Garcia side projects and cancelled/placeholder flags) is public.
- Cancelled and placeholder events appear in jerrybase and deadiverse data; keep a status field.
- Recent agent-built Dead repos tend to carry per-row source ids (deadbot) but still keep a single winning value; none models disagreement.
