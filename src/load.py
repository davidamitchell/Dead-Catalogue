"""Writing a checked dataset into the store.

Load rule (ADR-0009): facts are append-only. A fact is identified by event,
field, source, value and source reference, so `INSERT OR IGNORE` only skips an
exact duplicate and never discards a different value. Derived tables are rebuilt
after each load (src/derive.py), which makes the result independent of the order in
which sources are loaded.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from typing import Any

from src.config import CATALOGUE
from src.connector import SongIdentity
from src.derive import derive
from src.schema import DEFAULT_ACT, TABLES
from src.validate import DatasetError, check_dataset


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


def setlist_hash(songs: list[dict[str, Any]]) -> str:
    """Identity of one source's ordered setlist, so A, B, A again stays distinct."""
    canonical = json.dumps(songs, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def load_dataset(
    conn: sqlite3.Connection, data: dict[str, Any], identity: SongIdentity
) -> LoadResult:
    """Load a dataset in one transaction. Returns table row counts afterwards.

    `identity` says which canonical song a source's own song reference means; the caller
    supplies it, so the store reads no configuration.
    """
    checked = check_dataset(data)
    sources = data.get("sources", [])
    facts = data.get("facts", [])
    recordings = data.get("recordings", [])

    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO sources (source_id, name) VALUES (?, ?)",
            [(s["source_id"], s["name"]) for s in sources],
        )
        _load_events(conn, checked.events, checked.acts_by_event)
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
        _load_setlists(conn, checked.setlists)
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
        derive(conn, identity)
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
                "INSERT INTO events (show_date, show_number, act_id) VALUES (?, ?, ?)",
                (show_date, show_number, wanted or DEFAULT_ACT),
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


def counts(conn: sqlite3.Connection) -> LoadResult:
    values = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}
    return LoadResult(**values)
