# Backlog

> Managed with the `backlog-manager` skill; executed with `backlog-worker`.
> Items appear in creation order. IDs are sequential and never reused. Items are never deleted. The working order for the current phase is the Order list in its section below (the owner asked for the backlog to be reordered, 2026-12-21).

---

## Guiding Policy

**Diagnostic**: Grateful Dead live performance data is spread across several public sources. They overlap, they disagree on details such as venue and show boundaries, and none of them records where each fact came from. Nobody can analyse the shows reliably until the data sits in one place with its provenance and its disagreements intact.

**Policy**: Phase 1 only stores. Collect historical Grateful Dead live performance data from public sources into SQLite, then export it as CSV and JSON. Analysis is a later phase; its exploration and visualization items are recorded from W-0059 (owner, 2026-12-12) and do not change the phase 1 completion conditions. The completion conditions below say when phase 1 ends.

**Rules**
- Extraction uses APIs and deterministic parsers (BeautifulSoup, lxml, regex). No LLM in extraction.
- Every fact records the source it came from.
- When sources disagree, never overwrite. Record both values and both sources in a conflicts table.
- Re-running a job gives the same rows and the same exports.
- Be polite to sites: cache responses, throttle (default 1.5 seconds between requests), and respect robots.txt. Tests run offline on saved fixtures.
- Read status and headers, not just the body. Follow the `remote-client-etiquette` skill for every outbound call: server signals first, bounded backoff as the fallback (ADR-0010). The skill is the source of the rules; do not restate them here.
- Where sources disagree, a precedence table says which source wins per field. Precedence picks the value shown in the resolved view. It never deletes the losing value or the conflict (ADR-0005, W-0021).
- Sources describe different things. archive_org and etree describe recordings (many per show, with uploader-typed metadata); others describe shows, setlists, or personnel. Recordings attach to an event and do not define it. What each source is good at is recorded in `docs/sources.md`.
- Secrets come from environment secrets only.

**Phase 1 is done when all of these are true** (set 2026-12-06; each has backlog items, see the stack; revise this list when findings change it):
1. Load pipelines for each retained source are built and tested offline.
2. The database is loaded for the full scope (assumption A1).
3. The load is tested for idempotency: a second run changes no rows and no exports.
4. Conflicts are handled by precedence rules per source and per data item, because sources are better at different things. Losing values stay recorded.
5. Later runs fill gaps and pick up changes.
6. The job runs on demand and commits the new data onto the branch it was started from (ADR-0022, ADR-0023; the owner dropped the weekly schedule).
7. Logs are kept for every run.
8. The work is compliant with ISO/IEC 25010 (assumption A4), with evidence per characteristic.
9. The database is tested for function and performance, and tuned where the tests show a need.
10. Verification queries run against it: most and least played song per decade, and song affinity and anti-affinity per decade (assumptions A2 and A3).
11. An extension plan for Dead & Company exists.

