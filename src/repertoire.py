"""The repertoire over time: per song, how many shows of each year played it (W-0061).

Counts appearances (a song played twice in one show counts once). Non-song segments are
left out. The longest gap is the most shows with a setlist between two plays of the song.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from src.showbook import Show


@dataclass(frozen=True)
class Gap:
    shows: int
    before: str
    after: str


@dataclass(frozen=True)
class SongLife:
    song: str
    name: str
    first: str
    last: str
    shows: int
    per_year: dict[int, int]
    longest_gap: Gap | None


def song_lives(shows: Sequence[Show], non_song: frozenset[str]) -> list[SongLife]:
    """One entry per matched song, ordered by first play then name."""
    ordered = sorted(shows, key=lambda s: (s.date, s.number))
    seen_at: dict[str, list[int]] = {}
    names: dict[str, str] = {}
    for i, show in enumerate(ordered):
        for play in show.plays:
            if not play.song or play.song in non_song:
                continue
            names.setdefault(play.song, play.name)
            at = seen_at.setdefault(play.song, [])
            if not at or at[-1] != i:
                at.append(i)
    lives = []
    for song, at in seen_at.items():
        per_year: dict[int, int] = {}
        for i in at:
            year = int(ordered[i].date[:4])
            per_year[year] = per_year.get(year, 0) + 1
        gaps = [(b - a - 1, a, b) for a, b in zip(at, at[1:], strict=False)]
        widest = max(gaps, key=lambda g: (g[0], -g[1]), default=None)
        lives.append(
            SongLife(
                song,
                names[song],
                ordered[at[0]].date,
                ordered[at[-1]].date,
                len(at),
                per_year,
                Gap(widest[0], ordered[widest[1]].date, ordered[widest[2]].date)
                if widest
                else None,
            )
        )
    return sorted(lives, key=lambda life: (life.first, life.name))
