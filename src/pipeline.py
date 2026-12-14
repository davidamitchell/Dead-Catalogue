"""Run the configured connectors for one month and merge their batches (ADR-0019).

This module knows the port (src/connector.py) and nothing about any source.
Connectors run in configured order, each seeing the shows of the ones before it.
"""

from __future__ import annotations

from typing import Any

from src.config import Config
from src.connector import Connector, Period, ReadContext, ShowRef, Stored
from src.dataset import merge_rows
from src.fetch import Fetcher


def build_month(
    fetcher: Fetcher,
    config: Config,
    connectors: list[Connector],
    year: int,
    month: int,
    stored: Stored,
) -> tuple[dict[str, Any], list[tuple[str, str]]]:
    """Read one month from every connector. Returns (dataset, skipped with reasons)."""
    period = Period(year, month)
    data: dict[str, Any] = {}
    skipped: list[tuple[str, str]] = []
    shows: list[ShowRef] = []
    for connector in connectors:
        batch = connector.read(period, ReadContext(fetcher, stored, list(shows)))
        merge_rows(data, batch.data)
        skipped += batch.skipped
        shows += batch.shows
    merge_rows(data, {"acts": [{"act_id": a.act_id, "name": a.name} for a in config.acts]})
    merge_rows(data, {"songs": config.songs})
    return data, skipped
