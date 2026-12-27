# Dead Catalogue

Collects historical Grateful Dead live performance data from several public sources, stores it in SQLite, and exports it as CSV and JSON. Phase 1 is storage only. Analysis comes later.

## Rules

- Extraction uses APIs and deterministic parsers. No LLM.
- Every fact records its source.
- When sources disagree, both values and both sources are kept in a conflicts table. Nothing is overwritten.
- Re-running a job gives the same rows and the same exports.
- Requests are cached, throttled (1.5 seconds by default), and respect robots.txt. Pacing follows the `remote-client-etiquette` skill and [ADR-0010](docs-adr/0010-obey-server-signals-then-back-off.md). Tests run offline on saved fixtures.
- Secrets come from environment secrets only.

## Where the data is

`data/` holds the catalogue as one CSV file per table. These files are the stored state between runs (ADR-0011): the pipeline restores the database from them, loads new facts, and writes them back. Only the pipeline writes them. Git history is the record of change (ADR-0022).

## How to run

Clone with the skills submodule, then use the Makefile (Python 3.12):

```bash
git clone --recurse-submodules https://github.com/davidamitchell/Dead-Catalogue.git
make dev-install
make check   # ruff lint and format check
make test    # pytest, offline, on saved fixtures
make demo    # load dummy data twice, confirm identical rows and exports, write build/
```

The devcontainer sets up the same environment.

### Collecting data

Collection runs in GitHub Actions, started by hand from the **populate** workflow (there is no schedule). It fetches live sources through the polite client in `src/fetch.py`, so run it there rather than locally.

| Input | Meaning |
|---|---|
| `year` | One year, or a range such as `1965-1995` |
| `months` | Space-separated month numbers, or `all` |
| `budget_minutes` | How long a run works before it stops and continues in a new run |
| `resume_run` | The id of an earlier run to continue; set automatically by a run that continues itself |

A run loads one month at a time and records each finished month, so a stopped or failed run resumes where it left off. When the time budget passes, the run starts the next one itself. After each run the data files are committed onto the branch the run was started from, with no pull request ([ADR-0023](docs-adr/0023-resumable-batches.md)). If a month fails, the chain stops and the log says why; start a new run with the `resume_run` of the last one.

Each run writes a JSON-lines log (ADR-0021) and uploads it with the data as an artifact. To read a finished run's log without the request noise:

```bash
gh run view <id> --log | grep -v '"event": "\(request\|cache_hit\|throttle\)"'
```

### Checks you can run on the committed data

```bash
PYTHONPATH=. python scripts/coverage.py   # coverage against published totals, as JSON
python -m src.main check tests/fixtures/dummy.json --out build   # idempotency on dummy data
```

## Site

The site at <https://davidamitchell.github.io/Dead-Catalogue/> explores the stored data, built for a phone first. `python -m src.main site` writes one JSON file per view into `docs/data/` and home pages for every song, show, musician, state or province, month and season into folders beside it (all generated, not committed; [ADR-0034](docs-adr/0034-home-pages-for-groups-of-shows.md)); the pages in `docs/` draw them with plain scripts. The `Pages` workflow runs the CI checks, then builds and deploys `docs/` ([ADR-0029](docs-adr/0029-pages-built-by-a-workflow.md)). Settings for the views live in `config/explore.yaml`.

The site shows `main`. To show a development branch instead, add the label `live` to its open pull request; remove the label to go back. While the label is on, each push to that branch updates the site and merges to `main` do not. Merging or closing the pull request also goes back to `main`. A switch or a push can take up to about an hour longer while the pull request has merge conflicts, or when the branch's latest commit is a data commit marked `[skip ci]`. A `[skip ci]` commit on `main` waits for the next publish. [This list](https://github.com/davidamitchell/Dead-Catalogue/pulls?q=is%3Apr+is%3Aopen+label%3Alive) shows the pull request that is switched on, and [this file](https://davidamitchell.github.io/Dead-Catalogue/data/published.txt) says what the site shows now ([ADR-0033](docs-adr/0033-live-label-chooses-what-the-site-shows.md)).

Views: Year in review, Across the years, One show, Runs, Set two, Oddities, Repertoire, Turnover, Song walker, Suites, Affinity, Slots, Show map, Lineup, Song length, Weekdays, Setlist search and Measures, plus a landing page and a page per member for songs, shows, people, states and provinces, months and seasons. What the pages of the site's menu are for and what each shows first is in [`docs/page-register.md`](docs/page-register.md).

## Architecture

Each source has a connector that fetches, checks, cleans and transforms its data into one normalised record shape. A common stage checks, deduplicates and stages the records from all connectors, then loads them by upsert. All source-specific detail lives with the connector. The core defines the connector port and never imports a connector; `config/sources.yaml` chooses and orders them (ADR-0019). See [`docs/architecture.md`](docs/architecture.md), [`docs/sources.md`](docs/sources.md) and [`docs/connectors/`](docs/connectors/README.md).

## Layout

`src/` code, `scripts/` helpers run by workflows, `tests/` with `tests/fixtures/<source>/`, `config/` YAML for sources, acts, precedence, songs and places, `docs/` architecture, sources, per-connector pages and the site page, `docs-adr/` decisions. `data/` is committed. `build/` is generated and ignored.

## Plan

Work is tracked in [`BACKLOG.md`](BACKLOG.md). Agents follow [`.github/copilot-instructions.md`](.github/copilot-instructions.md). Decisions are in [`docs-adr/`](docs-adr/README.md).
