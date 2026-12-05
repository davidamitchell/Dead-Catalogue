"""SQLite schema and loading.

Load rule (ADR-0009): facts are append-only. A fact is identified by event,
field, source, value and source reference, so `INSERT OR IGNORE` only skips an
exact duplicate and never discards a different value. The conflicts table is
derived from the facts after each load, which makes the result independent of
the order in which sources are loaded.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    source_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL CHECK (show_number >= 1),
    PRIMARY KEY (show_date, show_number)
);

CREATE TABLE IF NOT EXISTS facts (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    field TEXT NOT NULL,
    value TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    source_ref TEXT NOT NULL,
    PRIMARY KEY (show_date, show_number, field, source_id, value, source_ref),
    FOREIGN KEY (show_date, show_number) REFERENCES events (show_date, show_number)
);

CREATE TABLE IF NOT EXISTS recordings (
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    recording_id TEXT NOT NULL,
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    source_ref TEXT NOT NULL,
    PRIMARY KEY (source_id, recording_id, show_date, show_number, source_ref),
    FOREIGN KEY (show_date, show_number) REFERENCES events (show_date, show_number)
);

CREATE TABLE IF NOT EXISTS conflicts (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    field TEXT NOT NULL,
    value_a TEXT NOT NULL,
    source_a TEXT NOT NULL,
    value_b TEXT NOT NULL,
    source_b TEXT NOT NULL,
    PRIMARY KEY (show_date, show_number, field, value_a, source_a, value_b, source_b)
);
"""

TABLES = ("sources", "events", "facts", "recordings", "conflicts")


class DatasetError(ValueError):
    """Raised when an input dataset is malformed. Nothing is loaded."""


@dataclass(frozen=True)
class LoadResult:
    sources: int
    events: int
    facts: int
    recordings: int
    conflicts: int


def connect(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def _require(record: dict[str, Any], keys: tuple[str, ...], kind: str) -> None:
    missing = [k for k in keys if k not in record]
    if missing:
        raise DatasetError(f"{kind} is missing {', '.join(missing)}: {record!r}")


def _event_key(record: dict[str, Any], kind: str) -> tuple[str, int]:
    show_date = record["show_date"]
    show_number = record["show_number"]
    try:
        date.fromisoformat(show_date)
    except (TypeError, ValueError) as exc:
        raise DatasetError(f"{kind} has an invalid show_date: {record!r}") from exc
    if isinstance(show_number, bool) or not isinstance(show_number, int) or show_number < 1:
        raise DatasetError(f"{kind} has an invalid show_number: {record!r}")
    return show_date, show_number


def _text(record: dict[str, Any], key: str, kind: str) -> str:
    value = record[key]
    if not isinstance(value, str) or not value:
        raise DatasetError(f"{kind} has an invalid {key}: {record!r}")
    return value


def load_dataset(conn: sqlite3.Connection, data: dict[str, Any]) -> LoadResult:
    """Load a dataset in one transaction. Returns table row counts afterwards."""
    sources = data.get("sources", [])
    facts = data.get("facts", [])
    recordings = data.get("recordings", [])

    # Validate everything first so a bad record loads nothing.
    for s in sources:
        _require(s, ("source_id", "name"), "source")
        _text(s, "source_id", "source")
        _text(s, "name", "source")
    events: set[tuple[str, int]] = set()
    for f in facts:
        _require(
            f, ("show_date", "show_number", "field", "value", "source_id", "source_ref"), "fact"
        )
        events.add(_event_key(f, "fact"))
        for key in ("field", "value", "source_id", "source_ref"):
            _text(f, key, "fact")
    for r in recordings:
        _require(
            r, ("source_id", "recording_id", "show_date", "show_number", "source_ref"), "recording"
        )
        events.add(_event_key(r, "recording"))
        for key in ("source_id", "recording_id", "source_ref"):
            _text(r, key, "recording")
    for e in data.get("events", []):
        _require(e, ("show_date", "show_number"), "event")
        events.add(_event_key(e, "event"))

    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO sources (source_id, name) VALUES (?, ?)",
            [(s["source_id"], s["name"]) for s in sources],
        )
        conn.executemany(
            "INSERT OR IGNORE INTO events (show_date, show_number) VALUES (?, ?)",
            sorted(events),
        )
        conn.executemany(
            "INSERT OR IGNORE INTO facts VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    f["show_date"],
                    f["show_number"],
                    f["field"],
                    f["value"],
                    f["source_id"],
                    f["source_ref"],
                )
                for f in facts
            ],
        )
        conn.executemany(
            "INSERT OR IGNORE INTO recordings VALUES (?, ?, ?, ?, ?)",
            [
                (
                    r["source_id"],
                    r["recording_id"],
                    r["show_date"],
                    r["show_number"],
                    r["source_ref"],
                )
                for r in recordings
            ],
        )
        rebuild_conflicts(conn)
    return counts(conn)


def rebuild_conflicts(conn: sqlite3.Connection) -> None:
    """Derive conflicts from facts: two distinct values for one event and field."""
    conn.execute("DELETE FROM conflicts")
    conn.execute(
        """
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
        """
    )


def counts(conn: sqlite3.Connection) -> LoadResult:
    values = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}
    return LoadResult(**values)
