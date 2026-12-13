"""Detaching date-level records from dates with several shows."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from src.connector import DateLevelRule, no_song_identity
from src.db import connect, load_dataset
from src.detach import detach_from_multi_show_dates
from src.registry import date_level_rules, load_sources
from src.sources import deadlyarchive, gdshowsdb

RULE = DateLevelRule(reason="several shows", ref_for=lambda date: f"file {date}")
SONGS = [{"set": "Set 1", "position": 1, "song": "Dark Star", "segue": False}]


def _attached(source_id: str, date: str, number: int, ref: str) -> dict[str, object]:
    key = {"show_date": date, "show_number": number}
    return {
        "sources": [{"source_id": source_id, "name": source_id}],
        "events": [key],
        "facts": [
            {**key, "field": "venue", "value": "Hall", "source_id": source_id, "source_ref": ref}
        ],
        "setlists": [{**key, "source_id": source_id, "source_ref": ref, "songs": SONGS}],
    }


@pytest.fixture
def conn(tmp_path: Path) -> sqlite3.Connection:
    conn = connect(tmp_path / "t.db")
    for number in (1, 2):  # the same record on both shows of 1970-01-01
        load_dataset(
            conn, _attached("dated", "1970-01-01", number, "file 1970-01-01"), no_song_identity
        )
    load_dataset(
        conn, _attached("dated", "1970-02-02", 1, "file 1970-02-02"), no_song_identity
    )  # one show only
    return conn


def _count(conn: sqlite3.Connection, table: str, date: str) -> int:
    return conn.execute(f"SELECT COUNT(*) FROM {table} WHERE show_date = ?", (date,)).fetchone()[0]


def test_records_on_a_date_with_several_shows_are_removed(conn: sqlite3.Connection) -> None:
    removed = detach_from_multi_show_dates(conn, {"dated": RULE})
    assert [
        _count(conn, t, "1970-01-01") for t in ("facts", "setlist_versions", "performances")
    ] == [0, 0, 0]
    assert removed[("dated", "facts")] == 2
    assert removed[("dated", "setlist_versions")] == 2
    assert removed[("dated", "performances")] == 2


def test_the_removal_is_recorded_as_unattached_with_the_connector_reason(
    conn: sqlite3.Connection,
) -> None:
    detach_from_multi_show_dates(conn, {"dated": RULE})
    rows = conn.execute("SELECT * FROM unattached").fetchall()
    assert rows == [("dated", "file 1970-01-01", "1970-01-01", "several shows")]


def test_a_date_with_one_show_is_left_alone(conn: sqlite3.Connection) -> None:
    detach_from_multi_show_dates(conn, {"dated": RULE})
    assert _count(conn, "facts", "1970-02-02") == 1
    assert _count(conn, "performances", "1970-02-02") == 1


def test_lookup_rows_for_removed_references_are_dropped(conn: sqlite3.Connection) -> None:
    detach_from_multi_show_dates(conn, {"dated": RULE})
    refs = [r[0] for r in conn.execute("SELECT source_reference FROM event_lookup")]
    assert refs == ["file 1970-02-02"]


def test_a_second_run_removes_nothing(conn: sqlite3.Connection) -> None:
    detach_from_multi_show_dates(conn, {"dated": RULE})
    again = detach_from_multi_show_dates(conn, {"dated": RULE})
    assert sum(again.values()) == 0
    assert conn.execute("SELECT COUNT(*) FROM unattached").fetchone()[0] == 1


def test_a_source_without_a_rule_is_untouched(conn: sqlite3.Connection) -> None:
    detach_from_multi_show_dates(conn, {"other": RULE})
    assert _count(conn, "facts", "1970-01-01") == 2


def test_the_rules_are_the_ones_the_connectors_use() -> None:
    rules = date_level_rules(load_sources())
    assert rules["deadlyarchive"] is deadlyarchive.MULTI_SHOW_RULE
    assert rules["gdshowsdb"] is gdshowsdb.MULTI_SHOW_RULE
    assert set(rules) == {"deadlyarchive", "gdshowsdb"}
    assert gdshowsdb.MULTI_SHOW_RULE.ref_for("1966-01-08") == "1966.yaml 1966-01-08"
    assert deadlyarchive.MULTI_SHOW_RULE.ref_for("1966-01-08") == "shows.csv 1966-01-08"
