# Changelog

All notable user-facing changes are documented here.

Follows [Keep a Changelog 1.0.0](https://keepachangelog.com/en/1.0.0/).
New entries go under `## [Unreleased]` at the top. On release, move them to a dated section.

---

## [Unreleased]

### Added
- Polite fetch client (W-0014): `src/fetch.py` with per-host throttle, response cache, robots.txt including `Crawl-delay`, `Retry-After` and `RateLimit` header handling, and exponential backoff as the fallback. ADR-0010.
- Source exploration (W-0015, slice 1): `src/explore.py`, `scripts/explore_sources.py` and an `explore-sources` workflow that capture status, headers and bodies from each source. `docs/sources.md` records what each source is good at.
- The fetch client stops on a human-verification page instead of caching it (W-0016).
- archive_org spike (W-0004): `scripts/spike_archive_org.sh`, a `spike-archive-org` workflow, and saved fixtures for 1977-05-08 in `tests/fixtures/archive_org/`.
- Python tooling: `pyproject.toml`, `Makefile`, devcontainer, MCP config, and CI / Copilot setup / skills-sync workflows.
- Stage 0 foundation (W-0002): SQLite schema, append-only loader with derived conflicts, deterministic CSV and JSON export, `python -m src.main load|export|check`, `make demo`, and a manual `stage0` workflow. Runs on dummy data only.
- ADR-0008 (httpx) and ADR-0009 (append-only facts, derived conflicts).
- Python 3.12 as the project runtime (ADR-0001).
- ADRs 0002 to 0006 recording the decided design: SQLite with CSV/JSON export, deterministic extraction, event key, never-overwrite conflicts table, polite fetching.
- ADR-0007 recording that no MCP servers are configured.
- Planning pass: Guiding Policy, Priority Stack, and items W-0002 to W-0013 in `BACKLOG.md`; W-0001 closed.
- Repository scaffolding: agent skills submodule, Copilot/agent instructions, backlog, progress, learnings, changelog, and ADR index.

### Changed
- Python version moved from 3.11 to 3.12 in `pyproject.toml`, `.python-version`, and the devcontainer image.
- README shortened to purpose, rules, how to run, and a link to the backlog.

### Removed
- `PyYAML` and `types-PyYAML` dependencies (unused).
- All MCP configuration: `.mcp.json`, `.github/mcp.json`, `.env.example`, the `mcp-server-*` dev dependencies, and the devcontainer Node feature (ADR-0007). This supersedes the earlier removal of only the GitHub entry.
