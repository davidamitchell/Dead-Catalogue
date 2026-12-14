"""Rebuild `data/` so the show numbers of every date run 1..n in the order of the day (ADR-0026).

Usage: number_shows_in_order.py [DATA_DIR]  (default: data)

Loads the files into a scratch database through the normal import, closes the gaps in the
show numbers (src/show_numbers.py), derives conflicts and song ids again, and writes the
files back through the normal export, which also drops the files of retired tables.
Running it twice changes nothing.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from src.db import connect, rebuild_conflicts
from src.export import export_all, import_all
from src.registry import load_sources, song_identity
from src.show_numbers import number_shows_in_order
from src.songs import resolve_songs


def main(data_dir: Path) -> None:
    with tempfile.TemporaryDirectory() as scratch:
        conn = connect(Path(scratch) / "renumber.db")
        identity = song_identity(load_sources())
        import_all(conn, data_dir, identity)
        result = number_shows_in_order(conn)
        rebuild_conflicts(conn)
        resolve_songs(conn, identity)
        export_all(conn, data_dir)
        conn.close()
    print(f"{len(result.dates)} dates renumbered: {' '.join(result.dates)}")
    for table, rows in sorted(result.rows.items()):
        print(f"{table}: {rows} rows renumbered")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data"))
