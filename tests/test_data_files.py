"""Committed data files: loading them back and extending them (ADR-0011)."""

from __future__ import annotations

import json
from pathlib import Path

from src.export import export_all, import_all
from src.load import load_dataset
from src.registry import configured_song_identity
from src.schema import connect
from tests.helpers import no_song_identity

ROOT = Path(__file__).parent.parent
DUMMY = Path(__file__).parent / "fixtures" / "dummy.json"


def _bytes(files):
    return {p.name: p.read_bytes() for p in files}


def test_export_import_export_gives_identical_files(tmp_path):
    conn = connect(tmp_path / "a.db")
    load_dataset(conn, json.loads(DUMMY.read_text()), no_song_identity)
    first = export_all(conn, tmp_path / "one")
    fresh = connect(tmp_path / "b.db")
    import_all(fresh, tmp_path / "one", no_song_identity)
    second = export_all(fresh, tmp_path / "two")
    assert _bytes(first) == _bytes(second)


def test_committed_data_round_trips_unchanged(tmp_path):
    conn = connect(tmp_path / "c.db")
    assert import_all(conn, ROOT / "data", configured_song_identity()) > 0
    again = export_all(conn, tmp_path / "out")
    committed = {p.name: p.read_bytes() for p in (ROOT / "data").iterdir()}
    assert {p.name: p.read_bytes() for p in again} == committed


def test_a_new_load_extends_the_committed_data(tmp_path):
    conn = connect(tmp_path / "d.db")
    import_all(conn, ROOT / "data", configured_song_identity())
    before = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    load_dataset(conn, json.loads(DUMMY.read_text()), no_song_identity)
    after = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    assert after > before
    committed = (ROOT / "data" / "events.csv").read_text().splitlines()
    assert before == len(committed) - 1


def test_empty_text_in_a_required_column_survives_the_round_trip(tmp_path):
    data = json.loads(DUMMY.read_text())
    data["setlists"] = [
        {
            "show_date": "1977-05-08",
            "show_number": 1,
            "source_id": data["sources"][0]["source_id"],
            "source_ref": "https://example.test/x",
            "songs": [{"set": "Set 1", "position": 1, "song": "Dark Star"}],
        }
    ]
    conn = connect(tmp_path / "e.db")
    load_dataset(conn, data, no_song_identity)
    one = _bytes(export_all(conn, tmp_path / "one"))
    fresh = connect(tmp_path / "f.db")
    import_all(fresh, tmp_path / "one", no_song_identity)
    assert _bytes(export_all(fresh, tmp_path / "two")) == one
