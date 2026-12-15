"""Setlist variants: where sources' setlists for a show differ, each distinct setlist is a variant.

Only the songs and their order make a variant; set labels and segues do not.
"""

from __future__ import annotations

import csv

from src.connector import no_song_identity
from src.export import export_all, import_all, table_rows
from src.load import load_dataset
from src.precedence import shown_variants
from src.schema import connect

SONGS = [
    {"song_id": "wheel", "name": "The Wheel"},
    {"song_id": "star", "name": "Dark Star"},
    {"song_id": "stephen", "name": "St. Stephen"},
]
VARIANT_TABLES = ("setlist_variants", "variant_songs", "variant_sources")


def _setlist(source, songs, sets=None, segues=None):
    return {
        "show_date": "1970-02-14",
        "show_number": 1,
        "source_id": source,
        "source_ref": f"https://example.test/{source}",
        "songs": [
            {
                "set": (sets or {}).get(i, "Set 1"),
                "position": i + 1,
                "song": name,
                "segue": i in (segues or ()),
            }
            for i, name in enumerate(songs)
        ],
    }


def _db(*setlists):
    conn = connect(":memory:")
    sources = sorted({s["source_id"] for s in setlists})
    load_dataset(
        conn,
        {
            "sources": [{"source_id": s, "name": s} for s in sources],
            "songs": SONGS,
            "setlists": list(setlists),
        },
        no_song_identity,
    )
    return conn


def _variants(conn):
    """Each variant's ordered songs, mapped to the sources that give it."""
    songs: dict[str, list[str]] = {}
    for variant, _pos, song in conn.execute(
        "SELECT variant_id, position, song FROM variant_songs ORDER BY variant_id, position"
    ):
        songs.setdefault(variant, []).append(song)
    given: dict[tuple[str, ...], set[str]] = {}
    for variant, source in conn.execute("SELECT variant_id, source_id FROM variant_sources"):
        given.setdefault(tuple(songs.get(variant, [])), set()).add(source)
    return given


def test_same_songs_in_the_same_order_with_other_set_labels_and_segues_are_one_variant():
    # Rule: set labels and segues are not material; only songs and their order make a variant.
    conn = _db(
        _setlist("a", ["Dark Star", "St. Stephen", "Wheel"], segues={0}),
        _setlist("b", ["Dark Star", "St. Stephen", "The Wheel"], sets={2: "Encore"}),
    )
    assert _variants(conn) == {("star", "stephen", "wheel"): {"a", "b"}}
    assert conn.execute("SELECT COUNT(*) FROM setlist_variants").fetchone()[0] == 1


def test_a_different_song_or_a_different_order_is_another_variant():
    # Rule: songs and their order are material, so each difference gives its own variant.
    conn = _db(
        _setlist("a", ["Dark Star", "St. Stephen"]),
        _setlist("b", ["St. Stephen", "Dark Star"]),
        _setlist("c", ["Dark Star", "The Wheel"]),
    )
    assert _variants(conn) == {
        ("star", "stephen"): {"a"},
        ("stephen", "star"): {"b"},
        ("star", "wheel"): {"c"},
    }
    assert conn.execute("SELECT COUNT(*) FROM setlist_variants").fetchone()[0] == 3


def test_an_unresolved_song_name_is_kept_normalised_and_marked_so_it_is_no_song_id():
    # Rule: a song that did not resolve stays in the variant as its normalised name, marked
    # with a leading "?", so spellings that normalise alike agree and never pose as a song id.
    conn = _db(
        _setlist("a", ["Dark Star", "Mystery Jam!"]),
        _setlist("b", ["Dark Star", "mystery  jam"]),
    )
    assert _variants(conn) == {("star", "?mystery jam"): {"a", "b"}}


def test_a_stale_variants_file_does_not_survive_import(tmp_path):
    # Rule: variants are derived on every import from the stored setlists, never trusted
    # from the files, so a variants file that disagrees with the setlists is replaced.
    loaded = _db(_setlist("a", ["Dark Star"]), _setlist("b", ["The Wheel"]))
    export_all(loaded, tmp_path)
    for table in VARIANT_TABLES:
        path = tmp_path / f"{table}.csv"
        with path.open(newline="", encoding="utf-8") as fh:
            header = next(csv.reader(fh))
        numbers = {"show_date": "1970-02-14", "show_number": "1", "position": "1"}
        stale = {c: numbers.get(c, "stale") for c in header}
        with path.open("a", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, header, lineterminator="\n").writerow(stale)
    imported = connect(":memory:")
    import_all(imported, tmp_path, no_song_identity)
    assert {t: table_rows(imported, t)[1] for t in VARIANT_TABLES} == {
        t: table_rows(loaded, t)[1] for t in VARIANT_TABLES
    }


def test_the_shown_variant_is_the_variant_of_the_highest_ranked_source():
    # Rule (ADR-0020, `setlist`): precedence picks the shown variant; changing the order
    # changes the pick without reloading.
    conn = _db(_setlist("a", ["Dark Star"]), _setlist("b", ["The Wheel"]))
    of = {
        source: v for v, source in conn.execute("SELECT variant_id, source_id FROM variant_sources")
    }
    assert shown_variants(conn, ["a", "b"]) == {("1970-02-14", 1): of["a"]}
    assert shown_variants(conn, ["b", "a"]) == {("1970-02-14", 1): of["b"]}
