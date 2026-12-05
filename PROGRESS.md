# Progress

> Session logs and completion notes. Append only — never edit old entries.

---

## 2026-12-05 — Repository scaffolding

Added the `.github/skills` submodule (davidamitchell/Skills), `.github/copilot-instructions.md`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `BACKLOG.md`, `PROGRESS.md`, `learnings.md`, `CHANGELOG.md`, and `docs-adr/`, following the layout used by the Research and Companies-Performance repos so `backlog-manager` and `backlog-worker` work out of the box.

## 2026-12-05 — Python tooling

Added `pyproject.toml` (ruff, pytest, mypy), `Makefile`, `.devcontainer/`, `.mcp.json` and `.github/mcp.json`, `.env.example`, and workflows (`ci`, `copilot-setup-steps`, `sync-skills`). The skills sync opens a PR rather than pushing to `main`, unlike the Research repo.
