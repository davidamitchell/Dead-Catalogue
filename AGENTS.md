# Agents — Dead Catalogue

All instructions for working in this repository live in
**`.github/copilot-instructions.md`** — read it at the start of every session.
It is the single source of truth for conventions, the skill table, and the
backlog / progress / learnings / changelog / ADR mandates.

Skills live in **`.github/skills/`** (git submodule of
[davidamitchell/Skills](https://github.com/davidamitchell/Skills)). If the
directory is empty:

```bash
git submodule update --init .github/skills
```

Then open the relevant `SKILL.md` (e.g. `.github/skills/backlog-worker/SKILL.md`)
and follow it step by step.

Key files: `BACKLOG.md`, `PROGRESS.md`, `learnings.md`, `CHANGELOG.md`, `docs-adr/`.

Never commit directly to `main`.
