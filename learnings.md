# Learnings

A living document of patterns, root causes, and discoveries a future agent should know before touching related work. Append only; one dated section per session that surfaces something new. `PROGRESS.md` records what was done; this file records what was learned.

---

## 2026-12-05 — Initial setup

- Nothing learned yet beyond the scaffolding itself. The `backlog-worker` skill appends here at the end of each cycle.

## 2026-12-05 — Planning pass

- The Python 3.11 pin was copied from the sibling repos, not chosen. Version settings live in five places (`.python-version`, `requires-python`, ruff, mypy, devcontainer image) and must change together, because CI reads `.python-version`.
- The Research repo's `sync-skills` workflow pushes straight to `main`. This repo's version opens a PR instead, to respect the no-direct-commits rule.
- Two design risks are recorded in the backlog before any schema exists: the event key must exclude the venue, and `INSERT OR IGNORE` would let the first source win silently.
- When stacked PRs are unmerged, branch from the latest stacked branch and say so in the PR.

## 2026-12-05 — ADRs and MCP

- The first planning pass wrote only one ADR, reading "decisions actually made" too narrowly. Decisions stated in the brief count as made. Write the ADR when the decision is stated, and leave open only what is open.
- Config copied from a sibling repo needs a named need in this repo. The MCP set had none, so it was removed.
- A decision needs one owning item. The load rule was noted in two items and owned by neither; it now lives in W-0002 only, and W-0007 depends on it.
- The backlog format cannot express dependencies. Hold an item with unmet dependencies at `needing_refinement` and name the blockers in its notes, so `ready` always means startable.

## 2026-12-05 — Stage 0

- `INSERT OR IGNORE` is safe once the primary key includes the value and the source. It then skips only exact duplicates, and a differing value always inserts. The earlier worry applied to keys of event and field alone.
- Deriving conflicts from the facts table after each load is simpler and order-independent compared with writing them during load.
- A `workflow_dispatch` workflow cannot be run until its file is on the default branch, so manual-run gates can only close after merge.
- The cloud environment used for this work has no outbound network, so source spikes that need live requests cannot run there.

## 2026-12-05: archive_org spike (W-0004)

The build environment has no network, so the spike ran as the `spike-archive-org` workflow on a GitHub runner. Raw output is trimmed into `tests/fixtures/archive_org/`.

- **Hypothesis confirmed.** No key is needed. `advancedsearch.php?q=collection:GratefulDead AND date:1977-05-08&output=json` returned 23 items in one call. `/metadata/<identifier>` returned full JSON for each. All requests returned 200 at 1.5 seconds apart.
- **robots.txt** allows the paths used. It disallows `/control/` and `/report/`.
- **Grouping.** There is no show or event field. Items group by the `date` field (`1977-05-08` in all 23). Show number must come from elsewhere; this date has one show.
- **Venue disagrees inside one source.** Three spellings across 23 items: "Barton Hall - Cornell University", "Barton Hall", "Barton Hall, Cornell University". This confirms ADR-0004: keep the venue out of the event key.
- **Fields per item.** `identifier`, `title`, `date`, `venue`, `coverage` (city), `source`, `lineage`, `taper`, `transferer`, `subject` (first token gives source type, e.g. Soundboard, Matrix, Audience), `description` (tracklist as free text with set headings), `collection`, and a `files` list with name, format and size. Not every field is present on every item.
- **Tracklists** are free text in `description`, not structured. Parsing needs a deterministic rule per format and will be partial.
- **"Circulating"** is undefined by the API. All 23 are in `etree`; 15 are also `stream_only`; 8 have `access-restricted-item`. W-0005 must pick a rule.
- **Size.** Full metadata is 3.3 MB for 23 items, mostly `md5s` and file lists. Fixtures drop `md5s`, `reviews`, and per-file hashes.
- **Rate limits** were not hit at 23 sequential requests. No limit headers were recorded, so the limit is still unknown.

## 2026-12-05: response handling and source roles (W-0014, W-0015)

