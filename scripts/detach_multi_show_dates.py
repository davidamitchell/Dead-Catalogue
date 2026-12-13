"""Rebuild `data/` so no date-level source record sits on a date with several shows.

Usage: detach_multi_show_dates.py [DATA_DIR]  (default: data)

Loads the files into a scratch database through the normal import, applies each
connector's multi-show rule (src/detach.py), derives conflicts and song aliases again, and writes the
files back through the normal export. Running it twice changes nothing.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from src.db import connect, rebuild_conflicts
from src.detach import detach_from_multi_show_dates
from src.export import export_all, import_all
from src.registry import date_level_rules, load_sources, song_identity
from src.songs import resolve_songs


def main(data_dir: Path) -> None:
    with tempfile.TemporaryDirectory() as scratch:
        conn = connect(Path(scratch) / "detach.db")
        specs = load_sources()
        identity = song_identity(specs)
        import_all(conn, data_dir, identity)
        removed = detach_from_multi_show_dates(conn, date_level_rules(specs))
        rebuild_conflicts(conn)
        resolve_songs(conn, identity)
        export_all(conn, data_dir)
        conn.close()
    for (source_id, table), rows in sorted(removed.items()):
        print(f"{source_id} {table}: {rows} rows removed")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data"))
