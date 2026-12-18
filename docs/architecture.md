# Architecture

How data moves from a public source to the stored catalogue. This page describes the shape of the system. What each source looks like, and how its naming and numbering work, is documented per connector in [`connectors/`](connectors/README.md) and nowhere else.

## Shape

```
Source A --> connector A (check, clean, transform) --\
Source B --> connector B (check, clean, transform) ----> check, deduplicate, stage --> load (upsert) --> store --> export
Source C --> connector C (check, clean, transform) --/
```

There are three kinds of component.

| Component | Knows about | Does not know about |
|---|---|---|
| Connector (one per source) | Its source: how to fetch it, its identifiers, names, numbering, quirks, and trust; how to derive each record's show of the day from them | Any other source, or the store |
| Common stage | The normalised record shape and the rules for combining records from many connectors | How any source names or numbers anything |
| Store and export | Tables keyed by date and show of the day, conflicts, the CSV and JSON exports | Where a record came from beyond its recorded source |

## Connectors

A connector turns one source into normalised records and does all of the following itself:

1. **Fetch.** Through `src/fetch.py` only (see [ADR-0010](../docs-adr/0010-obey-server-signals-then-back-off.md)), or from saved local files (see [ADR-0016](../docs-adr/0016-local-seed-then-source-by-configuration.md)).
2. **Check.** Reject or flag input that is not what the source is documented to deliver.
3. **Clean.** Trim, decode and fix the source's own formatting.
4. **Transform.** Map the source's names, numbers and structure to the normalised record shape.

Everything particular to a source stays inside its connector: identifier formats, how it numbers several shows on a day, spelling of songs and venues, what counts as a concert in that source, what it leaves out. The common stage never branches on the source.

### The port

The core owns the connector contract in `src/connector.py`. A connector module implements it; the core never imports a connector. This is dependency inversion: the core defines what it needs (`Connector`, `Period`, `ShowRef`, `Stored`, `ReadContext`, `Batch`) and connectors depend on that, not the other way round.

- **One kind.** Every connector describes shows. The catalogue holds shows only; recordings were removed by [ADR-0027](../docs-adr/0027-shows-only-recordings-removed.md).
- **Run order.** Connectors run in configured order, each seeing the shows of those before it.
- **`ShowRef`.** The only description of a show that crosses the boundary: source, date, show number, act name.
- **`Stored`.** What the catalogue already holds, so a connector can skip requests: the pages of each source not due for a recheck. It is keyed by source id; the core attaches no meaning to the keys.
- **Choice and order** come from `config/sources.yaml`. Each entry names a factory as `module:function`; `src/registry.py` imports it from that text. Adding or removing a source is a configuration entry. Each entry can also turn the source off (`enabled`), limit the years it is asked about (`years`), say whether a failed request skips the source for that month or fails the month (`on_error`), and set how often held pages are fetched again (`recheck_weeks`). A skipped source is named in the month's skip list and in a `partial` row of the run ledger, and a later run with a new id fills it in. A 401, 403 or challenge stops requests to that host until the cool-off ends ([ADR-0025](../docs-adr/0025-per-source-settings-and-blocks-as-a-stop.md)).
- **Readers.** Each entry has a `reader` of `remote` or `local`. A factory rejects a reader it does not implement. Only `remote` is implemented; `local` is the seed reader of ADR-0016.

Design record: [ADR-0019](../docs-adr/0019-connector-port-and-registry.md).

## Normalised record

A connector returns records of a fixed shape, whatever the source:

- the source it came from and the source's own reference for the record (opaque to the common stage);
- the date, and the show of the day: 1 for the first or only show, then 2, 3 in the order played. The connector derives it from its source's own markers, or refuses the record with a reason; it never passes on the source's own numbering ([ADR-0026](../docs-adr/0026-derived-event-id-show-of-the-day.md));
- attributes (venue, city, personnel, tags) as facts with their source;
- setlists, one version per source (`setlist_versions`, `performances`), and the distinct material setlists of each show derived from them as setlist variants (`setlist_variants`, `variant_songs`, `variant_sources`; ADR-0028). The precedence rule picks the shown variant.

The shape is enforced by the loader. A connector that cannot fill a field leaves it out; it does not guess.

## Common stage

