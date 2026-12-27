"""Slot fingerprint: where in a show a song is played, by year (W-0063).

Non-song segments (Drums, Space, Jam, Feedback) are left out before anything is counted, as
W-0059 defines positions, so in a labelled set other than an encore, a song next to Drums
or Space is mid-set unless no other song sits between it and the start or end of its set. A soundcheck set is not part of
the show and is skipped. Each remaining play lands in one slot. The first song of a show is
the show opener, whatever its set. A song in an encore set is an encore. Otherwise, in a
labelled set, the first song opens the set, the last closes it, and the rest are mid-set. A
set labelled as a partial show, or with no label, has no reliable slots, so its songs are
counted as unlabelled (a partial show's first song is not its opener either). Position is
the index over (n - 1) within the show; a one-song show is 0.5.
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
    low = label.lower()
    if not label or "partial" in low:
        return "unlabelled"
    if index == 0:
        return "show_opener"
    if set_kind(label) == "encore":
        return "encore"
    if at == 0:
        return "set_opener"
    if at == set_rows - 1:
        return "set_closer"
    return "mid_set"


def song_slots(shows: list[Show], non_song: frozenset[str]) -> dict[str, SongSlots]:
    """Per song, its slot counts by year and where in the show it sat. A song counts once per row."""
    out: dict[str, SongSlots] = defaultdict(SongSlots)
    for show in shows:
        kept = [
            p
            for p in show.plays
            if p.song not in non_song and "soundcheck" not in p.set_label.lower()
        ]
        rows = len(kept)
        index = 0
        for label, group in groupby(kept, key=lambda p: p.set_label):
            in_set = list(group)
            for at, play in enumerate(in_set):
                if play.song:
                    slots = out[play.song]
                    slots.by_year[show.date[:4]][_slot(index, len(in_set), at, label)] += 1
                    where = index / (rows - 1) if rows > 1 else 0.5
                    slots.position[min(BINS - 1, int(where * BINS))] += 1
                index += 1
    return dict(out)


def first_set_openers(shows: list[Show], non_song: frozenset[str]) -> dict[int, Counter[str]]:
    """Per year, the song that opened each show's labelled first set (W-0130). Segments are
    skipped; a show with no first-set label, or whose first-set opener is an unmatched name, is
    left out."""
    out: dict[int, Counter[str]] = {}
    for show in shows:
        rows = [
            p for p in show.plays if set_kind(p.set_label) == "first" and p.song not in non_song
        ]
        if rows and rows[0].song:
            out.setdefault(int(show.date[:4]), Counter())[rows[0].song] += 1
    return out


def set_break_handovers(
    shows: list[Show], non_song: frozenset[str]
) -> dict[tuple[str, str], tuple[int, float]]:
    """Set-one closer to set-two opener (W-0139): per pair, the shows and the count chance gives.

    A show counts when it has a set labelled first and one labelled second, each closing or
    opening with a matched song (segments skipped). Chance keeps each closer's and opener's
    count within its decade: expected = closers x openers / shows, summed over decades.
    """
    pairs: Counter[tuple[str, str]] = Counter()
    by_decade: dict[str, tuple[Counter[str], Counter[str], list[int]]] = {}
    for show in shows:
        one = [p for p in show.plays if set_kind(p.set_label) == "first" and p.song not in non_song]
        two = [
            p for p in show.plays if set_kind(p.set_label) == "second" and p.song not in non_song
        ]
        if not one or not two or not one[-1].song or not two[0].song:
            continue
        a, b = one[-1].song, two[0].song
        pairs[(a, b)] += 1
        closers, openers, n = by_decade.setdefault(show.date[:3], (Counter(), Counter(), [0]))
        closers[a] += 1
        openers[b] += 1
        n[0] += 1
    out = {}
    for (a, b), count in pairs.items():
        expected = sum(c[a] * o[b] / n[0] for c, o, n in by_decade.values())
        out[(a, b)] = (count, expected)
    return out
