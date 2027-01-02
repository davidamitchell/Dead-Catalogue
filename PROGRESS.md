# Progress

> Session logs and completion notes. Append only — never edit old entries.

---

## 2026-12-05 — Repository scaffolding

Added the `.github/skills` submodule (davidamitchell/Skills), `.github/copilot-instructions.md`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `BACKLOG.md`, `PROGRESS.md`, `learnings.md`, `CHANGELOG.md`, and `docs-adr/`, following the layout used by the Research and Companies-Performance repos so `backlog-manager` and `backlog-worker` work out of the box.

## 2026-12-05 — Python tooling

Added `pyproject.toml` (ruff, pytest, mypy), `Makefile`, `.devcontainer/`, `.mcp.json` and `.github/mcp.json`, `.env.example`, and workflows (`ci`, `copilot-setup-steps`, `sync-skills`). The skills sync opens a PR rather than pushing to `main`, unlike the Research repo.

## 2026-12-05 — Project definition and backlog

Planning and documentation only; no pipeline code. Branched from `setup/python-tooling` because PRs #1 and #2 were not merged.

- `BACKLOG.md`: wrote the Guiding Policy and Priority Stack, closed W-0001, and seeded W-0002 to W-0013 (one per build stage, one spike per source, one verification item).
- `docs-adr/0001-python-3-12.md`: recorded the Python 3.12 decision.
- `pyproject.toml`, `.python-version`, `.devcontainer/devcontainer.json`: moved to Python 3.12. `.python-version` and the devcontainer image changed too because CI reads the first and the three must agree.
- `.mcp.json`, `.github/mcp.json`: removed the GitHub entry.
- `README.md` and `.github/copilot-instructions.md`: added the project rules and the session start and end routine.
- Checked locally on 3.12: `make check`, `make test`, `make typecheck` pass.
- Not done: workflows, devcontainer build, and MCP servers are still unverified (W-0003).

## 2026-12-05 — ADRs for decided design, drop MCP

- Wrote ADR-0002 to ADR-0007 for decisions already made in the brief: storage, no LLM, event key, never-overwrite with a conflicts table, polite fetching, and no MCP. The load rule is the only design decision still open and has no ADR.
- Removed all MCP config, the `mcp-server-*` dev dependencies, `.env.example`, and the devcontainer Node feature. Nothing in phase 1 uses them.
- W-0002 and W-0003 notes updated to match. W-0003 no longer covers MCP.

## 2026-12-05 — Backlog dependency fixes

Backlog edits only.

- The backlog format has no depends-on field and allows only five statuses, so unmet dependencies are held as `needing_refinement` with a note.
- W-0005 moved from `ready` to `needing_refinement`: waiting on W-0002 and W-0004.
- W-0002 now owns the load rule, with an acceptance line and an ADR due when it closes. W-0007 depends on W-0002 and no longer carries its own copy of the decision.
- W-0003 is blocked until PR #4 merges. #4 supersedes #1 and #2, which were closed, so the workflows reach `main` only through #4.
- Priority Stack and the design-risk note updated to match.

## 2026-12-05 — W-0002 Stage 0 foundation

Built the foundation on dummy data only. Sources, events, facts, recordings, and conflicts tables in SQLite; a validating loader; deterministic CSV and JSON export; `python -m src.main load|export|check`; `make demo`; a manual `stage0` workflow; 16 tests; `tests/fixtures/dummy.json`.

- Load rule decided and recorded as ADR-0009: facts are append-only, keyed by event, field, source, value, and source reference, and conflicts are rebuilt from facts after each load. This keeps `INSERT OR IGNORE` safe and makes the result independent of load order.
- HTTP client decided as `httpx` (ADR-0008). `PyYAML` and `types-PyYAML` dropped as unused.
- Local checks pass: `make check`, `make test`, `make typecheck`, `make demo`.
- Not done: the `stage0` workflow has not been run on GitHub. A `workflow_dispatch` workflow can only be started once the file is on `main`, so W-0002 stays `active` until PR #4 merges and the run passes.
- W-0004 (archive_org spike) not started. This environment has no network access, so the live API cannot be reached here.

## 2026-12-05: PR #4 merged, W-0004 archive_org spike done

- PR #4 merged. On main: `ci`, `copilot-setup-steps`, and a manual `stage0` run all passed. W-0003 still has `sync-skills` and the devcontainer build to verify.
- W-0004 closed. The spike ran as a workflow because the build environment has no network. Findings are in `learnings.md`; trimmed fixtures are in `tests/fixtures/archive_org/` (search result plus 23 metadata files).
- W-0005 moved to `ready`.

## 2026-12-05: fetch client and source exploration (W-0014, W-0015)

- Added `src/fetch.py` and `tests/test_fetch.py`: header-first pacing (`Retry-After`, `RateLimit-*`, `Crawl-delay`), exponential backoff as the fallback, robots.txt per RFC 9309, manual redirects with a robots recheck, and a response cache. ADR-0010 records the rule and extends ADR-0006.
- Added `src/explore.py`, `scripts/explore_sources.py`, `tests/test_explore.py` and the `explore-sources` workflow. It captures status, headers and body from each source through the fetch client, for W-0015.
- Backlog: W-0014 added and done, W-0015 added as ready, stack renumbered. Policy now says recordings attach to events and that archive_org and etree metadata is uploader-typed.
- Instructions: header-handling rule, source-role rule, repository layout, and one open PR. README gained a layout note.
- Work continues on PR #5's branch, so there is still one PR.

## 2026-12-05: first exploration run, challenge detection (W-0015, W-0016)

- Read the `explore-sources` artifact. All five sources answered 200 with no rate-limit headers. etreedb.org served a Turnstile challenge, so the etree hypothesis (W-0008) is now in doubt. deadlists is server-rendered, which corrects its "client-side" hypothesis (W-0010).
- Filled in `docs/sources.md` with roles, access rules and lookup patterns. Added findings to the contexts of W-0006, W-0008 and W-0010.
- W-0016 added and done: the fetch client raises `ChallengeError` on a 2xx challenge page and does not cache it. Two tests added (35 total). ADR-0010 updated.
- W-0015 is `active`. Slice 2 (show pages for 1977-05-08 and 1970-02-14) is next.

## 2026-12-06: skills update and phase-1 plan (W-0017 to W-0033)

