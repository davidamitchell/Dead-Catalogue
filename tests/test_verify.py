"""One routine checks idempotence and restart for both entry points."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.connector import no_song_identity
from src.export import export_all
from src.load import load_dataset
from src.schema import connect
from src.verify import digest, reload_and_compare, restart_from_files


def _data(day: str) -> dict[str, Any]:
    return {
        "sources": [{"source_id": "s", "name": "S"}],
        "facts": [
            {
                "show_date": day,
                "show_number": 1,
                "field": "venue",
                "value": "V",
                "source_id": "s",
                "source_ref": "r",
            }
        ],
    }


def test_digest_names_each_file_by_its_content(tmp_path: Path):
    (tmp_path / "a.csv").write_text("x", encoding="utf-8")
    (tmp_path / "b.csv").write_text("y", encoding="utf-8")
    first = digest([tmp_path / "a.csv", tmp_path / "b.csv"])
    assert set(first) == {"a.csv", "b.csv"} and first["a.csv"] != first["b.csv"]


def test_reloading_the_same_datasets_changes_nothing(tmp_path: Path):
    conn = connect(":memory:")
    datasets = [_data("1967-01-01")]
    first = load_dataset(conn, datasets[0], no_song_identity)
    result = reload_and_compare(
        conn, datasets, no_song_identity, tmp_path / "one", tmp_path / "two"
    )
    assert result.identical
    assert result.loads == [first]


def test_a_change_between_exports_is_reported(tmp_path: Path):
    conn = connect(":memory:")
    # the first export sees an empty database, the reload adds a row
    result = reload_and_compare(
        conn, [_data("1967-01-01")], no_song_identity, tmp_path / "one", tmp_path / "two"
    )
    assert not result.identical


def test_restart_from_files_rebuilds_the_same_exports(tmp_path: Path):
    conn = connect(":memory:")
    data = _data("1967-01-01")
    load_dataset(conn, data, no_song_identity)
    written = export_all(conn, tmp_path / "data")
    restart = restart_from_files(
        tmp_path / "restart.db", tmp_path / "data", [data], no_song_identity, tmp_path / "out"
    )
    assert restart.digest == digest(written)
