"""Command line entry point: load a dataset, export it, check idempotence, build site data."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.connector import SongIdentity
from src.export import export_all
from src.load import counts, load_dataset
from src.registry import configured_song_identity
from src.schema import connect
from src.site import build_site_data
from src.validate import DatasetError
from src.verify import reload_and_compare


def load_file(db: Path, dataset: Path, identity: SongIdentity) -> None:
    conn = connect(db)
    try:
        load_dataset(conn, json.loads(dataset.read_text(encoding="utf-8")), identity)
    finally:
        conn.close()


def check(dataset: Path, out_dir: Path, identity: SongIdentity) -> int:
    """Load the dataset twice into a fresh database and compare the exports.

    Exit status 0 means the second run changed no rows and no export bytes.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    db = out_dir / "catalogue.db"
    db.unlink(missing_ok=True)
    data = json.loads(dataset.read_text(encoding="utf-8"))

    conn = connect(db)
    try:
        first_counts = load_dataset(conn, data, identity)
        reload = reload_and_compare(conn, [data], identity, out_dir / "run1", out_dir / "run2")
        second_counts = reload.loads[0]
        final = counts(conn)
    finally:
        conn.close()

    print(f"run 1 rows: {first_counts}")
    print(f"run 2 rows: {second_counts}")
    if first_counts != second_counts or not reload.identical or final != second_counts:
        print("FAIL: second run changed rows or exports", file=sys.stderr)
        return 1
    print("OK: second run gave identical rows and identical exports")
    return 0


def run_durations(data_dir: Path, out: Path, cache: Path) -> int:
    import httpx

    from src.durations_run import collect
    from src.fetch import Fetcher
    from src.populate_run import UA
    from src.site import load_settings, site_shows

    shows = site_shows(data_dir, load_settings())
    with httpx.Client(headers={"user-agent": UA}, timeout=60, follow_redirects=False) as client:
        out.mkdir(parents=True, exist_ok=True)
        asked, timed = collect(shows, Fetcher(client, cache), out)
    print(f"{asked} shows checked, {timed} timed")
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

    p_site = sub.add_parser("site", help="build the data files the Pages site reads")
    p_site.add_argument("--data", type=Path, default=Path("data"))
    p_site.add_argument("--out", type=Path, default=Path("docs/data"))
    p_site.add_argument("--pages", type=Path, default=Path("docs/songs"))

    p_dur = sub.add_parser("durations", help="collect song durations from archive.org (W-0090)")
    p_dur.add_argument("--data", type=Path, default=Path("data"))
    p_dur.add_argument("--out", type=Path, default=Path("extracts"))
    p_dur.add_argument("--cache", type=Path, default=Path("build/_durations_cache"))

    args = parser.parse_args(argv)
    if args.command == "durations":
        return run_durations(args.data, args.out, args.cache)
    if args.command == "site":
        for path in build_site_data(args.data, args.out, args.pages):
            print(path)
        return 0
    identity = configured_song_identity()
    try:
        if args.command == "load":
            load_file(args.db, args.dataset, identity)
            return 0
        if args.command == "export":
            conn = connect(args.db)
            try:
                export_all(conn, args.out)
            finally:
                conn.close()
            return 0
        return check(args.dataset, args.out, identity)
    except DatasetError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
