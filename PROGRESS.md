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
