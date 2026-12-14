"""Song identity: a source says which canonical song a reference means; other spellings resolve by rule."""

from __future__ import annotations

import pytest

from src import config
from src.load import load_dataset
from src.registry import SourceSpec, configured_song_identity, song_identity
from src.schema import connect
from src.songs import normalise, resolve_songs


def _show(date, source, songs):
    return {
        "show_date": date,
        "show_number": 1,
        "source_id": source,
        "source_ref": f"https://example.test/{source}/{date}",
        "songs": [
            {"set": "Set 1", "position": i + 1, "song": name, "source_song_ref": ref}
            for i, (name, ref) in enumerate(songs)
        ],
    }


def _db(extra=None):
    conn = connect(":memory:")
    data = {
        "sources": [{"source_id": s, "name": s} for s in ("jerrybase", "deadlists")],
        "setlists": [
            _show(
                "1977-05-05",
                "jerrybase",
                [("The Wheel", "/songs/7"), ("Minglewood Blues", "/songs/9")],
            ),
            _show("1977-05-05", "deadlists", [("Wheel", ""), ("Mystery Jam", "")]),
        ],
    }
    data.update(extra or {})
    load_dataset(conn, data, configured_song_identity())
    return conn


def _ids(conn, source):
    return dict(
        conn.execute(
            "SELECT song_raw, song_id FROM performances WHERE source_id = ?", (source,)
        ).fetchall()
    )


def test_normalise_ignores_case_punctuation_and_a_leading_the():
    assert normalise("The Wheel") == normalise("wheel") == "wheel"
    assert normalise("Uncle John's Band") == normalise("uncle johns band") == "uncle johns band"
    assert normalise("St. Stephen") == "st stephen"


def test_a_jerrybase_song_id_becomes_one_canonical_song():
    conn = _db()
    assert dict(conn.execute("SELECT song_id, name FROM songs")) == {
        "jb-7": "The Wheel",
        "jb-9": "Minglewood Blues",
    }
    assert _ids(conn, "jerrybase") == {"The Wheel": "jb-7", "Minglewood Blues": "jb-9"}


def test_another_source_spelling_resolves_by_normalised_name_and_records_its_source():
    conn = _db()
    assert _ids(conn, "deadlists")["Wheel"] == "jb-7"
    assert conn.execute(
        "SELECT alias, source_id, song_id FROM song_aliases WHERE alias = 'Wheel'"
    ).fetchall() == [("Wheel", "deadlists", "jb-7")]


def test_a_name_that_matches_no_song_stays_unresolved_and_is_not_guessed():
    conn = _db()
    assert _ids(conn, "deadlists")["Mystery Jam"] is None


def test_two_songs_with_one_normalised_name_are_ambiguous_and_never_merged():
    conn = connect(":memory:")
    load_dataset(
        conn,
        {
            "sources": [{"source_id": s, "name": s} for s in ("jerrybase", "deadlists")],
            "setlists": [
                _show("1977-05-05", "jerrybase", [("Jam", "/songs/1"), ("jam", "/songs/2")]),
                _show("1977-05-06", "deadlists", [("JAM", "")]),
            ],
        },
        configured_song_identity(),
    )
    assert _ids(conn, "deadlists")["JAM"] is None


def test_a_curated_alias_resolves_a_spelling_that_normalisation_cannot():
    conn = _db(
        {"songs": [{"song_id": "jb-9", "name": "Minglewood Blues", "aliases": ["New Minglewood"]}]}
    )
    conn.execute("DELETE FROM performances WHERE song_raw = 'Mystery Jam'")
    load_dataset(
        conn,
        {
            "sources": [],
            "setlists": [_show("1977-05-06", "deadlists", [("New Minglewood", "")])],
        },
        configured_song_identity(),
    )
    assert _ids(conn, "deadlists")["New Minglewood"] == "jb-9"


def _config_dir(tmp_path, songs_yaml):
    (tmp_path / "acts.yaml").write_text(
        "acts:\n  - {act_id: gd, name: GD, sources: {jerrybase: {band: GD, act_type: GD}}}\n"
    )
    (tmp_path / "songs.yaml").write_text(songs_yaml)
    return tmp_path / "acts.yaml"


def test_curated_aliases_load_from_songs_yaml_beside_the_acts_file(tmp_path):
    path = _config_dir(
        tmp_path, "songs:\n  - {song_id: jb-9, name: Minglewood Blues, aliases: [New Minglewood]}\n"
    )
    assert config.load(path).songs == [
        {"song_id": "jb-9", "name": "Minglewood Blues", "aliases": ["New Minglewood"]}
    ]


def test_a_curated_song_without_aliases_is_a_config_error(tmp_path):
    path = _config_dir(tmp_path, "songs:\n  - {song_id: jb-9, name: Minglewood Blues}\n")
    with pytest.raises(config.ConfigError):
        config.load(path)


def test_the_core_resolves_a_song_by_the_identity_a_source_offers():
    conn = connect(":memory:")
    load_dataset(
        conn,
        {
            "sources": [{"source_id": "fake", "name": "fake"}],
            "setlists": [
                _show("1977-05-05", "fake", [("Dark Star", "song/xyz"), ("Jam", "other")])
            ],
        },
        configured_song_identity(),
    )
    identity = lambda source, ref: "s-1" if (source, ref) == ("fake", "song/xyz") else None  # noqa: E731
    resolve_songs(conn, identity)
    assert dict(conn.execute("SELECT song_raw, song_id FROM performances")) == {
        "Dark Star": "s-1",
        "Jam": None,
    }
    assert dict(conn.execute("SELECT song_id, name FROM songs")) == {"s-1": "Dark Star"}


def test_a_source_that_offers_no_identity_never_claims_a_song():
    specs = [SourceSpec("plain", "src.sources.deadlists:create")]
    assert song_identity(specs)("plain", "/songs/7") is None
    assert song_identity(specs)("unlisted", "/songs/7") is None


def test_the_jerrybase_song_scheme_is_unchanged():
    identity = configured_song_identity()
    assert identity("jerrybase", "/songs/353") == "jb-353"
    assert identity("jerrybase", "/songs/353/x") is None
    assert identity("jerrybase", "") is None
    assert identity("deadlists", "/songs/353") is None
