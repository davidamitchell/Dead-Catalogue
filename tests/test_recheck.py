"""Rolling recheck: a stored page is fetched again once every N weeks, with no state kept."""

from __future__ import annotations

from datetime import date, timedelta

from src.load import load_dataset
from src.recheck import due, stored_state
from src.schema import connect
from tests.helpers import no_song_identity

KEYS = [f"19770{m}{d:02d}-01" for m in range(1, 10) for d in range(1, 29)]


def _week(n: int) -> date:
    return date(2026, 1, 5) + timedelta(weeks=n)


def test_a_key_is_due_exactly_once_in_every_period():
    for key in KEYS[:20]:
        flags = [due(key, _week(n), 8) for n in range(32)]
        assert flags.count(True) == 4
        assert all(sum(flags[i : i + 8]) == 1 for i in range(0, 32, 8))


def test_keys_are_spread_over_the_weeks_not_all_due_together():
    per_week = [sum(due(k, _week(n), 8) for k in KEYS) for n in range(8)]
    assert sum(per_week) == len(KEYS)
    assert max(per_week) < len(KEYS) / 4


def test_a_period_of_one_week_means_always_due():
    assert all(due(k, _week(3), 1) for k in KEYS[:10])


def test_the_same_day_gives_the_same_answer_for_the_whole_week():
    monday = _week(5)
    for key in KEYS[:20]:
        assert len({due(key, monday + timedelta(days=d), 8) for d in range(7)}) == 1


def test_a_source_can_have_its_own_recheck_period():
    from src.recheck import stored_state
    from src.schema import connect

    conn = connect(":memory:")
    conn.execute("PRAGMA foreign_keys = OFF")
    for source in ("a", "b"):
        for key in KEYS[:30]:
            day = f"{key[:4]}-{key[4:6]}-{key[6:8]}"
            conn.execute("INSERT INTO setlist_versions VALUES (?, 1, ?, 'r', 'h')", (day, source))
    # a period of one week makes every page of "a" due, so "a" holds none; "b" keeps most
    state = stored_state(conn, _week(0), 8, {"a": 1})
    assert state.held("a") == frozenset()
    assert len(state.held("b")) > 20


def test_every_stored_page_is_known_by_its_reference_even_without_a_setlist(tmp_path):
    """A page with facts and no setlist still has a stored number to check (ADR-0026)."""
    conn = connect(tmp_path / "r.db")
    load_dataset(
        conn,
        {
            "sources": [{"source_id": "a", "name": "a"}],
            "events": [{"show_date": "1970-01-01", "show_number": 1}],
            "facts": [
                {
                    "show_date": "1970-01-01",
                    "show_number": 1,
                    "field": "venue",
                    "value": "Hall",
                    "source_id": "a",
                    "source_ref": "page-1",
                }
            ],
        },
        no_song_identity,
    )
    state = stored_state(conn, date(2026, 1, 1), 4)
    assert state.stored_as("a", "page-1") == ("1970-01-01", 1)
