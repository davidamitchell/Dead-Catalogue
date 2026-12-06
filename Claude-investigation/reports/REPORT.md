# Grateful Dead setlists 1965–1995: most played, least played, affinity, anti-affinity per decade

Run date 2026-12-06. Labels used throughout: **[R]** retrieved fact, **[C]** computed result, **[I]** inference.
Song names are canonical IDs from `results/canonical_mapping.tsv` (lowercase, articles and punctuation removed).
Full tables are in `reports/report_tables.md` (T1–T7). Every number below comes from that file or from the logs in `logs/`.

---

## 1. Status

**Access failures (stops part of the work).** [R] This environment's network proxy refused CONNECT (HTTP 403) to archive.org, setlist.fm (site and API), api.relisten.net, deadlists.com, cs.cmu.edu (Leone archive), gdsets.com, jerrybase.com, dead.net and deadbase.com. Only GitHub was reachable. So:
- No source was read at its origin. Each lineage was read through a GitHub mirror or scrape (table 1.1). Any error in a mirror's parser is inherited.
- **No Tier A source** (official release tracklists or audited recordings) was retrievable. The tier rule in 7.4 therefore runs on B over C only.
- setlist.fm, gdsets, jerrybase and the DeadBase book could not be tested as lineages.

**1.1 Sources reached and lineage table**

| source (GitHub mirror) | lineage | tier | provenance (stated) | evidence on derivation | used as |
|---|---|---|---|---|---|
| jefmsmit/gdshowsdb (YAML) | **DL** Deadlists | C | [R] ships `deadlists_parser.rb`, parses Deadlists ";"/">" notation | [R] titles normalised to its SongRef table, so no raw typos survive to test | lineage |
| WalrusQuant/gdScraper (JSON) | **CMU** Stratton/Leone archive | C | [R] scraped from cs.cmu.edu/~mleone; 1972–1995 only; 1995 by Tim Buller | [R] "->" segue markers present in 1990s files only (1,492 items); no set-3 key | lineage |
| jgrosch510/GDeadSetLists (JSON) | **SN** user-submitted setlist DB (setlists.net-style keys) | C | [R] none stated; `show_user_id` "system" (1,638 rows, `last_update` 1996–2014) plus named users | see exclusive-agreement test below | lineage |
| agtilden/grateful-dead-db (SQL) | **AO** archive.org item tracklists | B | [R] "sourced from archive.org" | [I] tracklists are typed by tapers, often from setlist sites; 23 raw misspellings shared exactly with CMU, 33 with SN | lineage |
| gdql/gdql `shows_with_lengths.json` | AO family | – | [R] scripts fetch Relisten API, which is built on archive.org | not independent of AO | aggregate check only (7.3) |
| cdhaskett/GratefulDeadProject `GratefulDead_geocoded.csv` | CMU copy | – | [R] none stated | [C] all 1,563 dates inside CMU's 1,604; same "Winteriand Arena" typo; 1,343/1,563 ordered title lists byte-identical to CMU vs 20/1,553 DL and 1/1,560 SN | not used (duplicate) |
| jasonumd/Grateful-Dead-Deadbase-XI (OCR txt) | DL family | – | [R] repo says "Deadbase XI" | [R] 579 "Contributors::" and 117 "Recordings::" blocks, [m:ss] timings, ";" separators (Deadlists format), lists "DeadBase X" as a contributor. [I] a Deadlists printout, not the DeadBase book | not used |
| maximinus/GratefulDeadDatabase | merged | – | [R] README: merged from archive.org, gdshowsdb, jerrybase, CMU, setlist.fm | derived from my lineages | not used |

**Exclusive-agreement test** [C]. 1,554 shows have non-empty setlists in all four lineages. For each lineage pair, I counted the shows where those two agree exactly and differ from both others:

| pair | DL-AO | CMU-SN | DL-SN | DL-CMU | CMU-AO | SN-AO |
|---|---|---|---|---|---|---|
| shows | 66 | 66 | 34 | 25 | 20 | 14 |

[I] Under independent errors these counts would be similar. DL-AO and CMU-SN are 2–4× the others, which is evidence of partial shared derivation within those two pairs. The four lineages are therefore **partly, not fully, independent**.

**Lineages per decade and cross-validation status.**

