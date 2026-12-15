---
title: "ADR-0026: An event's id is derived: its date and its show of the day"
status: "Accepted"
date: "2026-12-14"
authors: "David Mitchell (owner, decision 2026-12-13); agent (record)"
tags: ["architecture", "decision", "schema"]
supersedes: "0017"
superseded_by: ""
---

## Status

Accepted 2026-12-13 by the project owner. Supersedes [ADR-0017](0017-universal-event-id-and-lookup-table.md). Restates the show-number rule of [ADR-0004](0004-event-key-date-and-show-number.md), which stays in force.

## Context

ADR-0004 keys an event by date plus a show number: 1 for a single show and 1, 2 and so on for a date with several. ADR-0017 then added a random UUID per event and a lookup table from each source's reference to that UUID, because sources number shows differently and the core needed an identity no source defines.

As built, the UUID and the lookup table carried no information the date and show number did not already hold. Every dependent table stayed keyed by date and show number, the lookup table was filled from those keys after the fact, its `evidence` column was always empty, and its `INSERT OR IGNORE` dropped a second link for a reference silently. A random id cannot be derived again from the sources, so `data/` could not be rebuilt from code alone.

The show number itself was not the one ADR-0004 describes. The jerrybase connector copied the suffix of jerrybase's event id, which is jerrybase's own order among all of its events on a date, other bands and private events included. Stored dates therefore held numbers such as only a show 5, or shows 2 and 4.

The other shows sources (deadlists, deadlyarchive, gdshowsdb) carry no marker that says which show of a day a record is, or carry one whose meaning differs from ours, and already refuse dates with several shows. Recording attachment (`src/matching.py`) works on the date and show number of a `ShowRef` and never read the lookup table.

## Decision

We will identify an event by its date and its show of the day, and by nothing else.

1. The show number is the show's place in the day: 1 for the first or only show of the act that day, then 2, 3 in the order played. No source's own number is stored as ours.
2. Each connector derives that number from its own markers, or refuses the record with a reason (an unattached row or a skip). The core never interprets a source's numbering.
3. jerrybase derives it from its year list: the selected events of a date are numbered 1..n. When every selected show of the date carries a different early/late label, the label gives the order; otherwise the event id suffix does, because jerrybase numbers a day's events in the order they happened. The event id stays the source reference of every row the connector writes.
4. deadlists, deadlyarchive and gdshowsdb keep refusing a date with several shows. gdshowsdb's `YYYY/MM/DD/N` key orders its shows of a day, but it often counts a different set of shows from ours on the same date, so its N is not our show of the day.
5. No random id and no lookup table are stored. Schema version 4 drops `events.event_id` and the `event_lookup` table; files exported before it are still read, without those values.
6. An event that only date-level sources record is not a show: those sources cannot tell the shows of a date apart, so they cannot attest one. Older data holds 184 such events, each beside the real show of its date (often at show 1, pushing the real show to 2), and one event no source records. `src/detach.py` folds them away first (their rows move to the date's attested show), then holds date-level records to the multi-show rule (`scripts/detach_multi_show_dates.py`).
7. Stored data that predates the rule is then renumbered by code (`src/show_numbers.py`, run by `scripts/number_shows_in_order.py`): on each date the stored numbers keep their order and become 1..n in every table keyed by date and show number.
8. Importing or migrating a store does not renumber or fold. Both are one-off repairs of data written before this rule, run by the two scripts in that order; the invariants in `tests/test_data_invariants.py` fail if a store needs them again.

The derived key is chosen because it can be computed again from the sources at any time, it is what every table was already keyed by, and it keeps source knowledge inside the connector.

## Consequences

### Positive

- **POS-001**: `data/` is rebuilt from code and sources alone; no stored value exists that a rerun cannot produce. (Amended 2026-12-15: except 8 events that only the local date-level datasets record, such as 1965-05-05; a live run attaches those datasets only to shows jerrybase reports.)
- **POS-002**: Two connectors that derive the same date and show of the day meet on the same event without a mapping table.
- **POS-003**: The `event_lookup` failure modes recorded in the 2026-12-13 audit (silently dropped links, mislabelled match rules, empty evidence) go with the table.
- **POS-004**: A show number now means the same thing on every date, so a query for the second show of a day is correct.

### Negative

- **NEG-001**: A show discovered later that was played before a stored show of the same day changes the stored show's number. The rows of that date must be renumbered, by the same rule, when that happens.  (Amended 2026-12-15: jerrybase now stops the month with `NumberingChangedError`, naming the pages, when a stored page's number changes, instead of filing one show under another's number.)
- **NEG-002**: If jerrybase's selection for a date changes (an event recategorised from private to public, or a second act configured), its derived numbers for that date change.
- **NEG-003**: Records from date-level sources on dates with several shows stay unattached; no marker exists to place them.
- **NEG-004**: The early/late label and the suffix could disagree on a date; the label wins without a recorded conflict. They agree on every labelled date held when this was written.
- **NEG-005**: A date where jerrybase knows one show but a date-level source held records for a second, real show cannot be told from a ghost: the fold moves those records onto jerrybase's show. No such date exists in the data folded on 2026-12-14 (each folded date had one attested show, checked by review). Where no source with show numbers records a date, its events are kept apart and detached rather than merged.

## Alternatives Considered

### ALT-001: Keep ADR-0017 (random UUID plus lookup table)

- **Description**: Build the match rules of ADR-0017 on top of the stored UUIDs.
- **Rejection Reason**: The owner chose a derived id (2026-12-13). A random id cannot be reproduced from sources, and the table duplicated the date and show number it was filled from.

### ALT-002: Keep the source's own number as ours

- **Description**: Store jerrybase's event id suffix as the show number, as before.
- **Rejection Reason**: It counts events that are not shows of the act, so it skips numbers and disagrees with ADR-0004.

### ALT-003: A hash of the date and show number as an id

- **Description**: Store a deterministic id computed from the key.
- **Rejection Reason**: It adds a column that holds no information beyond the key it is computed from.

## Implementation Notes

- **IMP-001**: `number_of_the_day` in the jerrybase connector derives the number; `parse_event` and `collect` take it as an argument.
- **IMP-002**: `src/db.py` lists retired tables and columns. `connect` drops them from an existing database; `import_all` does not read them; `export_all` deletes the retired tables' files.
- **IMP-003**: `tests/test_data_invariants.py` checks that the show numbers of every date in `data/events.csv` run 1..n, that every event holds at least one record, that each stored jerrybase page's number is its place among that date's stored pages (what a live run derives), and that no retired table's file is committed. Running the two scripts on the committed data changes nothing.

## References

- **REF-001**: [ADR-0004](0004-event-key-date-and-show-number.md), [ADR-0017](0017-universal-event-id-and-lookup-table.md) (superseded), [ADR-0019](0019-connector-port-and-registry.md).
- **REF-002**: [`docs/architecture.md`](../docs/architecture.md), [`docs/connectors/jerrybase.md`](../docs/connectors/jerrybase.md), [`docs/connectors/gdshowsdb.md`](../docs/connectors/gdshowsdb.md).
- **REF-003**: `BACKLOG.md` W-0043.