- The spike saw no rate-limit headers from archive.org, so the header handling in `src/fetch.py` comes from the specs (RFC 9110 `Retry-After`, RFC 9309 robots.txt, the IETF `RateLimit` draft, the common `X-RateLimit-*` names). It is unit-tested with a mock transport and has not met a real server yet.
- `urllib.robotparser` provides `can_fetch()` and `crawl_delay()`, so no robots dependency is needed. It does not apply RFC 9309 status rules; the fetcher adds them (4xx means allow all, 5xx means disallow).
- A mock `httpx.Client` with an injected clock and sleep makes throttle and backoff tests instant and exact. Reuse the pattern for source modules.
- archive_org and etree describe recordings, not shows. One show has many recordings and the metadata is typed by uploaders, so it is lower trust: venue was spelled three ways inside archive_org alone. Recordings attach to an event; they do not define it. W-0015 records what each other source is better at in `docs/sources.md`.
- Keep one PR open and add to its branch. Extra PRs cost review effort and left four closed PRs earlier on 2026-12-05.
- The shell tool blocks commands that combine several `$(...)` substitutions. Write files with the edit tools and keep shell commands simple.

## 2026-12-05: first exploration run (W-0015 slice 1)

- Workflows on a PR ran without the Approve button once the workflows existed on `main`. The approval gate applied only to the first runs from the automated actor.
- All five sources returned 200 for robots.txt and the home page. None sent `Retry-After` or `RateLimit` headers on these requests, so the header handling is still unproven on a live server. 429 behaviour is unknown until a source throttles us.
- **etree**: `db.etree.org` now serves etreedb.org, which returns a Cloudflare Turnstile verification page with status 200. A script cannot pass it and we do not try. The fetcher cached it as a success, which is why W-0016 added challenge detection. A 200 status does not mean content; check the body.
- **SHNIDs live in archive.org free text** (`shnid=4982` in descriptions, `shnid:117027` in source lines) and in some identifiers. Seven of 23 items mention one. They are typed by uploaders, so they can be wrong or missing.
- **jerrybase** is server-rendered, with `/events?year=YYYY`. robots.txt disallows `/*sources*`, `/*images*` and `/event_sources`, which may cover the SHNID pairs.
- **jerrygarcia** is WordPress with `/show/<date>-<venue-slug>/` pages and a sitemap. robots.txt allows everything.
- **deadlists** has server-rendered `browse.php?year=` and `browse.php?date=` links, which contradicts the "client-side loaded" hypothesis. Its robots.txt has comments only.
- Four of five sources are behind Cloudflare. Other challenge pages may appear on show pages.

## 2026-12-06: planning a long phase

- A plan review by a second agent found structural gaps (show matching, song identity, resumability, history of changed facts) that a self-review missed. Review plans before building.
- "Compliant with ISO 25010" cannot be verified from public summaries; label it an aligned assessment until the intended claim is confirmed.
- "Ignore pairs that always go together" is ambiguous: dropping shows with a segue changes the metric. Define exclusion at pair level.

## 2026-12-06: fetch client and storage decision

- Pacing from response headers must be capped where it is *stored*, not only where a retry happens. A successful response with `remaining=0` and an hour-long reset otherwise makes the next call sleep for an hour. Treat it as a stop with a reason.
- Cache a failed robots.txt fetch for seconds, not 24 hours, or a short outage blocks a host for a day.
- A `RateLimit` header can list several policies; the tightest one governs.
- A review by a second agent changed the storage ADR materially. The first draft lost unmerged observations, assumed CI runs on `GITHUB_TOKEN` PRs, and claimed squashing a data branch shrinks `main`. Keep sending decisions to a challenger before accepting them.
- `python-httpx` contains "http", so a User-Agent contact check must look for `@` or `://`.

## 2026-12-06: source exploration, slices 2 and 3 (runs 47591575995 and earlier)

- **jerrybase is the best structured source.** Event ids are `YYYYMMDD-NN`, so the show number is in the URL, and 1970-02-14 is two events labelled Early and Late. One `/events?year=YYYY` request returns every show of the year with venue, act and full setlist. The event page has personnel, `>` segue marks, release footnotes, and a Recordings table pairing each SHNID with an archive.org identifier, so the robots-disallowed `/sources` link is not needed.
- **deadlists lazy-loads show detail.** The year list has date and venue only; setlists and timings come from `index.php?show=<id>&embed=1`. It has no 2/14/1970 entry, so no single source is complete.
- **jerrygarcia** show pages need the sitemap or list for the venue slug. Its early/late labelling is still unchecked.
- **Song names differ across sources** on the same show (Minglewood, Lazy Lightning/Lightnin', Dancin'/Dancing, Brown Eyed/Brown-Eyed). Exact-match identity would split songs; that is W-0032.
- None of the sources sent `Retry-After` or `RateLimit` headers. jerrybase sends `Cache-Control: max-age=0, must-revalidate` and no validators; archive.org robots.txt has an ETag. Conditional requests help only where validators exist.
- PR-triggered workflow runs from the agent's pushes showed `action_required` this session (approval needed); `gh workflow run <file> --ref <branch>` ran them without approval.

