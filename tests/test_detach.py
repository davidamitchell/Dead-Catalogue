"""Detaching date-level records from dates with several shows."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from src.connector import DateLevelRule, no_song_identity
from src.detach import detach_from_multi_show_dates, fold_unattested_events
from src.load import load_dataset
from src.registry import date_level_rules, load_sources
from src.schema import connect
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


def _attested(conn: sqlite3.Connection, date: str, number: int) -> None:
    """An event that a source with show numbers records."""
    load_dataset(
        conn, _attached("numbered", date, number, f"page {date}-{number}"), no_song_identity
    )


@pytest.fixture
def ghost(tmp_path: Path) -> sqlite3.Connection:
    """1970-03-03: show 1 holds only the date-level record, show 2 is the real show."""
    conn = connect(tmp_path / "g.db")
    load_dataset(conn, _attached("dated", "1970-03-03", 1, "file 1970-03-03"), no_song_identity)
    _attested(conn, "1970-03-03", 2)
    return conn


def test_an_event_only_a_date_level_source_records_is_folded_into_the_real_show(
    ghost: sqlite3.Connection,
) -> None:
    folded = fold_unattested_events(ghost, {"dated": RULE})
    assert folded == [("1970-03-03", 1)]
    assert ghost.execute("SELECT show_number FROM events").fetchall() == [(2,)]
    sources = ghost.execute(
        "SELECT DISTINCT source_id FROM performances WHERE show_number = 2 ORDER BY 1"
    ).fetchall()
    assert sources == [("dated",), ("numbered",)]


def test_a_folded_date_keeps_its_date_level_records_through_detach(
    ghost: sqlite3.Connection,
) -> None:
    fold_unattested_events(ghost, {"dated": RULE})
    detach_from_multi_show_dates(ghost, {"dated": RULE})
    assert ghost.execute("SELECT COUNT(*) FROM unattached").fetchone()[0] == 0
    assert _count(ghost, "facts", "1970-03-03") == 2


def test_with_two_real_shows_the_unattested_event_goes_and_detach_reports_it(
    ghost: sqlite3.Connection,
) -> None:
    _attested(ghost, "1970-03-03", 3)
    fold_unattested_events(ghost, {"dated": RULE})
    detach_from_multi_show_dates(ghost, {"dated": RULE})
    assert ghost.execute("SELECT show_number FROM events ORDER BY 1").fetchall() == [(2,), (3,)]
    assert ghost.execute("SELECT source_ref FROM unattached").fetchall() == [("file 1970-03-03",)]


def test_events_only_date_level_sources_record_are_not_merged_but_detached(
    conn: sqlite3.Connection,
) -> None:
    """Two such events may be two real shows; merging them would put one show's records on
    the other, so they stay apart, the detach reports them, and the emptied events go."""
    assert fold_unattested_events(conn, {"dated": RULE}) == []
    detach_from_multi_show_dates(conn, {"dated": RULE})
    assert conn.execute(
        "SELECT COUNT(*) FROM events WHERE show_date = '1970-01-01'"
    ).fetchone() == (0,)
    assert conn.execute("SELECT source_ref FROM unattached").fetchall() == [("file 1970-01-01",)]


def test_an_event_no_source_records_is_removed(tmp_path: Path) -> None:
    conn = connect(tmp_path / "e.db")
    load_dataset(
        conn, {"events": [{"show_date": "1965-10-12", "show_number": 1}]}, no_song_identity
    )
    assert fold_unattested_events(conn, {"dated": RULE}) == [("1965-10-12", 1)]
    assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0
