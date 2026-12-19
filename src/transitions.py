"""Transitions: which song follows which within a set (W-0060, definitions in W-0059).

A set is a run of rows with the same set label in one show. Non-song segments are skipped,
so A > Drums > Space > B is the transition A to B, counted as "via segment". Each set starts
at START and ends at END, so openers and closers are transitions too. A set break is not a
transition. The segue flag is A's: whether A ran straight into what followed.

Expected counts (the null model) keep each song's traffic within its stratum, a decade and a
kind of set (first, second, encore, other), so a first-set song is not expected to follow a
second-set song, nor a 1970 song a 1990 one. Within a stratum, expected(A to B) is
out(A) times in(B) divided by the stratum's transitions, summed over strata.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from itertools import groupby

from src.showbook import Play, Show

START = "START"
END = "END"

Stratum = tuple[str, str]


@dataclass
class Edge:
    count: int = 0
    segues: int = 0
    via_segment: int = 0
    expected: float = 0.0


@dataclass
class Transitions:
    edges: dict[tuple[str, str], Edge] = field(default_factory=dict)
    avoided: dict[str, list[tuple[str, float]]] = field(default_factory=dict)
    """Per song, the songs never seen after it although the null expects at least `min_expected`."""
    shows_with: dict[str, int] = field(default_factory=dict)
    shows: int = 0


def set_kind(label: str) -> str:
    """The kind of set a raw label names: first, second, encore or other."""
    low = label.lower()
    if "encore" in low:
        return "encore"
    if re.search(r"\b(2|ii|two|second)\b", low):
        return "second"
    if re.search(r"\b(1|i|one|first)\b", low):
        return "first"
    return "other"


def _sets(show: Show) -> list[tuple[str, list[Play]]]:
    return [(label, list(rows)) for label, rows in groupby(show.plays, key=lambda p: p.set_label)]


def count_transitions(
    shows: Sequence[Show], non_song: frozenset[str], min_expected: float
) -> Transitions:
    out = Transitions(shows=len(shows))
    by_stratum: dict[Stratum, Counter[tuple[str, str]]] = {}
    for show in shows:
        for song in {p.song for p in show.plays if p.song and p.song not in non_song}:
            out.shows_with[song] = out.shows_with.get(song, 0) + 1
        for label, rows in _sets(show):
            stratum = (show.date[:3], set_kind(label))
            counts = by_stratum.setdefault(stratum, Counter())
            previous, segue, via = START, False, False
            for play in rows:
                if play.song in non_song:
                    via = via or previous != START
                    segue = segue and play.segue
                    continue
                current = play.song or f"?{play.name}"
                edge = out.edges.setdefault((previous, current), Edge())
                edge.count += 1
                edge.segues += int(segue)
                edge.via_segment += int(via)
                counts[(previous, current)] += 1
                previous, segue, via = current, play.segue, False
            out.edges.setdefault((previous, END), Edge()).count += 1
            counts[(previous, END)] += 1
    expected: dict[tuple[str, str], float] = {}
    for counts in by_stratum.values():
        total = sum(counts.values())
        leaving: Counter[str] = Counter()
        arriving: Counter[str] = Counter()
        for (a, b), n in counts.items():
            leaving[a] += n
            arriving[b] += n
        for a, na in leaving.items():
            for b, nb in arriving.items():
                expected[(a, b)] = expected.get((a, b), 0.0) + na * nb / total
    for pair, edge in out.edges.items():
        edge.expected = expected.get(pair, 0.0)
    pseudo = {START, END}
    for (a, b), e in expected.items():
        unseen = (a, b) not in out.edges and a != b and not pseudo & {a, b}
        if unseen and e >= min_expected:
            out.avoided.setdefault(a, []).append((b, e))
    for songs in out.avoided.values():
        songs.sort(key=lambda x: (-x[1], x[0]))
    return out