| decade | lineages covering | cross-validation achieved? |
|---|---|---|
| 1960s | DL, SN, AO (CMU starts 1972) | yes for show-level records (3 lineages); per-lineage result reruns done |
| 1970s | DL, CMU, SN, AO (CMU 1972+) | yes |
| 1980s | DL, CMU, SN, AO | yes |
| 1990s | DL, CMU, SN, AO | yes |

Caveat for every decade: the DL-AO and CMU-SN overlap above, and the fact that 7.4 runs with no Tier A source.

---

## 2. Headline table

Tags follow 7.2 and compare each lineage alone with the consensus (table T6). Where a tag could not honestly be assigned, the reason is given.

| decade (years; COMPLETE shows / aligned shows) | result | finding | tag | confidence |
|---|---|---|---|---|
| 1960s (1965–69, 5 yrs; 105 / 677) | most played | **turn on your lovelight**: 68 shows (rate 0.648, 95% CI 0.553–0.732), P(rank 1) = 0.984 [C] | CONFIRMED (rank 1 in DL, SN, AO alone) | Medium: only 105 of 677 shows are COMPLETE; 333 have no setlist at all |
| | least played | not a single song: minimum = 1 appearance, 38 songs tied [C] | n/a by design (4.4) | Low: singletons are the most typo-prone records |
| | affinity | **not supported by available data**: 0 of 57 tested pairs survive (min q = 0.43) [C] | – | – |
| | anti-affinity | 19 survivors; #1 **doin that rag + high time** (observed 2 vs null 10.4, z = −4.38, q = 0.023) [C] | PARTIALLY CONFIRMED (top-20 Jaccard vs each lineage 0.22–0.26; #1 differs in every lineage) | Low |
| 1970s (1970–79; 419 / 763) | most played | statistical tie: **me and my uncle** 220 (0.525, 0.477–0.572), P = 0.869, tied with sugar magnolia, playing in band, el paso [C] | PARTIALLY CONFIRMED (rank 1 in DL, SN, AO; CMU rank 1 jack straw, but CMU lacks 1970–71) | Medium |
| | least played | minimum 1, 37 songs tied [C] | n/a | Low |
| | affinity | 11 survivors; #1 **from heart of me + i need miracle** (17 vs 6.4, lift 2.65, q = 0.044) [C] | no tag assignable: per-lineage reruns (1,000 draws) cannot reach the needed p resolution (see W3) | Low: fragile, see below |
| | anti-affinity | 81 survivors; #1 **around and around + playing in band** (29 vs 59.4, z = −7.44, q = 0.012) [C] | PARTIALLY CONFIRMED (Jaccard 0.48–0.60 for DL, SN, AO; their #1 is the primary #2, dark star + truckin) | Medium |
| 1980s (1980–89; 599 / 756) | most played | statistical tie: **minglewood blues** 191 (0.319, 0.283–0.357), P = 0.633, tied with 6 others (T2) [C] | CONFIRMED for "minglewood blues leads, not decisively" (rank 1 in all 4 lineages, P 0.74–0.78) | Medium |
| | least played | minimum 1, 41 songs tied [C] | n/a | Low |
| | affinity | **not supported by available data**: 0 of 2,958 tested survive (2 pairs at the p floor, 12 needed) [C] | – | – |
| | anti-affinity | 144 survivors (138 clean, 6 slot-driven); #1 **cc rider + little red rooster** (1 vs 34.6, z = −8.24, q = 0.013) [C] | PARTIALLY CONFIRMED (#1 identical in DL, SN, AO, Jaccard 0.60–0.74; CMU run produced 0 survivors because of resolution) | Medium |
| 1990s (1990–95, 6 yrs, partial; 306 / 435) | most played | statistical tie: **playing in band** 88 (0.288, 0.240–0.341), P = 0.881, tied with i need miracle, throwing stones, when i paint my masterpiece, other one [C] | CONFIRMED (rank 1 in all 4 lineages) | Medium |
| | least played | minimum 1, 20 songs tied [C] | n/a | Low |
| | affinity | 7 survivors; #1 **me and my uncle + truckin** (19 vs 7.8, lift 2.44, q = 0.034) [C] | no tag assignable (same reason as 1970s) | Low |
| | anti-affinity | 44 survivors; #1 **i need miracle + other one** (0 vs 14.4, z = −4.79, q = 0.019) [C] | not confirmed: every per-lineage rerun and 7 of 8 independent sensitivity reruns give 0 survivors (set level is the exception) (resolution, see W3) | Low |

