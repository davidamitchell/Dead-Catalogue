# Sources

What each source is good at, from real responses captured by the `explore-sources` workflow (runs 47579681319 on 2026-12-05 and 47591575995 on 2026-12-06: home pages, year lists and the show pages for 1977-05-08 and 1970-02-14). A blank cell means not yet checked. Per-source spikes fill in the rest.

| Source | Describes | Good at | Weak at | Trust | Lookup | Rate-limit headers |
|---|---|---|---|---|---|---|
| archive_org | Recordings | Recording identifiers, taper, lineage, file lists, tracklist text in `description`; SHNIDs appear in free text and in some identifiers | No show or event field; venue spelled three ways on one date; tracklists unstructured | Lower: uploader-typed | JSON search by date, then `/metadata/<id>`; no key | None seen (W-0004, W-0015) |
| etree (etreedb.org) | Recordings | Not yet known | The home page returns a Cloudflare Turnstile verification page, so scripts cannot read it | Lower: uploader-typed | Blocked; see W-0008 | None seen (challenge page only) |
| jerrybase | Shows | Server-rendered. Event id is `YYYYMMDD-NN`, where NN is the show number, so `/events/19700214-01` (Early) and `-02` (Late) are separate events. `/events?year=YYYY` lists every show of the year with date, venue, act and the full setlist in one page (one request per year). The event page adds personnel with instruments, set labels, `>` segue markers, release footnotes, and a Recordings table pairing each SHNID with an archive.org identifier and SBD/AUD type | Song names differ from other sources (see below). The per-SHNID `/events/<n>/sources` link is disallowed by robots.txt and is not followed; the pairing is already in the event page | Curated, not uploader-typed | `/events?year=YYYY` to enumerate; `/events/YYYYMMDD-NN` for detail | None seen; `Cache-Control: max-age=0, private, must-revalidate`, no ETag |
| jerrygarcia | Shows | Server-rendered WordPress. `/shows/` lists show pages, `/show-sitemap*.xml` enumerates them, `/show/<date>-<venue-slug>/` has a set list with `>` segues, lineup, venue and release facts | Mixes Grateful Dead and other Garcia bands (1977: 60 Grateful Dead, 61 Jerry Garcia Band pages); the band is only on the page, not in the URL, so every page of a year must be fetched to find the Dead shows. The venue slug cannot be guessed, so it must come from the sitemap. Two shows on a date are two pages, labelled `Early Show` or `Late Show` in the first line of `p.venue-address`. The slug is not a reliable label: `-early-show`, a bare slug, a WordPress `-2` clash suffix and different venue slugs all occur for paired shows. Coverage checked only for 1977 (all 60 committed events present) | Not yet known | Sitemap or `/shows/`, then the show page | None seen; `Last-Modified` only |
| deadlists | Shows | Server-rendered year list (`browse.php?year=YYYY`) with date (M/D/YYYY), venue and a lazy-loaded detail endpoint `index.php?show=<id>&embed=1`. The detail has timed songs, set structure and recording notes | The year list has no setlists, so each show costs one more request. No 2/14/1970 entry (the year list has 2/12 then 2/20), so it does not cover every show. `browse.php?date=` ignores the date and returns the home layout | Not yet known | `browse.php?year=` for ids, then `index.php?show=<id>&embed=1` | None seen; no cache validators |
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

## Song name variants seen on 1977-05-08

The same songs are spelled differently across sources, so identity cannot be an exact string match (W-0032).

| jerrybase | jerrygarcia | deadlists |
|---|---|---|
| Minglewood Blues | New Minglewood Blues | New Minglewood Blues |
| Lazy Lightning | Lazy Lightning | Lazy Lightnin' |
| Dancin' In The Streets | Dancin' In The Street | Dancing in the Street |
| Brown Eyed Women | Brown Eyed Women | Brown-Eyed Women |

## Show numbering

jerrybase numbers shows within a date (`-01`, `-02`) and labels 1970-02-14 as Early and Late. That matches our key of date plus show number (ADR-0004). deadlists has no such number. jerrygarcia has no number either, but labels paired pages `Early Show` and `Late Show` in the venue block (W-0009), which maps to jerrybase `-01` and `-02` on 1970-02-14. Whether an unlabelled page is always the only show on its date is unverified.
