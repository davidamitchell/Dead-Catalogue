"""Groups of shows with a home page: months, and the kinds after them (W-0145).

A `Kind` is one sort of thing (months) and its `Group`s are its members (January). Each group is
a set of shows; everything a group's page says is worked out from those shows.
"""

from __future__ import annotations

import calendar
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from src.catalogue import Catalogue
from src.showbook import Show


@dataclass(frozen=True)
class Group:
    address: str
    name: str
    shows: list[Show]


@dataclass(frozen=True)
class Kind:
    folder: str
    title: str
    """The landing page's name, also the heading when another page lists these groups."""
    groups: list[Group]


@dataclass(frozen=True)
class SongFigure:
    song: str
    shows: int
    expected: float
    """The shows the same years would give: each year's share of shows with the song, times the
    group's shows that year."""


def months(every: Sequence[Show]) -> Kind:
    names = calendar.month_name
    return Kind(
        "months",
        "Months",
        [
            Group(names[m].lower(), names[m], [s for s in every if s.month == m])
            for m in range(1, 13)
        ],
    )


def song_figures(book: Catalogue, group: Sequence[Show]) -> list[SongFigure]:
    """Every song played in the years of the group's shows, with how many of them played it and
    how many the same years would lead one to expect, so that a group is not credited with the
    songs of the years it happens to fall in."""
    mine = Counter(s.year for s in group if s.plays)
    here = Counter(song for s in group for song in book.songs_at(s))
    all_shows = book.setlists_per_year
    return [
        SongFigure(
            song,
            here[song],
            sum(n * life.per_year.get(y, 0) / all_shows[y] for y, n in mine.items()),
        )
        for song, life in book.lives.items()
        if any(y in life.per_year for y in mine)
    ]
