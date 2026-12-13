"""Hold stored records to a connector's multi-show rule (ADR-0017, ADR-0019).

A source with no show number cannot say which of several shows on a date a record
describes. Its connector therefore reports such a date as unattached. Data stored
before that rule existed can still carry the record on every show of the date. This
module removes those rows and records each as unattached, exactly as the connector
would have. It knows the rule only as a `DateLevelRule`, never a source by name.
"""

from __future__ import annotations

import sqlite3
from collections import Counter
from collections.abc import Mapping

from src.connector import DateLevelRule

# Children first, so no row is left pointing at a deleted parent.
DETACHED_TABLES = ("performances", "setlist_versions", "facts")
RECORD_TABLES = ("setlist_versions", "facts")
ON_A_CROWDED_DATE = (
    "show_date IN (SELECT show_date FROM events GROUP BY show_date HAVING COUNT(*) > 1)"
)

Removed = Counter[tuple[str, str]]  # (source_id, table) -> rows removed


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
    refs = _record_refs(conn, source_id)
    removed = Removed()
    for table in DETACHED_TABLES:
        removed[(source_id, table)] = _delete_on_crowded_dates(conn, table, source_id)
    _forget_lookups(conn, source_id, refs)
    _record_unattached(conn, source_id, rule, dates)
    return removed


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


def _record_refs(conn: sqlite3.Connection, source_id: str) -> list[str]:
    refs: set[str] = set()
    for table in RECORD_TABLES:
        rows = conn.execute(
            f"SELECT DISTINCT source_ref FROM {table} WHERE source_id = ? AND {ON_A_CROWDED_DATE}",
            (source_id,),
        )
        refs.update(ref for (ref,) in rows)
    return sorted(refs)


def _delete_on_crowded_dates(conn: sqlite3.Connection, table: str, source_id: str) -> int:
    cursor = conn.execute(
        f"DELETE FROM {table} WHERE source_id = ? AND {ON_A_CROWDED_DATE}", (source_id,)
    )
    return cursor.rowcount


def _forget_lookups(conn: sqlite3.Connection, source_id: str, refs: list[str]) -> None:
    conn.executemany(
        "DELETE FROM event_lookup WHERE source_id = ? AND source_reference = ?",
        [(source_id, ref) for ref in refs],
    )


def _record_unattached(
    conn: sqlite3.Connection, source_id: str, rule: DateLevelRule, dates: list[str]
) -> None:
    conn.executemany(
        "INSERT OR IGNORE INTO unattached (source_id, source_ref, show_date, reason)"
        " VALUES (?, ?, ?, ?)",
        [(source_id, rule.ref_for(date), date, rule.reason) for date in dates],
    )
