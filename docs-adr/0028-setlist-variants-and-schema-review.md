---
title: "ADR-0028: Setlist variants; schema review after recordings"
status: "Accepted"
date: "2026-12-15"
authors: "David Mitchell (owner, decision 2026-12-15); agent (record)"
tags: ["architecture", "decision", "schema"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-15 by the project owner. Completes the schema review of W-0058 (part 2). Builds on [ADR-0009](0009-append-only-facts-derived-conflicts.md) and [ADR-0020](0020-precedence-in-yaml-resolved-view.md).

## Context

With recordings removed ([ADR-0027](0027-shows-only-recordings-removed.md)) the store holds shows only. Sources give different setlists for the same show, and the store had no record of where they differ: conflicts are derived only for single-valued fields, and the precedence rule (`setlist` in `config/precedence.yaml`) picks one source's setlist at query time without saying what the others hold.

The owner's decision (2026-12-15): keep the record where setlists differ, modelled as setlist variants. The setlist is the thing that varies. Only material differences make a variant: the songs and their order. Set labels and segues do not.

## Decision

1. Three derived tables, rebuilt by `derive` after song resolution, exported like conflicts and never trusted from files on import:
   - `setlist_variants (show_date, show_number, variant_id)`: one row per distinct material setlist of a show.
   - `variant_songs (variant_id, position, song)`: the variant's songs in order.
   - `variant_sources (variant_id, source_id, source_ref, content_hash)`: the source setlist versions that give the variant.
2. A variant's identity is a hash of the show key and its ordered songs. The show is part of it, so equal setlists of two shows are two variants.
3. A song is its resolved song id. A name that did not resolve is kept as its normalised form (`src/songs.py`) behind a leading `?`, a mark no song id may start with (load fails if one does). Two spellings that normalise alike agree; a name that never resolved can make a variant of its own until it is matched.
4. The shown variant of a show is the variant of the version the precedence rule's `setlist` entry already picks (`precedence.chosen_setlists` joined to `variant_sources`). There is no second rule. Nothing reads it yet; the phase 2 views are its first consumer.
5. Per-source setlists stay stored (`setlist_versions`, `performances`). They are each source's claim (ADR-0009), and with raw pages not kept they are the only copy from which variants, song resolution and precedence can be derived again. Set labels and segues stay there.

## Schema after the review

| Table | Kind | Holds |
|---|---|---|
| sources, acts | reference | who supplies data; the acts the catalogue holds |
| events | stored | a show: date and show of the day (ADR-0026) |
| facts | stored | one claim per source about a show field (ADR-0009) |
| setlist_versions, performances | stored | each source's setlist of a show, song by song |
| runs, unattached | stored | the run ledger; records a source could not place |
| conflicts | derived | two values for one single-valued field |
| songs, song_aliases | derived (plus curated aliases) | song identity across sources |
| setlist_variants, variant_songs, variant_sources | derived | the distinct material setlists of each show and who gives them |

`facts` stays one table with a field column: its rows are claims with one shape, and splitting it by field would add a table per field without removing a reason to change.

## Consequences

### Positive

- **POS-001**: Where sources disagree on a setlist is stored and queryable: any show with more than one variant.
- **POS-002**: Sources that agree on songs and order share one variant however they label sets or mark segues.
- **POS-003**: Variants are rebuilt from stored claims, so `data/` stays reproducible from code.

### Negative

- **NEG-001**: As loaded on 2026-12-15, 2,104 shows have a setlist; 306 have one variant and 1,798 have two or more (772 with two, 968 with three, 58 with four). 1,624 of the multi-variant shows include a song name that did not resolve, so the count is inflated by song matching and better matching will merge variants. Among the 392 shows covered by two or more sources where every song resolved, 174 differ, 150 of them in length (one source lists more songs).
- **NEG-002**: Variant ids change when song resolution changes (a name newly matched), since the song is part of the identity. They are derived values, not references to keep.
- **NEG-003**: The variant tables add about 3.5 MB to `data/`.

## Alternatives Considered

### ALT-001: A table of differences against the chosen setlist

- **Description**: One row per song missing, extra or moved compared with the setlist precedence picks.
- **Rejection Reason**: The owner preferred variants: the setlist is the thing that varies, and differences between two variants can be computed by query when needed.

### ALT-002: Store only the resolved setlist

- **Description**: Drop per-source setlists once precedence has picked one.
- **Rejection Reason**: Remote raw pages are not kept, so a precedence or matching change could not be applied without fetching every page again.

## References

- **REF-001**: [ADR-0009](0009-append-only-facts-derived-conflicts.md), [ADR-0020](0020-precedence-in-yaml-resolved-view.md), [ADR-0026](0026-derived-event-id-show-of-the-day.md), [ADR-0027](0027-shows-only-recordings-removed.md).
- **REF-002**: `src/variants.py`, `tests/test_variants.py`.
