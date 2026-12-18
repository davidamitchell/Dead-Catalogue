"""Proof that a load is repeatable: reload the same data, or rebuild from the written files.

`src/main.py check` and the populate run both use these, so there is one digest and one
way to compare exports.
"""

from __future__ import annotations

import hashlib
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.connector import SongIdentity
from src.export import export_all, import_all
from src.load import LoadResult, load_dataset
from src.queries import per_decade
from src.schema import connect


def digest(files: list[Path]) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


@dataclass(frozen=True)
class Reload:
    before: dict[str, str]
    after: dict[str, str]
    loads: list[LoadResult]  # what each dataset reported on the second load

    @property
    def identical(self) -> bool:
        return self.before == self.after


def reload_and_compare(
    conn: sqlite3.Connection,
    datasets: list[dict[str, Any]],
    identity: SongIdentity,
    before_dir: Path,
    after_dir: Path,
) -> Reload:
    """Export, load every dataset again, export again."""
    before = digest(export_all(conn, before_dir))
    loads = [load_dataset(conn, d, identity) for d in datasets]
    return Reload(before, digest(export_all(conn, after_dir)), loads)


@dataclass(frozen=True)
class Restart:
    digest: dict[str, str]
    stats: Any


def restart_from_files(
    db_path: Path,
    data_dir: Path,
    datasets: list[dict[str, Any]],
    identity: SongIdentity,
    out_dir: Path,
) -> Restart:
    """A fresh database built only from the written files, loaded again, then exported."""
    fresh = connect(db_path)
    try:
        import_all(fresh, data_dir, identity)
        for d in datasets:
            load_dataset(fresh, d, identity)
        return Restart(digest(export_all(fresh, out_dir)), per_decade(fresh))
    finally:
        fresh.close()
