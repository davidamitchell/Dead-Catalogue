"""Which stored pages need no request this run (W-0039).

Neither jerrybase nor deadlists says when a page changed, so a stored page is
fetched again on a rolling schedule: each key falls due once every `weeks` weeks, at
a week derived from a hash of the key. No state is kept, and a run on any day of a
week gives the same answer.
"""

from __future__ import annotations

import hashlib
import sqlite3
from datetime import date


def due(key: str, today: date, weeks: int) -> bool:
    offset = int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)
    return (offset + (today.toordinal() - 1) // 7) % weeks == 0


def held_pages(
    conn: sqlite3.Connection, today: date, weeks: int
) -> tuple[set[str], set[tuple[str, int]]]:
    """(jerrybase event ids, deadlists (date, show number)) that are stored and not due."""
    events: set[str] = set()
    shows: set[tuple[str, int]] = set()
    for day, number, source in conn.execute(
        "SELECT DISTINCT show_date, show_number, source_id FROM setlist_versions"
    ):
        event_id = f"{day.replace('-', '')}-{number:02d}"
        if due(event_id, today, weeks):
            continue
        if source == "jerrybase":
            events.add(event_id)
        elif source == "deadlists":
            shows.add((day, number))
    return events, shows
