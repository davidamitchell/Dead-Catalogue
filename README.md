# Dead Catalogue

Place to store and analyse dead shows.

## Getting started

Clone with submodules (the agent skills live in `.github/skills`):

```bash
git clone --recurse-submodules https://github.com/davidamitchell/Dead-Catalogue.git
# or, in an existing clone:
git submodule update --init .github/skills
```

## Repository layout

| Path | Purpose |
|---|---|
| `BACKLOG.md` | Prioritised work items (`W-XXXX`), managed by the `backlog-manager` skill |
| `PROGRESS.md` | Append-only session log |
| `learnings.md` | Patterns and discoveries worth remembering |
| `CHANGELOG.md` | User-facing changes (Keep a Changelog) |
| `docs-adr/` | Architecture Decision Records |
| `.github/copilot-instructions.md` | Instructions for Copilot and other agents |
| `.github/skills/` | Shared skills (submodule of davidamitchell/Skills) |
| `AGENTS.md` / `CLAUDE.md` | Agent entry points, pointing at the instructions above |

## Working with agents

Ask an agent to "work the backlog": `backlog-manager` refines items to `ready`, then `backlog-worker` executes them. Changes go through feature branches and pull requests, never directly to `main`.
