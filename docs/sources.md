# Sources

What each source is good at, from real responses. Filled in by W-0015 and the per-source spikes. A blank cell means not yet checked.

| Source | Describes | Good at | Weak at | Trust | Lookup | Rate-limit headers |
|---|---|---|---|---|---|---|
| archive_org | Recordings | Recording identifiers, taper, lineage, file lists, tracklist text in `description` | No show or event field; venue spelled three ways across one date; tracklists unstructured | Lower: uploader-typed | JSON search by date, then `/metadata/<id>` | None seen in the W-0004 spike |
| etree | Recordings | | | | | |
| jerrybase | Shows | | | | | |
| jerrygarcia | Shows | | | | | |
| deadlists | Shows | | | | | |
| grateful_stats | | Deferred (W-0012) | | | | |

Evidence for the archive_org row: `learnings.md`, 2026-12-05 spike entry, and `tests/fixtures/archive_org/`.