Supported claim where affinity is "not supported": [C] after year stratification and segue exclusion, no song pair co-occurs above chance at FDR 5% with the frozen 5,000-draw null.

**Why the 1970s and 1990s affinity results are fragile** [C]. Every survivor has p at the attainable minimum (1/5,001). BH passes a block of floor-p pairs only when the block is large enough:
- 1970s: the run before change C6 had 9 pairs at the floor against 10 needed, giving 0 survivors (min q = 0.053). After C6 it gives 11 survivors.
- C6 changed segue handling only for CMU in the 1990s, so [I] this flip is Monte Carlo noise at the threshold, not a data effect.

---

## 3. Detailed tables

All in `reports/report_tables.md`:
- **T1** flags per decade
- **T1b** which lineages agree with the consensus in COMPLETE shows
- **T2** top 10 per decade (appearances, total performances, rate, Wilson CI, bootstrap P(rank 1))
- **T3** least played (a)–(e) per decade, with a singleton-by-singleton audit
- **T4** affinity top 20 with observed, null mean, lift, z, segue-linked removed, p, q, unstratified q, plus era-driven and segue-excluded lists
- **T5** anti-affinity in three lists: clean, slot-driven, era-driven

Least-played summary [C] (counts of songs at exactly 1–5 COMPLETE-show appearances):

| decade | at 1 | at 2 | at 3 | at 4 | at 5 | category split of the minimum set | COMPLETE+PARTIAL singletons: confirmed by ≥2 lineages / single-lineage "unverified" |
|---|---|---|---|---|---|---|---|
| 1960s | 38 | 8 | 4 | 4 | 1 | 15 debuted and dropped in decade, 6 once ever, 13 mainly other decades, 4 other | 35 / 162 |
| 1970s | 37 | 8 | 11 | 4 | 6 | 8 / 7 / 8 / 14 | 47 / 223 |
| 1980s | 41 | 17 | 6 | 4 | 4 | 13 / 15 / 9 / 4 | 32 / 134 |
| 1990s | 20 | 8 | 6 | 13 | 4 | 1 / 4 / 10 / 5 | 20 / 194 |

Rule (e) needs no separate check on COMPLETE shows. By construction, every song in a COMPLETE show appears in ≥2 lineages, and T3 lists the lineages for each singleton.

The "unverified" lists from PARTIAL shows are dominated by non-song text that leaked through parsing ([C], from inspecting T3), for example:
- spoken notes and guest credits: "bruce hornsby on piano entire show"
- rehearsal take labels: "so many roads take 3"
- broken multi-song strings

They are evidence of parser pollution, not of rare songs.

Audit flags on minimum-set songs [C], examples:
- 1960s **hiheel sneakers**: possible variant of "high healed sneakers" (string ratio 0.80)
- 1960s **standing on corner**: near standing on moon (0.82), but different songs [I]
- 1970s **beer barrel polka**: a tuning ditty, not a song [I]. It survives as a "song" because SN and AO both list it, and I did not add it to the non-song list. Logged, not changed.

---

## 4. Validation report

**7.1 Record level** (full table `results/record_cv.json`) [C]. Exact canonical-song-set match rate on aligned shows where both lineages have setlists:

| decade | DL-CMU | DL-SN | DL-AO | CMU-SN | CMU-AO | SN-AO |
|---|---|---|---|---|---|---|
| 1960s | – | 0.511 | 0.492 | – | – | 0.479 |
| 1970s | 0.639 | 0.643 | 0.589 | 0.758 | 0.601 | 0.552 |
| 1980s | 0.894 | 0.838 | 0.790 | 0.857 | 0.788 | 0.744 |
| 1990s | 0.707 | 0.794 | 0.856 | 0.652 | 0.673 | 0.767 |

- Show alignment, as a share of the smaller lineage: 0.81–0.92 in the 1960s and ≥0.96 from 1970 on.
- Song-level precision and recall: 0.87–0.90 in the 1960s and 0.937–0.996 from 1970 on.
- Segue agreement (Jaccard of adjacent segue-linked pairs) among DL, SN and AO: 0.50–0.78 in the 1960s and 0.67–0.91 later. CMU pairs score 0 before 1990 (no markers) and 0.31–0.39 in the 1990s (markers on about half the shows).
- Dominant disagreement type: one lineage is a strict subset of the other (songs missing). Examples: CMU missing songs vs DL in 113 shows (1970s); AO missing songs vs DL in 139 shows (1970s, [I] tape cuts).
- Other mismatches: 447 venue-string mismatches and 76 dates with more than one show (`results/align_logs.json`).