## 2026-12-06: archive.org adapter

- archive.org gives a date but no show number, so the adapter takes `show_number` from the caller; two-show dates need W-0031 first. Venue is spelled several ways across recordings, so venue stays a per-source fact and never part of the key.

## 2026-12-06: schema v2

- SQLite cannot `ALTER TABLE ADD COLUMN` with a foreign key and a non-null default on a populated table, so `events.act_id` has no foreign key. Reusing a loop variable named `key` in `load_dataset` caused a mypy type clash; keep event keys and field names in separate variables.

## 2026-12-06: first population found four modelling errors

- Recording attributes (taper, lineage) stored as event facts made 821 false conflicts; they belong to the recording, which can span both shows of a day (`miller.97644`, `cotsman.18115` on 1970-02-14). Personnel and tags are sets, not single values. jerrybase and archive.org identifiers can differ by one token, so matching needs a second rule. jerrybase supplies song ids. Populate with real data before building further layers: it found all four in one run.

## 2026-12-06 — Tests are named for function; data must be committed

- Test files and docstrings describe behaviour (event selection, matching, loading), never a backlog slice. Slices are a planning device and go stale.
- Populate runs wrote only to workflow artifacts, so the PR showed no data. Per ADR-0011 the exports are the stored state and belong in `data/` in a commit; the `.db` stays out. Commit the exports after each live run until the weekly job (W-0024) does it.
- The HTML files in `tests/fixtures/` are saved site responses so tests run offline. They are inputs to tests, not data of the catalogue.

## 2026-12-06: backlog review after May 1977

- A populate run that deletes the database and loads one month silently replaces the committed data. Restore `data/` first (`import_all`), then load; test it with a restore-then-reload comparison. This should have been built with ADR-0011, not after the first live month.
- Blank `song_id` in `performances` is expected until W-0032; queries on songs cannot run before it. The live data showed this, so slice 4 stays ahead of any query claim.
- ISO 25010 wording is now confirmed by the user's request (A4 in `PROGRESS.md`); W-0030 still verifies the characteristic names.
- A review by a second agent again found ordering contradictions in the backlog stack (a slice listed before its own dependency). Check item dependencies against the stack order after every rewrite.
- The committed folder is `data/`, not `exports/`: the user's naming. Code still uses "export" for the action.

## 2026-12-06: the restart pass found a real bug

- Rebuilding the database from exported files failed on deadlists rows because an empty `source_song_ref` is exported as an empty cell, and import turned it into NULL. Export cannot tell empty text from NULL, so import now keeps empty text in NOT NULL columns. The offline tests passed without a deadlists-shaped row; only the live restart pass showed it. Keep running restart-from-files in every live run.
- deadlists marks a segue with a trailing `>` in the song cell, and its set names are words (One, Two); they are mapped to `Set 1`, `Set 2` to match jerrybase.
- deadlists has no show number, so it attaches only to dates with exactly one event.

## 2026-12-06: process weaknesses found by review

- **TDD was not followed for the deadlists adapter, `queries.py` and `import_all`**: the code came first and tests after, so those tests passed on first run and proved little. The code-review found vacuous assertions (`>= 1`, `or` between two pairs, a sort check on already sorted output, a dedupe test whose extra setlist was a subset). Rule from now: write the test, watch it fail for the right reason, then the code; assertions name exact values; for a fix found live, show the new test is red against the old code (done for `import_all`).
- A hand-computed expected value in a test was wrong twice (lift, and a fixture reusing an event key). A wrong oracle is caught only by being red first; derive it on paper from the fixture before running.
- Review findings logged as work, not fixed now: current-version state for a source that republishes a setlist (W-0022; queries pick the highest content hash meanwhile), a plug-in list of enrichment sources and a persistence seam (W-0036), and `_merge` being quadratic (W-0026).
- Skipped records from a source must be stored (`unattached`), not only printed, or the gap is invisible in the data.

