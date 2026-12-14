"""Rebuild `data/` without recordings (ADR-0027).

Usage: drop_recordings.py [DATA_DIR]  (default: data)

Loads the files into a scratch database through the normal import, which no longer reads
the recording tables' files. Then deletes what recordings left in the kept tables: the
matching rules' `recording_attachment` facts, the unattached rows of the recordings source,
and the source rows nothing refers to any more. Derives conflicts and song ids again and
writes the files back through the normal export, which also deletes the recording tables'
files. Running it twice changes nothing.
"""

from __future__ import annotations

import sqlite3
import sys
import tempfile
from collections import Counter
from pathlib import Path

from src.config import CATALOGUE
from src.derive import derive
from src.export import export_all, import_all
from src.registry import load_sources, song_identity
from src.schema import connect

ATTACHMENT_FIELD = "recording_attachment"
RECORDINGS_SOURCE = "archive_org"
# tables whose rows name a source in `source_id`; a source no row names is dropped
CITING_TABLES = ("facts", "setlist_versions", "performances", "unattached")


def drop_recordings(conn: sqlite3.Connection) -> Counter[str]:
    """Delete the rows recordings left behind. Returns table -> rows deleted."""
    deleted: Counter[str] = Counter()
    with conn:
        deleted["facts"] = conn.execute(
            "DELETE FROM facts WHERE field = ? AND source_id = ?", (ATTACHMENT_FIELD, CATALOGUE)
        ).rowcount
        deleted["unattached"] = conn.execute(
            "DELETE FROM unattached WHERE source_id = ?", (RECORDINGS_SOURCE,)
        ).rowcount
        cited = " AND ".join(f"source_id NOT IN (SELECT source_id FROM {t})" for t in CITING_TABLES)
        deleted["sources"] = conn.execute(f"DELETE FROM sources WHERE {cited}").rowcount
    return deleted


def main(data_dir: Path) -> None:
    with tempfile.TemporaryDirectory() as scratch:
        conn = connect(Path(scratch) / "drop.db")
        identity = song_identity(load_sources())
        import_all(conn, data_dir, identity)
        deleted = drop_recordings(conn)
        derive(conn, identity)
        export_all(conn, data_dir)
        conn.close()
    for table, rows in sorted(deleted.items()):
        print(f"{table}: {rows} rows deleted")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data"))
