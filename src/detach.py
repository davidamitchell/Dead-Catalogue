"""Hold stored records to a connector's multi-show rule (ADR-0019, ADR-0026).

A source with no show number cannot say which of several shows on a date a record
describes. Its connector therefore reports such a date as unattached. Data stored
before that rule existed can still carry the record on every show of the date. This
module removes those rows and records each as unattached, exactly as the connector
would have. It knows the rule only as a `DateLevelRule`, never a source by name.

The same limit means a date-level source cannot attest a show of its own. Older data holds
events that only such sources record, beside the real show of the date, and events no
source records at all; they are folded away before the rule is applied, so no record is
detached from a date that has one show and every event holds a record.
"""

from __future__ import annotations

import sqlite3
from collections import Counter
from collections.abc import Mapping

from src.connector import DateLevelRule

# Children first, so no row is left pointing at a deleted parent.
DETACHED_TABLES = ("performances", "setlist_versions", "facts")
ON_A_CROWDED_DATE = (
    "show_date IN (SELECT show_date FROM events GROUP BY show_date HAVING COUNT(*) > 1)"
)

Removed = Counter[tuple[str, str]]  # (source_id, table) -> rows removed

# Every table keyed by (show_date, show_number) that holds a record of the show.
RECORD_TABLES = ("facts", "recordings", "setlist_versions", "performances")


def fold_unattested_events(
    conn: sqlite3.Connection, rules: Mapping[str, DateLevelRule]
) -> list[tuple[str, int]]:
    """Remove each event that no source with show numbers records, where it is not needed.

    On a date with another, attested event, its rows move to the date's first attested
    event; where the date still has several events, the detach that follows reports them as
    unattached. On a date no such source records, the events are not merged, because they
    may be different shows; only events no source records at all are removed. Returns the removed (date, number) pairs;
    a second call removes nothing.
    """
    folded: list[tuple[str, int]] = []
    with conn:
        if not conn.in_transaction:
            conn.execute("BEGIN")
        conn.execute("PRAGMA defer_foreign_keys = ON")
        for show_date, numbers in _events_by_date(conn).items():
            attested = [n for n in numbers if _recorded(conn, show_date, n, exclude=rules)]
            if not attested:
                # several events only date-level sources record may be several real shows:
                # they are kept apart, and only events with no record at all go
                attested = [n for n in numbers if _recorded(conn, show_date, n, exclude={})]
            target = attested[0] if attested else None
            for number in numbers:
                if number not in attested:
                    _fold(conn, show_date, number, target)
                    folded.append((show_date, number))
    return folded


def _events_by_date(conn: sqlite3.Connection) -> dict[str, list[int]]:
    by_date: dict[str, list[int]] = {}
    for show_date, number in conn.execute(
        "SELECT show_date, show_number FROM events ORDER BY 1, 2"
    ):
        by_date.setdefault(show_date, []).append(number)
    return by_date


def _recorded(
    conn: sqlite3.Connection, show_date: str, number: int, exclude: Mapping[str, object]
) -> bool:
    """Whether a source not in `exclude` holds a record of the event."""
    marks = ", ".join("?" for _ in exclude)
    return any(
        conn.execute(
            f"SELECT 1 FROM {table} WHERE show_date = ? AND show_number = ?"
            f" AND source_id NOT IN ({marks}) LIMIT 1",
            (show_date, number, *exclude),
        ).fetchone()
        for table in RECORD_TABLES
    )


def _fold(conn: sqlite3.Connection, show_date: str, number: int, target: int | None) -> None:
    """Move the event's rows to `target`, if any (a row the target already holds is
    dropped), then delete what is left and the event itself. Keys are checked at commit."""
    key = (show_date, number)
    for table in (*RECORD_TABLES, "conflicts"):
        if target is not None and table != "conflicts":  # conflicts are derived again
            conn.execute(
                f"UPDATE OR IGNORE {table} SET show_number = ?"
                " WHERE show_date = ? AND show_number = ?",
                (target, *key),
            )
        conn.execute(f"DELETE FROM {table} WHERE show_date = ? AND show_number = ?", key)
    conn.execute("DELETE FROM events WHERE show_date = ? AND show_number = ?", key)


def detach_from_multi_show_dates(
    conn: sqlite3.Connection, rules: Mapping[str, DateLevelRule]
) -> Removed:
    """Apply every source's rule. Safe to repeat: a second call removes nothing."""
    removed: Removed = Counter()
    with conn:
        for source_id, rule in sorted(rules.items()):
            removed += _detach_source(conn, source_id, rule)
    return removed


def _detach_source(conn: sqlite3.Connection, source_id: str, rule: DateLevelRule) -> Removed:
    dates = _crowded_dates_with_records(conn, source_id)
    removed = Removed()
    for table in DETACHED_TABLES:
        removed[(source_id, table)] = _delete_on_crowded_dates(conn, table, source_id)
    _record_unattached(conn, source_id, rule, dates)
    _drop_emptied_events(conn, dates)
    return removed


def _drop_emptied_events(conn: sqlite3.Connection, dates: list[str]) -> None:
    """An event left with no record is no longer known to exist: its records are unattached."""
    held = " OR ".join(
        f"EXISTS (SELECT 1 FROM {t} r WHERE r.show_date = e.show_date"
        " AND r.show_number = e.show_number)"
        for t in RECORD_TABLES
    )
    conn.executemany(
        f"DELETE FROM events AS e WHERE e.show_date = ? AND NOT ({held})",
        [(date,) for date in dates],
    )


def _crowded_dates_with_records(conn: sqlite3.Connection, source_id: str) -> list[str]:
    rows = conn.execute(
        f"""
        SELECT show_date FROM facts WHERE source_id = ? AND {ON_A_CROWDED_DATE}
        UNION
        SELECT show_date FROM setlist_versions WHERE source_id = ? AND {ON_A_CROWDED_DATE}
        ORDER BY 1
        """,
        (source_id, source_id),
    )
    return [date for (date,) in rows]


def _delete_on_crowded_dates(conn: sqlite3.Connection, table: str, source_id: str) -> int:
    cursor = conn.execute(
        f"DELETE FROM {table} WHERE source_id = ? AND {ON_A_CROWDED_DATE}", (source_id,)
    )
    return cursor.rowcount


def _record_unattached(
    conn: sqlite3.Connection, source_id: str, rule: DateLevelRule, dates: list[str]
) -> None:
    conn.executemany(
        "INSERT OR IGNORE INTO unattached (source_id, source_ref, show_date, reason)"
        " VALUES (?, ?, ?, ?)",
        [(source_id, rule.ref_for(date), date, rule.reason) for date in dates],
    )
