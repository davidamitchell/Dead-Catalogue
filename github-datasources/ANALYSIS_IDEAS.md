# Analysis ideas seen in the repos

Phase 1 of Dead-Catalogue is storage only. Everything below is context for a later phase. It is not backlog work. Claimed results are the repos' own and were not reproduced.

## 1. Ideas implemented in the repos

| Idea | Repo | What it does | Claimed result / notes |
|---|---|---|---|
| Markov next-song prediction, split by keyboardist era | luke-galt | Transition matrices over cleaned jerrybase setlists, trained per era | 49% top-5 hit rate vs ~15% baseline |
| Setlist graph / GNN | Conair94 | Songs as nodes, segue transitions as edges, each edge linked to its source show; interactive `graph_data.json` | Includes dataset card and audit docs |
| Year-from-setlist classifier | Grateful-Dead-Setlist-Classifier | Naive Bayes on song bag-of-words to predict year | ~80% |
| Predict next Dead & Co setlist | mwshumway | Frequency/recency modelling on 2015–24 shows | Student-style; small |
| Rating-aware recommender | DeadRecs | Headyversion votes + IDF-weighted Jaccard similarity of setlists + GNN to recommend recordings | Needs ratings data |
| Mood / "concierge" labelling | Deadhead-Concierge | LLM-generated mood, energy and audio-quality tags per show with a research confidence and source keys | ~179 shows; labels are LLM output, not ground truth |
| Domain query language | gdql | SQL-like language with segue operators (`>`, `>>`), length filters, lyrics FTS, song aliases | Good model of the questions people actually ask |
| Show ranking | deadrank | Rank shows by setlist features and community signals | Flat CSV; little documentation |
| Career totals by writer | darkstar-project | Songs per year and per songwriter (Hunter, Weir, Barlow...) | 2019 snapshot |
| Weather and tempo joins | maximinus | Daily and hourly weather per show; BPM/measured time planned | Weather done for 1,798 shows; BPM never populated |
| Geocoded tour maps | adart1002, cdhaskett, sonnyrae, to-fill-the-air | Map shows by lat/lon, filter by era | Nominatim geocoding |
| Archive/Plex/Play Dead joins and community votes | dead-db | Which shows you own, which are in the vault, how the community rates them, exposed via MCP tools | Local only |
| Public prediction scorecard | phish-predict | Daily top-N song predictions graded next morning | 2026 only; Phish |
| Bot-refreshed trend summary | phish_setlists | Daily Actions run that rewrites `SUMMARY.md` | A pattern for reproducible refresh |
| Catalog-overlap and teases | almost-dead-net | Flags GD/JGB core vs cover songs, tease tracking, segue types, "showgap" (shows since last played), star ratings | Richest per-performance schema seen |
| Calendar gap finding | levinmat | Dates that never had a show | Script only |
| Category-theory interpretation + claim ledger | docxology | Performances as morphisms, every claim linked to evidence | Strong provenance idea; heavy theory |
| Fan-recording corpus mining | moberlin8 | IA reviews, GDAO tree and podcast transcripts embedded into a FAISS index | 234 shows only |
| Lyric NLP | GonGitNow | Lyric features per song | No data committed |
| Model-composed pages over a verified catalog | deadbot | LLM plans a page; server validates every entity against the DB before rendering; evals folder | Editorial-layer idea; all facts traceable to rows |
| Data-cleanup case study with decision log | grateful-dead-touring-map | Geocode confidence tiers, 74 logged edits, 32-show spot check against recordings, travel-distance estimate (~850k miles) | Best auditability seen |
| Setlist flow visualisations | dead-setlist-flow | Bow-tie, position Sankey, icicle and merged graph of every setlist | Derived from gdshowsdb |
| Song-structure and tuning research | fifteen-songs-dataset | 2,617 soundboard versions of 15 songs aligned and retuned from audio | Audio MIR, not setlists |
| Songwriter network | Grateful-Network | 26 writers x 183 originals as an igraph network | CC0 data |
| Jam-quality scoring from audio | setbreak | 180+ spectral features per track, jam scores, segue chains | Needs your own tapes |
| Chord-progression song identification | jerry-in-a-box | Matches played chords to a Garcia/Dead progression DB | Songs only |
| Recording ratings and best-tape choice | dead-metadata | Per-show average rating, best recording, SBD/AUD source types across 17.8k recordings | jerrygarcia.com + archive.org |
| Setlist prediction for other bands | panic-setlist-predictor, concert-setlist-oracle | Walk-forward backtests of next-show prediction | Widespread Panic and generic |

## 2. Ideas this audit suggests for later phases

Each is feasible from data that Phase 1 will already hold, so none needs a new source.

1. **Cross-source disagreement report.** Diff song counts and set order per show across gdshowsdb, jerrybase, deadlists and setlist.fm. This is the conflicts table in action and gives a measured error rate per source (the audit only measured date coverage).
2. **Spine as a quality gate.** Publish the consensus-spine method: any show appearing in only one source gets flagged for manual review.
3. **Gap and rarity metrics.** `showgap` (shows since last performance) is useful and cheap to compute from performances. almost-dead-net shows the schema.
4. **Segue graph with provenance.** As Conair94 does, but with each edge counted per era and per source, so disagreement is visible.
5. **Era segmentation by personnel.** docxology has the only personnel intervals. Use them rather than keyboardist heuristics.
6. **Duration modelling.** Only deadlists, gdql and maximinus have durations; compare them to find systematic bias between sources.
7. **Next-song baseline.** The 15% baseline vs a Markov model gives an honest yardstick before anything more complex.
8. **Cross-band comparison.** Reuse the same schema for JGB, Dead & Co, JRAD and Phish to compare repertoire overlap and jam-band set structure.
9. **Recording-quality join.** archive.org source types (SBD/AUD) against ratings (Headyversion) to ask which show features predict highly rated recordings.
10. **Lineage-aware deduplication.** Many repos are copies (see REPO_INDEX §2). Any later benchmark should dedupe by lineage, otherwise it counts one source several times.
11. **Cancelled / placeholder audit.** jerrybase mirrors and deadiverse list cancelled dates; comparing them to the setlist sources shows which "shows" never happened.
12. **Show-level recording quality as a fact.** dead-metadata and deadbot both attach recordings and ratings per show; storing them as facts with a source fits the existing recordings table.

## 3. Pitfalls other repos show

- Cancelled and placeholder events mixed with real shows (jerrybase DB, deadiverse). Keep a status field and filter at export.
- Per-row provenance with a single winning source (deadbot) does not capture disagreement; this project's conflicts table does.
- Documented columns that are empty (maximinus BPM, gdql rating). Test non-null rates in CI.
- Date formats mixed within one file (deadrank). Normalise to ISO at load.
- Venue, city and state in a single string (luke-galt, goudarooni). Keep the raw string and parse separately.
- Duplicate show records on the same date (docxology). Key on date plus show number.
- Unevaluated spreadsheet formulas in exports (almost-dead-net).
- Committed DB files that the README says are ignored (Conair94).
