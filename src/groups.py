"""Groups of shows with a home page: months (W-0145), seasons (W-0146), states and
provinces (W-0144), people (W-0143).

A `Kind` is one sort of thing (months) and its `Group`s are its members (January). Each group is
a set of shows; everything a group's page says is worked out from those shows.
"""

from __future__ import annotations

import calendar
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from src.catalogue import Catalogue
from src.pages import slug
from src.places import show_states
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


SEASONS = (
    ("Winter", (12, 1, 2)),
    ("Spring", (3, 4, 5)),
    ("Summer", (6, 7, 8)),
    ("Autumn", (9, 10, 11)),
)
"""Whole months, so a season's page adds up to its months'. Northern: the band never played
south of the equator."""


def seasons(every: Sequence[Show]) -> Kind:
    return Kind(
        "seasons",
        "Seasons",
        [Group(n.lower(), n, [s for s in every if s.month in ms]) for n, ms in SEASONS],
    )


def states(every: Sequence[Show], names: Mapping[str, str]) -> Kind:
    """States and provinces by name, then the shows with none recorded, so the kind holds every
    show."""
    code_of = show_states(every, names)
    found: dict[str, list[Show]] = {}
    for show in every:
        found.setdefault(names[code_of[show.key]] if show.key in code_of else "", []).append(show)
    unrecorded = found.pop("", [])
    groups = [Group(slug(name), name, shows) for name, shows in sorted(found.items())]
    if unrecorded:
        groups.append(Group("not-recorded", "No state or province recorded", unrecorded))
    return Kind("states", "States and provinces", groups)


def people(every: Sequence[Show]) -> Kind:
    """Musicians named in the personnel facts, by first show then name."""
    found: dict[str, list[Show]] = {}
    for show in every:
        for name in sorted(show.musicians):
            found.setdefault(name, []).append(show)
    return Kind("people", "People", [Group(slug(n), n, shows) for n, shows in found.items()])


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
