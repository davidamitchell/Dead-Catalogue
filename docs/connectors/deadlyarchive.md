# Connector: deadlyarchive

**Describes:** shows (local dataset). **Trust:** not yet known. The upstream describes the setlists as derived from etree and archive.org, so they are not independent of those.

## Connector

Kind: shows (follower). Class `DeadlyarchiveConnector` in `src/sources/deadlyarchive.py`, built by `create` and listed in `config/sources.yaml` with `reader: local` and a `path` option. It reads a pinned copy kept in the repository (see `Claude-investigation/data/README.md`) and makes no requests. It has no remote reader.

## Lookup

- `shows.csv`: one row per date with venue, city and state.
- `setlists.csv`: one row per song with date, set name and title.
- `media.csv` is not used.

## Identifiers and numbering

- The source's reference is the file and the date.
- There is no show number. A date with several known shows is skipped with a reason, not guessed.

## Naming

- Set names `Set I`, `Set II`, `Set III` become `Set 1`, `Set 2`, `Set 3`. A row with no set name is kept under an explicit label.
- Song titles are the source's own spelling.

## Checks

- Songs are taken in file order, because the `order` column is not reliable.
- Lines that are comments (the date column is empty) are ignored.
- Only shows found by earlier connectors are read.

## Gaps

- No segue flags.
- Location is built from city and state.

## Access

- Local files only; no requests, so no rate limits apply.
