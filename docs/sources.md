# Sources

A brief summary of each source. Details are in [`connectors/`](connectors/README.md). Consult this table before choosing where a field comes from.

| Source | Describes | Good at | Trust | Page |
|---|---|---|---|---|
| archive_org | Recordings | Recording identifiers, taper, lineage, file lists | Lower: uploader-typed | [archive_org](connectors/archive_org.md) |
| etree | Recordings | Not known; blocked | Lower: uploader-typed | [etree](connectors/etree.md) |
| jerrybase | Shows | Setlists with segues, personnel, recording pairings | Curated | [jerrybase](connectors/jerrybase.md) |
| jerrygarcia | Shows | Setlists, lineup, venue (not built) | Not yet known | [jerrygarcia](connectors/jerrygarcia.md) |
| deadlists | Shows | Timed songs, set structure, recording notes | Not yet known | [deadlists](connectors/deadlists.md) |

Last.fm is a candidate for the owner's own listening history, not a source of show facts. It is not built; see W-0056.

Shows define events. Recordings attach to events and do not define them. A challenge page (Turnstile or similar) is a stop, not something to get around.
