"""Coverage: the catalogue against published totals (W-0027).

One setlist per event is counted, picked by `chosen_setlists` (src/precedence.py), so
two sources describing one show are not counted twice. The published totals come from
`config/coverage_reference.yaml` and are only compared, never loaded.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from src.config import ConfigError
from src.precedence import chosen_setlists

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config" / "coverage_reference.yaml"


@dataclass(frozen=True)
class Reference:
    shows: int
    songs: int
    shows_source: str = ""
    songs_source: str = ""


def load_reference(path: Path = DEFAULT_PATH) -> Reference:
    raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    try:
        shows, songs = raw["shows"], raw["songs"]
        return Reference(
            int(shows["value"]), int(songs["value"]), str(shows["source"]), str(songs["source"])
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ConfigError(f"{path}: needs shows and songs, each with value and source") from exc


def coverage(conn: sqlite3.Connection, ref: Reference, preference: list[str]) -> dict[str, Any]:
    chosen = chosen_setlists(conn, preference)
    entries = 0
    for date, number, source, version, songs in conn.execute(
        "SELECT show_date, show_number, source_id, content_hash, COUNT(*) FROM performances"
        " GROUP BY show_date, show_number, source_id, content_hash"
    ):
        if chosen.get((date, number)) == (source, version):
            entries += songs
    events = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    return {
        "events": events,
        "events_with_setlist": len(chosen),
        "events_without_setlist": events - len(chosen),
        "setlist_entries": entries,
        "published_shows": ref.shows,
        "published_entries": ref.songs,
        "shows_vs_published": round(events / ref.shows, 3),
        "entries_vs_published": round(entries / ref.songs, 3),
    }
