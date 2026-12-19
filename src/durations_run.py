"""Collect song durations from archive.org (W-0090, ADR-0031).

For each show with a setlist, one month search lists the month's Grateful Dead recordings;
for each show, up to `MAX_TRIED` of that date's recordings are read (soundboards first) and
the one whose tracks time the most setlist songs is kept. Only durations are stored, never
recordings or audio. A show already in the shows file is not asked again, so a stopped run
resumes where it stopped.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import UTC, datetime
from itertools import groupby
from pathlib import Path
from urllib.parse import quote

from src.durations import Timed, match, tracks
from src.fetch import Fetcher, FetchError
from src.showbook import Show

SEARCH = (
    "https://archive.org/advancedsearch.php?q={q}&fl[]=identifier&fl[]=date&rows=2000&output=json"
)
FILES = "https://archive.org/metadata/{id}/files"
MAX_TRIED = 4
GOOD_ENOUGH = 0.8
DURATIONS = [
    "show_date",
    "show_number",
    "recording",
    "track",
    "position",
    "song_id",
    "seconds",
    "segue",
]
SHOWS = ["show_date", "show_number", "recording", "songs", "timed", "checked"]


def _month_recordings(fetcher: Fetcher, month: str) -> dict[str, list[str]]:
    q = quote(f"collection:GratefulDead AND date:[{month}-01 TO {month}-31]")
    body = json.loads(fetcher.get(SEARCH.format(q=q)).text)
    out: dict[str, list[str]] = {}
    for doc in body["response"]["docs"]:
        out.setdefault(str(doc.get("date", ""))[:10], []).append(doc["identifier"])
    for ids in out.values():
        ids.sort(key=lambda i: ("sbd" not in i.lower(), i))
    return out


# words in a recording's identifier that say which show of a date it holds
SHOW_WORDS = {1: ("early",), 2: ("late",)}


class IncompleteError(Exception):
    """A request failed, so the show is not marked checked and the next run asks again."""


def candidates(ids: list[str], show_number: int, shows_on_date: int) -> list[str]:
    """The recordings that can hold this show. On a date with more than one show, only a
    recording whose identifier names this show (early or late) is used, so one recording's
    tracks never time two shows."""
    if shows_on_date < 2:
        return ids
    words = SHOW_WORDS.get(show_number, ())
    return [i for i in ids if any(w in i.lower() for w in words)]


def _best(fetcher: Fetcher, ids: list[str], show: Show) -> tuple[str, list[Timed]]:
    setlist = [(i, p.song, p.name) for i, p in enumerate(show.plays, 1) if p.song]
    best: tuple[str, list[Timed]] = ("", [])
    for rid in ids[:MAX_TRIED]:
        try:
            files = json.loads(fetcher.get(FILES.format(id=quote(rid))).text).get("result", [])
        except (FetchError, ValueError) as exc:
            raise IncompleteError(rid) from exc
        timed = match(tracks(files), setlist)
        if len(timed) > len(best[1]):
            best = (rid, timed)
        if setlist and len(best[1]) >= GOOD_ENOUGH * len(setlist):
            break
    return best


def _done(path: Path) -> set[tuple[str, int]]:
    if not path.exists():
        return set()
    with path.open(newline="", encoding="utf-8") as f:
        return {(r["show_date"], int(r["show_number"])) for r in csv.DictReader(f)}


def collect(shows: list[Show], fetcher: Fetcher, out_dir: Path) -> tuple[int, int]:
    """Time every show not yet checked; return (shows checked now, shows timed now)."""
    durations, checked = out_dir / "durations.csv", out_dir / "duration_shows.csv"
    done = _done(checked)
    todo = [
        s for s in sorted(shows, key=lambda s: (s.date, s.number)) if (s.date, s.number) not in done
    ]
    asked = timed_shows = 0
    new_d, new_s = not durations.exists(), not checked.exists()
    with (
        durations.open("a", newline="", encoding="utf-8") as fd,
        checked.open("a", newline="", encoding="utf-8") as fs,
    ):
        wd, ws = csv.writer(fd), csv.writer(fs)
        if new_d:
            wd.writerow(DURATIONS)
        if new_s:
            ws.writerow(SHOWS)
        on_date = Counter(s.date for s in shows)
        for month, month_shows in groupby(todo, key=lambda s: s.date[:7]):
            try:
                found = _month_recordings(fetcher, month)
            except (FetchError, ValueError, KeyError):
                continue  # asked again on the next run
            for show in month_shows:
                ids = candidates(found.get(show.date, []), show.number, on_date[show.date])
                try:
                    rid, timed = _best(fetcher, ids, show)
                except IncompleteError:
                    continue  # asked again on the next run
                for t in timed:
                    wd.writerow(
                        [
                            show.date,
                            show.number,
                            rid,
                            t.track.name,
                            t.position,
                            t.song,
                            f"{t.track.seconds:.0f}",
                            int(t.track.segue),
                        ]
                    )
                songs = sum(1 for p in show.plays if p.song)
                ws.writerow(
                    [
                        show.date,
                        show.number,
                        rid,
                        songs,
                        len(timed),
                        datetime.now(UTC).date().isoformat(),
                    ]
                )
                fd.flush()
                fs.flush()
                asked += 1
                timed_shows += bool(timed)
    return asked, timed_shows
