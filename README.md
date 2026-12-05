# Dead Catalogue

Collects historical Grateful Dead live performance data from several public sources, stores it in SQLite, and exports it as CSV and JSON. Phase 1 is storage only. Analysis comes later.

## Rules

- Extraction uses APIs and deterministic parsers. No LLM.
- Every fact records its source.
- When sources disagree, both values and both sources are kept in a conflicts table. Nothing is overwritten.
- Re-running a job gives the same rows and the same exports.
- Requests are cached, throttled (1.5 seconds by default), and respect robots.txt. Tests run offline on saved fixtures.
- Secrets come from environment secrets only.

## How to run

No collection code exists yet. The repo is set up and planned; see the backlog.

Clone with the skills submodule, then use the Makefile (Python 3.12):

```bash
git clone --recurse-submodules https://github.com/davidamitchell/Dead-Catalogue.git
make dev-install
make check   # ruff lint and format check
make test    # pytest
```

The devcontainer sets up the same environment.

## Plan

Work is tracked in [`BACKLOG.md`](BACKLOG.md). Agents follow [`.github/copilot-instructions.md`](.github/copilot-instructions.md). Decisions are in [`docs-adr/`](docs-adr/README.md).
