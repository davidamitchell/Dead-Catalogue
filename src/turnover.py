"""The repertoire as a whole over time (W-0061 points 2 to 4).

Footprint per year: how many songs were played, the effective number of songs (exp of the
Shannon entropy of the year's appearance shares, so a year dominated by a few songs scores
low), and turnover (1 minus the Jaccard overlap of the year's song set with the previous
year's in the data). Survival: Kaplan-Meier over the years from a song's debut to its last
play; a song still played in the data's last year is censored, since its run had not ended.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from src.repertoire import SongLife


@dataclass(frozen=True)
class Footprint:
    year: int
    size: int
    effective: float
    turnover: float | None
    shows: int = 0
    in_sample: float | None = None
    """Expected different songs in `sample` of the year's shows drawn at random (rarefaction),
    so years with many and few shows compare; None when the year has fewer shows."""


def in_sample(per_song_shows: Sequence[int], shows: int, sample: int) -> float | None:
    """Expected different songs in `sample` shows drawn without replacement from `shows`,
    where each song was played in the given number of them (Hurlbert's rarefaction)."""
    if shows < sample or sample <= 0:
        return None
    total = math.comb(shows, sample)
    return sum(1 - math.comb(shows - n, sample) / total for n in per_song_shows)


def footprints(
    lives: Sequence[SongLife], shows_per_year: dict[int, int] | None = None, sample: int = 20
) -> list[Footprint]:
    years = sorted({y for life in lives for y in life.per_year})
    shows_per_year = shows_per_year or {}
    out: list[Footprint] = []
    previous: set[str] | None = None
    for year in years:
        counts = {life.song: life.per_year[year] for life in lives if year in life.per_year}
        total = sum(counts.values())
        entropy = -sum(n / total * math.log(n / total) for n in counts.values())
        songs = set(counts)
        turnover = None if previous is None else 1 - len(songs & previous) / len(songs | previous)
        shows = shows_per_year.get(year, 0)
        sampled = in_sample(list(counts.values()), shows, sample)
        out.append(
            Footprint(
                year,
                len(songs),
                round(math.exp(entropy), 1),
                _r(turnover),
                shows,
                None if sampled is None else round(sampled, 1),
            )
        )
        previous = songs
    return out


def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 3)


def _years(first: str, last: str) -> float:
    return (date.fromisoformat(last) - date.fromisoformat(first)).days / 365.25


def survival(lives: Sequence[SongLife]) -> list[tuple[float, float, int]]:
    """Kaplan-Meier steps: (years since debut, share of songs still in play, songs at risk).

    A song's run ends at its last play. A song still played in the data's last year has not
    been seen to end: it is censored at the last show in the data (W-0061 part 4, W-0132), so
    its time is measured from its debut to that show, not to its own last play.
    """
    end = max(life.last for life in lives)
    runs = sorted(
        (
            round(_years(life.first, life.last if life.last[:4] != end[:4] else end), 2),
            life.last[:4] != end[:4],
        )
        for life in lives
    )
    at_risk = len(runs)
    alive = 1.0
    steps: list[tuple[float, float, int]] = [(0.0, 1.0, at_risk)]
    i = 0
    while i < len(runs):
        t = runs[i][0]
        ended = censored = 0
        while i < len(runs) and runs[i][0] == t:
            ended += runs[i][1]
            censored += not runs[i][1]
            i += 1
        if ended:
            alive *= 1 - ended / at_risk
            steps.append((t, round(alive, 4), at_risk))
        at_risk -= ended + censored
    return steps