- Updated the skills submodule (adds `remote-client-etiquette`, cross-references in `swe`, `tdd`, `code-review`). Reviewed the repo against it; gaps are in W-0017 (instructions) and W-0018 (fetch client).
- Backlog: added the eleven phase-1 completion conditions, assumptions A1 to A8, a rewritten stack, and items W-0017 to W-0033.
- A `rubber-duck` review of the plan produced twelve findings. Added W-0031 (show matching), W-0032 (song identity), W-0033 (resumable batches). Amended W-0020, W-0021, W-0022, W-0019, W-0025, W-0026, W-0027 and W-0028.
- No code changed. Building waits for the user to confirm the plan and answer the open questions (A3 affinity definition, ISO claim wording, database storage, config format).

## 2026-12-06: plan decisions confirmed

- User confirmed the A3 affinity definition and the ISO "aligned assessment" wording. Config format is YAML, and bands must be addable by configuration with no code change (W-0020, W-0021, W-0029). Database storage is still open for W-0019; the user asked if it can be committed.

## 2026-12-06: W-0017, W-0018, W-0019, W-0025 done

- W-0018: `src/fetch.py` now meets the `remote-client-etiquette` checklist: jitter (added on top of server waits), per-request deadline, shared retry budget, per-host circuit breaker, conditional requests with `Cache-Control` and entry expiry, both draft `RateLimit` syntaxes with low-quota slowing, 24 hour robots.txt (60 seconds when it failed), enforced `User-Agent` contact, and `Fetcher.signals`. 19 tests added (54 total); the checklist-to-test map is at the top of `tests/test_fetch.py`. A code-review sub-agent found four issues (a huge quota reset slept for an hour, a failed robots fetch cached for a day, multi-policy `RateLimit`, the wall clock not injected); all fixed with tests. The curl spike script and its workflow are removed.
- W-0017: instructions list the new skills, point at `remote-client-etiquette` instead of restating it, add `data/` to the layout and a review chain; README and ADR-0010 trimmed to project choices.
- W-0019: ADR-0011 (committed exports are the state; database rebuilt each run; one `data/weekly` PR; change-only history). It amends ADR-0002. A rubber-duck sub-agent found publication races, an unmerged-PR data loss, a history contradiction, a CI-approval gap and a growth claim that did not hold; the ADR was rewritten.
- W-0025: `docs/quality.md`. Characteristic names are from memory (no network) and are to be checked in W-0030.
- Next: W-0015 slice 2 and W-0003, then Stage 1.

## 2026-12-06: source exploration finished (W-0015, W-0006, W-0010)

- Ran `explore-sources` twice with show-list and show-page seeds. Saved trimmed fixtures in `tests/fixtures/jerrybase/`, `jerrygarcia/` and `deadlists/`. `docs/sources.md` now has per-source strengths, access rules, song-name variants and show numbering.
- W-0015, W-0006 and W-0010 done; W-0009 is ready (1970-02-14 labelling on jerrygarcia still to check). Priority stack renumbered.

## 2026-12-06: W-0003 done

- Added `.github/workflows/devcontainer.yml`. Manual runs of it and `sync-skills` both passed. PR-triggered runs from the bot need approval, so dispatch with `gh workflow run <file> --ref <branch>`.

## 2026-12-06: W-0005 done

- Added `src/sources/archive_org.py` and tests on the 23 saved 1977-05-08 recordings: one event, 23 recordings, facts with source references, identical rows and exports on a second load. 56 tests pass.

## 2026-12-06: review fixes and W-0020 done

- Review of PR 5 by a sub-agent: fixed a merged bullet and a stale cache note in BACKLOG.md, a wrong decision number in ADR-0011, and W-0007 dependencies (now W-0020 and W-0031).
- Schema v2 (ADR-0012): setlist versions and performances, songs and aliases, acts and `events.act_id`, runs, unattached records, `user_version` migration. 63 tests pass.

## 2026-12-06: thin vertical slice 1 live (W-0031, W-0034)

- Built `src/sources/jerrybase.py`, `src/matching.py`, `src/pipeline.py`, `scripts/populate.py` and the `populate` workflow. Live run 47594052211 populated 3 events, 61 recordings, 48 performances; second load identical. Added `recording_facts`, `SINGLE_VALUED_FIELDS`, ADR-0013 (BeautifulSoup) and an ADR-0012 addendum. Reorganised the backlog into thin slices (stack rewritten; W-0034 and W-0035 added). 72 tests pass.

## 2026-12-06 — May 1977 populated live; exports committed; tests renamed by function

- Live `populate` 1977 5 (run 47594397573): 19 events, 288 recordings, 781 recording facts, 402 performances, 0 conflicts, 0 skipped, 0 unattached; rerun identical. About 8 minutes of archive.org searches at the 1.5 second floor plus server delay.
- Committed the exports to `data/` (ADR-0011: exports are the stored state; the `.db` is a build product and is not committed). Until now they existed only as workflow artifacts.
- Renamed `tests/test_slice2.py` to `tests/test_event_selection.py`; tests are named for the function they cover, not the delivery slice.

## 2026-12-06 — Backlog review, `data/` rename, state restored between runs (W-0038)

