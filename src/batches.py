"""Resumable batches (W-0033, ADR-0023).

A batch is built, then loaded together with a completion marker in one
transaction, so a batch is either fully in the database with its marker or not
there at all. A batch that fails in a way it is meant to survive (a fetch failure or invalid
data) is recorded and the run goes on; any other exception is a programming
error and ends the run with its traceback. An interrupt
(Ctrl-C, SIGTERM turned into an exit) stops the run and keeps finished batches.
Markers belong to a run id: re-running with the same id skips finished batches
and retries the rest; a new id checks everything again.
"""

from __future__ import annotations

import logging
import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.connector import INCOMPLETE, LayoutError, NumberingChangedError, SongIdentity
from src.fetch import FetchError
from src.load import load_dataset
from src.runlog import event
from src.validate import DatasetError

log = logging.getLogger("batches")
MARKER = "batch"
SURVIVABLE = (
    FetchError,
    LayoutError,
    NumberingChangedError,
    DatasetError,
)  # a batch may fail like this and the run goes on


@dataclass
class BatchReport:
    loaded: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    failed: dict[str, str] = field(default_factory=dict)
    stopped: bool = False  # the deadline passed with batches still to do


def completed(conn: sqlite3.Connection, run_id: str) -> set[str]:
    """Batch keys this run id has already finished."""
    return {
        row[0]
        for row in conn.execute(
            "SELECT note FROM runs WHERE run_id = ? AND status = ?", (run_id, MARKER)
        )
    }


def run_batches(
    conn: sqlite3.Connection,
    run_id: str,
    keys: list[str],
    build: Callable[[str], dict[str, Any]],
    identity: SongIdentity,
    after_load: Callable[[str], None] | None = None,
    deadline: float | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> BatchReport:
    report = BatchReport()
    done = completed(conn, run_id)
    for key in keys:
        if key in done:
            report.skipped.append(key)
            event(log, "batch_skipped", batch=key)
            continue
        if deadline is not None and clock() >= deadline:
            report.stopped = True
            event(log, "deadline", batch=key)
            break
        try:
            data = build(key)
            # the marker rides in the batch's own transaction
            data = {**data, "runs": [*data.get("runs", []), _marker(run_id, key)]}
            load_dataset(conn, data, identity)
            if after_load:
                after_load(key)
        except SURVIVABLE as exc:
            reason = f"{type(exc).__name__}: {exc}"
            report.failed[key] = reason
            event(log, "batch_failed", level=logging.ERROR, batch=key, reason=reason)
            continue
        report.loaded.append(key)
        event(log, "batch_done", batch=key)
        event(
            log, "progress", batch=key, done=len(report.loaded) + len(report.skipped), of=len(keys)
        )
    return report


def clear_markers(conn: sqlite3.Connection) -> None:
    """Drop every batch marker. Markers only serve a resume; a finished run no longer needs them."""
    with conn:
        conn.execute("DELETE FROM runs WHERE status = ?", (MARKER,))


def run_row(
    run_id: str, started_at: str, finished_at: str, status: str, note: str
) -> dict[str, str]:
    """The ledger row for one run: status is ok, failed, cancelled or continued."""
    return {
        "run_id": run_id,
        "started_at": started_at,
        "finished_at": finished_at,
        "status": status,
        "note": note,
    }


def partial_rows(run_id: str, key: str, skipped: list[tuple[str, str]]) -> list[dict[str, str]]:
    """Ledger rows naming each source that gave nothing for a month, so a later run can refill it.

    Unlike batch markers these stay after the run finishes."""
    return [
        {
            "run_id": run_id,
            "started_at": key,
            "finished_at": key,
            "status": "partial",
            "note": reason.removeprefix(f"{INCOMPLETE}: "),
        }
        for _, reason in skipped
        if reason.startswith(f"{INCOMPLETE}: ")
    ]


def _marker(run_id: str, key: str) -> dict[str, str]:
    return {
        "run_id": run_id,
        "started_at": key,
        "finished_at": key,
        "status": MARKER,
        "note": key,
    }


def resolve_run_id(out_dir: Path, wanted: str, resuming: bool) -> str:
    """The run id to use. A resume keeps the id the first run recorded, so chained resumes still match."""
    out_dir.mkdir(parents=True, exist_ok=True)
    file = out_dir / "run_id.txt"
    run_id = file.read_text(encoding="utf-8").strip() if resuming and file.exists() else wanted
    file.write_text(run_id + "\n", encoding="utf-8")
    return run_id
