# Repo index

Full per-repo fields (exact data path, format, sources, dimensions, gaps, commits, first/last commit, licence, stars, authorship evidence) are in [`repos.csv`](repos.csv). This page summarises and interprets. Snapshot: 2026-12-06.

## 1. Grateful Dead setlist corpora (tier A)

Spine coverage = share of the 2,120-show consensus spine (see README). Dates = distinct show dates in the file.

| ID | Repo | Data location | Format | Dates | Songs rows | Spine % | Commits | First → last | AI-written? |
|---|---|---|---|---|---|---|---|---|---|
| A01 | jefmsmit/gdshowsdb | `data/gdshowsdb/YYYY.yaml` | YAML | 2298 | 39,774 | 96.5 | 282 | 2013-01 → 2026-02 | Mostly human; 17 Claude maintenance commits |
| A02 | maximinus/GratefulDeadDatabase | `GDD/database/gd.db` | SQLite | 2059 | 39,157 | 95.9 | 195 | 2021-03 → 2024-02 | Unlikely |
| A03 | gdql/gdql | `run/embeddb/default.db` | SQLite + JSON | 2014 | 37,180 | 94.4 | 101 | 2026-02 → 2026-04 | **Confirmed** (≥88 Claude trailers) |
| A04 | Conair94/Grateful-Dead-Setlist-Dynamics | `data/raw/grateful_dead.db` | SQLite + JSON | 2300 | 37,551 | 91.5 | 112 | 2025-12 → 2026-11 | Likely (AGENTS/GEMINI.md) |
| A05 | luke-galt/grateful-dead-exploratory-analysis | `data/jerrybase_setlists_precleaned.csv` | CSV | 2246 | 40,502 | 97.5 | 54 | 2026-10 → 2026-12 | Assisted (disclosed) |
| A06 | nathanhbsimmons/steal-your-stats | `.cache/gd-setlists.json` | JSON | 2294 | 38,369 | 97.4 | 269 | 2025-08 → 2026-12 | **Confirmed** (≥164 Claude trailers) |
| A07 | MichaelAdamBerry/darkstar-project | `data/gratefulSetlist.json` | JSON | 2296 | 37,840 | 94.5 | 17 | 2019-01 → 2019-07 | Unlikely |
| A08 | jzimmerman135/deadrank | `data/setlist.json`, `data/shows.csv` | JSON/CSV | 2296 | 37,840 | 94.5 | 7 | 2024-05 → 2024-06 | Unlikely |
| A09 | matthewepler/deadlists | `node/scrape/output/YYYY.JSON` | JSON | 2299 | 42,595 | 98.3 | 2 | 2015-03 | Unlikely |
| A10 | ednunezg/deadlyarchive-data | `shows.csv`, `setlists.csv`, `songs.csv` | CSV | 2502 | 39,888 | 94.9 | 10 | 2024-11 | Unlikely |
| A11 | docxology/grateful_data | `data/archival/*.json` | JSON | 2312 | 40,757 | 96.7 | 32 | 2026-05 → 2026-12 | Likely |
| A12 | adart1002/grateful-dead | `data-pipeline/output/shows.json` | JSON | 2287 | n/a | 97.2 | 4 | 2026-06 → 2026-08 | Unclear |
| A13 | alexscott812/gd-db | `data.yaml` | YAML | 2274 | 34,266 | 82.4 | 4 | 2021-12 → 2022-01 | Unlikely |
| A14 | jrdonovan/grateful-dead-api | `setlists/YY/MM.DD.YY.json` | JSON | 2302 | 37,101 | 99.2 | 3 | 2018 | Unlikely |
| A15 | mclainwilkinson/Grateful-Dead-Datamining | `setlists.sqlite` | SQLite | 2308 | blob | 99.3 | 6 | 2018 | Unlikely |
| A16–A20 | CMU/1972–95 derivatives (Classifier, gdScraper, gd_setlists, jerryPycia, GratefulDeadProject) | various CSV/JSON | CSV/JSON | 1563–2030 | ≤35k | ~75 (1972–95 only) | 5–12 | 2018–2026 | WalrusQuant likely; rest unlikely/unclear |
| A21–A22 | DeadBase XI OCR; 1977 atlas | OCR txt; single HTML | text/HTML | n/a | n/a | n/a | 2–28 | 2026 | 1977 atlas confirmed AI |

