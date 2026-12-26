"""Second-set flow (W-0088): the path through a second set, by decade.

A second set is a set whose label names the second set (see `set_kind`), not a partial one.
Its stages: the opener (first song), the song that led into Drums or Space, the song that
came out of them, and the closer (last song). Drums and Space are the segments `drums` and
`space`; the block runs from the first of them to the last, so songs inside it, such as a
jam, are left out of both sides.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from itertools import groupby

from src.showbook import Show
from src.transitions import set_kind

STAGES = ("opener", "into", "out", "closer")


@dataclass
class Flow:
    sets: int = 0
    with_drums: int = 0
    before: list[int] = field(default_factory=list)
    after: list[int] = field(default_factory=list)
    stages: dict[str, Counter[str]] = field(default_factory=lambda: {s: Counter() for s in STAGES})


def second_set_flow(
    shows: Sequence[Show], non_song: frozenset[str], drums_space: frozenset[str]
) -> dict[str, Flow]:
    out: dict[str, Flow] = {}
    for show in shows:
        for label, group in groupby(show.plays, key=lambda p: p.set_label):
            if set_kind(label) != "second" or "partial" in label.lower():
                continue
            rows = list(group)
            songs = [i for i, p in enumerate(rows) if p.song and p.song not in non_song]
            if not songs:
                continue
            flow = out.setdefault(f"{show.date[:3]}0s", Flow())
            flow.sets += 1
            flow.stages["opener"][rows[songs[0]].song] += 1
            flow.stages["closer"][rows[songs[-1]].song] += 1
            block = [i for i, p in enumerate(rows) if p.song in drums_space]
            if not block:
                continue
            flow.with_drums += 1
            before = [i for i in songs if i < block[0]]
            after = [i for i in songs if i > block[-1]]
            flow.before.append(len(before))
            flow.after.append(len(after))
            if before:
                flow.stages["into"][rows[before[-1]].song] += 1
            if after:
                flow.stages["out"][rows[after[0]].song] += 1
    return out
