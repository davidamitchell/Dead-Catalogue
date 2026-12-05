"""Command line entry point: load a dataset, export it, and check idempotence."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from src.db import DatasetError, connect, counts, load_dataset
from src.export import export_all


def _digest(files: list[Path]) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def load_file(db: Path, dataset: Path) -> None:
    conn = connect(db)
    try:
        load_dataset(conn, json.loads(dataset.read_text(encoding="utf-8")))
    finally:
        conn.close()


def check(dataset: Path, out_dir: Path) -> int:
    """Load the dataset twice into a fresh database and compare the exports.

    Exit status 0 means the second run changed no rows and no export bytes.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    db = out_dir / "catalogue.db"
    db.unlink(missing_ok=True)
    data = json.loads(dataset.read_text(encoding="utf-8"))

    conn = connect(db)
    try:
        first_counts = load_dataset(conn, data)
        first = _digest(export_all(conn, out_dir / "run1"))
        second_counts = load_dataset(conn, data)
        second = _digest(export_all(conn, out_dir / "run2"))
        final = counts(conn)
    finally:
        conn.close()

    print(f"run 1 rows: {first_counts}")
    print(f"run 2 rows: {second_counts}")
    if first_counts != second_counts or first != second or final != second_counts:
        print("FAIL: second run changed rows or exports", file=sys.stderr)
        return 1
    print("OK: second run gave identical rows and identical exports")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dead-catalogue")
    sub = parser.add_subparsers(dest="command", required=True)

    p_load = sub.add_parser("load", help="load a JSON dataset into the SQLite database")
    p_load.add_argument("dataset", type=Path)
    p_load.add_argument("--db", type=Path, default=Path("data/catalogue.db"))

    p_export = sub.add_parser("export", help="export the database as CSV and JSON")
    p_export.add_argument("--db", type=Path, default=Path("data/catalogue.db"))
    p_export.add_argument("--out", type=Path, default=Path("data/export"))

    p_check = sub.add_parser("check", help="load a dataset twice and compare rows and exports")
    p_check.add_argument("dataset", type=Path)
    p_check.add_argument("--out", type=Path, default=Path("build"))

    args = parser.parse_args(argv)
    try:
        if args.command == "load":
            load_file(args.db, args.dataset)
            return 0
        if args.command == "export":
            conn = connect(args.db)
            try:
                export_all(conn, args.out)
            finally:
                conn.close()
            return 0
        return check(args.dataset, args.out)
    except DatasetError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