**7.2 Result level** (T6) [C]:
- **Most played**: Kendall tau on the top 50, each lineage vs consensus, is 0.83–0.86 (1960s), 0.74–0.82 (1970s), 0.90–0.91 (1980s) and 0.82–0.83 (1990s).
- **Affinity**: no lineage-alone run outside the 1960s finds a survivor. In the 1960s, DL alone finds 21, SN 28 and AO 4, while the consensus finds 0. These reruns use 1,000 draws, so a zero does not contradict the primary run (W3).
- **Anti-affinity**: the top-20 Jaccard figures and #1 pairs are as in section 2.

**7.3 Aggregate check** vs gdql (Relisten → archive.org, so **not independent of AO**) [C]. Unsmoothed differences in show counts for the consensus top songs (all consensus shows with a setlist):
- gdql is lower in every decade, mostly because it covers fewer shows (gdql vs consensus: 1960s 201 vs 344; 1970s 679 vs 724; 1980s 749 vs 742; 1990s 427 vs 432).
- Example 1960s: turn on your lovelight 140 (consensus) vs 89 (gdql).
- Example 1990s: playing in band 110 vs 107.
- gdql's top 5 matches the consensus top 5 as a set in the 1980s. In the 1990s it differs by one song: masterpiece in place of sugar magnolia.

**7.5 Sensitivity runs** (T7; 1,000 draws). Headline effects [C]:
- **Most-played rank 1** is unchanged in every run except:
  - "Drums/Space as items": Drums/Space becomes rank 1 in the 1970s, 1980s and 1990s.
  - "strict all-lineages-agree": the 1980s leader becomes playing in band.
- **Anti-affinity #1** in the 1980s is unchanged in every run except the alternative title split and set level. In other decades it moves in several runs (T7).
- **Set-level unit** changes everything: 440 / 428 affinity survivors in the 1970s / 1980s, and different #1 pairs. [I] Within a set, songs share slots and set length, so the show-level null does not transfer.
- **Year-half strata** (substitute for tour strata, which no source provides) and **adjacent-only segue**: 0 anti-affinity survivors in the 1970s and 1990s at 1,000 draws (resolution, W3).
- **Segue threshold 0.25 / 0.75** (reusing the 5,000-draw null): affinity survivor counts unchanged, anti-affinity counts move (1970s: 32 / 110 vs 81).

---

## 5. Material weaknesses register

