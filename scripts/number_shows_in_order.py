"""Rebuild `data/` so the show numbers of every date run 1..n in the order of the day (ADR-0026).

Usage: number_shows_in_order.py [DATA_DIR]  (default: data)

Loads the files into a scratch database through the normal import, closes the gaps in the
show numbers (src/show_numbers.py), derives conflicts and song ids again, and writes the
files back through the normal export, which also drops the files of retired tables.
Running it twice changes nothing.
"""

from __future__ import annotations

import sys
from pathlib import Path

from src.rebuild import rebuild_files
from src.show_numbers import number_shows_in_order


def main(data_dir: Path) -> None:
    result = rebuild_files(data_dir, lambda conn, _specs: number_shows_in_order(conn))
    print(f"{len(result.dates)} dates renumbered: {' '.join(result.dates)}")
    for table, rows in sorted(result.rows.items()):
        print(f"{table}: {rows} rows renumbered")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data"))