- Renamed the committed folder `exports/` to `data/` (user's naming) and updated references.
- A sub-agent reviewed the backlog, learnings and schema. Fixed: stack order against dependencies, W-0035 note under the wrong item, W-0036 scoped down to a practical refactor, dependency of W-0021 narrowed to the sources in use, close-out gates named. Added W-0038 and the slice 2b paragraph; archive-only dates noted for W-0028.
- Built W-0038: `import_all`, `populate` restores `data/` before loading. Live June 1977 run added 4 public shows to the 19 from May; both months are in `data/` and the rerun was identical.
- Open from the review: song identity is empty (W-0032), setlist completeness and current-version state for the queries (W-0021, W-0022), segue exclusion rule needs one definition (W-0027).

## 2026-12-06 — deadlists second source, per-decade queries, restart idempotency (W-0037)

- Built the deadlists adapter and loaded it live for May 1977 (19 setlists, 5 venue conflicts).
- Added `src/queries.py` (per-decade most/least played, affinity, anti-affinity) as an end-to-end smoke inside `populate`; correctness is deliberately not evaluated yet.
- `populate` now proves three things per run: a reload changes nothing, a fresh database rebuilt only from the written files then reloaded gives identical files, and the query results repeat.

## 2026-12-06 — widened to all of 1977

- `populate` now takes a year and several months (or `all`), shares one fetcher, and writes the data after each month.
- Live run 47600744567 for 1977, all months: 60 events, 830 recordings, 120 setlist versions, 2478 performances, 37 conflicts (33 venue, 4 location), 0 unattached. Rerun, restart-from-files and query results identical. Committed `data/`.
- Skipped by jerrybase category: Private and Canceled dates. Months 7 and 8 have no shows.
- The run finished well inside the timeout, so a full year is practical at this request volume; a multi-year load is not yet measured (W-0028, W-0033).

## 2026-12-06 — song identity (W-0032) and fetch-side dedupe spike (W-0039)

- `src/songs.py` fills `performances.song_id`: jerrybase song id, then curated alias (`config/songs.yaml`), then a unique normalised-name match; otherwise NULL. 1977: 83 songs, 6 curated aliases, 3 unresolved names, all deadlists-only. `song_aliases` now records each alias's source (ADR-0012 amended). Tests in `tests/test_songs.py`, written red first. The committed `data/` was regenerated offline from the files.
- Spike run 47606543532 on revalidation: no source sends ETag or Last-Modified on the pages we use, and neither jerrybase nor deadlists has a sitemap, so conditional requests and a persisted HTTP cache would save nothing. archive.org supports one query per year and an `addeddate` since-last-run query. Added W-0039 (fetch-side dedupe from our own stored data) and put it first in slice 5.

## 2026-12-06 — fetch-side dedupe, archive.org (W-0039 rules 1 and 2)

- `archive_org.search_year` replaces the per-date search; `collect(known=...)` skips metadata for stored recordings; `build_month`/`build_dataset` take `archive_index` and `known_recordings`; `populate` logs requests made per host.
- Live run 47606969228 (1977, all months, over committed data): archive.org requests 475 -> 2, `data/` byte-identical to the committed files, idempotency checks OK. jerrybase (73) and deadlists (62) are still fully fetched; rule 3 is next.

## 2026-12-06 — fetch-side dedupe, jerrybase and deadlists (W-0039 rule 3)

- Added `src/recheck.py` (`due`, `held_pages`), `held_events`/`held_shows` in `build_month`, `deadlists.collect(held=...)`, `Fetcher(reuse_for)`, config `recheck_weeks`.
- Live run 47608426161 over committed 1977 data: archive.org 2, jerrybase 12, deadlists 12 requests (from 475/73/62); `data/` byte-identical; idempotency checks OK.

## 2026-12-06 — Claude investigation: per-decade setlist statistics

One-off analysis in `Claude-investigation/`, kept apart from the Phase 1 pipeline. It answers per decade: most played song, least played songs, song-pair affinity and anti-affinity. Findings are in `Claude-investigation/reports/REPORT.md`.

- Origin sites (archive.org, setlist.fm, Relisten, Deadlists, CMU) were blocked by the environment proxy. The data came from GitHub mirrors at pinned commits, listed in the investigation README.
- Four partly independent lineages: Deadlists (gdshowsdb), CMU (gdScraper), a setlists.net-style user DB (GDeadSetLists), and archive.org tracklists (grateful-dead-db).
- Three other repos turned out to be copies or derivatives of these and were not counted as lineages: gdql (Relisten), cdhaskett (CMU copy) and the "Deadbase XI" OCR (Deadlists format).
- Not done: Tier A (official release) sources, tour-level strata, and a pinned hash seed for the Monte Carlo nulls.

## 2026-12-06 Repo discovery and dataset pull (Claude-investigation)
- Searched GitHub (repo and code search). 418 strict-relevance repos cloned and enriched (commits, authors, agent signals, data files, shared blobs). 135 code-search-only repos kept but not cloned; 704 dropped as noise.
- 35 repos, 125 files, 205 MB copied into `Claude-investigation/data/` at pinned commits with sha256 manifest (`code/pull_datasets.py`).
- Index in `reports/REPO_INDEX.md` (`code/build_repo_index.py`), ideas in `reports/IDEAS.md`. Inputs in `discovery/`.
- Not copied: 15 giant repos and ds17f/dead-metadata. LLM-authorship labels are heuristic.

## 2026-12-06 Phase 2 setlist rerun with three added lineages
- Added SF (setlist.fm), JB (JerryBase) and DA (deadlyarchive) to `Claude-investigation`, rebuilt, and reran primary, sensitivity and validation with the hash seed pinned. Change C8 is logged.
- JB is a 96% copy of DL and does not confirm it. 1970s affinity (11 survivors in Phase 1) drops to 0; most played songs are unchanged.
- Added `code/profile_gaps.py` (coverage gaps per repo) and `code/compare_phases.py`. Index now has a coverage column. Backlog item W-0014 added. No PR opened.

## 2026-12-06 — W-0014 GitHub data sources audit

Added `github-datasources/` (`README.md`, `repos.csv`, `REPO_INDEX.md`, `ANALYSIS_IDEAS.md`). It indexes 47 repos across all of GitHub: data location, format, sources, dimensions, gaps, commit count, first and last commit, and an LLM-authorship assessment. Completeness is measured against a consensus spine of 2,120 shows. No code or data pipeline changed.

## 2026-12-06 — W-0014 follow-up: wider GitHub sweep

Widened discovery (topics, name variants, code search; about 450 candidates screened) and added 30 repos: 76 rows in `repos.csv`. Notable finds: deadbot (canonical CSVs with per-row source ids), grateful-dead-touring-map (cleaned and geocoded), a full jerrybase SQLite mirror (jvmjr), and three new sources (gratefulsets.net, jerrygarcia.com, deadiverse.com). Sweep 2 spine figures are against a recomputed date-level consensus, noted in the README.

## 2026-12-06 — Merge main into GitHub data sources audit

Preserved both branches' backlog items and journal entries. The audit item was renumbered from W-0014 to W-0041 because main had already assigned W-0014.
## 2026-12-06 — PR #5 merged; slice 5 continues on a new branch

- PR #5 (fetch-side dedupe, song identity, 1977 data) merged to main. Work continues on `slice/change-over-time` with W-0039 (since-last-run `addeddate` query, W-0028), then W-0027, W-0021, W-0022.
- Phase 1 definition of done is not met: only idempotency (condition 3) is fully met; see BACKLOG W-0030.

## 2026-12-06 — discovery spike on local datasets (W-0042)

- Added `scripts/explore_local_datasets.py` (read-only) and W-0042. Findings in `learnings.md`: date agreement is full, venue and setlists agree closely for gdshowsdb, deadlyarchive has no show number, and our show number is the jerrybase suffix, which does not match dataset numbering. W-0040 refined from this.

## 2026-12-06 — source-to-source discovery of the local datasets (W-0044), universal event id proposed

- Added `scripts/inventory_datasets.py` (structure of all 93 pinned files) and `scripts/compare_sources.py` (22 datasets compared with each other, not with our data). Findings in `learnings.md`, which also corrects the W-0042 entry.
- Wrote ADR-0017 (Proposed): a universal event id with a crosswalk from each source's own id, matched by explicit rules; refined W-0043 from the evidence. No data or pipeline change.

## 2026-12-06 — architecture documented; connector detail moved out of core docs (W-0045)

- Added `docs/architecture.md` and ADR-0018 (connector per source, common stage, upsert load). Split `docs/sources.md` into a brief summary plus one page per connector in `docs/connectors/`; removed data tables and counts from reference docs. Rewrote ADR-0017 so identity is resolved from normalised fields and source-specific numbering stays in connectors. Added the architecture and no-data-in-docs rules to the Copilot instructions.

## 2026-12-06 — connector port and registry (W-0046)

- Designed (ADR-0019), documented, then built: `src/connector.py` (port), `src/registry.py`, `config/sources.yaml`, a connector class and `create` factory in each of jerrybase, deadlists and archive_org. `src/pipeline.py`, `src/matching.py`, `src/recheck.py` and `scripts/populate.py` no longer name a source.
- `tests/test_connector_port.py` covers ordering, a fake connector, config validation, the matching rules on `ShowRef`, and an import check on core modules. Older pipeline tests were moved onto the connectors with the same assertions.
- Corrected `docs/architecture.md` (it claimed a boundary the code lacked) and made ADR-0017 source-neutral.

## 2026-12-07 — live run after the connector port; backlog refined

- Live populate run 47763667968 on the branch (1977, all months): `data/` byte-identical to the committed files, rerun and restart checks OK, no unattached rows. Confirms W-0046 changed no stored output.
- Refined W-0021 (now ready, first slice is one field), W-0036, W-0040, W-0043 and W-0007 after a sub-agent review; added W-0047 (local reader, ready). Owner questions left: accept or revise ADR-0017 (id format, crosswalk storage), which sources are retained and their licences, and whether the W-0007 comparison stays in phase 1.

## 2026-12-07 — plain naming

- Renamed "crosswalk" to "lookup table" in reference docs, ADR-0017 (file renamed) and the backlog. Earlier dated entries keep the old word.

## 2026-12-07 — ADR-0017 accepted

- Owner accepted ADR-0017 and the lookup table in `data/`. Id format set to a random UUID by the agent as a default. W-0043 is ready; first slice is migrating stored events to ids.

## 2026-12-07 — W-0021 first slice: precedence in YAML

- Added `config/precedence.yaml`, `src/precedence.py` (resolved view: value and source, or unresolved) and ADR-0020. Tests cover missing rule, tie, self-disagreement, changed rule without reload, and facts and conflicts unchanged.
- `src/queries.py` no longer names sources; it reads the `setlist` rule.

## 2026-12-07 — W-0043 first slice: event UUIDs and lookup table

- `events.event_id` (random UUID, assigned once, kept through export, import and reload); `event_lookup` table filled on load and never remapped; schema v3 migration gives ids to existing events. Committed `data/` regenerated once to carry the ids. Tests in `tests/test_event_ids.py`.

## 2026-12-07 — W-0047 first slice: local reader and gdshowsdb connector

- Added `src/sources/gdshowsdb.py`, its fixture and tests, its connector page and a `config/sources.yaml` entry. The core is unchanged. It follows shows found by earlier connectors and skips, with a reason, any date it cannot match one to one.
- Dataset keyed by its own per-date order, so multi-show dates are skipped, not guessed (numbering is the connector's concern).

## 2026-12-07 — deadlyarchive connector

- Added `src/sources/deadlyarchive.py`, fixture, tests, page and config entry. Core unchanged. The real file has comment lines with an empty date column; they are ignored.

## 2026-12-07 — one-off seed from local datasets

- Ran a throwaway script (not committed) that fed the two local connectors, loaded once per year, and exported `data/`. Existing events and ids were kept. Multi-show dates were not seeded; the live run handles them. Tests now take longer because the round-trip test reads the larger `data/`.

## 2026-12-07 — coverage against a published total

- Reference: DeadBase X (set lists chapter) states 2,318 concerts and 37,118 listed songs for 1965 to 1995. It is a published book, not a database; the song figure counts every set list entry, so it is comparable, not exact. Other web figures differ because they count different things (setlisting.com 1,744 concerts; gratefulstats.com 2,302 shows) and were not used.
- Result on `data/` (one setlist per event, order from `config/precedence.yaml`): 2,238 events (96.5% of the published shows), 2,029 events with a setlist, 209 without, 39,271 entries (105.8% of the published entries).
- Reading: about 80 shows are missing, most likely the multi-show dates the seed left for the live run; the entry count runs above the book's, so entry definitions differ and this is a sanity bound, not a match.

## 2026-12-08 — missing shows explained; act options per source

- Compared the catalogue's dates with gdshowsdb's: every date it lacks is a multi-show date (the seed only created single-show dates), and the missing shows are exactly those. Closing them needs the live jerrybase run or the `multi_show_date` match rule; seeding them from gdshowsdb's own numbering was not done because it could create duplicates when jerrybase numbers them differently.
- W-0036 first slice: `Act` no longer has jerrybase fields; each connector reads its own entry under `sources:` in `config/acts.yaml`. Still open: the jerrybase song id scheme in `src/songs.py`.

## 2026-12-08 — W-0023 refined; ADR-0021 proposed

- Researched logging conventions with a research sub-agent instead of choosing from habit. Result: standard library `logging`, handlers only at entry points, JSON lines to stdout and an artifact, no committed logs.
- ADR-0021 (Proposed) records the choices and rejected alternatives. W-0023 is now `ready` with testable acceptance, pending the owner accepting the ADR.

## 2026-12-09 — ADR-0021 reviewed and amended

- A rubber-duck sub-agent reviewed ADR-0021 and W-0023. It found the draft contradicted ADR-0011/0012 (a committed run ledger), would have removed counters that enforce the retry budget, covered too few secret paths, uploaded the fetch cache with the logs, and left the idempotency test aimed at the wrong directory. The ADR and acceptance list were amended; the ADR stays Proposed.

## 2026-12-09 — ADR-0021 simplified

- The owner said the logs only need to be readable. Dropped the summary file, counting handler and extra throttle fields. Kept standard logging, JSON lines to stdout and an artifact, secret redaction, and the ADR-0011 ledger row. W-0023 acceptance cut to match.

## 2026-12-09 — W-0023 built

- ADR-0021 accepted. Added `src/runlog.py`, named fetch events, a rewritten `scripts/populate.py` log, the `runs` ledger row, and the artifact change (no cache, 90 days). Eight new tests; the full suite, ruff and mypy pass.
- Not yet exercised against live sites. The first live run will show the real log.

## 2026-12-10 — W-0033 built; W-0022 archived; runs on demand

- ADR-0022 (on demand, git is the history) and ADR-0023 (resumable batches). Added `src/batches.py`, atomic exports, SIGTERM handling, `resume_run` input and a concurrency group. Six new tests; suite, ruff and mypy pass.
- W-0036 reduced to moving the jerrybase song-id scheme and source names out of core code; W-0048 added for the current-setlist-version rule.

## 2026-12-10 — W-0027 built; phase-1 review (W-0030) run

- Per-decade queries gained an insufficient-data rule and a pair-level segue share. The phase-1 review found: full load (W-0028), W-0026 tuning, W-0029 and the second-run test still open. New items W-0049 (HTTP guard), W-0050 (`INSERT OR IGNORE` audit), W-0051 (song names, rare-pair lift). Weekly wording reconciled with ADR-0022.

## 2026-12-11 — Short legs, progress line, per-leg publish

- Full run now chains 10-minute legs (`budget_minutes`), each continuing the last automatically.
- Added a `progress` log event per batch; archive_org items with empty metadata go to `unattached`.
- Each leg commits its exports to the `data/populate` branch via `scripts/publish.py` (never `main`), so finished months are in git, not only in an artifact. Tests use a temp repo and a bare remote.

## 2026-12-11 — Publish onto the run's own branch

- Changed the per-leg publish: no `data/populate` branch and no PR. The leg commits `data/` onto the branch the run started from, rebasing if it moved. Owner decision; ADR-0023 and the workflow rule in copilot-instructions updated.

## 2026-12-11 — Skills update and a GitHub Pages site

- Updated the skills submodule to the latest.
- Added `site/index.html` (placeholder) and a `pages` workflow (ADR-0024). Enabling Pages through the API was refused (403), so the owner must set Source to GitHub Actions in settings.
- New backlog items W-0053 to W-0056: live site, first chart, exploration list, Last.fm assessment.

## 2026-12-11 — Pages from a branch

- Owner pointed out Pages can deploy from any branch. Moved the page to `docs/index.html` with `.nojekyll`, removed the `pages` workflow, and amended ADR-0024 and W-0053. The earlier `site/` copy was never committed (`/site` is gitignored).

## 2026-12-11 — Backlog grooming for the site and Last.fm (discovery only)

- Added discovery notes to W-0053 to W-0056. Last.fm terms (from a web search; last.fm itself is not reachable from the build environment): non-commercial only, a 100 MB Reasonable Usage Cap on storage and publication, rate limits at its discretion. Whether it can be committed to this public repository is an owner decision.

## 2026-12-11 — Last.fm correction

- W-0056: the wanted data is the owner's own listening, and rate limits are read from server signals, not looked up as a number.

## 2026-12-11 — Last.fm spike set up

- Owner added `LASTFM_API_KEY` and `LASTFM_USER` as repository secrets (not verified: the workflow token cannot list secrets).
- Fetcher now redacts credential query parameters (tests first). Added `scripts/explore_lastfm.py` and the `lastfm-spike` workflow, which record status, headers and JSON shape only.

## 2026-12-12 — Documentation update, Last.fm spike read

- README rewritten for the current state: populate inputs, chained runs, `data/` committed, the site, checks.
- `docs/architecture.md` gained a Runs section; `docs/quality.md` rows for reliability, secrets and integrity updated; `docs/sources.md` notes Last.fm as an unbuilt candidate.
- Guiding Policy condition 6, ADR-0022 (superseded item 4) and the repository instructions now say data refreshes are committed onto the run's own branch.
- The Last.fm spike succeeded; findings recorded in W-0056.

## 2026-12-12 — Per-source settings

- jerrybase returned 403 for every request in a leg, which failed each remaining month and stopped the chain. Added `enabled`, `years`, `on_error` and `recheck_weeks` per source in `config/sources.yaml` (`src/registry.py`, `src/recheck.py`), with tests. jerrybase is set to skip on error.
- The publish step now runs only for `workflow_dispatch` runs; pull-request test runs have no branch to commit to.
- Field-by-source choices already live in `config/precedence.yaml` (venue, location, city, show label, setlist); no field has a duration entry yet.

## 2026-12-12 — Recordings out of scope

- `archive_org` disabled in `config/sources.yaml`: the catalogue is of shows. W-0057 holds the discovery items for fewer remote requests. The populate chain was restarted from run 48783021562.

## 2026-12-12 — Publish retries; chain continues after a publish failure

- A leg's push was rejected and the failed step skipped the continue step, stopping the chain at 363 of 372 months. `publish.py` now retries the push (fetch, rebase, push) and prints git's error; the continue step runs `always()`. Resumed from run 48913033828, whose artifact still held the leg.

## 2026-12-12 — Skills update and review findings

- Updated the skills submodule. Read `remote-client-etiquette`, `tdd`, `code-review` and `adr` against my recent work and found four lapses: no test for the push retry, `on_error: skip` kept asking a host that refused, no independent review, and no ADR.
- A code-review sub-agent found three issues, all fixed with tests first: the fetch client did not open its circuit on 403 or a challenge; a skipped source left no trace in the ledger (now a `partial` row); and publish could leave a half-done rebase on a data conflict (now it resets to the remote branch and copies the leg's files over it). ADR-0025 records the decisions.

## 2026-12-12 — Final leg failed: file size limit and a nameless song

- Read the final leg's log. The push was rejected because `data/catalogue.json` was 100.67 MB, over GitHub's 100 MB file limit. A stale reference was not the cause of this rejection; earlier rejections were never read, so their cause is still unconfirmed. The catalogue file is now written compact (about 79 MB). W-0058 covers the growth.
- Month 1995-06 failed because a setlist entry had no song name. jerrybase and deadlists now leave such entries out (test first).

## 2026-12-12 — JSON export dropped

- The owner asked why the JSON existed beside the CSV files. It was a duplicate, so `catalogue.json` is no longer written or committed (test first). ADR-0002 carries a dated note; W-0058 lists the open structure work.
- Correction: I had said `performances` repeats song names. It stores `song_id`, so songs are already normalised; it repeats `set_label` and keeps one row per song per source version. `event_lookup` is the recording matcher's output.

## 2026-12-12 — W-0058 merged into one item

- Owner asked that removing the recording tables and reviewing the schema be one backlog item. W-0058 now covers both, with its outcome rewritten (still `needing_refinement`) and the schema review to end in an ADR before any table changes.

## 2026-12-12 — Documented the findings; no code or design changed

- Owner stopped all fixing and asked for documentation only. Backlog W-0058 now records what was found about recordings, `performances`, `facts`, `event_lookup` and the gap between the design and the build; W-0057 points to it. `docs/sources.md`, the connector index and pages, and `docs/architecture.md` now say recordings are out of scope and that the stored setlists differ from the design. Nothing else changed.

## 2026-12-12 — Merge-readiness review of PR #8

- Checks pass (ruff, format, mypy, 228 tests, the PR's build and deploy). Merge state is blocked only by the required review. The PR description was stale and is rewritten.
- Corrected a false claim I had written into W-0058 (stray quote marks in `facts`): it came from splitting the CSV on commas. A CSV reader found none.
- Open and unresolved, logged in W-0052: one row in `runs.csv`, the coverage check's entry and no-setlist figures, and the leftover `data/populate` branch.

## 2026-12-12 — Phase 2 exploration items recorded

- Owner asked for the visualization ideas from a design session to become backlog items. Added W-0059 to W-0069, all `needing_refinement`: a shared data layer and site shell with written definitions (W-0059), eight exploration views, and two data prerequisites (venue coordinates W-0068, a duration source spike W-0069).
- Owner asked that ambiguity be removed before any work. Two independent cold reads found the gaps; each is now resolved by a stated default in the item, or named under "Owner decision". The Guiding Policy and the instructions now say phase 2 items are recorded but not started, and the phase 1 trade-off on scoring and recommendations is limited to phase 1.
- No code or data changed.

## 2026-12-13 — Phase 2 items use the data-visualization skill

- Bumped the `.github/skills` submodule to Skills main (ff6eb0a), which adds the `data-visualization` skill, and added it to the skill table in the instructions.
- W-0059 now sets a way of working for every view: the skill's design record before code, at least two variants per view behind a toggle with a reader check to choose between them, patterns labelled and tested before they are called findings, and the skill's checks as acceptance. Rendering and the null model now defer to the skill. Each view item names its variants; the data items W-0068 and W-0069 have none.

## 2026-12-13 to 2026-12-14 — Owner decisions on phase 2

- W-0059 waits for W-0058. In W-0068 the agent reviews uncertain venue matches and the owner spot-checks. W-0069 may take durations from recording track lists as an exception, storing durations only.
- W-0067: the build fetches the owner's scrobbles and the site publishes derived views. The Last.fm API terms, read in full, require an active Pro account, temporary refreshed caching (nothing committed), a 50 MB cap, rate limits and attribution. They are recorded in W-0067 and W-0056.

## 2026-12-13 — Clean Code and SOLID audit; findings to the backlog

- Owner asked for a code and logic audit against Clean Code and SOLID (Robert C. Martin). Three independent reviewers ran in parallel (design, code, logic), read-only, on main at 8c14680. Tests, lint and the export round trip passed.
- Findings are backlog items W-0070 to W-0074 and notes on W-0030, W-0043 and W-0058. IDs start at W-0070 because open PR #9 adds W-0059 to W-0069.
- No code or data changed.
- Pipeline-stage review (same day): checked the documented stages against the code. Added W-0075 (connector check step missing; parsers skip unreadable pages) and a note on W-0070 (raw pages are not kept, so remote sources cannot be rebuilt offline).
- Gap review (same day): added W-0076 (CI checks committed data against its rules, and runs mypy). Checked and found no new item needed for workflow permissions (least privilege, read-only except populate), repository size (packed size is modest) or run observability (ADR-0021 log and ledger; the silent-skip gap is W-0075).

## 2026-12-13 — Audit follow-ups, wave 1

- Four agents worked in parallel on separate worktrees, merged onto this branch: data invariant tests and mypy in CI (W-0076, done); the multi-show data repair (W-0070, multi-show part done, raw-page retention open); a layout check in every connector (W-0075, done); populate orchestration moved into `src/` (W-0074, done). A fifth ran the W-0030 completion check, read-only; it added W-0077 and W-0078.
- An independent reviewer failed the first merge: the new jerrybase check rejected live event pages that have no setlist (1965-12-04 is one), which would have dropped whole months; a layout error stopped the run where it should fail one month; the repair script left song aliases stale on a single pass; the populate PR trigger missed the moved files. All four fixed with tests; one pass of the repair from the earlier data now reproduces `data/`.
- ADR-0023 decision 2 amended to say which batch errors the run survives.

## 2026-12-13 — Audit follow-ups, wave 2

- Two agents in parallel: the core stops naming any source (W-0071, done) and shared connector building blocks (W-0073, done). An independent reviewer passed it with fixes; eight were made (store no longer reaches the composition root for song ids, one configured source id in every row, catalogue act names restored in `ShowRef`, act ids validated, URL paths added to the source scan, ADR-0014 and ADR-0019 amended, dataset helpers split from connector helpers, clearer reader errors). A re-check passed them; leftovers are notes on W-0071. 336 tests pass; `data/` unchanged.

## 2026-12-14 — Audit follow-ups, wave 3

- Derived event id (W-0043, done): jerrybase derives the show of the day; schema v4 drops the random id and `event_lookup`; ADR-0026 supersedes ADR-0017. Run ledger (W-0077, ledger part done; log retention is an owner decision). W-0078 causes written down; a full-range run is still owed. Merged main (PR #9 backlog items).
- An independent review failed the derived id on one blocking issue: 184 events only date-level sources recorded sat beside the real show of their date, and the earlier repair had detached 368 records from those single-show dates. Fixed: such events are folded into the real show before the multi-show rule runs, and `data/` is rebuilt from main's data by the two repair scripts in one pass. Two new invariants guard it. Should-fix items done: publish copies only `*.csv`; ADR-0026 says import does not renumber.
- `src/db.py` split by reason to change (W-0072, done).
- Added W-0079 (archive.org metadata guard) and W-0080 (ledger row for a failed rerun check).

## 2026-12-14 — Recordings removed (W-0058 part 1)

- At the owner's ask, on PR #10. One agent removed recordings in a worktree; an independent review passed it with no blocking issue (its one should-fix, a stale README reference, was checked and is not there). `data/` loses only recording rows, recording-attachment facts, two archive_org unattached rows and two uncited source rows; every show row is byte-identical, and `scripts/drop_recordings.py` reproduces it in one pass. 325 tests pass.

## 2026-12-15 — Setlist variants and schema review (W-0058 done)

- Owner chose to keep the record of where setlists differ, as variants of the setlist; only songs and order are material. Built test first, derived after song resolution; existing `data/` files byte-identical and the variant files reproduced by a round trip. ADR-0028 records the schema review. An independent review passed it with two fixes (an unsupported sentence in the ADR, an unused function), both made. Size check added (part 3). 333 tests pass.

## 2026-12-17 — PR #10 review fixes

- Owner asked for a review of all of PR #10. Two independent reviews (correctness and data; Clean Code and SOLID) passed it with fixes. Owner chose to fix the bug and the design items. jerrybase now stops a month with `NumberingChangedError` when a stored page's show number changed, instead of filing one show under another's number. Design: table groups owned by `schema`, one events-by-date query and transaction helper (`rekey`), one repair-script skeleton (`rebuild`), `populate_run` builds its fetch parts once and returns datasets, the connector module contract is declared in the port, the test-only song identity moved to tests. A re-check passed it; its should-fix (one pass over stored pages) is done. `data/` unchanged; 299 tests pass.


## 2026-12-18 — Phase 2 starts: site data layer and the Oddities view (W-0059 slice)

- Owner started phase 2: explore the stored data and grow the Pages site in quick, thin iterations. W-0059 refined to a thin slice and started. Built the `site` command, the `Pages` workflow (ADR-0029, proposed until the owner switches the Pages source to GitHub Actions) and the first view, surprise from W-0064, as "Oddities".
- An independent review passed it with fixes. The one that mattered: the first baseline (the prior's entropy) left an era bias, so zero did not mean typical; it is now the cross-entropy of the prior's own mix, and the smoothing vocabulary no longer looks ahead. Page copy reads its settings from the data; CI builds the site data on every PR.
- Iteration 2: Repertoire view (W-0061 lifelines as a heatmap by year). Self-reviewed; one independent review will cover the iterations together before W-0059 is marked done.
- Iteration 3: Song walker (W-0060 parts 1 and 2). Repertoire gains a rarest-first sort (owner: rare and one-off songs are interesting in their own right).
- Iteration 4: Suites and returns (W-0062 points 2 and 3). 596 suites and 57 returns over the whole catalogue.
- Iteration 5: Slots (W-0063). Owner chose to rank Oddities within its era and asked for the rest of the views.
- Iteration 6: Oddities ranked within its era (owner's choice). The top 50 now spread across 27 years instead of 45 coming from 1966 to 1971.
- Iteration 7: Song walker chain and typical show per year (W-0060 points 3 and 4).
- Iteration 8: Turnover page (W-0061 points 2 to 4), with lineup changes from personnel facts.
- Iteration 9: Affinity matrix (W-0062 point 1).
- Iteration 10: Show map and eras (W-0064 points 1 and 2); numpy added (ADR-0030, proposed).
- Independent review of iterations 4 to 10: no blocking defect; fixed the slot positions (segments, soundchecks), returns across segments, phone taps, and smaller issues. Open items noted on W-0064.
- Owner: "All and more" on the new idea list; W-0081 to W-0089 added. Iteration 11: Year in review (W-0081).
- Iteration 12: Across the years (W-0082, W-0084, W-0085; W-0083 returned: the bump chart tangled, small multiples built instead).
- Iteration 13: One show as an arc diagram (W-0086).
- Iteration 14: Runs (W-0087).
- Iteration 15: Set two flow (W-0088).
- Iteration 16: Lineup (W-0089): changes dated at the exact show, keyboard chair, Hornsby with and without.
- W-0069 durations spike done: archive.org track lengths cover about 51 of 52 sampled shows from 1970 on; connector item W-0090 added.
- Independent review of iterations 11 to 16: soundcheck and opening sets now left out everywhere, runs count nights, smaller fixes.
- Iteration 17: song durations from archive.org track lengths (W-0090, ADR-0031) and the Song length view (W-0066); Skills bumped to PR #47; no page scrolls sideways at 320px.

## 2026-12-28 — Phase 3: home pages for shows, months, seasons, states and people (W-0142 to W-0146)

- Owner: "New beach and next phase", read as a new branch and the next phase. Recorded phase 3 with its outcome and Done when, refined the five items with an independent refiner, and ordered them shows first.
- Built a page per show and landing pages for shows, months, seasons, states and provinces, and people, from one template (ADR-0034). The build now checks every generated page's markup before writing it. Song pages link to the show pages.

## 2026-12-28 — Switch the live site to a development branch (W-0153)

- Owner wants to switch publishing to a development branch easily. The label `live` on an open pull request now does it; the fixed exception for PR 11's branch is gone. `src/live_ref.py` picks the commit, the `Pages` workflow runs only on `main`, and `live-label.yml` starts it when the label or the labelled branch changes. ADR-0033 records the choice. The switch runs for real only once it is on `main`.

## 2026-12-28 — Every name with a page is a link; previous and next say so (W-0154, W-0155)

- Every generated page and every view page now links the songs, shows, musicians, states, months, seasons, years and weekdays it names, and a heading that is a glossary measure links to its entry (ADR-0035). The site build stops on a generated page that leaves one as plain text; the view pages are drawn in the browser, so the build cannot check them (W-0135).
- Picking a song, show, run or weekday on a view is a link with its own address. Previous and next are links in words with the date or year they go to, from one control.

## 2026-12-28 — Previews replace the live label (W-0153)

- Owner chose previews of each open pull request over switching the live site to a branch, so the `live` label, its workflows and `src/live_ref.py` are removed before they reached `main`. `src/previews.py` plans and assembles one site: `main` at the root, each open pull request under `preview/`, and a Preview page in the menu while something is open. Tried locally with `main` and the two open pull requests; the workflows themselves run only once on `main`. ADR-0033 rewritten.

## 2026-12-28 — Phase 4 defined: the older pages built complete (W-0177)

- Owner: "Schedule the 18older pages fixes into a defined phase then I'll merge 13". Phase 4 in `BACKLOG.md` now holds the 18 older pages (W-0157 to W-0174) and the key figures (W-0175), with an outcome, Done when, exclusions and the order they already had. No page is converted; it starts on the owner's go.

## 2026-12-29 — Information map phase defined (W-0180)

- Owner: "Let's put that into a separate phase now that I'm thinking about it, because this is like an information map." The phase in `BACKLOG.md` covers the menu, duplication between pages, how they are organised, and plain names. It opens with two spikes (W-0178, W-0179); build items wait until he has agreed a map. Its order against phase 4 is open.

## 2026-12-29 — Information map discovery (W-0178, W-0179), and previews proven (W-0153)

- The discovery covers what is on which page as well as the menu and names. `research/W-0178-what-the-site-holds-now.md` lists every section of every page, what repeats, how each page is reached and which names are not plain. `research/W-0179-ways-to-organise-the-site.md` compares other sites and gives four ways to organise this one. Nothing on the site changes, and no build item is added before a way is chosen.
- W-0153 completed: previews and their removal on merge were seen on the live site.

## 2026-12-30 — Prior art for the ontology (W-0181)

- Prior art for an ontology of live music, with presentation and current data left out. `research/W-0181-prior-art-for-the-ontology.md` compares formal models, philosophy of music, research on improvisers and live music catalogues on whether something more fundamental than song covers Drums, Space and Casey Jones. Nothing is adopted and nothing on the site or in the data changes.

## 2026-12-30 — What others say is performed (W-0182)

- What others use for the word that finishes "a performance of ___". `research/W-0182-what-others-say-is-performed.md` compares rights societies, web and library vocabularies, setlist and Dead reference sites, jazz, folk, classical and Indian classical usage, and the band. It recommends "piece" with a tighter definition and says where that is weak. Nothing is adopted.

## 2026-12-30 — Who belongs to a band (W-0183)

- The rule for belonging to a band, with what sources claim kept as evidence only. `research/W-0183-who-belongs-to-a-band.md` proposes one, says who decides, and runs it on Hornsby, Constanten, Donna Jean Godchaux, Hart, Hunter, Welnick, Haynes and Mayer. Nothing is adopted.

## 2026-12-30 — The ontology on one page (W-0184)

- `docs/ontology.md` writes down each concept and relation with its rule, its test cases and whether it is settled, proposed or open, and lists where the parts contradict each other. Who belongs to a band, the word for the thing performed, and where an unnamed jam belongs are still open. Nothing on the site or in the data changes.

## 2027-01-01 — First ontology contradiction settled (W-0185)

- For one band to carry on another, someone who belonged to the first must be there when the second forms. What a band is formed for decides it, and a later arrival had no part in that. `docs/ontology.md` and the note on it in `research/W-0183-who-belongs-to-a-band.md` say so. Nothing on the site or in the data changes.

## 2027-01-01 — When one band covers another (W-0185)

- One band covers another only when it was formed to play that band's music and nobody who belonged to that band was there at the start. Playing one of its songs makes no relation between the bands. `docs/ontology.md` words covering as a relation between two bands. Nothing on the site or in the data changes.

## 2027-01-01 — Which band a new one follows (W-0185)

- "Carries on" and "covers" now turn on which band the new one set out to follow, not on whose songs it plays. That settles the first contradiction in `docs/ontology.md`. Nothing on the site or in the data changes.

## 2027-01-01 — A person formed a band (W-0185)

- In `docs/ontology.md`, "a member's own band" is replaced by a relation: a person formed a band. That settles contradiction 11. Nothing on the site or in the data changes.

## 2027-01-01 — A one-off jam is a performance of no piece (W-0185)

- `docs/ontology.md` now opens with the questions it has to answer, and uses them to choose where two rules are both consistent. The first choice made that way: a one-off jam is a performance of no piece, so it is not among the things played only once. Nothing on the site or in the data changes.

## 2027-01-01 — How Roon and the Music Genome Project treat a piece (W-0186)

- Added `research/W-0186-roon-and-the-music-genome-project.md`. Roon keeps a composition as a thing of its own, so one played once still counts. The Music Genome Project describes recordings and has nothing they are performances of. The write-up sets out four rules for a piece and what each leaves to settle. `docs/ontology.md` is unchanged, and nothing on the site or in the data changes.

## 2027-01-02 — ADR instructions name the `adr` skill (W-0187)

- The instructions named a `decisions` skill that does not exist. They now name `adr`, with `research` first when options are open.

## 2027-01-02 — The thing a performance is of is a composition (W-0185)

- `docs/ontology.md` names it a composition in place of "piece", which says too little, and counts Drums and Space as compositions. The proposed rule is music settled beforehand, or kept from one playing to the next, so a song written and played once counts. That settles contradiction 3. Nothing on the site or in the data changes.

## 2027-01-02 — A jam inside a song (W-0185)

- In `docs/ontology.md`, a jam inside a song is part of that performance of the song. Only a jam that stands alone is a one-off jam. Nothing on the site or in the data changes.

## 2027-01-02 — When things happen, and three smaller contradictions (W-0185)

- `docs/ontology.md` settles that a performance happens at a time and a show's date is the day it started. It proposes answers to contradictions 5, 10 and 14: hearing live does not need a show, The Other Ones and The Dead are one band, and a venue need not be in a city. Nothing on the site or in the data changes.

## 2027-01-02 — Open points on the ontology page worked through (W-0185)

- `docs/ontology.md` settles that The Other Ones and The Dead are two bands and that a renamed band is the same band, and that the Main Ten inside Dark Star was part of that performance. It answers what the settled rules decide, marked proposed, and lists the rest as open. Nothing on the site or in the data changes.

## 2027-01-02 — Fare Thee Well and belonging (W-0185)

- `docs/ontology.md` proposes that Fare Thee Well is a band, and rewords the proposed belonging rule so a band with a fixed run has members. Nothing on the site or in the data changes.

## 2027-01-02 — Last settled points (W-0185)

- `docs/ontology.md` records that one person playing to an audience gives a show, that hearing a layered work is not hearing its sources, and that the Main Ten and Playing in the Band are one composition. The undecided cases are listed as open. Nothing on the site or in the data changes.

## 2027-01-02 — A proposed information map from the ontology (W-0188)

- Added `research/W-0188-information-map-from-the-ontology.md`: which things in the ontology get a page, what becomes of each page the site has now, what changes in phase 4, and the next phase as slices. No build item is on the backlog yet, and nothing on the site or in the data changes. It reads `docs/ontology.md` as it stands on main.
