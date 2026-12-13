"""Every event has a stable UUID, and the lookup table maps each source reference to it."""

from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path

import pytest

from src.connector import no_song_identity
from src.db import connect, load_dataset
from src.export import export_all, import_all, table_rows

DUMMY = json.loads((Path(__file__).parent / "fixtures" / "dummy.json").read_text("utf-8"))


def _ids(conn):
    return dict(conn.execute("SELECT show_date || '#' || show_number, event_id FROM events"))


def test_every_event_gets_a_distinct_uuid():
    conn = connect(":memory:")
    load_dataset(conn, DUMMY, no_song_identity)
    ids = list(_ids(conn).values())
    assert ids and len(set(ids)) == len(ids)
    for value in ids:
        assert str(uuid.UUID(value)) == value


def test_loading_again_keeps_the_ids():
    conn = connect(":memory:")
    load_dataset(conn, DUMMY, no_song_identity)
    first = _ids(conn)
    load_dataset(conn, DUMMY, no_song_identity)
    assert _ids(conn) == first


def test_ids_survive_export_and_import(tmp_path):
    conn = connect(":memory:")
    load_dataset(conn, DUMMY, no_song_identity)
    export_all(conn, tmp_path / "a")
    restored = connect(":memory:")
    import_all(restored, tmp_path / "a", no_song_identity)
    assert _ids(restored) == _ids(conn)
    load_dataset(restored, DUMMY, no_song_identity)
    export_all(restored, tmp_path / "b")
    for name in ("events.csv", "event_lookup.csv"):
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()


def test_lookup_maps_each_source_reference_to_its_event():
    conn = connect(":memory:")
    load_dataset(conn, DUMMY, no_song_identity)
    ids = _ids(conn)
    rows = conn.execute(
        "SELECT l.source_id, l.source_reference, l.event_id, l.match_rule FROM event_lookup l"
    ).fetchall()
    assert rows
    assert {r[2] for r in rows} <= set(ids.values())
    fact = DUMMY["facts"][0]
    key = f"{fact['show_date']}#{fact['show_number']}"
    assert (fact["source_id"], fact["source_ref"], ids[key]) in {r[:3] for r in rows}


def test_a_reference_is_never_remapped_by_a_later_load():
    conn = connect(":memory:")
    load_dataset(conn, DUMMY, no_song_identity)
    before = table_rows(conn, "event_lookup")[1]
    other = json.loads(json.dumps(DUMMY))
    other["facts"][0]["show_number"] = 9
    load_dataset(conn, other, no_song_identity)
    assert set(before) <= set(table_rows(conn, "event_lookup")[1])


def test_an_old_database_gets_ids_for_existing_events(tmp_path):
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.executescript(
        "CREATE TABLE events (show_date TEXT NOT NULL, show_number INTEGER NOT NULL,"
        " act_id TEXT NOT NULL DEFAULT 'grateful_dead', PRIMARY KEY (show_date, show_number));"
        "INSERT INTO events (show_date, show_number) VALUES ('1977-05-08', 1);"
    )
    old.commit()
    old.close()
    conn = connect(path)
    [(value,)] = conn.execute("SELECT event_id FROM events").fetchall()
    assert str(uuid.UUID(value)) == value


def test_a_lookup_row_must_name_an_existing_event():
    conn = connect(":memory:")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO event_lookup VALUES ('s', 'r', 'missing-event', 'x', '')")
        conn.commit()
