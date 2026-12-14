"""Orchestrate one populate run: restore, fetch and load batches, then verify (ADR-0011, ADR-0023).

`scripts/populate.py` parses arguments and calls `populate`. Each step below does one
thing; `populate` reads as the sequence.
"""

from __future__ import annotations

import json
import logging
import sqlite3
import time
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import httpx

from src import config
from src.batches import (
    BatchReport,
    clear_markers,
    partial_rows,
    resolve_run_id,
    run_batches,
    run_row,
)
from src.connector import SongIdentity
from src.export import export_all, import_all
from src.fetch import Fetcher
from src.load import counts, load_dataset
from src.pipeline import build_month
from src.queries import per_decade
from src.recheck import stored_state
from src.registry import load_sources, make_connectors, song_identity
from src.runlog import event
from src.runplan import RunSettings, Selection
from src.schema import connect
from src.verify import reload_and_compare, restart_from_files

log = logging.getLogger("populate")
CONTINUE = "continue"
UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"
TIMESTAMP = "%Y-%m-%dT%H:%M:%SZ"


def _now() -> str:
    return datetime.now(UTC).strftime(TIMESTAMP)


def prepare_workspace(out: Path) -> Path:
    """Create the output folder and clear what an earlier run left that must not carry over."""
    out.mkdir(parents=True, exist_ok=True)
    db = out / "catalogue.db"
    (out / CONTINUE).unlink(missing_ok=True)
    db.unlink(missing_ok=True)
    (out / "restart.db").unlink(missing_ok=True)
    return db


def restore(
    conn: sqlite3.Connection, out: Path, committed: Path, resume: bool, identity: SongIdentity
) -> None:
    """Start from the committed files, or from this run's own files when resuming."""
    source = out / "data" if resume and (out / "data").exists() else committed
    if source.exists():
        event(log, "restored", rows=import_all(conn, source, identity), source=str(source))


def fetch_and_load(
    conn: sqlite3.Connection,
    out: Path,
    run_id: str,
    selection: Selection,
    settings: RunSettings,
    datasets: list[dict[str, Any]],
    identity: SongIdentity,
) -> BatchReport:
    """Build and load each month. Exports are rewritten after every batch so a timeout keeps them."""
    requests: Counter[str] = Counter()

    def count(response: httpx.Response) -> None:
        requests[response.request.url.host] += 1

    with httpx.Client(
        headers={"user-agent": UA}, timeout=30, event_hooks={"response": [count]}
    ) as client:
        fetcher = Fetcher(client, out / "_cache", reuse_for=3600.0)
        specs = load_sources()
        connectors = make_connectors(specs, {a.act_id: a.name for a in config.load().acts})
        weeks_by_source = {x.id: x.recheck_weeks for x in specs if x.recheck_weeks}
        weeks = config.load().recheck_weeks

        def build(key: str) -> dict[str, Any]:
            year, month = int(key[:4]), int(key[5:])
            data, skipped = build_month(
                fetcher,
                config.load(),
                connectors,
                year,
                month,
                stored_state(conn, date.today(), weeks, weeks_by_source),
            )
            data = {**data, "runs": [*data.get("runs", []), *partial_rows(run_id, key, skipped)]}
            datasets.append(data)
            event(log, "month", year=year, month=month, skipped=skipped)
            return data

        report = run_batches(
            conn,
            run_id,
            selection.batch_keys(),
            build,
            identity,
            after_load=lambda key: _write_exports(conn, out),
            deadline=settings.deadline(time.monotonic),
        )
        event(
            log,
            "signals",
            signals={h: sorted(v) for h, v in fetcher.signals.items()},
            requests=dict(requests),
        )
    return report


def _write_exports(conn: sqlite3.Connection, out: Path) -> None:
    export_all(conn, out / "data")


def record_run(
    conn: sqlite3.Connection,
    row: dict[str, str],
    datasets: list[dict[str, Any]],
    identity: SongIdentity,
) -> None:
    ledger = {"runs": [row]}
    datasets.append(ledger)
    load_dataset(conn, ledger, identity)


def ledger_note(selection: Selection, chain_id: str, ledger_id: str, url: str | None) -> str:
    """What the run was asked to do, the chain it continues, and where its log is."""
    parts = [selection.describe()]
    if chain_id != ledger_id:
        parts.append(f"chain {chain_id}")
    if url:
        parts.append(url)
    return "; ".join(parts)


def write_stats(out: Path, stats: Any) -> None:
    (out / "queries.json").write_text(
        json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def verify_repeatable(
    conn: sqlite3.Connection, out: Path, datasets: list[dict[str, Any]], identity: SongIdentity
) -> bool:
    """Reload and restart from files must change neither exports nor query results."""
    reload = reload_and_compare(conn, datasets, identity, out / "data", out / "data_rerun")
    stats = per_decade(conn)
    write_stats(out, stats)
    restart = restart_from_files(
        out / "restart.db", out / "data", datasets, identity, out / "data_restart"
    )
    event(log, "unattached", rows=conn.execute("SELECT * FROM unattached").fetchall())
    event(log, "counts", counts=str(counts(conn)))
    return reload.identical and reload.before == restart.digest and stats == restart.stats


def populate(selection: Selection, settings: RunSettings, out: Path, committed: Path) -> int:
    """Run one populate. Returns the exit status.

    Every run that gets past the restore leaves one ledger row in the exports, whether it
    finishes, fails, stops for time or is interrupted; a crash or interrupt is re-raised."""
    started = _now()
    chain_id = resolve_run_id(out, settings.run_id or selection.default_run_id(), settings.resume)
    ledger_id = settings.ledger_id(chain_id)
    note = ledger_note(selection, chain_id, ledger_id, settings.run_url)
    conn = connect(prepare_workspace(out))
    datasets: list[dict[str, Any]] = []
    identity = song_identity(load_sources())

    def row(status: str) -> dict[str, str]:
        return run_row(ledger_id, started, _now(), status, note)

    def leave_row(status: str) -> None:
        # a run that did not finish still publishes its months and says how it ended
        record_run(conn, row(status), datasets, identity)
        _write_exports(conn, out)

    try:
        # a failed restore has loaded nothing, and exports now would replace the committed files
        restore(conn, out, committed, settings.resume, identity)
        try:
            report = fetch_and_load(conn, out, chain_id, selection, settings, datasets, identity)
            if report.failed:
                leave_row("failed")
                event(
                    log,
                    "failed",
                    level=logging.ERROR,
                    reason="batches failed",
                    batches=report.failed,
                )
                return 1
            if report.stopped:
                # out of time, not failed: the workflow sees this file and starts the next leg
                leave_row("continued")
                (out / CONTINUE).write_text("more batches remain\n", encoding="utf-8")
                event(log, "continue", reason="time budget used", done=len(report.loaded))
                return 0
            clear_markers(conn)
            record_run(conn, row("ok"), datasets, identity)
            repeatable = verify_repeatable(conn, out, datasets, identity)
        except KeyboardInterrupt:
            leave_row("cancelled")
            raise
        except Exception:
            leave_row("failed")
            raise
    finally:
        conn.close()
    if not repeatable:
        event(
            log,
            "failed",
            level=logging.ERROR,
            reason="a rerun or a restart changed files or query results",
        )
        return 1
    event(log, "ok", result="rerun, restart-from-files and query results are identical")
    return 0