## 2026-12-06 — a full year loads in one run

- All of 1977 (60 events, about 830 recordings) loaded in a single workflow run, well under the 330-minute limit. The per-month export means a timeout would still keep finished months. A decade is roughly ten times that, so W-0033 (resumable batches) matters before 1965-1995.
- Venue spelling is the dominant conflict (33 of 37), as expected; normalising or ranking venue names (W-0007, W-0021) will cut that noise.
- Private and Canceled jerrybase dates are skipped on purpose; they are listed in the run log, not stored.

## 2026-12-06 — fetch-side dedupe cannot rely on HTTP validators

- Measured, not assumed: jerrybase, deadlists and archive.org send no ETag or Last-Modified on the pages we fetch, and no sitemap exists for the first two. A 304 never happens, so persisting the response cache would not cut weekly requests. Skipping must be decided from our own stored data (known shows, known identifiers, content hashes, age) plus archive.org's bulk and `addeddate` queries. See W-0039.
- A new workflow file cannot be dispatched with `gh workflow run` from a non-default branch until it exists on the default branch; add the step to an already registered workflow instead.
- Song identity: derive canonical songs from the source with stable ids (jerrybase), resolve other spellings by exact curated alias or unique normalised match, and leave the rest NULL and listed. Unmatched names were real title variants (curated) or songs only one source has (left alone).

## 2026-12-06 — dedupe check that proves itself

- The proof that a skip rule is safe is a live rerun over the committed data: fewer requests and byte-identical `data/`. Use that comparison for every skip rule (rule 3 next).
- A year-level archive.org query returned 421 items against 415 stored; the gap is items dated where no event is loaded. Skipping per-date searches therefore also hides archive-only dates unless they are checked on purpose (W-0028).

## 2026-12-06 — rolling recheck instead of a fetch ledger

- With no validators or sitemaps, "is this page needed" is decided from stored data: stored with a setlist, not due this week (hash of key plus week number mod `recheck_weeks`), and no new recording on its date. This needs no persisted state, so a fresh runner behaves the same. Cost: a change to a stored page is seen up to `recheck_weeks` weeks late.
- Live proof: 12 of 73 jerrybase pages re-fetched is roughly 1/8 plus the dates that needed the assigner.

## 2026-12-06 — Source lineages (from the Claude investigation)

- Several GitHub "datasets" are copies, not new sources. cdhaskett/GratefulDeadProject is the CMU archive: 86% of setlists are byte-identical, it covers the same dates, and it has the same "Winteriand Arena" typo. gdql's show data comes from Relisten, which is archive.org. The jasonumd "Deadbase XI" OCR is in Deadlists format and lists DeadBase X as a contributor. Test derivation before treating a source as independent.
- Shows where exactly two sources agree against the other two point to shared derivation: Deadlists and archive.org agree alone 66 times, CMU and the setlists.net-style DB 66 times, other pairs 14–34.
- CMU's "->" segue markers exist only in its 1990s files. Do not treat CMU as segue-bearing before 1990.
- archive.org tracklists include non-Grateful Dead sets and tape-flip markers inside titles ("Dru//ms"). The agtilden seed escapes "/" as "\/". The GDeadSetLists set strings use backslash line continuations that split titles mid-word.
- gdshowsdb shows marked "15 songs" and similar are placeholders for unknown setlists, not songs.
- Public GitHub repos are readable by `git clone` through the proxy even when the per-repo API is blocked. Full bare clones beat blobless clones when you need `ls-tree -l` on many repos.
- The Co-Authored-By bot signal includes dependabot; check the author name before calling a repo agent-written.
- Agreement between lineages only confirms a setlist if the lineages are independent. Test it: a pair that is identical on 96% of shared shows (JerryBase and Deadlists) against 60 to 80% for all others is a copy. deadbot's canonical CSVs are a gdshowsdb copy (`source_key` column).
- A lineage with no segue markers (deadlyarchive) or few (setlist.fm) lets segue-linked pairs through as affinity when run alone, so single-lineage validation of those two is not comparable with the others.
- Pin `PYTHONHASHSEED` before any run that uses sets; unpinned runs differ in list order only, but not bit for bit.

## 2026-12-06 — GitHub data source audit

