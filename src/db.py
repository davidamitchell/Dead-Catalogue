"""SQLite schema and loading.

Load rule (ADR-0009): facts are append-only. A fact is identified by event,
field, source, value and source reference, so `INSERT OR IGNORE` only skips an
exact duplicate and never discards a different value. The conflicts table is
derived from the facts after each load, which makes the result independent of
the order in which sources are loaded.

Schema v2 (W-0020, ADR-0012) adds acts, songs with aliases, per-source setlist
versions with their performances, a run table, and unattached records.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from src.config import CATALOGUE
from src.connector import SongIdentity
from src.songs import resolve_songs

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    source_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL CHECK (show_number >= 1),
    act_id TEXT NOT NULL DEFAULT 'grateful_dead',
    event_id TEXT,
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

CREATE TABLE IF NOT EXISTS recording_facts (
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    recording_id TEXT NOT NULL,
    field TEXT NOT NULL,
    value TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    PRIMARY KEY (source_id, recording_id, field, value, source_ref)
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

CREATE TABLE IF NOT EXISTS acts (
    act_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS songs (
    song_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS song_aliases (
    alias TEXT NOT NULL,
    source_id TEXT NOT NULL,
    song_id TEXT NOT NULL REFERENCES songs (song_id),
    PRIMARY KEY (alias, source_id)
);

CREATE TABLE IF NOT EXISTS setlist_versions (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    source_ref TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    PRIMARY KEY (show_date, show_number, source_id, source_ref, content_hash),
    FOREIGN KEY (show_date, show_number) REFERENCES events (show_date, show_number)
);

CREATE TABLE IF NOT EXISTS performances (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    source_id TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 1),
    set_label TEXT NOT NULL,
    song_raw TEXT NOT NULL,
    song_id TEXT REFERENCES songs (song_id),
    source_song_ref TEXT NOT NULL,
    segue INTEGER NOT NULL CHECK (segue IN (0, 1)),
    PRIMARY KEY (show_date, show_number, source_id, source_ref, content_hash, position),
    FOREIGN KEY (show_date, show_number, source_id, source_ref, content_hash)
        REFERENCES setlist_versions (show_date, show_number, source_id, source_ref, content_hash)
);

CREATE TABLE IF NOT EXISTS event_lookup (
    source_id TEXT NOT NULL,
    source_reference TEXT NOT NULL,
    event_id TEXT NOT NULL REFERENCES events (event_id),
    match_rule TEXT NOT NULL,
    evidence TEXT NOT NULL,
    PRIMARY KEY (source_id, source_reference)
);

CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT NOT NULL,
    status TEXT NOT NULL,
    note TEXT NOT NULL,
    PRIMARY KEY (run_id, started_at, finished_at, status, note)
);

CREATE TABLE IF NOT EXISTS unattached (
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    source_ref TEXT NOT NULL,
    show_date TEXT NOT NULL,
    reason TEXT NOT NULL,
    PRIMARY KEY (source_id, source_ref, show_date, reason)
);
"""

SCHEMA_VERSION = 3
DEFAULT_ACT = "grateful_dead"

# Event fields that have one true value, so two values are a conflict. Other
# fields (personnel, tags) are sets and never conflict. This list moves to the
# YAML configuration with the precedence rules (W-0021).
SINGLE_VALUED_FIELDS = ("venue", "city", "location", "show_label")

TABLES = (
    "sources",
    "acts",
    "events",
    "event_lookup",
    "facts",
    "recordings",
    "recording_facts",
    "conflicts",
    "songs",
    "song_aliases",
    "setlist_versions",
    "performances",
    "runs",
    "unattached",
)


class DatasetError(ValueError):
    """Raised when an input dataset is malformed. Nothing is loaded."""


@dataclass(frozen=True)
class LoadResult:
    sources: int
    events: int
    facts: int
    recordings: int
    conflicts: int
    recording_facts: int = 0
    acts: int = 0
    songs: int = 0
    song_aliases: int = 0
    setlist_versions: int = 0
    performances: int = 0
    runs: int = 0
    unattached: int = 0
    event_lookup: int = 0


