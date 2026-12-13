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
from src.connector import Batch, DateLevelRule, Kind, LayoutError, Period, ReadContext, ShowRef

SOURCE_NAME = "deadlyarchive-data (pinned local copy)"
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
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


class DeadlyarchiveConnector:
    kind: Kind = "shows"

    def __init__(self, source_id: str, directory: Path) -> None:
        self.source_id = source_id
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

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        return set()

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        data: dict[str, Any] = {
            "sources": [{"source_id": self.source_id, "name": SOURCE_NAME}],
            "facts": [],
            "setlists": [],
            "unattached": [],
        }
        skipped: list[tuple[str, str]] = []
        known: dict[str, list[ShowRef]] = {}
        for show in ctx.shows:
            if show.show_date.startswith(period.prefix):
                known.setdefault(show.show_date, []).append(show)
        if not known:
            return Batch(data=data)
        shows = self._load()

        def skip(date: str, reason: str, ref: str) -> None:
            skipped.append((date, f"{self.source_id}: {reason}"))
            data["unattached"].append(
                {
                    "source_id": self.source_id,
                    "source_ref": ref,
                    "show_date": date,
                    "reason": reason,
                }
            )

        for date, refs in sorted(known.items()):
            ours = shows.get(date, [])
            if len(refs) != 1:
                skip(date, MULTI_SHOW_RULE.reason, MULTI_SHOW_RULE.ref_for(date))
            elif len(ours) != 1:
                skip(date, f"{len(ours)} shows on the date here", _date_ref(date))
            else:
                self._attach(data, date, refs[0].show_number, ours[0])
        return Batch(data=data, skipped=skipped)

    def _attach(self, data: dict[str, Any], date: str, number: int, show: dict[str, str]) -> None:
        key = {"show_date": date, "show_number": number}
        place = ", ".join(p.strip() for p in (show["city"], show["state"]) if p.strip())
        ref = _date_ref(date)
        for name, value in (("venue", show["venue"].strip()), ("location", place)):
            if value:
                data["facts"].append(
                    {
                        **key,
                        "field": name,
                        "value": value,
                        "source_id": self.source_id,
                        "source_ref": ref,
                    }
                )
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
    if reader != "local":
        raise ConfigError(f"{source_id}: this dataset is only available through the local reader")
    path = options.get("path")
    if not path:
        raise ConfigError(f"{source_id}: option 'path' is required")
    directory = Path(str(path))
    if not directory.is_absolute():
        directory = REPO_ROOT / directory
    if not (directory / "shows.csv").exists() or not (directory / "setlists.csv").exists():
        raise ConfigError(f"{source_id}: shows.csv and setlists.csv are needed in {directory}")
    return DeadlyarchiveConnector(source_id, directory)
