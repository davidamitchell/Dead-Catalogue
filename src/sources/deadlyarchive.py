"""deadlyarchive connector: reads a pinned local copy of ednunezg/deadlyarchive-data.

Two CSV files are used. `shows.csv` has one row per date (venue, city, state) and
`setlists.csv` has one row per song with the date, a set name and a title. There is no
show number and no segue flag, and the `order` column is not reliable (it can hold
text), so songs are taken in file order. This connector follows shows that earlier
connectors found; it never creates a show.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from src.config import ConfigError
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

SOURCE_NAME = "deadlyarchive-data (pinned local copy)"
SET_NAMES = {"Set I": "Set 1", "Set II": "Set 2", "Set III": "Set 3"}
UNLABELLED = "Unlabelled set"


def _date_ref(date: str) -> str:
    return f"shows.csv {date}"


MULTI_SHOW_RULE = DateLevelRule(
    reason="several shows on the date; it has no show number", ref_for=_date_ref
)


SHOWS_COLUMNS = ("date", "venue", "city", "state")
SETLISTS_COLUMNS = ("show_date", "set_name", "title")


def _rows(path: Path, columns: tuple[str, ...]) -> list[dict[str, str]]:
    """The file's rows. Raises LayoutError when a column the connector reads is missing."""
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in columns if c not in (reader.fieldnames or [])]
        if missing:
            raise LayoutError(f"deadlyarchive {path.name}: missing columns {missing}")
        return list(reader)


class DeadlyarchiveConnector(ShowsConnector):
    def __init__(self, source_id: str, directory: Path) -> None:
        super().__init__(source_id)
        self.directory = directory
        self._shows: dict[str, list[dict[str, str]]] | None = None
        self._songs: dict[str, list[dict[str, Any]]] = {}

    def _load(self) -> dict[str, list[dict[str, str]]]:
        if self._shows is None:
            self._shows = {}
            for row in _rows(self.directory / "shows.csv", SHOWS_COLUMNS):
                self._shows.setdefault(row["date"], []).append(row)
            for row in _rows(self.directory / "setlists.csv", SETLISTS_COLUMNS):
                if row["show_date"] is None:  # a comment line such as "# not in shows yet"
                    continue
                songs = self._songs.setdefault(row["show_date"], [])
                songs.append(
                    {
                        "set": SET_NAMES.get(row["set_name"] or "", row["set_name"] or UNLABELLED),
                        "position": len(songs) + 1,
                        "song": row["title"].strip(),
                        "segue": False,
                    }
                )
        return self._shows

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        data = new_dataset(self.source_id, SOURCE_NAME)
        skips = Skips(self.source_id, data)
        known = shows_by_date(ctx.shows, period)
        if not known:
            return Batch(data=data)
        shows = self._load()

        for date, refs in sorted(known.items()):
            ours = shows.get(date, [])
            if len(refs) != 1:
                skips.record(date, MULTI_SHOW_RULE.reason, MULTI_SHOW_RULE.ref_for(date))
            elif len(ours) != 1:
                skips.record(date, f"{len(ours)} shows on the date here", _date_ref(date))
            else:
                self._attach(data, date, refs[0].show_number, ours[0])
        return Batch(data=data, skipped=skips.labelled())

    def _attach(self, data: dict[str, Any], date: str, number: int, show: dict[str, str]) -> None:
        key = {"show_date": date, "show_number": number}
        fields = {"venue": show["venue"], "location": join_place(show["city"], show["state"])}
        data["facts"] += show_facts(self.source_id, date, number, _date_ref(date), fields)
        songs = self._songs.get(date)
        if songs:
            data["setlists"].append(
                {
                    **key,
                    "source_id": self.source_id,
                    "source_ref": f"setlists.csv {date}",
                    "songs": songs,
                }
            )


def create(source_id: str, reader: str, options: dict[str, Any]) -> DeadlyarchiveConnector:
    require_reader(source_id, reader, "local")
    directory = local_path(source_id, options)
    if not (directory / "shows.csv").exists() or not (directory / "setlists.csv").exists():
        raise ConfigError(f"{source_id}: shows.csv and setlists.csv are needed in {directory}")
    return DeadlyarchiveConnector(source_id, directory)
