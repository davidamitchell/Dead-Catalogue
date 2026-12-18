"""Setlist variants (ADR-0028): the distinct material setlists of each show.

Every source's setlist version stays stored as that source's claim (`setlist_versions`,
`performances`). A variant is derived from them: the show's songs in order, and nothing else.
Set labels and segues are not material, so versions that differ only there share a variant.
A song is its resolved song id; a name that did not resolve is kept as its normalised form
(src/songs.py) behind `UNRESOLVED`, a mark no song id may start with.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import defaultdict

from src.songs import normalise

UNRESOLVED = "?"

Version = tuple[str, int, str, str, str]  # show_date, show_number, source_id, source_ref, hash


def variant_id(show_date: str, show_number: int, songs: list[str]) -> str:
    """Identity of one show's ordered songs; the show is part of it, so equal setlists of two
    shows are two variants."""
    canonical = json.dumps([show_date, show_number, songs], separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def rebuild_variants(conn: sqlite3.Connection) -> None:
    """Rebuild the variant tables from the stored setlists. Run after song resolution."""
    marked = conn.execute(
        "SELECT song_id FROM songs WHERE substr(song_id, 1, 1) = ? ORDER BY song_id LIMIT 1",
        (UNRESOLVED,),
    ).fetchone()
    if marked is not None:
        raise ValueError(f"song id {marked[0]!r} starts with the unresolved mark {UNRESOLVED!r}")
    songs: dict[Version, list[str]] = defaultdict(list)
    for show_date, number, source, ref, digest in conn.execute(
        "SELECT show_date, show_number, source_id, source_ref, content_hash FROM setlist_versions"
    ):
        songs[(show_date, number, source, ref, digest)] = []
    for show_date, number, source, ref, digest, raw, song_id in conn.execute(
        "SELECT show_date, show_number, source_id, source_ref, content_hash, song_raw, song_id"
        " FROM performances ORDER BY show_date, show_number, source_id, source_ref,"
        " content_hash, position"
    ):
        song = song_id or UNRESOLVED + normalise(raw)
        songs[(show_date, number, source, ref, digest)].append(song)
    for table in ("variant_sources", "variant_songs", "setlist_variants"):
        conn.execute(f"DELETE FROM {table}")
    variants: dict[str, tuple[str, int, list[str]]] = {}
    for (show_date, number, source, ref, digest), ordered in sorted(songs.items()):
        vid = variant_id(show_date, number, ordered)
        variants[vid] = (show_date, number, ordered)
        conn.execute("INSERT INTO variant_sources VALUES (?, ?, ?, ?)", (vid, source, ref, digest))
    for vid, (show_date, number, ordered) in sorted(variants.items()):
        conn.execute("INSERT INTO setlist_variants VALUES (?, ?, ?)", (show_date, number, vid))
        conn.executemany(
            "INSERT INTO variant_songs VALUES (?, ?, ?)",
            [(vid, position, song) for position, song in enumerate(ordered, start=1)],
        )
