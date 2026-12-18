"""What the repairs that move stored rows from one show key to another share
(src/detach.py, src/show_numbers.py): the stored show numbers of each date, and a
transaction in which foreign keys are checked at commit.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager


def events_by_date(conn: sqlite3.Connection) -> dict[str, list[int]]:
    """Each stored date -> its show numbers, in ascending order."""
    by_date: dict[str, list[int]] = {}
    for show_date, number in conn.execute(
        "SELECT show_date, show_number FROM events ORDER BY 1, 2"
    ):
        by_date.setdefault(show_date, []).append(number)
    return by_date


@contextmanager
def keys_checked_at_commit(conn: sqlite3.Connection) -> Iterator[None]:
    """One transaction, committed on success and rolled back on error, whose foreign keys
    are checked at commit, so a key can move in parent and child tables one after the other.
    The setting lasts only for an open transaction, hence the explicit BEGIN."""
    with conn:
        if not conn.in_transaction:
            conn.execute("BEGIN")
        conn.execute("PRAGMA defer_foreign_keys = ON")
        yield
