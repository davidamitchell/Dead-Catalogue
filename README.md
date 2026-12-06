# Dead Catalogue

Collects historical Grateful Dead live performance data from several public sources, stores it in SQLite, and exports it as CSV and JSON. Phase 1 is storage only. Analysis comes later.

## Rules

- Extraction uses APIs and deterministic parsers. No LLM.
- Every fact records its source.
- When sources disagree, both values and both sources are kept in a conflicts table. Nothing is overwritten.
- Re-running a job gives the same rows and the same exports.
- Requests are cached, throttled (1.5 seconds by default), and respect robots.txt. Pacing follows the `remote-client-etiquette` skill and [ADR-0010](docs-adr/0010-obey-server-signals-then-back-off.md). Tests run offline on saved fixtures.
- Secrets come from environment secrets only.

## How to run

No collection code exists yet. The foundation (SQLite schema, loader, CSV and JSON export) runs on dummy data only; real sources come next (see the backlog).

Clone with the skills submodule, then use the Makefile (Python 3.12):

```bash
git clone --recurse-submodules https://github.com/davidamitchell/Dead-Catalogue.git
make dev-install
make check   # ruff lint and format check
make test    # pytest
make demo    # load dummy data twice, confirm identical rows and exports, write build/
```

Load and export by hand:

```bash
python -m src.main load tests/fixtures/dummy.json --db data/catalogue.db
python -m src.main export --db data/catalogue.db --out data/export
```

The devcontainer sets up the same environment.

## Architecture

Each source has a connector that fetches, checks, cleans and transforms its data into one normalised record shape. A common stage checks, deduplicates and stages the records from all connectors, then loads them by upsert. All source-specific detail lives with the connector. The core defines the connector port and never imports a connector; `config/sources.yaml` chooses and orders them (ADR-0019). See [`docs/architecture.md`](docs/architecture.md), [`docs/sources.md`](docs/sources.md) and [`docs/connectors/`](docs/connectors/README.md).

## Layout

`src/` code, `scripts/` helpers, `tests/` with `tests/fixtures/<source>/`, `docs/` architecture, sources and per-connector pages, `docs-adr/` decisions. `build/` and `data/` are generated and ignored.

## Plan

Work is tracked in [`BACKLOG.md`](BACKLOG.md). Agents follow [`.github/copilot-instructions.md`](.github/copilot-instructions.md). Decisions are in [`docs-adr/`](docs-adr/README.md).
