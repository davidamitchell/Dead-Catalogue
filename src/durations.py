"""Song durations from archive.org track listings (W-0090, ADR-0031).

Pure steps, so they test offline: read a recording's tracks from its metadata, and match the
tracks to a show's setlist. Fetching and storing live in `src/durations_run.py`.

Only the VBR MP3 derivatives are read: archive.org derives one for every recording, and their
`length` is reliable, while the `length` of some original formats (Shorten) is not.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from difflib import SequenceMatcher

MATCH_RATIO = 0.85  # siblings such as The Eleven and The Seven score 0.82 to 0.83
NOTE_MARKS = r"[*#%@^+~$]"
SEGUE_END = re.compile(rf"(->|>)\s*{NOTE_MARKS}*\s*$")
# a segue mark with a song after it: one track holding two songs
MEDLEY = re.compile(rf"(->|>)\s*{NOTE_MARKS}*\s*[a-z0-9]", re.IGNORECASE)


@dataclass(frozen=True)
class Track:
    name: str
    title: str
    seconds: float
    segue: bool


@dataclass(frozen=True)
class Timed:
    """One setlist row with the track that timed it."""

    position: int
    song: str
    track: Track


def _seconds(length: str) -> float | None:
    try:
        if ":" in length:
            total = 0.0
            for part in length.split(":"):
                total = total * 60 + float(part)
            return total
        return float(length)
    except ValueError:
        return None


def _natural(name: str) -> list[object]:
    """Sort key that puts t2 before t10."""
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", name.lower())]


def tracks(files: Sequence[dict[str, object]]) -> list[Track]:
    """The recording's timed tracks in file order, from its VBR MP3 files.

    Some recordings hold two MP3 copies of a track (`t01.mp3` and `t01_vbr.mp3`); only one
    is kept, so a track can never time two setlist rows.
    """
    out: list[Track] = []
    seen: set[str] = set()
    for f in sorted(files, key=lambda f: _natural(str(f.get("name", "")))):
        if f.get("format") != "VBR MP3":
            continue
        name = str(f.get("name", ""))
        base = re.sub(r"_vbr(?=\.mp3$)", "", name, flags=re.IGNORECASE)
        seconds = _seconds(str(f.get("length") or ""))
        title = str(f.get("title") or "")
        if seconds is None or not title or base in seen:
            continue
        seen.add(base)
        out.append(Track(name, title, seconds, bool(SEGUE_END.search(title))))
    return out


def clean(title: str) -> str:
    """A track or song title reduced to the song's name: no track number, date, segue mark,
    note mark or parenthetical."""
    t = title.lower().replace("&", " and ")
    t = re.sub(r"^\s*(gd)?\d{2,4}-\d{2}-\d{2}\S*\s*", "", t)  # "gd84-04-30 02 ..." or a date
    t = re.sub(
        r"^(d\d+)?t?\d{1,3}(\s*[-.):]\s*|\s+|(?=[a-z]))", "", t
    )  # "01 - ", "d1t02 ", "02Bertha"
    t = re.sub(r"^(encore|e)\s*:\s*", "", t)
    t = re.sub(r"\(.*?\)|\[.*?\]", "", t)
    t = re.sub(rf"(->|>|{NOTE_MARKS})", " ", t)
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", t).split())


def _alike(a: str, b: str) -> bool:
    a = re.sub(r"[^a-z0-9]+", "", a)
    b = re.sub(r"[^a-z0-9]+", "", b)
    return bool(a and b) and SequenceMatcher(None, a, b).ratio() >= MATCH_RATIO


def match(found: Sequence[Track], setlist: Sequence[tuple[int, str, str]]) -> list[Timed]:
    """Match tracks to setlist rows (position, song id, song name) in order.

    The pairing keeps both lists in show order and pairs as many tracks as it can (a longest
    common subsequence on names alike enough), so a recording of only the second set pairs
    its Drums with the second set's Drums, not an earlier one. Tracks pairing nothing (tuning,
    crowd) are skipped. A track holding two songs ("Dark Star>Eyes") times neither.
    """
    usable = [t for t in found if not MEDLEY.search(t.title.split(" - ", 1)[-1])]
    a = [clean(t.title) for t in usable]
    b = [clean(name) for _, _, name in setlist]
    alike = [[_alike(x, y) for y in b] for x in a]
    n, m = len(a), len(b)
    best = _lcs(alike)
    early = _walk(alike, best, n, m)
    late = [(n - 1 - x, m - 1 - y) for x, y in _walk(_flip(alike), _lcs(_flip(alike)), n, m)][::-1]

    # Both are longest pairings; keep the one spanning the fewest setlist rows, since a
    # recording's tracks are usually one unbroken stretch of the show.
    def span(pairs: list[tuple[int, int]]) -> int:
        return pairs[-1][1] - pairs[0][1] if pairs else 0

    chosen = late if span(late) < span(early) else early
    return [Timed(setlist[y][0], setlist[y][1], usable[x]) for x, y in chosen]


def _flip(alike: list[list[bool]]) -> list[list[bool]]:
    return [row[::-1] for row in alike[::-1]]


def _lcs(alike: list[list[bool]]) -> list[list[int]]:
    n = len(alike)
    m = len(alike[0]) if alike else 0
    best = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            pair = best[i + 1][j + 1] + 1 if alike[i][j] else 0
            best[i][j] = max(pair, best[i + 1][j], best[i][j + 1])
    return best


def _walk(alike: list[list[bool]], best: list[list[int]], n: int, m: int) -> list[tuple[int, int]]:
    """The longest pairing, taking each pair as early as it can be taken."""
    out: list[tuple[int, int]] = []
    i = j = 0
    while i < n and j < m:
        if alike[i][j] and best[i][j] == best[i + 1][j + 1] + 1:
            out.append((i, j))
            i, j = i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    return out
