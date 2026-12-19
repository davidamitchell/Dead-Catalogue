"""Slot fingerprint: where in a show a song is played, by year (W-0063).

Each play of a song lands in one slot. The first row of a show is the show opener, whatever
its set. A play in an encore set is an encore. Otherwise, in a labelled set, the first row
opens the set, the last row closes it, and the rest are mid-set. A play in a set with no
label has no set slot, so it is counted as unlabelled rather than guessed. Positions count
every row, segments included, since a song after Space is not a set opener.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import groupby

from src.showbook import Show
from src.transitions import set_kind

SLOTS = ("show_opener", "set_opener", "mid_set", "set_closer", "encore", "unlabelled")
"""In the order a show runs; the site draws them in this order with categorical slots 1 to 5."""
BINS = 10


@dataclass
class SongSlots:
    by_year: dict[str, Counter[str]] = field(default_factory=lambda: defaultdict(Counter))
    position: list[int] = field(default_factory=lambda: [0] * BINS)
    """Plays per tenth of the show, from the first row (bin 0) to the last (bin 9)."""

    @property
    def plays(self) -> int:
        return sum(sum(c.values()) for c in self.by_year.values())


def _slot(index: int, set_rows: int, at: int, label: str) -> str:
    if index == 0:
        return "show_opener"
    if set_kind(label) == "encore":
        return "encore"
    if not label:
        return "unlabelled"
    if at == 0:
        return "set_opener"
    if at == set_rows - 1:
        return "set_closer"
    return "mid_set"


def song_slots(shows: list[Show], non_song: frozenset[str]) -> dict[str, SongSlots]:
    """Per song, its slot counts by year and where in the show it sat. A song counts once per row."""
    out: dict[str, SongSlots] = defaultdict(SongSlots)
    for show in shows:
        rows = len(show.plays)
        index = 0
        for label, group in groupby(show.plays, key=lambda p: p.set_label):
            in_set = list(group)
            for at, play in enumerate(in_set):
                if play.song and play.song not in non_song:
                    slots = out[play.song]
                    slots.by_year[show.date[:4]][_slot(index, len(in_set), at, label)] += 1
                    where = index / (rows - 1) if rows > 1 else 0.0
                    slots.position[min(BINS - 1, int(where * BINS))] += 1
                index += 1
    return dict(out)
