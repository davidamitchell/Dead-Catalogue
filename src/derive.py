"""Derived tables: rebuilt from the stored rows, never loaded as given.

Every derived table is rebuilt by `derive`, which both the loader and the import of
exported files call, so a new derived table is added there and nowhere else.
"""

from __future__ import annotations

import sqlite3

from src.connector import SongIdentity
from src.songs import resolve_songs

# Event fields that have one true value, so two values are a conflict. Other
# fields (personnel, tags) are sets and never conflict. This list moves to the
# YAML configuration with the precedence rules (W-0021).
SINGLE_VALUED_FIELDS = ("venue", "city", "location", "show_label")


def derive(conn: sqlite3.Connection, identity: SongIdentity) -> None:
    """Rebuild every derived table from the stored rows: conflicts, then song identity."""
    rebuild_conflicts(conn)
    resolve_songs(conn, identity)


def rebuild_conflicts(conn: sqlite3.Connection) -> None:
    """Derive conflicts: two distinct values for one event and a single-valued field."""
    conn.execute("DELETE FROM conflicts")
    marks = ", ".join("?" for _ in SINGLE_VALUED_FIELDS)
    conn.execute(
        f"""
        INSERT INTO conflicts
        SELECT DISTINCT a.show_date, a.show_number, a.field,
               a.value, a.source_id, b.value, b.source_id
        FROM facts a
        JOIN facts b
          ON a.show_date = b.show_date
         AND a.show_number = b.show_number
         AND a.field = b.field
         AND a.value <> b.value
         AND (a.value, a.source_id) < (b.value, b.source_id)
        WHERE a.field IN ({marks})
        """,
        SINGLE_VALUED_FIELDS,
    )
