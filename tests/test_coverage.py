"""Coverage compares the catalogue with published totals, one setlist per event."""

from __future__ import annotations

from src.connector import no_song_identity
from src.coverage import Reference, coverage, load_reference
from src.load import load_dataset
from src.schema import connect


def _db():
    conn = connect(":memory:")
    song = lambda n, p: {"set": "Set 1", "position": p, "song": n, "segue": False}  # noqa: E731
    load_dataset(
        conn,
        {
            "sources": [{"source_id": s, "name": s} for s in ("a", "b")],
            "events": [{"show_date": f"1977-05-0{d}", "show_number": 1} for d in (7, 8, 9)],
            "setlists": [
                {
                    "show_date": "1977-05-07",
                    "show_number": 1,
                    "source_id": "a",
                    "source_ref": "r",
                    "songs": [song("X", 1), song("Y", 2)],
                },
                {
                    "show_date": "1977-05-07",
                    "show_number": 1,
                    "source_id": "b",
                    "source_ref": "r",
                    "songs": [song("X", 1)],
                },
                {
                    "show_date": "1977-05-08",
                    "show_number": 1,
                    "source_id": "b",
                    "source_ref": "r",
                    "songs": [song("X", 1), song("Z", 2), song("W", 3)],
                },
            ],
        },
        no_song_identity,
    )
    return conn


def test_each_event_counts_one_setlist_by_preference():
    got = coverage(_db(), Reference(shows=6, songs=10), ["a", "b"])
    assert (got["events"], got["events_with_setlist"], got["setlist_entries"]) == (3, 2, 5)


def test_a_different_preference_changes_the_entries_not_the_events():
    got = coverage(_db(), Reference(shows=6, songs=10), ["b", "a"])
    assert (got["events_with_setlist"], got["setlist_entries"]) == (2, 4)


def test_ratios_against_the_published_totals_are_reported():
    got = coverage(_db(), Reference(shows=6, songs=10), ["a", "b"])
    assert (got["shows_vs_published"], got["entries_vs_published"]) == (0.5, 0.5)
    assert got["events_without_setlist"] == 1


def test_the_committed_reference_names_its_sources():
    ref = load_reference()
    assert ref.shows > 0 and ref.songs > 0 and ref.shows_source and ref.songs_source
