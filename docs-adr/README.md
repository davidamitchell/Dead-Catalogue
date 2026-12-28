# Architecture Decision Records

Format: MADR, files named `NNNN-short-title.md`. Use the `decisions` skill. Add each new ADR to the index below.

| ADR | Title | Status |
|---|---|---|
| [0001](0001-python-3-12.md) | Python 3.12 as the project runtime | Accepted |
| [0002](0002-sqlite-with-csv-json-export.md) | SQLite storage with CSV and JSON export | Accepted |
| [0003](0003-deterministic-extraction-no-llm.md) | Deterministic extraction, no LLM | Accepted |
| [0004](0004-event-key-date-and-show-number.md) | Event key is date plus show number | Accepted |
| [0005](0005-never-overwrite-conflicts-table.md) | Never overwrite; record provenance and conflicts | Accepted |
| [0006](0006-polite-fetching-offline-tests.md) | Polite fetching with offline tests | Accepted |
| [0007](0007-no-mcp-servers.md) | No MCP servers configured | Accepted |
| [0008](0008-httpx-http-client.md) | httpx as the HTTP client | Accepted |
| [0009](0009-append-only-facts-derived-conflicts.md) | Append-only facts with derived conflicts | Accepted |
| [0010](0010-obey-server-signals-then-back-off.md) | Obey server signals first, back off only when they are missing | Accepted |
| [0011](0011-state-lives-in-committed-exports.md) | Stored state is the committed exports; the database is rebuilt from them | Accepted |
| [0012](0012-typed-setlist-tables-from-source-versions.md) | Setlists are typed tables holding one version per source | Accepted |
| [0013](0013-beautifulsoup-for-html-parsing.md) | BeautifulSoup for HTML parsing | Accepted |
| [0014](0014-yaml-configuration-for-acts.md) | YAML configuration for acts, with PyYAML | Accepted |
| [0015](0015-fetch-side-dedupe-by-stored-data.md) | Fetch-side dedupe decided from stored data, with a rolling recheck | Accepted |
| [0016](0016-local-seed-then-source-by-configuration.md) | Seed from local data, then pull from the source; switch by configuration | Proposed |
| [0017](0017-universal-event-id-and-lookup-table.md) | One universal event id, with a lookup table from each source's own reference | Superseded by 0026 |
| [0018](0018-connector-per-source-common-stage.md) | Connector per source, then a common stage and upsert load | Accepted |
| [0019](0019-connector-port-and-registry.md) | Connector port owned by the core, with a configured registry | Accepted |
| [0020](0020-precedence-in-yaml-resolved-view.md) | Precedence as YAML configuration and a resolved view | Accepted |
| [0021](0021-run-log-standard-logging-json-lines.md) | Run log with standard logging and JSON lines; the ledger of ADR-0011 stays | Accepted |
| [0022](0022-on-demand-runs-and-git-as-history.md) | On-demand runs, and git is the history | Accepted |
| [0023](0023-resumable-batches.md) | Resumable batches | Accepted |
| [0024](0024-static-site-on-github-pages.md) | A static site on GitHub Pages | Accepted |
| [0025](0025-per-source-settings-and-blocks-as-a-stop.md) | Per-source settings, and a refusal is a stop for that host | Accepted |
| [0026](0026-derived-event-id-show-of-the-day.md) | An event's id is derived: its date and its show of the day | Accepted |
| [0027](0027-shows-only-recordings-removed.md) | The catalogue holds shows only; recordings are removed | Accepted |
| [0028](0028-setlist-variants-and-schema-review.md) | Setlist variants; schema review after recordings | Accepted |
| [0029](0029-pages-built-by-a-workflow.md) | The Pages site is built and deployed by a workflow | Proposed |
| [0030](0030-numpy-for-site-linear-algebra.md) | numpy for the site's linear algebra | Proposed |
| [0031](0031-durations-from-archive-track-lengths.md) | Song durations from archive.org track lengths | Proposed |
| [0032](0032-resource-pages-written-by-the-site-build.md) | Resource pages are HTML files written by the site build | Proposed |
| [0033](0033-live-label-chooses-what-the-site-shows.md) | A label on a pull request chooses what the live site shows | Proposed |
| [0034](0034-home-pages-for-groups-of-shows.md) | Home pages for shows and for groups of shows | Proposed |
| [0035](0035-a-name-with-a-page-is-a-link.md) | A name that has a page is a link to it | Proposed |
| [0036](0036-pages-are-built-complete.md) | Pages are built complete, with scripts only for what needs one | Accepted |
