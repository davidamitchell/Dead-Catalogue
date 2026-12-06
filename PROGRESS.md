# Progress

> Session logs and completion notes. Append only — never edit old entries.

---

## 2026-12-05 — Repository scaffolding

Added the `.github/skills` submodule (davidamitchell/Skills), `.github/copilot-instructions.md`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `BACKLOG.md`, `PROGRESS.md`, `learnings.md`, `CHANGELOG.md`, and `docs-adr/`, following the layout used by the Research and Companies-Performance repos so `backlog-manager` and `backlog-worker` work out of the box.

## 2026-12-05 — Python tooling

Added `pyproject.toml` (ruff, pytest, mypy), `Makefile`, `.devcontainer/`, `.mcp.json` and `.github/mcp.json`, `.env.example`, and workflows (`ci`, `copilot-setup-steps`, `sync-skills`). The skills sync opens a PR rather than pushing to `main`, unlike the Research repo.

## 2026-12-05 — Project definition and backlog

Planning and documentation only; no pipeline code. Branched from `setup/python-tooling` because PRs #1 and #2 were not merged.

- `BACKLOG.md`: wrote the Guiding Policy and Priority Stack, closed W-0001, and seeded W-0002 to W-0013 (one per build stage, one spike per source, one verification item).
- `docs-adr/0001-python-3-12.md`: recorded the Python 3.12 decision.
- `pyproject.toml`, `.python-version`, `.devcontainer/devcontainer.json`: moved to Python 3.12. `.python-version` and the devcontainer image changed too because CI reads the first and the three must agree.
- `.mcp.json`, `.github/mcp.json`: removed the GitHub entry.
- `README.md` and `.github/copilot-instructions.md`: added the project rules and the session start and end routine.
- Checked locally on 3.12: `make check`, `make test`, `make typecheck` pass.
- Not done: workflows, devcontainer build, and MCP servers are still unverified (W-0003).

## 2026-12-05 — ADRs for decided design, drop MCP

- Wrote ADR-0002 to ADR-0007 for decisions already made in the brief: storage, no LLM, event key, never-overwrite with a conflicts table, polite fetching, and no MCP. The load rule is the only design decision still open and has no ADR.
- Removed all MCP config, the `mcp-server-*` dev dependencies, `.env.example`, and the devcontainer Node feature. Nothing in phase 1 uses them.
- W-0002 and W-0003 notes updated to match. W-0003 no longer covers MCP.

## 2026-12-05 — Backlog dependency fixes

Backlog edits only.

- The backlog format has no depends-on field and allows only five statuses, so unmet dependencies are held as `needing_refinement` with a note.
- W-0005 moved from `ready` to `needing_refinement`: waiting on W-0002 and W-0004.
- W-0002 now owns the load rule, with an acceptance line and an ADR due when it closes. W-0007 depends on W-0002 and no longer carries its own copy of the decision.
- W-0003 is blocked until PR #4 merges. #4 supersedes #1 and #2, which were closed, so the workflows reach `main` only through #4.
- Priority Stack and the design-risk note updated to match.

## 2026-12-05 — W-0002 Stage 0 foundation

Built the foundation on dummy data only. Sources, events, facts, recordings, and conflicts tables in SQLite; a validating loader; deterministic CSV and JSON export; `python -m src.main load|export|check`; `make demo`; a manual `stage0` workflow; 16 tests; `tests/fixtures/dummy.json`.

- Load rule decided and recorded as ADR-0009: facts are append-only, keyed by event, field, source, value, and source reference, and conflicts are rebuilt from facts after each load. This keeps `INSERT OR IGNORE` safe and makes the result independent of load order.
- HTTP client decided as `httpx` (ADR-0008). `PyYAML` and `types-PyYAML` dropped as unused.
- Local checks pass: `make check`, `make test`, `make typecheck`, `make demo`.
- Not done: the `stage0` workflow has not been run on GitHub. A `workflow_dispatch` workflow can only be started once the file is on `main`, so W-0002 stays `active` until PR #4 merges and the run passes.
- W-0004 (archive_org spike) not started. This environment has no network access, so the live API cannot be reached here.

## 2026-12-06 — Claude investigation: per-decade setlist statistics

One-off analysis in `Claude-investigation/`, kept apart from the Phase 1 pipeline. It answers per decade: most played song, least played songs, song-pair affinity and anti-affinity. Findings are in `Claude-investigation/reports/REPORT.md`.

- Origin sites (archive.org, setlist.fm, Relisten, Deadlists, CMU) were blocked by the environment proxy. The data came from GitHub mirrors at pinned commits, listed in the investigation README.
- Four partly independent lineages: Deadlists (gdshowsdb), CMU (gdScraper), a setlists.net-style user DB (GDeadSetLists), and archive.org tracklists (grateful-dead-db).
- Three other repos turned out to be copies or derivatives of these and were not counted as lineages: gdql (Relisten), cdhaskett (CMU copy) and the "Deadbase XI" OCR (Deadlists format).
- Not done: Tier A (official release) sources, tour-level strata, and a pinned hash seed for the Monte Carlo nulls.

## 2026-12-06 Repo discovery and dataset pull (Claude-investigation)
- Searched GitHub (repo and code search). 418 strict-relevance repos cloned and enriched (commits, authors, agent signals, data files, shared blobs). 135 code-search-only repos kept but not cloned; 704 dropped as noise.
- 35 repos, 125 files, 205 MB copied into `Claude-investigation/data/` at pinned commits with sha256 manifest (`code/pull_datasets.py`).
- Index in `reports/REPO_INDEX.md` (`code/build_repo_index.py`), ideas in `reports/IDEAS.md`. Inputs in `discovery/`.
- Not copied: 15 giant repos and ds17f/dead-metadata. LLM-authorship labels are heuristic.

## 2026-12-06 Phase 2 setlist rerun with three added lineages
- Added SF (setlist.fm), JB (JerryBase) and DA (deadlyarchive) to `Claude-investigation`, rebuilt, and reran primary, sensitivity and validation with the hash seed pinned. Change C8 is logged.
- JB is a 96% copy of DL and does not confirm it. 1970s affinity (11 survivors in Phase 1) drops to 0; most played songs are unchanged.
- Added `code/profile_gaps.py` (coverage gaps per repo) and `code/compare_phases.py`. Index now has a coverage column. Backlog item W-0014 added. No PR opened.
