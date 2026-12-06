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
| Connector (one per source) | Its source: how to fetch it, its identifiers, names, numbering, quirks, and trust | Any other source, the store, or the event id |
| Common stage | The normalised record shape and the rules for combining records from many connectors | How any source names or numbers anything |
| Store and export | Tables, the event id, conflicts, the CSV and JSON exports | Where a record came from beyond its recorded source |

## Connectors

A connector turns one source into normalised records and does all of the following itself:

1. **Fetch.** Through `src/fetch.py` only (see [ADR-0010](../docs-adr/0010-obey-server-signals-then-back-off.md)), or from saved local files (see [ADR-0016](../docs-adr/0016-local-seed-then-source-by-configuration.md)).
2. **Check.** Reject or flag input that is not what the source is documented to deliver.
3. **Clean.** Trim, decode and fix the source's own formatting.
4. **Transform.** Map the source's names, numbers and structure to the normalised record shape.

Everything particular to a source stays inside its connector: identifier formats, how it numbers several shows on a day, spelling of songs and venues, what counts as a concert in that source, what it leaves out. The common stage never branches on the source.

Each source can have two readers behind one connector: `local` (files in the repository) and `remote` (the origin). Configuration chooses which one runs, so moving from a seed run to a regular run is a configuration change.

## Normalised record

A connector returns records of a fixed shape, whatever the source:

- the source it came from and the source's own reference for the record (opaque to the common stage);
- the date and any within-date discriminator the connector could determine, stated as the connector's own claim;
- attributes (venue, city, personnel, tags) as facts with their source;
- setlists, one version per source;
- recordings, where the source describes recordings.

The shape is enforced by the loader. A connector that cannot fill a field leaves it out; it does not guess.

## Common stage

Runs on normalised records from all connectors, never on raw source data.

1. **Check.** Validate the shape and required fields; fail the run on a malformed dataset.
2. **Deduplicate.** Decide which records describe the same real-world event, using the rules in [ADR-0017](../docs-adr/0017-universal-event-id-and-crosswalk.md). The same string or number in two sources is not evidence of the same event.
3. **Stage.** Hold the resolved records, with the crosswalk from each source's reference to the event id, ready to load.

## Load and store

- Load is an upsert keyed by the event id and the fact's source. A stored value is never overwritten ([ADR-0005](../docs-adr/0005-never-overwrite-conflicts-table.md), [ADR-0009](../docs-adr/0009-append-only-facts-derived-conflicts.md)).
- Conflicts are derived from the facts on every load, with both values and both sources kept.
- Which source wins for a field is a precedence table in configuration, applied when building the resolved view; losing values stay stored.
- Re-running with the same inputs gives the same rows and the same exports.

## Export

CSV and JSON files in `data/` are the stored state between runs ([ADR-0011](../docs-adr/0011-state-lives-in-committed-exports.md)). Only the pipeline writes them.

## Adding a source

Add one connector under `src/sources/`, one page under `docs/connectors/`, one fixture folder under `tests/fixtures/<source>/`, and one entry in the sources configuration. No change to the common stage, the store or the exports.

## Status

The connector boundary, loader checks, conflict derivation and exports exist. Event-id resolution (ADR-0017) and the per-source `local` and `remote` readers (ADR-0016) are proposed and tracked in [`BACKLOG.md`](../BACKLOG.md). Until the event id exists the loader keys events by date and show number as supplied by the connector.