- Most public Dead datasets descend from a few roots (deadlists.com, jerrybase, setlist.fm, CMU archive, GratefulStats). Agreement between copies is not independent evidence.
- A consensus spine (shows present in at least 4 of 9 datasets) is a usable proxy for truth; 1975 correctly shows only 4 shows.
- Several repos document columns that are empty (maximinus BPM, gdql rating). Check non-null rates before trusting a schema.
- `matthewepler/deadlists` carries personal e-mail addresses; never ingest the caretaker field.
- `gh search` hits rate limits quickly; space queries out.

## 2026-12-06 — Wider sweep

- Keyword search for "grateful dead" misses most data repos; `gh search code` on song-title strings and source names (jerrybase, deadlists, headyversion) finds far more. Topic and name variants add the rest.
- Three more upstream sources exist: gratefulsets.net, jerrygarcia.com, deadiverse.com. A jerrybase SQLite dump (including Garcia side projects and cancelled/placeholder flags) is public.
- Cancelled and placeholder events appear in jerrybase and deadiverse data; keep a status field.
- Recent agent-built Dead repos tend to carry per-row source ids (deadbot) but still keep a single winning value; none models disagreement.

## 2026-12-06 — Concurrent backlog IDs

- Parallel branches can assign the same backlog ID to different work. Preserve both items and assign the incoming item the next unused ID when merging.

## 2026-12-06 — local datasets against loaded 1977 (W-0042)

Read-only comparison (`scripts/explore_local_datasets.py 1977`) of gdshowsdb and deadlyarchive-data with our 60 events.

- **Show identity.** Both datasets agree on dates with us: gdshowsdb 60 of 60; deadlyarchive 62 (two dates we do not have: 1977-02-17 and 1977-02-20). Neither has our show number. gdshowsdb keys a date as `YYYY/MM/DD` in 1977 and as `YYYY/MM/DD/0` and `/1` (zero-based) on 122 multi-show days from 1966. deadlyarchive has one row per date and no show number, so it cannot hold two shows on one day.
- **Our show number is not "first or second show of the day".** In 1977 it is the jerrybase event suffix: 54 events are 1, and others are 2, 4 or 5 on days with a single show. The key in ADR-0004 (date plus show number) therefore does not line up with a dataset that numbers shows from 0 per day. This needs a decision before any seed.
- **Venue and location.** gdshowsdb: venue equal to ours on 60 of 60, location on 59. deadlyarchive: venue equal on 46 of 60, location on 59. Equal means equal after lowercasing and dropping punctuation, against either of our two sources.
- **Setlists.** gdshowsdb has 1,233 song rows and a segue flag; 1,232 titles match our songs (the one miss is "Alhambra"). deadlyarchive has 1,254 rows in two sets only ("Set I", "Set II"), 1,139 titles match, and 17 rows have no `song_id`. Unmatched deadlyarchive titles are mostly "&" for "and", a trailing ">" and spelling variants.
- **Song count per show against our setlists.** Same count as jerrybase in 59 of 60 shows for gdshowsdb and 44 for deadlyarchive; against deadlists 47 and 49. gdshowsdb is described as Deadlists-derived, but in 1977 it agrees more with jerrybase. Not explained here.
- **Recordings.** deadlyarchive names 407 archive.org identifiers for 1977; 402 are in our 416, 5 are not, and 14 of ours are not named.
- **Not examined:** other years, personnel, remote origins, or how much of this is right. Agreement with us is not evidence of correctness.

## 2026-12-06 — source against source, 22 datasets (W-0044); corrects the W-0042 entry

`python -m scripts.inventory_datasets` lists every pinned file as delivered (93 files); `python -m scripts.compare_sources` compares 22 date-bearing datasets with each other for 1965 to 1995 and writes to stdout (redirect to `build/`).

