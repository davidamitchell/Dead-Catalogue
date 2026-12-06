# Sources

What each source is good at, from real responses captured by the `explore-sources` workflow (run 47579681319, 2026-12-05, home page and robots.txt only). A blank cell means not yet checked. Per-source spikes fill in the rest.

| Source | Describes | Good at | Weak at | Trust | Lookup | Rate-limit headers |
|---|---|---|---|---|---|---|
| archive_org | Recordings | Recording identifiers, taper, lineage, file lists, tracklist text in `description`; SHNIDs appear in free text and in some identifiers | No show or event field; venue spelled three ways on one date; tracklists unstructured | Lower: uploader-typed | JSON search by date, then `/metadata/<id>`; no key | None seen (W-0004, W-0015) |
| etree (etreedb.org) | Recordings | Not yet known | The home page returns a Cloudflare Turnstile verification page, so scripts cannot read it | Lower: uploader-typed | Blocked; see W-0008 | None seen (challenge page only) |
| jerrybase | Shows | Server-rendered; `/events?year=YYYY` lists, `/acts/grateful-dead`, charts; sitemap at `/sitemap.xml.gz` | Not yet known | Not yet known | `/events?year=1977` is the likely entry; show page pattern unknown | None seen on the home page |
| jerrygarcia | Shows | Server-rendered WordPress; show pages at `/show/<date>-<venue-slug>/`; robots.txt allows everything; sitemap at `/sitemap_index.xml` | Jerry Garcia bands, so may not cover every Grateful Dead show | Not yet known | `/shows/` list and the sitemap | None seen |
| deadlists | Shows | Server-rendered browse pages: `browse.php?year=`, `browse.php?date=`, `songs.php`, `browse_by.php?type=venue` | Not yet known | Not yet known | `browse.php?date=` style | None seen |
| grateful_stats | | Deferred (W-0012) | | | | |

## Access rules seen

| Source | robots.txt |
|---|---|
| archive_org | Allows the paths used. Disallows `/control/` and `/report/`. |
| etree | Allows `*`, with `Content-Signal: search=yes,ai-train=no,use=reference`. Disallows named AI crawlers. The challenge page blocks scripts regardless. |
| jerrybase | Many `Disallow` patterns for edit and modal paths, including `/*sources*`, `/*images*` and `/event_sources`. Check each path against them. No `Crawl-delay`. |
| jerrygarcia | Allows everything except `/cms/wp-admin/`. |
| deadlists | Comments only (Cloudflare content-signal text), no `Disallow` lines. |

Four of five sources sit behind Cloudflare. A challenge page is a stop, not something to get around.

Evidence: `learnings.md` (2026-12-05 entries), `tests/fixtures/archive_org/`, and the `explore-sources` artifact.

The fetch client records which limit-related headers each host sends in `Fetcher.signals`. The explore workflow output lists them; copy them here when a source starts sending any.
