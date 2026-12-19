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


def footprints(lives: Sequence[SongLife]) -> list[Footprint]:
    years = sorted({y for life in lives for y in life.per_year})
    out: list[Footprint] = []
    previous: set[str] | None = None
    for year in years:
        counts = {life.song: life.per_year[year] for life in lives if year in life.per_year}
        total = sum(counts.values())
        entropy = -sum(n / total * math.log(n / total) for n in counts.values())
        songs = set(counts)
        turnover = None if previous is None else 1 - len(songs & previous) / len(songs | previous)
        out.append(Footprint(year, len(songs), round(math.exp(entropy), 1), _r(turnover)))
        previous = songs
    return out


def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 3)


def _years(first: str, last: str) -> float:
    return (date.fromisoformat(last) - date.fromisoformat(first)).days / 365.25


def survival(lives: Sequence[SongLife]) -> list[tuple[float, float, int]]:
    """Kaplan-Meier steps: (years since debut, share of songs still in play, songs at risk).

    A song's run ends at its last play. Runs that reach the data's last year are censored.
    """
    final = max(life.last for life in lives)[:4]
    runs = sorted(
        (round(_years(life.first, life.last), 2), life.last[:4] != final) for life in lives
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
