"""Per-decade song statistics: mechanics on a tiny hand-made catalogue.

These tests check the query rules (decade buckets, one setlist per event, segue
pairs left out, repeatability), not whether real catalogue numbers are right.
"""

from __future__ import annotations

from src.db import connect, load_dataset
from src.queries import per_decade, song_key


def _show(date, number, source, names, segues=()):
    return {
        "show_date": date,
        "show_number": number,
        "source_id": source,
        "source_ref": f"https://example.test/{source}/{date}/{number}",
        "songs": [
            {"set": "Set 1", "position": i + 1, "song": n, "segue": n in segues}
            for i, n in enumerate(names)
        ],
    }


def _data():
    shows = [
        ("1970-01-01", ["Dark Star", "St. Stephen", "Truckin'", "Casey Jones"], {"Dark Star"}),
        ("1970-01-02", ["Dark Star", "St. Stephen", "Truckin'"], {"Dark Star"}),
        ("1970-01-03", ["Truckin'", "Casey Jones", "Uncle John's Band"], set()),
        ("1970-01-04", ["Uncle John's Band", "Casey Jones", "Truckin'"], set()),
        ("1981-01-01", ["Estimated Prophet"], set()),
    ]
    data = {
        "sources": [{"source_id": s, "name": s} for s in ("jerrybase", "deadlists")],
        "setlists": [_show(d, 1, "jerrybase", n, sg) for d, n, sg in shows]
        # a second source for one event must not be counted twice
        + [_show("1970-01-01", 1, "deadlists", ["Dark Star"])],
    }
    return data


def _db():
    conn = connect(":memory:")
    load_dataset(conn, _data())
    return conn


def test_song_key_ignores_case_and_punctuation():
    assert song_key("Truckin'") == song_key("TRUCKIN") == "truckin"


def test_each_decade_counts_one_setlist_per_event():
    out = per_decade(_db())
    assert set(out) == {"1970s", "1980s"}
    assert out["1970s"]["shows"] == 4
    played = {r["song"]: r["shows"] for r in out["1970s"]["most_played"]}
    assert played["truckin"] == 4 and played["dark star"] == 2


def test_least_played_lists_the_rarest_first():
    least = per_decade(_db(), top=1)["1980s"]["least_played"]
    assert least == [{"song": "estimated prophet", "shows": 1}]


def test_songs_that_segue_are_not_affinity_or_anti_affinity_pairs():
    out = per_decade(_db())["1970s"]
    listed = [p["songs"] for p in out["affinity"] + out["anti_affinity"]]
    assert ["dark star", "st stephen"] not in listed
    assert ["casey jones", "truckin"] in listed or ["casey jones", "uncle john s band"] in listed


def test_anti_affinity_is_lowest_lift_and_needs_support():
    out = per_decade(_db(), min_support=2)["1970s"]
    lifts = [p["lift"] for p in out["anti_affinity"]]
    assert lifts == sorted(lifts)
    assert all(
        "estimated prophet" not in p["songs"] for p in out["affinity"] + out["anti_affinity"]
    )


def test_results_repeat_after_a_reload():
    conn = _db()
    first = per_decade(conn)
    load_dataset(conn, _data())
    assert per_decade(conn) == first
