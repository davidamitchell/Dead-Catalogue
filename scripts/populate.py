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
import sqlite3
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

import httpx

from src import config
from src.db import LoadResult, connect, counts, load_dataset
from src.export import export_all, import_all
from src.fetch import Fetcher
from src.pipeline import build_month
from src.queries import per_decade
from src.recheck import held_pages
from src.sources import archive_org

COMMITTED = Path("data")
UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"


def _digest(files: list[Path]) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def _load_all(conn: sqlite3.Connection, datasets: list[dict[str, Any]]) -> list[LoadResult]:
    return [load_dataset(conn, d) for d in datasets]


def main(argv: list[str]) -> int:
    year = int(argv[0]) if argv else 1977
    argv = argv if len(argv) > 1 else [str(year), "5"]
    rest = [m for m in argv[1:] if m]
    months = list(range(1, 13)) if rest == ["all"] else [int(m) for m in rest]
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = Path("build/populate")
    out.mkdir(parents=True, exist_ok=True)
    db = out / "catalogue.db"
    db.unlink(missing_ok=True)
    (out / "restart.db").unlink(missing_ok=True)
    conn = connect(db)
    datasets: list[dict[str, Any]] = []
    try:
        if COMMITTED.exists():
            print(f"restored {import_all(conn, COMMITTED)} rows from {COMMITTED}/")
        requests: Counter[str] = Counter()

        def count(response: httpx.Response) -> None:
            requests[response.request.url.host] += 1

        with httpx.Client(
            headers={"user-agent": UA}, timeout=30, event_hooks={"response": [count]}
        ) as client:
            fetcher = Fetcher(client, out / "_cache", reuse_for=3600.0)
            # one archive.org search for the year, and no metadata request for a stored recording
            index = archive_org.search_year(fetcher, year)
            known = {
                r[0]
                for r in conn.execute(
                    "SELECT recording_id FROM recordings WHERE source_id = 'archive_org'"
                )
            }
            print(
                f"archive.org year index: {sum(map(len, index.values()))} items, {len(known)} stored"
            )
            weeks = config.load().recheck_weeks
            for month in months:
                held_events, held_shows = held_pages(conn, date.today(), weeks)
                data, skipped = build_month(
                    fetcher,
                    config.load(),
                    year,
                    month,
                    archive_index=index,
                    known_recordings=known,
                    held_events=held_events,
                    held_shows=held_shows,
                )
                datasets.append(data)
                result = load_dataset(conn, data)
                # written after every month so a timeout keeps the months already done
                export_all(conn, out / "data")
                print(f"{year}-{month:02d}: skipped {skipped}")
                print(f"{year}-{month:02d}: {result}")
            print(f"requests-signals: {dict(fetcher.signals)}")
            print(f"requests made: {dict(requests)}")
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
        print(f"unattached: {conn.execute('SELECT * FROM unattached').fetchall()}")
        print(f"counts: {counts(conn)}")
    finally:
        conn.close()
    if one != two or one != three or stats != stats_again:
        print("FAIL: a rerun or a restart changed files or query results", file=sys.stderr)
        return 1
    print("OK: rerun, restart-from-files and query results are identical")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
