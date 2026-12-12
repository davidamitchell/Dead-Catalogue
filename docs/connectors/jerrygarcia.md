# Connector: jerrygarcia

**Status:** not built. **Describes:** shows. **Trust:** not yet known.

## Lookup

- `/shows/` lists show pages and `/show-sitemap*.xml` enumerates them.
- `/show/<date>-<venue-slug>/` has the set list with `>` segues, lineup, venue and release facts. The slug cannot be guessed; it comes from the sitemap or the list.
- Server-rendered WordPress.

## Identifiers and numbering

- The reference is the show page path. No early/late label has been seen.

## Gaps

- Covers Jerry Garcia bands, so it may not cover every Grateful Dead show.

## Access

- robots.txt allows everything except `/cms/wp-admin/`.
- Behind Cloudflare. A challenge page is a stop.
- Rate-limit headers: none seen; `Last-Modified` only.
