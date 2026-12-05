# Backlog

> Managed with the `backlog-manager` skill; executed with `backlog-worker`.
> Items appear in creation order, which is priority order. IDs are sequential and never reused. Items are never deleted.

---

## Guiding Policy

**Diagnostic**: Grateful Dead live performance data is spread across several public sources. They overlap, they disagree on details such as venue and show boundaries, and none of them records where each fact came from. Nobody can analyse the shows reliably until the data sits in one place with its provenance and its disagreements intact.

**Policy**: Phase 1 only stores. Collect historical Grateful Dead live performance data from public sources into SQLite, then export it as CSV and JSON. Analysis is a later phase and is not in this backlog.

**Rules**
- Extraction uses APIs and deterministic parsers (BeautifulSoup, lxml, regex). No LLM in extraction.
- Every fact records the source it came from.
- When sources disagree, never overwrite. Record both values and both sources in a conflicts table.
- Re-running a job gives the same rows and the same exports.
- Be polite to sites: cache responses, throttle (default 1.5 seconds between requests), and respect robots.txt. Tests run offline on saved fixtures.
- Read status and headers, not just the body. Obey `Retry-After` and rate-limit headers first; back off only when they are missing (ADR-0010).
- Sources describe different things. archive_org and etree describe recordings (many per show, with uploader-typed metadata); others describe shows, setlists, or personnel. Recordings attach to an event and do not define it. What each source is good at is recorded in `docs/sources.md`.- Secrets come from environment secrets only.

**Explicit trade-offs, what phase 1 does not do:**
- No analysis, scoring, or recommendations.
- No LLM calls at any point in collection.
- No crawling a source by date when it can be looked up by identifier (etree is looked up by SHNID only).
- No paid sources until the free ones work (grateful_stats is deferred).
- No hosted database or service. SQLite, CSV, and JSON only.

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

Order follows the build order. Each stage has a gate, and the order may change as we learn. Only the next two stages are broken down. Revise this file after each item closes.

**Now**
1. W-0002 (done): Stage 0, foundation (schema, idempotent load, CSV/JSON export, manual Actions run)
2. W-0003: Verify the unverified scaffolding (`sync-skills`, devcontainer)
3. W-0004 (done): Spike archive_org
4. W-0014 (done): Polite fetch client (header-driven pacing, robots.txt, cache)
5. W-0015 (active): Explore the sources and record what each is good at
6. W-0016 (done): Treat challenge pages as errors, not content
7. W-0005: Stage 1, archive_org for 1977-05-08

**Next**
8. W-0006: Spike jerrybase
9. W-0007: Stage 2, jerrybase for 1977-05-08 and 1970-02-14, plus the conflicts table

**Later, not yet broken down**
10. W-0008, W-0009, W-0010: Spikes for etree, jerrygarcia, deadlists
11. W-0011: Stage 3, etree, jerrygarcia, deadlists, one at a time
12. W-0013: Stage 4, scale to May 1977 through GitHub Actions

**Deferred**
- W-0012: Spike grateful_stats (paid key)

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

status: ready
created: 2026-12-05
updated: 2026-12-05

### Outcome

Each of these has been run and its result recorded in `PROGRESS.md`: the `ci`, `copilot-setup-steps`, `sync-skills`, and `stage0` workflows on GitHub, and a devcontainer build on Python 3.12 with its `postCreateCommand` completing. Any failure is fixed or turned into a new item.

### Context

The tooling and workflows were validated locally with lint, format, tests, and mypy only. The workflows and the devcontainer have never been run. No MCP servers are configured (ADR-0007), so there is nothing to verify there.

### Notes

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

status: ready
created: 2026-12-05
updated: 2026-12-05

### Outcome

All circulating archive_org recordings of 1977-05-08 load as recordings attached to one event. Each row records archive_org as its source. Tests pass offline on the saved fixtures, and a second run gives the same rows and exports.

### Context

Stage 1 of the build order. Depends on W-0002 and W-0004, both done.

Gate: all circulating recordings attach to one event, and the tests pass offline.

### Notes

Unblocked, and W-0014 (fetch client) is done: fetch through `src/fetch.py`. Fixtures: 23 recordings in `tests/fixtures/archive_org/`. Venue is spelled three ways across them, so the event key must stay venue-free (ADR-0004). Decide what "circulating" means: all 23 sit in the `etree` collection; 15 are also `stream_only`.

---

## W-0006

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` confirms or corrects the jerrybase hypothesis. It covers the page structure for setlists, personnel, and SHNID to Archive.org pairs for 1977-05-08 and 1970-02-14, how the two 1970-02-14 shows are labelled, and the robots.txt position. Saved HTML fixtures are committed.

### Context

Hypothesis: server-rendered HTML with setlists, personnel, and SHNID to Archive.org pairs. Needed before W-0007.

Exploration (W-0015, slice 1): the home page is server-rendered and links `/events?year=1977` and `/acts/grateful-dead`. robots.txt disallows `/*sources*`, `/*images*` and `/event_sources`, so the SHNID to Archive.org pairs may sit on a disallowed path. The spike must check each path against robots.txt before fetching, and say so if the pairs are out of reach.

### Notes

Refine to `ready` once W-0005 is underway.

---

## W-0007

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

jerrybase data for 1977-05-08 and 1970-02-14 is loaded. Where jerrybase and archive_org disagree, both values and both sources appear in the conflicts table and neither is overwritten. 1970-02-14 produces two separate events, early and late.

### Context

Stage 2 of the build order. Depends on W-0002 (load rule), W-0005, and W-0006.

Gate: differences land in the conflicts table with nothing overwritten, and 1970-02-14 gives two separate events.

### Notes

- The event key is date plus show number, never the venue (ADR-0004).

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

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` confirms or corrects the jerrygarcia hypothesis. It covers the show list page structure, how early and late shows are labelled, and the robots.txt position. Saved HTML fixtures are committed.

### Context

Hypothesis: server-rendered show lists with early and late show labels.

### Notes

---

## W-0010

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` identifies the underlying detail endpoint that deadlists loads on the client, with its request shape, response fields, and robots.txt position. Saved response fixtures are committed. If no usable endpoint exists, the result says so and recommends dropping the source.

### Context

Hypothesis: the pages load client-side, so scraping the HTML returns nothing useful.

Exploration (W-0015, slice 1) suggests otherwise: the home page is server-rendered with links like `browse.php?year=1975` and `browse.php?date=`. The spike should check whether a date page holds the setlist in the HTML before looking for a hidden endpoint.

### Notes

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
- Not yet run against a live site. The W-0015 exploration run is the first check; record the headers each source sends in `docs/sources.md`.
- Cached responses never expire. Add a refresh option when a source needs one.

---

## W-0015

status: active
created: 2026-12-05
updated: 2026-12-05

### Outcome

`docs/sources.md` has one row per source saying what it is good at (events, setlists, personnel, venues, recordings, identifiers), what it is weak at, how trustworthy its data is, what a lookup costs, and which rate-limit headers it sends. It is based on real responses captured through `src/fetch.py` by a workflow run, not on guesses. The spikes W-0006, W-0008, W-0009 and W-0010 start from it.

### Context

archive_org and etree describe recordings: one show has many, and the metadata is typed by uploaders, so it is lower trust. The other sources describe shows. Knowing which source to believe for which field comes before writing loaders for them. The build environment has no network, so the exploration runs as a workflow, like the W-0004 spike.

Gate: `docs/sources.md` covers all five free sources with evidence (saved headers and sample pages in the run artifact), and each spike item names the fields it will take from its source.

### Notes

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
