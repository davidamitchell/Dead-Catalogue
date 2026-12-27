"""Multi-night runs (W-0087): how often songs repeated within a run of shows at one venue.

A run is two or more shows in a row at the same venue string, each within `max_gap` days of
the one before. A song repeats when it is played in two or more shows of the run. Chance is
what the shows around the run would give: each song's share p of the shows within `months`
either side, not counting the run, and the run's k shows treated as independent draws, so
the expected number of repeated songs is the sum over songs of P(at least 2 of k).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from src.showbook import Show


@dataclass(frozen=True)
class Run:
    shows: tuple[Show, ...]
    songs: int
    repeated: tuple[str, ...]
    expected: float


def _day(show: Show) -> int:
    return date.fromisoformat(show.date).toordinal()


def find_runs(
    shows: Sequence[Show], non_song: frozenset[str], max_gap: int, months: int
) -> list[Run]:
    ordered = sorted(shows, key=lambda s: (s.date, s.number))
    sets = [{p.song for p in s.plays if p.song and p.song not in non_song} for s in ordered]
    groups: list[list[int]] = []
    for i, show in enumerate(ordered):
        last = groups[-1][-1] if groups else None
        if (
            last is not None
            and show.venue
            and show.venue == ordered[last].venue
            and _day(show) - _day(ordered[last]) <= max_gap
        ):
            groups[-1].append(i)
        else:
            groups.append([i])
    days = [_day(s) for s in ordered]
    reach = months * 30.44
    out = []
    for group in groups:
        if len({days[i] for i in group}) < 2:
            continue  # early and late shows on one date are not a run of nights
        first, last = days[group[0]], days[group[-1]]
        inside = set(group)
        around = [
            j
            for j in range(len(ordered))
            if j not in inside and first - reach <= days[j] <= last + reach and sets[j]
        ]
        if not around:
            continue
        share = Counter(song for j in around for song in sets[j])
        k = len(group)
        expected = 0.0
        for n in share.values():
            p = n / len(around)
            expected += 1 - (1 - p) ** k - k * p * (1 - p) ** (k - 1)
        played = Counter(song for i in group for song in sets[i])
        out.append(
            Run(
                tuple(ordered[i] for i in group),
                len(played),
                tuple(sorted(s for s, n in played.items() if n >= 2)),
                round(expected, 2),
            )
        )
    return out
