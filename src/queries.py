"""Per-decade song statistics over the loaded setlists (W-0027).

This is the end-to-end smoke of the stop conditions, not a verdict on the numbers.
Until song identity exists (W-0032) a song is its normalised name, so spelling
variants split a song (a resolved song is keyed `#<id>`). One setlist per event is used: the first source in
`preference` that has one (the `setlist` rule in config/precedence.yaml, ADR-0020).
"""

from __future__ import annotations

import re
import sqlite3
from collections import Counter, defaultdict
from itertools import combinations
from typing import Any

from src.precedence import load_precedence

NON_WORD = re.compile(r"[^a-z0-9]+")


def song_key(name: str) -> str:
    return NON_WORD.sub(" ", name.lower()).strip()


def _shows_by_decade(
    conn: sqlite3.Connection, preference: tuple[str, ...]
) -> tuple[dict[str, list[set[str]]], dict[str, Counter[frozenset[str]]]]:
    """Per decade: one song set per event, and the pairs that ever segue into each other."""
    rows = conn.execute(
        "SELECT show_date, show_number, source_id, content_hash, position, song_raw, song_id, segue "
        "FROM performances ORDER BY show_date, show_number, source_id, content_hash, position"
    ).fetchall()
    # One version per event: the best-ranked source, and within it the highest content
    # hash, an arbitrary but repeatable pick until W-0022 records which version is current.
    chosen: dict[tuple[str, int], tuple[str, str]] = {}
    for date, number, source, version, *_ in rows:
        if source not in preference:
            continue
        current = chosen.get((date, number))
        better = current is None or preference.index(source) < preference.index(current[0])
        newer = current is not None and source == current[0] and version > current[1]
        if better or newer:
            chosen[(date, number)] = (source, version)
    songs: dict[tuple[str, int], list[tuple[str, bool]]] = defaultdict(list)
    for date, number, source, version, _pos, raw, song_id, segue in rows:
        if chosen.get((date, number)) == (source, version):
            key = f"#{song_id}" if song_id else song_key(raw)
            songs[(date, number)].append((key, bool(segue)))
    shows: dict[str, list[set[str]]] = defaultdict(list)
    linked: dict[str, Counter[frozenset[str]]] = defaultdict(Counter)
    for (date, _number), ordered in sorted(songs.items()):
        decade = f"{date[:3]}0s"
        shows[decade].append({s for s, _ in ordered})
        for (a, segues), (b, _) in zip(ordered, ordered[1:], strict=False):
            if segues and a != b:
                linked[decade][frozenset((a, b))] += 1
    return shows, linked


def per_decade(
    conn: sqlite3.Connection,
    preference: tuple[str, ...] | None = None,
    top: int = 5,
    min_support: int = 2,
    min_shows: int = 20,
    segue_share: float = 0.5,
) -> dict[str, Any]:
    """Most and least played songs, and affinity and anti-affinity pairs, per decade.

    Affinity is the lift of a pair: shows with both, divided by the number expected if
    the songs were independent. A pair is left out when it segues (one leads
    into the other) in at least `segue_share` of the shows that have both. Both songs need `min_support` shows.
    A decade with fewer than `min_shows` events reports no pairs: `insufficient_data` is true.
    """
    if preference is None:
        preference = tuple(load_precedence().fields.get("setlist", []))
    shows, linked = _shows_by_decade(conn, preference)
    result: dict[str, Any] = {}
    for decade in sorted(shows):
        sets = shows[decade]
        total = len(sets)
        played = Counter(song for s in sets for song in s)
        ranked = sorted(played.items(), key=lambda kv: (-kv[1], kv[0]))
        together: Counter[frozenset[str]] = Counter()
        for s in sets:
            eligible = sorted(song for song in s if played[song] >= min_support)
            together.update(frozenset(pair) for pair in combinations(eligible, 2))
        eligible_songs = sorted(song for song, n in played.items() if n >= min_support)
        pairs: list[dict[str, Any]] = []
        for a, b in combinations(eligible_songs, 2):
            pair = frozenset((a, b))
            both = together[pair]
            if both and linked[decade][pair] / both >= segue_share:
                continue
            lift = both * total / (played[a] * played[b])
            pairs.append({"songs": [a, b], "shows_together": both, "lift": round(lift, 3)})
        pairs.sort(key=lambda p: (p["lift"], p["songs"]))
        thin = total < min_shows
        result[decade] = {
            "shows": total,
            "insufficient_data": thin,
            "most_played": [{"song": s, "shows": n} for s, n in ranked[:top]],
            "least_played": [
                {"song": s, "shows": n}
                for s, n in sorted(played.items(), key=lambda kv: (kv[1], kv[0]))[:top]
            ],
            "affinity": [] if thin else sorted(pairs, key=lambda p: (-p["lift"], p["songs"]))[:top],
            "anti_affinity": [] if thin else pairs[:top],
        }
    return result