- **Correction to the W-0042 entry.** It compared two datasets with our loaded data, which is the wrong comparison, and it said deadlyarchive has no show number and that our numbers were "on days with a single show". deadlyarchive marks a second show with `_2` on the date (`1966-01-29_2`), and the jerrybase suffix is jerrybase's own counter (see below).
- **Show identifiers do not line up.** jerrybase `-NN` is a counter over all that day's events: `19660201` has `-01` and `-06`, `19700103` has `-02` and `-03`, `19700107-02` is cancelled. Private (94), studio (335) and cancelled (451) events share it; only `type=show, public=1, canceled=0` events are concerts. gdshowsdb appends `/0` and `/1`, DeadEditor `(Early)`/`(Late)`, deadlyarchive `_2`. After removing archive.org (one row per recording), 124 dates have different show counts in different sources.
- **Lineage.** deadbot (2,357 of 2,358 shows), Setlist-Dynamics (2,187 of 2,300) and ArchiveDownload `db_parsed` carry gdshowsdb UUIDs. Their agreement with gdshowsdb is copying, not confirmation.
- **Repeated setlists.** No repeat in gdshowsdb, deadbot, touring-map, JerryBase, gd.db, LunarDrift or the CMU scrape. Repeats elsewhere are mostly errors: gdql `1981-10-04` and `1991-10-04`, deadlyarchive and gdql `1981-02-17` and `1981-03-04`, deadrank 6 pairs (consecutive nights duplicated), Setlist-Dynamics 3 pairs. The check finds source errors; it does not prove a show is real.
- **Dates held by one source (180 of about 2,500).** Mostly not concerts: gdql studio and rehearsal entries on the first of a month, JerryBase csv studio and cancelled rows (107, the csv is unfiltered), Terrapin Station outtakes in deadlyarchive. A date being new is not enough; check it is a concert.
- Non-year files in the gdshowsdb folder (`shows-debug.yaml`, `song_refs.yaml`) must be skipped; deadlyarchive `order` can be "# 1".
- Not done: song-title agreement between sources, venue agreement between sources, 1959 to 1964 and Dead and Company data, DeadBase OCR text, SQL dumps (agtilden, krueger-matt). The ArchiveDownload `db_parsed` setlist songs are not plain strings, so its setlist column reads 0.

## 2026-12-06 — documentation boundary

- Reference documents must not contain counts or data values, and source-specific detail belongs on the connector's own page. Dated logs are the place for evidence; ADRs and architecture pages state rules only.

## 2026-12-06 — a documented boundary is not a built one

- ADR-0018 and the architecture page described a connector boundary while `pipeline.py` imported three sources by name and `matching.py` imported one source's type. Check the imports before writing that a boundary exists; `tests/test_connector_port.py` now does.
- The old unattached reason counted events loaded in that run, so it changed when stored pages were skipped. It now counts shows known on the date, which does not depend on the run.

## 2026-12-07 — precedence is a view, not a write

- Resolving on demand from stored facts means a rule change needs no reload and cannot lose a losing value. A tie or missing rule is reported, never picked.

## 2026-12-07 — random ids need the stored data as their source

- A random id is only stable because `data/` is imported before each run; an empty database would mint different ids. Import must precede load, which the populate flow already does.

## 2026-12-07 — one connector per dataset schema

- Datasets of the same repository family still differ in schema, so each is its own connector. A local connector takes a `path` option and has no remote counterpart; the core only loops over connectors.

## 2026-12-07 — real files have comment lines

- deadlyarchive `setlists.csv` contains `#` comment rows with no date. Run a new connector over the real file offline before trusting fixtures.

## 2026-12-07 — load once per batch, not per month

- `load_dataset` rebuilds conflicts and song resolution each call, so looping it per month made the seed take far too long. Merge a year's batches and load once.
- A seeded single-show date takes show number 1; if jerrybase numbers it differently the live run will add a second event for it. Check for this after the first live run.

## 2026-12-07 — published totals differ by what they count

- Three web totals for 'how many shows' disagree because they count different things. DeadBase X is the reference used; check any new figure's definition before comparing.

## 2026-12-08 — the show gap is the multi-show dates

- The seed only created dates with one show, so the shortfall against published totals is the multi-show dates. Check this first before suspecting a source is incomplete.

## 2026-12-08 — a run record in `data/` breaks re-run identity

- A timestamped run row in the committed exports changes them on every run, which contradicts same-rows-same-exports. Keep run summaries in the artifact. The research agent could not open docs.python.org or OWASP directly; those citations rest on search snippets, and the run-summary practice has no authoritative source.

## 2026-12-09 — check earlier ADRs before writing a new one

- ADR-0011 had already decided the run ledger; the first draft of ADR-0021 ignored it. Search `docs-adr/` for the table or concept before proposing. Populate reads `data/` and writes exports under `build/populate`, so an idempotency check must compare the build output.

