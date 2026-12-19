"""Suites and returns (W-0062 parts 2 and 3).

A suite is a run of songs played adjacent and in the same order within a set, in at least
`min_shows` shows. Non-song segments are skipped, as in transitions. Only maximal runs are
kept: a run inside a longer run seen in as many shows is the longer run, not a suite of
its own. A return is a song played again later in the same show, not straight after itself;
the songs between are listed, or the segments when only segments came between.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import groupby

from src.showbook import Show


@dataclass(frozen=True)
class Suite:
    songs: tuple[str, ...]
    shows: int
    first: str
    last: str
    segue_links: tuple[int, ...]
    """Per link (song i to i+1), in how many of the suite's shows it was a segue."""


@dataclass(frozen=True)
class Return:
    song: str
    shows: int
    first: str
    last: str
    between: tuple[tuple[tuple[str, ...], int], ...]
    """The commonest runs of songs between the first play and the return, with their counts."""


def _set_runs(show: Show, non_song: frozenset[str]) -> list[list[tuple[str, bool]]]:
    """Per set, the matched songs in order with whether each segued into the next song."""
    runs = []
    for _, rows in groupby(show.plays, key=lambda p: p.set_label):
        run: list[tuple[str, bool]] = []
        for play in rows:
            if play.song in non_song:
                if run:
                    run[-1] = (run[-1][0], run[-1][1] and play.segue)
                continue
            if not play.song:  # an unmatched row breaks the run
                if run:
                    runs.append(run)
                run = []
                continue
            run.append((play.song, play.segue))
        if run:
            runs.append(run)
    return runs


def find_suites(
    shows: Sequence[Show], non_song: frozenset[str], min_length: int, min_shows: int
) -> list[Suite]:
    seen: dict[tuple[str, ...], dict[str, tuple[str, list[bool]]]] = {}
    for show in sorted(shows, key=lambda s: (s.date, s.number)):
        key = f"{show.date}#{show.number}"
        for run in _set_runs(show, non_song):
            songs = [s for s, _ in run]
            for n in range(min_length, len(run) + 1):
                for i in range(len(run) - n + 1):
                    gram = tuple(songs[i : i + n])
                    if len(set(gram)) < n:
                        continue
                    by_show = seen.setdefault(gram, {})
                    if key not in by_show:
                        by_show[key] = (show.date, [run[i + k][1] for k in range(n - 1)])
    frequent = {g: v for g, v in seen.items() if len(v) >= min_shows}

    def inside_longer(gram: tuple[str, ...], count: int) -> bool:
        for other, shows_of in frequent.items():
            longer = len(other) > len(gram) and len(shows_of) == count
            if longer and any(
                other[i : i + len(gram)] == gram for i in range(len(other) - len(gram) + 1)
            ):
                return True
        return False

    out = []
    for gram, by_show in frequent.items():
        if inside_longer(gram, len(by_show)):
            continue
        dates = sorted(d for d, _ in by_show.values())
        links = tuple(sum(flags[k] for _, flags in by_show.values()) for k in range(len(gram) - 1))
        out.append(Suite(gram, len(by_show), dates[0], dates[-1], links))
    return sorted(out, key=lambda s: (-s.shows, -len(s.songs), s.songs))


def find_returns(shows: Sequence[Show], non_song: frozenset[str], top: int) -> list[Return]:
    found: dict[str, list[tuple[str, str, tuple[str, ...]]]] = {}
    for show in shows:
        key = f"{show.date}#{show.number}"
        rows = [p.song for p in show.plays]
        last_at: dict[str, int] = {}
        for i, song in enumerate(rows):
            if not song or song in non_song:
                continue
            if song in last_at and i - last_at[song] > 1:  # a direct repeat is not a return
                gap = rows[last_at[song] + 1 : i]
                songs_between = tuple(s for s in gap if s and s not in non_song)
                # A sandwich around Drums and Space has only segments between: list those.
                found.setdefault(song, []).append(
                    (key, show.date, songs_between or tuple(s for s in gap if s))
                )
            last_at[song] = i
    out = []
    for song, items in found.items():
        dates = sorted({d for _, d, _ in items})
        between = Counter(b for _, _, b in items).most_common(top)
        out.append(Return(song, len({k for k, _, _ in items}), dates[0], dates[-1], tuple(between)))
    return sorted(out, key=lambda r: (-r.shows, r.song))
