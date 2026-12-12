"""Deterministic CSV and JSON export, and the reverse load.

Rows are sorted by every column, columns have a fixed order, and files use LF
line endings, so identical data produces byte-identical files.
"""

from __future__ import annotations

import csv
import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import IO

from src.db import TABLES, assign_event_ids, rebuild_conflicts, record_lookup
from src.songs import resolve_songs


def table_rows(conn: sqlite3.Connection, table: str) -> tuple[list[str], list[tuple[object, ...]]]:
    cursor = conn.execute(f"SELECT * FROM {table}")
    columns = [d[0] for d in cursor.description]
    order = ", ".join(str(i + 1) for i in range(len(columns)))
    rows = conn.execute(f"SELECT * FROM {table} ORDER BY {order}").fetchall()
    return columns, rows


@contextmanager
def _atomic(path: Path, newline: str | None = None) -> Iterator[IO[str]]:
    """Write to a temp file beside ``path``, then replace it, so a kill leaves the old file whole."""
    tmp = path.with_name(path.name + ".tmp")
    try:
        with tmp.open("w", newline=newline, encoding="utf-8") as fh:
            yield fh
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def export_all(conn: sqlite3.Connection, out_dir: str | Path) -> list[Path]:
    """Write one CSV per table plus catalogue.json, written compact to stay under
    GitHub's 100 MB file limit. Returns the files written."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    document: dict[str, list[dict[str, object]]] = {}
    for table in TABLES:
        columns, rows = table_rows(conn, table)
        path = out / f"{table}.csv"
        with _atomic(path, newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(rows)
        written.append(path)
        document[table] = [dict(zip(columns, row, strict=True)) for row in rows]
    json_path = out / "catalogue.json"
    with _atomic(json_path) as fh:
        fh.write(
            json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
        )
    written.append(json_path)
    return written


def import_all(conn: sqlite3.Connection, data_dir: str | Path) -> int:
    """Load every table's CSV from ``data_dir`` into the database. Returns rows read.

    Empty cells become NULL, except in NOT NULL columns, where they stay empty text. The database should be
    empty. Conflicts are derived, so they are rebuilt from the facts, not trusted.
    """
    data = Path(data_dir)
    total = 0
    with conn:
        for table in TABLES:
            path = data / f"{table}.csv"
            if not path.exists():
                continue
            with path.open(newline="", encoding="utf-8") as fh:
                reader = csv.reader(fh)
                columns = next(reader, None)
                if columns is None:
                    continue
                required = {
                    r[1]
                    for r in conn.execute(f"PRAGMA table_info({table})")
                    if r[3] and r[4] is None
                }
                rows = [
                    [
                        "" if cell == "" and col in required else (None if cell == "" else cell)
                        for col, cell in zip(columns, row, strict=True)
                    ]
                    for row in reader
                ]
            marks = ", ".join("?" for _ in columns)
            conn.executemany(
                f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})",
                rows,
            )
            total += len(rows)
    with conn:
        assign_event_ids(conn)
        record_lookup(conn)
    rebuild_conflicts(conn)
    resolve_songs(conn)
    return total
