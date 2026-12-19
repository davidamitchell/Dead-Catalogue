"""Affinity: which songs turn up in the same shows (W-0062 point 1, definitions in W-0059).

For a window of shows, the songs with most shows are compared pair by pair. Co-occurrence
counts a pair once per show. The null keeps each song's show count: expected = n_a * n_b / N
(the hypergeometric mean), and deviation = (observed - expected) / sqrt(expected). Rows are
ordered by average-linkage clustering on 1 - phi, the correlation of the two songs' presence
across the window's shows, so songs that travel together sit together.

A pair is segue-linked in a show when one ran straight into the other there. Pairs linked in
at least `segue_share` of their co-occurrences are flagged, so a view can leave out pairs that
go together only because one leads into the other (W-0027).
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations

from src.showbook import Show


@dataclass(frozen=True)
class Affinity:
    songs: tuple[str, ...]
    """In cluster order."""
    shows: int
    counts: tuple[int, ...]
    """Shows per song, in `songs` order."""
    together: dict[tuple[int, int], int]
    """Co-occurring shows per pair of positions (i < j); absent pairs are zero."""
    segue_linked: frozenset[tuple[int, int]]


def _song_sets(shows: Sequence[Show], non_song: frozenset[str]) -> list[set[str]]:
    return [{p.song for p in s.plays if p.song and p.song not in non_song} for s in shows]


def _segue_pairs(show: Show, non_song: frozenset[str]) -> set[frozenset[str]]:
    out: set[frozenset[str]] = set()
    rows = [p for p in show.plays if p.song and p.song not in non_song]
    for a, b in zip(rows, rows[1:], strict=False):
        if a.segue and a.song != b.song and a.set_label == b.set_label:
            out.add(frozenset((a.song, b.song)))
    return out


def _cluster_order(items: list[str], distance: dict[frozenset[str], float]) -> list[str]:
    """Leaf order of average-linkage clustering; ties merge the pair with the smallest ids."""
    clusters: dict[int, tuple[list[str], list[str]]] = {
        i: ([s], [s]) for i, s in enumerate(items)
    }  # id -> (members, leaf order)

    def between(a: list[str], b: list[str]) -> float:
        return sum(distance[frozenset((x, y))] for x in a for y in b) / (len(a) * len(b))

    while len(clusters) > 1:
        best = min(
            (
                between(clusters[i][0], clusters[j][0]),
                min(clusters[i][0]),
                min(clusters[j][0]),
                i,
                j,
            )
            for i, j in combinations(sorted(clusters), 2)
        )
        _, _, _, i, j = best
        left, right = clusters.pop(i), clusters.pop(j)
        clusters[max(clusters, default=-1) + len(items) + 1] = (
            left[0] + right[0],
            left[1] + right[1],
        )
    return next(iter(clusters.values()))[1]


def affinity(
    shows: Sequence[Show], non_song: frozenset[str], top: int, segue_share: float
) -> Affinity:
    sets = _song_sets(shows, non_song)
    n = len(sets)
    per_song = Counter(s for songs in sets for s in songs)
    chosen = sorted(per_song, key=lambda s: (-per_song[s], s))[:top]
    keep = set(chosen)
    pairs: Counter[frozenset[str]] = Counter()
    linked: Counter[frozenset[str]] = Counter()
    for show, songs in zip(shows, sets, strict=True):
        here = sorted(songs & keep)
        pairs.update(frozenset(p) for p in combinations(here, 2))
        linked.update(p for p in _segue_pairs(show, non_song) if p <= keep)
    distance: dict[frozenset[str], float] = {}
    for a, b in combinations(chosen, 2):
        na, nb, nab = per_song[a], per_song[b], pairs[frozenset((a, b))]
        denominator = math.sqrt(na * (n - na) * nb * (n - nb))
        phi = (n * nab - na * nb) / denominator if denominator else 0.0
        distance[frozenset((a, b))] = 1 - phi
    order = _cluster_order(sorted(chosen), distance) if chosen else []
    at = {s: i for i, s in enumerate(order)}
    together: dict[tuple[int, int], int] = {}
    flagged: set[tuple[int, int]] = set()
    for pair, count in pairs.items():
        i, j = sorted(at[s] for s in pair)
        together[(i, j)] = count
        if linked[pair] >= segue_share * count:
            flagged.add((i, j))
    return Affinity(
        tuple(order), n, tuple(per_song[s] for s in order), together, frozenset(flagged)
    )


def deviation(observed: int, a: int, b: int, shows: int) -> float:
    expected = a * b / shows
    return (observed - expected) / math.sqrt(expected) if expected else 0.0
