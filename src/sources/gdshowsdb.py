"""gdshowsdb connector: reads a pinned local copy of the jefmsmit/gdshowsdb dataset.

The dataset is one YAML file per year. Keys are `YYYY/MM/DD`, or `YYYY/MM/DD/N` when a
date has several shows; the order N is the dataset's own and is not our show number.
Sets carry no names, so they are labelled by order. This connector follows shows that
earlier connectors found: it attaches a setlist only where the date has one known show
and one show here, and reports every other case as skipped with a reason.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from src.connector import Batch, DateLevelRule, LayoutError, Period, ReadContext
from src.connector_kit import (
    ShowsConnector,
    Skips,
    join_place,
    local_path,
    new_dataset,
    require_reader,
    show_facts,
    shows_by_date,
)

SOURCE_NAME = "gdshowsdb (pinned local copy)"
KEY = re.compile(r"^(\d{4})/(\d{2})/(\d{2})(?:/(\d+))?$")


def _date_ref(date: str) -> str:
    return f"{date[:4]}.yaml {date}"


MULTI_SHOW_RULE = DateLevelRule(
    reason="several shows on the date; its numbering is not comparable", ref_for=_date_ref
)


def _load_year(directory: Path, year: int) -> dict[str, list[dict[str, Any]]] | None:
    """The year's shows grouped by ISO date, or None when the dataset has no such file."""
    path = directory / f"{year}.yaml"
    if not path.exists():
        return None
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not raw:
        raise LayoutError(f"gdshowsdb {path.name}: expected a mapping of dates to shows")
    by_date: dict[str, list[dict[str, Any]]] = {}
    for key, show in sorted(raw.items(), key=lambda kv: str(kv[0])):
        by_date.setdefault(_iso_date(path, key), []).append(_checked_show(path, key, show))
    return by_date


def _iso_date(path: Path, key: object) -> str:
    match = KEY.match(str(key))
    if match is None:
        raise LayoutError(f"gdshowsdb {path.name}: key {key!r} is not a show date")
    y, m, d, _ = match.groups()
    return f"{y}-{m}-{d}"


def _checked_show(path: Path, key: object, show: object) -> dict[str, Any]:
    if not isinstance(show, dict) or ":uuid" not in show:
        raise LayoutError(f"gdshowsdb {path.name}: show {key!r} has no :uuid")
    return show


def _song_name(item: dict[str, Any]) -> str:
    if ":name" not in item:
        raise LayoutError("gdshowsdb: a song has no :name")
    return str(item[":name"]).strip()


def _songs(show: dict[str, Any]) -> list[dict[str, Any]]:
    songs: list[dict[str, Any]] = []
    for number, a_set in enumerate(show.get(":sets") or [], start=1):
        for item in a_set.get(":songs") or []:
            songs.append(
                {
                    "set": f"Set {number}",
                    "position": len(songs) + 1,
                    "song": _song_name(item),
                    "segue": bool(item.get(":segued")),
                }
            )
    return songs


class GdshowsdbConnector(ShowsConnector):
    def __init__(self, source_id: str, directory: Path) -> None:
        super().__init__(source_id)
        self.directory = directory

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        data = new_dataset(self.source_id, SOURCE_NAME)
        skips = Skips(self.source_id, data)
        known = shows_by_date(ctx.shows, period)
        if not known:
            return Batch(data=data)
        by_date = _load_year(self.directory, period.year)

        for date, shows in sorted(known.items()):
            ref = _date_ref(date)
            ours = (by_date or {}).get(date, [])
            if by_date is None:
                skips.record(date, f"no file for {period.year}", ref)
            elif len(shows) != 1:
                skips.record(date, MULTI_SHOW_RULE.reason, ref)
            elif len(ours) != 1:
                skips.record(date, f"{len(ours)} shows on the date here", ref)
            else:
                self._attach(data, skips, date, shows[0].show_number, ours[0])
        return Batch(data=data, skipped=skips.labelled())

    def _attach(
        self, data: dict[str, Any], skips: Skips, date: str, number: int, show: dict[str, Any]
    ) -> None:
        ref = str(show[":uuid"])
        songs = _songs(show)
        if not songs:
            skips.record(date, "no songs", ref)
            return
        data["setlists"].append(
            {
                "show_date": date,
                "show_number": number,
                "source_id": self.source_id,
                "source_ref": ref,
                "songs": songs,
            }
        )
        fields = {
            "venue": show.get(":venue"),
            "location": join_place(show.get(":city"), show.get(":state")),
        }
        data["facts"] += show_facts(self.source_id, date, number, ref, fields)


def create(source_id: str, reader: str, options: dict[str, Any]) -> GdshowsdbConnector:
    require_reader(source_id, reader, "local")
    return GdshowsdbConnector(source_id, local_path(source_id, options))