## 2. Completeness findings

### Domain (which shows)

- Best date coverage: **jrdonovan, McLain, matthewepler/deadlists** (≥98% of spine). Best with *song rows*: **deadlists (42.6k), luke-galt/jerrybase (40.5k), gdshowsdb (39.8k)**.
- Only **deadlyarchive-data** reaches before 1965-04 (to 1963-02, pre-Dead jug-band era).
- Only **steal-your-stats / darkstar / deadrank** (setlist.fm) extend to 2015 (Fare Thee Well). Dead & Company (2015–2024) is only in mwshumway/GratefulDead (247 shows, stops mid-2024).
- All sources have a long tail of dates with a show record but no songs (gdshowsdb 246, Conair94 332, setlist.fm ~294, alexscott812 514).
- 1972–95-only datasets (CMU lineage: WalrusQuant, jerryPycia, cdhaskett, bmeulebroeck) miss all of 1965–71, about a quarter of shows. bmeulebroeck has no date column so it cannot be joined at all.
- Multi-show days are keyed inconsistently: gdshowsdb uses `YYYY/MM/DD/n` (matches this repo's ADR-0004: date + show number); docxology has 1,029 dates with >1 record (unverified whether duplicates).

### Range (which fields)

| Dimension | Best sources |
|---|---|
| Song durations | matthewepler/deadlists (per song), gdql (48% of rows), maximinus `computed_time` (89%) |
| Segue marks | gdshowsdb, luke-galt, maximinus, Conair94, gdql (typed) |
| Venue geo | adart1002, cdhaskett, maximinus (venues), gdql (`venue_coords`), docxology (`venue_geo`) |
| Weather | maximinus (1,798 shows, daily + hourly), gdql (`show_weather`) |
| Recordings / archive.org | deadlyarchive-data (`ia_sources.csv`), gdql (13,885), matthewepler (download links), dead-db (18k, not committed) |
| Personnel | docxology only (14 intervals) |
| Community ratings / votes | noahfren/DeadRecs, grrbear/dead-db (Headyversion) |
| Cover artist / MusicBrainz IDs / teases | setlist.fm JSON (steal-your-stats, darkstar, deadrank) |
| Lyrics | gdql (FTS), GonGitNow (notebook only) |
| Per-fact provenance | none robust; docxology claim ledger is closest; gdshowsdb states deadlists.com |

Advertised vs actual: maximinus README promises BPM and measured time, but both columns are empty (0 non-null). gdql show tour, rating, soundboard flag and guest columns are empty. Conair94's README says the DB is git-ignored but it is tracked.

### Source lineage (who copied whom)

- `deadlists.com` → matthewepler/deadlists (raw scrape, 2015) and gdshowsdb (parser) → docxology, dead-db, alexscott812, maximinus (merged).
- `jerrybase.com` → luke-galt, goudarooni (JGB), lilbud, maximinus (partial).
- GratefulStats API → Conair94, bobvinyl. This is the paid source deferred in this repo as W-0012.
- `setlist.fm` → darkstar → deadrank, alabama_gitaway (copy); steal-your-stats; adart1002.
- `cs.cmu.edu` (Mark Leone archive) → WalrusQuant, jerryPycia → cdhaskett; bmeulebroeck.
- `setlists.net` → Classifier, McLain.
- Identical history: strangehoney/grateful-database-project = jrdonovan/grateful-dead-api.
- Book-derived and independent: jasonumd (DeadBase XI OCR), koryhurst (DeadBase-format text). Copyright caution.

## 3. Dead-adjacent (tier B)

dead-db (Plex/archive/Heady/Play Dead join, build scripts only), DeadRecs (Headyversion ratings), Deadhead-Concierge (LLM mood labels), gratefuldata (OpenRefine IA sample), deaddata, Scrapping_data_Assignment, moberlin8/gd-project (agent-operated IA review/transcript corpus), RelistenApi (aggregator schema, 959 commits), dedhed (radio-style player), the-dead (MySQL DDL), to-fill-the-air (per-year JSON site), grateful-dead-songs, koryhurst site build, GratefulDeadLyricData.

## 4. Related bands (tier C)

| Band | Repo | Shows | Notes |
|---|---|---|---|
| Jerry Garcia Band | goudarooni/jerrygarciaband-setlistdata | 704 (8,360 rows) | jerrybase CSV; lilbud has events only (708) |
| Dead & Company | mwshumway/GratefulDead | 247 | 2015-10-31 → 2024-06-08 |
| Joe Russo's Almost Dead | alxndr/almost-dead-net | 402 (5,885 perfs) | Richest dimensions of any repo: stars, durations, showgap, teases, segue types, guests, venue capacity, GD/JGB catalog flags |
| Phish | jwenerd/phish_setlists | 40,261 rows | Daily GitHub Actions refresh from phish.net API |
| Widespread Panic | twinfield10/Widespread-Panic-Setlists | n/a | Dim/fact tables, CSV and RDS |
| Umphrey's McGee | henryrobbins/umphbase | n/a | SQL + CSV |

## 5. LLM / agent authorship

Method in README. Confidence: **Confirmed** = trailers or author names in git history.

| Verdict | Repos | Evidence |
|---|---|---|
| Confirmed AI-written | gdql (≥88/101), steal-your-stats (≥164/269), grrbear/dead-db (≥27/35), DeadRecs (11/25 authored by "Claude"), postmillennium/1977 (24/28), Deadhead-Concierge (≥14), phish-predict (13/13), dedhed (38 "SUBCULT Agent" + 25 Claude), moberlin8 (bot persona, cron) | Co-authored-by trailers, bot author names |
| Confirmed AI-assisted | RelistenApi (≥90 recent Claude Opus 5.5 trailers), gdshowsdb (17 minor maintenance commits) | trailers |
| Likely | Conair94, docxology, WalrusQuant, luke-galt (disclosed Claude cleaning), bobvinyl | AGENTS/CLAUDE/GEMINI.md, formulaic docs |
| Unclear / Possible | adart1002, cdhaskett, JPretz, goudarooni, GonGitNow | no markers; short or generic history |
| Unlikely | all pre-2023 repos and the remainder | |

Implication: for the AI-written repos, check data quality independently. For example, gdql's committed DB has empty columns that the schema advertises, and the maximinus-style README/DB mismatch pattern also shows up in human-written repos.

## 6. Licence and risk flags

- No licence (`none`) on most datasets: reuse unclear. MIT: gdshowsdb, gdql, docxology, DeadRecs, RelistenApi. GPL-3.0: maximinus, dedhed, umphbase.
- Personal data: matthewepler/deadlists `caretaker` e-mail field.
- Copyright: DeadBase scans/OCR (jasonumd) and DeadBase-format text (koryhurst).
- Repo bloat: deadrank (263 MB, `.venv`), adart1002 and matthewepler (`node_modules`).

## 7. Forks you already own that matter

gdshowsdb, dead-db, gdql, grateful-dead-exploratory-analysis, Grateful-Dead-Setlist-Dynamics, GratefulDeadProject, GratefulDead (mwshumway), grateful-database-project, Grateful-Dead-Setlist-Classifier, Grateful-Dead-Datamining.

**Worth forking next** (not already forked, unique content): alxndr/almost-dead-net, matthewepler/deadlists, maximinus/GratefulDeadDatabase, ednunezg/deadlyarchive-data, docxology/grateful_data, nathanhbsimmons/steal-your-stats, jwenerd/phish_setlists, goudarooni/jerrygarciaband-setlistdata.

## 8. Excluded

Players, downloaders and apps with no data (Relisten clients and others), `gratefuldeadbobweir` (false positive, a Minecraft hack), empty repos (jackvitha, scrapgo), and levinmat (setlist.fm script, no data), shmul/gdlookup, almerica, doctordns/GDScripts, kederi, sonnyrae, wileywimberly.
