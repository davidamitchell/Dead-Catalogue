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
- Secrets come from environment secrets only.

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
2. W-0003: Verify the unverified scaffolding (workflows, devcontainer), blocked until PR #4 merges
3. W-0004: Spike archive_org
4. W-0005: Stage 1, archive_org for 1977-05-08

**Next**
5. W-0006: Spike jerrybase
6. W-0007: Stage 2, jerrybase for 1977-05-08 and 1970-02-14, plus the conflicts table

**Later, not yet broken down**
7. W-0008, W-0009, W-0010: Spikes for etree, jerrygarcia, deadlists
8. W-0011: Stage 3, etree, jerrygarcia, deadlists, one at a time
9. W-0013: Stage 4, scale to May 1977 through GitHub Actions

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

- Includes starting `stage0.yml` by hand and confirming it uploads `stage0-exports`.
- Blocked until PR #4 is merged. It supersedes PRs #1 and #2, which were closed and folded into it, so the workflows reach `main` only through #4.
- ADR-0001 expects the CI workflow to run on 3.12. Confirm here.

---

## W-0004

status: ready
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` confirms or corrects the archive_org hypothesis. It states which API endpoints return recordings and tracklists for 1977-05-08, the fields available, how recordings of one show are grouped, any rate limits, and the robots.txt position. Saved response fixtures for 1977-05-08 are committed.

### Context

Hypothesis: archive_org has a public JSON API with recordings and tracklists. The saved fixtures let W-0005 be tested offline.

### Notes

---

## W-0005

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

All circulating archive_org recordings of 1977-05-08 load as recordings attached to one event. Each row records archive_org as its source. Tests pass offline on the saved fixtures, and a second run gives the same rows and exports.

### Context

Stage 1 of the build order. Depends on W-0002 (done) and W-0004.

Gate: all circulating recordings attach to one event, and the tests pass offline.

### Notes

Waiting on W-0004 (W-0002 is done). The backlog has no depends-on field, so this item is held at `needing_refinement`. Move it to `ready` when W-0004 is done.
---

## W-0006

status: needing_refinement
created: 2026-12-05
updated: 2026-12-05

### Outcome

A written spike result in `learnings.md` confirms or corrects the jerrybase hypothesis. It covers the page structure for setlists, personnel, and SHNID to Archive.org pairs for 1977-05-08 and 1970-02-14, how the two 1970-02-14 shows are labelled, and the robots.txt position. Saved HTML fixtures are committed.

### Context

Hypothesis: server-rendered HTML with setlists, personnel, and SHNID to Archive.org pairs. Needed before W-0007.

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
created: 2026-12-06
updated: 2026-12-06

### Outcome

`github-datasources/` holds an audit of public GitHub repos with Grateful Dead and related-band setlist data: a CSV index, a readable index with completeness and authorship findings, and an analysis-ideas document.

### Context

Requested outside the build order. Documentation only; nothing is ingested. Discovery was rate-limited, so the index is broad, not exhaustive.

### Notes

Follow-up candidates, not scheduled: fork the repos listed in REPO_INDEX §7, and check W-0007 source choices against the lineage map. A second wider sweep added 30 repos and three new upstream sources.
