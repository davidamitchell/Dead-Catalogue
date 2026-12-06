"""Fetch one month of shows live, build the database and data files under build/populate/.

Usage: populate.py [YEAR MONTH]  (default 1977 5)

Every configured act's public shows in the month come from jerrybase, with the
archive.org recordings for their dates matched to events. The committed `data/`
files are restored first (ADR-0011), so earlier months are kept. The new month is
loaded, written out, then loaded a second time to prove the files do not change.
"""

from __future__ import annotations

import hashlib
import json
import logging
import sys
from pathlib import Path

import httpx

from src import config
from src.db import connect, counts, load_dataset
from src.export import export_all, import_all
from src.fetch import Fetcher
from src.pipeline import build_month
from src.queries import per_decade

COMMITTED = Path("data")
UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"


def _digest(files: list[Path]) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def main(argv: list[str]) -> int:
    year, month = (int(argv[0]), int(argv[1])) if len(argv) == 2 else (1977, 5)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = Path("build/populate")
    out.mkdir(parents=True, exist_ok=True)
    with httpx.Client(headers={"user-agent": UA}, timeout=30) as client:
        fetcher = Fetcher(client, out / "_cache")
        data, skipped = build_month(fetcher, config.load(), year, month)
        print(f"requests-signals: {dict(fetcher.signals)}")
        print(f"skipped: {skipped}")
    db = out / "catalogue.db"
    db.unlink(missing_ok=True)
    (out / "restart.db").unlink(missing_ok=True)
    conn = connect(db)
    try:
        if COMMITTED.exists():
            print(f"restored {import_all(conn, COMMITTED)} rows from {COMMITTED}/")
        first = load_dataset(conn, data)
        one = _digest(export_all(conn, out / "data"))
        second = load_dataset(conn, data)
        two = _digest(export_all(conn, out / "data_rerun"))
        stats = per_decade(conn)
        (out / "queries.json").write_text(
            json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        # restart pass: a fresh database built only from the written files, then loaded again
        fresh = connect(out / "restart.db")
        try:
            import_all(fresh, out / "data")
            load_dataset(fresh, data)
            three = _digest(export_all(fresh, out / "data_restart"))
            stats_again = per_decade(fresh)
        finally:
            fresh.close()
        print(first)
        print(
            "per date:",
            conn.execute(
                "SELECT show_date, show_number, "
                "(SELECT COUNT(DISTINCT recording_id) FROM recordings r WHERE r.show_date = e.show_date "
                "AND r.show_number = e.show_number AND r.source_id = 'archive_org'), "
                "(SELECT COUNT(*) FROM performances p WHERE p.show_date = e.show_date "
                "AND p.show_number = e.show_number) FROM events e ORDER BY 1, 2"
            ).fetchall(),
        )
        print(f"unattached: {conn.execute('SELECT * FROM unattached').fetchall()}")
        print(f"counts: {counts(conn)}")
    finally:
        conn.close()
    if first != second or one != two or one != three or stats != stats_again:
        print("FAIL: a rerun or a restart changed rows, files or query results", file=sys.stderr)
        return 1
    print("OK: rerun, restart-from-files and query results are identical")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
