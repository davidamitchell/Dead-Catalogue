"""Eras (W-0064 point 2): the months where the band's mix of songs shifted.

Each month's shows give a vector of song shares (appearances over the month's shows). A month
with fewer than `min_shows` shows is merged into the next. The vectors are standardised per
song, reduced to the first `components` principal components, and split by PELT with an L2
(mean-shift) cost: a segment costs the summed squared distance of its months from their
mean. The penalty per change is d times ln(n) for d components and n months, and a segment
holds at least `min_segment` months.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from src.showbook import Show


@dataclass(frozen=True)
class Era:
    start: str
    """First month of the era, YYYY-MM."""
    end: str
    shows: int


def _month_groups(shows: Sequence[Show], min_shows: int) -> list[tuple[str, str, list[Show]]]:
    by_month: dict[str, list[Show]] = {}
    for show in sorted(shows, key=lambda s: (s.date, s.number)):
        by_month.setdefault(show.date[:7], []).append(show)
    groups: list[tuple[str, str, list[Show]]] = []
    pending: list[Show] = []
    first = ""
    for month, group in sorted(by_month.items()):
        first = first or month
        pending += group
        if len(pending) >= min_shows:
            groups.append((first, month, pending))
            pending, first = [], ""
    if pending and groups:
        start, _, rows = groups[-1]
        groups[-1] = (start, pending[-1].date[:7], rows + pending)
    return groups


def _pelt(x: np.ndarray, penalty: float, min_segment: int) -> list[int]:
    """Change points (indices where a new segment starts) minimising L2 cost plus penalty."""
    n = len(x)
    cum = np.vstack([np.zeros(x.shape[1]), np.cumsum(x, axis=0)])
    cum2 = np.concatenate([[0.0], np.cumsum((x**2).sum(axis=1))])

    def cost(a: int, b: int) -> float:
        s = cum[b] - cum[a]
        return float(cum2[b] - cum2[a] - (s @ s) / (b - a))

    best = [-penalty] + [math.inf] * n
    last = [0] * (n + 1)
    candidates = [0]
    for t in range(1, n + 1):
        valid = [s for s in candidates if t - s >= min_segment]
        if valid:
            best[t], last[t] = min((best[s] + cost(s, t) + penalty, s) for s in valid)
        # Prune starts that can never beat t again; keep those too recent to judge.
        candidates = [
            s for s in candidates if t - s < min_segment or best[s] + cost(s, t) <= best[t]
        ]
        if best[t] < math.inf:
            candidates.append(t)
    points: list[int] = []
    t = n
    while t > 0:
        t = last[t]
        if t > 0:
            points.append(t)
    return sorted(points)


def find_eras(
    shows: Sequence[Show],
    non_song: frozenset[str],
    min_shows: int,
    components: int,
    min_segment: int,
) -> list[Era]:
    groups = _month_groups(shows, min_shows)
    if len(groups) < 2 * min_segment:
        return []
    shares = []
    for _, _, rows in groups:
        counts: Counter[str] = Counter(
            s
            for show in rows
            for s in {p.song for p in show.plays if p.song and p.song not in non_song}
        )
        shares.append({s: n / len(rows) for s, n in counts.items()})
    songs = sorted({s for row in shares for s in row})
    x = np.array([[row.get(s, 0.0) for s in songs] for row in shares])
    spread = x.std(axis=0)
    x = (x[:, spread > 0] - x[:, spread > 0].mean(axis=0)) / spread[spread > 0]
    d = min(components, x.shape[1], len(x))
    u, sv, _ = np.linalg.svd(x, full_matrices=False)
    reduced = u[:, :d] * sv[:d]
    points = _pelt(reduced, d * math.log(len(x)), min_segment)
    bounds = [0, *points, len(groups)]
    return [
        Era(groups[a][0], groups[b - 1][1], sum(len(g[2]) for g in groups[a:b]))
        for a, b in zip(bounds, bounds[1:], strict=False)
    ]
