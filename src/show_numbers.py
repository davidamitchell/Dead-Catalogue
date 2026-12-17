"""Close the gaps in stored show numbers (ADR-0026).

A show number is the show's place in the day: 1 for the first or only show, then 2, 3 in
the order played. Data stored before that rule carried a source's own numbering, which can
skip numbers (only a show 5, or shows 2 and 4). The stored numbers of a date are already in
the order of the day, so this module keeps that order and numbers the shows 1..n, in every
table keyed by date and show number. It knows no source.
"""

from __future__ import annotations

import sqlite3
from collections import Counter
from dataclasses import dataclass, field

from src.rekey import events_by_date, keys_checked_at_commit
from src.schema import SHOW_KEYED_TABLES

# Every table keyed by (show_date, show_number) but the setlist variants. Conflicts are
# derived again by the caller, but are renumbered too so the store is consistent between the
# two steps. A setlist variant's id is a digest of its show's date and number (ADR-0028), so
# a number changed in place would leave the id of another show; the caller's derive rebuilds
# the variant tables from the renumbered setlists instead.
KEYED_TABLES = tuple(t for t in SHOW_KEYED_TABLES if t != "setlist_variants")


@dataclass
class Renumbered:
    dates: list[str] = field(default_factory=list)
    rows: Counter[str] = field(default_factory=Counter)  # table -> rows given a new number


def numbers_in_order(stored: list[int]) -> dict[int, int]:
    """Each stored number of one date -> its place in the day, 1..n, keeping their order."""
    return {old: place for place, old in enumerate(sorted(stored), start=1)}


def number_shows_in_order(conn: sqlite3.Connection) -> Renumbered:
    """Renumber every date whose show numbers are not 1..n. A second call changes nothing."""
    result = Renumbered()
    with keys_checked_at_commit(conn):
        for show_date, stored in events_by_date(conn).items():
            changes = [(old, new) for old, new in numbers_in_order(stored).items() if old != new]
            if changes:
                result.dates.append(show_date)
                result.rows += _renumber_date(conn, show_date, changes)
    return result


def _renumber_date(
    conn: sqlite3.Connection, show_date: str, changes: list[tuple[int, int]]
) -> Counter[str]:
    """Apply (old, new) pairs in ascending order. Every new number is below its old one and
    above the new numbers already given, so no step lands on a number still in use."""
    rows: Counter[str] = Counter()
    for old, new in sorted(changes):
        for table in KEYED_TABLES:
            cursor = conn.execute(
                f"UPDATE {table} SET show_number = ? WHERE show_date = ? AND show_number = ?",
                (new, show_date, old),
            )
            rows[table] += cursor.rowcount
    return rows
