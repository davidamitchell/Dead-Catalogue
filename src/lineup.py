"""Lineup changes (W-0059 definition).

The core of a year is the musicians named in the personnel facts of at least half of that
year's shows that have personnel facts; a year without any has no core. A lineup change is
the first year whose core differs from the previous year's core, dated at the first show of
that year where a new core member appears, or at its first show when members only left.
Guests are not core, because they appear in under half the shows.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from src.showbook import Show


@dataclass(frozen=True)
class LineupChange:
    date: str
    joined: tuple[str, ...]
    left: tuple[str, ...]


def lineup_changes(shows: Sequence[Show]) -> list[LineupChange]:
    by_year: dict[str, list[Show]] = {}
    for show in sorted(shows, key=lambda s: (s.date, s.number)):
        if show.musicians:
            by_year.setdefault(show.date[:4], []).append(show)
    out: list[LineupChange] = []
    previous: set[str] | None = None
    for year in sorted(by_year):
        group = by_year[year]
        named = Counter(m for s in group for m in s.musicians)
        core = {m for m, n in named.items() if 2 * n >= len(group)}
        if previous is not None and core != previous:
            joined = core - previous
            first = next((s for s in group if s.musicians & joined), group[0])
            out.append(
                LineupChange(first.date, tuple(sorted(joined)), tuple(sorted(previous - core)))
            )
        previous = core
    return out
