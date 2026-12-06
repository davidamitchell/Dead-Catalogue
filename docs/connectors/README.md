# Connectors

One page per source. Each page holds everything particular to that source. Core documents link here and do not repeat these details.

## Contract

A connector:

- fetches only through `src/fetch.py`, or reads saved local files;
- checks, cleans and transforms the source's data into the normalised record described in [`../architecture.md`](../architecture.md);
- keeps its identifiers, naming, numbering and quirks to itself;
- records the source on every fact;
- has fixtures in `tests/fixtures/<source>/` and tests that run offline.

## Page template

Each connector page covers: what the source describes, how to look it up, identifiers and numbering, naming, what the connector checks, known gaps, access rules and rate-limit signals, and trust.

## Index

| Source | Describes | Page |
|---|---|---|
| archive_org | Recordings | [archive_org.md](archive_org.md) |
| jerrybase | Shows | [jerrybase.md](jerrybase.md) |
| deadlists | Shows | [deadlists.md](deadlists.md) |
| jerrygarcia | Shows | [jerrygarcia.md](jerrygarcia.md) |
| etree | Recordings | [etree.md](etree.md) |

Local dataset connectors (ADR-0016) get a page each when they are built.
