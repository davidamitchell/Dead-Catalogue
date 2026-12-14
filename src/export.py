"""Deterministic CSV and JSON export, and the reverse load.

Rows are sorted by every column, columns have a fixed order, and files use LF
line endings, so identical data produces byte-identical files.
"""

from __future__ import annotations

import csv
import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import IO

from src.connector import SongIdentity
from src.db import RETIRED_COLUMNS, RETIRED_TABLES, TABLES, rebuild_conflicts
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
    """Write one CSV per table and remove the files of retired tables. Returns the files written."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for table in RETIRED_TABLES:
        (out / f"{table}.csv").unlink(missing_ok=True)
    written: list[Path] = []
    for table in TABLES:
        columns, rows = table_rows(conn, table)
        path = out / f"{table}.csv"
        with _atomic(path, newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(rows)
        written.append(path)
    return written


def import_all(conn: sqlite3.Connection, data_dir: str | Path, identity: SongIdentity) -> int:
    """Load every table's CSV from ``data_dir`` into the database. Returns rows read.

    The database should be empty. Conflicts are derived, so they are rebuilt from the facts,
    not trusted. Columns an earlier schema had and this one retired are not read.
    """
    data = Path(data_dir)
    total = 0
    with conn:
        for table in TABLES:
            path = data / f"{table}.csv"
            if not path.exists():
                continue
            columns, rows = _read_table(conn, table, path)
            if not columns:
                continue
            marks = ", ".join("?" for _ in columns)
            conn.executemany(
                f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})",
                rows,
            )
            total += len(rows)
    rebuild_conflicts(conn)
    resolve_songs(conn, identity)
    return total


def _read_table(
    conn: sqlite3.Connection, table: str, path: Path
) -> tuple[list[str], list[list[str | None]]]:
    """One exported table's columns and rows, ready to insert; retired columns left out."""
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header is None:
            return [], []
        required = {
            r[1] for r in conn.execute(f"PRAGMA table_info({table})") if r[3] and r[4] is None
        }
        retired = RETIRED_COLUMNS.get(table, ())
        kept = [i for i, col in enumerate(header) if col not in retired]
        rows = []
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"{path.name}: a row has {len(row)} cells, not {len(header)}")
            rows.append([_cell(header[i], row[i], required) for i in kept])
    return [header[i] for i in kept], rows


def _cell(column: str, cell: str, required: set[str]) -> str | None:
    """Empty cells become NULL, except in NOT NULL columns, where they stay empty text."""
    if cell == "" and column not in required:
        return None
    return cell
