# Phase 2: seven-lineage rerun

Labels: [fact] retrieved, [result] computed, [inference] my reading, untested.

## Status
- [result] Rerun complete: build, record-level CV, primary (5,000 draws), sensitivity, per-lineage validation. `PYTHONHASHSEED=0`, `GD_LINS=DL,CMU,SN,AO,SF,JB,DA`.
- [result] Regression check: with the default four lineages the new code reproduces the Phase 1 consensus (equal up to ordering of pair lists) and the exclusive-agreement counts (66/66/34/25/20/14).
- [fact] New lineages from pinned copies in `data/`: SF = setlist.fm via jzimmerman135/deadrank (2,026 non-empty shows), JB = JerryBase via luke-galt (2,249), DA = ednunezg/deadlyarchive-data (2,120).
- Not done: the DeadBase XI OCR (Deadlists format, not independent; parsing skipped), deadbot (a gdshowsdb copy: 39,629 of 39,649 performance rows have `source_key` gdshowsdb), gdql/cdhaskett (already known copies).
- Definitions changed: C8 in `logs/config_change_log.txt`. Phase 1 results are unchanged and remain in `reports/REPORT.md`.

## Independence [result]
- JB and DL give identical song sets on 1954 of 2043 shared shows (96%). Every other pair is 60 to 80%. JB is treated as a copy of DL for completeness.
- Exclusive agreement (>=4 lineages present): DL-JB 204, SN-DA 113, CMU-SF 43, SF-DA 35, AO-DA 24, AO-SF 19. Everything else is 13 or less. SN-DA and CMU-SF are flagged, not merged.
- The Phase 1 DL-AO (66) and CMU-SN (66) clusters shrink to 4 and 13 once more lineages vote. [inference] They were partly artefacts of having only four voters.

## Headline comparison [result]
| decade | metric | Phase 1 (4 lineages) | Phase 2 (7 lineages) |
|---|---|---|---|
| 1960s | COMPLETE shows | 105 | 131 |
| 1960s | most played | turn on your lovelight | turn on your lovelight |
| 1960s | P(rank 1) | 0.984 | 0.936 |
| 1960s | eligible songs | 17 | 14 |
| 1960s | affinity survivors | 0 | 0 |
| 1960s | anti-affinity survivors | 19 | 0 |
| 1970s | COMPLETE shows | 419 | 434 |
| 1970s | most played | me and my uncle | me and my uncle |
| 1970s | P(rank 1) | 0.869 | 0.931 |
| 1970s | eligible songs | 98 | 98 |
| 1970s | affinity survivors | 11 | 0 |
| 1970s | anti-affinity survivors | 81 | 70 |
| 1980s | COMPLETE shows | 599 | 612 |
| 1980s | most played | minglewood blues | minglewood blues |
| 1980s | P(rank 1) | 0.633 | 0.608 |
| 1980s | eligible songs | 121 | 121 |
| 1980s | affinity survivors | 0 | 0 |
| 1980s | anti-affinity survivors | 144 | 147 |
| 1990s | COMPLETE shows | 306 | 306 |
| 1990s | most played | playing in band | playing in band |
| 1990s | P(rank 1) | 0.881 | 0.875 |
| 1990s | eligible songs | 107 | 107 |
| 1990s | affinity survivors | 7 | 6 |
| 1990s | anti-affinity survivors | 44 | 44 |

## What changed
- [result] 1970s affinity: 11 survivors in Phase 1, 0 in Phase 2. The Phase 1 result sat exactly at the Monte Carlo p-floor, so I called it fragile. It did not survive a bigger, differently composed COMPLETE set. Treat it as not supported.
- [result] 1960s anti-affinity: 19 to 0. The 1960s COMPLETE set grew from 105 to 131 shows, but eligible songs fell from 17 to 14 and tested anti pairs from 114 to 71. [inference] Phase 1's 19 depended on which 105 shows were COMPLETE.
- [result] Most played songs are unchanged in all four decades. 1960s P(rank 1) falls from 0.984 to 0.936, 1970s rises from 0.869 to 0.931. Ties in the 1980s and 1990s remain.
- [result] 1980s (0) and 1990s (6 to 7) affinity and all 1970s to 1990s anti-affinity counts are close to Phase 1.
- [result] COMPLETE shows rose 1960s +26, 1970s +15, 1980s +13, 1990s +0. PARTIAL also rose in the 1970s (305 to 411) because the frozen rule marks a show PARTIAL when any two top-tier lineages disagree, and SF is the noisiest lineage (60 to 72% identical to the others).

## Weaknesses added
- W9 [result] SF and DA alone give 40 to 79 affinity survivors in the 1960s and 1970s where DL, SN, AO and JB give 0 to 28. [inference, untested] DA has no segue markers and SF has few, so segue-linked pairs are not excluded in those two runs. Show sizes are normal (median 20 songs, max 32 to 34), so merged shows are not the cause.
- W10 [fact] JB is a copy of DL by the 96% test, but that is a statistical judgement, not a documented derivation.
- W11 [fact] The completeness rule is unchanged from Phase 1, so more voters make PARTIAL more likely, not less. A majority rule would change that and is not tried.
- W4 is closed for this run only (hash seed pinned). Phase 1 numbers are not bit-reproducible.

Full tables: `reports/phase2_tables.md`. Side-by-side: `reports/phase2_vs_phase1.md`. Logs: `logs/phase2/`. Outputs: `results/phase2/`.
