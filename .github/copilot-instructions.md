# Copilot Instructions — Dead Catalogue

## Purpose

This repository stores and analyses dead shows. It is a data and analysis repo: collect, structure, and interpret the material, and record what was learned along the way.

---

## Skills

Skills are sub-agent definitions in `.github/skills/` (git submodule of [davidamitchell/Skills](https://github.com/davidamitchell/Skills)). If the directory is empty, run:

```bash
git submodule update --init .github/skills
```

Load the relevant skill at the start of any task that matches its description — do not synthesise a substitute.

| Skill | When to use |
|---|---|
| `backlog-manager` | Reading, adding, refining, starting, completing, and archiving items in `BACKLOG.md`. Use before `backlog-worker`. |
| `backlog-worker` | Executing ready backlog items — selects, decomposes, acts, reviews, marks done. Use when asked to "work the backlog". |
| `strategy-author` | Producing strategy (Diagnosis, Guiding Policy, Coherent Actions). Use when the guiding policy or priority stack needs revision. |
| `research` | Investigating unknowns before acting. |
| `swe` | Implementing features and making design decisions. |
| `tdd` | Writing tests before or alongside implementation. |
| `code-review` | Reviewing completed code. Apply at the end of every `backlog-worker` cycle. |
| `technical-writer` | Writing documentation (`README.md`, `PROGRESS.md`, `learnings.md`, ADRs). |
| `adr` / `decisions` | Recording significant decisions in `docs-adr/`. |
| `feedback` | Evaluating non-code outputs before marking an item done. |

Skills compose — `backlog-worker` orchestrates `swe`, `tdd`, `code-review`, `technical-writer`, and `feedback` as needed.

---

## Skill Chains

Guidance for non-trivial work only; skip for minor config or doc edits.

| Task type | Skill chain |
|---|---|
| Research a topic before acting | `research` → findings → decide |
| Turn research into a plan | `research` → `strategy-author` → `backlog-manager` |
| Work the backlog | `backlog-manager` (refine to `ready`) → `backlog-worker` (execute to `done`) |
| Implement a feature or fix a bug | `swe` → `tdd` → `code-review` |
| Write or improve documentation | `technical-writer` → `feedback` |
| Write an ADR | `decisions` |

---

## Backlog Mandate

The backlog is `BACKLOG.md` at the repo root. Read it at the start of every session. Items are `W-XXXX` with `status: needing_refinement | ready | active | done | archived`. Use `backlog-manager` to change it and `backlog-worker` to execute it. IDs are sequential and never reused; items are never deleted.

## PROGRESS.md Mandate

Append a dated entry after every meaningful session or PR. Append only — never edit old entries. Format: `## YYYY-MM-DD — <summary>`, then what changed and why.

## learnings.md Mandate

Records patterns, root causes, and discoveries a future agent should know before touching related work. Read it at the start of each session; append a dated section when something new is learned. `PROGRESS.md` records what was done; `learnings.md` records what was learned.

## CHANGELOG.md Mandate

Record every user-facing change to data schema, pipeline, or outputs under `## [Unreleased]` ([Keep a Changelog 1.0.0](https://keepachangelog.com/en/1.0.0/)).

## ADR Mandate

Record non-trivial decisions as ADRs in `docs-adr/NNNN-short-title.md` using the `decisions` skill, and index them in `docs-adr/README.md`. Required for new dependencies, choosing between viable approaches, new persistent data formats, and changes to build/test/deploy or agent configuration.

---

## Slice Completion Checklist

Before marking any backlog item `done`:

- [ ] Work is committed on a feature branch (never directly on `main`)
- [ ] `make check` passes (ruff lint + format)
- [ ] `make test` passes
- [ ] `PROGRESS.md` updated (append-only)
- [ ] `learnings.md` updated if anything was learned
- [ ] `CHANGELOG.md` updated if user-facing change
- [ ] Required ADRs written and indexed
- [ ] `README.md` updated if user-facing behaviour changed

---

## Language Constraints

Python 3.11+ (see `.python-version`, `pyproject.toml`). Configuration in YAML. Do not introduce other languages or runtimes without an ADR.

## GitHub Actions Conventions

Never inline multi-line scripts in a workflow `run:` block beyond a short command; put logic in `scripts/` with tests in `tests/`. Workflows never push to `main`; they open PRs.

---

## Git Workflow

Never commit or push directly to `main`. Use a feature branch and open a pull request.
