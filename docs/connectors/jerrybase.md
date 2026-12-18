# Connector: jerrybase

**Describes:** shows (events). **Trust:** curated, not uploader-typed.

## Connector

Kind: shows. Class `JerrybaseConnector` in `src/sources/jerrybase.py`, built by `create` and listed in `config/sources.yaml`. It selects the configured acts' rows from the year list, fetches event pages (skipping stored ones unless the rolling recheck makes them due), and emits one `ShowRef` per selected show.

## Lookup

- `/events?year=YYYY` lists the year's shows with date, venue, act and the full setlist on one page.
- `/events/<event id>` gives the detail: personnel with instruments, set labels, `>` segue markers, release footnotes, and a recordings table pairing each SHNID with an archive.org identifier and its SBD or AUD type. The connector does not read the recordings table: the catalogue holds shows only ([ADR-0027](../../docs-adr/0027-shows-only-recordings-removed.md)).
- Server-rendered HTML, parsed with BeautifulSoup.

## Identifiers and numbering

- The event id is `YYYYMMDD-NN`. NN is jerrybase's own ordinal among the events it lists for that date. It is not a count of Grateful Dead shows, and it can start above 1. Private, studio and cancelled events share the ordinal.
- Early and late shows carry an Early or Late label, on the year list and on the event page.
- The show number is derived, not copied from NN (ADR-0026). The selected events of a date are numbered 1..n: by the Early/Late label when every selected show of that date carries a different one, otherwise by NN, since jerrybase numbers a day's events in the order they happened. On the saved year list every two-show date has Early on the lower NN.
- The event id stays the source reference: every row cites its event page.

## Naming

- Song names follow jerrybase's own spelling and differ from other sources. Songs link to jerrybase song pages, and that link is the strongest song identity available.

## Checks

- Only events that are public, not cancelled and of type show count as concerts.
- A page that does not parse to a date and a venue is rejected.

## Gaps

- The per-SHNID `/events/<n>/sources` path is disallowed by robots.txt and is not followed.

## Access

- robots.txt has many `Disallow` patterns for edit and modal paths, including `*sources*`, `*images*` and `/event_sources`. Check each path against them. No `Crawl-delay`.
- Behind Cloudflare. A challenge page is a stop.
- Rate-limit headers: none seen. `Cache-Control: max-age=0, private, must-revalidate`, no ETag.
