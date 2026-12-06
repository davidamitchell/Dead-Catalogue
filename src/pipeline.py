"""Build a dataset from live or saved responses, then load it (W-0013 slice).

Order matters: show-based sources are fetched first so recording-based sources
can be matched to events (src/matching.py). Every attachment decision is stored
as a fact so a later run can show why a recording sits where it does.
"""

from __future__ import annotations

from typing import Any

from src.fetch import Fetcher
from src.matching import build_assigner
from src.sources import archive_org, jerrybase

MATCHER_ID = "catalogue"


def _merge(into: dict[str, Any], part: dict[str, Any]) -> None:
    for key, rows in part.items():
        into.setdefault(key, [])
        for row in rows:
            if row not in into[key]:
                into[key].append(row)


def build_dataset(fetcher: Fetcher, event_ids: list[str]) -> dict[str, Any]:
    events = jerrybase.collect(fetcher, event_ids)
    data: dict[str, Any] = {}
    _merge(data, jerrybase.to_dataset(events))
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

        part = archive_org.collect(fetcher, show_date, decide)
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
