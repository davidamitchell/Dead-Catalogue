"""Fetch the slice's shows live, build the database and exports under build/populate/.

Thin vertical slice: three jerrybase events plus the archive.org recordings for
their dates, matched to events, loaded, exported, and loaded a second time to
prove the exports do not change.
"""

from __future__ import annotations

import hashlib
import logging
import sys
from pathlib import Path

import httpx

from src.db import connect, counts, load_dataset
from src.export import export_all
from src.fetch import Fetcher
from src.pipeline import build_dataset

UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"
EVENTS = ["19700214-01", "19700214-02", "19770508-01"]


def _digest(files: list[Path]) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = Path("build/populate")
    out.mkdir(parents=True, exist_ok=True)
    with httpx.Client(headers={"user-agent": UA}, timeout=30) as client:
        fetcher = Fetcher(client, out / "_cache")
        data = build_dataset(fetcher, EVENTS)
    db = out / "catalogue.db"
    db.unlink(missing_ok=True)
    conn = connect(db)
    try:
        first = load_dataset(conn, data)
        one = _digest(export_all(conn, out / "exports"))
        second = load_dataset(conn, data)
        two = _digest(export_all(conn, out / "exports_rerun"))
        print(first)
        print(f"unattached: {conn.execute('SELECT * FROM unattached').fetchall()}")
        print(f"counts: {counts(conn)}")
    finally:
        conn.close()
    if first != second or one != two:
        print("FAIL: second load changed rows or exports", file=sys.stderr)
        return 1
    print("OK: second load gave identical rows and exports")
    return 0


if __name__ == "__main__":
    sys.exit(main())
