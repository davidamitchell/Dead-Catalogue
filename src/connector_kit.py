"""Building blocks the core gives every connector (ADR-0019).

A connector writes only what is particular to its source. Everything that every
connector needs in the same way lives here, once: the shape of a dataset, recording
a skip, building fact rows, resolving a local dataset path, checking the reader and
merging partial datasets. This module names no source.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Mapping
from pathlib import Path
from typing import Any

from src.config import ConfigError
from src.connector import Kind, Period, ReadContext, ShowRef

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TABLES = ("facts", "setlists", "unattached")


def new_dataset(
    source_id: str, name: str, tables: Iterable[str] = DEFAULT_TABLES
) -> dict[str, Any]:
    """An empty dataset that names its source and holds one empty list per table."""
    return {"sources": [{"source_id": source_id, "name": name}], **{t: [] for t in tables}}


def unattached_row(source_id: str, show_date: str, reason: str, ref: str) -> dict[str, Any]:
    """A record a source holds that could not be attached to a show, and why."""
    return {"source_id": source_id, "source_ref": ref, "show_date": show_date, "reason": reason}


def labelled(source_id: str, skipped: Iterable[tuple[str, str]]) -> list[tuple[str, str]]:
    """Skip reasons prefixed with the source, as a month's skip list shows them."""
    return [(date, f"{source_id}: {reason}") for date, reason in skipped]


class Skips:
    """Records a skip once as an unattached row in the dataset and once as a dated reason."""

    def __init__(self, source_id: str, data: dict[str, Any]) -> None:
        self.source_id = source_id
        self.skipped: list[tuple[str, str]] = []
        self._data = data

    def record(self, show_date: str, reason: str, ref: str) -> None:
        self.skipped.append((show_date, reason))
        self._data["unattached"].append(unattached_row(self.source_id, show_date, reason, ref))

    def labelled(self) -> list[tuple[str, str]]:
        return labelled(self.source_id, self.skipped)


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def join_place(*parts: Any) -> str:
    """The parts that have text, joined as one place name."""
    return ", ".join(text for text in map(_text, parts) if text)


def show_facts(
    source_id: str, show_date: str, show_number: int, ref: str, fields: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """One fact row per field that has a value, in the order given."""
    key = {"show_date": show_date, "show_number": show_number}
    values = {field: _text(value) for field, value in fields.items()}
    return [
        {**key, "field": field, "value": value, "source_id": source_id, "source_ref": ref}
        for field, value in values.items()
        if value
    ]


def shows_by_date(shows: Iterable[ShowRef], period: Period) -> dict[str, list[ShowRef]]:
    """The shows of one period, grouped by date."""
    known: dict[str, list[ShowRef]] = {}
    for show in shows:
        if show.show_date.startswith(period.prefix):
            known.setdefault(show.show_date, []).append(show)
    return known


def local_path(source_id: str, options: Mapping[str, Any]) -> Path:
    """The dataset path an entry's `path` option names; relative paths start at the repository."""
    path = options.get("path")
    if not path:
        raise ConfigError(f"{source_id}: option 'path' is required")
    directory = Path(str(path))
    return directory if directory.is_absolute() else REPO_ROOT / directory


def require_reader(source_id: str, reader: str, *built: str) -> None:
    """Reject a reader the connector does not implement."""
    if reader not in built:
        raise ConfigError(f"{source_id}: the {reader} reader is not built yet")


def _frozen(value: Any) -> Hashable:
    if isinstance(value, dict):
        return frozenset((k, _frozen(v)) for k, v in value.items())
    if isinstance(value, list | tuple):
        return tuple(_frozen(v) for v in value)
    if isinstance(value, set | frozenset):
        return frozenset(_frozen(v) for v in value)
    return value  # type: ignore[no-any-return]


def merge_rows(into: dict[str, Any], part: dict[str, Any]) -> None:
    """Add the rows of `part` to `into` table by table, skipping any row already held."""
    for table, rows in part.items():
        held = into.setdefault(table, [])
        seen = {_frozen(row) for row in held}
        for row in rows:
            marker = _frozen(row)
            if marker not in seen:
                seen.add(marker)
                held.append(row)


class ShowsConnector:
    """Base for a connector that describes shows: it has no recordings to announce."""

    kind: Kind = "shows"

    def __init__(self, source_id: str) -> None:
        self.source_id = source_id

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        return set()
