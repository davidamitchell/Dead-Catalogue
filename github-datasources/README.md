# GitHub data sources audit

Snapshot date: **2026-12-06**. Scope: public GitHub repositories holding Grateful Dead setlist data, plus adjacent bands (Jerry Garcia Band, Dead & Company, Joe Russo's Almost Dead, Phish, Widespread Panic, Umphrey's McGee).

| File | Contents |
|---|---|
| [`repos.csv`](repos.csv) | Machine-readable index: one row per repo (76 rows; sweep 2 added 30) |
| [`REPO_INDEX.md`](REPO_INDEX.md) | Readable index, completeness findings, authorship assessment |
| [`ANALYSIS_IDEAS.md`](ANALYSIS_IDEAS.md) | Analysis ideas the repos are pursuing, and ideas for later phases |

## Method

1. Discovery (two sweeps): sweep 1 and sweep 2 used `gh search repos` (keywords, topics, name/description variants, sorted by update) and `gh search code` (song-title strings, source names such as jerrybase, deadlists, setlist.fm, headyversion) across all of GitHub, not only forks. About 450 candidate repos were screened by name, description, size and file listing; those holding data were cloned. Search hit API rate limits partway, so discovery is broad but **not exhaustive**. Not covered: private repos, GitLab and other hosts (alxndr moved almost-dead-net to GitLab), Kaggle, Hugging Face, Zenodo.
2. Each candidate was cloned in full (not shallow) and its data files located and profiled with deterministic scripts (row, show, date range, schema).
3. Git stats come from `git log` (commit count, first and last commit date).
4. Authorship assessment is heuristic. Evidence used: `Co-authored-by` trailers naming AI models, author names such as "Claude", and agent files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor`, `.claude`). Repos with none of these and pre-2023 history are marked "Unlikely". "Likely/Possible/Unclear" are judgement calls.
5. Stars and licence come from `gh api` on the snapshot date.

## Completeness definitions

- **Domain** = which shows are covered (date range, share of known shows, shows with setlist rows).
- **Range** = which fields are captured per show/song (venue, sets, segues, durations, personnel, recordings, geo, weather, ...).
- Domain is measured against a **consensus spine**: 2,120 pre-1996 shows that have setlist rows in at least 4 of 9 core datasets (gdshowsdb, jerrybase via luke-galt, steal-your-stats setlist.fm, deadlists via matthewepler, Conair94, maximinus, jrdonovan, McLain, gdql). Sanity check: 1975 has only 4 spine shows, matching the real touring hiatus. Spine coverage is relative to consensus, not truth. Commonly quoted totals are about 2,300 shows (docxology cites 2,318).

## Tier legend

- **A** Grateful Dead setlist corpora (a dataset you can load).
- **B** Dead-adjacent: recordings, ratings, mood, apps, schemas without data.
- **C** Related bands.

## Caveats

- Counts were taken from committed files as of the snapshot; some repos fetch data at run time.
- Licence `none` means no licence file: data reuse rights are unclear. Several datasets are scrapes of third-party sites (deadlists.com, jerrybase.com, setlist.fm, DeadBase), so upstream terms apply.
- `matthewepler/deadlists` contains personal e-mail addresses (caretaker field). Do not ingest that field.
- Scratch clones and the profiling script were kept outside the repo; they can be added on request.
- This audit is Phase 1 context only. Nothing here is ingested into Dead-Catalogue.
- Sweep 2 rows (A23–A33, B15–B30, C12–C14) report their own counts. Their spine percentages were not recomputed against the original 2,120-show spine: against a recomputed date-level consensus of 2,298 dates, dead-metadata reaches about 86%, deadiverse 85% and jeffscottbrown 78% (dates with songs).
