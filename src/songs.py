"""Song identity (W-0032): resolve every performance to one canonical song, by rule only.

A source that names songs by a reference of its own says which canonical song a reference
means (`SongIdentity`, src/connector.py); the core never reads the reference. Any other
spelling resolves when a curated alias names it, or when its normalised name equals the
normalised name of exactly one song. Names that match nothing, or more than one song, stay
unresolved (`song_id` NULL) and are reported; similarity is never used to merge (ADR-0003).
"""

from __future__ import annotations

import re
import sqlite3
from collections import defaultdict

from src.config import CATALOGUE
from src.connector import SongIdentity
from src.registry import configured_song_identity

NON_WORD = re.compile(r"[^a-z0-9]+")


def normalise(name: str) -> str:
    text = NON_WORD.sub(" ", name.lower().replace("'", "")).strip()
    return text[4:] if text.startswith("the ") else text


def resolve_songs(conn: sqlite3.Connection, identity: SongIdentity | None = None) -> None:
    """Rebuild derived songs, aliases and `performances.song_id` from the stored rows."""
    identity = identity or configured_song_identity()
    claimed: dict[tuple[str, str], str] = {}
    for source, ref, name in conn.execute(
        "SELECT source_id, source_song_ref, MIN(song_raw) FROM performances"
        " WHERE source_song_ref != '' GROUP BY source_id, source_song_ref"
        " ORDER BY source_id, source_song_ref"
    ).fetchall():
        claim = identity(source, ref)
        if claim is not None:
            claimed[(source, ref)] = claim
            conn.execute("INSERT OR IGNORE INTO songs VALUES (?, ?)", (claim, name))
    conn.execute("DELETE FROM song_aliases WHERE source_id != ?", (CATALOGUE,))
    by_name: dict[str, set[str]] = defaultdict(set)
    for known_id, name in conn.execute("SELECT song_id, name FROM songs"):
        by_name[normalise(name)].add(known_id)
    curated = dict(
        conn.execute("SELECT alias, song_id FROM song_aliases WHERE source_id = ?", (CATALOGUE,))
    )
    spellings = conn.execute(
        "SELECT DISTINCT source_id, song_raw, source_song_ref FROM performances"
        " ORDER BY source_id, song_raw, source_song_ref"
    ).fetchall()
    for source, raw, ref in spellings:
        song_id: str | None
        claim = claimed.get((source, ref))
        candidates = by_name.get(normalise(raw), set())
        if claim is not None:
            song_id = claim
        elif raw in curated:
            song_id = curated[raw]
        elif len(candidates) == 1:
            song_id = next(iter(candidates))
        else:
            song_id = None
        if song_id is not None and claim is None and raw not in curated:
            conn.execute(
                "INSERT OR IGNORE INTO song_aliases VALUES (?, ?, ?)", (raw, source, song_id)
            )
        conn.execute(
            "UPDATE performances SET song_id = ?"
            " WHERE source_id = ? AND song_raw = ? AND source_song_ref = ?",
            (song_id, source, raw, ref),
        )


def unresolved(conn: sqlite3.Connection) -> list[tuple[str, str, int]]:
    """Spellings with no song, as (source, name, performances), most frequent first."""
    return conn.execute(
        "SELECT source_id, song_raw, COUNT(*) FROM performances WHERE song_id IS NULL"
        " GROUP BY source_id, song_raw ORDER BY COUNT(*) DESC, source_id, song_raw"
    ).fetchall()