| # | weakness | evidence | headline results affected | direction | magnitude | what would change the conclusion |
|---|---|---|---|---|---|---|
| W1 | Source access failures; no Tier A | [R] proxy 403 on all origin sites; only GitHub mirrors | all; tier rule 7.4 | unknown | not quantifiable | reading official release tracklists and origin sites |
| W2 | Lineage overlap | [C] exclusive agreements DL-AO 66, CMU-SN 66 vs 14–34 | every "COMPLETE" flag and every CONFIRMED tag | toward false agreement | 47 of 88 two-lineage COMPLETE shows in the 1970s rest on DL-AO alone (T1b) | showing the DL-AO and CMU-SN agreements are independent |
| W3 | Monte Carlo resolution with BH (frozen design) | [C] min p = 1/(R+1); survivors are whole blocks at the floor; 1970s flipped 0 → 11 survivors between runs | all affinity and anti-affinity survivor counts; all 1,000-draw validation and sensitivity zeros | both directions | 1970s affinity sits exactly at the threshold (9 vs 10 floor pairs) | many more draws, or a test with finer p (pre-registered) |
| W4 | Exact null not reproducible | [I] curveball shuffles set-derived lists; PYTHONHASHSEED was not pinned | exact p and q values | none systematic | survivor counts can move (W3) | rerun with PYTHONHASHSEED pinned |
| W5 | Missing and incomplete setlists, especially the 1960s | [C] 1960s: 333 of 677 aligned dates have no setlist, 105 COMPLETE | 1960s everything | toward songs that were taped | 84% of 1960s dates excluded | finding the missing setlists |
| W6 | Tape-derived bias | [I] AO (Tier B, preferred) loses songs at tape cuts: AO is the strict subset vs DL in 139 1970s shows | COMPLETE selection; slot classes | under-counts set ends and encores | 139 of 587 aligned 1970s shows | Tier A lists |
| W7 | Scope pollution | [R] AO and SN include non-GD material (titles found in no other lineage dropped: `results/ao_only_titles_dropped.json`; [I] probably New Riders sets, memory only, unverified); 1987 Dylan sets included | least played (1970s and 1980s); song counts for the Dylan songs | over-counts rare songs | 2,241 dropped title occurrences (1,743 distinct IDs) | a scope-labelled source |
| W8 | Title canonicalisation | [C] 726 fuzzy and 609 alias mappings; 2,995 raw strings unmapped | least played (directly); others marginally | singletons inflated | alternative split: 1980s leader P 0.63 → 0.52; 1970s COMPLETE 419 → 386 | manual audit of all fuzzy mappings |
| W9 | Definition of "played" and the COMPLETE rule | [C] strict rule: 1970s COMPLETE 283, P(rank 1) 0.53; 1980s leader changes to playing in band | most played (1970s, 1980s) | – | leader changes in 1 decade | – |
| W10 | Singletons | [C] 20–41 songs tied at minimum per decade; PARTIAL-inclusive unverified lists are mostly parse junk | least played | – | all | – |
| W11 | Segue notation inconsistency | [C] segue agreement Jaccard 0.50–0.91; CMU segues only in 1990s; union rule used | affinity (segue exclusion) | union over-excludes | 132 / 630 / 519 pairs excluded (1970s / 1980s / 1990s) | per-show segue audit |
| W12 | Within-year era confound | [C] 1970s hard to handle + jack straw: 0 observed vs 10.6 expected inside year strata; year-half strata remove most anti-affinity survivors (at 1,000 draws) | anti-affinity 1970s | toward false anti-affinity | 790 era-driven pairs (1970s, unstratified only) | tour-level strata |
| W13 | Slot classification is heuristic | [C] encore = last set with ≤3 songs; only 14 slot-driven pairs in total | anti-affinity lists | slot-driven pairs under-flagged | not quantifiable | labelled encores across lineages |
| W14 | Unequal and partial decades | [R] 1960s = 5 years, 1990s = 6 years | cross-decade comparisons | – | rates given, not counts | – |
| W15 | Parser fixes after seeing results | `logs/config_change_log.txt` C2–C7 | all | – | C6 required a full rerun; C2+C3 raised 1980s COMPLETE 379 → 599 | – |

---

## 6. Reproducibility

- **Frozen configuration**: `code/config.json`. Change log with reasons: `logs/config_change_log.txt` (C1–C7, each marked as before or after results).
- **Canonical mapping** (every raw title → ID → method): `results/canonical_mapping.tsv`. Census of raw titles by lineage: `results/title_census.tsv`.
- **Code**: `code/` (`load.py` → `build.py` → `recordcv.py`, `aggregate.py` → `run.py primary | sens | valid` → `report.py`). See `README.md` in this directory.
- **Retrieval log** [R]. All repositories were cloned on 2026-12-06 between 00:42 and 01:00 +00:00. The data files are hashed with sha256:

| repo | commit | data file sha256 | records |
|---|---|---|---|
| jefmsmit/gdshowsdb | 2ccd86c1f0db | 245f0b1e… (hash of the per-year YAML hashes) | 2,358 shows |
| WalrusQuant/gdScraper | cdcf895f2edc | 7117c502… | 1,605 (1,604 dated) |
| jgrosch510/GDeadSetLists | 20a54100fad9 | 378d94ac… | 2,612 rows (2,493 dated) |
| agtilden/grateful-dead-db | 283e7bc76e9c | c2aee6af… (`seed.sql`) | 2,288 concerts, 7,199 recordings, 148,116 tracks |
| gdql/gdql | 416e611d65a2 | 1af3bb21… | 2,056 shows |
| cdhaskett/GratefulDeadProject | a1cb7290f0d7 | 3285ddd0… | 1,563 rows |
| jasonumd/Grateful-Dead-Deadbase-XI | ee48c33bb9c4 | 0e3e5b8b… | not parsed |
| maximinus/GratefulDeadDatabase | 9467abcc1901 | – | not used |

Full hashes are in `README.md`.
