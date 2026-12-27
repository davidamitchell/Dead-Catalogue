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

import math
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


Step = tuple[str, str, bool, bool]
"""From, to, whether it was a segue, whether segments sat between."""


def show_transitions(show: Show, non_song: frozenset[str]) -> list[tuple[str, list[Step]]]:
    """Per set of a show, its label and transitions from START to END, segments skipped."""
    out = []
    for label, rows in _sets(show):
        steps: list[Step] = []
        previous, segue, via = START, False, False
        for play in rows:
            if play.song in non_song:
                via = via or previous != START
                segue = segue and play.segue
                continue
            current = play.song or f"?{play.name}"
            steps.append((previous, current, segue, via))
            previous, segue, via = current, play.segue, False
        steps.append((previous, END, False, False))
        out.append((label, steps))
    return out


def typical_shows(
    shows: Sequence[Show], non_song: frozenset[str], min_songs: int, smoothing: float
) -> dict[str, tuple[Show, float]]:
    """Per year, the show whose transitions were likeliest under that year's own transitions.

    The score is the mean log2-probability per transition, with P(B given A) taken from the
    year's other shows and smoothed by adding `smoothing` over every node seen that year. Shows under `min_songs` songs are
    not candidates (they still count towards the year's model).
    """
    by_year: dict[str, list[Show]] = {}
    for show in shows:
        by_year.setdefault(show.date[:4], []).append(show)
    out: dict[str, tuple[Show, float]] = {}
    for year, group in sorted(by_year.items()):
        steps = {id(s): [x for _, st in show_transitions(s, non_song) for x in st] for s in group}
        pairs: Counter[tuple[str, str]] = Counter(
            (a, b) for st in steps.values() for a, b, _, _ in st
        )
        leaving: Counter[str] = Counter()
        for (a, _), n in pairs.items():
            leaving[a] += n
        nodes = len({x for pair in pairs for x in pair})
        best: tuple[float, Show] | None = None
        for show in group:
            songs = sum(1 for p in show.plays if p.song and p.song not in non_song)
            if songs < min_songs:
                continue
            st = steps[id(show)]
            # Leave the show's own transitions out, so a show cannot vouch for itself; in
            # a thin year it would otherwise be its own model.
            own: Counter[tuple[str, str]] = Counter((a, b) for a, b, _, _ in st)
            own_leaving: Counter[str] = Counter(a for a, _, _, _ in st)
            score = sum(
                math.log2(
                    (pairs[(a, b)] - own[(a, b)] + smoothing)
                    / (leaving[a] - own_leaving[a] + smoothing * nodes)
                )
                for a, b, _, _ in st
            ) / len(st)
            if best is None or score > best[0]:
                best = (score, show)
        if best:
            out[year] = (best[1], round(best[0], 3))
    return out


def count_transitions(
    shows: Sequence[Show], non_song: frozenset[str], min_expected: float
) -> Transitions:
    out = Transitions(shows=len(shows))
    by_stratum: dict[Stratum, Counter[tuple[str, str]]] = {}
    for show in shows:
        for song in {p.song for p in show.plays if p.song and p.song not in non_song}:
            out.shows_with[song] = out.shows_with.get(song, 0) + 1
        for label, steps in show_transitions(show, non_song):
            stratum = (show.date[:3], set_kind(label))
            counts = by_stratum.setdefault(stratum, Counter())
            for a, b, segue, via in steps:
                edge = out.edges.setdefault((a, b), Edge())
                edge.count += 1
                edge.segues += int(segue)
                edge.via_segment += int(via)
                counts[(a, b)] += 1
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


KINDS = ("first", "second", "encore", "other")


@dataclass
class YearSteps:
    """Transitions split by year and kind of set, so a reader can pick any window of years and
    rebuild counts and the stratified null from them (W-0134)."""

    steps: dict[tuple[int, str, str, str], list[int]] = field(default_factory=dict)
    """(year, set kind, from, to) to [count, segues, via segment]."""
    shows_with: dict[tuple[int, str], int] = field(default_factory=dict)
    shows: dict[int, int] = field(default_factory=dict)


def year_steps(shows: Sequence[Show], non_song: frozenset[str]) -> YearSteps:
    out = YearSteps()
    for show in shows:
        year = int(show.date[:4])
        out.shows[year] = out.shows.get(year, 0) + 1
        for song in {p.song for p in show.plays if p.song and p.song not in non_song}:
            out.shows_with[(year, song)] = out.shows_with.get((year, song), 0) + 1
        for label, steps in show_transitions(show, non_song):
            kind = set_kind(label)
            for a, b, segue, via in steps:
                row = out.steps.setdefault((year, kind, a, b), [0, 0, 0])
                row[0] += 1
                row[1] += int(segue)
                row[2] += int(via)
    return out
