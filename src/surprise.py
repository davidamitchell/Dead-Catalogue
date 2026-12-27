"""Surprise: how unexpected each show's songs were, given the year before it (W-0064).

A show's score is the mean, over its distinct songs, of minus log2 of the song's smoothed
share of song appearances in the whole calendar months before the show's month. The
smoothing adds k to every song in the vocabulary known by the show's month (songs played
up to and including that month), so a later debut never changes an earlier score.

The score rises with the breadth of the rotation alone: a band rotating many songs evenly
makes every show less predictable. So each show also gets `baseline`, the score expected of
a show whose songs follow the prior window's own shares (the cross-entropy of those shares
against the smoothed ones), and `excess`, the score minus the baseline. Zero excess is a show
as predictable as the window it follows.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from src.showbook import Show

PLACES = 3


@dataclass(frozen=True)
class SurpriseRules:
    prior_months: int
    min_prior_shows: int
    smoothing: float
    non_song: frozenset[str]


@dataclass(frozen=True)
class SongSurprise:
    song: str
    bits: float
    unheard: bool
    """Not played in the prior window."""
    debut: bool
    """Not played at any earlier show in the data."""


@dataclass(frozen=True)
class ShowSurprise:
    show: Show
    score: float | None
    baseline: float | None
    songs: tuple[SongSurprise, ...]

    @property
    def excess(self) -> float | None:
        if self.score is None or self.baseline is None:
            return None
        return round(self.score - self.baseline, PLACES)


@dataclass(frozen=True)
class _Prior:
    """Song appearance counts in a window, smoothed over a vocabulary."""

    counts: Counter[str]
    shows: int
    vocabulary: int
    smoothing: float

    def bits(self, song: str) -> float:
        total = sum(self.counts.values())
        share = (self.counts[song] + self.smoothing) / (total + self.smoothing * self.vocabulary)
        return -math.log2(share)

    def expected_bits(self) -> float:
        total = sum(self.counts.values())
        return sum(c / total * self.bits(song) for song, c in self.counts.items())


def _month(date: str) -> int:
    return int(date[:4]) * 12 + int(date[5:7]) - 1


def scored_songs(show: Show, rules: SurpriseRules) -> list[str]:
    """The distinct matched songs of a show, in first-played order, non-song segments left out."""
    seen: dict[str, None] = {}
    for play in show.plays:
        if play.song and play.song not in rules.non_song:
            seen.setdefault(play.song)
    return list(seen)


def score_shows(shows: Sequence[Show], rules: SurpriseRules) -> list[ShowSurprise]:
    """Score every show, in date order, against the `prior_months` whole months before its month."""
    ordered = sorted(shows, key=lambda s: (s.date, s.number))
    song_sets = [scored_songs(s, rules) for s in ordered]
    by_month: dict[int, list[int]] = {}
    for i, show in enumerate(ordered):
        by_month.setdefault(_month(show.date), []).append(i)
    known_by: dict[int, int] = {}
    known: set[str] = set()
    for month in sorted(by_month):
        known.update(song for i in by_month[month] for song in song_sets[i])
        known_by[month] = len(known)

    def prior_for(month: int) -> _Prior:
        window = [i for m in range(month - rules.prior_months, month) for i in by_month.get(m, [])]
        counts = Counter(song for i in window for song in song_sets[i])
        return _Prior(counts, len(window), known_by[month], rules.smoothing)

    played_before: set[str] = set()
    out = []
    for show, songs in zip(ordered, song_sets, strict=True):
        prior = prior_for(_month(show.date))
        rows = tuple(
            SongSurprise(
                song,
                round(prior.bits(song), PLACES),
                prior.counts[song] == 0,
                song not in played_before,
            )
            for song in songs
        )
        score = baseline = None
        if prior.shows >= rules.min_prior_shows and songs:
            score = round(sum(prior.bits(s) for s in songs) / len(songs), PLACES)
            baseline = round(prior.expected_bits(), PLACES)
        out.append(ShowSurprise(show, score, baseline, rows))
        played_before.update(songs)
    return out


def era_ranks(
    scored: Sequence[ShowSurprise], months: int, min_songs: int, min_near: int = 1
) -> list[float | None]:
    """Each scored show's percentile of excess among full shows within `months` either side.

    The early years churned their repertoire faster, so raw excess runs high there for
    every show; the rank says how odd a show was for its own time. Neighbours are scored
    shows of at least `min_songs` songs, the show itself left out; ties count half. A show with
    fewer than `min_near` neighbours gets no rank.
    """
    full = [
        (_month(x.show.date), x.excess, x)
        for x in scored
        if x.excess is not None and len(x.songs) >= min_songs
    ]
    out: list[float | None] = []
    for item in scored:
        if item.excess is None:
            out.append(None)
            continue
        month = _month(item.show.date)
        near = [e for m, e, x in full if x is not item and abs(m - month) <= months]
        if len(near) < max(1, min_near):
            out.append(None)
            continue
        lower = sum(1 for e in near if e < item.excess) + 0.5 * sum(
            1 for e in near if e == item.excess
        )
        out.append(round(100 * lower / len(near), 1))
    return out
