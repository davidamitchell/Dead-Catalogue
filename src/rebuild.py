"""Rebuild the exported files (ADR-0011) around one repair step.

The repair scripts share this skeleton: load the files into a scratch database through the
normal import, apply the step, derive every derived table again, and write the files back
through the normal export, which also drops the files of retired tables.
"""

from __future__ import annotations

import sqlite3
import tempfile
from collections.abc import Callable
from contextlib import closing
from pathlib import Path

from src.derive import derive
from src.export import export_all, import_all
from src.registry import SourceSpec, load_sources, song_identity
from src.schema import connect


def rebuild_files[T](
    data_dir: Path, step: Callable[[sqlite3.Connection, list[SourceSpec]], T]
) -> T:
    """Apply `step` to the files in `data_dir` and write them back. The step is given the
    scratch database and the configured sources; what it returns is returned."""
    with (
        tempfile.TemporaryDirectory() as scratch,
        closing(connect(Path(scratch) / "rebuild.db")) as conn,
    ):
        specs = load_sources()
        identity = song_identity(specs)
        import_all(conn, data_dir, identity)
        result = step(conn, specs)
        derive(conn, identity)
        export_all(conn, data_dir)
    return result
