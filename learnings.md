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

## 2026-12-06 — Source lineages (from the Claude investigation)

- Several GitHub "datasets" are copies, not new sources. cdhaskett/GratefulDeadProject is the CMU archive: 86% of setlists are byte-identical, it covers the same dates, and it has the same "Winteriand Arena" typo. gdql's show data comes from Relisten, which is archive.org. The jasonumd "Deadbase XI" OCR is in Deadlists format and lists DeadBase X as a contributor. Test derivation before treating a source as independent.
- Shows where exactly two sources agree against the other two point to shared derivation: Deadlists and archive.org agree alone 66 times, CMU and the setlists.net-style DB 66 times, other pairs 14–34.
- CMU's "->" segue markers exist only in its 1990s files. Do not treat CMU as segue-bearing before 1990.
- archive.org tracklists include non-Grateful Dead sets and tape-flip markers inside titles ("Dru//ms"). The agtilden seed escapes "/" as "\/". The GDeadSetLists set strings use backslash line continuations that split titles mid-word.
- gdshowsdb shows marked "15 songs" and similar are placeholders for unknown setlists, not songs.
- Public GitHub repos are readable by `git clone` through the proxy even when the per-repo API is blocked. Full bare clones beat blobless clones when you need `ls-tree -l` on many repos.
- The Co-Authored-By bot signal includes dependabot; check the author name before calling a repo agent-written.
- Agreement between lineages only confirms a setlist if the lineages are independent. Test it: a pair that is identical on 96% of shared shows (JerryBase and Deadlists) against 60 to 80% for all others is a copy. deadbot's canonical CSVs are a gdshowsdb copy (`source_key` column).
- A lineage with no segue markers (deadlyarchive) or few (setlist.fm) lets segue-linked pairs through as affinity when run alone, so single-lineage validation of those two is not comparable with the others.
- Pin `PYTHONHASHSEED` before any run that uses sets; unpinned runs differ in list order only, but not bit for bit.