def connect(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    _migrate(conn)
    return conn


def _migrate(conn: sqlite3.Connection) -> None:
    """Bring a schema v1 database up to date without touching its rows."""
    columns = {row[1] for row in conn.execute("PRAGMA table_info(events)")}
    if "act_id" not in columns:
        conn.execute(f"ALTER TABLE events ADD COLUMN act_id TEXT NOT NULL DEFAULT '{DEFAULT_ACT}'")
    if "event_id" not in columns:
        conn.execute("ALTER TABLE events ADD COLUMN event_id TEXT")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS events_event_id ON events (event_id)")
    assign_event_ids(conn)
    conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


def assign_event_ids(conn: sqlite3.Connection) -> None:
    """Give every event without one a random UUID. An id is never changed (ADR-0017)."""
    rows = conn.execute(
        "SELECT show_date, show_number FROM events WHERE event_id IS NULL ORDER BY 1, 2"
    ).fetchall()
    for show_date, show_number in rows:
        conn.execute(
            "UPDATE events SET event_id = ? WHERE show_date = ? AND show_number = ?",
            (str(uuid.uuid4()), show_date, show_number),
        )


def record_lookup(conn: sqlite3.Connection) -> None:
    """Add a lookup row for each source reference not yet seen. Existing rows are kept."""
    conn.execute(
        """
        INSERT OR IGNORE INTO event_lookup
        SELECT s.source_id, s.source_ref, e.event_id, s.rule, ''
        FROM (
            SELECT source_id, source_ref, show_date, show_number, 'own_event' AS rule FROM facts
            UNION
            SELECT source_id, source_ref, show_date, show_number, 'own_event' FROM setlist_versions
            UNION
            SELECT source_id, source_ref, show_date, show_number, 'date_match' FROM recordings
        ) s
        JOIN events e USING (show_date, show_number)
        ORDER BY s.source_id, s.source_ref, s.rule
        """
    )


def setlist_hash(songs: list[dict[str, Any]]) -> str:
    """Identity of one source's ordered setlist, so A, B, A again stays distinct."""
    canonical = json.dumps(songs, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def _check_setlist(setlist: dict[str, Any]) -> list[dict[str, Any]]:
    _require(setlist, ("show_date", "show_number", "source_id", "source_ref", "songs"), "setlist")
    _event_key(setlist, "setlist")
    for key in ("source_id", "source_ref"):
        _text(setlist, key, "setlist")
    songs = setlist["songs"]
    if not isinstance(songs, list) or not songs:
        raise DatasetError(f"setlist has no songs: {setlist!r}")
    clean = []
    for song in songs:
        _require(song, ("set", "position", "song"), "setlist song")
        _text(song, "set", "setlist song")
        _text(song, "song", "setlist song")
        position = song["position"]
        if isinstance(position, bool) or not isinstance(position, int) or position < 1:
            raise DatasetError(f"setlist song has an invalid position: {song!r}")
        segue = song.get("segue", False)
        if not isinstance(segue, bool):
            raise DatasetError(f"setlist song has an invalid segue: {song!r}")
        ref = song.get("source_song_ref", "")
        if not isinstance(ref, str):
            raise DatasetError(f"setlist song has an invalid source_song_ref: {song!r}")
        clean.append(
            {
                "set": song["set"],
                "position": position,
                "song": song["song"],
                "segue": segue,
                "source_song_ref": ref,
            }
        )
    if len({c["position"] for c in clean}) != len(clean):
        raise DatasetError(f"setlist repeats a position: {setlist!r}")
    return sorted(clean, key=lambda c: c["position"])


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


def load_dataset(
    conn: sqlite3.Connection, data: dict[str, Any], identity: SongIdentity
) -> LoadResult:
    """Load a dataset in one transaction. Returns table row counts afterwards.

    `identity` says which canonical song a source's own song reference means; the caller
    supplies it, so the store reads no configuration.
    """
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
    acts_by_event: dict[tuple[str, int], str] = {}
    for rf in data.get("recording_facts", []):
        _require(
            rf, ("source_id", "recording_id", "field", "value", "source_ref"), "recording fact"
        )
        for key in ("source_id", "recording_id", "field", "value", "source_ref"):
            _text(rf, key, "recording fact")
    for e in data.get("events", []):
        _require(e, ("show_date", "show_number"), "event")
        ekey = _event_key(e, "event")
        events.add(ekey)
        if "act_id" in e:
            act = _text(e, "act_id", "event")
            if acts_by_event.setdefault(ekey, act) != act:
                raise DatasetError(f"event has two acts: {e!r}")
    setlists = data.get("setlists", [])
    checked = [(sl, _check_setlist(sl)) for sl in setlists]
    for sl, _ in checked:
        events.add(_event_key(sl, "setlist"))
    for a in data.get("acts", []):
        _require(a, ("act_id", "name"), "act")
        _text(a, "act_id", "act")
        _text(a, "name", "act")
    for sg in data.get("songs", []):
        _require(sg, ("song_id", "name"), "song")
        _text(sg, "song_id", "song")
        _text(sg, "name", "song")
    for r in data.get("runs", []):
        _require(r, ("run_id", "started_at", "finished_at", "status", "note"), "run")
        for key in ("run_id", "started_at", "finished_at", "status"):
            _text(r, key, "run")
        if not isinstance(r["note"], str):
            raise DatasetError(f"run has an invalid note: {r!r}")
    for u in data.get("unattached", []):
        _require(u, ("source_id", "source_ref", "show_date", "reason"), "unattached record")
        for key in ("source_id", "source_ref", "show_date", "reason"):
            _text(u, key, "unattached record")

    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO sources (source_id, name) VALUES (?, ?)",
            [(s["source_id"], s["name"]) for s in sources],
        )
        _load_events(conn, events, acts_by_event)
        _load_reference(conn, data)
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
        conn.executemany(
            "INSERT OR IGNORE INTO recording_facts VALUES (?, ?, ?, ?, ?)",
            [
                (r["source_id"], r["recording_id"], r["field"], r["value"], r["source_ref"])
                for r in data.get("recording_facts", [])
            ],
        )
        _load_setlists(conn, checked)
        conn.executemany(
            "INSERT OR IGNORE INTO runs VALUES (?, ?, ?, ?, ?)",
            [
                (r["run_id"], r["started_at"], r["finished_at"], r["status"], r["note"])
                for r in data.get("runs", [])
            ],
        )
        conn.executemany(
            "INSERT OR IGNORE INTO unattached VALUES (?, ?, ?, ?)",
            [
                (u["source_id"], u["source_ref"], u["show_date"], u["reason"])
                for u in data.get("unattached", [])
            ],
        )
        record_lookup(conn)
        rebuild_conflicts(conn)
        resolve_songs(conn, identity)
    return counts(conn)


def _load_events(
    conn: sqlite3.Connection, events: set[tuple[str, int]], acts: dict[tuple[str, int], str]
) -> None:
    """Insert events. An event's act may be set once; a different act is an error."""
    for show_date, show_number in sorted(events):
        row = conn.execute(
            "SELECT act_id FROM events WHERE show_date = ? AND show_number = ?",
            (show_date, show_number),
        ).fetchone()
        wanted = acts.get((show_date, show_number))
        if row is None:
            conn.execute(
                "INSERT INTO events (show_date, show_number, act_id, event_id) VALUES (?, ?, ?, ?)",
                (show_date, show_number, wanted or DEFAULT_ACT, str(uuid.uuid4())),
            )
        elif wanted is not None and wanted != row[0]:
            raise DatasetError(
                f"event {show_date} #{show_number} is already act {row[0]!r}, not {wanted!r}"
            )


def _load_reference(conn: sqlite3.Connection, data: dict[str, Any]) -> None:
    conn.executemany(
        "INSERT OR IGNORE INTO acts VALUES (?, ?)",
        [(a["act_id"], a["name"]) for a in data.get("acts", [])],
    )
    for sg in data.get("songs", []):
        existing = conn.execute(
            "SELECT name FROM songs WHERE song_id = ?", (sg["song_id"],)
        ).fetchone()
        if existing is not None and existing[0] != sg["name"]:
            raise DatasetError(f"song {sg['song_id']!r} already has the name {existing[0]!r}")
        conn.execute("INSERT OR IGNORE INTO songs VALUES (?, ?)", (sg["song_id"], sg["name"]))
        for alias in sg.get("aliases", []):
            owner = conn.execute(
                "SELECT song_id FROM song_aliases WHERE alias = ? AND source_id = ?",
                (alias, CATALOGUE),
            ).fetchone()
            if owner is not None and owner[0] != sg["song_id"]:
                raise DatasetError(f"alias {alias!r} already belongs to {owner[0]!r}")
            conn.execute(
                "INSERT OR IGNORE INTO song_aliases VALUES (?, ?, ?)",
                (alias, CATALOGUE, sg["song_id"]),
            )


def _load_setlists(
    conn: sqlite3.Connection, checked: list[tuple[dict[str, Any], list[dict[str, Any]]]]
) -> None:
    for sl, songs in checked:
        digest = setlist_hash(songs)
        key = (sl["show_date"], sl["show_number"], sl["source_id"], sl["source_ref"], digest)
        conn.execute("INSERT OR IGNORE INTO setlist_versions VALUES (?, ?, ?, ?, ?)", key)
        conn.executemany(
            "INSERT OR IGNORE INTO performances "
            "(show_date, show_number, source_id, source_ref, content_hash, position,"
            " set_label, song_raw, song_id, source_song_ref, segue)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?)",
            [
                (*key, c["position"], c["set"], c["song"], c["source_song_ref"], int(c["segue"]))
                for c in songs
            ],
        )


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


def counts(conn: sqlite3.Connection) -> LoadResult:
    values = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}
    return LoadResult(**values)
