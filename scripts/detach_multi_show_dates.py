"""Rebuild `data/` so no date-level source record sits on a date with several shows.

Usage: detach_multi_show_dates.py [DATA_DIR]  (default: data)

Loads the files into a scratch database through the normal import, folds away events that
only date-level sources record, applies each connector's multi-show rule (src/detach.py),
derives conflicts and song aliases again, and writes the files back through the normal
export. Running it twice changes nothing.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from src.detach import Removed, detach_from_multi_show_dates, fold_unattested_events
from src.rebuild import rebuild_files
from src.registry import SourceSpec, date_level_rules


def fold_and_detach(
    conn: sqlite3.Connection, specs: list[SourceSpec]
) -> tuple[list[tuple[str, int]], Removed]:
    rules = date_level_rules(specs)
    return fold_unattested_events(conn, rules), detach_from_multi_show_dates(conn, rules)


def main(data_dir: Path) -> None:
    folded, removed = rebuild_files(data_dir, fold_and_detach)
    print(f"{len(folded)} events folded into the real show of their date")
    for (source_id, table), rows in sorted(removed.items()):
        print(f"{source_id} {table}: {rows} rows removed")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data"))
