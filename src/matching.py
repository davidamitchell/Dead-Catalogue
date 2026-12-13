"""Show matching (W-0031): decide which event or events a source record belongs to.

The event key is date plus show number (ADR-0004). A source that has only a
date must be matched by evidence, in this order:

1. a shows connector links the record to one or more events (a source may list
   its recordings per show; one recording may span both shows of a day);
2. the date has exactly one known event;
3. the record's identifier names one show of a multi-show date ("early", "late").

Anything else is unattached with a reason. Records are never forced onto an event.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from src.config import CATALOGUE
from src.connector import ShowRef

LABEL_WORDS = {"early": "Early", "late": "Late"}
MATCHER_ID = CATALOGUE
MATCHER_SOURCE = {"source_id": MATCHER_ID, "name": "Catalogue matching rules"}


@dataclass(frozen=True)
class Decision:
    show_numbers: list[int]
    method: str


def attachment_fact(recording: dict[str, object], method: str) -> dict[str, object]:
    """The stored reason for one attachment decision."""
    return {
        "show_date": recording["show_date"],
        "show_number": recording["show_number"],
        "field": "recording_attachment",
        "value": f"{recording['recording_id']}: {method}",
        "source_id": MATCHER_ID,
        "source_ref": recording["source_ref"],
    }


def build_assigner(events: list[ShowRef], show_date: str) -> Callable[[str], Decision]:
    """Return assign(identifier) -> Decision for one date. Empty show_numbers means undecided."""
    on_date = sorted((e for e in events if e.show_date == show_date), key=lambda e: e.show_number)
    linked: dict[str, list[ShowRef]] = {}
    for e in on_date:
        for identifier in e.recording_ids:
            linked.setdefault(identifier, []).append(e)

    def assign(identifier: str) -> Decision:
        if identifier in linked:
            found = linked[identifier]
            return Decision(
                sorted({e.show_number for e in found}), f"linked by {found[0].source_id}"
            )
        if len(on_date) == 1:
            return Decision([on_date[0].show_number], "only event on the date")
        words = {w for w in re.split(r"[^a-z]+", identifier.lower()) if w in LABEL_WORDS}
        wanted = {LABEL_WORDS[w] for w in words}
        if len(wanted) == 1:
            matches = [e.show_number for e in on_date if e.label in wanted]
            if len(matches) == 1:
                return Decision(matches, f"label {next(iter(wanted)).lower()} in identifier")
        return Decision([], "undecided")

    return assign