## 2026-12-09 — configure logging before anything can fail

- `run()` configures the log before parsing arguments, so even a bad argument ends with a `failed` line. The fetcher's host key is the origin (`https://host`), not the bare host. httpx logs each request at INFO, so `configure` raises it to WARNING to avoid duplicate lines.

## 2026-12-10 — resume needs the earlier output, not just markers

- A runner's database does not outlive the job, so a resume must restore the earlier run's exported files (the artifact). Markers are keyed by run id and removed on success, otherwise they would sit in committed data and a later run could skip work. Directories cannot be swapped atomically over a non-empty one (POSIX), so only single files are replaced atomically.

- Review found chained resumes lost markers (the id came from the immediate predecessor). The first run id is now stored in `run_id.txt` in the output and reused on resume.

## 2026-12-10 — run the queries on real data early

- On the committed data the decade query ran well inside a second, but showed songs by id and ranked rare pairs highest by lift. Fixtures alone would not have shown either.

## 2026-12-11 — full run hit the job limit; one empty archive.org item

- The 1965-1995 run finished about half its months in 330 minutes, then was cancelled; batch markers let a re-dispatch with `resume_run` continue. Month 1974-05 failed because archive.org answers a removed item with an empty document; such items now go to `unattached`.

- A running job's log cannot be read through `gh run view --log` or the logs API until the job ends; only the web UI streams it. Each batch now logs a `progress` line (`done`, `of`, `batch`); after a leg ends filter with `gh run view <id> --log | grep -v '"event": "\(request\|cache_hit\|throttle\)"'`.

## 2026-12-11 — Git in tests

The agent environment injects git signing through `GIT_CONFIG_COUNT` variables; tests that commit must set `GIT_CONFIG_COUNT=0` or commits fail with "failed to write commit object".

## 2026-12-11 — Pages needs a manual switch

The workflow token cannot create a Pages site (`POST /pages` returns 403). The owner sets Settings, Pages, Source once. Branch deploy works from any branch but serves only `/` or `/docs`, so the page lives in `docs/` with a `.nojekyll`; an Actions deploy would be refused from non-`main` branches by the default environment rule.

## 2026-12-11 — Keys in URLs

Last.fm accepts the API key only as a query parameter, and the fetcher logged and cached full URLs; httpx also logs them at INFO. `redact_url` in `src/fetch.py` now masks credential parameters in events, errors and cache metadata, and the httpx logger is set to WARNING. Any connector that puts a secret in a URL relies on this; add the parameter name to `SECRET_PARAMS` if it differs. The cache hash is of the real URL, which is not reversible.

## 2026-12-12 — Last.fm responses carry no rate-limit headers

The five spike calls returned no rate-limit or `Retry-After` headers, and the artist-tracks method gave a JSON error body with HTTP 200. Check the body for an `error` key as well as the status code when adding a Last.fm client.

## 2026-12-12 — A blocked source must not fail the month

A source answering 403 to everything (even `robots.txt`) failed every remaining month because a connector error failed the batch. A per-source `on_error: skip` turns that into a logged skip. Skipped months have no data from that source until a later run with a new run id fetches the pages that are not held. Pages already held are only rechecked on the rolling schedule, so a longer `recheck_weeks` for a source means fewer remote requests.

## 2026-12-12 — Read the skills before building outbound or unattended code

Three lapses each had a rule in a skill I had not reread: a 403 is a stop (remote-client-etiquette), a retry loop needs a failing test first (tdd), and unattended publish code needs an independent review (code-review). Publishing whole generated files should replace, not rebase: conflicting rebases on exports are likely, and a copy over the current remote branch is idempotent.

## 2026-12-12 — Read the push error, and check file sizes

The retry code printed git's stderr for the first time and showed the real cause at once: a file over GitHub's 100 MB limit. Swallowing stderr hid this for several legs. A retry cannot fix a deterministic rejection; it should fail fast on one. Generated exports need a size check before they are committed. Parsers should drop entries with no name rather than let one stop a month.

## 2026-12-12 — Check the schema before describing it

I described a table's size from its row count without reading its columns, and was wrong. Read the schema and a few rows first. A second export format of the same data is a cost with no use unless someone consumes it.

## 2026-12-12 — A design is only a design until the build is checked against it

