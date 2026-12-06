"""Build a dataset from live or saved responses, then load it (W-0013 slice).

Order matters: show-based sources are fetched first so recording-based sources
can be matched to events (src/matching.py). Every attachment decision is stored
as a fact so a later run can show why a recording sits where it does.
"""

from __future__ import annotations

from collections.abc import Collection, Container
from typing import Any

from src.config import Config
from src.fetch import Fetcher
from src.matching import build_assigner
from src.sources import archive_org, deadlists, jerrybase

MATCHER_ID = "catalogue"


def _merge(into: dict[str, Any], part: dict[str, Any]) -> None:
    for key, rows in part.items():
        into.setdefault(key, [])
        for row in rows:
            if row not in into[key]:
                into[key].append(row)


def build_month(
    fetcher: Fetcher,
    config: Config,
    year: int,
    month: int,
    *,
    archive_index: dict[str, list[str]] | None = None,
    known_recordings: Collection[str] = (),
    held_events: Collection[str] = (),
    held_shows: Container[tuple[str, int]] = (),
) -> tuple[dict[str, Any], list[tuple[str, str]]]:
    """Collect every configured act's shows in one month. Returns (dataset, skipped).

    Skipped rows (cancelled, private, no day) are returned with their reasons.
    """
    rows = jerrybase.parse_year(fetcher.get(jerrybase.year_url(year)).text)
    chosen, skipped = jerrybase.select_events(rows, config, f"{year:04d}-{month:02d}")
    acts = dict(chosen)
    data = build_dataset(
        fetcher,
        [
            event_id
            for event_id, _ in _pages_needed(chosen, archive_index, known_recordings, held_events)
        ],
        acts,
        archive_index=archive_index,
        known_recordings=known_recordings,
    )
    _merge(data, {"acts": [{"act_id": a.act_id, "name": a.name} for a in config.acts]})
    _merge(data, {"songs": config.songs})
    undated = [
        {
            "source_id": jerrybase.SOURCE_ID,
            "source_ref": jerrybase.event_url(event_id),
            "show_date": f"{year:04d}-{month:02d}",
            "reason": reason,
        }
        for event_id, reason in skipped
        if reason.startswith("date")
    ]
    _merge(data, {"unattached": undated})
    names = {a.act_id: a.name for a in config.acts}
    wanted = [(f"{i[:4]}-{i[4:6]}-{i[6:8]}", int(i[-2:]), names.get(act, "")) for i, act in chosen]
    part, not_added = deadlists.collect(fetcher, year, wanted, held_shows)
    _merge(data, part)
    skipped += [(date, f"deadlists: {reason}") for date, reason in not_added]
    return data, skipped


def _pages_needed(
    chosen: list[tuple[str, str]],
    archive_index: dict[str, list[str]] | None,
    known_recordings: Collection[str],
    held_events: Collection[str],
) -> list[tuple[str, str]]:
    """Leave out a stored event page unless a recording new to its date needs matching.

    Without a year index every event is needed: matching cannot tell what is new.
    """
    if archive_index is None:
        return chosen
    new_dates = {
        d for d, ids in archive_index.items() if any(i not in known_recordings for i in ids)
    }
    return [
        (i, act)
        for i, act in chosen
        if i not in held_events or f"{i[:4]}-{i[4:6]}-{i[6:8]}" in new_dates
    ]


def build_dataset(
    fetcher: Fetcher,
    event_ids: list[str],
    acts: dict[str, str] | None = None,
    *,
    archive_index: dict[str, list[str]] | None = None,
    known_recordings: Collection[str] = (),
) -> dict[str, Any]:
    """Fetch what is not already held: `archive_index` replaces the per-date archive.org
    search, and a recording in `known_recordings` is not requested again."""
    events = jerrybase.collect(fetcher, event_ids)
    data: dict[str, Any] = {}
    _merge(data, jerrybase.to_dataset(events, acts))
    _merge(data, {"sources": [{"source_id": MATCHER_ID, "name": "Catalogue matching rules"}]})
    for show_date in sorted({e.show_date for e in events}):
        assign = build_assigner(events, show_date)
        reasons: dict[str, str] = {}

        def decide(
            identifier: str, assign: Any = assign, reasons: dict[str, str] = reasons
        ) -> list[int]:
            decision = assign(identifier)
            reasons[identifier] = decision.method
            return list(decision.show_numbers)

        part = archive_org.collect(
            fetcher,
            show_date,
            decide,
            identifiers=None if archive_index is None else archive_index.get(show_date, []),
            known=known_recordings,
        )
        for rec in part["recordings"]:
            part.setdefault("facts", []).append(
                {
                    "show_date": rec["show_date"],
                    "show_number": rec["show_number"],
                    "field": "recording_attachment",
                    "value": f"{rec['recording_id']}: {reasons[rec['recording_id']]}",
                    "source_id": MATCHER_ID,
                    "source_ref": rec["source_ref"],
                }
            )
        for row in part["unattached"]:
            ident = row["source_ref"].rsplit("/", 1)[-1]
            row["reason"] = (
                f"{reasons.get(ident, 'undecided')} ({len(events)} jerrybase events loaded)"
            )
        _merge(data, part)
    return data
