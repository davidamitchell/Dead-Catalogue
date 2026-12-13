"""Building blocks the core gives every connector (ADR-0019).

What a connector needs beyond the shape of its rows (those are in src/dataset.py): the base
class of a shows connector, a local dataset path from its options, grouping the shows it was
told about, and the reader check. This module names no source.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from src.config import ConfigError
from src.connector import Kind, Period, ReadContext, ShowRef

REPO_ROOT = Path(__file__).resolve().parent.parent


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
        names = " and ".join(built)
        noun = "reader is" if len(built) == 1 else "readers are"
        raise ConfigError(
            f"{source_id}: the {reader} reader is not built; only the {names} {noun} built"
        )


class ShowsConnector:
    """Base for a connector that describes shows: it has no recordings to announce."""

    kind: Kind = "shows"

    def __init__(self, source_id: str) -> None:
        self.source_id = source_id

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        return set()
