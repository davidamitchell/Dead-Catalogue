# Connector: gdshowsdb

**Describes:** shows. **Trust:** not yet known. The dataset is described upstream as derived from another source, so it is not independent evidence against that source.

## Connector

Kind: shows (follower). Class `GdshowsdbConnector` in `src/sources/gdshowsdb.py`, built by `create` and listed in `config/sources.yaml` with `reader: local` and a `path` option. It reads a pinned copy of the dataset kept in the repository (see `Claude-investigation/data/README.md`) and makes no requests. It has no remote reader; asking for one is a configuration error.

## Lookup

- One YAML file per year, named `<year>.yaml`. Other files in the folder are ignored.
- Keys are `YYYY/MM/DD`, or `YYYY/MM/DD/N` when a date has several shows.

## Identifiers and numbering

- The source's reference is the show's own uuid in the file.
- `N` is the dataset's own order within a date. It is not compared with any other source's number, so a date with several shows is skipped with a reason, not guessed.

## Naming

- Keys inside the file start with a colon (`:venue`, `:sets`).
- Sets have no names; they are labelled `Set 1`, `Set 2` by order. An encore is not marked.
- A song has a `segued` flag, kept as the segue flag.

## Checks

- A show with no songs is skipped.
- Only shows found by earlier connectors are read; a date this dataset lacks, or has twice, is reported as skipped.

## Gaps

- No early/late label or timings. A date with several shows is keyed `YYYY/MM/DD/N`, N counting from 0 in the dataset's own order. Where its count of shows on a date equals ours and both have setlists, that order matched ours, but on most dates with several shows it counts a different set of shows, so N is not used as our show of the day (ADR-0026) and such dates are refused.
- Location is built from city and state.

## Access

- Local files only; nothing to fetch, so no rate limits apply.