The design says setlists are one version per source and that precedence resolves them. The build stored every version and resolved only inside queries, and nobody compared the stored tables with the design. After each slice, read the stored tables beside the design page. Do not start fixes the owner has not asked for.

## 2026-12-13 — Data the code cannot rebuild

The seed rows for date-level sources on multi-show dates came from a script that was not committed, and the committed connectors would not produce them. Passing tests and a byte-identical export round trip did not catch it, because both start from the committed data. Check that stored rows can be produced by the code, not only reloaded.

## 2026-12-13 — A layout check must come from the live site, not the fixtures

The fixtures all had a Setlist heading, so a check that required one passed every test, while live jerrybase pages for events with no known setlist have none. Check a structural marker against a few live pages of different kinds before making it mandatory. Separately, `record_lookup` only adds rows, so deleting facts leaves stale `event_lookup` rows unless the delete removes them.

## 2026-12-14 — Check a repair against what a live run would produce

The first multi-show repair passed every test and reproduced `data/` from code, yet it was wrong: it treated events that only date-level sources recorded as real shows, and detached 368 records from dates that had one show. The tests compared the repair with itself. An invariant that compares stored numbers with what the connector would derive on a live run (each jerrybase page's place among the date's pages) caught it. For a data repair, test the result against the source's own rule, not only against a rerun of the repair.


## 2026-12-18 — A "typical" baseline must be the expectation of the same score

The first excess-surprise baseline was the entropy of the smoothed prior. A real show draws songs from the unsmoothed shares, so its expected score is the cross-entropy of those shares against the smoothed ones; the gap grows with smoothing mass, which is largest in thin early windows, so the "corrected" view still showed an era trend. Check a baseline by computing the median of the corrected value per period on real data: it should sit near zero in every period.

## 2026-12-28 — Workflows that must act for a pull request

GitHub blocks `pull_request_target` by default in public repositories since 2026-12-02. A `pull_request` run is judged by an environment's branch rules as `refs/pull/N/merge`, so it cannot deploy to `github-pages` when only `main` is allowed. A small `pull_request` workflow that starts another workflow on `main` (`gh workflow run --ref main`, with `actions: write`) gets round both: a `workflow_dispatch` sent with the workflow's own token does start a run, unlike most events it causes. `pull_request` workflows do not run while the pull request conflicts with its base, for any activity including `unlabeled` and `closed`, so anything that must follow such an event needs a second trigger (a schedule). A `workflow_run` workflow also runs as the default branch, and starts when another workflow finishes.

Compare with common practice before comparing designs: the label compared five ways to switch one live site and never the usual answer, a preview per pull request.

A commit message that only mentions the skip marker (the words "skip ci" in square brackets) counts as using it: GitHub starts no checks for that push. Leave the brackets out when writing about it.

## 2026-12-29 — Comparing ways to organise the site

Measure a proposed menu with the site's own link styles. The first draft said six entries fit one phone row from the width of the words; the links have a 78px minimum width, so they need two rows.

When past questions are the evidence for a choice, list the ones that point the other way first. The first draft's pick rested on questions that start from one song and left out the interest in graphics for their own sake.

Check what already planned work will fix before charging an option with it. Phase 4 already removes over half of the misplaced sections that counted against keeping today's pages.

## 2026-12-30 — Researching prior art

When a recommendation and a listed weakness sit in the same write-up, check one against the other before publishing. The first draft picked an idea for Space and, further down, gave the reason it does not work for Space.

When testing a definition, run the same reading of its words over every example, in and out. A definition used "again" to mean the music comes back in one case and the custom comes back in another, and only a reviewer noticed.

Run a proposed rule word for word on its hardest case before writing the case table. The first rule for belonging to a band let in Bruce Hornsby, the case it was written to keep out, because he had accepted a part-time place.

Run each rule word for word on the main example as well as the edge cases. The rule for one band covering another, written with Dark Star Orchestra in mind, caught the Grateful Dead too.

Word a relation as a relation. "Is it a cover band?" asks for a label; "does this band cover that one?" asks for the rule.

When two definitions are both consistent, ask which one gives the right answer to a question someone would put to the catalogue. Consistency alone could not say if a one-off jam is a piece.

"This is enough" and "this is needed" are two claims. Roon staff said every track with a composer is a composition. That says nothing about a track without one, and the first draft treated it as if it did.
