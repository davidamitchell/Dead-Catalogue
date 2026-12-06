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


def test_a_source_that_republished_a_setlist_counts_one_version_only():
    data = _data()
    data["setlists"].append(_show("1980-01-01", 1, "jerrybase", ["Alpha", "Beta"]))
    data["setlists"].append(_show("1980-01-01", 1, "jerrybase", ["Alpha", "Gamma"]))
    conn = connect(":memory:")
    load_dataset(conn, data)
    songs = {r["song"] for r in per_decade(conn, top=50)["1980s"]["most_played"]}
    assert not {"beta", "gamma"} <= songs  # both versions never merge into one show


def test_deadlists_fills_an_event_only_when_the_preferred_source_has_none():
    data = _data()
    data["setlists"].append(_show("1990-01-01", 1, "deadlists", ["Only Here"]))
    data["setlists"].append(_show("1970-01-02", 1, "deadlists", ["Never Counted"]))
    conn = connect(":memory:")
    load_dataset(conn, data)
    out = per_decade(conn, top=50)
    assert {r["song"] for r in out["1990s"]["most_played"]} == {"only here"}
    assert "never counted" not in {r["song"] for r in out["1970s"]["most_played"]}
    flipped = per_decade(conn, preference=("deadlists", "jerrybase"), top=50)
    assert "never counted" in {r["song"] for r in flipped["1970s"]["most_played"]}


def test_pairs_that_segue_are_left_out_and_the_rest_have_exact_lift():
    out = per_decade(_db(), top=50)["1970s"]
    pairs = {tuple(p["songs"]): (p["shows_together"], p["lift"]) for p in out["affinity"]}
    assert ("dark star", "st stephen") not in pairs
    # 4 shows; truckin 4, casey jones 3, together in 3: lift 3*4/(4*3) = 1.0
    assert pairs[("casey jones", "truckin")] == (3, 1.0)
    # dark star 2, casey jones 3, together once: lift 1*4/(2*3) = 0.667
    assert pairs[("casey jones", "dark star")] == (1, 0.667)
    # dark star 2, uncle john's band 2, never together: lift 0
    assert pairs[("dark star", "uncle john s band")] == (0, 0.0)
    assert out["anti_affinity"][0]["lift"] == 0.0


def test_a_song_needs_min_support_shows_to_appear_in_any_pair():
    data = _data()
    data["setlists"].append(_show("1970-01-05", 1, "jerrybase", ["Truckin'", "Rare One"]))
    conn = connect(":memory:")
    load_dataset(conn, data)
    songs = {
        s
        for p in per_decade(conn, top=99, min_support=2)["1970s"]["anti_affinity"]
        for s in p["songs"]
    }
    assert "rare one" not in songs
    songs = {
        s
        for p in per_decade(conn, top=99, min_support=1)["1970s"]["anti_affinity"]
        for s in p["songs"]
    }
    assert "rare one" in songs


def test_results_repeat_after_a_reload():
    conn = _db()
    first = per_decade(conn)
    load_dataset(conn, _data())
    assert per_decade(conn) == first
