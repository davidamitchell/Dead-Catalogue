"""The resolved shows: one setlist and one venue per show, as the site reads them (W-0059).

Which setlist and which venue a show gets is decided by the precedence rules (ADR-0020);
this module only reads that choice into plain values for the exploration views.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from src.precedence import Precedence, chosen_setlists, resolve


@dataclass(frozen=True)
class Play:
    """One row of a show's setlist. `song` is the canonical song id, or "" when unmatched."""

    song: str
    name: str
    set_label: str
    segue: bool
    seconds: float | None = None
    """The performance's duration from a recording's track (ADR-0031), when one was matched."""
    track_segue: bool = False
    """The timing track's title ends in a segue mark, so its time runs into the next song."""


@dataclass(frozen=True)
class Show:
    date: str
    number: int
    venue: str
    location: str
    plays: tuple[Play, ...]
    musicians: frozenset[str] = frozenset()
    """Musicians named in the show's personnel facts (any source); empty when none."""
    tags: frozenset[str] = frozenset()
    """Tags from the show's facts (any source), such as official-release or fm-broadcast."""
    personnel: frozenset[str] = frozenset()
    """The personnel facts as given: a musician, then " - " and their instruments when named."""
    locations: frozenset[str] = frozenset()
    """The location as each source gives it; `location` is the one precedence chose."""

    @property
    def key(self) -> tuple[str, int]:
        return self.date, self.number

    @property
    def year(self) -> int:
        return int(self.date[:4])

    @property
    def month(self) -> int:
        return int(self.date[5:7])


def musician(personnel: str) -> str:
    """The musician a personnel fact names, without the instruments."""
    return personnel.split(" - ")[0].strip()


def resolved_shows(conn: sqlite3.Connection, rules: Precedence) -> list[Show]:
    """Every show that has a setlist, in date order, with its chosen setlist and venue."""
    return [show for show in every_show(conn, rules) if show.plays]


def every_show(conn: sqlite3.Connection, rules: Precedence) -> list[Show]:
    """Every show the catalogue holds, in date order; a show without a setlist has no plays."""
    chosen = chosen_setlists(conn, rules.fields.get("setlist", []))
    places: dict[tuple[str, int], dict[str, str]] = {}
    for row in resolve(conn, rules):
        if row.field in ("venue", "location"):
            places.setdefault((row.show_date, row.show_number), {})[row.field] = row.value
    names = dict(conn.execute("SELECT song_id, name FROM songs"))
    personnel: dict[tuple[str, int], set[str]] = {}
    tags: dict[tuple[str, int], set[str]] = {}
    locations: dict[tuple[str, int], set[str]] = {}
    into = {"personnel": personnel, "tag": tags, "location": locations}
    for date, number, field, value in conn.execute(
        "SELECT show_date, show_number, field, value FROM facts WHERE field IN ('personnel', 'tag', 'location')"
    ):
        into[field].setdefault((date, number), set()).add(value)
    plays: dict[tuple[str, int], list[Play]] = {}
    for date, number, source, version, label, raw, song_id, segue in conn.execute(
        "SELECT show_date, show_number, source_id, content_hash, set_label, song_raw, song_id,"
        " segue FROM performances ORDER BY show_date, show_number, position"
    ):
        if chosen.get((date, number)) != (source, version):
            continue
        song = song_id or ""
        plays.setdefault((date, number), []).append(
            Play(song, names.get(song, raw), label or "", bool(segue))
        )
    return [
        Show(
            date,
            number,
            places.get((date, number), {}).get("venue", ""),
            places.get((date, number), {}).get("location", ""),
            tuple(plays.get((date, number), ())),
            frozenset(musician(x) for x in personnel.get((date, number), ())),
            frozenset(tags.get((date, number), ())),
            frozenset(personnel.get((date, number), ())),
            frozenset(locations.get((date, number), ())),
        )
        for date, number in sorted(conn.execute("SELECT show_date, show_number FROM events"))
    ]
