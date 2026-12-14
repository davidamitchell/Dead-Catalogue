---
title: "ADR-0012: Setlists are typed tables holding one version per source"
status: "Accepted"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision", "schema"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. Implements backlog item W-0020. Extends ADR-0009 and keeps the event key of ADR-0004.

Amended in part by [ADR-0027](0027-shows-only-recordings-removed.md) on 2026-12-14: `recording_facts` (point 7) is retired with the other recording tables.

## Context

The verification queries (most and least played song, affinity, anti-affinity per decade) need one row per song performance with its set, position and segue flag. Free-text facts cannot answer them quickly or correctly. Sources also disagree on setlists, and a source may report A, then B, then A again.

## Decision

1. **Typed tables, fed by source-owned versions.** `setlist_versions` holds one row per (event, source, source reference, content hash). `performances` holds one row per song position, linked to its version. Setlist data is not copied into `facts`.
2. **A version is identified by a hash of the ordered songs** (set, position, song text, segue). A changed setlist becomes a new version and the old one stays. A returns as the same version, so A, B, A is two versions. Resolution between versions is W-0021's job; no code mixes entries across versions.
3. **Song text is stored raw.** `performances.song_raw` is the source's spelling. `song_id` stays NULL until song identity (W-0032) fills it from `songs` and `song_aliases`. Both tables exist now and load from the dataset; an alias may not move to a different song, and a song id may not change name.

   Amended by W-0032: `song_aliases` is keyed by (alias, source_id) so each alias records its source (`catalogue` for curated ones in `config/songs.yaml`); `song_id` is filled by `src/songs.py` after every load and import.
4. **Acts are rows, and events carry `act_id`.** `events.act_id` defaults to `grateful_dead`. An event's act may be set once; a later load naming a different act is an error, not a silent overwrite. `act_id` has no foreign key to `acts`, because SQLite cannot add a column with a foreign key and a non-null default to a populated table. Checking it against `acts` is deferred to the YAML config work (W-0021, W-0029).
5. **Run and unattached tables.** `runs` records one row per load run for the ledger of ADR-0011. `unattached` holds source records that match no event (W-0031).
6. **Migration by `PRAGMA user_version`.** `connect()` creates missing tables and adds `events.act_id` to a version 1 database, then sets the version to 2. No rows are touched.

7. **Added after the first population (W-0034).** Recording attributes (taper, lineage, source description, venue spelling) live in `recording_facts`, keyed by recording, not in event `facts`, because one recording can span two shows and its uploader-typed values are not claims about the show. Conflicts are derived only for single-valued event fields (`SINGLE_VALUED_FIELDS`); personnel and tags are sets. `performances.source_song_ref` keeps a source's own song id (for example `/songs/1052`) for W-0032.

## Consequences

### Positive

- Queries read typed columns and indexes, not free text.
- Disagreeing setlists coexist; nothing is overwritten.
- A version 1 database keeps its rows.

### Negative

- Setlists are the one dataset not held as facts, so conflict derivation does not cover them. W-0021 must define setlist precedence.
- Songs are unresolved (`song_id` NULL) until W-0032.

## Alternatives Considered

### Setlists as facts, one per song

Rejected. Order and segues become string parsing at query time, and two sources' entries could be mixed.

### One current setlist per event

Rejected. It makes the first or last source win, which breaks ADR-0009.

## References

- ADR-0004, ADR-0009, ADR-0011
- `src/db.py`, `tests/test_db.py`
