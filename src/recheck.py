"""Which stored pages need no request this run (W-0039).

No source says when a page changed, so a stored page is
fetched again on a rolling schedule: each key falls due once every `weeks` weeks, at
a week derived from a hash of the key. No state is kept, and a run on any day of a
week gives the same answer.
"""

from __future__ import annotations

import hashlib
import sqlite3
from collections.abc import Mapping
from datetime import date

from src.connector import Stored


def due(key: str, today: date, weeks: int) -> bool:
    offset = int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)
    return (offset + (today.toordinal() - 1) // 7) % weeks == 0


def stored_state(
    conn: sqlite3.Connection,
    today: date,
    weeks: int,
    per_source: Mapping[str, int] | None = None,
) -> Stored:
    """Stored pages not due for a recheck, keyed by source.

    `per_source` overrides `weeks` for the sources it names."""
    pages: dict[str, set[tuple[str, int]]] = {}
    numbers: dict[str, dict[str, tuple[str, int]]] = {}
    for day, number, source, ref in conn.execute(
        "SELECT show_date, show_number, source_id, source_ref FROM facts"
        " UNION SELECT show_date, show_number, source_id, source_ref FROM setlist_versions"
    ):
        numbers.setdefault(source, {})[ref] = (day, number)
    for day, number, source in conn.execute(
        "SELECT DISTINCT show_date, show_number, source_id FROM setlist_versions"
    ):
        if not due(
            f"{day.replace('-', '')}-{number:02d}", today, (per_source or {}).get(source, weeks)
        ):
            pages.setdefault(source, set()).add((day, number))
    return Stored(pages=pages, numbers=numbers)
