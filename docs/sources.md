# Sources

A brief summary of each source. Details are in [`connectors/`](connectors/README.md). Consult this table before choosing where a field comes from.

| Source | Describes | Good at | Trust | Page |
|---|---|---|---|---|
| etree | Recordings (out of scope) | Not known; blocked | Lower: uploader-typed | [etree](connectors/etree.md) |
| jerrybase | Shows | Setlists with segues, personnel | Curated | [jerrybase](connectors/jerrybase.md) |
| jerrygarcia | Shows | Setlists, lineup, venue (not built) | Not yet known | [jerrygarcia](connectors/jerrygarcia.md) |
| deadlists | Shows | Timed songs, set structure, recording notes | Not yet known | [deadlists](connectors/deadlists.md) |

Last.fm is a candidate for the owner's own listening history, not a source of show facts. It is not built; see W-0056.

The catalogue is of shows: setlists and the facts about each show. Recordings are out of scope (owner, 2026-12-11): the archive_org connector, the recording tables and the rows they held were removed ([ADR-0027](../docs-adr/0027-shows-only-recordings-removed.md)). Shows define events. A challenge page (Turnstile or similar) is a stop, not something to get around.
