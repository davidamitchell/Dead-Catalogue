"""The repertoire over time: per song, how many shows of each year played it (W-0061).

Counts appearances (a song played twice in one show counts once). Non-song segments are
left out. The longest gap is the most shows with a setlist between two plays of the song.

A rarely played song has long gaps by chance. `chance` is the null model for the longest
gap: the probability that, if the song's plays fell at random among the shows from its
debut to the end of the data, some gap would be at least this long. It uses the union
bound (gaps times the chance of one gap that long), capped at 1.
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
    chance: float


@dataclass(frozen=True)
class SongLife:
    song: str
    name: str
    first: str
    last: str
    shows: int
    per_year: dict[int, int]
    longest_gap: Gap | None
    gaps: tuple[int, ...] = ()
    """Shows with a setlist between each pair of consecutive plays."""


def _gap_chance(gap: int, plays: int, span: int) -> float:
    """Union bound on P(some gap >= `gap`) for `plays` random plays among `span` shows."""
    one = (1 - gap / span) ** (plays - 1)
    return min(1.0, (plays - 1) * one)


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
        span = len(ordered) - at[0]
        lives.append(
            SongLife(
                song,
                names[song],
                ordered[at[0]].date,
                ordered[at[-1]].date,
                len(at),
                per_year,
                Gap(
                    widest[0],
                    ordered[widest[1]].date,
                    ordered[widest[2]].date,
                    _gap_chance(widest[0], len(at), span),
                )
                if widest
                else None,
                tuple(g[0] for g in gaps),
            )
        )
    return sorted(lives, key=lambda life: (life.first, life.name))


BUST_OUT_GAP = 100
"""W-0061: a bust-out is a play after at least this many shows with a setlist that lack the song."""


def bust_outs(
    shows: Sequence[Show], non_song: frozenset[str], min_gap: int = BUST_OUT_GAP
) -> dict[str, tuple[str, ...]]:
    """Dates of each song's bust-outs: plays after at least `min_gap` shows without it. A debut
    is never one. Songs with none are left out."""
    ordered = sorted(shows, key=lambda s: (s.date, s.number))
    last: dict[str, int] = {}
    found: dict[str, list[str]] = {}
    for i, show in enumerate(ordered):
        for song in {p.song for p in show.plays if p.song and p.song not in non_song}:
            if song in last and i - last[song] - 1 >= min_gap:
                found.setdefault(song, []).append(show.date)
            last[song] = i
    return {song: tuple(dates) for song, dates in found.items()}
