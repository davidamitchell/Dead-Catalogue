"""Validation of the dataset a connector hands to the store.

A dataset is checked whole before anything is written, so a bad record loads nothing.
The checks are about shape only: required keys, types, dates and show numbers. Rules
that depend on what is already stored are the loader's (src/load.py).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any


class DatasetError(ValueError):
    """Raised when an input dataset is malformed. Nothing is loaded."""


@dataclass(frozen=True)
class CheckedDataset:
    """What the loader needs beyond the dataset itself, worked out while checking it."""

    events: set[tuple[str, int]]
    acts_by_event: dict[tuple[str, int], str]
    setlists: list[tuple[dict[str, Any], list[dict[str, Any]]]]


def check_dataset(data: dict[str, Any]) -> CheckedDataset:
    """Check every record of ``data``; raise `DatasetError` on the first malformed one."""
    sources = data.get("sources", [])
    facts = data.get("facts", [])
    recordings = data.get("recordings", [])

    for s in sources:
        _require(s, ("source_id", "name"), "source")
        _text(s, "source_id", "source")
        _text(s, "name", "source")
    events: set[tuple[str, int]] = set()
    for f in facts:
        _require(
            f, ("show_date", "show_number", "field", "value", "source_id", "source_ref"), "fact"
        )
        events.add(_event_key(f, "fact"))
        for key in ("field", "value", "source_id", "source_ref"):
            _text(f, key, "fact")
    for r in recordings:
        _require(
            r, ("source_id", "recording_id", "show_date", "show_number", "source_ref"), "recording"
        )
        events.add(_event_key(r, "recording"))
        for key in ("source_id", "recording_id", "source_ref"):
            _text(r, key, "recording")
    acts_by_event: dict[tuple[str, int], str] = {}
    for rf in data.get("recording_facts", []):
        _require(
            rf, ("source_id", "recording_id", "field", "value", "source_ref"), "recording fact"
        )
        for key in ("source_id", "recording_id", "field", "value", "source_ref"):
            _text(rf, key, "recording fact")
    for e in data.get("events", []):
        _require(e, ("show_date", "show_number"), "event")
        ekey = _event_key(e, "event")
        events.add(ekey)
        if "act_id" in e:
            act = _text(e, "act_id", "event")
            if acts_by_event.setdefault(ekey, act) != act:
                raise DatasetError(f"event has two acts: {e!r}")
    setlists = data.get("setlists", [])
    checked = [(sl, _check_setlist(sl)) for sl in setlists]
    for sl, _ in checked:
        events.add(_event_key(sl, "setlist"))
    for a in data.get("acts", []):
        _require(a, ("act_id", "name"), "act")
        _text(a, "act_id", "act")
        _text(a, "name", "act")
    for sg in data.get("songs", []):
        _require(sg, ("song_id", "name"), "song")
        _text(sg, "song_id", "song")
        _text(sg, "name", "song")
    for r in data.get("runs", []):
        _require(r, ("run_id", "started_at", "finished_at", "status", "note"), "run")
        for key in ("run_id", "started_at", "finished_at", "status"):
            _text(r, key, "run")
        if not isinstance(r["note"], str):
            raise DatasetError(f"run has an invalid note: {r!r}")
    for u in data.get("unattached", []):
        _require(u, ("source_id", "source_ref", "show_date", "reason"), "unattached record")
        for key in ("source_id", "source_ref", "show_date", "reason"):
            _text(u, key, "unattached record")

    return CheckedDataset(events, acts_by_event, checked)


def _check_setlist(setlist: dict[str, Any]) -> list[dict[str, Any]]:
    _require(setlist, ("show_date", "show_number", "source_id", "source_ref", "songs"), "setlist")
    _event_key(setlist, "setlist")
    for key in ("source_id", "source_ref"):
        _text(setlist, key, "setlist")
    songs = setlist["songs"]
    if not isinstance(songs, list) or not songs:
        raise DatasetError(f"setlist has no songs: {setlist!r}")
    clean = []
    for song in songs:
        _require(song, ("set", "position", "song"), "setlist song")
        _text(song, "set", "setlist song")
        _text(song, "song", "setlist song")
        position = song["position"]
        if isinstance(position, bool) or not isinstance(position, int) or position < 1:
            raise DatasetError(f"setlist song has an invalid position: {song!r}")
        segue = song.get("segue", False)
        if not isinstance(segue, bool):
            raise DatasetError(f"setlist song has an invalid segue: {song!r}")
        ref = song.get("source_song_ref", "")
        if not isinstance(ref, str):
            raise DatasetError(f"setlist song has an invalid source_song_ref: {song!r}")
        clean.append(
            {
                "set": song["set"],
                "position": position,
                "song": song["song"],
                "segue": segue,
                "source_song_ref": ref,
            }
        )
    if len({c["position"] for c in clean}) != len(clean):
        raise DatasetError(f"setlist repeats a position: {setlist!r}")
    return sorted(clean, key=lambda c: c["position"])


def _require(record: dict[str, Any], keys: tuple[str, ...], kind: str) -> None:
    missing = [k for k in keys if k not in record]
    if missing:
        raise DatasetError(f"{kind} is missing {', '.join(missing)}: {record!r}")


def _event_key(record: dict[str, Any], kind: str) -> tuple[str, int]:
    show_date = record["show_date"]
    show_number = record["show_number"]
    try:
        date.fromisoformat(show_date)
    except (TypeError, ValueError) as exc:
        raise DatasetError(f"{kind} has an invalid show_date: {record!r}") from exc
    if isinstance(show_number, bool) or not isinstance(show_number, int) or show_number < 1:
        raise DatasetError(f"{kind} has an invalid show_number: {record!r}")
    return show_date, show_number


def _text(record: dict[str, Any], key: str, kind: str) -> str:
    value = record[key]
    if not isinstance(value, str) or not value:
        raise DatasetError(f"{kind} has an invalid {key}: {record!r}")
    return value
