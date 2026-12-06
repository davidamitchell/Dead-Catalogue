# Connector: deadlists

**Describes:** shows. **Trust:** not yet known.

## Lookup

- `browse.php?year=YYYY` lists ids with date (M/D/YYYY) and venue.
- `index.php?show=<id>&embed=1` gives the detail: timed songs, set structure and recording notes. One request per show.
- `browse.php?date=` ignores the date and returns the home layout; do not use it.

## Identifiers and numbering

- The source's reference is its show id.
- It has no show number or early/late label on the pages seen.

## Naming

- Songs use deadlists' own spelling, for example different apostrophes and hyphens than other sources.

## Checks

- Dates are converted from M/D/YYYY. A row without a parseable date is rejected.

## Gaps

- The year list has no setlists, so each show costs another request.
- It does not cover every show.

## Access

- robots.txt has comments only, no `Disallow` lines.
- Behind Cloudflare. A challenge page is a stop.
- Rate-limit headers: none seen; no cache validators.