Runs on normalised records from all connectors, never on raw source data.

1. **Check.** Validate the shape and required fields; fail the run on a malformed dataset.
2. **Deduplicate.** Records describe the same event when they have the same date and show of the day ([ADR-0026](../docs-adr/0026-derived-event-id-show-of-the-day.md)). The event id is that pair; nothing else is stored for it. The same string or number in two sources' own references is not evidence of the same event.
3. **Stage.** Hold the records, each keyed by its date and show of the day and citing its source reference, ready to load.

## Load and store

- The store is four modules, each with one reason to change: `src/schema.py` (tables, DDL and the migration of older databases, which drops retired tables such as the recording tables of ADR-0027), `src/validate.py` (the shape of the dataset a connector hands over), `src/load.py` (the write rules) and `src/derive.py` (the derived tables). `derive` rebuilds every derived table, conflicts and song identity (`src/songs.py`); both the load and the import of exported files call it.
- Load is an upsert keyed by the date, the show of the day and the fact's source. A stored value is never overwritten ([ADR-0005](../docs-adr/0005-never-overwrite-conflicts-table.md), [ADR-0009](../docs-adr/0009-append-only-facts-derived-conflicts.md)).
- Conflicts are derived from the facts on every load, with both values and both sources kept.
- Which source wins for a field is a precedence table in `config/precedence.yaml` (ADR-0020), applied when building the resolved view; losing values stay stored.
- Re-running with the same inputs gives the same rows and the same exports.
- Stored show numbers run 1..n on every date. Data stored before that rule is renumbered by `src/show_numbers.py` (run as `scripts/number_shows_in_order.py`), which keeps each date's order.

## Export

CSV and JSON files in `data/` are the stored state between runs ([ADR-0011](../docs-adr/0011-state-lives-in-committed-exports.md)). Only the pipeline writes them.

## Adding a source

1. Add a module under `src/sources/` with a connector class and a `create(source_id, reader, options, act_names)` factory.
   Use the shared building blocks instead of writing them again: `src/dataset.py` (dataset skeleton, fact, setlist and unattached rows, skip recording, merging) and `src/connector_kit.py` (local path, reader check, grouping shows by date, the `ShowsConnector` base).
2. Add an entry to `config/sources.yaml`.
3. Add one page under `docs/connectors/` and fixtures under `tests/fixtures/<source>/`.

`src/pipeline.py` and the store are not edited. `tests/test_connector_port.py` runs a fake connector through the pipeline to show this. It fails if a core module imports `src.sources`, and if a core module or core configuration (all of `config/` except the registry, `sources.yaml`, and the precedence table, `precedence.yaml`) contains the id, module name, web host or URL path prefix of any connector.

A source's own settings are its `options` in `config/sources.yaml`, and a connector is built with them; it is not handed the core configuration. A connector module that names songs by a reference of its own offers `song_identity(ref)`, which gives the catalogue's song id for the reference; the registry passes these to the core as a `SongIdentity`. The names a connector module may define beside its factory (`song_identity`, `MULTI_SHOW_RULE`) and their types are declared in `src/connector.py`, and the registry reads a module through those declarations only.

## Runs

A run is started by hand and loads one month at a time (ADR-0022, ADR-0023). Each finished month is recorded, so a stopped run resumes from the last one. When the run's time budget passes it starts the next run itself, which carries on from the previous run's artifact. After each run `scripts/publish.py` commits the exported `data/` files onto the branch the run was started from. Every run writes a JSON-lines log (ADR-0021) and leaves one ledger row (`populate-<Actions run id>`, status `ok`, `failed`, `cancelled` or `continued`, and the run's page in the note), even when it fails, is interrupted or stops for time (ADR-0023 amendment). Run inputs are in the README.

## Status

Built: the connector port, the registry and `config/sources.yaml`, connectors for the three sources in use, the derived event id (ADR-0026), loader checks, conflict derivation and exports.

Not built:

- Switching a source between `local` and `remote` by configuration (ADR-0016). A dataset connector reads from a configured path and has no remote counterpart; the web connectors have no local one.
- Switching a source's song ids to be stored on the performance. A source's song reference is turned into the catalogue's song id on every load by the source's own `song_identity` function, because the exports hold no column that says which ids a source claimed.
