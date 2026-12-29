# Copilot Instructions — Dead Catalogue

## Purpose

This repository collects historical Grateful Dead live performance data from several public sources, keeps it in SQLite, and exports it as CSV and JSON. Phase 1 is storage. Phase 2, exploration and visualization (W-0059 onward), started 2026-12-18. The Guiding Policy in `BACKLOG.md` is the authority on scope, including the phase 2 outcome and its rules.

---

## Session Start and End

Read `BACKLOG.md` first, before anything else. At the end of every task, update `BACKLOG.md`, `PROGRESS.md`, and `learnings.md`.

---

## Project Rules

- Extract with APIs and deterministic parsers (BeautifulSoup, lxml, regex). No LLM in extraction.
- Every fact records the source it came from.
- When sources disagree, never overwrite. Record both values and both sources in a conflicts table.
- Re-running a job gives the same rows and the same exports.
- Be polite to sites: cache responses, throttle (default 1.5 seconds between requests), and respect robots.txt. Tests run offline on saved fixtures.
- All outbound HTTP goes through `src/fetch.py`; source modules never call `httpx` directly. Follow the `remote-client-etiquette` skill for how to read responses and pace calls, and ADR-0010 for this project's constants. Project floor: 1.5 seconds per host. A challenge page (Turnstile or similar) is a stop, not something to get past.
- The catalogue holds shows only; recordings are out of scope (ADR-0027). Sources differ in what they describe. Each source's strengths are recorded in `docs/sources.md`; consult it before choosing where a field comes from.
- Architecture: one connector per source (fetch, check, clean, transform), then a common stage (check, deduplicate, stage) and an upsert load. Source-specific detail lives only in the connector and its page in `docs/connectors/`; core docs keep a brief summary and link. See `docs/architecture.md` and ADR-0018.
- Documentation holds no counts, sums or data values, nor anything else that depends on the data itself.
- Secrets come from environment secrets only.
- The event key does not include the venue, because sources disagree on venue. Use date plus show number.
- Do not load with `INSERT OR IGNORE` where it would let the first source win silently.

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
| `data-visualization` | Designing, building, testing or critiquing any chart or exploration view (phase 2, W-0059 onward). Produce its design record before code. |
| `remote-client-etiquette` | Any code or review touching outbound HTTP: headers, retries, rate limits, robots.txt, caching. |
| `adversarial-review` | Reviewing plans and phase-end results for hidden risks. |
| `peer-reviewer` / `research-reviewer` | Auditing a finished research item or spike write-up before marking it done. |
| `technical-writer` | Writing documentation (`README.md`, `PROGRESS.md`, `learnings.md`, ADRs). |
| `adr` / `decisions` | Recording significant decisions in `docs-adr/`. Use `adr` to write the record; `decisions` when weighing options first. |
| `feedback` | Evaluating non-code outputs before marking an item done. |

Skills compose — `backlog-worker` orchestrates `swe`, `tdd`, `code-review`, `technical-writer`, and `feedback` as needed. Reviews run in a sub-agent, not in the context that wrote the work.

---

## Skill Chains

Guidance for non-trivial work only; skip for minor config or doc edits.

| Task type | Skill chain |
|---|---|
| Research a topic before acting | `research` → findings → decide |
| Turn research into a plan | `research` → `strategy-author` → `backlog-manager` |
| Work the backlog | `backlog-manager` (refine to `ready`) → `backlog-worker` (execute to `done`) |
| Implement a feature or fix a bug | `swe` → `tdd` → `code-review` (add `remote-client-etiquette` when it makes outbound calls) |
| Review a plan or the end of a phase | `adversarial-review` in a sub-agent → revise the backlog |
| Write or improve documentation | `technical-writer` → `feedback` |
| Write an ADR | `decisions` (if options are open) → `adr` |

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

Record non-trivial decisions as ADRs in `docs-adr/NNNN-short-title.md` using the `adr` skill, and index them in `docs-adr/README.md`. Required for new dependencies, choosing between viable approaches, new persistent data formats, and changes to build/test/deploy or agent configuration.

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

## Repository Layout

- `src/`: package code, one module per concern. Source modules (one per data source) come later.
- `scripts/`: small helpers run by workflows and spikes. Logic with branches belongs in `src/` with tests.
- `tests/`: pytest. Saved responses live in `tests/fixtures/<source>/`, trimmed to what tests use.
- `docs/`: reference that is not a decision (`docs/sources.md`). Decisions go in `docs-adr/`. `docs/index.html` is the GitHub Pages site (ADR-0024). The `Pages` workflow builds the view data into `docs/data/` and the resource pages into `docs/songs/`, `docs/shows/`, `docs/months/`, `docs/seasons/`, `docs/states/` and `docs/people/` (all gitignored) with `python -m src.main site` and deploys `docs/` (ADR-0029), with a preview of every open pull request under `preview/` (ADR-0033). Links inside the site must stay relative, because a preview is served from a subfolder.
- Root holds only the mandated files (`BACKLOG.md`, `PROGRESS.md`, `learnings.md`, `CHANGELOG.md`, `README.md`, agent files) and tool config.
- `data/`: committed CSV and JSON, the stored state between runs (ADR-0011). Written only by the pipeline.
- `build/` is generated output and is gitignored. `data/` is committed.

## Language Constraints

Python 3.12+ (see `.python-version`, `pyproject.toml`, ADR-0001). Configuration in YAML. Do not introduce other languages or runtimes without an ADR.

## GitHub Actions Conventions

Never inline multi-line scripts in a workflow `run:` block beyond a short command; put logic in `scripts/` with tests in `tests/`. Workflows do not open PRs for data refreshes: the populate run commits `data/` onto the branch it was started from (ADR-0023). Any other workflow change still goes through a PR.

---

## Git Workflow

The agent never commits or pushes directly to `main`. Use a feature branch and open a pull request.

Keep one open PR at a time. Continue on its branch and update its description. Do not open a second PR unless the first is merged or the user asks for one.
