"""Fetch one month of shows live, build the database and data files under build/populate/.

Usage: populate.py [YEAR [MONTH ... | all]]  (default 1977 5)

Every configured act's public shows in the month come from jerrybase, with the
archive.org recordings for their dates matched to events. The committed `data/`
files are restored first (ADR-0011), so earlier months are kept. The new month is
loaded, written out, then loaded a second time to prove the files do not change.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import signal
import sqlite3
import sys
import time
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import httpx

from src import config
from src.batches import MARKER, partial_rows, resolve_run_id, run_batches
from src.db import LoadResult, connect, counts, load_dataset
from src.export import export_all, import_all
from src.fetch import Fetcher
from src.pipeline import build_month
from src.queries import per_decade
from src.recheck import stored_state
from src.registry import load_sources, make_connectors
from src.runlog import configure, event

COMMITTED = Path("data")
OUT = Path("build/populate")
log = logging.getLogger("populate")
CONTINUE = "continue"
UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"


def _digest(files: list[Path]) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def _load_all(conn: sqlite3.Connection, datasets: list[dict[str, Any]]) -> list[LoadResult]:
    return [load_dataset(conn, d) for d in datasets]


def main(argv: list[str]) -> int:
    first, _, last = (argv[0] if argv else "1977").partition("-")
    years = list(range(int(first), int(last or first) + 1))
    year = years[0]
    argv = argv if len(argv) > 1 else [str(year), "5"]
    rest = [m for m in argv[1:] if m]
    months = list(range(1, 13)) if rest == ["all"] else [int(m) for m in rest]
    out = OUT
    out.mkdir(parents=True, exist_ok=True)
    started = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    wanted = (
        os.environ.get("RUN_ID") or f"populate-{years[0]}-{years[-1]}-{'-'.join(map(str, months))}"
    )
    run_id = resolve_run_id(out, wanted, bool(os.environ.get("RESUME")))
    db = out / "catalogue.db"
    (out / CONTINUE).unlink(missing_ok=True)
    db.unlink(missing_ok=True)
    (out / "restart.db").unlink(missing_ok=True)
    conn = connect(db)
    datasets: list[dict[str, Any]] = []
    try:
        # resuming starts from the files an earlier run of the same id left behind
        source = out / "data" if os.environ.get("RESUME") and (out / "data").exists() else COMMITTED
        if source.exists():
            event(log, "restored", rows=import_all(conn, source), source=str(source))
        requests: Counter[str] = Counter()

        def count(response: httpx.Response) -> None:
            requests[response.request.url.host] += 1

        with httpx.Client(
            headers={"user-agent": UA}, timeout=30, event_hooks={"response": [count]}
        ) as client:
            fetcher = Fetcher(client, out / "_cache", reuse_for=3600.0)
            specs = load_sources()
            connectors = make_connectors(specs)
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
                data = {
                    **data,
                    "runs": [*data.get("runs", []), *partial_rows(run_id, key, skipped)],
                }
                datasets.append(data)
                event(log, "month", year=year, month=month, skipped=skipped)
                return data

            # written after every batch so a timeout keeps the batches already done
            report = run_batches(
                conn,
                run_id,
                [f"{y}-{m:02d}" for y in years for m in months],
                build,
                after_load=lambda key: export_all(conn, out / "data"),
                deadline=time.monotonic() + float(os.environ.get("BUDGET_MINUTES", "1e9")) * 60,
            )
            event(
                log,
                "signals",
                signals={h: sorted(v) for h, v in fetcher.signals.items()},
                requests=dict(requests),
            )
        if report.failed:
            export_all(conn, out / "data")
            event(
                log, "failed", level=logging.ERROR, reason="batches failed", batches=report.failed
            )
            return 1
        if report.stopped:
            # out of time, not failed: the workflow sees this file and starts the next leg
            (out / CONTINUE).write_text("more batches remain\n", encoding="utf-8")
            event(log, "continue", reason="time budget used", done=len(report.loaded))
            return 0
        # markers only serve a resume; a finished run no longer needs them
        with conn:
            conn.execute("DELETE FROM runs WHERE status = ?", (MARKER,))
        ledger = {
            "runs": [
                {
                    "run_id": run_id,
                    "started_at": started,
                    "finished_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "status": "ok",
                    "note": f"{years[0]}-{years[-1]} months {' '.join(map(str, months))}",
                }
            ]
        }
        datasets.append(ledger)
        load_dataset(conn, ledger)
        one = _digest(export_all(conn, out / "data"))
        _load_all(conn, datasets)
        two = _digest(export_all(conn, out / "data_rerun"))
        stats = per_decade(conn)
        (out / "queries.json").write_text(
            json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        # restart pass: a fresh database built only from the written files, then loaded again
        fresh = connect(out / "restart.db")
        try:
            import_all(fresh, out / "data")
            _load_all(fresh, datasets)
            three = _digest(export_all(fresh, out / "data_restart"))
            stats_again = per_decade(fresh)
        finally:
            fresh.close()
        event(log, "unattached", rows=conn.execute("SELECT * FROM unattached").fetchall())
        event(log, "counts", counts=str(counts(conn)))
    finally:
        conn.close()
    if one != two or one != three or stats != stats_again:
        event(
            log,
            "failed",
            level=logging.ERROR,
            reason="a rerun or a restart changed files or query results",
        )
        return 1
    event(log, "ok", result="rerun, restart-from-files and query results are identical")
    return 0


def _stop(signum: int, _frame: object) -> None:
    raise KeyboardInterrupt(f"signal {signum}")


def run(argv: list[str]) -> int:
    configure(OUT / "run.jsonl")
    # a cancelled job gets SIGTERM; raising lets the open batch roll back and the log finish
    signal.signal(signal.SIGTERM, _stop)
    try:
        return main(argv)
    except KeyboardInterrupt as exc:
        event(log, "interrupted", level=logging.ERROR, reason=str(exc) or "interrupt")
        return 130
    except Exception as exc:
        # the last line of the log says why the run stopped
        event(log, "failed", level=logging.ERROR, reason=f"{type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
