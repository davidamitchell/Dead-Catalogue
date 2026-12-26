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


@dataclass(frozen=True)
class Activity:
    """Decayed activity (W-0061 Context): each play adds 1, which halves every `half_life`
    days. `per_year[song]` is the song's mean activity over that year's shows, sampled just
    after each show; `all_per_year` is the same sum over every song."""

    half_life: float
    per_year: dict[str, list[float]]
    all_per_year: list[float]


def activity(dated_songs: Sequence[tuple[str, frozenset[str]]], years: Sequence[int]) -> Activity:
    """Activity per song per year from shows given in date order as (date, songs played).

    The half-life is the median gap in days between consecutive plays of the same song across
    the whole span, fixed per build.
    """
    seen: dict[str, date] = {}
    gaps: list[int] = []
    for day, songs in dated_songs:
        d = date.fromisoformat(day)
        for s in songs:
            if s in seen:
                gaps.append((d - seen[s]).days)
            seen[s] = d
    ordered = sorted(gaps)
    mid = len(ordered) // 2
    half_life = (
        (float(ordered[mid]) if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2)
        if ordered
        else 1.0
    )
    half_life = max(half_life, 1.0)
    index = {y: i for i, y in enumerate(years)}
    level: dict[str, float] = {}
    sums: dict[str, list[float]] = {}
    counts = [0] * len(years)
    total = [0.0] * len(years)
    last: date | None = None
    for day, songs in dated_songs:
        d = date.fromisoformat(day)
        if last is not None and d != last:
            keep = 0.5 ** ((d - last).days / half_life)
            for s in level:
                level[s] *= keep
        last = d
        for s in songs:
            level[s] = level.get(s, 0.0) + 1.0
        i = index[int(day[:4])]
        counts[i] += 1
        for s, v in level.items():
            sums.setdefault(s, [0.0] * len(years))[i] += v
            total[i] += v
    per_year = {
        s: [round(v / counts[i], 4) if counts[i] else 0.0 for i, v in enumerate(row)]
        for s, row in sums.items()
    }
    all_per_year = [round(v / counts[i], 4) if counts[i] else 0.0 for i, v in enumerate(total)]
    return Activity(half_life, per_year, all_per_year)
