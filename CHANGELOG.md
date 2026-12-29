# Changelog

All notable user-facing changes are documented here.

Follows [Keep a Changelog 1.0.0](https://keepachangelog.com/en/1.0.0/).
New entries go under `## [Unreleased]` at the top. On release, move them to a dated section.

---

## [Unreleased]

- Every song, show date, musician, state, month, season, year and weekday named on the site is a link to its page, and a figure, chart or column headed by a glossary measure links to its entry. The site build stops when a page it writes leaves one as plain text (ADR-0035, W-0154). A song, show, run or weekday picked on a view has its own address, so it can be shared.
- Moving to the show or year before or after reads "Previous show" and "Next show" with the date it goes to, the same way and in the same place, under the heading, on every page (W-0155, W-0176).
- Home pages for every show, musician, state or province, month and season (`docs/shows/`, `docs/people/`, `docs/states/`, `docs/months/`, `docs/seasons/`), each with a landing page and linked to one another and to the song pages. Song pages now link to the show pages. `python -m src.main site --pages` names the folder that holds them all (it was the songs folder).
- Previews: while a pull request is open, the site has a Preview page listing it, with its own copy of the site under `preview/pr-<number>/`; both go when it closes (ADR-0033, W-0153).
- Set two (`docs/settwo.html`, `docs/data/settwo.json`): by decade, the commonest second-set openers, songs into Drums and Space, songs out of them, and closers.
- Song length (`docs/lengths.html`, `docs/data/lengths.json`): per song, the median and 10th to 90th percentile length per year, or every timed performance as a beeswarm, from archive.org track lengths (`python -m src.main durations`, ADR-0031, W-0090).
- Lineup (`docs/lineup.html`, `docs/data/lineup.json`): each musician's stints, lineup changes dated at the exact show (Turnover and Show map now use them), the songs that arrived and left in each keyboard chair, and Bruce Hornsby's shows against the other shows of the same months.
- Runs (`docs/runs.html`, `docs/data/runs.json`): multi-night runs at one venue, with the songs repeated within each run against what the shows around it would give by chance, by decade and run by run.
- One show (`docs/show.html`, `docs/data/shows.json`): any show as an arc diagram, with arcs for segues and for songs that came back later; step show by show or pick a date. Year in review links its two picks there.
- Across the years (`docs/across.html`): every week of 1965 to 1995 as a grid, all shows or released only; the 12 most played songs as small multiples; songs per show by year; and officially released shows by year.
- Year in review (`docs/years.html`, `docs/data/years.json`): any year's shows, songs, debuts and typical show length against the year before, a calendar of the year, top songs, shows by month, most visited venues, debuts, last plays, and the oddest and most typical show. The site's menu scrolls sideways on a phone.
- Review fixes: Slots leaves out Drums and Space and skips soundchecks; returns count songs played again after only Drums or Space; tapping the river and the affinity matrix on a phone shows the name; Oddities' era rank needs enough nearby shows; the show map keeps its proportions.
- `python -m src.main site` builds the data files the Pages site reads into `docs/data/` (gitignored). A `Pages` workflow builds them and deploys `docs/` on every push to `main` (ADR-0029). First view: Oddities (`docs/oddities.html`), each show scored by how unexpected its songs were against the months before it. Settings in `config/explore.yaml`.
- Repertoire view (`docs/repertoire.html`, `docs/data/repertoire.json`): every song by year, coloured by the share of the year's shows that played it, sortable by first play, shows played or most unlikely gap (the chance of a gap that long if the song's plays fell at random), or rarest first.
- Show map and eras (`docs/showmap.html`, `docs/data/showmap.json`): every show with a full setlist placed by setlist similarity (classical scaling of Jaccard distance), coloured by year; and the eras where the song mix shifted (PELT on monthly song shares) against lineup changes. Adds numpy (ADR-0030).
- Affinity (`docs/affinity.html`, `docs/data/affinity.json`): the 100 most played songs of a window (all years or a decade) as a clustered matrix coloured by how far each pair's shows together sit from chance, with an option to leave out pairs that segue, and the most together and most apart pairs.
- Turnover (`docs/turnover.html`, `docs/data/turnover.json`): songs played, effective number of songs and change from the year before, by year; the 40 most played songs as a river with lineup changes marked; how long songs stayed in rotation (Kaplan-Meier); and the gaps between plays.
- Song walker adds the likeliest chain from one song to another, and the most typical show of each year (its song-to-song steps likeliest given the year's other shows).
- Oddities ranks each show against the full shows within 12 months either side of it ("For its time"), so the fast-changing early years no longer fill the top of the list; the raw score stays as "Bits above expected".
- Slots (`docs/slots.html`, `docs/data/slots.json`): where in the show each song was played (show opener, set opener, mid-set, set closer, encore) by year, where in the show it sat, and the commonest songs in each slot.
- Suites and returns (`docs/suites.html`, `docs/data/suites.json`): runs of 3 or more songs played back to back in the same order in 5 or more shows, longest runs only, with which links were segues; and songs the band came back to later in the same show, with the songs played between.
- Song walker (`docs/walker.html`, `docs/data/transitions.json`): what precedes and follows a song within a set against a null kept within decade and kind of set, and what it never leads into.
- Setlist variants (ADR-0028, schema v6): `data/` gains `setlist_variants.csv`, `variant_songs.csv` and `variant_sources.csv`, derived from each source's setlist. A show has one variant per distinct list of songs in order; set labels and segues do not make a variant.
- `scripts/publish.py` refuses to publish a file over 50 MiB, and CI checks the committed files against the same limit.
- The catalogue holds shows only (ADR-0027, schema v5). `data/recordings.csv`, `data/recording_facts.csv`, the archive.org connector, the recording matching rules and the recording-attachment facts are removed; older databases and files load without them.
- An event is identified by its date and its show of the day, 1..n in the order played (ADR-0026, supersedes ADR-0017). jerrybase derives the number; schema v4 drops `events.event_id` and `event_lookup`, and older files are still read. Stored numbers were renumbered (`scripts/number_shows_in_order.py`).
- 185 events that no source with show numbers recorded are gone from `data/`: 184 sat beside the real show of their date and are folded into it, so deadlyarchive and gdshowsdb records on those dates stay attached; one held no record at all. `data/events.csv` has 2,362 events.
- Every populate leg records a ledger row `populate-<GITHUB_RUN_ID>` with status ok, failed, cancelled or continued and its run URL.
- `scripts/publish.py` copies only finished `*.csv` files, so a leg killed mid-write cannot commit a `.tmp` file.
- `src/db.py` is split into `schema`, `validate`, `load` and `derive`; load and import derive tables through one step, and queries and coverage pick a show's setlist through one rule. Output is unchanged.

- The core no longer names any source. jerrybase's act selection (band, act type) and category filter moved from `config/acts.yaml` to its `options` in `config/sources.yaml`; connectors receive their own options and the catalogue act names, not the core configuration. Song ids come from each source's `song_identity`, passed in by the entry points. The committed `data/` is byte-identical.
- An unknown `act_id` in a source's options is a configuration error.

- `data/` no longer holds deadlyarchive or gdshowsdb facts, setlists or performances on dates with several shows; those dates are in `unattached` with the connector's reason, and conflicts and song aliases are derived again (`scripts/detach_multi_show_dates.py`).
- Each connector checks that its input still has the structure the source delivers. A changed page or file raises `LayoutError` and loads nothing for that source's month, instead of recording every date as missing and reporting success. `on_error` and the batch runner treat it like a fetch failure.
- A programming error in a batch now fails the run with its traceback logged. Only fetch, layout and dataset errors are recorded as batch failures and let the run continue.
- Populate orchestration moved from `scripts/populate.py` into `src/populate_run.py`, `src/runplan.py` and `src/verify.py`; one idempotence check serves `src.main check` and the populate run. CLI and environment variables are unchanged.

- `data/catalogue.json` is no longer written. It duplicated the CSV files and passed GitHub's 100 MB limit, which got a push rejected. The CSV files hold every table.
- jerrybase and deadlists leave out a setlist entry that has no song name instead of failing the whole month.
- A 401, a 403 or a verification challenge now stops requests to that host until the cool-off ends (ADR-0025). A source skipped by `on_error: skip` adds a `partial` row to `runs.csv` naming the source and month.
- `scripts/publish.py` copies the leg's files over the current remote branch and retries the push, instead of rebasing.
- `config/sources.yaml` gains per-source settings: `enabled`, `years`, `on_error` (`fail` or `skip`) and `recheck_weeks`. jerrybase is set to `on_error: skip`, so a block on it no longer stops a populate chain.
- The populate workflow's publish step runs only for a manual (`workflow_dispatch`) run, not for pull-request test runs.

- Documentation brought up to date: README (how to run a populate, where data lands, the site), architecture (runs and publishing), quality plan, sources (Last.fm candidate), ADR-0022 status note, and the repository instructions.

### Added
- CI tests the committed data against its rules (`tests/test_data_invariants.py`) and runs `mypy src`.
- The fetcher keeps credentials in URL query parameters (`api_key`, `token` and similar) out of logs, errors and the cache, and silences httpx's own URL logging.
- A one-off Last.fm probe workflow (`lastfm-spike`) for the owner's listening (W-0056).
- A minimal static site in `docs/index.html`, published by pointing GitHub Pages at a branch and `/docs` (ADR-0024).
- The skills submodule is updated to the latest.
- Each run leg commits its exports onto the branch the run started from.
- Runs stop at a time budget and continue in a new run automatically (ADR-0023 amendment).
- Per-decade queries: decades with too few shows report `insufficient_data`; a pair is left out only when it segues in at least `segue_share` of its shared shows.
- Resumable batches: each month loads with a completion marker in one transaction; failed months are retried on a re-dispatch with `resume_run`; SIGTERM stops cleanly (ADR-0023).
- Runs are on demand only; change history is dropped in favour of git (ADR-0022).

### Changed
- Exports are written atomically (temp file, then replace).
- The reason stored for an unattached archive.org recording now counts shows known on its date, not events loaded in the run.

### Changed
- Act selection options moved from the shared act fields to `sources:` in `config/acts.yaml`, read only by their own connector (W-0036 first slice). Exports unchanged.

### Added
- Run log (W-0023, ADR-0021): `populate` writes one JSON line per event to stdout and `build/populate/run.jsonl`, the fetch client names its requests, cache hits, throttles, robots refusals and challenges, URL credentials and query values are redacted, and each run adds a row to the `runs` ledger. The workflow uploads the outputs without the fetch cache.
- Coverage check (`src/coverage.py`, `scripts/coverage.py`) comparing the catalogue with published totals recorded with their source in `config/coverage_reference.yaml`; the setlist order now includes the two dataset sources (W-0027).
- `data/` seeded once from the pinned gdshowsdb and deadlyarchive datasets for 1965 to 1995, so a full load needs far fewer requests. Only dates with one show in gdshowsdb got new events; multi-show dates are left to the live run (W-0040).
- deadlyarchive connector (`src/sources/deadlyarchive.py`) reading the pinned local CSV dataset (W-0047).
- gdshowsdb connector (`src/sources/gdshowsdb.py`) reading the pinned local dataset through `reader: local`; one connector per dataset schema (W-0047).
- Every event has a stored UUID (`events.event_id`) and `data/event_lookup.csv` maps each source reference to it; schema version 3. Existing events were given ids once (W-0043, ADR-0017).
- Precedence: `config/precedence.yaml` and a resolved view (`src/precedence.py`) giving a value and its source per event field, or unresolved; the per-decade queries read their setlist order from it (W-0021, ADR-0020).
- Connector port (`src/connector.py`), registry (`src/registry.py`) and `config/sources.yaml`: sources are chosen and ordered by configuration; the core imports no source (W-0046, ADR-0019).
- Fetch-side dedupe for jerrybase and deadlists: stored pages are skipped except on a rolling recheck (`recheck_weeks` in `config/acts.yaml`); repeat URLs within a run are not re-requested (W-0039).
- Fetch-side dedupe for archive.org: one year search instead of one per date, and no metadata request for a stored recording (W-0039).
- Song identity (W-0032): `performances.song_id` filled by rule; curated aliases in `config/songs.yaml`; `song_aliases` gains `source_id`.
- `scripts/explore_revalidation.py` spike for fetch-side dedupe (W-0039).
- `data/` now covers all of 1977 (60 events). `populate` accepts a year and several months, writing after each month.
- deadlists adapter (`src/sources/deadlists.py`): second setlist source and venue facts (W-0037).
- `src/queries.py`: per-decade most and least played songs, affinity and anti-affinity (smoke, W-0027); `populate` writes `queries.json` and also proves a restart from the written files.
- `data/`: committed CSV and JSON of the loaded catalogue (May 1977 first). `src/export.py` `import_all` restores these files into an empty database, and `scripts/populate.py` restores them before loading a new month (W-0038, ADR-0011).
- `config/acts.yaml` with PyYAML (ADR-0014); `build_month` and a month input on the `populate` workflow.

### Changed
- Fetch client (W-0018) now meets the `remote-client-etiquette` checklist: jitter, per-request deadline, shared retry budget, circuit breaker, conditional requests with `Cache-Control` and cache expiry, current-draft `RateLimit` headers with low-quota slowing, 24-hour robots.txt, enforced `User-Agent` contact, and a record of limit headers seen per host.
- Instructions, README and ADR-0010 reference the skill instead of restating it (W-0017).

### Removed
- The curl-based archive_org spike script and its workflow (W-0018); the fetch client replaces them.

### Added
- ADR-0011 (stored state is the committed exports, database rebuilt each run) and `docs/quality.md` (ISO/IEC 25010-aligned quality plan) (W-0019, W-0025).
- The explore script prints the limit-related headers each host sent.
- Polite fetch client (W-0014): `src/fetch.py` with per-host throttle, response cache, robots.txt including `Crawl-delay`, `Retry-After` and `RateLimit` header handling, and exponential backoff as the fallback. ADR-0010.
- Source exploration (W-0015, slice 1): `src/explore.py`, `scripts/explore_sources.py` and an `explore-sources` workflow that capture status, headers and bodies from each source. `docs/sources.md` records what each source is good at.
- The fetch client stops on a human-verification page instead of caching it (W-0016).
- archive_org spike (W-0004): saved fixtures for 1977-05-08 in `tests/fixtures/archive_org/`.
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
- `devcontainer` workflow added: builds the devcontainer and runs the checks in it.
- `src/sources/archive_org.py`: loads archive.org recordings and their metadata as facts.
- Schema v2: setlist versions and performances, songs and aliases, acts (`events.act_id`), runs, unattached records. `data/` gains one CSV per new table. Old databases migrate in place.
- `populate` workflow and `scripts/populate.py`: live build of a three-show slice. New `recording_facts` table; `performances.source_song_ref`; `beautifulsoup4` dependency.
