"""Lineup changes, dated at the exact show (W-0089).

Each musician's presence is read show by show from the personnel facts. A stint is a run of
consecutive shows with that musician, where an absence of at most `max_absence` shows does
not end it (a missed show is not a lineup change). A stint shorter than `min_stint` shows is
a guest spot and is ignored. A lineup change happens at the first show of a stint (joined)
and at the first show after one ends (left); shows without personnel facts are skipped.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from math import comb

from src.showbook import Show


@dataclass(frozen=True)
class LineupChange:
    date: str
    joined: tuple[str, ...]
    left: tuple[str, ...]


@dataclass(frozen=True)
class Stint:
    musician: str
    first: str
    last: str
    shows: int


def stints(shows: Sequence[Show], max_absence: int = 5, min_stint: int = 3) -> list[Stint]:
    """Every musician's stints, ordered by first show then name."""
    ordered = [s for s in sorted(shows, key=lambda s: (s.date, s.number)) if s.musicians]
    out: list[Stint] = []
    for musician in sorted({m for s in ordered for m in s.musicians}):
        at = [i for i, s in enumerate(ordered) if musician in s.musicians]
        runs: list[list[int]] = []
        for i in at:
            if runs and i - runs[-1][-1] - 1 <= max_absence:
                runs[-1].append(i)
            else:
                runs.append([i])
        out += [
            Stint(musician, ordered[r[0]].date, ordered[r[-1]].date, len(r))
            for r in runs
            if len(r) >= min_stint
        ]
    return sorted(out, key=lambda s: (s.first, s.musician))


def lineup_changes(
    shows: Sequence[Show], max_absence: int = 5, min_stint: int = 3
) -> list[LineupChange]:
    """The shows where the lineup changed, with who joined and who left there."""
    ordered = [s for s in sorted(shows, key=lambda s: (s.date, s.number)) if s.musicians]
    dates = [s.date for s in ordered]
    joined: dict[str, set[str]] = {}
    left: dict[str, set[str]] = {}
    for stint in stints(ordered, max_absence, min_stint):
        if stint.first != dates[0]:
            joined.setdefault(stint.first, set()).add(stint.musician)
        end = len(dates) - 1 - dates[::-1].index(stint.last)
        if end + 1 < len(dates):
            left.setdefault(dates[end + 1], set()).add(stint.musician)
    return [
        LineupChange(d, tuple(sorted(joined.get(d, ()))), tuple(sorted(left.get(d, ()))))
        for d in sorted(joined.keys() | left.keys())
    ]


@dataclass(frozen=True)
class Comparison:
    """Shows of the months a musician played, split into those with and without them."""

    with_shows: int
    without_shows: int
    with_songs: float
    without_songs: float
    songs: list[tuple[str, int, int]]
    """(song name, shows with the musician that played it, shows without that played it)."""


def with_and_without(shows: Sequence[Show], musician: str, non_song: frozenset[str]) -> Comparison:
    """Compare the shows a musician played with the other shows of the same months."""
    months = {s.date[:7] for s in shows if musician in s.musicians}
    near = [s for s in shows if s.date[:7] in months and s.musicians]
    groups: dict[bool, list[Show]] = {True: [], False: []}
    for show in near:
        groups[musician in show.musicians].append(show)
    names: dict[str, str] = {}
    counts: dict[bool, Counter[str]] = {True: Counter(), False: Counter()}
    for side, group in groups.items():
        for show in group:
            played = {p.song for p in show.plays if p.song and p.song not in non_song}
            counts[side].update(played)
            names.update((p.song, p.name) for p in show.plays if p.song in played)

    def mean(group: list[Show]) -> float:
        sizes = [sum(1 for p in s.plays if p.song and p.song not in non_song) for s in group]
        return sum(sizes) / len(sizes) if sizes else 0.0

    return Comparison(
        len(groups[True]),
        len(groups[False]),
        mean(groups[True]),
        mean(groups[False]),
        sorted(
            ((names[s], counts[True][s], counts[False][s]) for s in counts[True] | counts[False]),
            key=lambda row: row[0],
        ),
    )


def split_chance(with_count: int, without_count: int, with_shows: int, without_shows: int) -> float:
    """Two-sided chance of a split at least this uneven if the shows were drawn at random.

    Hypergeometric: of the `with_count + without_count` shows that played the song, how many
    fall among the `with_shows` shows, when the song is equally likely in every show.
    """
    k = with_count + without_count
    total = comb(with_shows + without_shows, k)

    def pmf(x: int) -> float:
        return comb(with_shows, x) * comb(without_shows, k - x) / total

    high = sum(pmf(x) for x in range(with_count, min(k, with_shows) + 1))
    low = sum(pmf(x) for x in range(max(0, k - without_shows), with_count + 1))
    return min(1.0, 2 * min(high, low))


@dataclass(frozen=True)
class KeyboardEra:
    """The shows with one set of keyboard players, and the songs that arrived and left then."""

    players: tuple[str, ...]
    first: str
    last: str
    shows: int
    arrived: tuple[str, ...]
    left: tuple[str, ...]


def still_played_from(last_show: str, still_months: int) -> str:
    """The date from which a last play does not count as the song having left: `still_months`
    before the band's last show."""
    months = int(last_show[:4]) * 12 + int(last_show[5:7]) - 1 - still_months
    return f"{months // 12:04d}-{months % 12 + 1:02d}{last_show[7:]}"


def keyboard_eras(
    shows: Sequence[Show],
    keyboards: Sequence[str],
    non_song: frozenset[str],
    max_absence: int = 5,
    min_stint: int = 3,
    still_months: int = 12,
) -> list[KeyboardEra]:
    """Group shows by the keyboard players in the band then (inside one of their stints).

    A song arrived in the era of its first show and left in the era of its last show; a song
    played within `still_months` of the band's last show has not left.
    """
    ordered = sorted(shows, key=lambda s: (s.date, s.number))
    spans = [s for s in stints(ordered, max_absence, min_stint) if s.musician in keyboards]

    def players(date: str) -> tuple[str, ...]:
        return tuple(sorted({s.musician for s in spans if s.first <= date <= s.last}))

    era_of = {(s.date, s.number): players(s.date) for s in ordered}
    first_at: dict[str, Show] = {}
    last_at: dict[str, Show] = {}
    names: dict[str, str] = {}
    for show in ordered:
        for play in show.plays:
            if play.song and play.song not in non_song:
                first_at.setdefault(play.song, show)
                last_at[play.song] = show
                names.setdefault(play.song, play.name)
    final = still_played_from(ordered[-1].date if ordered else "0000-01-01", still_months)
    groups: dict[tuple[str, ...], list[Show]] = {}
    for show in ordered:
        groups.setdefault(era_of[(show.date, show.number)], []).append(show)
    out = []
    for key, group in groups.items():

        def songs_at(
            where: dict[str, Show], keep_final: bool, key: tuple[str, ...] = key
        ) -> tuple[str, ...]:
            return tuple(
                sorted(
                    names[song]
                    for song, show in where.items()
                    if era_of[(show.date, show.number)] == key and (keep_final or show.date < final)
                )
            )

        out.append(
            KeyboardEra(
                key,
                group[0].date,
                group[-1].date,
                len(group),
                songs_at(first_at, True),
                songs_at(last_at, False),
            )
        )
    return sorted(out, key=lambda e: e.first)
