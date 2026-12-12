"""Run the configured connectors for one month and merge their batches (ADR-0019).

This module knows the port (src/connector.py) and nothing about any source.
Shows connectors run first, in configured order, each seeing the shows of the
ones before it. Recordings connectors run after, seeing every show, so they can
be matched to events (src/matching.py).
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from src.config import Config
from src.connector import Connector, Period, ReadContext, ShowRef, Stored
from src.fetch import Fetcher


def _merge(into: dict[str, Any], part: dict[str, Any]) -> None:
    for key, rows in part.items():
        into.setdefault(key, [])
        for row in rows:
            if row not in into[key]:
                into[key].append(row)


def _attach_dates(
    recorders: list[Connector], period: Period, ctx: ReadContext
) -> frozenset[str] | None:
    dates: set[str] = set()
    for connector in recorders:
        found = connector.new_dates(period, ctx)
        if found is None:
            return None
        dates |= found
    return frozenset(dates)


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
    shows_from = [c for c in connectors if c.kind == "shows"]
    recorders = [c for c in connectors if c.kind == "recordings"]
    ctx = ReadContext(fetcher, config, stored)
    ctx = replace(ctx, attach_dates=_attach_dates(recorders, period, ctx))
    data: dict[str, Any] = {}
    skipped: list[tuple[str, str]] = []
    shows: list[ShowRef] = []
    for connector in shows_from + recorders:
        batch = connector.read(period, replace(ctx, shows=list(shows)))
        _merge(data, batch.data)
        skipped += batch.skipped
        shows += batch.shows
    _merge(data, {"acts": [{"act_id": a.act_id, "name": a.name} for a in config.acts]})
    _merge(data, {"songs": config.songs})
    return data, skipped
