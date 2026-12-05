# Changelog

All notable user-facing changes are documented here.

Follows [Keep a Changelog 1.0.0](https://keepachangelog.com/en/1.0.0/).
New entries go under `## [Unreleased]` at the top. On release, move them to a dated section.

---

## [Unreleased]

### Added
- Python tooling: `pyproject.toml`, `Makefile`, devcontainer, MCP config, and CI / Copilot setup / skills-sync workflows.
- Python 3.12 as the project runtime (ADR-0001).
- ADRs 0002 to 0006 recording the decided design: SQLite with CSV/JSON export, deterministic extraction, event key, never-overwrite conflicts table, polite fetching.
- ADR-0007 recording that no MCP servers are configured.
- Planning pass: Guiding Policy, Priority Stack, and items W-0002 to W-0013 in `BACKLOG.md`; W-0001 closed.
- Repository scaffolding: agent skills submodule, Copilot/agent instructions, backlog, progress, learnings, changelog, and ADR index.

### Changed
- Python version moved from 3.11 to 3.12 in `pyproject.toml`, `.python-version`, and the devcontainer image.
- README shortened to purpose, rules, how to run, and a link to the backlog.

### Removed
- All MCP configuration: `.mcp.json`, `.github/mcp.json`, `.env.example`, the `mcp-server-*` dev dependencies, and the devcontainer Node feature (ADR-0007). This supersedes the earlier removal of only the GitHub entry.
