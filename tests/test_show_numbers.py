"""Show numbers are the show's place in the day (ADR-0026): gaps closed, no stored id."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from src.connector import no_song_identity
from src.export import export_all, import_all, table_rows
from src.load import load_dataset
from src.schema import connect
from src.show_numbers import KEYED_TABLES, number_shows_in_order, numbers_in_order

SONGS = [{"set": "Set 1", "position": 1, "song": "Dark Star", "segue": False}]


def _show(date: str, number: int, venue: str, source: str = "s") -> dict[str, object]:
    key = {"show_date": date, "show_number": number}
    ref = f"{source} {date} {number}"
    return {
        "sources": [{"source_id": source, "name": source}],
        "events": [key],
        "facts": [
            {**key, "field": "venue", "value": venue, "source_id": source, "source_ref": ref}
        ],
        "setlists": [{**key, "source_id": source, "source_ref": ref, "songs": SONGS}],
        "recordings": [
            {**key, "source_id": source, "recording_id": f"r{number}", "source_ref": ref}
        ],
    }


@pytest.fixture
def gapped() -> sqlite3.Connection:
    """1970-01-03 holds shows 2 and 4 (with a venue conflict on 4); 1977-04-30 only show 5."""
    conn = connect(":memory:")
    for date, number, venue in [
        ("1970-01-03", 2, "Fillmore East"),
        ("1970-01-03", 4, "Fillmore East"),
        ("1977-04-30", 5, "Palladium"),
        ("1977-05-08", 1, "Barton Hall"),
    ]:
        load_dataset(conn, _show(date, number, venue), no_song_identity)
    load_dataset(conn, _show("1970-01-03", 4, "The Fillmore", "t"), no_song_identity)
    return conn


def _numbers(conn: sqlite3.Connection, table: str) -> list[tuple[str, int]]:
    return conn.execute(
        f"SELECT DISTINCT show_date, show_number FROM {table} ORDER BY 1, 2"
    ).fetchall()


def test_stored_numbers_keep_their_order_and_run_from_one() -> None:
    assert numbers_in_order([4, 2]) == {2: 1, 4: 2}
    assert numbers_in_order([5]) == {5: 1}
    assert numbers_in_order([1, 2]) == {1: 1, 2: 2}


def test_every_keyed_table_is_renumbered(gapped: sqlite3.Connection) -> None:
    number_shows_in_order(gapped)
    wanted = [("1970-01-03", 1), ("1970-01-03", 2), ("1977-04-30", 1), ("1977-05-08", 1)]
    for table in KEYED_TABLES:
        if table != "conflicts":
            assert _numbers(gapped, table) == wanted, table
    assert _numbers(gapped, "conflicts") == [("1970-01-03", 2)]


def test_the_result_names_the_dates_and_counts_the_rows(gapped: sqlite3.Connection) -> None:
    result = number_shows_in_order(gapped)
    assert result.dates == ["1970-01-03", "1977-04-30"]
    assert result.rows["events"] == 3
    assert result.rows["facts"] == 4
    assert result.rows["performances"] == 4
    assert result.rows["conflicts"] == 1


def test_a_second_call_changes_nothing(gapped: sqlite3.Connection) -> None:
    number_shows_in_order(gapped)
    before = {t: table_rows(gapped, t) for t in KEYED_TABLES}
    again = number_shows_in_order(gapped)
    assert again.dates == [] and sum(again.rows.values()) == 0
    assert {t: table_rows(gapped, t) for t in KEYED_TABLES} == before


def test_foreign_keys_still_hold_after_renumbering(gapped: sqlite3.Connection) -> None:
    number_shows_in_order(gapped)
    assert gapped.execute("PRAGMA foreign_key_check").fetchall() == []


def test_a_version_3_database_loses_the_random_id_and_the_lookup_table(tmp_path: Path) -> None:
    path = tmp_path / "v3.db"
    old = sqlite3.connect(path)
    old.executescript(
        "CREATE TABLE events (show_date TEXT NOT NULL, show_number INTEGER NOT NULL,"
        " act_id TEXT NOT NULL DEFAULT 'grateful_dead', event_id TEXT,"
        " PRIMARY KEY (show_date, show_number));"
        "CREATE UNIQUE INDEX events_event_id ON events (event_id);"
        "CREATE TABLE event_lookup (source_id TEXT, source_reference TEXT, event_id TEXT,"
        " match_rule TEXT, evidence TEXT);"
        "INSERT INTO events VALUES ('1977-05-08', 1, 'grateful_dead', 'x-1');"
    )
    old.commit()
    old.close()
    conn = connect(path)
    assert conn.execute("SELECT * FROM events").fetchall() == [("1977-05-08", 1, "grateful_dead")]
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert "event_lookup" not in tables
    assert conn.execute("PRAGMA user_version").fetchone()[0] == 4


def test_files_exported_before_the_change_import_and_export_without_the_id(tmp_path: Path) -> None:
    old = tmp_path / "old"
    old.mkdir()
    (old / "events.csv").write_text(
        "show_date,show_number,act_id,event_id\n1977-05-08,1,grateful_dead,x-1\n", "utf-8"
    )
    (old / "event_lookup.csv").write_text(
        "source_id,source_reference,event_id,match_rule,evidence\ns,r,x-1,own_event,\n", "utf-8"
    )
    conn = connect(":memory:")
    import_all(conn, old, no_song_identity)
    export_all(conn, old)
    assert (old / "events.csv").read_text("utf-8") == (
        "show_date,show_number,act_id\n1977-05-08,1,grateful_dead\n"
    )
    assert not (old / "event_lookup.csv").exists()


def test_a_short_row_in_an_exported_file_is_an_error(tmp_path: Path) -> None:
    (tmp_path / "events.csv").write_text("show_date,show_number,act_id\n1977-05-08,1\n", "utf-8")
    with pytest.raises(ValueError, match="events.csv"):
        import_all(connect(":memory:"), tmp_path, no_song_identity)
