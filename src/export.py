"""Deterministic CSV and JSON export.

Rows are sorted by every column, columns have a fixed order, and files use LF
line endings, so identical data produces byte-identical files.
"""

from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path

from src.db import TABLES


def table_rows(conn: sqlite3.Connection, table: str) -> tuple[list[str], list[tuple[object, ...]]]:
    cursor = conn.execute(f"SELECT * FROM {table}")
    columns = [d[0] for d in cursor.description]
    order = ", ".join(str(i + 1) for i in range(len(columns)))
    rows = conn.execute(f"SELECT * FROM {table} ORDER BY {order}").fetchall()
    return columns, rows


def export_all(conn: sqlite3.Connection, out_dir: str | Path) -> list[Path]:
    """Write one CSV per table plus catalogue.json. Returns the files written."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    document: dict[str, list[dict[str, object]]] = {}
    for table in TABLES:
        columns, rows = table_rows(conn, table)
        path = out / f"{table}.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(rows)
        written.append(path)
        document[table] = [dict(zip(columns, row, strict=True)) for row in rows]
    json_path = out / "catalogue.json"
    json_path.write_text(
        json.dumps(document, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    written.append(json_path)
    return written
