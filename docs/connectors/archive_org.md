# Connector: archive_org

**Status:** out of scope and disabled (owner, 2026-12-11); to be removed by W-0058. **Describes:** recordings. A recording attaches to an event; it does not define one. **Trust:** lower, metadata is typed by uploaders.

## Connector

Kind: recordings. Class `ArchiveOrgConnector` in `src/sources/archive_org.py`, built by `create` and listed in `config/sources.yaml`. It lists the year once (option `year_index`), reports dates with new recordings, and attaches each recording to a show using the core matching rules.

## Lookup

- JSON search by date or year, then `/metadata/<identifier>`. No key.

## Identifiers and numbering

- The recording identifier is the source's reference.
- There is no show or event field. Which show of a day a recording covers is read from the identifier or title (early, late); otherwise it stays unattached with a reason.
- SHNIDs appear in free text and in some identifiers.

## Naming

- Venue is spelled in several ways for one date.

## Checks

- Tracklists are unstructured text in `description` and are stored as such, not parsed into a setlist.
- Attachment rules live in `src/matching.py`; every attachment decision is stored as a fact with its reason.

## Gaps

- No event field; taper and lineage are free text.

## Access

- robots.txt allows the paths used and disallows `/control/` and `/report/`.
- Rate-limit headers: none seen.
- Already-held recordings are not requested again (ADR-0015).