**Assumptions, not yet confirmed.** Each is stated so it can be corrected. Items that depend on one say so.
- **A1 Scope.** The full Grateful Dead touring career, 1965 to 1995. Dead & Company is a planned extension, not in scope.
- **A2 Queries.** The queries in condition 10 verify the store works for analysis. They are saved and tested, but the results are not a product, and phase 2 analysis stays out of this backlog.
- **A3 Affinity.** Two songs are affine in a decade when they appear in the same show more often than chance (lift above 1) across enough shows. Pairs that are linked by a segue in the setlist are left out, because one song leading into the other explains the pairing. Anti-affinity is lift below 1 with the same minimum support. The support threshold is set in W-0027 from the data. Confirmed by the user 2026-12-06.
- **A4 ISO/IEC 25010.** The product quality model (2023 edition, nine characteristics). Compliance means a written requirement and evidence per characteristic, not an external certification (confirmed by the user 2026-12-06). The standard is paywalled, so characteristic names come from public summaries and should be checked.
- **A5 Schedule.** On demand only: a manually dispatched GitHub Actions workflow, no cron (ADR-0022).
- **A6 Config format.** Precedence is configuration, not code. Decided 2026-12-06: YAML (the user's choice, matching the instructions). W-0021 re-adds PyYAML and records an ADR. Bands, sources and precedence are all data: adding a band (for example Dead & Company) means editing config, never code.
- **A7 Storage between runs.** Decided in ADR-0011: the committed exports are the stored state and the database is rebuilt from them each run.
- **A8 Fewer sources.** etree may be dropped (Turnstile). Everything must work with the sources that survive.

**Explicit trade-offs, what phase 1 does not do:**
- No analysis products, scoring, or recommendations in phase 1. Verification queries only (A2). Phase 2 items (W-0059 onward) may score and recommend.
- No LLM calls at any point in collection.
- No crawling a source by date when it can be looked up by identifier (etree is looked up by SHNID only).
- No paid sources until the free ones work (grateful_stats is deferred).
- No hosted database or service. SQLite, CSV, and JSON only.

**Phase 2: exploration** (started 2026-12-18 by the owner; it does not change the phase 1 completion conditions).
- **Outcome**: learn new things from the data the catalogue already holds, shown as views on the Pages site. Each iteration reports what its view showed, labelled observed, tested or conjecture, with a link to view it.
- **Refocus**: before starting the next iteration, check the last one against this outcome. Work that does not move it waits.
- **Thin slices**: an iteration is one view, or one part of a view, end to end (build, page, deploy), small enough to show the same day. Shared aggregates are built by the first view that needs them, not ahead of it.
- **Tests**: test required behaviour at a public boundary; each test names the rule or failure it guards. Helpers are covered by their callers.
- **Not yet**: the Last.fm join, mapping official releases to shows, and surfacing things to listen to (owner, 2026-12-18).
- **UI only for now** (owner, 2026-12-21): "Limit to UI stories for now / Well pick up the enrichment and MCP and lastfm in later phases". A UI story changes what the site shows or how it is used, from data already held.
- **Ends** (owner, 2026-12-26: "Let's finish up on this pr / I did want to include the UI IMPROVEMENTS"): this phase's UI work ends with PR 11, the version B changes included (W-0141); MCP, Last.fm and the data pipeline are later phases.
- **Order** (groomed 2026-12-21; work top down, skipping an item that waits on the owner):
  1. W-0122 correct the unsupported claims in page text
  2. W-0098 mark the selected item in its chart
  3. W-0123 chart subtitles naming measure, unit and period
  4. W-0124 glossary of measures
  5. W-0125 method text behind a closed panel, first on Show map
  6. W-0099 song resource pages, then W-0121 song name addresses, W-0115 every performance on a song page, W-0116 songs landing gaps and find box, W-0119 average debut year per show, W-0117 random show and on this date, W-0120 bustouts list, W-0118 shows by weekday
  7. W-0126 setlist search
  8. W-0128 site-wide 16px text and control outlines (added from review, 2026-12-21), then W-0129 touch targets on every page
  8a. W-0100 chart gestures (owner picked press and hold, 2026-12-22), W-0137 press and hold on tap-to-select charts, then fixes W-0132, W-0131 (W-0133 archived), then W-0136 bust-out marks, W-0134 walker window, W-0138 affinity window, then W-0141 version B changes on the real pages (reason: wrong figures on live views come before new parts)
  9. Waiting on the owner: W-0097 page purposes (his verdict per page, before PR 11 merges: owner 2026-12-26); W-0083 ranks (trial, owner 2026-12-26); W-0102 address and back button (settled 2026-12-26, ready)
  10. Later UI, needing refinement: W-0083 bump chart, W-0091 venues from resolved names, W-0103 song flow, W-0104 chart types (slope chart first; W-0130 opener waffle, then W-0139 set-break handover), the gaps noted on W-0060 to W-0064
  11. Deferred to later phases: W-0105 relationships (needs canonical venues); W-0135 view tests (not UI); W-0127 tagging asks (not UI); enrichment W-0065, W-0068, W-0101; MCP W-0114; Last.fm W-0056, W-0067; phase 1 pipeline items

**Phase 3: home pages for the main things in the catalogue** (started 2026-12-28 by the owner: "New beach and next phase", read as "New branch and next phase"; it does not change the phase 1 completion conditions).
- **Outcome**: "All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc", with "States / Months / Seasons" (owner, 2026-12-20). Songs have theirs (W-0099). This phase gives shows, people, states and provinces, months and seasons theirs (the five the owner put in the next phase, 2026-12-26).
- **Done when**:
  1. Each of the five kinds has a landing page listing every one of its members with its show count, and a page for each member with its stats, relationships and at least one chart (a show with no identified songs has nothing to chart).
  2. Every show the catalogue holds can be reached from its month, its season, its state (or the list of shows with none recorded) and the people named at it, and links back to them.
  3. Every figure a page shares with an existing view follows that view's definition (ADR-0032).
  4. Every page passes the interface-design checks at 320px and reads with scripts off.
- **Rules** carried from phase 2: refocus before each item, thin slices, tests of required behaviour only, a page's purpose is an input and never page text, the lead is numbers, and settings never break the Back button.
- **Not in this phase**: venues (W-0068, then W-0091) and indoor or outdoor (W-0101). They need canonical venues, which is enrichment, and the owner put enrichment in a later phase (2026-12-21, again 2026-12-26). MCP, Last.fm and the data pipeline are also later.
- **Order** (groomed 2026-12-28; reason: every other page lists shows, so shows come first; months, seasons and states share one template, simplest rule first):
  1. W-0142
  2. W-0145
  3. W-0146
  4. W-0144
  5. W-0143
  6. W-0154 (owner, 2026-12-28, on seeing the pages)
  7. W-0155 (same)
  8. W-0176 (completes W-0155)

**Phase 4: the older pages built complete** (asked for by the owner, 2026-12-28: "Schedule the 18older pages fixes into a defined phase then I'll merge 13"; it follows phase 3; its place against the information map phase is open; not started: it starts on the owner's go; it does not change the phase 1 completion conditions).
- **Outcome**: the 18 older pages that draw their content by script are built complete, with scripts only for what needs one, and the faults recorded on their items are fixed. The owner said "Yes" to complete pages as the default and to putting the older pages on this backlog (2026-12-28, ADR-0036). The wording here is not his.
- **Done when**:
  1. With scripts off, each of the 18 pages holds the figures, names, tables, links and charts it shows when it opens with scripts on. Set two holds its tables for every decade, every show's arcs can be seen at that show's address, and a link to a glossary entry opens at that entry. Search is the exception: it says it needs a script and links to where the same shows can be reached. The key figures on the home page and the songs landing pages are there too.
  2. Every year and every weekday has its own page holding, with scripts off, what the site shows for it today, and one page lists every year. Every year, show and weekday has one address, which every link on the site uses, and the addresses used before still lead to it.
  3. With scripts on, everything a reader can do on these pages today still works: filters, orders, settings, find boxes, picking a song, show or date, Random show, paging, and reading a chart by press and hold. A figure the build writes and a script redraws is the same in both.
  4. The site build checks the markup, the links and the linked names (ADR-0035) of the 18 pages and of every page this phase adds, as it does for the pages it already writes.
  5. Every fault recorded on W-0157, W-0160, W-0164 (the glossary's Length entry included) and W-0165 is fixed, and W-0157 records whether year pages link their months, with the pages matching it.
  6. The 18 pages and every page this phase adds pass the interface-design checks at 320px.
- **Depends on** what the information map phase (below) decides: a page converted here and then merged, dropped or renamed there is work done twice. When the map is agreed, the 18 pages, the addresses and the order here are read again. Which of the two runs first is the owner's to say.
- **Rules** carried from phase 3: refocus before each item, thin slices, tests of required behaviour only, a page's purpose is an input and never page text, the lead is numbers, and settings never break the Back button.
- **Not in this phase**: new views or new figures (the year list, and the year and weekday pages, hold what the site shows today); settings and find boxes kept in the address (W-0102); browser tests of the views (W-0135); venues (W-0068, then W-0091) and indoor or outdoor (W-0101); enrichment, MCP, Last.fm and the data pipeline.
- **Items**: W-0157 to W-0174 are the 18 pages, one each. W-0175, the key figures, is not one of the 18; it is here because those figures are the only part of the home page and the songs landing pages still drawn by script. Every item needs refining before it starts, and how much work each takes has not been looked at.
- **Order** (reason: Year in review first, as put to the owner; the key figures soon after it, because it settles how the build writes into an existing page; the pages most other pages link to; then the rest, roughly those with the fewest settings first; then the two whose charts may be too large to write into HTML; Search last, because its answer depends on what is typed):
  1. W-0157 Year in review
  2. W-0158 What each measure means (the glossary)
  3. W-0175 key figures on the home page and songs landing pages
  4. W-0159 Weekdays
  5. W-0160 One show
  6. W-0161 Repertoire
  7. W-0162 Slots
  8. W-0163 Song walker
  9. W-0164 Song length
  10. W-0166 Runs
  11. W-0165 Lineup
  12. W-0167 Set two
  13. W-0168 Suites and returns
  14. W-0169 Across the years
  15. W-0170 Turnover
  16. W-0171 Oddities
  17. W-0172 Show map
  18. W-0173 Affinity
  19. W-0174 Search

**Information map phase.** A separate phase, because the menu, the duplication between pages and the names are one question: what the site is organised by. It needs discovery before anything is built. It has no number until its place in the order is set. Its discovery started 2026-12-29. It does not change the phase 1 completion conditions.
- **Outcome**: the site is organised by an agreed information map, and its menu, pages and names follow that map. The faults it answers: the menu shows no thought about order or grouping; some names are cute and do not say what the page is (Song walker, Oddities, One show); content repeats between pages; and it is not settled what belongs on which page.
- **Covers**: the menu, what is on which page (including whether today's pages are the right units), duplication between pages, how pages are organised, and plain names for pages, headings and labels.
- **Discovery done when**:
  1. Both spikes below have handed back what their items ask for.
  2. The owner has agreed an information map drawn from them: what the site is organised by, where each page belongs, and what each is called. docs/page-register.md matches it.
  3. The build items that follow from the map are on this backlog, each naming the part of the map it carries out, and this phase has a Done when for the build.
- **Spikes** (the discovery; W-0179 needs the table from W-0178 before it writes its candidate ways to organise the site, and the rest of the two can run in either order):
  - W-0178 What the site holds now, how a reader reaches it, where it repeats itself, and which names are not plain
  - W-0179 What people come to a catalogue like this to find, and how comparable sites are organised
  - W-0181 How others have said what exists in live music, and what covers both Casey Jones and Drums and Space (added 2026-12-30; choosing a way waits while the ontology is worked out)
  - W-0182 What word others use in "a performance of a ___", and what it lets in and keeps out (added 2026-12-30)
  - W-0183 When a person belongs to a band, as opposed to performing with it (added 2026-12-30)
  - W-0184 The whole ontology on one page: each concept and relation, its rule, and where the parts contradict each other (added 2026-12-30)
  - W-0185 Settle the contradictions on the ontology page, one at a time (added 2027-01-01)
  - W-0186 How Roon and the Music Genome Project treat compositions, performances and improvising (added 2027-01-01)
  - W-0188 A proposed information map drawn from the ontology: pages, links, today's pages, and the build in slices (added 2027-01-02)
- **Already open elsewhere**: whether One show stays a page or its arcs move to the show pages (W-0160) is a question for the map.
- **No build items yet**: they are added when the map is agreed, not before. No menu, page or name changes on the strength of a spike alone.
- **Not in this phase**: converting pages to complete HTML (phase 4), new views, venues (W-0068, then W-0091), indoor or outdoor (W-0101), enrichment, MCP, Last.fm and the data pipeline.
- **Order**: the discovery runs before phase 4, because the map can change which older pages are worth rebuilding. Whether what gets built from the map also comes before phase 4 is open.

**Sources.** These are hypotheses from early exploration. Each has a spike that confirms or corrects it.

| Source | Hypothesis |
|---|---|
| archive_org | Public JSON API, recordings and tracklists |
| jerrybase | Server-rendered HTML, setlists, personnel, SHNID to Archive.org pairs |
| etree | Look up by SHNID only |
| jerrygarcia | Server-rendered show lists, early and late show labels |
| deadlists | Client-side loaded, needs the underlying detail endpoint |
| grateful_stats | Paid key, deferred |

**Design risks, to resolve in the items that own them**
- The event key must not include the venue, because sources disagree on venue. Decided: date plus show number (ADR-0004).
- Loading with `INSERT OR IGNORE` makes the first source silently win. Decided in W-0002: facts are append-only and conflicts are derived (ADR-0009).

---

## Priority Stack

Work proceeds in **thin vertical slices**. A slice goes through every layer (fetch, parse, match, load, export, query) for a small set of shows, runs live through GitHub Actions, and proves a second run changes nothing. Each slice adds one new kind of difficulty, so a missing linkage or a bad assumption shows up while the data is small. After each slice, revise this file and `docs/sources.md` with what it taught us. Slices are listed in order; the items under each are the pieces it needs.

**Done**: W-0001 to W-0006, W-0010, W-0014 to W-0020, W-0021, W-0023, W-0027, W-0033, W-0025, W-0031, W-0032, W-0034, W-0035, W-0037, W-0038, W-0041, W-0042, W-0044, W-0045, W-0046.

**Slice 1: three shows, two sources, end to end** (W-0034). 1977-05-08 and both 1970-02-14 shows from jerrybase, plus every archive.org recording of those dates, matched to events, loaded, exported, reloaded. Code and offline tests done; the live run is `populate` (workflow). Remaining: W-0007 (compare recording-level venue with the event venue, which needs normalisation).

**Slice 2 (done): all of May 1977** (W-0035). 19 events, 288 recordings, rerun identical, data committed in `data/`.

**Slice 2b: state survives between runs** (W-0038). Load `data/` into an empty database, add a new month, write `data/` again; both months must be present and an unchanged rerun must change nothing (the ADR-0011 round trip). Until this exists every populate run overwrites the committed data, so it comes before any wider load. Also covers the venue comparison (W-0007) and archive-only dates: enumerate archive.org by date range as well as per jerrybase date, so recordings of shows jerrybase lacks are kept (feeds W-0028).

**Slice 3: a second setlist source and precedence** (W-0037, with W-0021). deadlists joins jerrybase. W-0021 depends only on the sources in use, not on W-0008 and W-0009. New difficulty: competing setlist versions, per-field precedence in YAML config, setlist conflicts, completeness and current-version state (needed by W-0027).

**Loaded so far:** all of 1977 (60 events, run 47600744567), one run, within the timeout. Widening to 1965-1995 is by the local seed (W-0040, below), not by scraping year by year.

**Slice 3b: seed from local data** (W-0040, after W-0021). The pinned third-party datasets in `Claude-investigation/data/` seed the database through a local reader per source; a config change later points each source at its origin instead (ADR-0016). Placed after W-0021 so the seed runs against the YAML precedence table (chosen by the user 2026-12-06). Overlaps W-0028 (full historical load) and W-0036 (plug-in sources); refine those when W-0040 is broken down.

**Slice 4: song identity and the first real queries** (W-0032 done, W-0027). Aliases resolved, most and least played, affinity and anti-affinity per decade on loaded data.

**Slice 5: change over time** (W-0039 first, then W-0022, W-0023, W-0033, W-0024). Gap-fill and change handling on a second run with altered input (including a late-found second show attaching recordings), run log, resumable batches, then the on-demand run that opens a PR (ADR-0022). Idempotency applies to the catalogue tables; the run log is kept apart from that comparison.

**Slice 6: scale** (W-0008 and W-0009 spikes, W-0011 for etree and jerrygarcia, W-0013 the 1977 loaded across all sources, W-0028 the full historical load, W-0026 performance tests and tuning).

**Targeted refactor** (W-0036), after slice 3 and before slice 5. Practical, not a rewrite: only what the second source showed was needed.

**Audit follow-ups** (2026-12-13, Clean Code and SOLID audit): W-0070 (data rebuildable from code) first, because it is wrong data; then W-0071 to W-0076. Findings on `event_lookup` and recording matching are notes on W-0043 and W-0058, since W-0058 may remove those tables.

**Close-out**: W-0029 (Dead & Company plan), W-0030 (completion review against the eleven conditions and the ISO check). W-0030 gates on the items named in the slices above; deferred items (W-0012) are not gates.

**Deferred**
- W-0012: Spike grateful_stats (paid key)

**Phase 2: exploration and visualization (recorded 2026-12-12, started 2026-12-18; outcome and rules in the Guiding Policy)**. The owner asked for the exploration ideas to be kept as items: W-0059 (data layer and site, after W-0058), then views W-0060 song walker, W-0061 repertoire ecosystem, W-0062 affinity and suites, W-0063 slot fingerprint, W-0064 show map, eras and surprise, W-0065 place and calendar (after W-0068 venue coordinates), W-0066 song length (after W-0069 duration source), W-0067 Last.fm overlay (after W-0056). Shared definitions and the way of working live in W-0059, and every view uses them. Every view follows the `data-visualization` skill. Each view item is decomposed by `backlog-worker` when started; its Outcome lists its parts. They do not change the phase 1 completion conditions.

---

## W-0001

status: done
created: 2026-12-05
updated: 2026-12-05

### Outcome

`BACKLOG.md` contains a completed Guiding Policy (diagnostic, policy, rules, trade-offs) and a Priority Stack that follows the build order, with every build stage and source spike seeded as an item.

### Context

The repo was scaffolded with agent tooling, then given Python tooling. Until this item, the purpose was stated only as "store and analyse dead shows".

### Notes

Closed in the planning PR that added W-0002 through W-0013 and ADR-0001.

---

## W-0002

status: done
created: 2026-12-05
updated: 2026-12-05

### Outcome

Running the load and export job twice on dummy data produces identical SQLite rows and byte-identical CSV and JSON exports. A manual GitHub Actions workflow wraps the same command.

Acceptance: a decision is made on how rows from multiple sources are loaded without the first source silently winning. `INSERT OR IGNORE` alone does not meet this. The decision is written as an ADR when this item closes.

### Context

Stage 0 of the build order. It covers the schema (events, recordings, sources, facts with source references, conflicts), idempotent loading, CSV and JSON export, the load rule, and the manual Actions run. No real source is touched.

Gate: two runs on dummy data give identical rows and identical exports, and the load rule is decided and recorded. Met locally.

### Notes

- Done and verified locally: schema, loader, export, `check` command (`make demo`), 16 tests, dummy fixture, load rule (ADR-0009), HTTP client (ADR-0008), `PyYAML` dropped.
- Closed on the local run. The workflow is only an orchestrator around `make demo`, so running it on GitHub is a check of the wrapper, not of the gate. That run moved to W-0003.
- `httpx` is kept for W-0004 and W-0005. It is declared but not yet used.
- Event key is decided (ADR-0004): date plus show number, never the venue.
- Storage is SQLite with CSV and JSON export (ADR-0002).

---

## W-0003

status: done
created: 2026-12-05
updated: 2026-12-05

### Outcome

Each of these has been run and its result recorded in `PROGRESS.md`: the `ci`, `copilot-setup-steps`, `sync-skills`, and `stage0` workflows on GitHub, and a devcontainer build on Python 3.12 with its `postCreateCommand` completing. Any failure is fixed or turned into a new item.

### Context

The tooling and workflows were validated locally with lint, format, tests, and mypy only. The workflows and the devcontainer have never been run. No MCP servers are configured (ADR-0007), so there is nothing to verify there.

### Notes

- Done 2026-12-06: `sync-skills` (run 47591826879, no bump needed, no PR opened) and the new `devcontainer` workflow (run 47591824609, builds the image, prints Python version, runs `make check` and `make test` inside it) both succeeded by manual dispatch.

- PR #4 is merged. Verified on main on 2026-12-05: `ci`, `copilot-setup-steps` (on push) and `stage0` (manual run, uploads `stage0-exports`). Still unrun: `sync-skills` and the devcontainer build. Confirm in the `ci` log that it runs on Python 3.12 (ADR-0001).
---

## W-0004

status: done
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` confirms or corrects the archive_org hypothesis. It states which API endpoints return recordings and tracklists for 1977-05-08, the fields available, how recordings of one show are grouped, any rate limits, and the robots.txt position. Saved response fixtures for 1977-05-08 are committed.

### Context

Hypothesis: archive_org has a public JSON API with recordings and tracklists. The saved fixtures let W-0005 be tested offline.

### Notes

- Done via the `spike-archive-org` workflow, since the build environment has no network. Findings are in `learnings.md`; fixtures are in `tests/fixtures/archive_org/`.

---

## W-0005

status: done
created: 2026-12-05
updated: 2026-12-05

### Outcome

All circulating archive_org recordings of 1977-05-08 load as recordings attached to one event. Each row records archive_org as its source. Tests pass offline on the saved fixtures, and a second run gives the same rows and exports.

### Context

Stage 1 of the build order. Depends on W-0002 and W-0004, both done.

Gate: all circulating recordings attach to one event, and the tests pass offline.

### Notes

- Done 2026-12-06. `src/sources/archive_org.py` (search, metadata parse, collect) and `tests/test_archive_org.py`. "Circulating" = every item the GratefulDead search returns for the date (all 23 are in `etree`; 15 also `stream_only`, kept as a fact). Each metadata value (venue, location, source, lineage, taper, transferer) is a fact with its metadata URL, so the three venue spellings are all kept. `show_number` is a caller argument because archive.org has none; two-show dates must wait for W-0031. A code-review sub-agent found no issues.

Unblocked, and W-0014 (fetch client) is done: fetch through `src/fetch.py`. Fixtures: 23 recordings in `tests/fixtures/archive_org/`. Venue is spelled three ways across them, so the event key must stay venue-free (ADR-0004). Decide what "circulating" means: all 23 sit in the `etree` collection; 15 are also `stream_only`.

---

## W-0006

status: done
created: 2026-12-05
updated: 2026-12-06

### Outcome

A written spike result in `learnings.md` confirms or corrects the jerrybase hypothesis. It covers the page structure for setlists, personnel, and SHNID to Archive.org pairs for 1977-05-08 and 1970-02-14, how the two 1970-02-14 shows are labelled, and the robots.txt position. Saved HTML fixtures are committed.

### Context

Hypothesis: server-rendered HTML with setlists, personnel, and SHNID to Archive.org pairs. Needed before W-0007.

Exploration (W-0015, slice 1): the home page is server-rendered and links `/events?year=1977` and `/acts/grateful-dead`. robots.txt disallows `/*sources*`, `/*images*` and `/event_sources`, so the SHNID to Archive.org pairs may sit on a disallowed path. The spike must check each path against robots.txt before fetching, and say so if the pairs are out of reach.

### Notes

- Done. Findings in `docs/sources.md` and `learnings.md` (2026-12-06). The event id `YYYYMMDD-NN` gives date plus show number directly, 1970-02-14 is two events labelled Early and Late, and the SHNID pairs are in the event page's Recordings table (the disallowed `/sources` link is not needed). Fixtures: `tests/fixtures/jerrybase/`. Hypothesis confirmed.

Refine to `ready` once W-0005 is underway.

---

## W-0007

status: needing_refinement
created: 2026-12-05
updated: 2026-12-07

### Outcome

A fixture-backed comparison lists recording-level venue claims beside the attached event's venue claims, each with its source, and flags disagreements without overwriting either.

### Context

Stage 2 of the build order. Depends on W-0002 (load rule), W-0005, W-0006, W-0020 (schema v2) and W-0031 (show matching).

Gate: differences land in the conflicts table with nothing overwritten, and 1970-02-14 gives two separate events.

### Notes

- The event key is date plus show number, never the venue (ADR-0004).

- Refined 2026-12-07 (sub-agent review): The loading part is covered by W-0034. Recording venues are recording facts, not event facts, so they are not promoted to event conflicts. Owner decision: keep this comparison in phase 1, or archive.

---

## W-0008

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` confirms or corrects the etree hypothesis that a show can be looked up by SHNID alone. It names the lookup URL or endpoint, the fields returned, and the robots.txt position. Saved fixtures are committed.

### Context

Hypothesis: look up by SHNID only, never crawl by date. SHNIDs come from jerrybase (W-0006).

Exploration (W-0015, slice 1) corrected part of this: `db.etree.org` redirects to etreedb.org, whose home page returns a Cloudflare Turnstile verification page to a script. That is a human check. The spike must not try to get around it. It should find out whether any route works without one (a documented API, an export, or the SHNIDs that archive.org items already carry), and if none does, recommend dropping etree. archive.org items already hold SHNIDs in free text (`shnid=4982`) and some identifiers carry the number.

### Notes

---

## W-0009

status: ready
created: 2026-12-05
updated: 2026-12-06

### Outcome

A written spike result in `learnings.md` confirms or corrects the jerrygarcia hypothesis. It covers the show list page structure, how early and late shows are labelled, and the robots.txt position. Saved HTML fixtures are committed.

### Context

Hypothesis: server-rendered show lists with early and late show labels.

### Notes

- Partly answered: show pages are at `/show/<date>-<venue-slug>/`, enumerated by `/show-sitemap*.xml`, with set lists and segues; robots.txt allows everything. Still to check: how early and late shows are labelled (fetch the 1970-02-14 page) and whether every Grateful Dead show is present. Fixture for 1977-05-08: `tests/fixtures/jerrygarcia/`.

---

## W-0010

status: done
created: 2026-12-05
updated: 2026-12-06

### Outcome

A written spike result in `learnings.md` identifies the underlying detail endpoint that deadlists loads on the client, with its request shape, response fields, and robots.txt position. Saved response fixtures are committed. If no usable endpoint exists, the result says so and recommends dropping the source.

### Context

Hypothesis: the pages load client-side, so scraping the HTML returns nothing useful.

Exploration (W-0015, slice 1) suggests otherwise: the home page is server-rendered with links like `browse.php?year=1975` and `browse.php?date=`. The spike should check whether a date page holds the setlist in the HTML before looking for a hidden endpoint.

### Notes

- Done. The hypothesis was half right: the year list is server-rendered but each show's detail loads from `index.php?show=<id>&embed=1`, which holds timed songs and set structure. deadlists has no 2/14/1970 entry, so it is not complete. Fixture: `tests/fixtures/deadlists/`. robots.txt has no Disallow lines.

---

## W-0011

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

etree, jerrygarcia, and deadlists are each loaded in turn, each in its own change that can be dropped without affecting the others. Each has saved fixtures and passing offline tests.

### Context

Stage 3 of the build order. Depends on W-0007, W-0008, W-0009, and W-0010. Not yet split into per-source items; split after W-0007 closes.

Gate per source: saved fixtures and passing tests.

### Notes

---

## W-0012

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` describes what grateful_stats offers, what the paid key costs, and whether the data adds anything the free sources lack.

### Context

Deferred until the free sources work. The key would come from an environment secret only.

### Notes

Do not start before W-0011 closes.

---

## W-0013

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

The collection for May 1977 runs end to end through GitHub Actions. The run produces a run log and the exported CSV and JSON files, and a second run gives identical output.

### Context

Stage 4 of the build order. Depends on W-0011. Not yet broken down.

Gate: a full May 1977 run through GitHub Actions with run log and exports, repeatable.

### Notes

---

## W-0014

status: done
created: 2026-12-05
updated: 2026-12-05

### Outcome

Every source module fetches through one client that reads status and headers as well as the body. It obeys `Retry-After` on 429 and 503, spent `RateLimit-*` and `X-RateLimit-*` quotas, and robots.txt (including `Crawl-delay`), and falls back to exponential backoff when a retryable response has no usable header. Responses are cached, and a cache hit makes no request. Offline tests cover each rule.

### Context

Added when the polite-fetching rule was tightened to cover response handling (ADR-0010). It comes before W-0005 so that no source module carries its own retry logic. W-0004 saw no rate-limit headers from archive.org, so the header rules come from the specs and still need a real source to confirm them.

Gate: `tests/test_fetch.py` passes with the network disabled.

### Notes

- Built in `src/fetch.py` on `httpx` (ADR-0008). Time and sleep are injected so tests run instantly.
- Exercised live by the W-0015 exploration runs; headers per source are in `docs/sources.md`. Cache expiry and revalidation were added under W-0018 (ADR-0010).

---

## W-0015

status: done
created: 2026-12-05
updated: 2026-12-06

### Outcome

`docs/sources.md` has one row per source saying what it is good at (events, setlists, personnel, venues, recordings, identifiers), what it is weak at, how trustworthy its data is, what a lookup costs, and which rate-limit headers it sends. It is based on real responses captured through `src/fetch.py` by a workflow run, not on guesses. The spikes W-0006, W-0008, W-0009 and W-0010 start from it.

### Context

archive_org and etree describe recordings: one show has many, and the metadata is typed by uploaders, so it is lower trust. The other sources describe shows. Knowing which source to believe for which field comes before writing loaders for them. The build environment has no network, so the exploration runs as a workflow, like the W-0004 spike.

Gate: `docs/sources.md` covers all five free sources with evidence (saved headers and sample pages in the run artifact), and each spike item names the fields it will take from its source.

### Notes

- Slice 2 done (run 47591575995, 2026-12-06): show pages fetched for 1977-05-08 on all three show sources, 1970-02-14 on jerrybase, a year list for each, and an archive.org search for 1970-02-14. `docs/sources.md` covers every free source; fixtures are in `tests/fixtures/<source>/`.
- Fields to take, by source (the gate asks each spike to name them): jerrybase for event identity (date plus show number), setlists, segues, personnel, early/late labels, SHNID to archive.org pairs; deadlists for song timings and recording notes; jerrygarcia for set lists and release facts (lowest priority until W-0009 checks it); archive_org for recording identifiers, taper, lineage and file lists; etree is blocked (W-0008). Precedence is decided in W-0021.

- Slice 1 done (run 47579681319): all five sources returned 200 for robots.txt and the home page. No rate-limit headers anywhere. Findings are in `docs/sources.md`. etree returned a Turnstile challenge page.
- Slice 2 next: follow the links found to a show page for 1977-05-08 and 1970-02-14 on jerrybase, jerrygarcia and deadlists, and one archive_org search response, keeping headers.
- The fetcher cached the etree challenge page as a success. W-0016 fixes that.
- grateful_stats is out of scope until W-0012.

---

## W-0016

status: done
created: 2026-12-05
updated: 2026-12-05

### Outcome

A 2xx response that is a human-verification page is raised as an error by the fetch client and is not cached, so no parser ever reads a challenge page as content. The client does not try to pass the check.

### Context

Found by the W-0015 exploration: etreedb.org returned a Cloudflare Turnstile page with status 200, and the client cached it as a success.

Gate: `tests/test_fetch.py` covers a Turnstile body and a `cf-mitigated: challenge` header.

### Notes

- Detection is by header and by markers in the first 20 KB of an HTML body. Extend the markers when a spike meets another interstitial.

---

## W-0017

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

The instructions and docs match the updated skills submodule. `.github/copilot-instructions.md` points to `remote-client-etiquette` instead of restating its rules, lists the new skills in its table, and its chains name `adr` and `decisions` correctly. ADR-0010 cites the skill and keeps only the project-specific choices.

### Context

The skills submodule moved from 17196c1 to 0e12343 on 2026-12-06. It added `remote-client-etiquette`, whose failure modes include "restating these rules in each repository's instructions instead of referencing this skill". Our instructions, README, policy and ADR-0010 all restate them. `swe`, `tdd` and `code-review` now reference the skill too. `adversarial-review` was added earlier and is not in our table.

### Notes

- Instructions changes: add `remote-client-etiquette` (outbound calls), `adversarial-review` (plans and phase-end review), `peer-reviewer`, `research-reviewer`; add the skill to the "Implement a feature" chain after `swe`; state that reviews use sub-agents.
- Keep the project-specific rules the skill does not cover: one fetch client at `src/fetch.py`, the 1.5 second floor, challenge pages are a stop.
- Remove the duplicated header text from README and the policy once the instructions point at the skill.
- Check the skills table against `ls .github/skills` so it names only skills that exist.

---

## W-0018

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

`src/fetch.py` passes every line of the `remote-client-etiquette` section 5 checklist, each with an offline test, and the spike shell script that calls `curl` directly is gone.

### Context

A review of the client against the skill on 2026-12-06 found these gaps:
- Backoff has no jitter, and a server-requested wait has none added on top.
- No total deadline per request, no shared retry budget, no circuit breaker after repeated failures.
- Conditional requests (`ETag`, `If-None-Match`, `Last-Modified`) and `Cache-Control` are not used. The cache never expires. This is also what W-0022 needs to detect changes cheaply.
- Rate-limit headers are read only in the old names and only when remaining is 0. The current draft `RateLimit` and `RateLimit-Policy` fields are not read, and low remaining quota does not slow the client.
- A malformed `Retry-After` falls back to backoff but is not logged as an anomaly.
- `User-Agent` with a contact is set by the callers, not enforced by the client.
- robots.txt is held for the life of the process, not bounded to 24 hours.
- `scripts/spike_archive_org.sh` bypasses the client (checklist item 1). W-0004 is done, so remove it and its workflow.

Gate: a table in `tests/test_fetch.py` or the PR maps each checklist line to the test that covers it.

### Notes

- Apply `swe`, then `tdd`, then `code-review` as the skill's composability section says.
- Update ADR-0010 only for project choices (cap values, budget size); cite the skill for the rules.
- Keep it one module. Do not add a second HTTP path.

---

## W-0019

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

An ADR records where the SQLite database lives between weekly runs, so a later run can fill gaps and detect changes, and how a failed run is prevented from damaging the stored copy.

### Context

Gap-filling and change detection need the previous database (assumption A7). A scheduled workflow starts from an empty runner. Rules to respect: workflows never push to `main` and open PRs instead; re-runs give the same rows.

Options to weigh: a data branch updated by PR, a GitHub release asset, the Actions cache, a workflow artifact, or committing exports only and rebuilding the database from exports and the response cache. Each has size limits, retention, and review cost. A 90-day artifact limit and cache eviction are the likely reasons to avoid the last two.

Failure gates: who approves and merges the PR that publishes state, what happens when no one does, what happens when an artifact expires or a run is cancelled, and how the previous good state is recovered. A test or dry run must show that a failed run leaves state intact and that logs are still uploaded.

### Notes

- Start with `research`, then `adr`. Ask a review sub-agent to challenge the choice before the ADR is accepted.
- Estimate the size first: roughly 2,300 shows, with setlists, recordings and facts. The estimate belongs in the ADR.
- Decide whether the response cache is stored too, since re-fetching everything weekly is impolite.

---

## W-0020

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

The schema holds what the verification queries need: one row per song performance in a show (event, set, position, song, whether it segues into the next song), a song table with an alias table so spelling variants resolve to one song, an `act` column on events, and a run table. Every new row records its source. Migration from the Stage 0 schema keeps the idempotency tests passing.

### Context

Stage 0 stores everything as generic facts. A most-played or affinity query over free-text facts would be slow and wrong. Song identity is a known hard problem: "Playing in the Band" and "Playin' in the Band" are one song. Resolution must be deterministic (an alias table or normalisation rules), not LLM-based (ADR-0003). Adding `act` now keeps the Dead & Company plan (W-0029) cheap. The event key stays date plus show number (ADR-0004).

Depends on W-0006 (jerrybase setlist structure) and W-0015 slice 2 (real setlist pages), and informs W-0007. Song identity is split out to W-0032 and show matching to W-0031.

### Notes

- Done 2026-12-06 (ADR-0012). Schema v2 in `src/db.py`: `acts`, `songs`, `song_aliases`, `setlist_versions`, `performances`, `runs`, `unattached`, and `events.act_id`. Migration by `PRAGMA user_version`, tested on a v1 database with rows kept. Setlist versions are identified by content hash, so A, B, A is two versions. `act_id` has no foreign key (SQLite limit); checking it against `acts` moves to W-0021 and W-0029. Song resolution (`song_id`) is W-0032, and attaching records to events is W-0031. Dataset keys added: `acts`, `songs`, `setlists`, `runs`, `unattached`.

- Acts are rows loaded from YAML config, not constants in code (see W-0029).
- Decide whether performances are facts in the existing append-only model or a typed table fed by facts. Record it as an ADR. Setlists from different sources are competing ordered lists: store each source's setlist as its own version with its own identity, so resolution (W-0021) never mixes entries from two versions.
- Facts need a defined identity so that a source reporting A, then B, then A again is represented (W-0022).
- Segue markers (`>`, `->`) must survive parsing; affinity queries depend on them (A3).
- Cover 1970-02-14 (two shows, one date) in the migration tests.

---

## W-0021

status: done
created: 2026-12-06
updated: 2026-12-07

### Outcome

A configured precedence rule resolves an event field to a value and its source, or reports it unresolved. Changing the rule changes the resolved result without reloading facts, and stored values and conflicts are unchanged.

### Context

Sources are good at different things (`docs/sources.md`). archive_org and etree describe recordings and are uploader-typed, so they rank low for show-level facts and high for recording-level ones. Precedence must be evidence-based: each rule cites a conflict the data showed, not a guess. ADR-0005 forbids overwriting; ADR-0009 derives conflicts; this adds a view on top of both.

Depends on W-0007 (real conflicts) and the spikes W-0008 to W-0010. Config format is assumption A6.

### Notes

- Apply `adr`. Decide the tie rule (two sources of equal rank disagree): leave unresolved and flag, never pick silently. Decide the same for one source that disagrees with itself over time.
- Default for a field with no rule: unresolved, not first source wins. A field seen from only one source needs no conflict to justify a rule; the evidence rule is "cite a witnessed conflict, or the spike's finding about what the source is good at".
- Recording-level fields (lineage, taper) resolve per recording, not per event.
- Test with the 1977-05-08 venue disagreement, where archive_org alone has three spellings.

- First slice done 2026-12-07 (ADR-0020): single-valued event fields resolved from `config/precedence.yaml`; `src/queries.py` reads the setlist order from it. Open: recording-level fields, whole-setlist resolution, current-version handling.
- Refined 2026-12-07 (sub-agent review): Smallest slice: one field with evidence from jerrybase and deadlists facts. Tests: missing rule, tie, changed config, losing facts kept. Follow-ups, not in this slice: recording-level fields, whole-setlist resolution, current-version handling (needs W-0022). No longer waits on W-0007, W-0008 or W-0009. Replaces the fixed preference list in `src/queries.py`.

---

## W-0022

status: archived
created: 2026-12-06
updated: 2026-12-10

### Outcome

A second run against a database that already has data fills fields that were missing and records fields a source has changed, without losing history and without touching unchanged rows. A run with no source changes adds no fact or conflict rows. A source that stops returning a fact is noted, not deleted.

### Context

Satisfies completion condition 5. ADR-0009 already adds a fact when a source changes its value, so history is kept. What is missing: knowing which facts a source still asserts (so a corrected value supersedes the old one in the resolved view), detecting change cheaply through conditional requests (W-0018), and keeping run timestamps out of the exported rows so exports stay byte-identical when nothing changed.

Depends on W-0019, W-0020, W-0018.

### Notes

- Archived 2026-12-10 (ADR-0022): the owner does not want change history in the data because git holds it. Not built. The correct-setlist-version question that was recorded near here is now W-0048.
- Old notes, kept for the record:

- Tests: unchanged rerun, field added upstream, field changed upstream, field removed upstream, value that goes A to B and back to A, page temporarily down, and a partial page (must not look like removal).
- A failed or partial fetch is not a removal. Withdrawal is recorded only after a complete, successful snapshot of that source's page no longer holds the fact. Define "complete snapshot" per source in the ADR.
- History is change-only (ADR-0011): record when a fact was first seen and when a complete snapshot stopped showing it, so a fact's state at any run can be answered from the run ledger. An unchanged week adds no rows. Run timestamps stay out of fact rows; the run ledger carries them.
- The exports must round-trip: database to exports to database to exports gives identical files (ADR-0011).
- Resumability is W-0033, not assumed here.

---
- From the slice 3 code review: a source that republishes a corrected setlist gives two versions for one event. Record which is current (explicit state), and test two versions from one source. `src/queries.py` picks the highest content hash until then.

## W-0023

status: done
created: 2026-12-06
updated: 2026-12-09

### Outcome

A run's log is readable: one JSON line per event on stdout, also saved as `run.jsonl` and uploaded as a workflow artifact (90 days). From it a person can see what was fetched, served from cache, throttled (with the wait and what set it), refused (robots, challenge), and why a run failed. No credential or URL token appears. Exports are unchanged by logging.

### Context

Condition 7. `remote-client-etiquette` asks that every throttling event be logged. The convention was researched, not assumed; see ADR-0021 (Proposed): standard library `logging`, JSON lines, handlers configured only in script entry points, counts derived from events, and logs and counts in the artifact, only the thin ledger row of ADR-0011 committed.

Depends on W-0020 (done) and W-0018. Feeds W-0024 (the weekly workflow uploads the artifact).

### Acceptance

- ADR-0021 is accepted by the owner first.
- Handlers are configured only in script entry points; every stdout line of `populate` is JSON.
- The fetch client logs named events for request, cache hit, throttle (wait and what set it), robots refusal and challenge; tested offline with an injected transport and clock.
- One test sends a credentialed URL through a failing request and asserts it is absent from the log.
- A failed run exits non-zero with the reason on its last line; one `runs` row is written per run (ADR-0011).
- Re-running on the same input and run id gives identical exports under `build/populate`.
- The workflow uploads the log (not the cache) with `retention-days: 90` and `if: always()`.

### Notes

- Done 2026-12-09 (ADR-0021 accepted). `src/runlog.py` (JSON-lines formatter, URL redaction, `configure`, `event`); the fetch client logs `request`, `cache_hit`, `throttle`, `robots_refused` and `challenge`; `scripts/populate.py` logs through events, writes one `runs` row per run (id from `RUN_ID` or the year and months) and ends a failed run with a `failed` line and exit 1. The workflow uploads the outputs without the fetch cache, 90 days. Tests: `tests/test_runlog.py`. First real run still to come, so the `runs` ledger in `data/` fills then.
- Kept deliberately small at the owner's direction. No summary file or counting handler; add one only if reading logs proves slow. The richer ledger question is W-0022's.

---

## W-0024

status: ready
created: 2026-12-06
updated: 2026-12-10

### Outcome

A workflow is started by hand with a year and months (no schedule), runs the load, uploads the log, and opens or updates a PR with the new `data/` rather than pushing to `main`. A failed or cancelled run leaves `data/` and the PR branch unchanged and reports why. Two runs never overlap.

### Context

Condition 6, assumption A5. On demand only (ADR-0022), so there is no cron to go quiet. Per the instructions, logic goes in `scripts/` with tests, not inline in the workflow.

Depends on W-0013 (a working end-to-end run), W-0023 and W-0033. W-0022 was archived.

### Notes

- Verify by a manual run on the branch.
- Concurrency group so two runs never overlap.

---

## W-0025

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

`docs/quality.md` states, for each ISO/IEC 25010 product quality characteristic, a testable requirement for this project, how it is measured, and which backlog item produces the evidence. Characteristics that do not apply say why. Gaps become backlog items.

### Context

Condition 8, assumption A4. The standard's text is not freely available, so this item cannot establish formal compliance on its own. Until the user confirms the intended claim, the deliverable is called an ISO/IEC 25010-aligned quality assessment, and the backlog uses "compliant" only in the user's words. Writing it early lets every later item carry its quality requirement instead of retrofitting evidence at the end. Candidate mapping to confirm: functional suitability (completeness against known show lists, correctness of conflicts), performance efficiency (W-0026), compatibility (CSV and JSON schemas stable and documented), reliability (idempotent re-run, failed run leaves data intact, W-0022 and W-0024), security (secrets only from environment, no credentials in logs, dependency pinning), maintainability (modular sources, tests, ADRs), portability (devcontainer, Python 3.12, CI), interaction capability (CLI and docs), safety (likely not applicable), flexibility (adding a source or act, W-0029).

### Notes

- Use `technical-writer`, and have a sub-agent review for gaps and for claims the evidence does not support. Use `speculation-control` wording for anything unmeasured.
- Check characteristic names against a public source and cite it with `citation-discipline`; the standard text is not freely available.
- Do not claim certification. Claim traceable evidence.

---

## W-0026

status: needing_refinement
created: 2026-12-06
updated: 2026-12-06

### Outcome

A repeatable benchmark loads a synthetic database at full expected scale (about 2,300 shows, setlists and recordings, with margin) and times loads, exports and the verification queries. Query plans are read with `EXPLAIN QUERY PLAN`. Indexes and pragmas are added only where a measurement shows a need, and the before and after timings are recorded. Function tests confirm the tuned database returns the same results.

### Context

Condition 9. SQLite handles this size easily; the risk is the self-join that derives conflicts and the pairwise affinity query, which grows with pairs per decade. Measure before tuning.

Depends on W-0020 and W-0027 (the queries are what gets timed).

### Notes

- 2026-12-10: a full-scale timing test exists in `tests/test_queries.py`; `EXPLAIN QUERY PLAN` review and thresholds in `docs/quality.md` are still to do.

- Define the pass thresholds first (for example, each verification query under a stated time on the CI runner) and record them in `docs/quality.md`.
- Keep the benchmark offline and deterministic: seeded synthetic data.

---
- From the slice 3 code review: `_merge` in `src/pipeline.py` scans a list per row (quadratic). Fine for a month; dedupe by key before the full load.

## W-0027

status: done
created: 2026-12-06
updated: 2026-12-10

### Outcome

Saved, tested SQL queries return, per decade: the most played song, the least played song, the song pairs that appear together more than chance, and the pairs that appear together less than chance. Definitions are written down: ties, songs never played in a decade, minimum support, and the segue exclusion from assumption A3. Tests run on a small hand-built dataset with known answers.

### Context

Condition 10, assumptions A2 and A3. These queries are the check that the store is analysis-ready. They live in `queries/` (a new top-level folder, noted in the layout section when added) and are run by a command in the CLI.

Two gates: (1) tested on a small hand-built dataset with known answers; (2) after W-0028, run on the loaded database with the output saved, so the condition is met on real data and not only fixtures. The second gate needs resolved, current setlists (W-0021, W-0022).

Definitions to write down before building:
- **Support** is defined separately for songs (shows in the decade containing the song) and for pairs. Never-co-occurring pairs are kept for anti-affinity; the song-level support threshold, not a pair threshold, filters noise.
- **Eligible shows** are those with a complete setlist from the winning source; shows with partial setlists are excluded from denominators.
- **Repeated songs** in one show count once.
- **Segue exclusion** is pair-level. A pair is excluded when the songs are segue-linked in at least a set share of their co-occurrences (built as `segue_share`, default 0.5, a stated assumption the owner can change). This reads "ignoring those that always go together because one leads into the other" as a property of the pair, not of single shows. Confirm with the user before building.

Depends on W-0020; real results need W-0028.

### Notes

- Affinity is lift (observed co-occurrence over expected from each song's rate). The segue exclusion is pair-level as defined above.
- Anti-affinity needs enough shows per decade to mean anything; 1965 has very few. Report decades with too few shows as "insufficient data".
- Done 2026-12-10. Built in `src/queries.py` (`per_decade`: `min_support`, `min_shows` with `insufficient_data`, `segue_share` default 0.5, an assumption stated for the owner to change). Tests use a hand-built dataset plus a full-scale timing test. Gate 2: run on the committed data, sub-second, output reviewed; follow-ups in W-0051.

---

## W-0028

status: needing_refinement
created: 2026-12-06
updated: 2026-12-06

### Outcome

The database holds the full scope (assumption A1) from every retained source, produced by Actions runs, with run logs and exports. The completeness check compares show and song counts against known totals and reports shows with no data from a source.

### Context

Condition 2. At 1.5 seconds per request, 2,300 shows across several sources is hours of runtime, which exceeds a comfortable single job. The load must be resumable and spread over runs, which is what W-0022 and W-0024 provide.

Depends on W-0013, W-0022, W-0024, W-0033.

### Notes

- Acceptance test for coverage: for each retained source, enumerate its shows (pagination included) and compare with an independent inventory of the scope, for example year lists from jerrybase and deadlists against archive.org dates. Report shows missing from a source and duplicates. Count equality alone is not accepted.
- An inaccessible source (a challenge page, a robots.txt refusal) is listed as such in the report; it is not silently treated as empty.
- Estimate request counts per source from the spikes before the first run, and state the expected duration.
- Work in year batches so a stop leaves a consistent state.

---

## W-0029

status: needing_refinement
created: 2026-12-06
updated: 2026-12-06

### Outcome

A written plan, and an ADR if it changes the design, says how Dead & Company (2015 to 2023) is added: which sources cover it, what changes in the schema, event key, precedence table and song identity, what stays the same, and the steps as backlog items. It also says whether other acts (Phil Lesh and Friends, Jerry Garcia Band) would fit the same way.

### Context

Condition 11. The design should make a new act cheap: `act` on events (W-0020), precedence per source and act (W-0021), and sources that cover more than one act (jerrybase lists several acts under `/acts/`). Requirement (user, 2026-12-06): bands are added through YAML configuration (acts, source URLs and ids, precedence) with no code change; a test adds a fake act by config alone. Open questions: do shows by two acts on one date need a different event key, which sources cover D&C, and do song names overlap across acts.

### Notes

- Use `research` on source coverage; have a sub-agent challenge the plan.
- No collection code for D&C in phase 1.

---

## W-0030

status: needing_refinement
created: 2026-12-06
updated: 2026-12-06

### Outcome

A review confirms each of the eleven completion conditions with evidence (a test, a run, a log, a document) and lists any that are not met, each with a new backlog item. `adversarial-review` and `code-review` have been run by sub-agents on the whole repository, and findings are fixed or backlogged. The Guiding Policy is revised for what was learned.

### Context

Closes phase 1. It is the item that checks the goal was reached, not only that items were completed.

Depends on everything above.

### Notes

- 2026-12-13: a code and logic audit (Clean Code and SOLID, three independent reviewers: design, code, logic) was run on main at 8c14680. Its findings are W-0070 to W-0074 and notes on W-0043 and W-0058. It did not check the eleven completion conditions; that is still this item.
- Check the characteristic names in `docs/quality.md` against a public source; they were written from memory because the standard is paywalled and the build environment had no network.
- Run it as a checklist against the condition list in the Guiding Policy.
- Condition 10 is met only by the saved query output from the loaded database (W-0027 gate 2), not by fixture tests.
- 2026-12-13: completion check run by a read-only reviewer. No condition is fully met; 1, 2, 3, 4, 7 and 10 are partly met; 5, 6, 8, 9 and 11 are not. Existing items cover most gaps (W-0011, W-0028, W-0039, W-0024, W-0026, W-0029, W-0051). New: W-0077 (run ledger matches workflow runs) and W-0078 (why populate runs after the full load fail). The nine ISO/IEC 25010 characteristic names in `docs/quality.md` match one public summary (arc42); sub-characteristics differ and are unchecked against the standard.

---

## W-0031

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

A deterministic rule assigns each source record (a recording, a setlist, a show-list row) to an event by date plus show number, and handles the cases the key cannot decide: a recording with no show number on a date with two shows, a second show found later, and a record that matches no event. Undecided records are kept as unattached, never forced onto an event and never dropped. Reconciliation is stable: running again never moves an attached record without a recorded reason.

### Context

Found by the plan review on 2026-12-06. ADR-0004 fixes the key as date plus show number, but archive.org items carry only a date (W-0004), and the schema requires an event link. 1970-02-14 has two shows on one date. A recording's timing or tracklist may be the only clue to which show it belongs to.

Depends on W-0004 (done), W-0006 and W-0015 slice 2 (how sources label early and late shows). Informs W-0005: Stage 1 has one show on its date, so it can proceed, but must not hard-code the assumption.

### Notes

- Done for slice 1 on 2026-12-06: `src/matching.py` decides by (1) jerrybase link, (2) the only event on the date, (3) early/late in the identifier, else unattached with the method recorded as a `recording_attachment` fact. Tested on 1970-02-14 and 1977-05-08. Still to test in slice 2: a second show discovered after the first load, and a record that moves; reconciliation must record a reason.

- Tests: two-show date, unlabeled recording on that date, late-discovered second show, unattached record, rerun stability.
- May need a schema change for unattached records (W-0020) and an ADR.

---

## W-0032

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

Song names from every source resolve to one canonical song through deterministic rules: normalisation (case, punctuation, apostrophes, "The" prefixes), an alias table with a recorded source for each alias, and a list of ambiguous or unresolved names kept for review. Regression fixtures cover known variants. The unresolved list is empty, or each remaining name is justified, before the verification queries are run on real data.

### Context

Split from W-0020. Most-played and affinity queries (W-0027) are wrong if one song is counted as two. An alias table is only storage; filling and checking it is the work. LLM matching is not allowed (ADR-0003). Medleys, segues written as one title, "Jam" and "Drums" entries, untitled and partial songs need rules.

Depends on W-0006 and W-0015 slice 2 for real name variants, and on W-0020 for the tables.

### Notes

- Report counts of names per song and names seen once; a long tail of singletons usually signals misspellings.
- Never merge two names automatically on similarity alone; similarity may only propose a candidate for the review list.
- Done: `src/songs.py` resolves in order jerrybase song id (`jb-N`), curated alias (`config/songs.yaml`), unique normalised-name match; anything else stays NULL and is listed by `unresolved()`. On 1977, 6 curated aliases leave 3 unresolved names (Funiculi Funicula, Beer Barrel Polka, Not Fade Away Jam), all only in deadlists; no jerrybase song exists to match, so they stay unresolved rather than gain a guessed id. `song_aliases` now records the source of each alias.

---

## W-0033

status: done
created: 2026-12-06
updated: 2026-12-10

### Outcome

A load can stop at any point and be continued. Work is divided into batches (for example one year of one source), each batch commits atomically or not at all, and a checkpoint records which batches are complete. A restarted run skips completed batches and retries failed ones. Tests cover a kill mid-batch, a retry after a failed fetch, and publication of a consistent database only.

### Context

Found by the plan review. W-0022 and W-0024 do not provide resumability by themselves, and a full historical load (W-0028) is hours of requests at the 1.5 second floor. Waiting a week between batches is not acceptable, so batch runs must also be startable by hand.

Depends on W-0019 (where state lives) and W-0020 (run table).

### Notes

- Atomic publication: write to a new file and replace it only when the batch passes its checks.
- The request budget and server-requested waits from `src/fetch.py` (W-0018) set how many batches fit in a job.

## W-0034

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

Slice 1 runs live: jerrybase events 19700214-01, 19700214-02 and 19770508-01, with archive.org recordings for both dates, are matched, loaded into SQLite and exported by the `populate` workflow, and a second load changes no rows and no export bytes. The result is inspected for missing links.

### Context

The user asked for the database to be built and populated now, so critical linkage gaps and bad assumptions surface while the data is small. Code and offline tests exist (`src/sources/jerrybase.py`, `src/matching.py`, `src/pipeline.py`, `tests/test_pipeline.py`, 72 tests).

### Notes

- Findings from the first local population, from saved fixtures:
  - jerrybase lists the archive.org items per show, and all 23 items for 1977-05-08 matched by identifier. Linking by identifier is the strongest matching rule.
  - A recording can span both shows of a day (`miller.97644`, `cotsman.18115`). Recording-to-event is many to many; the `recordings` table already allows it.
  - jerrybase and archive.org identifiers can differ by a token (`...fixed.flac1644` against `...clugston.flac1644`); a second rule (early/late in the identifier) caught it.
  - Taper, lineage and recording source describe a recording, not a show. Storing them as event facts produced 821 false conflicts. They now go in `recording_facts`.
  - Personnel and tags are sets, not single values. Conflicts are derived only for single-valued fields (`SINGLE_VALUED_FIELDS`, moving to YAML in W-0021).
  - jerrybase gives its own song id (`/songs/1052`), kept as `source_song_ref` for W-0032.
- Done 2026-12-06. Live `populate` run 47594052211 succeeded: 3 events, 61 recordings (23 for 1977-05-08; 2 and 6 for the early and late shows, with two recordings counted on both), 161 recording facts, 63 event facts, 3 setlist versions, 48 performances, 0 conflicts, 0 unattached, and a second load gave identical rows and exports. Most-played and affinity-style queries run on the loaded data.

---

## W-0035

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

Slice 2: every jerrybase show in May 1977 and its archive.org recordings are loaded through the same pipeline, live, with the same idempotency proof, and the two-show dates and unattached recordings in that month are listed.

### Context

Follows W-0034. Uses `/events?year=1977` to list shows (one request) and the event pages for detail. Adds the late-discovered-second-show and rerun-stability tests that W-0031 listed. Feeds W-0013.

### Notes

- Check how many requests a month costs against the 1.5 second floor before widening (W-0026).

- Done 2026-12-06. Live run 47594397573 for May 1977: 19 events, 288 recordings, 781 recording facts, 402 performances, 0 conflicts, 0 skipped, 0 unattached; a second load gave identical rows and exports. Exports committed to `data/`. The year list needs the configured band, act type and Public category, and day-less dates go to `unattached` (config in `config/acts.yaml`, ADR-0014). Cost: about 8 minutes of archive.org searches for one month, so the full history needs resumable batches (W-0033, W-0026).

---

## W-0036

status: ready
created: 2026-12-06
updated: 2026-12-10

### Outcome

The act selection fields that belong to one source are configured under that source's connector options, not in the shared act configuration, and the exports are unchanged.

### Context

Added at the user's request. Pick it up at a natural break: after slice 3 (a second setlist source) is live, because two real sources show where the current shape strains, and before slice 5 (change over time) builds more on `src/pipeline.py` and `src/db.py`. Write an ADR when closing.

### Acceptance

- A source is a plug-in behind one interface (for example `Source` with discover, fetch and parse steps returning the dataset shape). Adding a source means adding a module and a YAML entry; `pipeline.py` and `matching.py` do not change.
- The pipeline is split into decoupled stages (extract, parse, normalise, match, resolve conflicts, load, export). Each stage takes and returns plain data, can be run and tested alone, and the stage list is explicit.
- Persistence sits behind a narrow interface (load a dataset, read rows for export) that the pipeline depends on, not `sqlite3` directly. SQLite is the one real adapter; a small in-memory test double proves the seam. Do not build more than that.
- Dependency inversion: high-level modules depend on abstractions (`Protocol` or ABC); concrete fetcher, store and clock are injected at the entry points (`scripts/`).
- Single responsibility: modules and functions are small and named for one job; no source-specific rules in shared code (for example, the early/late rule and `SINGLE_VALUED_FIELDS` come from config or the source).
- A sub-agent review checks each SOLID principle against the code and lists violations; findings are fixed or logged as new items.
- Behaviour is unchanged: all tests pass and a populate run produces identical exports before and after.

### Notes

- Do not refactor ahead of need; a practical result beats a perfect one. Do it as a thin slice with the golden-export comparison as the safety net.
- Related: W-0021 (precedence config), W-0029 (Dead & Company: new acts and sources by config only), W-0030 (ISO 25010 maintainability and portability).

- Refined 2026-12-07 (sub-agent review): The configured-source part is done by W-0046 (ADR-0019). Left: act mapping per source, and the source names in `src/queries.py` and `src/songs.py` (with W-0021). A persistence abstraction stays out unless the owner states a need.
- 2026-12-10: the owner did not follow the open question. It was whether to hide SQLite behind an interface so another database could be swapped in. Decision: no, nothing needs it. The persistence acceptance bullet is dropped. What remains is moving the jerrybase `jb-<n>` song id scheme out of `src/songs.py` and source names out of `src/queries.py`.

---
- From the slice 3 code review: `build_month` calls deadlists directly and a new source needs an edit there; make enrichment sources a list with a common call and a failure that is recorded, not fatal. Persistence: `populate.py` and `queries.py` use `sqlite3.Connection` directly. Deadlists now records its skips in `unattached` and a failed page no longer aborts the month.

## W-0037

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

Slice 3: deadlists is loaded as a second setlist source for the May 1977 shows, with per-field precedence in YAML config, and any setlist difference from jerrybase is a recorded conflict, not an overwrite.

### Context

Fixtures exist in `tests/fixtures/deadlists/`. Depends on W-0021 (precedence config). Note: the architecture pass (W-0036) follows this item, so keep the second adapter simple and let W-0036 extract the interface.

---

## W-0038

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

A run starts from the committed `data/` files, adds what it fetches, and writes `data/` again, so earlier months are never lost, and an unchanged rerun produces byte-identical files.

### Context

ADR-0011 makes the committed files the stored state. `scripts/populate.py` currently deletes the database and loads one month, so each live run replaces the data. Found in the 2026-12-06 backlog review.

### Acceptance

- `load_data(conn, dir)` reads every `data/*.csv` back into an empty database (all tables, original ids kept).
- Round trip test: export, load, export again gives identical files.
- Test: load May 1977 from `data/`, add a different month from saved fixtures, export; both months are present.
- `scripts/populate.py` uses it, so a live run for a new month extends the data. Rerunning a month changes nothing.
- The run log stays outside the byte-for-byte comparison (see slice 5).
- W-0031's untested late-found second show case gets a test here or a follow-up item is added.

- Done 2026-12-06. `import_all` in `src/export.py`; `scripts/populate.py` restores `data/` first. Tests in `tests/test_data_files.py` and `tests/test_pipeline.py`: export, import, export is byte-identical; the committed `data/` round trips unchanged; reloading a dataset on restored files changes nothing. Live run 47596067388 (June 1977) restored 1854 rows, added 4 public shows (the other June rows are Private and skipped), 23 events in all, and the rerun was identical. The venue comparison (W-0007) and the late-found second show test remain open.

- Done 2026-12-06. `src/sources/deadlists.py` (year list, setlist parse, venue and location facts), wired into `build_month`. A date attaches only when it has one event and one deadlists show; otherwise it is skipped with a reason. A page whose song count differs from its stated total is not loaded. Live run 47598340386: 19 May shows each got a deadlists setlist (42 setlist versions with June), 5 venue conflicts recorded, none skipped. Precedence between the two setlists is still W-0021; queries use a fixed source order until then.

- 2026-12-06 smoke slice: `src/queries.py` (`per_decade`: most and least played, affinity as pair lift, anti-affinity as lowest lift, segue pairs left out, one setlist per event) runs inside `populate` and writes `queries.json`. Songs are normalised names until W-0032; source order is fixed until W-0021. The numbers have not been judged, only that the pipeline runs end to end and repeats. W-0027 stays open for the real definitions, thresholds and checks.



## W-0039

status: active
created: 2026-12-06
updated: 2026-12-06

### Outcome

A run makes no request whose answer it already holds. Each source has a written rule, backed by the spike below, for how the pipeline tells a fetch is unneeded, and the pipeline applies it before the HTTP call, not only at load time. A second run over unchanged input makes only the requests the rules say are needed (counted and logged), and still finds new shows, new recordings and changed pages.

### Context

The user asked for deduplication on the fetch side, not only on load, and to investigate how to tell a fetch is not needed. Today `src/fetch.py` honours Cache-Control and sends If-None-Match or If-Modified-Since, but its cache lives in `build/` and is lost between runs, so every weekly run repeats every request.

Spike (run 47606543532, `scripts/explore_revalidation.py`, report in the run artifact) found:

- **No source gives a validator.** jerrybase pages: `Cache-Control: max-age=0, private, must-revalidate`, no ETag, no Last-Modified. deadlists: no validators and no Cache-Control. archive.org item metadata and search: no ETag or Last-Modified; search is `no-cache`. A conditional request cannot return 304 anywhere, so persisting the HTTP cache would not save requests.
- **No sitemap** on jerrybase or deadlists (404), so there is no per-page change date.
- **archive.org can be queried in bulk.** One advancedsearch for `collection:GratefulDead AND date:[1977-01-01 TO 1977-12-31]` returned 421 items with `identifier`, `date`, `addeddate`, `publicdate` in one request, replacing the per-date search (about 60 requests per year). `addeddate:[<last run> TO ...]` lists only items added since a date (499 in 2026 so far), so a weekly run can ask what is new in one request.
- The year lists (jerrybase, deadlists) are one request per year and list every show, so the set of known shows is found cheaply.

### Notes

Rules to test, in order of cost saved (the pipeline decides from its own stored data, so the ledger lives in `data/`, ADR-0011):

1. Skip an archive.org item metadata request when the identifier is already in `recordings`. Items can be edited, so recheck a rolling share of stored items each run (a rule set by age, recorded in config).
2. Replace the per-date archive.org search with one query per year and, on later runs, one `addeddate` query since the last successful run. Check the 1000-row limit and paging for 1960s to 1990s years.
3. Skip a jerrybase event page or deadlists show page when the show is already stored with a setlist and its content hash; recheck by age on a rolling schedule, because neither site signals change. New shows always fetch.
4. The year lists are always fetched (one request each) and drive 3.
5. Record a fetch ledger (url, fetched date, content hash) in `data/` so a restart or a fresh runner knows what was fetched; log requests made versus skipped per source.

Risks: a rule that skips too much hides an edited page; the age-based recheck bounds that, and a test must show a changed page is found within the recheck period. Not yet probed: archive.org `item_last_updated` or `updatedate` as an edit signal. Follows `remote-client-etiquette`: obey server signals first; absence of signals is why these rules use our own data.

**Progress (rules 1 and 2 done).** `archive_org.search_year` (paged year query) replaces the per-date search, and a recording already stored is not requested again (`known`). Live run 47606969228 over all of 1977 against the committed data: archive.org requests 475 -> 2, `data/` byte-identical, rerun/restart/query checks OK. 421 items in the year index, 415 stored; the 6 others are dated on days with no loaded event and are not examined (W-0028, archive-only dates). Known limit: a skipped recording is not re-attached if a late-found second show changes its attachment (W-0022 and the rolling recheck, rule 1). Still to do: rule 3 (jerrybase event pages 73 and deadlists show pages 62 per year still fetched; needs the stored-show check, the ledger and the age recheck, and a way to rebuild the event for archive matching from stored data), rule 4 is already true, rule 5 (ledger, per-source skipped counts; made-request counts per host are logged).

Depends on W-0033 for batches (the ledger and the batch checkpoint can be one record). Do before W-0022 and W-0024.

**Progress (rule 3 done):** `src/recheck.py` holds the stateless rolling recheck (`recheck_weeks`, default 8, in `config/acts.yaml`): a stored page is re-fetched when its hash bucket is due that week, or when its date has a recording new to the DB. `Fetcher(reuse_for=3600)` stops repeat URLs within a run. Live run 47608426161 (1977, all months, over committed data): requests archive.org 2, jerrybase 12, deadlists 12 (was 475/73/62); `data/` byte-identical; idempotency OK. Rule 5 (fetch ledger) is deferred: the stateless recheck covers the need without new state. Remaining before done: since-last-run `addeddate` query (W-0028).

---

## W-0040

status: needing_refinement
created: 2026-12-06
updated: 2026-12-07

### Outcome

A selected source's local dataset is staged as delivered and loaded through the configured connector pipeline, and a repeat seed gives the same stored rows and exports.

### Context

`data/` holds 35 pinned copies; `Claude-investigation/reports/REPO_INDEX.md` indexes 418 repos. Spike W-0042 compared two datasets with our loaded data. The owner corrected the method (2026-12-06): compare source data with source data, not with the canonical data, and cover every candidate dataset, not two. Each source is first read into its own staged tables exactly as delivered; conforming to the canonical store comes after, through the universal event id (W-0043). A date a source adds is included if it is a concert and its setlist does not repeat another date's. A repeated setlist is flagged: gdshowsdb has none across 2,006 dates, deadlyarchive has one pair (1981-02-17 and 1981-03-04). Two deadlyarchive 1977 dates are Terrapin Station studio outtakes at Sound City, not concerts. Plan: a local reader and a remote reader per source returning the same normalised dataset; config picks one. Steps: config schema, one source end to end (local reader, test on a fixture, seed run, idempotency check), then the remote reader, then the next source. (Added on main as W-0014; renumbered because that ID was already used.)

### Notes

- Refined 2026-12-07 (sub-agent review): Split: the local reader is W-0047 (ready). Loading into the shared store depends on W-0043 (identity) and W-0021. Switching to the origin is a configuration change only after both readers exist. Owner questions: which sources are retained, and whether each dataset's licence allows its use (see `Claude-investigation/data/README.md`).

---

## W-0041

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

`github-datasources/` holds an audit of public GitHub repos with Grateful Dead and related-band setlist data: a CSV index, a readable index with completeness and authorship findings, and an analysis-ideas document.

### Context

Requested outside the build order. Documentation only; nothing is ingested. Discovery was rate-limited, so the index is broad, not exhaustive.

### Notes

Originally W-0014 on the audit branch; renumbered during the merge because main already used that ID.

Follow-up candidates, not scheduled: fork the repos listed in REPO_INDEX §7, and check W-0007 source choices against the lineage map. A second wider sweep added 30 repos and three new upstream sources.

---

## W-0042

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

A written result in `learnings.md` says, for gdshowsdb and deadlyarchive-data over 1977, which of our tables each fills, how each keys shows and songs, how far each agrees with the 1977 data already loaded, and where each is weak. It is read-only: nothing is written to the database.

### Context

Discovery for W-0040. `scripts/explore_local_datasets.py` compares both datasets with `data/`. Findings are in `learnings.md` (2026-12-06, local datasets).

### Notes

Done. W-0040, W-0021 and W-0028 can now be refined from the findings.

---

## W-0043

status: done
created: 2026-12-06
updated: 2026-12-14

### Outcome

An event's id is derived, not stored: the date plus which show of the day it was (1 for the first or only show, then 2, 3 in order). Each connector derives that id from its own markers or refuses the record with a reason; no random id and no lookup table. Stored show numbers run 1..n on every date, and a repeat load keeps rows and exports.

### Context

Today our show number is copied from the jerrybase link suffix. In the jerrybase 1970 list, `19700107-02` appears with no `-01`, so the suffix is jerrybase's own order among that day's events, not "the Nth Grateful Dead show of the day" as ADR-0004 says. gdshowsdb numbers multi-show days from 0; deadlyarchive has no number. The same string in two sources is not assumed to mean the same thing. If adopted this replaces the show-number part of ADR-0004.

### Notes

Needs discovery across all candidate datasets before design. Duplicate guard: the same ordered setlist on two dates is flagged.

- First slice done 2026-12-07: every event has a stored UUID (`events.event_id`, kept through export, import and reload); `event_lookup` is committed in `data/` and filled with `own_event` / `date_match` rows, never remapped. Dependent tables are still keyed by date and show number. Open: the shared_reference, single_show_date and multi_show_date rules with evidence, unmatched ambiguous references, repeated-setlist flag.
- Audit 2026-12-13 (ADR-0017 is accepted but not built; this item builds it). Found in the current lookup: `record_lookup` inserts with `INSERT OR IGNORE` on (source, reference), so a reference that sits on two events keeps one, chosen by sort order, and the other link is dropped silently; `evidence` is empty in every row; `match_rule` is mislabelled because `date_match` sorts before `own_event`, so jerrybase's own event pages are labelled `date_match`. W-0058 proposes removing `event_lookup`; decide which item wins before building either.
- Refined 2026-12-07 (sub-agent review): ADR-0017 accepted 2026-12-07; the lookup table is committed under `data/`; id is a random UUID (agent default, owner can revisit). First slice after that: migrate stored events and dependents, keeping ids through export, import and rerun. Matching rules and repeated-setlist handling follow as separate slices.
- 2026-12-14: refined by the owner's decision (2026-12-13): each source derives the core id instead of a lookup table mapping to random UUIDs. Supersedes ADR-0017's UUID and `event_lookup`; the earlier notes on the lookup table no longer apply.

- 2026-12-14: Done on PR #10 (ADR-0026). jerrybase derives the show of the day; schema v4 drops `event_id` and `event_lookup`. An independent review failed the first build: 184 events that only date-level sources recorded sat beside the real show of their date, mostly as show 1, so a live run would have split those shows. They are folded into the real show (`src/detach.py`), one event no source recorded is removed, and `data/` is rebuilt from main's data by the two scripts in one pass (a second pass changes nothing). Invariants now check that every event holds a record and that each stored jerrybase page's number is its place among the date's pages. 2,362 events.

---

## W-0044

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

The pinned datasets are inventoried as delivered and 22 of them are compared with each other, source against source, giving evidence for how sources identify shows, which dates are only in one source, and where setlists repeat.

### Context

Redo of W-0042 on the method the owner set: source data against source data, every candidate dataset. `scripts/inventory_datasets.py` and `scripts/compare_sources.py`; findings in `learnings.md` (2026-12-06, source against source). ADR-0017 (Proposed) follows from it.

### Notes

Done for dates, show identifiers and repeated setlists. Not yet compared between sources: song titles, venues, 1959 to 1964, SQL dumps and the DeadBase OCR text. Those belong with W-0040 refinement.

---

## W-0045

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

The architecture (connector per source, common stage, upsert load) is documented in `docs/architecture.md` and ADR-0018. Source-specific details are on per-connector pages in `docs/connectors/`; core documents hold only a brief summary and links. Documentation contains no counts or data values.

### Context

Owner's model: sources feed connectors that check, clean and transform; the output goes through check, deduplicate and stage, then an upsert load. Numbering and naming complexity belongs to each connector. ADR-0017 was rewritten to match and its data counts removed.

### Notes

Older logs (`learnings.md`, `PROGRESS.md`) still carry counts as dated records; they are history, not reference documentation.


---

## W-0046

status: done
created: 2026-12-06
updated: 2026-12-06

### Outcome

The core runs connectors chosen in `config/sources.yaml` through a port it owns, and imports no source module. A fake connector runs through the pipeline with no core change, and a test fails if a core module imports `src.sources`.

### Context

The pipeline imported each source by name, so the architecture in ADR-0018 was documented but not true of the code. ADR-0019 records the design.

### Notes

Open: the `local` reader (W-0047, ADR-0016); act-mapping fields for one source still sit in `config/acts.yaml`. Live run 47763667968 (1977, all months, over committed data): `data/` byte-identical, rerun and restart checks OK.

---

## W-0047

status: ready
created: 2026-12-07
updated: 2026-12-07

### Outcome

A source's connector can be configured with `reader: local`: it reads a saved file from a configured path and returns the same normalised batch shape as the remote reader, keeping the source reference. Offline tests on a fixture show it, and a `remote` entry still works unchanged.

### Context

ADR-0016 and ADR-0019. The registry accepts `reader: local` but every factory rejects it. Split out of W-0040 by the sub-agent review. It does not claim a safe load into the shared store; that waits for W-0043 and W-0021.

### Notes

Pick one source with a pinned dataset to prove it; the choice is an implementation decision.

- First slice done 2026-12-07: gdshowsdb connector with `reader: local` and a `path` option, offline fixture tests, registered in `config/sources.yaml` with no core change. Seed run 2026-12-07 with a throwaway script (deleted): events created only for dates with one gdshowsdb show, existing events and ids kept. Coverage check built (`src/coverage.py`, reference in `config/coverage_reference.yaml`); results in PROGRESS 2026-12-07. Second connector: deadlyarchive (two CSV files). Open: a path to read the web sources from saved files, and further dataset connectors (one per schema).

---

## W-0048

status: needing_refinement
created: 2026-12-10
updated: 2026-12-10

### Outcome

When a source republishes a corrected setlist, the catalogue states which version is current by an explicit rule, and a test covers two versions from one source.

### Context

Split out of the archived W-0022 (ADR-0022). Setlist versions are kept by content hash and `src/queries.py` picks the highest hash, which is arbitrary. With no change history in the data, the rule must come from the load order or a stored marker, not from time stamps in rows.

### Notes

- Decide the rule first (for example, the version from the latest load wins), then record it in an ADR.

---

## W-0049

status: ready
created: 2026-12-10
updated: 2026-12-10

### Outcome

A test fails if any code outside `src/fetch.py` sends HTTP (any `httpx` call or client use, including `src/sources/` and `scripts/` other than the single place that builds the fetcher's client), and the explore scripts use the fetcher.

### Context

Found by the W-0030 review: the guard in `tests/test_fetch.py` checks only `httpx.get(` in `scripts/*.py` and `src/*.py`.

### Notes

---

## W-0050

status: ready
created: 2026-12-10
updated: 2026-12-10

### Outcome

Every `INSERT OR IGNORE` in `src/db.py` and `src/songs.py` is either on a key that includes the value, or has a test showing that a changed non-key column is recorded as a conflict and not silently dropped.

### Context

W-0030 review: `db.py` event_lookup, acts, songs, setlist versions and performances rows keep the first row on a key clash.

### Notes

---

## W-0051

status: needing_refinement
created: 2026-12-10
updated: 2026-12-10

### Outcome

Queries show songs by name, not by the `#jb-<n>` key, and lift rankings are not dominated by pairs seen in two shows.

### Context

Seen on the saved per-decade output from the committed data (W-0027 gate 2): top songs print as ids, and the highest lift pairs are rare songs that co-occur twice. Needs a decision on the minimum support for affinity.

### Notes
- 2026-12-13: phase-1 condition 10 needs the verification queries' output saved from the committed data with the commit it came from, and a test that fails when it is stale (W-0030 check, 2026-12-13).

---

## W-0052

status: needing_refinement
created: 2026-12-11
updated: 2026-12-11

### Outcome

After the full 1965–1995 populate finishes, the complete data is on `main` through the pull request from `slice/change-over-time`, the leftover `data/populate` branch no longer exists, and `data/runs.csv` holds no batch markers.

### Context

Populate legs now commit `data/` onto the branch the run started from (ADR-0023), so the data accumulates on `slice/change-over-time`. An earlier leg also pushed to a separate `data/populate` branch before that rule changed. The chain dispatches itself against `slice/change-over-time`, so that branch must not be deleted until the last leg succeeds.

### Notes

- Wait for the last leg to succeed, then merge PR #8 and delete `data/populate`; keep the slice branch until then.
- Check that the committed data matches the last leg's artifact, and that the legs after the rule change committed onto the slice branch.
- Later runs started from `main` commit straight to `main`, with no PR.

Update 2026-12-12: the last leg of the 1965–1995 chain succeeded (run 48924458412) and `data/runs.csv` holds no batch markers or `partial` rows. PR #8 is open, its checks pass, and merging waits on the required review. `data/populate` still exists. Open questions found in review, not resolved: `data/runs.csv` holds a single run row rather than one per leg, and its run id is not the id of the last leg; the coverage check reports more setlist entries than the published total and a number of events with no setlist, which has not been investigated.

---

## W-0053

status: done
created: 2026-12-11
updated: 2026-12-21

### Outcome

The static site in `docs/` is live on GitHub Pages at the repository's Pages address, and a push to the chosen branch redeploys it with no manual step.

### Context

The owner wants a user interface published to GitHub Pages, starting with the simplest page (ADR-0024). Discovery: Pages from a branch serves only `/` or `/docs`; the page is in `docs/` with `.nojekyll`. Free for a public repository. The site is plain files, so any data it shows must be a file in the repository and small enough to load in a browser (see W-0054). A custom domain is not needed. Open: whether to allow Pages on the slice branch now or wait for the merge. A placeholder page is in `docs/index.html`. The owner sets Settings, Pages, Source to Deploy from a branch, the chosen branch, folder `/docs`, once (the workflow token cannot). Any branch works, so it does not wait for the merge.

### Notes
- 2026-12-21: Complete: the site is live at https://davidamitchell.github.io/Dead-Catalogue/ (HTTP 200, checked 2026-12-21), and .github/workflows/pages.yml deploys on every push to main and the phase 2 branch (ADR-0029). Groomed under the owner's 2026-12-21 ask.

---

## W-0054

status: done
created: 2026-12-11
updated: 2026-12-21

### Outcome

The site shows at least one chart or table made from the published data, such as shows per year, with the data loaded in the browser from a file small enough to load quickly.

### Context

First step beyond the placeholder. The full exports are large, so the site needs a small extract. The extract is made by the pipeline, not by hand.

### Notes

Discovery: the committed `data/` is tens of megabytes, which is too much for a page to load, so the site needs derived files (for example shows per year, top songs per decade, the per-decade queries already in `src/queries.py`). The existing queries run in under a second on the full data, so an extract step is cheap. Open: where extracts live (a `docs/data/` folder written by the pipeline), how to keep them deterministic (same rule as the exports), and which charting approach (plain SVG, or a small library loaded from a CDN; a library needs an ADR as a new dependency). Doc rule: the docs hold no counts or data values, so the extracts must not be quoted in prose.
- 2026-12-21: Complete: the live site has 15 view pages built from extracts written by `python -m src.main site` (ADR-0029). Groomed under the owner's 2026-12-21 ask.

---

## W-0055

status: archived
created: 2026-12-11
updated: 2026-12-21

### Outcome

A short written list of the explorations worth building (graphs, charts, patterns, ways to find insight in the data), each with the question it answers and the data it needs, chosen with the owner.

### Context

The owner wants to think about visualisations and ways to find patterns once the simplest site works. This is the analysis phase that the Guiding Policy keeps out of phase 1; it needs the policy revised when work starts.

### Notes

Candidate explorations from what the data already holds (to be chosen with the owner; none are built):

- Shows per year and per venue or state (touring over time).
- Song frequency and first and last play by year; how a song's play rate changes.
- Songs that run together (segue pairs) and how that changes by decade; the per-decade queries already exist.
- Setlist length and set structure over time.
- Debut and retirement of songs; gaps between plays.
- Recording counts per show (how well each show is covered by tapes).
- Where sources disagree (the conflicts table): a view of data quality by source.
- Last.fm popularity against how often the band played a song (needs W-0056).

Known weak spot before charting: songs show as `#jb-<n>` ids and rare pairs dominate lift rankings (W-0051), so naming songs comes first.
- 2026-12-21: Archived: replaced by the phase 2 views (W-0059 onward), the chart-type study W-0104 and the design studies W-0106 to W-0113. Groomed under the owner's 2026-12-21 ask.

---

## W-0056

status: needing_refinement
created: 2026-12-11
updated: 2026-12-11

### Outcome

Last.fm is assessed as a source: what it offers about the Dead (listening counts, tags, similar artists), its terms of use and rate limits, and whether it fits the connector rules. The result is a decision to build a connector, or a recorded reason not to.

Acceptance: the owner can read one page that says whether Last.fm data may be stored and published in this public repository, with the exact clauses quoted, and what a connector would load.

### Context

The owner asked whether Last.fm can be integrated. It describes listening, not live shows, so it would add a different kind of fact from the current sources, not another show record. It needs an API key kept as an environment secret.

### Notes

Discovery 2026-12-11 (web search of the API Terms of Service; the build environment cannot reach last.fm, so the full text and the API pages are not yet read):

- Use is licensed for non-commercial purposes only. If the project's use is in doubt, the terms say to ask Last.fm.
- The licence is "temporary and restricted to a small portion" of the data, with a Reasonable Usage Cap of 100 MB in total. Use, storage, publication or distribution above the cap is prohibited.
- Last.fm sets rate limits at its sole discretion and forbids circumventing them. The number is not in the text found.
- Consequence: this project commits its data to a public repository, which is storage and publication. Last.fm data would have to stay small (well under the cap), or be fetched and shown without being committed, or not be used. That is a licensing call for the owner, not an engineering one.
- Correction (owner, 2026-12-11): the wanted data is the owner's own listening history (their scrobbles), not global Last.fm data. The per-second rate is not needed up front: the client obeys the server's signals (status codes, `Retry-After`, rate-limit headers) per `remote-client-etiquette` and ADR-0010. The owner will check the API access. It would also be normalised, and only a small extract goes to the web page.
- Terms read in full 2026-12-14 (https://www.last.fm/api/tos): API use other than scrobbling needs an active Pro account; temporary caching and display are licensed for small non-commercial personal projects; no permanent or static copy; 50 MB usage cap; 2 requests per second averaged over five minutes and 50,000 per month; attribution logo required. W-0067 records how the site applies them.
- Open: the full terms text, whether the cap counts only stored data, and which fields exist (artist and track listener and play counts, top tags, similar artists are the expected ones). A spike needs an API key from the owner as an environment secret.
- Fit: Last.fm names are typed by users and are not Grateful Dead show data, so it would be lower trust and would need its own precedence and matching rules (W-0043), not a show-level connector.
- Spike result 2026-12-11 (run of `lastfm-spike`, success): the repository secrets work. Recent tracks, top artists, artist info and track info all returned HTTP 200 with JSON. Recent tracks and top artists are paged (`page`, `perPage`, `total`, `totalPages` under `@attr`); recent tracks carry track, artist, album, date and mbid. The artist-tracks method returned a JSON error body for the Grateful Dead query, so it is not usable as called. No rate-limit or `Retry-After` headers were seen on any response, so pacing relies on the 1.5 second host floor (ADR-0010) and on reacting to status codes. Next: decide the licence question, then design a normalised store for the owner's scrobbles.

---

## W-0057

status: needing_refinement
created: 2026-12-11
updated: 2026-12-11

### Outcome

A populate run makes the fewest remote requests that still give a complete, current show catalogue, and the investigation below says which of the options is worth building.

### Context

The catalogue is of shows: setlists and the facts about each show. Recordings are out of scope (owner, 2026-12-11), so `archive_org` is disabled in `config/sources.yaml`. A 403 from jerrybase failed a whole chain, and each leg started with an empty page cache.

### Notes

Discovery only; each needs investigation before any build:

- Persist the fetch cache between legs (`actions/cache` or the artifact). Check the size and what the sources allow us to keep.
- Remote fetching exists to fill gaps in and enrich the local seed (owner, 2026-12-12), so it is never skipped wholesale. Reduce requests only where a show's page is already held and current. Measure what each remote source adds over gdshowsdb and deadlyarchive, show by show, to find shows the local data already covers well.
- Read each source's year index once per run and compare it with what is held, so event pages are fetched only for new or changed shows.
- Recording removal is W-0058.
- Add a duration field to `config/precedence.yaml` if song durations are wanted (deadlists is the known source).

---

## W-0058

status: done
created: 2026-12-12
updated: 2026-12-15

### Outcome

The stored data holds shows only: no recording tables, a reviewed and normalised schema in which each fact of a show is stored once, and every stored file well under GitHub's 100 MB file limit with a size check that fails before a push.

### Context

The catalogue is of shows, not recordings (owner, 2026-12-11). Findings from reading the schema and the data on 2026-12-12; nothing has been changed yet:

- Recordings are still built and stored. They come from two places: the archive_org connector (now disabled, but its earlier rows remain) and the archive links on jerrybase event pages. The tables `recordings`, `recording_facts` and `event_lookup` hold them, the matching rules in `src/matching.py` attach them, and a large share of the `facts` table is the matcher's own `recording_attachment` facts (source `catalogue`). `event_lookup` is mostly recordings; it also holds one row per source page, which can be derived from `facts` and `setlist_versions`.
- `deadlyarchive` and `gdshowsdb` describe shows, despite the name. They stay.
- `performances` is the largest table. It holds one row per song for every source's version of a show's setlist, so a show seen by four sources is stored four times, with `set_label` repeated on each row. The design page says "setlists, one version per source", and ADR-0020 resolves the choice only inside queries, so the build never stores one resolved setlist per show. The owner expected one. This is a gap between the design and the build, and the build did not check itself against the design.
- `facts` is one row per claim per source (event, field, value, source, reference), kept so disagreements are never overwritten (ADR-0009). Its `value` column mixes unrelated fields (venue, location, personnel, tags, show label, and the matcher's recording attachments). An earlier version of this note said some values carry stray quote marks; that was wrong, an artefact of splitting the CSV on commas, and a check with a CSV reader found none.
- 14 CSV files are committed, one per table. The JSON copy was dropped. `data/catalogue.json` had reached 100.67 MB and GitHub rejected the final leg's push.
- Row counts and sizes belong in the investigation, not in the documentation.

### Notes

One item, two parts, done together because the schema review depends on what is removed:

1. Remove the recording tables (`recordings`, `recording_facts`, `event_lookup`), the recording connectors, the matching rules, the matcher's `recording_attachment` facts, the archive links parsed from jerrybase, and the stored recording data in `data/`.
2. Review the whole schema against the pipeline design: what each table is for, why raw per-source setlists are stored beside the resolved one, whether the stored state can hold one setlist per show plus a record of disagreement, and whether `facts` and `performances` can be normalised. Write the result as an ADR before changing tables.
3. Afterwards, if any CSV still approaches the limit, split it by year. Add a size check to the export.

- Audit 2026-12-13, for the schema review: conflicts are derived only for the fields in `SINGLE_VALUED_FIELDS` (hard-coded in `src/db.py`). No source supplies `city` and only jerrybase supplies `show_label`, so in practice only venue and location can conflict, and setlist disagreements between sources are never recorded. The "only event on the date" rule in `src/matching.py` depends on which shows were loaded when the recordings ran (order dependence); removing recordings removes it.
- 2026-12-14: `event_lookup` was removed by W-0043 (derived event id, ADR-0026). This item stays open: the recording tables, recording connectors, matching rules and `recording_attachment` facts are still stored, and the schema review has not been written.
- 2026-12-14: Refined and started on PR #10 at the owner's ask ("Is the removing of the recording tables next?", then on the same PR). Part 1 (removal) first; the schema review ADR (part 2) and the size check (part 3) follow on the same PR. Shows rebuilt without recordings must keep every event, fact (other than `recording_attachment`), setlist and performance.
- 2026-12-14: Part 1 done on PR #10 (ADR-0027, schema v5). Recording tables, the archive_org connector, the matching rules, jerrybase's archive links and the 9,761 `recording_attachment` facts are gone; `scripts/drop_recordings.py` rebuilds `data/` from the earlier files in one pass. Events, setlists, performances and conflicts are byte-identical; no event was held only by recordings. Open: part 2 (schema review ADR) and part 3 (size check).
- 2026-12-15: Done on PR #10. Part 2: setlist variants (ADR-0028) record where sources' setlists differ; only songs and their order make a variant. Schema review written in ADR-0028; per-source setlists stay because raw pages are not kept. Part 3: publish refuses a file over 50 MiB and CI checks the committed files against it; the largest file is 18 MB, so no split. 1,798 of 2,104 shows with setlists have two or more variants; 1,624 of those include an unresolved song name.

---

## W-0059

status: done
created: 2026-12-12
updated: 2026-12-19

### Outcome

Thin first slice (refined 2026-12-18, owner: "quick iterations", "thin slices", "not over testing"). Done when:

1. `python -m src.main site` writes one compact JSON file per view into `docs/data/` from the stored exports, and two builds on unchanged data write identical bytes.
2. (Removed 2026-12-19: the 1 MB file cap. Owner: "modern mobile devised are not as restricted in size and data (I have no data restrictions)".)
3. A Pages workflow builds the files at deploy time and deploys `docs/`; the files are never committed (ADR-0011).
4. The site has a landing page listing each view with the one question it asks, shared styles in light and dark, and a data-notes line on every view.
5. At least one view (the first slice of W-0064, surprise) loads on the deployed site with no console errors.

The monthly additive counts, the window picker, and the remaining shared aggregates below are built by the first view item that needs them, not ahead of it.

### Context

Phase 2 base (owner, 2026-12-12). The stored data is too large for a browser, so each view gets its own aggregate. Every view in W-0060 to W-0067 uses the definitions below; a view item changes a definition only by editing this list.

**Way of working for every view item** (owner, 2026-12-13). Each view follows the `data-visualization` skill (in `.github/skills/`). This backlog does not restate its rules.

1. **Discover first.** Before building, write the skill's design record (its Section 8) for the item's questions. Generate further questions from the data readings (skill Sections 1 and 2). Record the ones kept and the ones dropped, each with a reason, in the item's Notes.
2. **Build variations.** Where the item lists variants, build at least two for its main question: different forms or encodings, behind a toggle on the same data. Show them to the owner and run the skill's reader check (Section 7, step 6) on each. Record which answered the question best and why in the design record. Keep the winner, and keep a runner-up only if it answers a different question.
3. **Test patterns.** A pattern reported from a view is labelled observed, tested against the null model, or conjecture. It is called a finding only after the skill's lineup test (Section 4, step 5) or a check on a period not used to find it.
4. **Verify.** The skill's Section 7 checks are the item's acceptance, alongside the outcomes listed in the item.

**Shared definitions**

- **Show**: one event (`event_id`, date plus show number, ADR-0004). Two shows on one date are two shows.
- **Setlist**: the resolved setlist per show from W-0058: one row per performance with position, set label, segue flag and `song_id`, plus the show's winning source and a completeness flag. W-0058 must store these. A show with no setlist counts in the data notes and nowhere else. "Complete" is as defined in W-0027 (complete from the winning source).
- **Window**: a closed range of whole calendar months. Presets are single years and decades (matching W-0027). A window's counts are the sum of its months' counts.
- **Song**: a `song_id` from the alias table. Rows with no `song_id` are the category "unmatched". Drums, Space, Jam and Feedback are marked as non-song segments in `config/songs.yaml`; views can hide them and they do not count toward positions.
- **Set label**: normalised by a YAML map to Set 1, Set 2, Set 3, Encore, Acoustic set, or "unlabelled". Unmapped raw labels are listed in the data notes.
- **Transition**: song A directly followed by song B within the same set, skipping non-song segments (A > Drums > Space > B is the transition A to B, marked "via segment"). The segue flag is true or false where the winning source records segues, and null where it does not (deadlyarchive records none). Pairs across a set break are not transitions.
- **Co-occurrence**: two songs in the same show; repeats count once per show (W-0027). Stored as per-song show counts plus pairs seen in at least 3 shows; any other pair of songs is zero.
- **Performance and appearance**: a song played twice in one show (a sandwich or reprise) is two performances and one appearance. Frequency views state which they count.
- **Normalised position**: index divided by (n minus 1) within the show and within the set, with non-song segments excluded from n; a one-song set is 0.5.
- **Common song**: played in at least 5% of a window's shows and in at least 10 of them.
- **Expected count (null model)**: the count expected if songs were independent given each song's show count in the window (hypergeometric for co-occurrence, product of row and column rates for transitions). This is the analytic form of the skill's shuffle null that keeps each song's frequency and each show's length. **Deviation** = (observed minus expected) divided by the square root of expected. Views colour by deviation and show lift on demand.
- **Lineup**: the core members of a year = musicians named in the personnel facts (from jerrybase, present for 2,354 shows) of at least half of that year's shows that have personnel facts. A year with no personnel facts has no core set. A lineup change is the first show of a year whose core set differs from the previous year's, refined to the first show where the new member appears. Guests are not core.
- **Phi**: the correlation of two songs' presence across the window's shows (the Pearson correlation of two 0/1 vectors).
- **Data notes**, shown on every view for the chosen window: shows in the data, with a setlist, complete; unmatched rows; and "insufficient data" when the window has fewer than the W-0027 minimum shows.

**Determinism**: no LLM, sorted keys, fixed float rounding (4 decimals), fixed random seeds, no timestamps in output.

**Rendering**: as the `data-visualization` skill sets (Section 6): vector by default, raster only when a measured frame is too slow on the slowest target device; smallest screen first; tap and keyboard as well as hover.

### Notes

Depends on W-0058 for the resolved setlist (see Owner decisions). The thresholds above (3 shows for stored pairs, 5% and 10 shows for "common", 1 MB) are stated defaults kept in one config file so the owner can change them.

Owner decision (2026-12-13): wait for W-0058; W-0059 starts only once the resolved setlist exists.

- 2026-12-18: Refined to the thin slice above and started (owner's go, 2026-12-18). The original six-point Outcome is in git history; its definitions stay below for the views that need them. The Pages workflow replaces ADR-0024's deploy-from-branch (ADR-0029).
- 2026-12-19: Slice outcome met on PR 11: the site build writes one file per view and two builds match byte for byte (test_the_view_file_is_byte_identical_across_builds); the Pages workflow builds and deploys them, deploying from the PR 11 branch too; the landing page lists each view; Oddities and every later view load on the deployed site.

---

## W-0060

status: done
created: 2026-12-12
updated: 2026-12-22

### Outcome

A song walker on the site. Done when, for a chosen song and window:

1. It lists the songs that precede and follow it, by transition count and deviation, with segue share. Clicking a neighbour walks on. START and END are pseudo-songs for openers and closers.
2. It lists common songs that never follow it (zero observed transitions while both are common) whose expected count is at least 3, so a zero means avoidance and not rarity.
3. Given two songs, it shows the most plausible chain between them, up to 10 transitions long: shortest path with edge weight minus log P(B given A), using only transitions seen at least twice in the window.
4. For a year, it shows the real show whose setlist is most typical: the highest mean log-probability per transition under that year's first-order model (add-0.5 smoothing), at least 8 songs long.
5. Tests on a toy corpus confirm neighbours, the never-follows list and the shortest chain.

Variants for the walker: a centred node-link (ego network), a word tree of what precedes and follows, and paired flow bars in and out.

### Context

Phase 2 (owner, 2026-12-12). The setlists read as a first-order Markov chain over the song vocabulary. Definitions are in W-0059.

Depends on W-0059.

### Notes

Not in scope: a synthetic "most typical" setlist, and the travelling-salesman idea (shortest plausible show through a chosen set of songs). Each can become its own item if wanted.
- 2026-12-19: Parts 1 and 2 built as W-0059 iteration 3, "Song walker": for a song, what comes before and after it within a set (count, ratio to chance, segue share, via segment), walk by tapping a neighbour, and the songs it never goes to although chance expects at least the configured count. The null keeps each song's traffic within its decade and kind of set (first, second, encore, other), so set place and era do not make false avoidances; slot within the set is not in it yet, so two closers count as avoiding each other. One form only (paired bars); the word-tree and ego-network variants, the chain between two songs and the most typical show are not started.
- 2026-12-22: Audit 2026-12-22 (fresh agent, against code and data, not Notes): parts 1 to 3 are built for the whole catalogue but have no window; part 4 is met; part 5 lacks tests for never-follows, the chain and the neighbour lists. The window picker moves to W-0134 and the tests to W-0135. Complete.

---
- 2026-12-19: points 3 and 4 built on the walker page over the whole catalogue: the likeliest chain is found in the browser from the transitions file; the most typical show of each year is scored against the year's other shows (its own transitions left out, so a thin year such as 1975 cannot let a show vouch for itself) and lists the year's show count.
- 2026-12-19: Worked before it was refined or started, so not tracked as it happened; recorded after the owner asked that all work go on the backlog first. What is built, read from the notes above and the test names: points 1 to 4, over the whole catalogue rather than a chosen window. Not met: no test for the never-follows list or the chain (point 5; neighbours and the typical show are tested); one form only, so the variants are not built.

---

## W-0061

status: done
created: 2026-12-12
updated: 2026-12-24

### Outcome

The repertoire as an ecosystem on the site. Done when:

1. **Lifelines**: one row per song (searchable, sorted by debut), a tick per performance, debut and last play marked, and bust-outs highlighted. A bust-out is a play after at least 100 shows with a setlist that lack the song; a debut is never a bust-out.
2. **River**: the 40 most active songs of the full span as bands over time, the rest as "other", with lineup changes (W-0059) marked.
3. **Footprint** per year: repertoire size, effective number of songs (exp of the Shannon entropy of performance shares), and turnover (1 minus the Jaccard overlap with the previous year's song set).
4. **Survival**: Kaplan-Meier curves for time from debut to last play, censored at the last show in the data, and the distribution of gaps between plays.
5. Each measure has a toy-data test.

Variants: the river as a stream graph or as small-multiple area charts by song family; lifelines sorted by debut or clustered by co-occurrence.

### Context

Phase 2 (owner, 2026-12-12). Songs read as species, the repertoire as a population. The river's band widths use activity instead of a "played at least N times" threshold: each play adds 1, which decays with one half-life equal to the median gap (in days) between consecutive plays of the same song across the whole span, fixed per build. The footprint's repertoire size is the plain count of distinct songs played that year.

Depends on W-0059.

### Notes

- 2026-12-18: Lifelines built first as a thin slice (W-0059 iteration 2, "Repertoire"): a song by year heatmap coloured by share of the year's shows, sorted by first play, shows played or longest gap, with search and a per-song detail (first, last, shows, longest gap). A heatmap per year replaces a tick per performance so all songs fit one screen. Bust-out marks, river, footprint and survival are not started.
- 2026-12-19: Design record for lifelines ("Repertoire"), written after the build for the same reason as the W-0064 record.
  1. Question: which songs were in rotation when, and which came back after the longest absence (trend, look up, find outliers). Changes what the reader does: which eras of a song to look into.
  2. Mode: explore.
  3. Reading and unit: population (songs appear, persist, disappear); unit is the song by year. Rejected: event sequence (no order needed here).
  4. Form and encodings: song by year heatmap, rows by position, years by position, share of the year's shows as one-hue colour (square-root scaled to spread low shares; legend states five steps). Heatmap chosen over a tick per performance so every song fits one screen; trade-off: within-year timing is lost.
  5. Null model: share of the year's shows normalises by exposure. The longest-gap sort has no null yet: a rarely played song has long gaps by chance, so the top of that sort mixed real returns with rare songs. Fixed 2026-12-19: the sort ranks by the chance of a gap that long if the song's plays fell at random among the shows from its debut on (union bound), shown in the detail.
  6. Interaction: sort (first played, most played, longest gap); search, with Enter selecting the first match; tap a row for first, last, shows and longest gap.
  7. Checks: encoding on a fixture (per-year counts and gap test): passed. Rendering light, dark, phone: passed. Data reconciliation of row totals: pending. Reader check: pending.
  8. Gaps: no durations; a gap counts shows with a setlist, so missing setlists can lengthen a gap.
  9. Disclosure: not personal data.
- 2026-12-19: Independent critique (data-visualization skill) passed it with fixes. Done: the longest absence is drawn on each row; a ranked list of the current order is the table view and the touch and keyboard path; the sort and copy say "longest absence for its rate" and state that the even-spread null ignores eras, so a high rank is a conjecture; low-share colours raised to a visible floor; empty search message; redraw on theme change. Open: an era-aware null for absences, low-sample years (1965, 1975) not marked, view state not in the URL.
- 2026-12-21: W-0122 corrects the "spread evenly" wording this item's 2026-12-19 critique fix brought in.
- 2026-12-22: Audit 2026-12-22 (fresh agent, against code and data, not Notes): part 3 met; part 1 is a heatmap per year, not a tick per performance, and bust-outs are not marked on it (W-0136); part 2's river sizes bands by plain yearly counts, not decayed activity (W-0131, a fix); part 4 measures censored songs to their last play, not to the last show in the data (W-0132, a fix); part 5 lacks river and lifeline tests (W-0135). Stays active until W-0131 and W-0132 land.
- 2026-12-24: Completed: W-0131 and W-0132 landed. Part 1 bust-out marks stay with W-0136 and part 5 tests with W-0135.

---
- 2026-12-19: points 2 to 4 built as the Turnover page (`docs/turnover.html`, `src/turnover.py`, `src/lineup.py`). The river draws its 40 bands in one hue, two tones alternating, rather than 40 categorical hues, which the data-visualization skill caps at eight; names show on tap and where a band is thick enough. Lineup changes follow the W-0059 definition (shows now carry the musicians from personnel facts). Survival counts a song still played in 1995 as censored; 21% of songs were played only once.
- 2026-12-19: Worked before it was refined or started, so not tracked as it happened; recorded after the owner asked that all work go on the backlog first. What is built, read from the notes above and the test names: lifelines as a heatmap, river, footprint and survival. Not met: bust-out marks (point 1); no test for the river (point 5); the river uses yearly share, not decayed activity; variants not built.

---

## W-0062

status: done
created: 2026-12-12
updated: 2026-12-22

### Outcome

Affinity and suites on the site. Done when:

1. For a window, a matrix of the window's 100 songs with most shows (non-song segments excluded) is coloured by co-occurrence deviation (W-0059). Rows are ordered by hierarchical clustering (average linkage on 1 minus the phi correlation, ties broken by `song_id`), so clusters show as blocks. A toggle applies the A3 segue exclusion (`segue_share`, W-0027).
2. Suites are listed: runs of 3 or more songs adjacent in the same order within a set, in at least 5 shows of the window, with how often each link is a segue.
3. Returns are listed: songs played twice or more in one show, with the songs between and how often.
4. Tests on toy data find a planted pair, a planted avoidance and a planted suite.

Variants: the reordered matrix against a node-link view coloured by community; suites as an arc diagram over one show against a ranked list.

### Context

Phase 2 (owner, 2026-12-12). W-0027 computes lift per decade as a verification query, and W-0051 fixes its naming and support. This item reuses the W-0027 code and parameters and adds the view, any window, and deviation against the shared null model.

Depends on W-0059; W-0051 first, so song names show.

### Notes

- 2026-12-19: points 2 and 3 built as the Suites and returns page (`docs/suites.html`, `src/suites.py`; settings `suites` in `config/explore.yaml`), over the whole catalogue rather than a window. Only maximal runs are listed; a direct repeat is not a return. Point 1, the affinity matrix, is not built.
- 2026-12-22: Audit 2026-12-22 (fresh agent, against code and data, not Notes): parts 2 and 3 met; part 1 has whole-span and per-decade windows only; part 4 has no planted-avoidance test. The free window picker moves to W-0134, the test to W-0135. Complete.

---
- 2026-12-19: point 1 built as the Affinity page (`docs/affinity.html`, `src/affinity.py`); windows are the whole span and each decade. Colour saturates at the window's 98th percentile of |deviation|. Within a decade, songs from its early and late years show as apart because the repertoire changed; the page says so. Lists of the most together and most apart pairs are the way in on a phone.
- 2026-12-19 (batch review): returns now count a song played again after only Drums or Space (Good Lovin', Lovelight, Alligator sandwiches were dropped as direct repeats); 62 returns.
- 2026-12-19: Worked before it was refined or started, so not tracked as it happened; recorded after the owner asked that all work go on the backlog first. What is built, read from the notes above and the test names: points 1 to 3, over the whole span and each decade. Not met: no test for a planted avoidance (point 4); variants not built.

---

## W-0063

status: done
created: 2026-12-12
updated: 2026-12-22

### Outcome

A slot fingerprint for any song. Done when:

1. For each year, it shows the share of the song's performances that open the show, open a set, close a set, sit mid-set, or are the encore, plus a 10-bin histogram of normalised position within the show (W-0059). Set slots use labelled sets only; the show opener counts for every show.
2. Years with fewer than 5 performances are blank, not zero; songs with fewer than 5 performances in total show a notice.
3. The set-label map and the position function have tests.

Variants: stacked bars per year, a year by slot heatmap, and a ridgeline of position by year.

### Context

Phase 2 (owner, 2026-12-12). Some songs move between slots over their life. Unlabelled shows count toward the position histogram, not toward the set slots.

Depends on W-0059.
- 2026-12-22: Audit 2026-12-22 (fresh agent, against code and data, not Notes): parts 1 and 2 met except that a show whose set is labelled as a partial show does not count its opener as show opener, against the rule that the show opener counts for every show (W-0133, a fix); the 10-bin histogram covers the song's whole life, not each year; part 3 lacks a test of the set-label map (W-0135). Stays active until W-0133 lands.
- 2026-12-22: W-0133 archived with evidence (partial shows' first songs are mostly not openers), so part 1 stands as built; the position histogram covers the song's whole life beside the per-year slot shares, which is how the part's "plus a 10-bin histogram" was read when built. The set-label map test is W-0135. Complete.

---

### Notes

- 2026-12-19: built as the Slots page (`docs/slots.html`, `src/slots.py`). Every set in the data carries a label, so no play is unlabelled. Also lists the commonest songs in each slot, by count, as the way in.
- 2026-12-19 (batch review): positions now leave segments out (W-0059), so a song before Drums closes its set; soundcheck sets are skipped; sets labelled as a partial show count as unlabelled.
- 2026-12-19: Worked before it was refined or started, so not tracked as it happened; recorded after the owner asked that all work go on the backlog first. What is built, read from the notes above and the test names: points 1 and 2. Not met: the set-label map has no test of its own (point 3); one form only (stacked bars), so the variants are not built. A version laid out to the phone rules is W-0092.

---

## W-0064

status: done
created: 2026-12-12
updated: 2026-12-22

### Outcome

Shows compared with each other. Done when:

1. **Show map**: every show with a complete setlist placed in 2D by classical multidimensional scaling of Jaccard distance on its song set (deterministic, coordinates rounded), coloured by year.
2. **Eras**: change points found by PELT with an L2 (mean-shift) cost on monthly song-share vectors from W-0059 (standardised, reduced to the first 10 principal components or all if fewer, penalty d times ln(n) for d components and n months, minimum segment 6 months, months with fewer than 3 shows merged with the next month), drawn on a timeline with the W-0059 lineup changes and the gap in days to the nearest one.
3. **Surprise**: each show scored as the mean minus log2-probability per song under the song shares of the 12 calendar months before its month (add-0.5 smoothing over the vocabulary). Shows with fewer than 10 shows in that prior window get no score; debuts are flagged.
4. Tests: a toy corpus with a planted regime change finds the break within 2 months, and a planted odd show scores highest.

Variants: the show map by classical MDS against a seeded UMAP; surprise as a timeline against a ranked list with each show's unexpected songs named.

### Context

Phase 2 (owner, 2026-12-12). Shows read as documents. Whether the pattern-breaking shows become the new normal a year later is a research question, not a view. It goes to the Research repository if wanted.

Depends on W-0059.

### Notes

- 2026-12-18: Surprise (part 3) is built first, as the W-0059 slice's first view, "Oddities". Finding while building: raw surprise rises with the breadth of the rotation alone, so the view plots excess surprise, the score minus the score expected of a show that follows the prior window's own mix (cross-entropy). A first try used the prior's entropy as the baseline; review showed it left an era bias (smoothing weighs more on thin early windows), so it was replaced. Show map and eras are not started.
- 2026-12-19: Design record for surprise ("Oddities"), written after the build because the data-visualization skill was not in the pinned skills until 2026-12-19.
  1. Question: which shows broke the pattern of the months before them, and with which songs (find outliers over time). Changes what the reader does: which shows to look into or listen to.
  2. Mode: explore; the reader brings their own follow-up questions.
  3. Reading and unit: information source (surprisal of each show against its period); unit is the show. Rejected for this question: network and population (they answer other questions, kept for W-0062 and W-0061).
  4. Form and encodings: strip over time, x date (position), y excess surprise in bits per song (position, zero line marked); ranked list as the second form for the same question and as the table view. One hue; the selected show in a second hue plus a detail panel, so selection is not colour alone.
  5. Null model: a show whose songs follow the prior window's own mix scores the cross-entropy baseline; the plot shows observed minus that. No permutation test yet, so findings are conjectures.
  6. Interaction: hover or tap a show for its unexpected songs; tap for the setlist with each song's surprise; fragments toggle (setlists under the configured length).
  7. Checks: data (scored and shown counts on the page reconcile with the build notes): passed. Encoding on a fixture (hand-computed score and baseline test): passed. Rendering light, dark, phone: passed. Algebra (relabelling or row order leaves marks unchanged): pending. Access by keyboard: partial, the ranked list only; timeline dots are not keyboard reachable. Reader check: pending.
  8. Gaps: no durations or guests, so a high score cannot be split into guest-driven and band-driven. Some songs are unidentified placeholders in the source.
  9. Disclosure: not personal data.
- 2026-12-22: Audit 2026-12-22 (fresh agent, against code and data, not Notes): parts 1 to 3 met (the page plots excess surprise; the specified score is computed underneath); part 4 lacks a planted-odd-show test, moved to W-0135. Complete.

---
- 2026-12-19: owner saw the early years dominate Oddities (45 of the top 50 shows from 1966 to 1971) and chose to rank each show within its era. Oddities now defaults to "For its time": the percentile of a show's excess among full shows within `prior_months` either side (`era_ranks`), shown as the ranked list; the raw bits stay as the other measure.
- 2026-12-19: points 1 and 2 built as the Show map page (`docs/showmap.html`, `src/showmap.py`, `src/eras.py`), adding numpy (ADR-0030, proposed). 1,908 shows placed; 24 eras found. Lineup changes follow the year-core definition, so a mid-year change dates from the next year where the newcomer is core (Vince Welnick shows as 1991-02-19, not September 1990); a per-show definition would fix it. Whether eras line up with lineup changes more than chance is not tested.
- 2026-12-19 (batch review): era rank needs at least `min_prior_shows` neighbours; show map drawn with one scale for both axes. Open: lineup changes are year-granular (a per-show rule would date Vince Welnick to September 1990); untested whether eras line up with lineup changes more than chance; the river uses plain yearly share rather than decayed activity (W-0061 Context).
- 2026-12-19: Worked before it was refined or started, so not tracked as it happened; recorded after the owner asked that all work go on the backlog first. What is built, read from the notes above and the test names: points 1 to 3. Not met: no test that a planted odd show scores highest (point 4); the show map has no UMAP variant.

---

## W-0065

status: needing_refinement
created: 2026-12-12
updated: 2026-12-12

### Outcome

Place and time on the site. Done when:

1. **Place keyness**: for a city, a US state or a country outside the US, a US Census region, or "outside US" (region map in config), the 20 songs most over- and under-played against all other shows in the same window (signed Dunning log-likelihood G2), for places with at least 5 shows.
2. **Calendar**: a year by day-of-year grid, one cell per day, showing 0, 1 or 2 shows.
3. **Runs**: a run is two or more shows on consecutive dates (gap of at most 1 day) at the same canonical venue (W-0068). A two-show run has an opening and a closing night only. Opening, middle and closing nights, and December 31 shows, are compared by G2 against the other run positions.
4. **Space-time cube**: a rotatable 3D view (three.js, pinned locally, no CDN) with the map as the floor and time rising. A tour is a chain of shows no more than 7 days apart, drawn as a thread. The view redraws only on change.
5. Each place shows the window caveat: a place's songs are confounded with the years the band played there.

Variants: the space-time cube against small-multiple maps by era; keyness as diverging bars against a symbol map of one song's over-play.

### Context

Phase 2 (owner, 2026-12-12). Depends on W-0059 and W-0068 (coordinates).

---

## W-0066

status: done
created: 2026-12-12
updated: 2026-12-19

### Outcome

Song length over time on the site: for a song, the median duration per year with the 10th to 90th percentile band, for years with at least 5 timed performances (a performance with a duration from the W-0069 source), with segued performances flagged (their time includes the transition) and performances with an unknown segue flag counted as not segued but marked. Variants: a median line with a percentile band, against a beeswarm of every timed performance.

### Context

Phase 2 (owner, 2026-12-12). Blocked on W-0069: the catalogue holds no durations.

Depends on W-0059 and W-0069.
- 2026-12-19: Done on PR 11 (docs/lengths.html): median with the 10th to 90th percentile band per year, or a beeswarm of every timed performance, for 185 songs with 20 or more times. Segued performances are flagged from the setlist or the track title. Not done: marking performances whose segue flag is unknown, because the setlist model holds no unknown state (deadlyarchive's missing segues read as not segued); the page notes it.

---

## W-0067

status: needing_refinement
created: 2026-12-12
updated: 2026-12-12

### Outcome

The owner's Last.fm listening as a layer on the site. Done when:

1. Scrobbles with artist "Grateful Dead" map to songs by normalised title (lowercase, punctuation, brackets and live suffixes removed) through the alias table, and to a show date when the album name contains one (YYYY-MM-DD, YYYY/MM/DD or MM/DD/YY). A date with two shows maps to the date: both shows show as "date heard", styled apart from heard. Unmapped titles are listed.
2. Views whose marks are songs or shows (W-0060, W-0061, W-0062, W-0064, W-0065) show heard or unheard and play count.
3. **Coverage**: cumulative distinct songs, shows, years and eras heard, over the owner's listening time.
4. **Blind spots**: common songs never heard, and years and eras with no show heard.
5. **Next listen**: the 10 unheard shows with a complete setlist most similar (weighted mean Jaccard, the W-0064 distance) to the owner's most-played dated shows (up to 20; with fewer than 5 the view says so instead), each linked to an archive.org search for its date built in the browser.
6. Tests use a synthetic scrobble file only.

Variants: heard shown by colour against by outline; coverage as accumulation curves against a ranked gap list.

### Context

Phase 2 (owner, 2026-12-12). W-0056 covers Last.fm access (API key and user as environment secrets, the terms of use). Official live releases (Dick's Picks and the like) count at song level only: no release-to-show lookup in this item.

Depends on W-0056, W-0059 and W-0064 (show map). The listening history is data about a person: apply the skill's disclosure step (Section 6, step 7).

### Notes

Owner decision (2026-12-14): the build fetches the owner's scrobbles with the key and user from environment secrets, and the site publishes derived views of them. The owner's listening is his own and public on Last.fm. Conditions from the Last.fm API Terms of Service (https://www.last.fm/api/tos, read 2026-12-14):

- API use other than scrobbling needs an active Last.fm Pro account, held throughout use. The owner confirmed he holds one (2026-12-14).
- Data may be cached temporarily, processed and displayed for a non-commercial personal project. It must be refreshed, and no permanent or static copy may stand in for API access. So scrobbles are fetched at deploy time and never committed. The site shows the date of its last fetch, and raw scrobbles are never offered as a download or feed (clause 4.3.6).
- Stay under the 50 MB Reasonable Usage Cap, an average of 2 requests per second over five minutes, and 50,000 requests per month, with backoff on rate-limit responses (clause 4.4, ADR-0010).
- Show the "powered by AudioScrobbler and Last.fm" logo, linking to the owner's Last.fm user page.

---

## W-0068

status: needing_refinement
created: 2026-12-12
updated: 2026-12-26

### Outcome

Every show is assigned one canonical venue id, through the pipeline. A canonical venue has an id, name, city, state or province code, country, latitude and longitude, the precision of the location as its source states it (building, site, address, approximate, city, county) and the source of each value. At least 95% of shows have a venue id; each other show is listed with one reason: no venue string, or no source names its venue. When two sources put one show at different venue ids, a conflict is derived as for any other field (ADR-0005, ADR-0009), and precedence picks the shown venue (ADR-0020). The state of a show is its venue's state or province code. An ADR, amending ADR-0019 for a venue identity hook like `song_identity`, records where canonical venues and their aliases are stored.

### Context

Needed by W-0065. Venues are free-text facts with variant spellings, and sources disagree (4,017 venue conflicts). The resolved venue comes from precedence (W-0021). A venue alias table maps variants to a canonical venue (name plus city). Coordinates come from a geocoder called through the polite client (ADR-0010) with a cached response. Matches with a score of 0.92 or more are accepted, 0.80 to 0.92 go to a review list, and lower scores are rejected. Only accepted rows are used.

Overlaps W-0007 (venue normalisation) and W-0058 (schema review): an ADR decides whether the venue table is stored state or a phase 2 derived file. Neither that ADR nor this item blocks the phase 1 close-out (W-0030).

Spike (2026-12-20), read from the pinned datasets in `Claude-investigation/data/`:
- The grateful-dead-touring-map dataset (`data/shows-clean.csv`, pinned 59e157d2e7) already canonicalises venues (595 venue ids over 2,357 shows) and geocodes them with precision and source per show: building 1,552, site 566, city 162, approximate 55, address 21. It carries each show's date and its number on the day, so its connector numbers shows the way every connector does (ADR-0026): a review found about 2,355 of our 2,362 shows join that way (2,235 on single-show dates, about 120 more by order on multi-show dates). Joining by the gdshowsdb id it also carries would break ADR-0026 (a source's own reference is not evidence across sources) and reached only 2,011.
- Its venue points come mostly from OpenStreetMap through Nominatim, so the file is offered under the ODbL (share-alike, attribution; about 313 of its venues are from OpenStreetMap and 187 from Wikidata, which is CC0). Geocoding ourselves through Nominatim, as this item first planned, gives the same obligation, so the dataset costs no more in licence terms and saves the geocoding run and the review band (the 0.92 and 0.80 thresholds above are dropped).
- Two other datasets have venue coordinates but cover less and do not fit: deadbot (176 of 595 venues, no licence file) and maximinus (85 of 535, GPL).
- Fit with the pipeline: a local-reader connector for the dataset (ADR-0016, ADR-0018, ADR-0019) supplies each show's venue id as a stored fact with its source (the dataset's venue attributes are per venue, so the ADR decides whether they are stored once per venue rather than repeated on every show's facts); venue identity then follows the song identity pattern (`src/songs.py`): a derived canonical table plus an alias table mapping each source's venue string to a venue id, with curated aliases under the catalogue source and no similarity merging (the rule `src/songs.py` follows). The few shows the dataset does not hold are resolved through the alias table from the other sources' venue strings.

### Notes

Owner decision (2026-12-13): the agent resolves each match in the review band with stated evidence, and the owner spot-checks a sample. Geocoder: OpenStreetMap Nominatim by default (free with caching and attribution), changeable by the owner.
- 2026-12-20: Refined, then reviewed. Not ready until the owner decides: using this dataset replaces his 2026-12-13 choice of geocoding through Nominatim ourselves with an agent-resolved review band (the thresholds in Context are from that plan), and either route makes the published venue data ODbL (OpenStreetMap notice, share-alike). The first Context paragraph describes the earlier plan and stands only if he keeps it.
- 2026-12-26: Canonical venues also feed venue home pages (W-0091) and indoor or outdoor (W-0101), and could give states cleanly (W-0144). The other resource home pages are W-0142 to W-0146, next phase.

---

## W-0069

status: done
created: 2026-12-12
updated: 2026-12-19

### Outcome

A spike says whether a source gives per-performance song durations for most shows, and with what coverage by year. It ends with a decision: build a connector (a new item, which also adds durations to the W-0059 per-show records), or drop W-0066.

### Context

Needed by W-0066. Recordings are out of scope (owner, 2026-12-11), but they hold the only physical track times. deadlists may carry durations (W-0057 notes a duration field); its detail endpoint is not yet understood (Policy source table).

### Notes

Owner decision (2026-12-13): durations may come from recording track listings as an exception to the recordings scope: one recording per show, soundboard first, storing only a duration per performance, never the recordings. The spike measures coverage by year from that source and checks how track boundaries map to performances (segues, medleys).

- 2026-12-19: Spike done. Sample: 2 random shows a year, 62 shows, archive.org advanced search by date in the GratefulDead collection, the first soundboard recording (else the first recording), track `length` and `title` from its metadata files. Coverage: 51 of 52 sampled shows from 1970 on have a recording; before 1970, 5 of 10. Each timed track has a title; a naive name match tied 88% of setlist songs in matched shows to one track. Misses: numbered titles ("01 Tuning", "gd84-04-30 02 Iko Iko"), set-only recordings (pick the recording with the most tracks instead), and 1960s tracks that hold several songs. Segued songs are mostly one track each, marked "->" or ">" in the title. Decision: build the connector (W-0090); W-0066 waits on it.

---

## W-0070

status: active
created: 2026-12-13
updated: 2026-12-13

### Outcome

Every row in `data/` can be rebuilt by the committed code from the pinned inputs, and no date-level source record is attached to more than one show. A test rebuilds a multi-show date from fixtures and gets the stored rows.

### Context

Audit 2026-12-13 (logic review). On dates with two or more shows, deadlyarchive and gdshowsdb facts and setlist versions sit on every show of the date, with the same source reference and value (example: 1966-01-08 #1 and #2). The connectors' own code skips multi-show dates because these sources carry no show number, so the current code would not produce these rows. They came from the one-off seed script described in PROGRESS.md, which was not committed. Many conflicts on these dates are likely artefacts of one record forced onto two shows. This breaks the rule that a record is never forced onto an event, and re-running from code would not give the same rows.

### Notes

- Pipeline-stage review 2026-12-13: remote sources cannot be rebuilt at all today, because raw pages are not kept. The fetch cache is per run and excluded from the run's artifact (`.github/workflows/populate.yml`), so a parser fix means fetching every page again. Keeping raw responses (the extract stage's output) as an input the transform can replay offline is part of this outcome; W-0057 weighs where to keep them.
- Decide per source: remove the forced rows, or keep them unattached with a reason, as the connectors do now.
- Then re-derive conflicts and check which multi-show conflicts remain.
- `matching.py` attaching a record to the "only event on the date" has the same exposure when a second show is found later (see the W-0058 note).
- 2026-12-13: the multi-show part is done: `src/detach.py` and `scripts/detach_multi_show_dates.py` apply each connector's multi-show rule to `data/` (one pass from the earlier data reproduces the committed files). Still open: keeping raw remote pages so remote sources can be rebuilt offline.

---

## W-0071

status: done
created: 2026-12-13
updated: 2026-12-13

### Outcome

No core module or core configuration names a source or uses a source's identifiers or URL layout. A test fails if one does, as the existing test does for imports of `src.sources`.

### Context

Audit 2026-12-13 (SOLID, dependency inversion). The connector port keeps imports clean, but the core still knows jerrybase: `src/songs.py` hard-codes the `jerrybase` source id, its `/songs/<n>` URL layout and the `jb-<n>` song id scheme; `config/acts.yaml` holds jerrybase's selection fields (ADR-0019 NEG-003 already lists this); `src/explore.py` holds source URLs; the `catalogue` source id is repeated as a literal in `db.py`, `songs.py` and `matching.py`. A change to jerrybase's URLs today forces a core edit.

### Notes

- Direction: the connector emits the canonical song id on each performance, and per-source act selection moves into that source's options in `config/sources.yaml`. Connectors receive only their own options, not the whole `Config`.
- 2026-12-13: done. Connectors get their own `options` and the catalogue act names, not the core `Config`; jerrybase selection moved to `config/sources.yaml`; song ids come through a `SongIdentity` the entry points pass in, so `src/songs.py` and `src/db.py` import no composition code; a test scans core modules and core config for source ids, module names, hosts and URL path prefixes. `config/precedence.yaml` is exempt because it ranks sources by id. Left: deadlists matches shows on the catalogue act name, so a renamed act or a second act needs a mapping (W-0029); the factories' `NO_ACT_NAMES` default and the test-only `no_song_identity` in `src/connector.py` could go.

---

## W-0072

status: done
created: 2026-12-13
updated: 2026-12-14

### Outcome

Each core module has one reason to change: the schema and migration, validation of connector output, writing rows, and deriving tables (conflicts, lookup, songs) each live in their own module. Derivation runs through one function used by both load and import. The rule that chooses a show's setlist exists once.

### Context

Audit 2026-12-13 (SOLID, single responsibility). `src/db.py` holds the DDL and migration, validation of the dataset dict, the write rules, the derived tables and the counts, so adding a record type touches all of them in one file; `load_dataset` alone is long and repeats the same validate block per record kind. `export.import_all` repeats the derivation sequence from `load_dataset`, so a new derived table needs two edits that can drift. "Pick the best source's setlist" is implemented twice, differently, in `src/queries.py` and `src/coverage.py`.

### Notes

- Depends on W-0058: the schema review decides which tables survive. Do this after it, on the tables that remain.
- The dataset passed from connectors to the store is an untyped dict that four modules edit; typed rows at the connector boundary remove most of the validation code.

- 2026-12-14: Done on PR #10. `src/db.py` split into `schema.py` (tables and migration), `validate.py` (connector output contract), `load.py` (write rules) and `derive.py` (derived tables). `derive` is the one derivation step used by load, import and both repair scripts. `precedence.chosen_setlists` is the one setlist pick used by queries and coverage; the two old versions gave the same result on `data/`. Done before W-0058 because the split does not depend on which tables survive. Left: `queries.song_key` and `songs.normalise` are two different name normalisers; merging them changes `per_decade` output.

---

## W-0073

status: done
created: 2026-12-13
updated: 2026-12-13

### Outcome

A new connector writes only its source-specific code: shared building blocks (skip records, the dataset skeleton, fact rows, local path resolution, merging partial datasets) come from one place in the core, and no connector re-implements core logic.

### Context

Audit 2026-12-13 (Clean Code, duplication). `merge_rows` in `src/sources/archive_org.py` is identical to `_merge` in `src/pipeline.py`, and tests import the private one. The `skip` closure, the dataset skeleton, the venue and location fact loop and the `create()` path resolution are copied across deadlyarchive, gdshowsdb, deadlists and archive_org. The `Connector` protocol covers two roles switched by a `kind` flag, so shows connectors implement a `new_dates` that means nothing to them (interface segregation).

### Notes

- If W-0058 removes recording connectors, the two-role split may go with them; check before splitting the protocol.
- 2026-12-13: done. Dataset rows and merging are in `src/dataset.py` (linear `merge_rows`, order kept); connector helpers (reader check, local path, `ShowsConnector`, `shows_by_date`) in `src/connector_kit.py`. Every connector writes rows with its configured id. Some setlist-matching branches in `read()` still look alike across the two local datasets and were left.

---

## W-0074

status: done
created: 2026-12-13
updated: 2026-12-13

### Outcome

Run orchestration lives in `src/` with tests, and `scripts/populate.py` only parses arguments and wires parts together. A programming error in a batch fails the run with its traceback instead of being recorded as a source failure.

### Context

Audit 2026-12-13 (Clean Code). `scripts/populate.py` `main` is long and holds branching logic: environment handling, restore, the run ledger, a raw `DELETE FROM runs`, idempotence and restart checks, signal handling. The repository rule says logic with branches belongs in `src/` with tests. Its idempotence check duplicates `src/main.py` `check`, including a copied `_digest`. `src/batches.py` catches every `Exception` and logs only the message. `Fetcher.__init__` takes 14 parameters that would read better as one policy object.

### Notes

- Catch the source and dataset errors the batch is meant to survive; let anything else raise.
- 2026-12-13: done. Orchestration is in `src/populate_run.py`, `src/runplan.py` and `src/verify.py`; `scripts/populate.py` only wires. Batches survive only fetch, layout and dataset errors; anything else fails the run with its traceback. `Fetcher.__init__` was left as is.

---

## W-0075

status: done
created: 2026-12-13
updated: 2026-12-13

### Outcome

Each connector runs the check step the architecture describes: a page or file that no longer has the expected structure fails that source's month with a named error, instead of parsing to nothing. A test feeds each parser a changed layout and expects the failure.

### Context

Pipeline-stage review 2026-12-13. `docs/architecture.md` and ADR-0018 name the stages: connector fetch, check, clean, transform; common check, deduplicate, stage; load; export. Fetch, clean and transform are built. The connector check is not: the parsers skip anything they cannot read. If deadlists changed its year page, `parse_year` would return no rows and every date would be recorded as "0 deadlists shows on the date", with the run reporting success. ADR-0003 IMP-002 already requires that a parser that finds no data raises and loads nothing.

### Notes

- A layout failure should go through `on_error` like a fetch failure, so `skip` still lets other sources load.
- The common stage's deduplicate and stage steps are not built either (identity is equality on date and show number); that is W-0043.
- 2026-12-13: done. Each connector raises `LayoutError` (owned by `src/connector.py`) when its input lost the expected structure; it is handled like a fetch failure by `on_error` and by the batch runner. A jerrybase event page without a Setlist heading is valid (live events with no known setlist look like that); the `<h4>` headings are the check.

---

## W-0076

status: done
created: 2026-12-13
updated: 2026-12-13

### Outcome

CI checks the committed data against the rules it must obey, not only that it reloads unchanged: a source reference without a show number sits on at most one event, no lookup link is dropped, conflicts equal what the facts derive, every event has one id, and every date is in scope. A violation fails the build. CI also runs the type check that `docs/quality.md` cites as evidence.

### Context

Audit 2026-12-13. All tests passed while the committed data broke the "never force a record onto an event" and "never let the first source win silently" rules (W-0070, W-0043 note). The only tests on `data/` are round trips in `tests/test_data_files.py`, and a round trip passes on wrong data. The CI workflow runs ruff and pytest but not mypy, although `make typecheck` is listed as evidence in `docs/quality.md`.

### Notes

- Write the checks as tests over `data/`; they will fail on today's data until W-0070 is done, so land them together or mark the known failures in W-0070.
- 2026-12-13: done. `tests/test_data_invariants.py` checks the committed CSVs (date-level records on at most one event and never on a multi-show date, conflicts equal the derivation, one unique id per event, dates in scope); CI runs `mypy src`.

---

## W-0077

status: active
created: 2026-12-13
updated: 2026-12-14

### Outcome

Every populate run, including failed and cancelled ones, has one row in the run ledger carrying the workflow run id, and each row's log can be found for as long as the data it produced exists.

### Context

W-0030 check, 2026-12-13. `data/runs.csv` holds one row whose id does not match the workflow run that wrote the data, and the runs that failed after it left no row. Logs are artifacts that expire after 90 days.

### Notes

- 2026-12-14: Ledger part done on PR #10: every leg that gets past the restore records `populate-<GITHUB_RUN_ID>` with status ok, failed, cancelled or continued and the run URL; the chain id stays in the note for resume. Open: Actions logs expire after 90 days while the data stays. Owner decision: keep logs longer (for example commit a trimmed log with the data), or accept 90 days and narrow this outcome.

---

## W-0078

status: active
created: 2026-12-13
updated: 2026-12-14

### Outcome

The cause of each populate run failure since the full load is written down, and a populate run over the full range completes with status ok.

### Context

W-0030 check, 2026-12-13. One full-range run succeeded; several later runs failed after 24 to 53 minutes, and one ran for 7.5 hours. Nothing in the backlog explains them. W-0024 assumes a working end-to-end run.

### Notes

- 2026-12-14: Causes written down on PR #10. The five recent failures were PR #8 pull-request runs GitHub never started, failed together when PR #8 closed. Earlier dispatch failures: the 100 MB push and a nameless song (both fixed in 8c14680), jerrybase 403s (by design, `on_error: skip`) and hand cancels. Open: a full-range dispatch run completing with status ok, which needs the owner to start one; and W-0079.

---

## W-0079

status: ready
created: 2026-12-14
updated: 2026-12-14

### Outcome

An archive.org metadata response without a `metadata` key is recorded as a skipped recording with a reason, and the run carries on.

### Context

W-0078 investigation, 2026-12-14. `src/sources/archive_org.py` reads `json.loads(body)["metadata"]` unguarded, so such a response ends the run with a `KeyError`. archive_org is disabled in `config/sources.yaml`, so no run hits it today.

### Notes

- 2026-12-14: Moot once W-0058 part 1 removed the archive_org connector; archive when PR #10 merges.

---

## W-0080

status: ready
created: 2026-12-14
updated: 2026-12-14

### Outcome

A populate run whose reload or restart check fails has a ledger row that says so, instead of `ok`.

### Context

W-0077 work, 2026-12-14. `populate_run.populate` records the `ok` row before `verify_repeatable` runs, so a run that fails the check exits 1 but leaves `ok` in `runs.csv`.

---

## W-0081

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

A year-in-review page on the site: for a chosen year, tiles for shows, songs played, debuts and last plays, the top songs, the busiest month and venue, the oddest and the most typical show, the year's calendar, and each figure set against the year before.

### Context

Owner, 2026-12-19: "investigate different 'year in review' visualisations... they always have interesting visualisations", then "All and more". Forms from Wrapped-style recaps (stat tiles, top-n lists, calendar heatmaps, comparisons with last year).

### Notes


---
- 2026-12-19: built as `docs/years.html` (`years_view`). Found: Estimated Prophet's first play shows as 1974-02-22 because the chosen gdshowsdb setlist labels a soundcheck (jerrybase: "Soundcheck") as Set 1; debuts and last plays inherit whatever the chosen setlist says.


## W-0082

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

A calendar on the site with one cell per day for every year, marking the days with shows, so tours, runs, breaks and seasons are visible; tapping a day names the show.

### Context

Owner idea list, 2026-12-19 ("All and more"). Calendar heatmaps are a common year-in-review form.

### Notes


---
- 2026-12-19: built on `docs/across.html` as a weekly grid (one row per year, one cell per week), with a released-only colouring.


## W-0083

status: done
created: 2026-12-19
updated: 2026-12-26

### Outcome

Across the years shows each year's top 10 songs by rank as a grid, one row per year and the songs in rank order across it (ties share a rank and every tied song keeps its own square), readable at 320px by press and hold, then drag; tapping a square or picking a song from a list lights that song up in every year it made the top 10, writes its rank by year as text, and keeps it in the address; years under 20 shows are marked; the small multiples stay.

### Context

Owner idea list, 2026-12-19.

### Notes
- 2026-12-22: Refined by a fresh agent: not ready, held back this run. Across the years already draws the 12 biggest songs as small multiples of share of shows (drawBump in js/across.js); a rank bump chart was built and dropped there as a tangle. Data check: in a typical year 4 to 9 of the top 10 were not in the previous top 10, and 3 to 8 songs tie at 10th, so the tangle is in the data. Ranking by shows and by share gives the same order, so no second measure is needed. Open question for the owner: do the small multiples meet the intent, or does he still want ranks? If ranks: on Across the years at 320px, each year's top 10 by rank (ties share a rank), lines only while in the top 10, tap highlights a song and writes its rank by year as text, song kept in the address, years under 20 shows marked. Also seen: the page meta still says "as a bump chart".
- 2026-12-26: Truly the owner's call (whether the small multiples meet his intent is a preference, and the data shows a rank chart tangles): put to him as a closed question, 2026-12-26.
- 2026-12-26: Owner chose "Also add a top 10 by rank" on a closed card, then wrote "Re top 10 rank, just to see what it looks like": a trial, built to be removed easily. Refined to the shape the 2026-12-22 refiner gave (Outcome above), started and built: docs/js/rankbump.js and one section in across.html ("Top 10 by rank"), between the small multiples and Rise and fall; removing both takes it out. Ranks come from repertoire.json per_year (shows played), competition ranking; 124 songs reach a top 10. A select lists them by years in the top 10 (Playing In The Band first, 14 years); a tap picks the song whose point is nearest in that year; ?rank= keeps it (replaceState). Other songs are 1px lines in the secondary text colour, the picked one 4px blue with dots; 1965 and 1975 are shaded (under 20 shows). It tangles, as the data said it would. Fits 320px; 16px labels. Awaits review.
- 2026-12-26: Owner said "Yup" to replacing the rank lines with a grid (one row per year, one column per rank; tap a square and the song lights up in every year it made the top 10), after asking about a stacked area, which cannot show rank. Outcome refined to the grid. Still a trial in its own file and section. Ties: tied songs sit in adjacent squares inside one rank group, groups separated by a gap, so no song is hidden (3 to 8 songs tie at 10th in some years). Review of the line version (before the swap): thin-year shading was 1.13:1 and tied songs could not all be reached by tap; both are addressed by the grid design.
- 2026-12-26: Built the grid: one row per year, the year's top 10 in rank order, tied songs side by side in one group, groups split by a gap; unpicked songs are outlined squares in the secondary text colour (5.7:1), the picked song filled blue; years under 20 shows carry an asterisk by the year, named in the subtitle (the shaded columns were 1.13:1). Press and hold, then drag, reads each square in a bar at the screen edge away from the finger; lifting or a tap picks the song; the list and ?rank= stay. 288 by 682px at 320px wide, no sideways scroll.
- 2026-12-26: Review PASS (ranks, ties, hold and drag, swipe, address, contrast). Low fixes: the page description no longer says "bump chart"; the width estimate uses the 22px cell cap. Completed as a trial; it comes out by removing docs/js/rankbump.js and its section.
- 2026-12-27: 2026-12-27 PR review: the 1986 row overflowed by up to 20px; the square size now solves for each row's squares plus its fixed gaps (last square ends inside the chart at 320, 390 and 430px).

---
- 2026-12-19: returned. A bump chart of yearly ranks was built and was a tangle: ranks churn from year to year because many songs tie on a few plays. Built small multiples instead on `docs/across.html` (share of each year's shows for the 12 most played songs). Owner to say whether that meets the intent or a smoothed bump chart is wanted.


## W-0084

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

Show length on the site: songs per show for every year as a distribution, with the median and the longest and shortest shows named.

### Context

Owner idea list, 2026-12-19. Counts songs, since durations are not in the data (W-0069).

### Notes


---
- 2026-12-19: built on `docs/across.html` as a box per year (middle half, median, range) and the longest show named.


## W-0085

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

Official releases on the site: the shows tagged as officially released, by year, as a share of that year's shows, with the list of released shows.

### Context

Owner idea list, 2026-12-19. Tag `official-release` from jerrybase facts (648 shows). Ties to finding things to listen to.

### Notes


---
- 2026-12-19: built on `docs/across.html`: released share per year with the list on tap. Shows now carry their tags (`Show.tags`).


## W-0086

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

One show as an arc diagram on the site: its songs in order on a line, segues and returns drawn as arcs, sets marked.

### Context

Owner idea list, 2026-12-19.

### Notes


---
- 2026-12-19: built as `docs/show.html` (`shows_view`), drawn top to bottom so it reads on a phone; links from Year in review open a show by date (`show.html#YYYY-MM-DD`).


## W-0087

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

Multi-night runs on the site: for each run of consecutive shows at one venue, how many songs repeated within the run, against what chance would give from the shows around it.

### Context

Owner idea list, 2026-12-19. A run is consecutive dates (gap of at most 2 days) at the same venue string.

### Notes


---
- 2026-12-19: built as `docs/runs.html` (`src/runs.py`). Observed against the null: runs repeated songs at 135% of chance in the 1960s, 93% in the 1970s, 27% in the 1980s and 13% in the 1990s. The null ignores that a long run must repeat; venue names that differ split runs.


## W-0088

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

Second-set flow on the site: for each era, the common paths through a second set (opener, songs before Drums, Drums and Space, songs after, closer) and how often each step was taken.

### Context

Owner idea list, 2026-12-19.

### Notes


---
- 2026-12-19: built as `docs/settwo.html` (`src/settwo.py`) as four ranked steps per decade rather than a Sankey: opener, into Drums or Space, out of them, closer. 1960s and 1970s setlists record Drums and Space less often, so fewer sets show them.


## W-0089

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

Lineup on the site: lineup changes dated at the exact show where the core changed, what songs arrived and left with each keyboard player (Pigpen, Keith, Brent, Vince), and Bruce Hornsby's shows compared with the other shows of the same months.

### Context

Owner idea list, 2026-12-19. Personnel facts name the core band per show, no guests. Replaces the year-granular lineup rule of W-0059 for these views.

### Notes

- 2026-12-19: Done. `src/lineup.py` reads stints show by show (an absence of up to 5 shows does not end one; under 3 shows is a guest spot) and dates each change at the show; Turnover and Show map now use it (19 changes, 6 of them Hornsby in and out). Keyboard chair groups shows by the keyboard players in a stint then; a song played in the band's last 12 months has not left. Hornsby: 102 shows against 17 others in the same months, 16.7 against 17.1 songs per show; 1 of 143 songs below 5% by chance where chance gives about 7, so nothing separates his shows on songs (observed with a per-song hypergeometric test). Page: docs/lineup.html.

- 2026-12-19: Batch review of W-0081 to W-0089 (independent reviewer). Fixed: soundcheck, session and New Riders sets are now left out of every view (`skip_sets` in config/explore.yaml; the most songs in one show is 33 on 1973-04-02, not 37); a run needs two or more dates and counts nights, not shows; the released list scrolls into view on a phone; year-in-review links keep the show number; even-count medians; Set two and Lineup notes; Turnover labels every lineup change. Left as is: 6px week cells, one clipped arc label, first plays before 1967 read as debuts.

---

## W-0090

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

A connector stores one duration per performance from archive.org track listings: for each show, one recording (soundboard first, then the one with the most timed tracks), each track's length matched to a setlist song, with the share of each year's performances timed reported. No recordings or track files are stored, only the durations (owner decision on W-0069, 2026-12-13).

### Context

W-0069 spike, 2026-12-19: about 51 of 52 shows from 1970 on have a recording, and a naive match timed 88% of songs. It unblocks W-0066 (song length). About 2 requests per show to archive.org (search, then metadata), so a full run is about 4,200 requests: run it paced, through the connector conventions in docs/connectors.

### Notes
- 2026-12-19: Done. `python -m src.main durations` wrote extracts/durations.csv and extracts/duration_shows.csv: 2,099 shows checked, 1,912 timed, 35,730 of 39,787 setlist rows timed; from 1971 on 88 to 96% of each year's rows, before 1970 33 to 73%. Review fixes before the full run: one MP3 copy per track, early and late shows only from recordings named for them, failed requests not marked checked, ordered pairing that keeps a set-only recording on its set, match ratio 0.85 (siblings such as The Eleven and The Seven score 0.82 to 0.83). About 3.5% of times are over 3 times or under a third of the song's median, mostly tracks cut at segues.


---

## W-0091

status: needing_refinement
created: 2026-12-19
updated: 2026-12-28

### Outcome

Venues on the site: one or more views built from the resolved venue names and cities (which venues the band returned to, when, how often, and what was played there), without a map.

### Context

Owner ask, 2026-12-19: "a view about venues (or maybe a couple of visuals for venues)". A map needs coordinates, which W-0068 provides and W-0065 uses; this item does not wait for them. Venue strings vary across sources (1,051 strings), so a view states how it groups them.

### Notes
- 2026-12-20: Overlaps W-0099: the venue views become the venue landing page and the page per venue in that frame. Grouping venue strings needs W-0068; start after it.
- 2026-12-20: Returned to needing_refinement: grouping venue strings needs canonical venues (W-0068), and its result is the venue kind of the resource pages (W-0099), so the two are refined together once W-0068 is decided.
- 2026-12-22: Dispatch 2026-12-22: held back this run. Grouping venue strings needs canonical venues (W-0068, enrichment), which is outside the UI-only limit.
- 2026-12-26: This is the venue resource home page item, after W-0068. Sibling resource home pages: W-0142 to W-0146, next phase.
- 2026-12-28: Reported by reviewers of the Skills repository on this site, checked in a browser against the current pages: venues are named and counted on show, state and Year in review pages with no page to go to, and nothing on the site says why. Until this item is built, that stays so unless the pages say that one venue can appear under several names.

---

## W-0092

status: done
created: 2026-12-19
updated: 2026-12-26

### Outcome

The two pages that fail the most interface-design rules (Year in review and Slots) each have a second version that passes every rule in the skill, at its own address, with each version linking to the other, so the owner can compare them on his phone.

### Context

Owner, 2026-12-19: "for one or two of the pages which are the worst offenders create a new version of them which follows the ui rules explicitly and perfectly while retaining the ability for me to still view the original so as I can compare the two". Chosen from the 320px audit: Year in review (12px calendar days, 44px steppers, 377 hover-only values) and Slots (hover-only segment counts, tables wider than the page).

### Notes
- 2026-12-19: Started. Year in review B built (years-b.html), measured at 320px: no target under the rule, no text under 16px, no page overflow, drag-lift readout in 7ms. Slots B in progress.
- 2026-12-19: Slots B built (slots-b.html). Independent review at 320px and wide, light and dark, found three blocking faults, now fixed and re-measured: link text was 4.13:1 on white (now 5.49:1); slot colours were under 3:1 on white (series 2 to 5 darkened in light, passing the data-visualization validator); the pages scrolled sideways at 200% text size (now none). Also fixed: Year in review B keeps the original's wording for its picks, the original carries the chosen year to B, a height-only resize no longer ends a drag, "1 time". Open: Rule 3's ten-tap test on a real phone; the 288px calendar takes vertical swipes for reading, so the page cannot scroll by a swipe that starts on it.
- 2026-12-26: The owner confirmed (2026-12-26, thumbs-up on the reading "the phone and design-rule changes you held back to compare side by side", answering his "I did want to include the UI IMPROVEMENTS") that the version B changes go onto the real pages in PR 11. The comparison this item set up has served; the fold-in is W-0141. Completed.

---

## W-0093

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

Views that compare years or groups of different size use a measure independent of size, with the count beside it: Turnover by different songs in 20 shows (rarefaction), the keyboard chair per 100 shows, the repertoire heatmap at a readable row height, and years with fewer than 20 shows faded.

### Context

Owner chose "Data changes only (5 to 7)" from the review against the merged data-visualization skill, 2026-12-19.

### Notes

- 2026-12-19: Done on PR 11 (commit c94c9bd). The heatmap shows 60 songs at a time at 16px rows instead of 416 at 1.5px.

---

## W-0094

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

The skills submodule in `.github/skills` is pinned to the Skills commit that holds the merged skills the phase 2 work uses (data-visualization, interface-design, backlog phase outcome).

### Context

Owner asks: the Skills PR #46 changes (phase outcome, thin slices), then "Skills PR merged / Bump the version" for Skills PR #47 (interface-design).

### Notes

- 2026-12-19: Worked before it was refined or started, so not tracked as it happened; recorded after the owner asked that all work go on the backlog first. Done on PR 11: 11cebf5 pinned Skills 7d2e150 (Skills PR #46); bab65ed pinned f1c8c45 (Skills PR #47).

---

## W-0095

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

No page on the site scrolls sideways at 320px wide: wide tables scroll in their own frame, and the song length chart reads by touch-drag-lift (interface-design Rules 3 and 5).

### Context

Found by the 320px audit of all pages against the interface-design skill, 2026-12-19: six pages scrolled sideways.

### Notes

- 2026-12-19: Worked before it was refined or started, so not tracked as it happened; recorded after the owner asked that all work go on the backlog first. Done on PR 11 (7b6ffc0).

---

## W-0096

status: done
created: 2026-12-19
updated: 2026-12-19

### Outcome

A pull request check fails when any commit in the pull request, from the commit that adds the check onward, does not name a backlog item (W-NNNN) that exists in BACKLOG.md at that commit; and fails when a commit that changes anything besides BACKLOG.md names no item whose status at that commit is active or done. The failure message lists each failing commit and why.

### Context

Owner, 2026-12-19, after work was done without backlog items: "All of this and all work MUST go onto the backlog, some level of refinement (if applicable), then worked following and using the appropriate skills", and "How do we ensure that is failure doesn't happen again". He chose "Instructions plus PR check": the rule goes in the project instructions, and a Dead-Catalogue PR check fails any commit that doesn't name a backlog item. Requiring active or done for work commits makes "start it before the first change" checkable; a commit that only edits BACKLOG.md (adding or refining an item) needs only an existing item.

### Notes

- 2026-12-19: Added, refined and started on PR 11. Commits before the check existed are not checked: the rule starts when it is made. Bot pull requests (the Monday skills bump) will need an item named in their commit messages too.
- 2026-12-19: Done on PR 11. The "Backlog first" check passed on PR 11; run by hand on two throwaway commits it failed both, one naming no item and one working under W-0083 while it is needing_refinement. The Monday skills bump now names W-0094. It blocks a merge only once it is a required check in the branch rules.
- 2026-12-21: The check failed PR 11 on a merge commit made by `git pull` (its message names no item). Merge commits are now left out; both sides of a merge are still checked commit by commit.

---

## W-0097

status: done
created: 2026-12-20
updated: 2026-12-26

### Outcome

Every page in the site's navigation (the version B pages are an experiment under W-0092 and are left out) has two separate entries in a page register in `docs/`, each agreed with the owner: its purpose (why it exists and what it is trying to say), a design input for building the page that is never shown as text on it; and its lead (what a reader sees first), drawn from the purpose and shown as data (numbers, such as a song played 20 times this year and none this decade), not as narrative sentences. The register carries the owner's verdict for each page (keep, change or drop). Each kept page shows its lead above its controls on a 320 by 568 screen and has no text explaining why the page exists; each page marked change has a backlog item naming the change; each dropped page is removed from the navigation.

### Context

Owner, 2026-12-19: "I don't know, we'd have to think of first what are the pages for, WHY does it exist, what's it's purpose, what's it trying to say". Each view already has a design record question (W-0059 way of working); this item asks the prior question for every page, including whether the page should exist.

Owner, 2026-12-21 (voice, as transcribed), answering whether a lead can be a finding: "I meant if we're going to choose between, just some numbers versus, like, for example, if we're looking at a song and it's like this song has been played 20 times in this year and no times in this decade or something like that. Then I prefer it just be presented as data as opposed to a narrative." Then: "What a page four is for and what our reader sees first, those are two different things." And: "When you go into building things, like I don't want the page to sit there and overly verbosely tell me why it exists. As opposed to just getting to it." On the call he also said data and prose can both exist, and not everything needs showing at once: some can sit behind expand controls or overlays.

### Notes
- 2026-12-20: It answers the first of three ideas the owner said the pages miss (2026-12-19): "Don't bury the lead". His reply to a reading that the B pages open with controls rather than the finding was this item's quote: purpose comes before deciding what the lead is.
- 2026-12-20: Refined to ready. Drafts come from each view's design record question where one exists (W-0059 way of working); the owner agrees or rejects each, since purpose is his call. Done is checkable page by page: the register line exists, carries his verdict, and the page's first screen at 320px shows the lead before any control.
- 2026-12-20: Review: completion waits on the owner's verdict for each page.
- 2026-12-21: W-0125's purpose line on Show map is a draft that this item's register replaces. To check with the owner: this Outcome defines the lead as "the finding or answer a reader sees first", and on 2026-12-20 he said he does not like generated sentences (song pages). Whether a lead can be a finding is his call.
- 2026-12-21: Refined from the owner's answer (Context): purpose and lead are separate fields; purpose is a build input, not page text; the lead is data, not narrative. Still waits on his verdict per page.
- 2026-12-26: Its Outcome requires his verdict per page, so it cannot finish without him. Put to him as a closed question on timing, 2026-12-26.
- 2026-12-26: Owner chose "Before this PR merges" on a closed card. Started: docs/page-register.md drafts a purpose and a data lead for all 17 navigation pages (Home and Songs included), with what each first screen shows today (captured at 320 by 568: 11 pages open with a paragraph about the page, Turnover's first chart is far down, Lineup's first control is at 2,972px). Verdict put to the owner as one closed card.
- 2026-12-26: Built on the recommended option while the owner's verdict is pending (each page can still change or drop): src/leads.py computes each page's lead from the built views and the site build writes data/leads.json; js/lead.js draws it first under the page title on 15 pages (Home, Songs, Across the years, Runs, Set two, Oddities, Repertoire, Turnover, Song walker, Suites, Affinity, Slots, Show map, Lineup, Song length); Year in review and One show already lead with data. Each page's opening paragraph moved behind a closed "About this page" panel. Three drafts changed to what the views can carry without picking the shown song: Song walker leads with the commonest step overall, Song length with timing coverage (the single longest timing was a 47-minute Weather Report Suite Part 1, which looked like a timing error), Turnover without median lifetime. Test test_page_leads_are_data_read_from_the_views. Checked at 320 by 568: every lead above the first control, no sideways scroll.
- 2026-12-26: Owner chose "Keep all 17 as drafted" (closed card): register verdicts are keep. Review: every figure correct (eight recomputed); FAIL on labels, fixed: Affinity now leads with the pair the page lists first (segued pairs included, Scarlet Begonias + Fire On The Mountain) and says the most-apart pair mixes eras; Lineup names all three tied holders of the longest stint (2,098 shows each); Runs counts "times a song came back on a later night of its run"; Slots counts carry "plays"; Turnover says last plays are counted before 1995. Test extended for the tie.
- 2026-12-26: Second review: Runs label was wrong (the count is distinct songs repeated per run, not returns); now "songs repeated within a run, counted once per run" and "what chance would give". Other labels pass. Completed.

---

## W-0098

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

On every page where one item can be selected (as of 2026-12-20: a show on Oddities and Show map, a run on Runs, a performance on Song length, a stint on Lineup), the selected item is marked in the chart: drawn after every other mark so nothing covers it, with a ring at least 3:1 against the marks and background around it and a text label naming it, so it is found without telling colours apart. On Oddities and Runs, where the selection can be made from a list, selecting scrolls the chart into view with the mark showing.

### Context

Owner, 2026-12-19: "when a show is selected there's nothing in the chart that tells you it's selected".

### Notes

- 2026-12-20: It answers the second idea (2026-12-19): "Don't let the user lose their place". The chart in question is the one where a show is selected, read with the owner's reply to that idea; which pages that covers is checked at refinement.
- 2026-12-20: Refined to ready. Spike, read from the scripts and corrected by review: Oddities and Runs enlarge the selected dot and change its colour, Show map enlarges, recolours and outlines it, Song length rings it while touched; none labels it. Year in review B has no selection. Keeping a selection in the address and what back does is W-0102.
- 2026-12-21: Started and built: a shared `docs/js/mark.js` redraws the selected item last, with a ring on a page-coloured halo and a date or name label, on Oddities, Show map, Runs, Song length and Lineup. Two readings of the Outcome: on Oddities the list and the timeline are two forms of one view, never shown together, so the show's detail gets a "Show on the timeline" button that switches form and scrolls to the marked show; on Lineup a floating label would cover the next row, so the selected row's name is bolded instead. Runs now scrolls to the chart when a run is picked from the list.
- 2026-12-21: Batch review passed on all five pages in light and dark mode (mark last in the svg, labelled, survives resize and toggles, no new history entries). Done.

---

## W-0099

status: done
created: 2026-12-20
updated: 2026-12-26

### Outcome

The site has resource pages as real HTML files written by the site build from one template, each at its own address, readable without a script, linking to related resources, and the first resource kind on them: songs. A songs landing page lists every song with a resolved id with its shows played and first and last year, sortable by name, shows played and first year. Each song has its own page with its stats (shows played, first and last show, longest absence in shows, the slot it most often fills, median length where timed, each as its existing view defines it), its relationships (the five songs that most often come before it and after it, and the five it most often shares a show with, each with its count), and charts, each linking to the existing view that holds more. An ADR, amending ADR-0029, records how the build writes these pages and that they are not committed (ADR-0011). Every page passes the interface-design checks.

### Context

Owner, 2026-12-20: "And leverage HTML / All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc", then "States / Months / Seasons", then "Season, as in of the year / Oh and indoor vs outdoor".

Resource kinds the stored data supports (read from `data/` on 2026-12-20):
- Shows: 2,362 events; a one-show page exists (show.html).
- Songs: 440 in songs.csv, with aliases.
- Venues: venue facts on most shows, 1,051 distinct strings across sources; grouping them needs canonical venues (W-0068). Overlaps W-0091 (venue views).
- Places: 391 distinct location strings (city and state or country), also uncanonicalised.
- People: personnel facts on 2,354 shows, 39 distinct musician-and-instrument strings (one musician can appear under several instrument strings).
- Years: one page exists (years.html); eras are computed by the show map (W-0064).
- Runs: computed (runs.html), not stored.
- Tags: 27 tags on shows, for example official-release (648 shows), college-gig, benefit, fm-broadcast.
- Sources: 4 data sources, with conflicts between them stored per show.
- States: 2,279 of 2,362 shows have a location ending in a single two-letter code (50 codes, Canadian provinces among them; CA 870, NY 315, PA 101), 9 have conflicting codes across sources, and 74 have none (shows abroad: London 20, Toronto 8, Paris 7). A few codes may be Canadian provinces. Added by the owner, 2026-12-20.
- Months: every show has a date, so every show falls in a month. Added by the owner, 2026-12-20.
- Seasons: the season of the year (owner, 2026-12-20: "Season, as in of the year"), derived from the date. Northern-hemisphere seasons fit nearly every show; the few shows abroad south of the equator, if any, need a rule.
- Indoor or outdoor (owner, 2026-12-20: "Oh and indoor vs outdoor"): not in the data. No source records it. Venue names hint (55 stadium, 21 amphitheatre, 14 bowl, 33 fairground strings among 1,051) but do not decide it: a "Field House" is indoor and a "Park" can be either. It needs canonical venues (W-0068) and a source or a hand-checked list per venue, each with where it came from.
- Not in the data: releases as their own records (only the official-release tag), recordings (removed by W-0058), coordinates (W-0068).

### Notes
- 2026-12-20: Refined to ready as a thin first slice, my choice: the frame plus songs, the kind with the most data and views to link to. The other kinds each become an item once the owner has seen this frame and chosen the next: shows (a page exists), venues and states (after W-0068; venues absorb W-0091), years, months, seasons, people (needs person identity: one musician appears under several instrument strings, so people are left off the song page for now), tags, runs, sources. Months and seasons come from the show date at site build. Indoor or outdoor is W-0101. Review corrections: 4 sources, not 5; 50 state or province codes among single-code shows, including Canadian provinces.
- 2026-12-21: A comparison view (two shows, two years or two versions of a song side by side; research/W-0111-kinds-of-use.md, research/W-0109-baseball-savant-approach.md) was proposed and judged not ready by review: its scope is undefined and its own study makes it wait on W-0127. Recorded here because Savant places comparison tools after resource pages.
- 2026-12-21: Started and built: `src/songpages.py` writes `docs/songs/` (gitignored) from one template: a landing page in three orders as three files (name, shows played, first year), and 416 song pages with stats, the 5 songs before and after and the 5 most shared shows (each linked, with counts), and charts (share of shows by year, plays per slot, median length by year) each linking to its view. ADR-0032 (proposed) amends ADR-0029. Lists are 78px tap targets, text 16px, no page scrolls sideways at 320px, pages read with scripts off. Songs added to the navigation. Two tests on the figures and the script-free sorting.
- 2026-12-21: Review checked all 416 pages against the view data (stats, slots, medians, neighbours match). It failed four things, now fixed: length by year keeps only years with `length_min_year` timed performances, as Song length does; link text gets its own colour token (`--link`, 5.2:1 on white; `--series-1` was 4.1:1), site-wide; standalone links (back to Songs, first and last show, links to views, glossary) are 78px rows; at 200% text and 320px nothing scrolls sideways. ADR-0032 decision 3 restated to say which function each figure comes from. Not fixed, noted: the shared header nav's links are under 60px on every page; a date with two shows links to the first. Done.
- 2026-12-26: The other resource kinds are now items: W-0142 shows, W-0143 people, W-0144 states, W-0145 months, W-0146 seasons (next phase); venues W-0068 then W-0091; indoor or outdoor W-0101.

---

## W-0100

status: done
created: 2026-12-20
updated: 2026-12-22

### Outcome

No chart takes over the phone's scrolling or zoom. On an iPhone in Safari at 320px wide, a vertical swipe of a third of the screen that starts on any chart scrolls the page by about that much, and a pinch on any chart zooms the page. Reading a dense chart by drag (interface-design Rule 3) still works, started by a gesture the owner picks, with one line of text above the chart saying how.

### Context

Owner, 2026-12-19, third idea the pages miss: "Don't break the native experience (new version of the do t break the back button) scroll for example". He confirmed ("Very good") the reading that the years-b calendar's swipe takes over page scroll (W-0092 notes this). The interface-design skill's touch-drag-lift rule produced it, so the fix may need the skill changed too (Skills backlog item on UI design principles).

### Notes
- 2026-12-20: Refined to ready. Spike: the Year in review B calendar and the Song length chart set touch-action none (site-b.css .drag, site.css #plot.drag), so a swipe starting on them reads instead of scrolling, and a pinch on them does not zoom (review). Every other chart allows both (touch-action manipulation). Which gesture starts reading is the owner's choice. The back button is W-0102. The principle goes back to the interface-design skill as Skills repository backlog W-0050 (Skills PR #48).
- 2026-12-20: Not ready until the owner picks the gesture.
- 2026-12-21: W-0129 left chart marks out of its touch-target Outcome: the calendar squares on Year in review and the tap-to-select marks on Lineup, Runs, Oddities, Show map, Turnover, Affinity, Across the years and Repertoire have no drag-and-lift path (Rule 3). The gesture picked here decides how they pass.
- 2026-12-22: Owner picked "Press and hold, then drag" on the decision card. Refined to ready and started; the tap-to-select marks named on 2026-12-21 move to W-0137 so this item stays one slice. Built: js/hold.js (hold 300 ms with 8 px slop starts reading; a move before that is a swipe and is left to the page; a quick tap reads and keeps; mouse reads on press). Song length and the Year in review B calendar use it; both set touch-action manipulation, so no chart on the site sets touch-action none or blocks a touchmove before a hold. Each says "Press and hold, then drag" above the chart. Checked in emulated iPhone 13 by synthetic touches: hold then drag reads and the page does not move; a move before 300 ms does not read; a quick tap reads; a mouse press and drag reads. Emulated swipe scrolling was not reliable as evidence, so the real check is the owner's phone. Awaits the batch review.
- 2026-12-22: Batch review passed it with two low defects, both fixed: a quick two-finger tap counted as a tap (now a second finger is never a read or a tap), and a cancelled read on Song length left an uncommitted readout (now it redraws the kept state). Re-checked by synthetic touches. Seen outside this item: Across the years scrolls sideways at 200% text because of the older weekly canvas. Done; the real-phone feel is the owner's check.

---

## W-0101

status: needing_refinement
created: 2026-12-20
updated: 2026-12-26

### Outcome

Each canonical venue (W-0068) records whether shows there were indoors or outdoors, with the source of each answer, so pages can compare indoor and outdoor shows.

### Context

Owner, 2026-12-20: "Oh and indoor vs outdoor". Spike (2026-12-20): no source with a licence we can use records it. deadbot's venue file has a setting column (124 of 595 venues: 91 indoor, 33 outdoor) but no licence file. Venue names hint (stadium, amphitheatre, bowl, fairgrounds) but do not decide: a Field House is indoors, a Coliseum can be an arena or a stadium. A curated list under the catalogue source, one cited reference per venue, fits the curated-alias pattern of song identity.

### Notes

- 2026-12-20: Not ready: whether to curate 595 venues by hand with a citation each, or stop at the venues a name settles, is the owner's choice. Depends on W-0068.
- 2026-12-26: Linked to the resource home pages (W-0142 to W-0146, next phase) and to venue pages (W-0091); waits on W-0068 and a source.

---

## W-0102

status: ready
created: 2026-12-20
updated: 2026-12-28

### Outcome

A selection and the page's settings (sort, measure, form, window) on any page are kept in the page address by one shared module, so reloading or sharing the link shows the same view, and the back button behaves the way the owner chooses: either it steps back through selections, or it leaves the page in one press.

### Context

Owner, 2026-12-19: "Don't let the user lose their place" and "Don't break the native experience (new version of the do t break the back button)". Review (2026-12-20): every page that keeps a selection in the address uses replaceState (years, years-b, show, lengths), so back always leaves the page in one press; Oddities, Show map, Runs and Lineup keep nothing, so a reload loses the selection. No page is known to break back today.

### Notes

- 2026-12-20: Not ready until the owner picks how back behaves after a selection.
- 2026-12-21: Refined. Item 6 of the proposals after W-0109 to W-0113 (settings kept in the address, from research/W-0112-owid-chart-settings.md) is folded in here rather than added: page settings (sort, measure, form, window) join the selection, read and written by one shared module. W-0115, W-0116 and W-0120 use that module for their gap setting. First slice: Oddities. Still waits on the owner's choice of back behaviour.
- 2026-12-26: Back behaviour settled without the owner, on his own rule and the skill: his rule (2026-12-21) "settings must never break the Back button"; interface-design P3 check (b) passes either behaviour (back restores the previous state, or leaves to the page before); every page that keeps state in the address already uses replaceState, so back leaves the page in one press. Kept as is: back leaves in one press. Easy to change later in the one shared module. Ready: one observable result per page, first slice Oddities.
- 2026-12-28: Reported by reviewers of the Skills repository on this site, checked in a browser against the current pages: the Find box on Repertoire leaves no address, and neither do those on Suites, the songs landing page and the glossary, so a filtered list cannot be shared or reloaded. The Outcome's list of settings does not name find boxes; add them when it is started. Choosing a song on Song length, Song walker and Slots leaves no history entry, as settled in the note of 2026-12-26; W-0155 has since made previous and next do the opposite for shows and years, so check that rule for songs too.

---

## W-0103

status: done
created: 2026-12-20
updated: 2026-12-22

### Outcome

Turnover has an "In and out" section: for every year from 1965 to 1995 it shows songs debuted, songs played for the last time, and songs played that year, as a chart with every value also in an always-visible table. A quiet setting switches count or share (share of the songs played in that period), and a second switches year or decade; both stay in the address and survive a reload. 1995 shows no last-play value, labelled "data ends", never drawn as zero; the 1990s decade counts last plays in 1990 to 1994 only. It reads at 320px with 16px text and nothing on hover only.

### Context

Owner, 2026-12-20: "How many songs debuted per year or decade relative and absolute / And how many where played for the last time / And how many in circulation".

What exists: Year in review (W-0081) lists one year's debuts and last plays, with the change on the year before, one year at a time. Turnover (W-0061) charts each year's repertoire size (songs played that year), the songs in a sample of 20 shows, and turnover against the year before. Nothing shows debuts and last plays across all years or decades, or as shares.

Refinement must define: "in circulation" (played that year, or between its debut and last play, which counts a song resting for a year); the base of each share (songs in circulation, or all songs); and how the data's edges read (1965 makes every song a debut, 1995 makes every song a last play).

### Notes
- 2026-12-22: Refined by a fresh agent to ready (first slice), started. Overlaps: Year in review lists one year's debuts and last plays; Turnover already gives songs played per year; repertoire.json holds every song's first and last date. "In circulation" here means songs played that year (Turnover's existing number); songs between debut and last play is a later slice offered as a setting. Censoring: 139 of 416 last plays fall in 1995 and 70 debuts in 1965 to 1966. The original Outcome text (every year and decade, count and share) is kept by the settings.
- 2026-12-22: Built: Turnover "In and out" (js/inout.js, from repertoire.json, no data change): debuts above a line, last plays below, every value in an always-visible table with songs played; Count/Share and Year/Decade settings in the address (replaceState; no history entry; survive reload). 1995 shows "data ends"; the 1990s decade notes last plays to 1994. Cross-checked in Python: 1977 is 11 debuted, 3 last played, 80 played (Turnover's own count is 80); the 1980s are 90, 76 and 224 (40%, 34%); debuts sum to 416, last plays to 277 (139 fall in 1995). No setting under 78px; no sideways scroll at 390px or 320px. Awaits independent review.
- 2026-12-22: Independent review failed it on three points, all fixed: songs played is now charted (its own line chart under the bars, the base the shares are taken from); the light-theme orange was 2.88:1 on white, so the site's second series colour is now #e0601c (3.58:1) on every chart; the section's chart labels are 16px. The reviewer's recomputed figures (1977, 1994, 1980s, 1990s in both units) all matched. Re-checked: settings, reload and width as before. Done.

---

## W-0104

status: done
created: 2026-12-20
updated: 2026-12-22

### Outcome

Across the years answers "which songs rose and which fell between two years the reader picks": the slope chart is shown on the site or recorded as not fitting with measured evidence, and the question is answered by a form that reads at 320px and at 200% text. Each song in the top N of either year (ties at Nth included, never-played songs left out) has its first-year and second-year values as visible text. A quiet setting switches share of shows or shows played; both years and the setting stay in the address. The default pair is Year in review's default year against the year before, and the values match repertoire.json (per_year over shows_per_year).

### Context

Owner, 2026-12-20: "And we haven't even stated to explore the diffent chart types, seems there's many more to investigate". Earlier he asked "What are other chart types not explored" (2026-12-19); the answer was a reply in this thread, never a backlog item.

What exists: strips, heatmaps, line and area charts, stacked bars, small multiples, a stream graph (Turnover river), a node-and-link arc (One show), a reordered matrix (Affinity), a scatter from multidimensional scaling (Show map), survival curves, a beeswarm (Song length), and a calendar. Each view item asked for at least two variants (W-0059 way of working); most built one.

### Notes
- 2026-12-22: Refined by a fresh agent into thin slices; this item keeps the first (slope chart) and is started. Forms already on the site include strips and heatmaps, line, area and stream charts, survival curves, stacked and diverging bars, small multiples, calendars, timeline scatters, a beeswarm, an arc diagram, a clustered matrix, an MDS scatter, a stint timeline and a histogram. The rest of the original Outcome is W-0130. Default pair settled by consistency with Year in review (1977 against 1976), not as a new preference; N is set by rendering 10, 15 and 20 at 320px and keeping the largest with no label overlap.
- 2026-12-22: Built: Across the years "Rise and fall" (js/slope.js, from repertoire.json): two year pickers and a Share of shows / Shows played setting, all in the address (replaceState). Rising lines in the first series colour, falling in the second. N is 6: at 320px, 10 and 8 pushed labels far from their points; labels that move keep a leader, and long names make the chart scroll in its own frame, never the page. Cross-checked: 1976 to 1977 has 10 songs; Samson And Delilah 95% to 68%, Estimated Prophet 0% to 85%. Controls 78px; page width 390 at 390. Awaits independent review.
- 2026-12-22: Independent review failed the slope chart: at 320px its end labels could not be matched to their lines (grey 6px leaders running up to 58px, 120px for 1995 against 1965), 19 labels overlapped at 200% text, a never-played song filled the sixth place in 1965, and ties at sixth were cut silently. Finding recorded: a slope chart with named ends does not fit a 320px screen for this data. Refined (the original W-0104 Outcome allows "a stated reason it does not fit") and rebuilt as one row per song, sorted by change: name and both values as text, a hollow dot at the first year and an arrow to the second, rising in the first series colour, falling in the second. Never-played songs are left out and ties at sixth included. Checked: 1976 to 1977 has 10 rows, 1995 to 1965 12 (both match Python); no sideways scroll at 320px or at 200% text. Awaits the next batch review.
- 2026-12-22: Batch review passed it: rows, order and values matched Python for five year pairs in both units; ties at sixth included (1995 has 7); never-played songs left out; controls 78px, text 16px, arrows 3:1 or more in both themes, no sideways scroll at 320px or 200% text. Done.

---

## W-0105

status: needing_refinement
created: 2026-12-20
updated: 2026-12-26

### Outcome

The site shows relationships between resources (songs, shows, venues, people, years) and views that combine more than two dimensions at once, each answering a question the owner agrees is worth asking.

### Context

Owner, 2026-12-20: "And what about relationships and multiple dimensions".

What exists: song-to-song relationships (Song walker transitions, Affinity co-occurrence, Suites), show-to-show similarity (Show map), lineup against songs (Lineup with and without), and song by year (Repertoire). Nothing yet relates venues, places or people to songs, and no view combines more than two dimensions beyond colour on a scatter. Resource pages (W-0099) will carry each resource's relationships; this item covers views across them.

### Notes

- 2026-12-22: Dispatch: held back this run. Its Outcome needs questions the owner agrees are worth asking, and venue and place relationships need canonical venues (W-0068, enrichment, outside the UI-only limit). Next step: put candidate questions to the owner.
- 2026-12-26: Not a question for the owner now: its venue and place relationships need canonical venues (W-0068), and the owner put enrichment in a later phase (2026-12-21, again 2026-12-26). Moved to the deferred list with enrichment.

---

## W-0106

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A spike write-up in the repository describes published data exploration sites and apps: at least eight strong examples and at least four poor ones, each with a link, what it does well or badly, and what this site can reuse or must avoid, stated as a change a phone user would notice. Each lesson is tied to one of the owner's three principles (don't bury the lead, don't let the user lose their place, don't break native behaviour) or named as a further principle, and each says what backs it: a measured study, a standard, a published practitioner account, or my own observation. It ends with the candidate principles for the Skills `interface-design` skill and the candidate backlog items, none applied. No site page changes.

### Context

Owner, 2026-12-20: "Cool now I'd like to start some investigation into design add a spike to reseach different ways and styles and methods finding examples and what they do well what we can learn and leverage and also poor examples of what to avoid".

The site is used mainly on an iPhone. The Skills `interface-design` skill admits only measured rules; the owner said it misses core principles (owner, 2026-12-19: don't bury the lead, don't let the user lose their place, don't break the native experience). Skills backlog W-0050 (Skills PR #48) holds that gap and asks the owner whether canon-backed principles may sit beside the evidence rules; this spike supplies examples and sources for that question and does not answer it. W-0100 (scroll and zoom) and W-0102 (selection in the address) are the site items already open on the third and second principles.

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names its counts, fields and end state, so it is observable as written.
- 2026-12-20: Spike done. Findings in `research/W-0106-design-of-data-exploration-sites.md`: 8 strong and 7 poor examples, each linked, measured on an emulated iPhone 13 or read from its source, with the principle and basis of each lesson; the owner's Tidal Rewind and Last.fm report kept as starting references outside the counts (Last.fm blocks automated browsers, so it was not read). Main result: the strong sites state their answer before controls, keep the selection in the address, and leave scroll and zoom alone; our view pages open with method, not a finding. Candidate principles go to Skills W-0050; three candidate site items wait on the owner and are not added. Two independent reviews: the first failed (too few observed strong examples, misattributed NYT figures), fixed; the re-check passed.
- 2026-12-20: Reopened (Start) on the owner's correction: "Some of those just look like wtire up and advise and guidance not actually examples". Six entries were guidance or write-ups (Apple HIG, The Pudding's process note, Datawrapper's blog, the ONS manual, two Nielsen Norman Group articles). Replaced with live pages opened on an emulated iPhone: BBC Weather, The Pudding's Dear Santa, USAFacts, Phish.in (strong); Tableau Public, The Pudding's Kevin Bacon, plus kworb and Wikimedia Pageviews (poor). Guidance stays only as backing for lessons. Completed again.

---

## W-0107

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A guidance digest in the repository lists the standards, principles and guidance stated in the design write-ups found by W-0106 (Apple's Human Interface Guidelines on charts, Nielsen Norman Group, Baymard, Datawrapper, ONS, The Pudding's process notes, Segel and Heer, Shneiderman, W3C). Each entry quotes or closely paraphrases its source with a link, names its basis (measured, standard, practitioner or researcher canon), ties it to one of the owner's three principles or names a further one, gives a check two reviewers would score the same, and says whether the Skills `interface-design` or `data-visualization` skill already covers it. Nothing in either skill, and no site page, changes.

### Context

Owner, 2026-12-20, after W-0106 dropped six guidance pages as examples: "Leverage the writeups to get help standards principles guidance etc". Skills backlog W-0050 (Skills PR #48) holds the open question to the owner on whether canon-backed principles may sit in `interface-design` beside its measured rules; this digest supplies the material and leaves that question to him.

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names its sources, fields and end state.
- 2026-12-20: Done. Digest in `research/W-0107-design-guidance-digest.md`: 23 entries (9 Lead, 6 Place, 6 Native, 2 further); 3 fully covered by the two design skills, 12 partly, 8 not. One entry measures a user effect (Nielsen Norman Group eyetracking, desktop). Two W3C items bear on Native and neither skill has them (2.5.7 Dragging Movements when content suppresses browser scrolling; the meta viewport zoom rule). Three conflicts recorded: explore-mode chart titles, Apple's full-plot scrub, and interface-design Rule 3 against 2.5.7. Skills W-0050 unchanged. Independent review failed once (no Shneiderman entry, wrong totals, loose checks), fixed.

---

## W-0108

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A write-up in the repository describes how phish.net structures its data for exploration: the resource kinds it has pages for, how each kind's page links to the others, the ways it slices the data (lists, charts, statistics, filters), and the address pattern of each. For each, it says what this site could use, naming the backlog item it bears on (W-0099 resource pages first), or that it does not fit our data and why. Visual design is out of scope: phish.net stays a poor example for that (W-0106). No site page changes.

### Context

Owner, 2026-12-20: "Phish net where as not great design I think we could learn about data structuring and the using links to all the resources and other types of information that are slicing and dicing, seems to be doing similar things to us".

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names what is described, what each finding must say, and what is out of scope.
- 2026-12-20: Done. Write-up in `research/W-0108-phishnet-data-structure.md`: 8 resource kinds with addresses and links, and 17 features mapped to our data. Fits and would add to W-0099: lead sentences on the song page (share of shows, last played, average interval), gap counted in shows on every performance and on the song list, a performance list with set and songs before and after, links into a show with the song marked, readable song addresses. Candidate new items: random and on-this-date on the show page, weekday as a slice, average debut year per show, a bustouts list of shows. Does not fit: ratings, reviews, jam charts, teases, albums, tours, listen links. Independent review passed with minor fixes. Nothing added to W-0099 or new items without the owner's go.
- 2026-12-20: Owner's answer: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". Added as W-0115 to W-0121 without the song-page sentences; where the write-up proposed one measure in place of another, the items offer both by a setting.

---

## W-0109

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A write-up describes Baseball Savant's whole-site approach: the resource kinds it has pages for (players, teams, leaderboards, games, pitches and others found), how each links to the others, how it ranks and compares (percentiles, leaderboards, comparisons), and the address pattern of each. For each it says what this site could use, naming the backlog item it bears on, or that it does not fit our data and why.

### Context

Owner, 2026-12-20: "Baseball savant not just that page but it's overall approach and how it handles resources". W-0106 looked at one player page only.

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names what the write-up holds and that nothing is built.
- 2026-12-20: Done. research/W-0109-baseball-savant-approach.md: one search over the atomic rows, every value linked to its context, percentiles beside raw values, leaderboards with settings in the address, a glossary. Batch review failed on missing sources; sources added and re-checked.

---

## W-0110

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A write-up describes how USAFacts states its insights in words (chart headings, summary sentences, how numbers and comparisons are phrased) and sets out the ways this site could produce such text: templates filled from the data at build time, a language model run at build or processing time with its output checked, or text written by hand, with what each costs and how each would be kept true to the data. Nothing is built.

### Context

Owner, 2026-12-20: "The us facts the explanation of the insights (is interesting and would need LLM at generation time or other time of data processing so something to think about". The phase 1 rule bans LLMs in extraction only; phase 2 has no rule on generated text.

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names what the write-up holds and that nothing is built.
- 2026-12-20: Done. research/W-0110-insight-text.md: six USAFacts phrasing patterns, five ways to produce text (none, templates, LLM at build with a number check, LLM at reading time, by hand), and what is reusable with no sentences. Batch review fix: pattern 1 holds in one article only.

---

## W-0111

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A write-up lists the kinds of use (personas or jobs) a data exploration site like this one serves, starting from the owner's four (seeking insight, exploring, needing an answer, finding things to listen to), each with the questions it brings and what a page must do for it, and sets out methods for finding and checking these when the owner is the only user (for example a diary of his visits, a log of what he asked for, or tasks tried against each page), with sources for each method.

### Context

Owner, 2026-12-20: "there are different personas which we might not have considered (insight sealing, exploration, needing an answer, finding recommendations, what else and how do we figure those out being it's all just me anyway???)".

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names what the write-up holds and that nothing is built.
- 2026-12-20: Done. research/W-0111-kinds-of-use.md: the owner's four kinds placed in Brehmer and Munzner (2013) and Marchionini (2006), five added kinds with example questions, five methods for one user with sources. Batch review fixes: example questions, published sources, the backlog quote count (32 of 63), produce added.

---

## W-0112

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A write-up lists what a reader can configure on an Our World in Data chart (the data shown, entities, time range, chart type, scale, relative or absolute values, and others found), how each choice is kept, and which of them fit this site's views, naming the view or item each bears on. Its interface design is out of scope.

### Context

Owner, 2026-12-20: "our world in data (at least the configurable nature of the charts (not the ui how but that)".

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names what the write-up holds and that nothing is built.
- 2026-12-20: Done. research/W-0112-owid-chart-settings.md: Grapher's settings, who changes each and its address parameter (from GrapherQueryParams), and which fit our views. Batch review fixes: address column filled from source; relative and facet controls are off by default.

---

## W-0113

status: done
created: 2026-12-20
updated: 2026-12-20

### Outcome

A write-up audits the method text on each view page against what that page is for: for each paragraph, whether it helps the owner read the page, what it claims, and whether the page does what the text says. It lists each problem found with its location, and proposes how method text sits behind a "more info", "?" or "about". No page changes.

### Context

Owner, 2026-12-20: "Then out pages which discuss methods, methods his is useful and needed but should be behind a 'more info' or '?' Or 'about' and right now do not really do what you think they do, as it's really just AI trying to sound like it know what it's doing , it's behavioural rigour, it's fake and it's not really helpful for me, needs to improve (I don't want to give you the problems because then you'll just focus on those specifically)".

### Notes

- 2026-12-20: Added, refined to ready and started in one step: the Outcome names what the write-up holds and that nothing is built.
- 2026-12-20: Done. research/W-0113-method-text-audit.md: five kinds of problem, 7 claims the code does not support, a table judging all 54 paragraphs, and a proposal for a closed "How this is worked out" panel with "?" per measure. Batch review fixes: section 1 recounted, section 4 rebuilt from the scripts, Show map limit corrected, per-paragraph table added; re-checked.

---

## W-0114

status: needing_refinement
created: 2026-12-20
updated: 2026-12-20

### Outcome

An MCP server over the catalogue's data and insights lets Claude query and use them.

### Context

Owner, 2026-12-20: "Another thought for a future consideration is MCP how can I use this data and these insights to wire up an MCP for you to interact with".

### Notes

- 2026-12-20: Recorded as a future consideration, in the owner's words. Not refined or researched.

---

## W-0115

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

Each song page lists every performance of the song: date, venue, set, the song before and the song after (with the segue mark where there was one), and the gap since the song's previous performance, counted in shows or in days by a setting on the page whose choice is kept in the address. Each row links to that show's page with the song marked in it.

### Context

From W-0108 (phish.net song pages). Depends on W-0099 (song pages) and on W-0102 for how the marked song sits in the show page's address.

Owner, 2026-12-20, on the W-0108 phish.net list: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". So the song page gets no opening sentences, and where W-0108 proposed one measure in place of another (gap in shows rather than days), the page offers both through a quiet setting.

### Notes

- 2026-12-20: Added and refined to ready: one observable result; dependencies named in Context.
- 2026-12-21: Its gap setting is kept in the address by W-0102's shared module once that is built; until then the setting works without the address.
- 2026-12-21: Built: each song page has a closed "Every performance" box (date linked to the show with the song marked, venue, set, before and after with segue marks, gap since the previous performance). The gap setting (shows or days) sits inside the box and is kept in the address now (replaceState, ahead of the shared module), so back leaves the page in one press. Checked on an emulated iPhone 13: no history entry added, page width 390. Awaits the batch review.
- 2026-12-21: Batch review (independent agent, figures recomputed from the data, iPhone 13 and 320px) passed the Outcome. Its findings were fixed: table date links and the show stepper are 78px at the screen edge, other table links 60px wide; the sort links keep the gap setting; the debut mean leaves out names that matched no song; On this date leaves out the other show of the same day. Done.

---

## W-0116

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

The songs landing page shows, for every song, its gap at the end of the data (from its last performance to the band's last show), in shows or in days by the same setting as W-0115, and has a find box and an option to list all songs on one page.

### Context

From W-0108 (phish.net song list: times played, current gap, search, page sizes). Depends on W-0099 (songs landing page).

Owner, 2026-12-20, on the W-0108 phish.net list: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". So the song page gets no opening sentences, and where W-0108 proposed one measure in place of another (gap in shows rather than days), the page offers both through a quiet setting.

### Notes

- 2026-12-20: Added and refined to ready: one observable result; dependencies named in Context.
- 2026-12-21: Its gap setting is kept in the address by W-0102's shared module once that is built; until then the setting works without the address.
- 2026-12-21: Built: each song on the landing pages gives its gap from its last performance to the last show in the data, in shows or days by the same setting as the song pages (kept in the address). A find box filters by name and says how many songs match. All 416 songs were already listed on one page in each order, so no page-size option was needed. Every find box is now at least 60px high (interface-design rule 1). Checked on an emulated iPhone 13, page width 390. Awaits the batch review.
- 2026-12-21: Batch review (independent agent, figures recomputed from the data, iPhone 13 and 320px) passed the Outcome. Its findings were fixed: table date links and the show stepper are 78px at the screen edge, other table links 60px wide; the sort links keep the gap setting; the debut mean leaves out names that matched no song; On this date leaves out the other show of the same day. Done.

---

## W-0117

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

The One show page has a random-show control and lists the shows played on the same day and month in other years, each linked.

### Context

From W-0108 (phish.net show page: previous, next and random show, "on this date"). One show already has previous and next.

Owner, 2026-12-20, on the W-0108 phish.net list: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". So the song page gets no opening sentences, and where W-0108 proposed one measure in place of another (gap in shows rather than days), the page offers both through a quiet setting.

### Notes

- 2026-12-20: Added and refined to ready: one observable result; dependencies named in Context.
- 2026-12-21: Built: a "Random show" button beside previous and next, and an "On this date" list under the chart (shows on the same day and month in other years, each a 78px link row). Following one of those links adds a history entry and Back returns to the show before; previous, next and random replace the address as before. The step buttons on every page are now 60px (interface-design rule 1); One show, Repertoire and Year in review still fit 320px. Checked on an emulated iPhone 13. Awaits the batch review.
- 2026-12-21: Batch review (independent agent, figures recomputed from the data, iPhone 13 and 320px) passed the Outcome. Its findings were fixed: table date links and the show stepper are 78px at the screen edge, other table links 60px wide; the sort links keep the gap setting; the debut mean leaves out names that matched no song; On this date leaves out the other show of the same day. Done.

---

## W-0118

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

Shows can be sliced by weekday: a reader can list the shows played on any one weekday and see how the counts, and the songs most played, differ between weekdays.

### Context

From W-0108 (phish.net show browser filters by year, month, day and weekday). W-0099 already lists months as a resource kind; weekday is not there. Whether weekday becomes its own resource page or a filter on the show list is decided at refinement of the shows resource.

Owner, 2026-12-20, on the W-0108 phish.net list: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". So the song page gets no opening sentences, and where W-0108 proposed one measure in place of another (gap in shows rather than days), the page offers both through a quiet setting.

### Notes

- 2026-12-20: Added and refined to ready: one observable result; dependencies named in Context.
- 2026-12-21: W-0126's setlist search could take weekday as a later filter.
- 2026-12-21: Built as its own page, weekdays.html, from data/shows.json (no data change), linked from the home list and One show. It gives shows per weekday (count, share, bar), seven weekday buttons (kept in the address with replaceState), the 10 songs in the most shows on that weekday with their share there and across all shows, and every show on that weekday in a closed list, each linked to One show. Cross-checked in Python: Monday to Sunday 205, 220, 242, 243, 376, 424, 389; Tuesday top three Sugar Magnolia 37%, Me And My Uncle 35%, Not Fade Away 31%, as the page shows. No target under 60px and no page-level scroll at 390px or 320px. Awaits review.
- 2026-12-21: Independent review passed the Outcome; every recomputed figure matched. Its findings were fixed on this page: body text 16px, control outlines at the secondary text colour (5.7:1 light, 6.4:1 dark), the "Every ... show" summary is 78px at the screen edge. The site-wide 15px text and 1.3:1 control outlines are W-0128. Done.

---

## W-0119

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

Each show page gives the average debut year of the show's songs, and where that average sits against all shows (a percentile), so a show built from old or new songs stands out.

### Context

From W-0108 (phish.net "debut years (average)") and W-0109 (Baseball Savant percentiles against everyone).

Owner, 2026-12-20, on the W-0108 phish.net list: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". So the song page gets no opening sentences, and where W-0108 proposed one measure in place of another (gap in shows rather than days), the page offers both through a quiet setting.

### Notes

- 2026-12-20: Added and refined to ready: one observable result; dependencies named in Context.
- 2026-12-21: Built in the One show page script from data/shows.json (no data change): a stats row "Average debut year of its songs", the mean and "newer than N% of shows" (share of shows with a lower mean, rounded down). Segments left out, a repeated song counted once; debut year is the first year in the data. Glossary entry added. Cross-checked in Python: 1977-05-08 is 1971.3 and 36%, 1995-07-09 is 1982.8 and 99%, as the page shows. Awaits the batch review.
- 2026-12-21: Batch review (independent agent, figures recomputed from the data, iPhone 13 and 320px) passed the Outcome. Its findings were fixed: table date links and the show stepper are 78px at the screen edge, other table links 60px wide; the sort links keep the gap setting; the debut mean leaves out names that matched no song; On this date leaves out the other show of the same day. Done.

---

## W-0120

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

A list ranks shows by the songs they brought back after the longest gaps, with the gap counted in shows or in days by a setting kept in the address; each show links to its page and each song to its song page.

### Context

From W-0108 (phish.net largest-gaps chart). Repertoire ranks songs by longest absence; this ranks shows.

Owner, 2026-12-20, on the W-0108 phish.net list: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". So the song page gets no opening sentences, and where W-0108 proposed one measure in place of another (gap in shows rather than days), the page offers both through a quiet setting.

### Notes

- 2026-12-20: Added and refined to ready: one observable result; dependencies named in Context.
- 2026-12-21: Its gap setting is kept in the address by W-0102's shared module once that is built; until then the setting works without the address.
- 2026-12-21: Built as songs/bustouts.html, linked from the songs landing pages: the 100 shows that brought a song back after the longest gap. Both rankings (gap in shows, gap in days) are in the page; the gap setting picks one and is kept in the address. A row names each song whose gap would itself put the show on the list (at least the 100th row's gap), so short returns do not crowd it. Dates link to the show with the top song marked; songs link to their pages. Table links are now 60px high (interface-design rule 1). First by shows: 1990-03-22 Hey Jude (1,501 shows); by days: 1993-12-08 I'm A King Bee (8,029 days). Awaits the batch review.
- 2026-12-21: Batch review (independent agent, figures recomputed from the data, iPhone 13 and 320px) passed the Outcome. Its findings were fixed: table date links and the show stepper are 78px at the screen edge, other table links 60px wide; the sort links keep the gap setting; the debut mean leaves out names that matched no song; On this date leaves out the other show of the same day. Done.

---

## W-0121

status: done
created: 2026-12-20
updated: 2026-12-21

### Outcome

Song pages can be reached at an address made from the song's name, and the address made from the song's id reaches the same page.

### Context

From W-0108 (phish.net `/song/<slug>`). A slug of each of the 440 song names has no collisions (W-0108 review). Both forms work, so no link breaks. Depends on W-0099.

Owner, 2026-12-20, on the W-0108 phish.net list: "Those are all mostly ok (don't like the sentences aspect though) but don't do 'instead of' seems like thought the use of smart subtle configurations we can get there". So the song page gets no opening sentences, and where W-0108 proposed one measure in place of another (gap in shows rather than days), the page offers both through a quiet setting.

### Notes

- 2026-12-20: Added and refined to ready: one observable result; dependencies named in Context.
- 2026-12-21: Started and built: each song page is written at `songs/<name address>.html` (lower case, other characters as one hyphen; a clash keeps the id) and the same page at `songs/<id>.html`, with a canonical link to the name address. Every link on the site's song pages uses the name address. No clashes among the 416 songs. Test added.
- 2026-12-21: Batch review (independent agent, figures recomputed from the data, iPhone 13 and 320px) passed the Outcome. Its findings were fixed: table date links and the show stepper are 78px at the screen edge, other table links 60px wide; the sort links keep the gap setting; the debut mean leaves out names that matched no song; On this date leaves out the other show of the same day. Done.

---

## W-0122

status: done
created: 2026-12-21
updated: 2026-12-21

### Outcome

The 8 paragraphs that research/W-0113-method-text-audit.md section 3 found unsupported say what the code does: Repertoire describes plays falling at random among the shows from the debut on and calls the value an upper limit, not a likelihood (page text and both notes lines); Show map drops "from the data alone" and states that closeness on the map is only rough, so shows side by side may share few songs; Oddities names the geometric mean of song shares against the period's baseline; Set two gives its four steps as the page's definition, not as a finding; Suites says songs were played next to each other, not "one piece of music"; Song length gives a count behind "usually" or drops the word (two places). Where the text quotes a setting (Show map's components, minimum era and minimum songs; Suites' minimum length and shows), a test fails if the number differs from `config/explore.yaml`.

### Context

research/W-0113-method-text-audit.md section 3: 7 claims in 8 paragraphs, 5 of them in the opening text above the chart.

Owner, 2026-12-21, on the eight items proposed after W-0109 to W-0113: "Get them reviewed / Accept what is valid / Add to the backlog / Review the backlog and reorder what's needed, groom the backlog / Then get to work / Limit to UI stories for now / Well pick up the enrichment and MCP and lastfm in later phases".

### Notes

- 2026-12-21: Added and refined to ready. Independent review 2026-12-21 judged it valid. Fix the opening text mainly by removing the unsupported clause; any detail goes in the notes paragraph the script already writes, so the later method panel moves sentences without rewriting them. Tests search the page or script for the number, not a fixed place, so moving text does not break them. Only the two pages that quote settings get a test (phase 2: no over-testing).
- 2026-12-21: Refined from the batch review, which measured the built map: a show's nearest neighbour on it shares a median 13% of songs, so "close means similar" was the wrong reading; the Outcome's Show map clause now says closeness is only rough. Review fixes: Suites lede no longer says returns are played next to each other; the home page's Suites line drops "as one piece". No test added: `docs/data` is not committed and the Pages workflow rebuilds it from `config/explore.yaml` on every deploy, and the texts take the numbers from that build, so a quoted number cannot differ from its setting (phase 2: no over-testing). Done.

---

## W-0123

status: done
created: 2026-12-21
updated: 2026-12-21

### Outcome

Every chart on the view pages has a subtitle naming its measure, unit and period, such as "Share of the year's shows that played the song, 1965 to 1995". When the reader changes the measure or the period, the subtitle changes with it. No subtitle states a finding.

### Context

research/W-0110-insight-text.md (USAFacts: the line under a chart heading names the measure) and research/W-0107-design-guidance-digest.md L4. A subtitle is fixed text about the measure, not a sentence about the data.

Owner, 2026-12-21, on the eight items proposed after W-0109 to W-0113: "Get them reviewed / Accept what is valid / Add to the backlog / Review the backlog and reorder what's needed, groom the backlog / Then get to work / Limit to UI stories for now / Well pick up the enrichment and MCP and lastfm in later phases".

### Notes

- 2026-12-21: Added and refined to ready. Independent review 2026-12-21 judged it valid. It comes before the method panel, whose first screen assumes a subtitle.
- 2026-12-21: Started and built: 22 subtitles on 13 pages (class `chart-sub`, 16px), each naming measure, unit and period; those whose measure or period changes (Across weekly calendar, Affinity window, Song length song and mode, Oddities measure, One show date, Slots song, Set two decade, Turnover's years, Year in review year) are set by the script on each draw. Tables without a chart (Slots leaders, Walker, Suites) get none. The version B pages are left out (W-0092 experiment).
- 2026-12-21: Batch review fixes: Turnover's three small charts each get their own subtitle with unit and period; survival names the debut years; Show map's period comes from the data (1966 to 1995); Affinity says "all years" in lower case. 21 subtitles, not 22 as noted above. Done.

---

## W-0124

status: done
created: 2026-12-21
updated: 2026-12-21

### Outcome

A glossary page lists every measure named on the view pages (such as × chance, deviation, bits above expected, for its time, longest absence and its chance, effective number of songs, different songs in 20 shows, changed, era, segue share, suite, return). Each entry has one plain line on what it counts, what a high and a low value mean for shows or songs, and links to the pages that use it. Each view's notes link to the glossary.

### Context

research/W-0109-baseball-savant-approach.md (Savant's glossary page) and research/W-0113-method-text-audit.md section 2 (five measures explained without saying what a high or low value means) and proposal point 3.

Owner, 2026-12-21, on the eight items proposed after W-0109 to W-0113: "Get them reviewed / Accept what is valid / Add to the backlog / Review the backlog and reorder what's needed, groom the backlog / Then get to work / Limit to UI stories for now / Well pick up the enrichment and MCP and lastfm in later phases".

### Notes

- 2026-12-21: Added and refined to ready. Independent review 2026-12-21 judged it valid. The glossary entries and the "?" lines of the method panel come from one source so they cannot drift apart.
- 2026-12-21: Started and built: `docs/glossary.html` renders 22 measures from `docs/js/measures.js`, the one source the method panel's "?" will also read; each entry has what it counts, high, low and the pages using it; `glossary.html#<id>` opens at a measure, and a find box filters. Every view page links to it under its notes; the home page lists it.
- 2026-12-21: Batch review failed on coverage: 9 measures shown on pages were missing (not in the months before, never goes to, With and without chance, per 100 shows, Set two step share, how much is timed, officially released, songs per show, gaps between plays); added, 31 entries now. Segue share now gives each page's own definition. Done.

---

## W-0125

status: done
created: 2026-12-21
updated: 2026-12-21

### Outcome

On Show map, the first screen at 320 by 568 holds the page name, the controls and the chart, with no formula and no text explaining why the page exists. All method text, and the page's current opening paragraph, sit in one closed `<details>` panel, "How this is worked out", in four parts: what is counted, what it is compared with, the settings with their values, and the limits. Each measure label has a "?" that opens the panel at that measure's line. Scrolling and the back button behave as before.

### Context

research/W-0113-method-text-audit.md proposal points 1 to 3. Owner, 2026-12-20: method text "should be behind a 'more info' or '?' Or 'about'". Show map is the first slice: it has 2 of the 7 unsupported claims in its opening text and a method paragraph judged no help.

Owner, 2026-12-21, on the eight items proposed after W-0109 to W-0113: "Get them reviewed / Accept what is valid / Add to the backlog / Review the backlog and reorder what's needed, groom the backlog / Then get to work / Limit to UI stories for now / Well pick up the enrichment and MCP and lastfm in later phases".

### Notes

- 2026-12-21: Added and refined to ready. Independent review 2026-12-21 judged it valid. The other 14 pages are one follow-up item after the owner has seen this one; that item also brings one wording across the site for tested, not yet tested, and a reading of the picture (W-0113 proposal point 4). The purpose line is a draft until W-0097 has the owner's verdict.
- 2026-12-21: Refined after the owner's 2026-12-21 answer on W-0097 ("I don't want the page to sit there and overly verbosely tell me why it exists"): the first screen loses its purpose line; the lead as data comes with W-0097. Prose stays available behind the panel, since he said not everything needs showing at once.
- 2026-12-21: Started and built: Show map's opening paragraph and its notes moved into a closed `<details>` "How this is worked out" panel (counted, compared with, settings with values from the build, limits, measures from `docs/js/measures.js`). A 44px "?" beside each chart's subtitle (distance on the map, era) opens the panel at that measure without adding history. At 320 by 568 the map starts at 220px.
- 2026-12-21: Batch review passed (first screen, closed panel, 44px "?", no history entries, text true to the code). Done. The other 14 pages are one follow-up item once the owner has seen this one.

---

## W-0126

status: done
created: 2026-12-21
updated: 2026-12-21

### Outcome

A setlist search page filters every performance in the resolved setlists by year range, song, set, the song before or after, and segue; groups the matches by song, show or year; shows how many performances and shows matched; and links each show to the One show page.

### Context

research/W-0109-baseball-savant-approach.md (Statcast Search: filters and group-by over the atomic rows) and the "needing an answer" kind in research/W-0111-kinds-of-use.md. It needs no new data: the One show page already loads every resolved setlist.

Owner, 2026-12-21, on the eight items proposed after W-0109 to W-0113: "Get them reviewed / Accept what is valid / Add to the backlog / Review the backlog and reorder what's needed, groom the backlog / Then get to work / Limit to UI stories for now / Well pick up the enrichment and MCP and lastfm in later phases".

### Notes

- 2026-12-21: Added and refined to ready. Independent review 2026-12-21 judged it valid. Left out of this slice: grouping by venue (1,051 uncanonicalised venue strings until W-0068), keeping the search in the address (W-0102), and Savant's full filter set.
- 2026-12-21: Built as search.html from data/shows.json (no data change), linked from the home list. Filters: song, song before, song after (same set; segments can be neighbours but are not rows), set, segue (into the next, in from the last, neither), year range; group by song, show or year; "N performances in M shows"; 100 groups then "Show more". Show rows link to One show with the song marked. Filters kept in the address with replaceState (Back leaves in one press; a filtered address opens the same search). An unknown song name says so. Cross-checked in Python: Scarlet Begonias segueing into Fire On The Mountain is 238 performances in 238 shows; Dark Star 1972 to 1974 is 65 in 56. No control under 60px, no page-level scroll at 390px or 320px. Awaits review.
- 2026-12-21: Independent review passed the Outcome; every recomputed figure matched. Its findings were fixed on this page: body text 16px, control outlines at the secondary text colour (5.7:1 light, 6.4:1 dark), the full-width fields are 78px at the screen edge; a reversed year range says so; counts of 1 read "1 performance in 1 show". The site-wide 15px text and 1.3:1 control outlines are W-0128. Done.

---

## W-0127

status: needing_refinement
created: 2026-12-21
updated: 2026-12-21

### Outcome

A table tags every owner quote in the Context of W-0059 onward (32 of 63 items as of 2026-12-20) by kind of use, and lists the kinds no page serves.

### Context

research/W-0111-kinds-of-use.md, "Methods for one user": the cheapest of the methods it lists.

Owner, 2026-12-21, on the eight items proposed after W-0109 to W-0113: "Get them reviewed / Accept what is valid / Add to the backlog / Review the backlog and reorder what's needed, groom the backlog / Then get to work / Limit to UI stories for now / Well pick up the enrichment and MCP and lastfm in later phases".

### Notes

- 2026-12-21: Added. Independent review 2026-12-21 judged it valid. Not a UI story, so it waits until the owner lifts the UI-only limit. A comparison view (two shows, years or versions side by side) depends on its result; see the note on W-0099.

---

## W-0128

status: done
created: 2026-12-21
updated: 2026-12-21

### Outcome

On every page of the site, HTML text (body, tables, notes, keys, tags, tooltips) is 16px or more, no page scrolls sideways at 320px or at 200% text, and every control's outline (buttons, button groups, find boxes, selects, sort links) and pressed state is at 3:1 contrast or more against the page, in light and dark themes (interface-design Rules 5, 6 and 7).

### Context

Found by the independent review of W-0118 and W-0126, 2026-12-21: site.css sets body text at 15px and notes at 13px, and controls are outlined in the rule colour (#e2e2e2 on white, 1.29:1; #383838 on #191919, 1.49:1); the pressed state of a button group is marked by a fill at 1.08:1. Weekdays and Setlist search already meet both rules through a page class; the rest of the site does not.

### Notes

- 2026-12-21: Added from the review. Needs refinement: whether the change is one site-wide token change or page by page, and how it is checked on every page.
- 2026-12-21: Refined to ready and started. One site-wide change in site.css: body 16px, the smaller HTML text classes raised to 16px, a control outline colour taken from the secondary text colour, and the pressed state of a button group filled in the primary text colour. Chart labels drawn in SVG (axes, band labels, calendar day numbers) are chart text, not body text under Rule 6, and stay as they are. Checked on every page at 320px and 200% text in both themes.
- 2026-12-21: Built in site.css. Audit script over all 20 pages plus a song page, the songs list and Bustouts, at 320px in light and dark: every control outline is at 3:1 or more (#666 on white 5.7:1, #9c9c9c on #191919 6.4:1), no page scrolls sideways at 320px or with every text size doubled (Set two flow steps and the song stats list were made to wrap), and all HTML text is 16px except the chart axis labels left out above (Song length and Slots axis ends, Year in review calendar month letters). Seen but outside this item: the Year in review "Go to" select and the button groups on Repertoire are under 60px (Rule 1).
- 2026-12-21: Independent review failed it on two points, both fixed: the axis end labels (Song length, Slots) and the calendar month letters (Year in review) are HTML, not SVG, so the exclusion above was wrong; they are now 16px, and the month bars scroll in their own frame when the text is doubled. Setlist search result rows overflowed at 200% text; they now wrap. Re-audit: every page passes at 320px and at 200% text in both themes. Done.

---

## W-0129

status: done
created: 2026-12-21
updated: 2026-12-21

### Outcome

On every page, every touch target outside running text and outside chart marks has a hit area of at least 60 by 60 CSS pixels, and 78 by 78 where it overlaps the outer tenth of the screen width at 320px and 390px (interface-design Rules 1 and 2); link-styled buttons meet 4.5:1 text contrast (Rule 7).

### Context

Found while building W-0128 and in its review, 2026-12-21: the shared header links, button-group buttons (Repertoire sorts, 36px), the Year in review "Go to" select (19px), "?" buttons (44px), checkbox labels and link-styled buttons (button.link, #257de0 on white, 4.1:1) fall short. Earlier noted as an open mobile item (touch targets under 60px).

### Notes

- 2026-12-21: Added and started: the Outcome is one observable result, checked by an audit script over every page.
- 2026-12-21: Built in site.css. Header links, button groups, check labels, selects, summaries, table links, link-styled buttons (now in the link colour) and the "?" buttons take 78px; the home list links 60px (they sit inside the edge band). The Year in review calendar squares are dense items under Rule 3 and are left to W-0092 and W-0100. Audit script over 22 pages at 320px and 390px with every details box open: no other target under its size; the text and reflow audit still passes.
- 2026-12-21: Independent review failed it: standalone links in their own paragraph ("What each measure means", the GitHub link, version B links), the Oddities "Show on the timeline" button (shown after a pick) were under size, and the calendar exclusion did not hold under Rule 3 because Year in review has no drag-and-lift path. Fixed: standalone links are now link rows, every button in a page body is 78px, and the home list puts each link on its own 78px row with its description below. Refined: chart marks a reader taps to select (calendar squares and the marks on Lineup, Runs, Oddities, Show map, Turnover, Affinity, Across the years and Repertoire) are left out of this Outcome; making them pass Rule 3 needs the gesture the owner picks in W-0100. Re-audit at 320px and 390px, including after a pick on Oddities and Song walker: no target under its size. Done.

---

## W-0130

status: done
created: 2026-12-22
updated: 2026-12-24

### Outcome

For a year the reader picks, the site shows one square per show with a labelled first set, marked by its opening song (the commonest few named, the rest as "other"), with each count and the number of different openers in text, readable at 320px; thin years are flagged.

### Context

Split from W-0104 on 2026-12-22. Candidate slices from the refiner: dumbbell (each song's first to last play, sorted by span); ridgeline (one song's length distribution per year); box plot (show length by year); waffle (one year's shows by set count or opener); Sankey (set-one closer to set-two opener); chord (segue pairs among the top songs); horizon chart (many songs' play rates in little height); parallel coordinates (overlaps W-0105); and a note of forms judged not to fit (treemap, radar, pie) with one reason each.

### Notes

- 2026-12-22: Added by splitting W-0104. Refine into one slice per form before work.
- 2026-12-24: Refined by a fresh agent against the existing pages and data, to one slice per form. The original Outcome was: "The chart types the site has not tried are explored on the existing data: for each one, the question it would answer here, a working example on the site or a stated reason it does not fit, so the owner can see which forms add something. (The slope chart is W-0104.)" Surviving forms: the opener waffle (this item) and set-break handover (W-0139, as ranked rows). Forms that do not fit, one reason each: dumbbell (Repertoire and Turnover cover first-to-last, Rise and fall uses the form); ridgeline (Song length shows each year's spread and every performance); box plot of show length (Songs per show has median, middle half and range; minutes per show would be incomplete); waffle by set count (set labels too patchy before 1971); chord (names around a circle do not fit at 320px; Song walker and Suites cover neighbours); horizon (play rates are in Repertoire); parallel coordinates (unreadable at 320px; stays with W-0105); treemap and pie (no question beyond the ranked and share views); radar (16px axis labels do not fit); maps (no coordinates). Evidence for the opener: Promised Land opened 31 of 71 first sets in 1973; 1985 had 25 different openers; 1970 has 12 shows with a labelled first set.
- 2026-12-24: Started and built on Slots, "Show openers in one year". src/slots.py first_set_openers(): the first song of the set labelled first, segments skipped; a show with no first-set label or an unmatched opener is left out. One square per show, one row per opener (up to six named, each opening at least twice), the rest as "n other songs", with count, share and the number of different openers as text; a year under small_year (20) shows is flagged. Year select kept in the address (?year=, replaceState); 1973 by default. Colour is one hue, so no legend is needed. 1973: Promised Land 32 of 72; 1985: 25 different openers; 1970: 19 shows, flagged. Fits 320px. Test test_first_set_openers_skip_segments_and_unlabelled_shows. Awaits review with W-0139.
- 2026-12-24: Review PASS (1970, 1973, 1985 recomputed exactly). Low, left as is: set_kind counts "Partial Set 1" (13 shows, 1966 to 1973) and the label "Show - 1:32:36" (1969-08-20, matched by the 1 in the timing) as first sets; 29 shows open with an unlabelled acoustic set before "Electric Set 1", so the electric opener is counted, which the Outcome's "labelled first set" allows. Completed.

---

## W-0131

status: done
created: 2026-12-22
updated: 2026-12-24

### Outcome

The Turnover river picks and sizes its 40 bands by decayed activity as W-0061's Context defines it, not by plain yearly counts.

### Context

Found by the 2026-12-22 audit of W-0061 part 2: site.py turnover_view uses plain yearly counts. A fix of a view that shows the wrong measure.

### Notes

- 2026-12-22: Added from the audit of W-0060 to W-0064. Ready: one observable result.
- 2026-12-24: Started and built. src/turnover.py activity(): each play adds 1 and halves every median-gap days (9 days on this data), sampled after each show, averaged over the year's shows; the 40 most active songs of the full span (total over the years) are the bands. Per the owner's rule against "X instead of Y", the plain share of plays stays as a setting; Activity is the default because W-0061 specifies it; the setting is kept in the address (?river=share). Four songs differ between the two top-40 sets (Let It Grow, Casey Jones, Friend Of The Devil, Don't Ease Me In). Test test_activity_decays_with_a_half_life_of_the_median_gap. Checked in emulated iPhone 13: switch, address, reload, 78px buttons, no sideways scroll. Awaits the batch review.
- 2026-12-24: Completed: batch review PASS (half-life and two songs recomputed). Reviewer note kept: ranking sums yearly means, so a year with few shows weighs as much as a busy one; ranking by mean over all shows swaps 3 of 40 songs. W-0061 does not settle it; left as built.

---

## W-0132

status: done
created: 2026-12-22
updated: 2026-12-24

### Outcome

Survival on Turnover measures a song still played in the data's last year to the last show in the data (W-0061 part 4: "censored at the last show in the data"), not to its own last play.

### Context

Found by the 2026-12-22 audit of W-0061 part 4 (src/turnover.py survival). A fix.

### Notes

- 2026-12-22: Added from the audit of W-0060 to W-0064. Ready: one observable result.
- 2026-12-22: Refined and started: which songs count as still played stays the last-year rule (a song not in the very last show can still be in rotation); the fix is the censoring time. Built in src/turnover.py survival; test test_survival_censors_a_song_still_played_at_the_last_show_in_the_data fails before the change and passes after. Awaits the batch review.
- 2026-12-24: Completed: batch review PASS (all 162 steps recomputed independently).

---

## W-0133

status: archived
created: 2026-12-22
updated: 2026-12-22

### Outcome

On Slots, the first song of every show counts as the show opener, including shows whose set is labelled as a partial show.

### Context

Found by the 2026-12-22 audit of W-0063 part 1: slots._slot checks "unlabelled" before the show opener. A fix.

### Notes

- 2026-12-22: Added from the audit of W-0060 to W-0064. Ready: one observable result.
- 2026-12-22: Checked against the data before any change: the code leaves partial shows out on purpose (src/slots.py docstring: "a partial show's first song is not its opener either"), and the data bears it out. In the 1,972 complete shows the first song is a usual opener (opens at least 20% of the shows it is in) 72% of the time; in the 127 partial shows only 15%, so their first listed song is mostly not the show's opener. No show in the data has an empty first set label. W-0063's "the show opener counts for every show" is read as every show whose opener is known. Archived: the result is not wanted.

---

## W-0134

status: done
created: 2026-12-22
updated: 2026-12-24

### Outcome

Song walker lets the reader pick any window of years, kept in the address, and its lists and chain follow it.

### Context

Moved from W-0060 parts 1 to 3 and W-0062 part 1 by the 2026-12-22 audit. shows.json already holds every setlist, so the walker can count in the browser; the clustered matrix may need prebuilt windows.

### Notes

- 2026-12-22: Added from the audit of W-0060 to W-0064. Ready: one observable result.
- 2026-12-24: Refined to one thin slice: the Outcome named two pages, so Affinity's window moved to W-0138 in its own words.
- 2026-12-24: Started and built. src/transitions.py year_steps() splits transitions by year and kind of set; transitions.json carries them with per-year show counts. walker.js rebuilds counts, segues, via-segment shares, the stratified null (decade by kind of set) and "never goes to" for the chosen years; From and To selects, kept in the address (?from=&to=, replaceState). The full window reproduces the build: 8,115 of 8,115 edges, expected within 0.005 (the build rounds to 2 places), 1,090 of 1,090 "never goes to" rows in the same order, show counts equal. Test test_year_steps_add_up_to_the_whole_span_transitions. 1977 to 1979: 215 shows. Selects 78px; no sideways scroll at 390px. Awaits review with W-0136.
- 2026-12-24: Batch review PASS with one minor defect, fixed: a song not played in the window showed "None with a count of at least 3." and "No song is missing...", which read as results. Both lists and the never note now say "Not played <from> to <to>."; an empty list in count order says "None.". Checked on Hell In A Bucket, 1977 to 1979. Completed.

---

## W-0135

status: needing_refinement
created: 2026-12-22
updated: 2026-12-22

### Outcome

The view behaviours the W-0060 to W-0064 Outcomes ask tests for have them: never-follows, the walker chain and neighbour lists, the river, the lifelines, the set-label map, a planted avoidance found in the affinity matrix, and a planted odd show found by surprise.

### Context

Moved from W-0060 to W-0064 by the 2026-12-22 audit. Not a UI story; waits until the UI-only limit is lifted.

### Notes

- 2026-12-22: Added from the audit of W-0060 to W-0064.
- 2026-12-28: When this is built, the same browser run can list plain-text names on the view pages; the build check of W-0154 reads only the pages the build writes.
- 2026-12-28: Each page built complete (ADR-0036, W-0157 to W-0174) comes under the build's checks and needs less of this.


---

## W-0136

status: done
created: 2026-12-22
updated: 2026-12-24

### Outcome

Repertoire marks bust-outs on each song's row, by the W-0061 definition (a play after at least 100 shows with a setlist that lack the song; a debut is never a bust-out).

### Context

Moved from W-0061 part 1 by the 2026-12-22 audit. The bustouts page (W-0120) lists them by show; the lifelines do not mark them.

### Notes

- 2026-12-22: Added from the audit of W-0060 to W-0064. Ready: one observable result.
- 2026-12-24: Started and built. src/repertoire.py bust_outs() (min gap 100 shows with a setlist; a debut never counts); repertoire.json gives each song a "back" list of dates and notes.bust_out_gap. Each Repertoire row draws a dark dot ringed in the page colour at each bust-out (reads on every ramp step, light and dark, checked by screenshot); the legend names it; the selected song's detail lists the dates. 227 bust-outs over 128 songs; Hey Jude 1990-03-22 and I'm A King Bee 1993-12-08 match the Bustouts page. Test test_bust_outs_are_returns_after_at_least_the_gap_and_never_a_debut (boundary at 99 and 100). Awaits review with W-0134.
- 2026-12-24: Batch review PASS (three songs and the whole count recomputed; every ramp step 3:1 or better in both themes). Correction to the note above: the dot is the primary text colour, dark in light theme and light in dark theme. Completed.

---

## W-0137

status: done
created: 2026-12-22
updated: 2026-12-24

### Outcome

Every chart whose marks a reader taps to select (the calendar on Year in review, and Lineup, Runs, Oddities, Show map, Turnover, Affinity, Across the years and Repertoire) can also be read by press and hold, then drag, with the selection following the finger and kept on lift, while a swipe that starts on the chart still scrolls the page (interface-design Rule 3).

### Context

Split from W-0100 on 2026-12-22. W-0129 left these marks out of its touch-target Outcome because they had no drag-and-lift path. The owner picked press and hold, then drag (2026-12-22); js/hold.js provides it.

### Notes

- 2026-12-22: Added and ready: one observable result per chart, checked the same way as W-0100.
- 2026-12-22: Started and built: holdOnTaps in js/hold.js reuses each chart's own tap and hover handlers, so press and hold, then drag, previews the mark under the finger as hover or tap does, and lifting taps it; mouse clicks keep their own handlers. Wired on Lineup, Runs, Oddities (timeline), Show map, Turnover river, Affinity, Across the years weeks, Repertoire and the Year in review calendar (whose hint now says so). Checked by synthetic touches in emulated iPhone 13 on all nine: a hold then drag previews and the page stays still, lifting keeps a selection, a quick tap on a mark still selects. Awaits the batch review.
- 2026-12-24: Batch review (with W-0132, W-0131): FAIL on two points, both fixed in docs/js/hold.js. (1) A drag that left the chart called the onclick of any control under the finger (on Turnover it switched the river setting); now only marks inside the chart answer. (2) The readout sat 0 to 17 px from the finger, against interface-design Rule 3; the finger's own pointermove redrew it there. Touch pointermove is now stopped on these charts, and the readout moves 44 px above the finger (below when there is no room). Re-checked in emulated iPhone 13 on Turnover, Affinity, Repertoire, Oddities and Show map: 44 px gap on all five, a drag onto the Share button changes nothing, a tap still shows the readout, mouse hover unchanged.
- 2026-12-24: Completed after the batch review fixes were re-measured.

---

## W-0138

status: done
created: 2026-12-24
updated: 2026-12-24

### Outcome

Affinity lets the reader pick any window of years, kept in the address, and its matrix follows it.

### Context

Split from W-0134 (Song walker and Affinity) so each page is one slice. W-0062 part 1 asked for the window. The clustered matrix may need prebuilt windows.

### Notes

- 2026-12-24: Added by splitting W-0134.
- 2026-12-24: Started and built. affinity.json carries every show's year, songs and segued pairs (songs numbered in key order, which the clustering's ties follow); affinity.js rebuilds the top songs, pair counts, segue flags and the average-linkage order for the chosen years. From and To selects replace the decade buttons and are kept in the address (?from=&to=, replaceState). The page's rebuild equals the build's own matrices exactly for all years, the 1960s, 1970s and 1990s (songs, order, counts, pairs, segue flags), in 25 to 54 ms. Observed, not changed: in a narrow window (1977 to 1978) the top "together" pair is one show against a chance of 0.0, because the measure divides by the square root of a tiny expected count; this was true of the decade windows too. Awaits review with W-0136 and W-0134.
- 2026-12-24: Batch review PASS (1972 to 1974 and three more windows match src/affinity.py exactly). Completed.

---

## W-0139

status: done
created: 2026-12-24
updated: 2026-12-24

### Outcome

For a set-one closer the reader picks, the site lists what opened set two, with show counts against chance, and records why a Sankey does not fit at 320px.

### Context

Split from W-0130 on 2026-12-24. No page crosses the set break. 1,684 shows have both sets; 697 distinct closer-to-opener pairs, 80 seen 5 or more times; the top pair, Deal then Samson And Delilah, 30 shows, 1.7 times chance pooled over all years (era may explain it).

### Notes

- 2026-12-24: Added by refining W-0130. Ready: one observable result.
- 2026-12-24: Started and built on Slots, "After the set break". src/slots.py set_break_handovers(): shows with a set labelled first and one labelled second, closer and opener matched songs with segments skipped; chance keeps each closer's and opener's count within its decade (pooling all years would credit era alone). A select of closers with their show counts (commonest first, kept in the address as ?closer=, replaceState); rows give the set-two opener, shows and "× chance", top 15. Deal: 247 shows, 53 different openers, Samson And Delilah 31 at 1.8×. Why not a Sankey: at 320px two columns of 16px song names leave no width for the flows between them, and a Sankey of all closers would draw 697 pairs, most seen once; the slope chart failed the same way on end labels (W-0104). Test test_set_break_handovers_count_pairs_against_chance_within_the_decade. Fits 320px. Awaits review with W-0130.
- 2026-12-24: Review FAIL on one high defect, fixed: the closer block had been pasted inside the year handler, so each change of year added all 113 closers to the select again (113, 226, 339). Moved out; after a year change the select holds 113 and ?year=1985&closer=Deal works together. Data PASS: Deal 247 shows, expected 17.12 by decade (pooled would be 1.70× not 1.81×). Low, left as is: 18 shows with a partial set one or two are counted; in the 1980 acoustic-first shows "set one" is the electric set. Completed.

---

## W-0140

status: done
created: 2026-12-26
updated: 2026-12-26

### Outcome

The skills submodule in `.github/skills` is pinned to Skills main at d95dbec, which holds the merged UI design principles (Skills PR 51) and the valid output foundations in `swe` and `tdd` (Skills PR 52), and the repository's checks pass with it.

### Context

Owner, 2026-12-26: "Both merged / Bump versions in dead catalog and research". The pin was at f1c8c45. Same kind of change as W-0094.

### Notes

- 2026-12-26: Added and started.
- 2026-12-26: Pinned to d95dbec in 2beba67. On that commit Lint and Test, build, deploy and populate passed; the backlog check flagged only the earlier W-0137 commit, not this one. Completed.

---

## W-0141

status: done
created: 2026-12-26
updated: 2026-12-26

### Outcome

Year in review and Slots, at their own addresses, pass every rule and principle in the interface-design skill on a 320px phone, carrying the version B changes, and the version B pages are gone from the site.

### Context

Owner, 2026-12-26: "I did want to include the UI IMPROVEMENTS", confirmed (thumbs-up) as the phone and design-rule changes held back for side-by-side comparison (W-0092). Audit at 320px, 2026-12-26: Year in review fails Rule 1 on 60 calendar day buttons (12px) and the two show links (44px tall at the screen edge); Slots fails Rule 2 on the find box (60px at the edge) and keeps segment and position counts in hover-only titles. Both B pages pass. Since B was built the originals gained subtitles, glossary links, press and hold, and on Slots the opener and set-break sections; those stay.

### Notes

- 2026-12-26: Added and started.
- 2026-12-26: Built. Year in review is now the version B page at years.html (78px year stepper and picker, the calendar read by press and hold, then drag, with the readout in a bar away from the finger, every show also in a list, 78px show links), keeping the original's header, subtitles and glossary link; a kept show is now marked in the calendar (principle P2), which B lacked. Slots keeps all its sections and takes B's song section: each year's slot counts printed under its bar and position in the show as rows with counts, so no value is hover-only; the find box is 78px; B's darker light-theme slot colours apply (body class b, site-b.css). The B pages and their scripts are removed. Measured at 320px: no target under its rule, no text under 16px, no sideways scroll, no hover-only titles on either page; on the calendar a hold reads, lift keeps and marks the show, and a swipe scrolls the page 238px. Awaits independent review.
- 2026-12-26: Independent review FAIL on three points, fixed: (1) Slots P2, a song picked from the leader lists was not marked there; its row now carries a 4px bar in the primary text colour, bold, and aria-pressed, redrawn on every pick. (2) Year in review P2 in dark, the kept day's outline was 2.99:1 on its blue fill; it is now a ring 2px outside the day, against the page and empty days. (3) Rule 7, control edges on the year buttons, year menu, block links and list toggles were the rule colour (1.3:1 light, 1.5:1 dark); now the secondary text colour (156,156,156 in dark, 4.5:1 or more). Also the year heading no longer breaks inside its digits at 200% text. Lost from the originals, accepted as part of the B design: the bar column in Top songs (counts kept), the week layout of the calendar (one row per month), the first song / last song axis labels on Slots (now in the subtitle). Completed.

---

## W-0142

status: done
created: 2026-12-26
updated: 2026-12-28

### Outcome

Shows have resource home pages, written by the site build from the shared template. The landing page lists every show the catalogue holds, by year. Each show has its own page with its date, venue, place and number of songs; its setlist by set, each identified song linked to its page with its length and how many shows it had been away; a chart of its songs by the year they were first played; and links to the shows before and after it, the other nights of its run, the same date in other years, and One show. A show without a setlist says so. Song pages link to the show pages and the song is marked there.

### Context

Owner, 2026-12-20: "All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc", then "States / Months / Seasons". W-0099 built the frame and songs only (ADR-0032); the other kinds were left as "each becomes an item once the owner has seen this frame" and were never added. Owner, 2026-12-26, on when to build them: "Next phase". All resource home page items: W-0142 shows, W-0143 people, W-0144 states, W-0145 months, W-0146 seasons; venues are W-0068 then W-0091; indoor or outdoor is W-0101.

Data: 2,362 shows in the stored data, each with a date, setlist variants, venue strings and tags; held now. The One show view (show.html) already draws a single show from a date in the address; it is a script view, not a page per show.

### Notes

- 2026-12-26: Added for the next phase (owner's pick). Not to be built in phase 2.
- 2026-12-28: Refined with an independent refiner that queried `data/`. 2,362 shows are held; 2,099 have a setlist the views use, 263 do not (no setlist, or only a soundcheck). Decided: list all of them, because the item says every show. Average debut year follows One show; the gap follows the song pages. Tags other than official release are left out, as on One show. Links to months, seasons, states and people are added by those items. The header gains one link per kind as each ships; regrouping the header is not part of this phase.
- 2026-12-28: Review call: one independent review over all five items, because each changes the same files and what the public site shows.
- 2026-12-28: Built. Every show held has a page; a check over the whole generated site found every internal link resolves, and every show page links its month, season, state (or the list with none recorded) and the people named at it.
- 2026-12-28: Combined independent review: Fail with 14 findings (every recomputed figure right; wording, large text and small gaps wrong), all fixed; recheck of the fixed version: Pass. Done.

---

## W-0143

status: done
created: 2026-12-26
updated: 2026-12-28

### Outcome

People have resource home pages: a landing page listing every musician named in the catalogue with their show count, and one page per musician with the shows they are named at, their instruments, their share of each year's shows as a chart, their stints as Lineup counts them, the musicians they played alongside, the songs first played and last played during their stints, and every show. Every show the catalogue holds counts as a show; song figures use only the shows with a setlist, and the page gives both numbers.

### Context

Owner, 2026-12-20: "All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc", then "States / Months / Seasons". W-0099 built the frame and songs only (ADR-0032); the other kinds were left as "each becomes an item once the owner has seen this frame" and were never added. Owner, 2026-12-26, on when to build them: "Next phase". All resource home page items: W-0142 shows, W-0143 people, W-0144 states, W-0145 months, W-0146 seasons; venues are W-0068 then W-0091; indoor or outdoor is W-0101.

Data: personnel facts on 2,354 of 2,362 shows, as 39 distinct musician-and-instrument strings; held now. Not held: one identity per person. One musician appears under several instrument strings, so pages need a person identity first; src/lineup.py reads each musician's presence for Lineup, and whether it already gives one identity per person is unchecked.

### Notes

- 2026-12-26: Added for the next phase (owner's pick). Not to be built in phase 2.
- 2026-12-28: Refined. The Context's open question is answered: one identity per person already exists. The 39 strings are 12 names once the instruments after " - " are taken off, which `src/showbook.py` does; no name has a spelling variant. Songs that arrived and left follow the rule Lineup's keyboard chair uses (first or last show inside a stint; a song played within 12 months of the band's last show has not left). For the four founders that is nearly every song first played; the same rule is kept for all twelve rather than a special case, with the count first and the list closed.
- 2026-12-28: Review call: the combined review over all five items.
- 2026-12-28: Built. The counts of songs first and last played match Lineup's keyboard chairs for the five keyboard players checked.
- 2026-12-28: Combined independent review: Fail with 14 findings (every recomputed figure right; wording, large text and small gaps wrong), all fixed; recheck of the fixed version: Pass. Done.

---

## W-0144

status: done
created: 2026-12-26
updated: 2026-12-28

### Outcome

States and provinces have resource home pages: a landing page listing each with its show count, by name and by shows, and one page each with its shows per year as a chart, its seasons, its venues as the sources name them, the songs played most there, the songs played more and less there than the years of its shows would lead one to expect, and every show. The shows with no state or province recorded have a page of their own, so the landing page adds up to every show. Every show the catalogue holds counts as a show; song figures use only the shows with a setlist, and the page gives both numbers.

### Context

Owner, 2026-12-20: "All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc", then "States / Months / Seasons". W-0099 built the frame and songs only (ADR-0032); the other kinds were left as "each becomes an item once the owner has seen this frame" and were never added. Owner, 2026-12-26, on when to build them: "Next phase". All resource home page items: W-0142 shows, W-0143 people, W-0144 states, W-0145 months, W-0146 seasons; venues are W-0068 then W-0091; indoor or outdoor is W-0101.

Data: 2,279 of 2,362 shows have a location ending in a single two-letter code (50 codes, Canadian provinces among them), 9 have conflicting codes across sources and 74 have none (shows abroad). Held now as location strings, not as a field: a rule is needed for the conflicting and missing ones and for telling provinces from states. Canonical venues (W-0068) would give this cleanly; whether to wait for them is a refinement question.

### Notes

- 2026-12-26: Added for the next phase (owner's pick). Not to be built in phase 2.
- 2026-12-28: Refined; does not wait for canonical venues (W-0068). Rule for a show's state: the code ending the location that precedence chose (ADR-0020), which settles the 9 conflicts; else the one code the show's other sources agree on; else, when every source gives only a city, the one code the catalogue gives that city at its other shows (Toronto). Codes are turned into names by a table of US states, DC and Canadian provinces in config. No fixes for single cities.
- 2026-12-28: Review call: the combined review over all five items.
- 2026-12-28: Built. The city rule reads every source's strings, not only the chosen one, or Toronto stays unsettled. What stays under none recorded is outside North America, apart from Montreal, where no source gives a province.
- 2026-12-28: Combined independent review: Fail with 14 findings (every recomputed figure right; wording, large text and small gaps wrong), all fixed; recheck of the fixed version: Pass. Done.

---

## W-0145

status: done
created: 2026-12-26
updated: 2026-12-28

### Outcome

Months have resource home pages: a landing page listing the twelve months with show counts, and one page per month with its shows per year as a chart, the songs played most in it, the songs played more and less in it than the years of its shows would lead one to expect, the states it was played in most, and every show. Every show the catalogue holds counts as a show; song figures use only the shows with a setlist, and the page gives both numbers.

### Context

Owner, 2026-12-20: "All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc", then "States / Months / Seasons". W-0099 built the frame and songs only (ADR-0032); the other kinds were left as "each becomes an item once the owner has seen this frame" and were never added. Owner, 2026-12-26, on when to build them: "Next phase". All resource home page items: W-0142 shows, W-0143 people, W-0144 states, W-0145 months, W-0146 seasons; venues are W-0068 then W-0091; indoor or outdoor is W-0101.

Data: every show has a date, so every show falls in a month; held now. Derived at site build; nothing new to collect.

### Notes

- 2026-12-26: Added for the next phase (owner's pick). Not to be built in phase 2.
- 2026-12-28: Refined. "Played least" by count is noise: 153 to 248 songs were never played in a given month. So most is shows that played the song, and less than expected is the largest shortfall against what the same years give: for each year, the song's share of that year's shows times the month's shows in that year, summed. This removes the confound W-0065 warns of (a month's songs reflecting the years it was played in), and it needs no minimum. Five songs per list, as on song pages. States are linked when W-0144 ships.
- 2026-12-28: Review call: the combined review over all five items.
- 2026-12-28: Built from a template shared with seasons and states.
- 2026-12-28: Combined independent review: Fail with 14 findings (every recomputed figure right; wording, large text and small gaps wrong), all fixed; recheck of the fixed version: Pass. Done.

---

## W-0146

status: done
created: 2026-12-26
updated: 2026-12-28

### Outcome

Seasons of the year have resource home pages: a landing page listing the four seasons with show counts, and one page per season from the same template as months, with its three months linked. Every show the catalogue holds counts as a show; song figures use only the shows with a setlist, and the page gives both numbers.

### Context

Owner, 2026-12-20: "All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc", then "States / Months / Seasons". W-0099 built the frame and songs only (ADR-0032); the other kinds were left as "each becomes an item once the owner has seen this frame" and were never added. Owner, 2026-12-26, on when to build them: "Next phase". All resource home page items: W-0142 shows, W-0143 people, W-0144 states, W-0145 months, W-0146 seasons; venues are W-0068 then W-0091; indoor or outdoor is W-0101.

Data: derived from each show's date; held now. Needs a stated rule for season boundaries (calendar months or solstice dates) and for any show south of the equator (owner, 2026-12-20: "Season, as in of the year").

### Notes

- 2026-12-26: Added for the next phase (owner's pick). Not to be built in phase 2.
- 2026-12-28: Refined. A season is three whole months (winter is December to February), so a season's page adds up to its months' pages and no cut-off day is needed. Every location outside North America is in the northern hemisphere, so no southern rule is needed. A winter's shows are counted in the calendar year they were played, as everywhere else on the site.
- 2026-12-28: Review call: the combined review over all five items.
- 2026-12-28: Built from the months' template.
- 2026-12-28: Combined independent review: Fail with 14 findings (every recomputed figure right; wording, large text and small gaps wrong), all fixed; recheck of the fixed version: Pass. Done.

---

## W-0147

status: done
created: 2026-12-27
updated: 2026-12-27

### Outcome

The Oddities lead names the show the page's list puts first by default: a full setlist (fragments hidden), ranked by how much odder it was than nearby shows.

### Context

PR 11 review, 2026-12-26: the lead named 1975-03-23, a 3-song fragment the list hides; the lead ranked every scored show by bits without the page's filter or default measure. Owner, 2026-12-27, asked whether to fix all six before merging (recommended, backlog first): "Yes". W-0147 to W-0152 are the six.

### Notes

- 2026-12-27: Added, refined (testable as written) and started in one step, to be fixed in PR 11 before merge.
- 2026-12-27: Built: the lead filters fragments and ranks as the list does (era share, then bits, then date). Now 1969-06-27, the list's first row at 320px. Test added.

---

## W-0148

status: done
created: 2026-12-27
updated: 2026-12-27

### Outcome

No view counts a placeholder for an unidentified song (a name starting "unidentified-") as a song: it stays in its setlist as an unmatched row, and no song page is written for it.

### Context

PR 11 review, 2026-12-26: five placeholders were among the 416 songs, and one put 1969-05-07 first on Oddities. Owner, 2026-12-27, asked whether to fix all six before merging (recommended, backlog first): "Yes". W-0147 to W-0152 are the six.

### Notes

- 2026-12-27: Added, refined (testable as written) and started in one step, to be fixed in PR 11 before merge.
- 2026-12-27: Built: placeholders become unmatched rows at load (config unidentified_prefix); 411 songs, none unidentified; the build also removes song pages of songs no longer present. Test added.

---

## W-0149

status: done
created: 2026-12-27
updated: 2026-12-27

### Outcome

On a date with two shows, every show link on the song pages (first show, last show, longest absence) and on Runs opens the show the song or night belongs to.

### Context

PR 11 review, 2026-12-26: High Time's first-show link opened the early show on 1969-06-20 though it was played at the second; 11 first-show links, 1 last-show link and 10 runs were wrong. Owner, 2026-12-27, asked whether to fix all six before merging (recommended, backlog first): "Yes". W-0147 to W-0152 are the six.

### Notes

- 2026-12-27: Added, refined (testable as written) and started in one step, to be fixed in PR 11 before merge.
- 2026-12-27: Built: song pages link the show the song was played at (first, last, both ends of the longest absence); runs.json carries each show's number and Runs links it. High Time now opens 1969-06-20-2. Test added.
- 2026-12-27: Review: all song page and Runs links PASS (24 two-show dates checked). Lineup links by date only; no Lineup date falls on a two-show day today, so nothing opens the wrong show. Left as is; its data carries dates, not show numbers.

---

## W-0150

status: done
created: 2026-12-27
updated: 2026-12-27

### Outcome

On Slots at 320px no count splits across two lines, and the page's note says truly where a song next to Drums lands.

### Context

PR 11 review, 2026-12-26: 27 of 40 counts in the top tables wrapped (195 read as "19" then "5"); the note said a song just before Drums closes its set, but the code counts it mid-set in 1,514 of 1,518 cases. Owner, 2026-12-27, asked whether to fix all six before merging (recommended, backlog first): "Yes". W-0147 to W-0152 are the six.

### Notes

- 2026-12-27: Added, refined (testable as written) and started in one step, to be fixed in PR 11 before merge.
- 2026-12-27: Built: numeric cells never wrap (site.css); 0 of 224 counts wrap at 320, 390 and 430px (30 did before), no page scrolls sideways. The note and the slots module docstring now say the songs either side of Drums count as mid-set.
- 2026-12-27: Review: counts PASS; the new note was false in about 5% of cases (a song next to Drums opens or closes its set when nothing else sits on that side). Note and docstring now say so.
- 2026-12-27: Second review PASS; 29 encore and unlabelled cases were outside the sentence, so it now names labelled sets other than encores. Completed.

---

## W-0151

status: done
created: 2026-12-27
updated: 2026-12-27

### Outcome

The live site deploys only from a commit whose CI checks pass, and the work branch stops deploying once its pull request is merged or closed, without the live site losing the PR's pages before the merge.

### Context

PR 11 review, 2026-12-26: the Pages workflow did not wait for the tests and deployed from the work branch on every push. Owner, 2026-12-27, asked whether to fix all six before merging (recommended, backlog first): "Yes". W-0147 to W-0152 are the six.

### Notes

- 2026-12-27: Added, refined (testable as written) and started in one step, to be fixed in PR 11 before merge.
- 2026-12-27: Built: Pages calls the CI workflow (now also workflow_call) and deploys only after it passes; a gate job lets the work branch deploy only while it has an open pull request, so the live site keeps the PR's pages until the merge and main takes over after. ADR-0029 amended.
- 2026-12-27: Review: PASS with three holes, fixed: on-demand runs deploy only main; the deploy queue moved to the deploy job so a skipped branch run cannot replace main's queued deploy; ADR-0029 records that a PR closed unmerged leaves its pages live until main next deploys.

---

## W-0152

status: done
created: 2026-12-27
updated: 2026-12-27

### Outcome

PR 11's description and the README describe what the PR delivers: the site's views, how it is built and deployed, and where each page's purpose is recorded.

### Context

PR 11 review, 2026-12-26: the PR description covered only iteration 1 and the README said charts "come later". Owner, 2026-12-27, asked whether to fix all six before merging (recommended, backlog first): "Yes". W-0147 to W-0152 are the six.

### Notes

- 2026-12-27: Added, refined (testable as written) and started in one step, to be fixed in PR 11 before merge.
- 2026-12-27: README site section rewritten; PR description replaced with a summary of the whole phase.
- 2026-12-27: Review: README and PR claimed every page has a lead and a register line; Weekdays and Search have neither. Both now say the 17 menu pages, and list Measures.

---

## W-0153

status: done
created: 2026-12-28
updated: 2026-12-29

### Outcome

While a pull request from this repository is open, the main site's menu links to a Preview page that lists it with its details and a link to its own copy of the site, built from its newest commit that passed the checks. When it is merged or closed its copy and its entry are gone without anyone cleaning up, and with nothing open there is no Preview page and no link. The root of the site always shows `main`, from a commit whose checks passed.

### Context

Owner, 2026-12-28, after being told only `main` should publish: "That's not good enough I want to easily switch to publishing from a development branch". Until now `pages.yml` named PR 11's branch as a fixed exception (W-0151); PR 11 is merged. Extends W-0151 and ADR-0029: the site still deploys only from a commit whose checks pass.

### Notes

- 2026-12-28: Added, refined and started in one step. Reading of "easily": from the phone, no file edit, no settings page. It does not serve the phase 2 outcome's Done when (phase 2's UI work ended with PR 11); it is dispatched on the owner's direct ask.
- 2026-12-28: Kinds of switch compared. **Label on the pull request**: stays on across pushes, a merge to `main` leaves it alone, the label itself says what is on, goes away with the pull request. **Manual run that picks a branch**: lasts for one run; the next push does not republish and the next merge to `main` replaces it. **Repository setting naming the branch**: stays, but lives on a settings page, does not start a publish when changed, and has to be cleared by hand after a merge. **File in the repository naming the branch**: needs a commit to `main` for each switch. **Fixed exception in the workflow** (today): needs a pull request for each branch. Chosen: the label, called `live`.
- 2026-12-28: `pull_request_target` would run on `main` directly, but GitHub blocks it by default in public repositories from 2026-12-02. A `pull_request` run is judged by the `github-pages` environment as `refs/pull/N/merge`, not `main`. So the label's workflow only starts the `Pages` workflow on `main`, which works out what to publish.
- 2026-12-28: Review call: independent (`code-review`), because it changes what the public site shows and cannot be run for real before it is on `main`.
- 2026-12-28: Built, 339 tests pass. Independent review: Fail, one high finding: GitHub starts no `pull_request` workflow while the pull request has merge conflicts, so switching off in that state left the branch live. Fixed with an hourly check that compares the label with what the site says it shows (`data/published.txt`). Smaller findings: deploy and check jobs no longer keep the token in the checkout; `[skip ci]` data commits, workflow files coming from `main` and re-running old jobs are stated in ADR-0033. Left as is: only the newest 100 open pull requests are read.
- 2026-12-28: Second independent review, of the fixed version: Fail, one high finding: pushes made while the pull request has merge conflicts were still missed. Fixed: `published.txt` names the branch's commit, so the hourly check sees them. Also fixed: a missing `published.txt` now starts a publish, and the hourly check has its own workflow file. Outcome wording narrowed to publishing workflows, because `lastfm-spike.yml` names an old branch and does not publish.
- 2026-12-28: Re-check of the final version: Pass; its one low finding (a label change can wait for the hourly check after a `[skip ci]` commit) is now in the README and ADR-0033. Stays active until the first real switch works: the workflows run only once they are on `main`.
- 2026-12-28: The label design was dropped before merge. Owner: he asked whether a switch was common practice; it is not (the usual practice is a preview per pull request while the live site stays on `main`), and he chose previews: "I like the auto cleanup / Like the subfolders / Want the to be a "preview" page with the details of any wip accessible on the main site and removed if there's nothing wip / Don't need the comments on the prs". The comparison above missed that option. Outcome refined; it was: "The owner switches the live site from `main` to a development branch, and back, by one change on that branch's pull request that he can make on his iPhone. While a branch is switched on, every push to it republishes it and a merge to `main` does not replace it. When it is switched off, merged or closed, the site shows `main` again. No publishing workflow names a branch other than `main`, and which branch is switched on can be read in one place."
- 2026-12-28: Owner said `rossjrw/pr-preview-action` "looks workable". Its README says it needs Pages set to deploy from a branch and does not work with the GitHub Actions source; it also keeps the built pages on a branch. Building all copies in one deploy gives the same subfolders and cleanup with no setting to change. Details in ADR-0033.
- 2026-12-28: Tried locally with real data: plan from GitHub, builds of `main` and pull requests 12 and 13, assembled and opened at an iPhone size from a subfolder; every link on the Preview page and seven views in each copy loaded without an error. Review call: independent, as above.
- 2026-12-28: Independent review of the preview version: Pass. Fixed from it: the planning job installs the package it runs, build time limits sit on steps so a hung preview cannot stop `main`, an unreadable page in a preview is reported instead of failing the publish, and the reason to stay on `download-artifact@v4` is stated. Merge with a merge commit: pull request 13 holds this branch's earlier commits. Stays active until the first real run on `main` shows a preview, and one closing removes it.
- 2026-12-28: Correction: an earlier version of the note above counted about 4 MB for every copy the action saves. Git stores only files that differ: measured, a copy identical to `main` adds nothing and pull request 13's copy adds about 3.4 MB. Owner, after hearing the comparison: "Keep what we have but first I need to see it working". So `Pages` can now be tried from a branch, everything but the publish, and a demo he can open comes before the merge.
- 2026-12-28: Shown before the merge. The new `Pages` ran on GitHub from this branch (run 52227538079): plan, builds of `main` and pull requests 12 and 13, and assembly all passed in about two minutes; publishing was skipped. A demo the owner can open is made from that run's own output, with pull request 12 taken off the list, then both, by the same code to show the site after a close. Still untested until this is on `main`: the publish step, GitHub starting `Pages` after a check, and GitHub starting it when a pull request closes. Independent review of the trial-run change: Pass.
- 2026-12-29: The last checks, on the live site. After pull request 12 merged, the site published from `main` by itself, both when the pull request closed and after `main`'s checks passed, and the Preview page listed pull request 13 with a working copy. After pull request 13 merged, the run started by its closing (52480226020) took `preview/`, `preview/pr-13/` and the menu link off the live site, and the run after `main`'s checks (52480929327) brought the new pages in about five minutes later. 43 live pages opened at an iPhone size without an error. Every part of the Outcome has now been seen working. Completed.

---

## W-0154

status: done
created: 2026-12-28
updated: 2026-12-28

### Outcome

On every page of the site, a name that has a page or an address of its own (a song, a show's date, a musician, a state, a month, a season, a year, a weekday, a measure, another page of the site) is a real link to it, and moving to another thing is done by a link with an address, not by a script on a button or a table row. The site build stops when a page it writes names one of these as plain text.

### Context

Owner, 2026-12-28, on the PR 13 sample pages: "I would think that things that can be linked to should be linked to", and "HTML is a thing, and that href rel a all of those things mean something very deeply". Extends W-0099 and W-0142 to W-0146, whose links covered lists and tables but not the figures beside them. W-0121 gives song addresses. Venues have no page yet (W-0068, then W-0091), so their names stay as text.

### Notes

- 2026-12-28: Added, refined and started in one step. Every page was read in a browser at 390px for plain text naming a thing with an address: about 1,700 places on 19 view pages and the generated pages, among them the first and last show and busiest year on group pages, place and day on show pages, every song name on One show, Set two, Suites, Oddities, Lineup, Slots, Affinity, Across the years and Year in review, and the leads.
- 2026-12-28: What stays text, by one rule each: a page's own heading and a control's or closed box's label; a chart's scale and subtitle (1965 to 1995 as the range drawn); labels inside a chart read by press and hold, where a mark is smaller than a finger; venue names.
- 2026-12-28: Selecting something on the same page (a song in Song walker, Slots or Repertoire, a show in Oddities, a run in Runs) becomes a link with an address. A plain tap still changes the view in place without a history entry (W-0102's rule: Back leaves in one press).
- 2026-12-28: Review call: independent, with W-0155, because it touches every page.
- 2026-12-28: Independent review: every link resolves; eight faults, all fixed (gap after a year, focus lost after a step, measures in table heads, One show links inside an image role, eras, one small target, settings dropped from a copied address, a place sharing a song's name stopping the build).
- 2026-12-28: Recheck by the same reviewer: six fixed, two partly (three measure headings, lone links in cells and headings under 60px), three new and small (focus at either end and in Song walker, heading targets). All fixed after it.
- 2026-12-28: Final recheck: Pass. Two headings it named as leftovers (Length on song pages, Stints on people pages) are linked too. Completed.
- 2026-12-28: Built. Generated pages: src/pages.py helpers and the `named` check in src/markup.py. View pages: docs/js/links.js with docs/data/links.json; every page script uses it. Read again in a browser with the same script as at the start: what is left as plain text is the exceptions above, plus a year or a name inside a sentence that explains a chart. The build check covers generated pages only; W-0135 has a note for the rest.

---

## W-0155

status: done
created: 2026-12-28
updated: 2026-12-28

### Outcome

Every previous and next control on the site says what it goes to in words (Previous show, Next show, Previous year, Next year, Previous songs, Next songs), looks the same, and where it goes to another show or year is a link, so Back returns to the one before, as links do everywhere else.

### Context

Owner, 2026-12-28, on the show page's two date buttons: "Yes if th button are next and previous buttons then make it clear", with "Don't make me think", "Follow idioms" and "Be consistent in the site itself but also with the norms people would expect". Until now show pages gave only a date, and One show, Year in review and Repertoire only an arrow.

### Notes

- 2026-12-28: Added, refined and started in one step. Another show or year is another thing, not a setting of the page, so W-0102's rule for settings (no history entries) does not cover it: the links are plain links, as "On this date" on One show already is. Repertoire's pages of a list have no address, so its two stay buttons.
- 2026-12-28: Review call: with W-0154.
- 2026-12-28: Built: `steps` in src/pages.py and `drawSteps` in docs/js/links.js give the same markup, wording and look; checked by tapping through One show and Year in review, both ends included, and Back.
- 2026-12-28: Reviewed and rechecked with W-0154: Pass. Completed.

---

## W-0156

status: done
created: 2026-12-28
updated: 2026-12-28

### Outcome

The choice to build pages complete, with scripts only for what needs one, is recorded as a decision that extends ADR-0032, and each older page that draws its content by script has its own item, in a working order.

### Context

Owner, 2026-12-28, "Yes", to the question: should complete pages be the default, with scripts only for what needs them, and the older pages go on this backlog. His yes covers the choice and the backlog, not converting any page.

### Notes

- 2026-12-28: Added and started. Each of the 19 pages in docs/ was opened with scripts off and on: 18 draw their content by script, and the home page only its key figures.
- 2026-12-28: ADR-0036 written; W-0157 to W-0175 added. Link counts are of the 3,292 HTML pages in the site. Review call: self-review only, because it changes text and no page. Completed.

---

## W-0157

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Each year has its own page, written complete by the site build: its figures against the year before, its calendar, songs, debuts, last plays, shows by month, venues and the two shows to hear. A landing page lists every year, and every link to a year on the site opens that year's page.

### Context

Today one page (docs/years.html) draws the year named after the # in its address. Year links across the site use that address, so old addresses need to keep working. Reading the calendar by press and hold still needs a script. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: First: proposed to the owner and agreed. 2,811 pages link to it.
- 2026-12-28: Reported by reviewers of the Skills repository on this site, checked in a browser against the current pages: the year menu replaces the address, so Back does not return to the year before, although previous and next do (W-0155); with a page per year, choosing one is following a link. The months on this page are chart labels, which ADR-0035 leaves as text; decide here whether a year page links its months to the month pages.

---

## W-0158

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

The glossary's entries are in its HTML with scripts off, and a link to an entry opens at it.

### Context

The entries are held in docs/js/measures.js, which Show map and Turnover also read. The find box still needs a script. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: 3,282 pages link to an entry, the most of any older page.

---

## W-0159

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Each day of the week has its shows and songs in HTML written by the site build, and every link to a weekday opens there.

### Context

Today docs/weekdays.html draws the day named in its address (?day=sunday). From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: 2,365 pages link to it.

---

## W-0160

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Every show's arcs for segues and returning songs can be seen with scripts off, at that show's address.

### Context

Every show already has a complete page (W-0142); docs/show.html adds the arcs, the date picker and the random show. Refinement decides whether the arcs move to the show pages or this page stays. The date picker and random show still need a script. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: 2,100 pages link to it.
- 2026-12-28: Reported by reviewers of the Skills repository on this site, checked in a browser against the current pages: every show has two addresses, shows/<date>.html and show.html#<date>. Every view that names a show links to the second (Weekdays, Year in review, Repertoire, Lineup, Song walker, Show map, Turnover, Song length, Runs, Oddities, Across the years), and so do One show's own previous, next and On this date; generated pages link to the first. Refinement has to end with one address per show that every link uses, with old addresses still working. One show steps only through shows with a setlist, so its next show can differ from the show page's (after 1965-05-05 they differ), and an address for a show with no setlist opens another show without saying so. The date picker and Random show also replace the address, so Back does not return to the show before, although previous and next do (W-0155).

---

## W-0161

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Repertoire's chart and list, in the order the page opens with, are in its HTML with scripts off.

### Context

The order, the find box and the detail of a picked song are settings. Song pages already hold that detail (W-0099). From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: 824 pages link to it.

---

## W-0162

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Slots' tables of the commonest songs in each slot, and its charts for what the page opens with, are in its HTML with scripts off.

### Context

The song, the opener year and the set one closer are settings. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: 823 pages link to it.

---

## W-0163

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

For the song the page opens with, Song walker's lists of what comes before, after and never after are in its HTML with scripts off, and so is the most typical show of each year.

### Context

The song, the range of years, the order and the chain between two songs are settings. Song pages already list a song's commonest neighbours (W-0099). From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: 823 pages link to it.

---

## W-0164

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

For the song the page opens with, Song length's chart, its longest and shortest performances and the share timed are in its HTML with scripts off.

### Context

The song and the chart's form are settings. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: 369 pages link to it.
- 2026-12-28: Reported by reviewers of the Skills repository on this site, checked in a browser against the current pages: once a point or a year in the chart is picked, the line under the chart drops the song's name and with it the link to its page. archive.org and deadlyarchive are named as sources with no link (the glossary's Length entry names archive.org the same way).

---

## W-0165

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Lineup's stints, changes, keyboard chair and with-and-without figures are in its HTML with scripts off.

### Context

Reading the stints chart and including songs played once still need a script. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: No filter but one, so nearly all of it is the same for every reader.
- 2026-12-28: Reported by reviewers of the Skills repository on this site, checked in a browser against the current pages: the notes name Ron McKernan by his nickname, Pigpen, as plain text, although he has a page. The link should name him in a way a reader can match to that page.

---

## W-0166

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Runs' figures by decade, its chart and its longest runs are in its HTML with scripts off.

### Context

Reading the chart by press and hold still needs a script. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: No filters; the chart is its only control.

---

## W-0167

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Set two's tables for every decade can be read with scripts off.

### Context

The decade is the page's one setting. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: One setting with few values.

---

## W-0168

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

The suites and the returns, in the order the page opens with, are in its HTML with scripts off.

### Context

The order and the find box are settings. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: Tables, with an order and a find box.

---

## W-0169

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Across the years' charts and tables, as the page opens, are in its HTML with scripts off.

### Context

The calendar's colour, the rank song, and the years and unit of Rise and fall are settings. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: Six sections, several with their own setting.

---

## W-0170

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Turnover's charts and tables, as the page opens, are in its HTML with scripts off.

### Context

The period and unit of In and out and the river's measure are settings. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: Five sections, several with their own setting.

---

## W-0171

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Oddities' ranked list, as the page opens, is in its HTML with scripts off.

### Context

The measure, the form, hiding fragments and the detail of a picked show are settings. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: Several settings that change the whole page.

---

## W-0172

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Show map's map, eras and nearest lineup changes are in its HTML with scripts off.

### Context

Reading the map by press and hold still needs a script. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: The map marks about 2,000 shows, so its size in HTML needs checking first.

---

## W-0173

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

Affinity's matrix for all years, and its most together and most apart pairs, are in its HTML with scripts off.

### Context

The range of years and leaving out pairs that segue are settings, and the matrix is worked out again in the browser for each range. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: The matrix has 100 songs each way, so its size in HTML needs checking first.

---

## W-0174

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

With scripts off, Search says it needs a script and links to the songs, shows and years, where the same shows can be reached.

### Context

The answer depends on what the reader types, so the search itself needs a script. From ADR-0036.

### Notes

- 2026-12-28: Added (owner's yes, 2026-12-28). How much work it takes has not been looked at.
- 2026-12-28: Place in the order: Last: the page that most needs a script.

---

## W-0175

status: needing_refinement
created: 2026-12-28
updated: 2026-12-28

### Outcome

The key figures at the top of the home page and of the songs landing pages are in their HTML with scripts off.

### Context

Both pages are otherwise complete. docs/js/lead.js draws the figures from data/leads.json; the older pages use it too, and their items cover theirs. From ADR-0036.

### Notes

- 2026-12-28: Added. How much work it takes has not been looked at.
- 2026-12-28: Place in the order: after Year in review, which has to settle how the build writes into a page in docs/.

---

## W-0176

status: done
created: 2026-12-28
updated: 2026-12-28

### Outcome

Previous and next sit in the same place on show pages, One show and Year in review: directly under the page's heading, above everything else about the show or year.

### Context

Owner, 2026-12-28: "Be consistent in the site itself but also with the norms people would expect". W-0155 gave the controls the same words, look and behaviour, not the same place. Repertoire's paging stays above the chart it pages.

### Notes

- 2026-12-28: Reported by reviewers of the Skills repository on this site, checked in a browser against the current pages: on show pages the controls come after the facts; on One show and Year in review they come before them. The reviews of W-0155 did not compare positions. Ready: one observable result. Not started.
- 2026-12-28: Started. Every page that has the controls was listed first: the show pages, One show, Year in review, and Repertoire, whose two page through a list and stay above the chart they page. One show had its line of place and song count between the heading and the controls, so that moves below them too. Review call: independent, asked for by the coordinator.
- 2026-12-28: Built and compared side by side at 320px, 390px, 200% text and desktop: the same place, gap, width and wording on all three. Independent review: Pass. Three smaller differences it found are fixed with it: the controls' text did not grow with large text on One show and Repertoire, Year in review kept its scroll position after a step where the show pages start at the top, and ADR-0035 did not say where Repertoire's paging sits. Completed.

---

## W-0177

status: done
created: 2026-12-28
updated: 2026-12-28

### Outcome

The older pages (W-0157 to W-0174) and the key figures (W-0175) are in a defined next phase, with its outcome, Done when, what is not in it, and order, and nothing in the backlog or the docs says they have no phase.

### Context

Owner, 2026-12-28: "Schedule the 18older pages fixes into a defined phase then I'll merge 13". Scheduling only: no page is converted.

### Notes

- 2026-12-28: Added and started. Phase 4 replaces "Later UI: pages built complete", which had no phase; the order is unchanged. W-0175 is included although it is not one of the 18, on the coordinator's reading. Review call: independent, asked for by the coordinator.
- 2026-12-28: Independent review: Pass with fixes. It found that Done when asked for less than the items do (every decade on Set two, every show's arcs, the year and weekday pages, glossary links, picking and paging) and that two phrases credited the owner with more than he said. All of its points are taken in; the changes were then checked by the author, not reviewed again. Completed.

---

## W-0178

status: done
created: 2026-12-29
updated: 2026-12-29

### Outcome

A write-up in research/ shows what is on which page today. One table has a row for every kind of page and every section on it: the question it answers, what it is about, every other place that answers the same question, and whether it reads as belonging on this page, on another, on its own or as part of a larger one, with the evidence or marked as a guess. It also lists every way to reach each kind of page (menu, home page, links, with what a phone shows) and every page name, heading and label that is not plain, with why and what renaming would do to addresses and links. Nothing on the site changes.

### Context

Owner, 2026-12-29: "I bet you there's a lot of duplication and reorganization that could probably be done", and of names, "song walker, oddities, one show, all those types of things". Discovery for the information map phase. The purposes in docs/page-register.md are the input for the question each page answers; the owner kept 17 of them on 2026-12-26, and we read his later words as reopening how the pages are organised and named. His yardstick (2026-12-28): "Don't make me think", "Follow idioms", "Be consistent in the site itself but also with the norms people would expect" (W-0155).

### Notes

- 2026-12-29: Added. Not started: it waits for the owner's go.
- 2026-12-29: Bounds: it reports overlaps and names; it does not decide what to merge, drop or rename. Proposed test for a plain name, for the owner to correct: a term Dead listeners use counts as plain where it is their ordinary word. Old addresses have to keep working whatever is renamed.
- 2026-12-29: Seen while preparing, on the build of d1918b6 in a browser emulating an iPhone 13; a starting point, not the finding. The menu is one row of 22 links, 2,037px wide on a 390px screen, with 3 links wholly visible. It does not stay on screen when the page scrolls. On Repertoire the link for the current page is off screen. Setlist search, Weekdays and Measures are not in the menu. The home page lists 24 pages under "Explorations", in a different order from the menu.
- 2026-12-29: Seen in the same look, overlaps to check: a song's neighbours, place in the show and lengths are on its own page and on Song walker, Slots and Song length; a show is on its own page and on One show (W-0160); stints are on the people pages and on Lineup; debuts are on Year in review and Turnover. One thing under two names: the menu says Show map where the page says Show map and eras, and Suites where the page says Suites and returns; the page called Measures is at glossary.html; "longest gap" on Songs is "longest absence" on Repertoire.
- 2026-12-29: Widened from the menu and names to what is on which page. Refined by a fresh agent, ready, and started. It moves Discovery done when 1. Review call: independent (`research-reviewer` and `feedback`), one review over both spikes, because a map drawn from wrong findings would move every page.
- 2026-12-29: Written up in research/W-0178-what-the-site-holds-now.md. Independent fact check and critique: missing rows and wording that decided the map early, both corrected; a second independent check found the Outcome met. docs/page-register.md is left as it is until a map is agreed. Completed.

---

## W-0179

status: done
created: 2026-12-29
updated: 2026-12-29

### Outcome

A write-up in research/ shows what people come to a catalogue like this to find, and how at least five comparable sites group content into pages, arrange their top level and phone menu, and name things. Each thing people come for carries its evidence (questions already raised for this site, tagged by kind of use, outside sources, or marked as a guess) and the taps it takes from this site's home page on a phone. It ends with two to four candidate ways to organise the site, each showing which content sits on which page, including at least one that does not keep today's pages as the units, with what each makes easy and hard. It does not choose one.

### Context

Owner, 2026-12-29: "this is like an information map. And that needs a little bit more thought and research." Discovery for the information map phase. Builds on research/W-0111-kinds-of-use.md (his four kinds of use, and tagging his past asks as a way to find what he comes for), research/W-0106 and research/W-0108 (how phish.net structures and links its data). His yardstick is on W-0178.

### Notes

- 2026-12-29: Added. Not started: it waits for the owner's go.
- 2026-12-29: Bounds: it hands back candidates and what they cost; choosing one is the owner's.
- 2026-12-29: Seen while preparing, in a browser emulating an iPhone 13; a starting point, not the finding. jerrybase.com has five top entries: Events, Songs, Musicians and Bands, Venues, Releases. baseball-reference.com opens a Menu button onto Players, Teams, Seasons, Leaders, Scores and more. setlist.fm has a Show Menu button. dead.net lists shows by venue and by year. relisten.net refused the visit. phish.net's robots.txt blocks Anthropic crawlers, so use W-0108 instead of visiting.
- 2026-12-29: Published guidance found: "Navigation is not a site map and does not need to list every part of your service" (GOV.UK Design System, https://design-system.service.gov.uk/patterns/navigate-a-service/); "Failing to indicate the current location is probably the single most common mistake we see on website menus" (Nielsen Norman Group, https://www.nngroup.com/articles/menu-design/). Neither is a measured result. interface-design leaves out two general claims as unproven: that a hidden menu always hurts phone use, and that broad, shallow menus are always better.
- 2026-12-29: Widened from the menu and names to what is on which page. Refined by a fresh agent, ready, and started. It moves Discovery done when 1. Review call: independent (`research-reviewer` and `feedback`), one review over both spikes, because a map drawn from wrong findings would move every page.
- 2026-12-29: Organisation and good UX are close to the same question, so the strong examples of W-0106 and the sites of W-0109 to W-0112 are opened again, this time for what is on which page and how a reader moves between pages on a phone. phish.net is not opened (its robots.txt blocks our crawlers); W-0108 stands for it.
- 2026-12-29: Modern sports analytics sites are added, because they put many measures about many things on a phone. Seven of them are read and recorded in their own table. Organisation is judged separately from design, so well organised sites with a poor design count.
- 2026-12-29: Written up in research/W-0179-ways-to-organise-the-site.md, with four ways. Independent fact check: Fail on the first draft (a false claim about the menu's width, claims wider than what was seen). Independent critique: Pass with fixes; the pick rested on part of the evidence and on a fault the runner-up shares, so the pick changed from way 2 to way 3. A second independent check: Pass with fixes; all were made and checked by the author, not reviewed again. Completed. No build item is added before a way is chosen.
- 2026-12-31: Both write-ups, these items and the phase text reworded to state each decision with its reason, and the questions in W-0179 paraphrased. No finding changed.

---

## W-0180

status: done
created: 2026-12-29
updated: 2026-12-29

### Outcome

The information map is a separate phase on this backlog, with its outcome in the owner's words where there are any, two discovery spikes that each name their question and what they hand back, no build items, and its order left open; phase 4 says what it depends on.

### Context

Owner, 2026-12-29: "Let's put that into a separate phase now that I'm thinking about it". Backlog text only: no menu, page or name changes, and no spike starts.

### Notes

- 2026-12-29: Added and started. His message just before, about the menu and names, was first read as work for the current change; nothing had been changed for it. Review call: independent, asked for by the coordinator.
- 2026-12-29: Independent review: Pass with fixes. All its points are taken in: the spikes were called independent and are not; how a reader reaches each page was missing; the owner's own asks were not named as evidence; some notes leaned towards an answer; and his words were joined or stretched in three places. The changes were then checked by the author, not reviewed again. Completed.

---

## W-0181

status: done
created: 2026-12-30
updated: 2026-12-30

### Outcome

A write-up in research/ says how formal ontologies, library and music catalogues, live music catalogues and the philosophy of music describe people, performances, songs and shows, and answers from them: how has each treated improvised or unfixed music beside a fixed song, and has any of them a concept more fundamental than song that covers Drums, Space and Casey Jones alike? It shows where they disagree or fail, tests each candidate concept against the same set of cases, and marks what was read at its source against what is inferred. No ontology is adopted, and no schema, page or menu changes.

### Context

What the site is organised by should follow from what exists in live music. So this starts from the ontology: presentation is left out, and what data is held is no limit. It is not a data model, though it may inform one. The working sentence is that a person performed in a performance of a song, at a show. "Song" does not clearly cover Drums and Space.

### Notes

- 2026-12-30: Added, refined and started. It informs Discovery done when 2: what the site is organised by. Bounds: it hands back what others did and how their concepts fare; choosing an ontology is a later step. Review call: independent (`research-reviewer` and `feedback`), because the ontology would sit under everything built after it.
- 2026-12-30: Written up in research/W-0181-prior-art-for-the-ontology.md. Independent review: Fail on the first draft (the pick hid its weakness on Space, the encyclopedia and the library standard were misreported, one example was wrong, people and shows were thin, and inferences were unmarked). All of these were corrected and checked by the author against the saved sources, not reviewed again. Completed. No ontology is adopted.

---

## W-0182

status: done
created: 2026-12-30
updated: 2026-12-30

### Outcome

A write-up in research/ compares the word others put in "a performance of a ___": rights societies and cue sheets, schema.org and Wikidata, setlist sites and Dead reference books, jazz, folk, classical and Indian classical usage, and the band and its crew. For each it gives their definition where they have one, and how they treat Drums, Space, Spanish Jam, an unnamed jam and tuning, or says that was not found. It tests a first proposal ("piece") against them and recommends a word. An independent check of the final version is recorded here. No ontology is adopted, and no schema, page or menu changes.

### Context

"A performance of ___" needs a word that means something and rules some playing out. The first proposal was "piece", defined as something the band could choose to play and that you would recognise if they played it again. Before choosing, see what others use. Follows W-0181.

### Notes

- 2026-12-30: Added, refined and started. It informs Discovery done when 2. Review call: independent, on the final version, because the word would sit under everything built after it.

- 2026-12-30: done. `research/W-0182-what-others-say-is-performed.md`. Others share no single word: work, tune, song and piece. Recommends "piece" with a changed definition: music with a name of its own, whose name people would use again if the band played it again. Weak on Space, which is in by custom, and it leaves out an unnamed jam that stands on its own.
- Independent check: the first version passed with fixes (published definitions of Space left out, the case for "song" too thin, the gap in the sentence not near the top). The same reviewer then read the revised version and passed it with two fixes (names for one night's playing are a borderline call; "every Dead source" was two). Those two were made as advised and not read again.
- Nothing is adopted. The word is open.

## W-0183

status: done
created: 2026-12-30
updated: 2026-12-30

### Outcome

A write-up in research/ proposes one rule for when a person belongs to a band, as opposed to performing with it, and says who decides under that rule and why. It compares how others decide membership and what they do when people dispute it. It runs the rule on Bruce Hornsby, Tom Constanten, Donna Jean Godchaux, Mickey Hart's years away, Robert Hunter, Vince Welnick, Warren Haynes in The Dead and John Mayer in Dead & Company, and names the cases it gets wrong. An independent check of the final version is recorded here. Concept only: no data model, schema, page or menu changes, and nothing is adopted.

### Context

Every relation needs a rule. Whether one band carries on another rests on who belonged, and nothing yet says what belonging is. The hard part is who gets to decide. Counting shared members was rejected for "carries on"; that does not settle belonging. Follows W-0181 and W-0182.

### Notes

- 2026-12-30: Added, refined and started. Two earlier candidates, neither adopted: that the person and the band both say they have joined, and a regular place in the lineup over a sustained period. Both are tested here. Review call: independent, on the final version, because "carries on" rests on this rule.
- 2026-12-30: done. `research/W-0183-who-belongs-to-a-band.md`. Proposed rule: a person belongs to a band when the two have taken each other on with no end in view; it lasts until the person leaves, is let go or dies, or the band ends. The two of them decide, at the time; later words are evidence. Out: Hornsby, and Hart from 1971 to 1974. In: Constanten, Donna Jean Godchaux, Hunter, Welnick, Mayer. Not settled: Warren Haynes in The Dead.
- Independent check: the first version failed (the rule as worded did not settle Hornsby, left out death, and cut a Welnick quote that bears on who decides). The rule was reworded and the same reviewer passed the revised version with four small fixes, which were made as advised and not read again.
- Nothing is adopted. The rule is open.

---

## W-0184

status: done
created: 2026-12-30
updated: 2026-12-30

### Outcome

One page, `docs/ontology.md`, holds every concept and relation worked out so far: what a performance is of, show, band, how one band relates to another, person, belonging, a person's part in a performance, venue, order within a show, writing, recordings and hearing. Each has its rule, the cases that test it, and its standing (settled, proposed or open). Contradictions between the parts are listed and left unresolved. An independent check of the final version is recorded here. Concepts and relations only: no data model, schema, page of the site, menu, or statement about what data is held.

### Context

The concepts were worked out one at a time on 2026-12-30. Three things were still open when this was added: who belongs to a band (W-0183 proposes a rule), which word to use for the thing performed, and where an unnamed jam belongs. Follows W-0181 to W-0183. It replaces the name-based definition of "piece" that W-0182 recommended.

### Notes

- 2026-12-30: Added, refined and started. It goes in `docs/` because it is reference that is not a decision; no ADR, because nothing in the repository changes to follow it yet. Review call: independent, on the final version, because later work would build on it.
- 2026-12-30: done. `docs/ontology.md`. Concepts and relations with their rules, cases and standing, then a list of where the parts clash or miss a case, and the three things still open. Some rules had never been worded and are worded there for the first time, as proposals.
- Independent check: the first version passed with fixes (one listed contradiction was not real, two failures were missed: the cover rule lets in the Dead, and "resumes" caught every later playing). The same reviewer read the revised version and passed it with three small fixes, which were made as advised and not read again.
- Only what is marked settled is decided. The contradictions are open.
- 2026-12-30: reworded so that each rule carries its reason and whether it is settled, proposed or open, and nothing about who said what.

---

## W-0185

status: done
created: 2027-01-01
updated: 2027-01-02

### Outcome

Each contradiction listed in `docs/ontology.md` (W-0184) is settled or kept open on purpose. When one is settled, the rule it touches is reworded with its reason, its entry says how it was settled and keeps its number, and the other rules and entries are checked against the new wording. Concepts and relations only, as in W-0184.

### Context

The page lists 17 places where the parts clash or miss a case. They are being settled one at a time, starting with 8: whether a band that covers another starts to carry it on when a past member joins late.

### Notes

- 2027-01-01: Added, refined and started. Review call: each settled rule is run word for word on the page's own cases by its author. An independent check comes when the last one is settled, because the rules lean on each other.
- 2027-01-01: 8 settled. For one band to carry on another, someone who belonged to the first must be there when the second forms. Run on the page's cases: every band listed in stays in, every band listed out stays out. 7 narrows to who belonged among those who form a band. 12 gains a point: the cover rule as worded would stop Dark Star Orchestra covering the Dead if a past member joined late. Checked by its author only.
- 2027-01-01: 12 settled. One band covers another only when it was formed to play that band's music, with nobody who belonged to that band there at the start. Playing one of its songs makes no relation between the bands. Covering is worded as a relation throughout, not as a kind of band. Run on the page's cases: Dark Star Orchestra covers the Dead, the Dead cover nobody by playing one song, and no band that carries on another also covers that same band. 1 is still open, and narrows to whose music a shared repertoire counts as. Checked by its author only.
- 2027-01-01: 1 settled. What counts is which band the new one set out to follow, not whose songs it plays. "Carries on" and "covers" are both reworded to say so, and now differ only in whether someone who belonged to the first band was there at the start. Run on the page's cases: the invented band carries on Dead & Company and has no relation of its own to the Dead; every other band stays where it was. Two weak spots are noted under "carries on": intention is a judgement when nobody said, and the rule does not say if a band can follow two. Checked by its author only.
- 2027-01-01: 11 settled. "A member's own band" was a kind of band. It is replaced by a relation between a person and a band: a person formed a band. Forming a band and that band carrying on another are different relations, so Phil Lesh and Friends can have both. The wording of the "formed" rule is a proposal. Checked by its author only.
- 2027-01-01: 2 settled, by use. Two answers were consistent: a one-off jam is a piece played once, or a performance of no piece. It should not be on a list of what was played only once, so it is a performance of no piece. The page now opens with the questions the ontology has to answer, two so far. Proposed with it: being a jam is said of the performance, not worked out from having no piece. Two things came to light. As the rule in 3 stands, a band's own song, played once and by nobody else, would be missing from a list of what was played only once. And no concept says when anything happened, which a question about summers needs. Checked by its author only.
- 2027-01-02: 3 settled. The thing a performance is of is a composition, and Drums and Space are both compositions. "Piece" goes because it says too little. The rule is proposed: music settled beforehand, or kept from one playing to the next, so a song written and played once counts, and a free one-off jam does not. Run on the page's cases: Casey Jones, Dark Star, Spanish Jam, Drums and Space stay in; a free one-off jam stays out. Left open: how much must be settled beforehand, tuning, the Main Ten, and whether a jam inside a song counts as a one-off jam. Checked by its author only.
- 2027-01-02: A jam inside a song is settled: it is part of that performance of the song, not a performance of its own, so only a jam that stands alone is a one-off jam. Run on the page's cases: the jam in Playing in the Band is not counted, Spanish Jam is still a performance of a composition, and a free jam that stands alone is still counted. A jam left over from a song that is interrupted and resumed has not been looked at. Still open: when a performance happened, including a song played after midnight. Checked by its author only.
- 2027-01-02: When something happened is settled: a performance happens at a time, a show starts and ends, a show's date is the day it started, and a composition has no date of its own. Proposed answers to 5 (hearing live does not need a show), 10 (The Other Ones and The Dead are one band, renamed) and 14 (a venue need not be in a city). Run on the page's cases and against the other rules: no clash found. The early and late shows at one venue share a date and stay two shows. A broadcast replayed later is a recording. 16 is still open. Checked by its author only.
- 2027-01-02: Correction to 10: The Other Ones and The Dead are two bands, and each carries on the Grateful Dead. The renaming relation is settled, with the Warlocks as its case. What makes a change of name the same band is open. 16 was decided directly: the Main Ten inside Dark Star was part of that performance. The other open points were worked through with the settled rules only: proposed answers to 4 and part of 15 and 17; 6, 7, 9, 13 and the rest left open. An independent review of the whole page failed the first draft on three points (16's standing, 13 deciding what 6 leaves open, and a detail behind 4); its findings were applied. The venue and hearing rules are worded as first settled, with the changes to them marked as proposed.
- 2027-01-02: Proposed: Fare Thee Well is a band and its concerts are shows, and five concerts does not count against it. The proposed belonging rule left all its members out, because they took each other on with an end in view. Reworded: taken on as part of the band, with no end set for the person short of the band's own, with no count of shows or years. Run on the page's cases: Constanten, Godchaux, Welnick, Mayer and Hunter stay in, Hornsby and Hart in his gap stay out of the Grateful Dead, Warren Haynes stays unsettled, and the seven in Fare Thee Well come in. Two cases it may get wrong are noted on the page. Checked by its author only.
- 2027-01-02: Undecided cases are listed on the page as open, to be picked up when using the ontology runs into one. An independent review found nine points (one wording of a settled point that took in part of a proposed rule, and stale or unclear wording); fixed, not yet re-read. The item stays active.
- 2027-01-02: Settled: a show is a person or a band performing for an audience, in one place, as one event. Someone playing a concert alone gives a show. It does not make one person a band. Settles contradiction 13.
- 2027-01-02: Settled: a work layered from many performances is something new made from them, and hearing it is not hearing any of them. Settles contradiction 17. Proposed with it: it is not a recording in the page's sense. What kind of thing it is stays open.
- 2027-01-02: Settled: the Main Ten and Playing in the Band are one composition, and that song's history starts with the riff. Proposed with it: a composition stays the same one as it develops.
- 2027-01-02: Done. Each contradiction is settled, has a proposed answer, or is listed on the page as open on purpose, and the proposed lines stay proposed. The final independent review of the whole page and the item's other changes passed with fixes (two stale or missing statements, three small gaps), and a re-read of the fixes passed, including the earlier round's.

---

## W-0186

status: done
created: 2027-01-01
updated: 2027-01-01

### Outcome

A write-up in research/ says, from their own documentation, what Roon and the Music Genome Project (Pandora's) treat as the thing a performance is of; how each handles one-off jams, medleys, Drums, Space, ragas and Umphrey's McGee's Jimmy Stewarts; whether either has structure as something of its own; and whether either treats improvising as composing. It says where their documentation is silent or could not be read. It ends with what this means for contradiction 3 in `docs/ontology.md`. An independent check is recorded here. The rule for a piece is not changed.

### Context

What a piece is stays open (contradiction 3, W-0185). Two ideas are on the table. One is composition, a concept the ontology lacks, and with it the question of whether a composition has to be written on purpose, or can be made by improvising. The other is that a piece is a structure the players know before they start, which would put a raga, Drums and a planned jam on one line with a written song. Follows W-0181, which did not look at either source.

### Notes

- 2027-01-01: Added, refined and started. Discovery only. Review call: independent, on the final version, because the rule for a piece rests on it.
- 2027-01-01: Done. Write-up: `research/W-0186-roon-and-the-music-genome-project.md`. Roon has a composition that exists however few times it is played; the Music Genome Project describes recordings and has nothing they are performances of. Neither says whether improvising is composing. An independent reviewer read it twice: pass with fixes both times, all applied, the last seven not read again. The rule for a piece is unchanged; contradiction 3 now has four candidate rules in the write-up.

---

## W-0187

status: done
created: 2027-01-02
updated: 2027-01-02

### Outcome

No live instruction in this repository names a skill called `decisions`, which the Skills repository does not have; they name `adr`.

### Context

The `decisions` folder in Skills holds one decision record and no skill, so an instruction that names it as a skill leads nowhere.

### Notes

- 2027-01-02: Done. Three lines changed, in `.github/copilot-instructions.md` and `docs-adr/README.md`; a search finds no other live one. Past backlog notes are left as written. On this branch because one pull request is open at a time.

---

## W-0188

status: done
created: 2027-01-02
updated: 2027-01-02

### Outcome

A plan in research/ says, starting from `docs/ontology.md`, which concepts and relations get a page, what each page is for and holds, how pages link, what happens to every page the site has now, how that relates to the four ways in W-0179, how it changes phase 4, and the next phase's outcome and items as thin slices in order. It marks where it leans on an ontology line that is not settled, where data is not held, and where a trial on a phone would test it.

### Context

The information map was paused while the ontology was worked out. The ontology now says what things exist and how they relate, which is what a map of pages needs. Planning only: nothing on the site or in the data changes, and no build item is added until a map is agreed. It moves the phase's Discovery done when 2.

### Notes

- 2027-01-02: Added, refined and started. The ontology is read at commit 984c004 on pull request 15. Review call: independent, because the build phase would follow this map.
- 2027-01-02: Reviewed by an independent reviewer, twice; all findings fixed. The plan is in research/W-0188-information-map-from-the-ontology.md.
- 2027-01-02: Pull request 15 has merged. The plan now reads the ontology on main; the only change to it since 984c004 is that Drums and Space are stated as settled.
- 2027-01-02: Revised after a second review: the Main Ten merge, controls, old addresses, a script table by page and a mockup test before the first slice. Reviewed independently; findings fixed.
- 2027-01-02: Two reprise pages join the first slice under the resumes rule: Playing in the Band Reprise and Not Fade Away Reprise. Hey Jude Reprise is mostly played without Hey Jude and stays open. Reviewed independently.
