import copy
import csv
import json
import sqlite3
from pathlib import Path

import pytest

from src.connector import no_song_identity
from src.export import export_all, import_all, table_rows
from src.load import load_dataset
from src.main import check, main
from src.schema import SCHEMA_VERSION, TABLES, connect
from src.validate import DatasetError

DUMMY = Path(__file__).parent / "fixtures" / "dummy.json"


@pytest.fixture
def dummy() -> dict:
    return json.loads(DUMMY.read_text(encoding="utf-8"))


def _rows(conn, table):
    return table_rows(conn, table)[1]


def test_loading_twice_changes_nothing(dummy):
    conn = connect(":memory:")
    first = load_dataset(conn, dummy, no_song_identity)
    snapshot = {t: _rows(conn, t) for t in ("events", "facts", "conflicts")}
    second = load_dataset(conn, dummy, no_song_identity)
    assert first == second
    assert snapshot == {t: _rows(conn, t) for t in snapshot}


def test_disagreeing_sources_keep_both_values_and_log_a_conflict(dummy):
    conn = connect(":memory:")
    load_dataset(conn, dummy, no_song_identity)
    venues = conn.execute(
        "SELECT value, source_id FROM facts WHERE field='venue' AND show_date='2000-01-01'"
        " ORDER BY source_id"
    ).fetchall()
    assert venues == [("Venue One", "dummy_a"), ("Venue 1", "dummy_b")]
    conflicts = conn.execute(
        "SELECT field, value_a, source_a, value_b, source_b FROM conflicts"
    ).fetchall()
    assert conflicts == [("venue", "Venue 1", "dummy_b", "Venue One", "dummy_a")]


def test_agreeing_sources_log_no_conflict(dummy):
    conn = connect(":memory:")
    load_dataset(conn, dummy, no_song_identity)
    assert conn.execute("SELECT COUNT(*) FROM conflicts WHERE field='city'").fetchone()[0] == 0


def test_first_source_does_not_win_and_order_does_not_matter(dummy):
    a_only = copy.deepcopy(dummy)
    b_only = copy.deepcopy(dummy)
    a_only["facts"] = [f for f in dummy["facts"] if f["source_id"] == "dummy_a"]
    b_only["facts"] = [f for f in dummy["facts"] if f["source_id"] == "dummy_b"]

    forward, backward = connect(":memory:"), connect(":memory:")
    load_dataset(forward, a_only, no_song_identity)
    load_dataset(forward, b_only, no_song_identity)
    load_dataset(backward, b_only, no_song_identity)
    load_dataset(backward, a_only, no_song_identity)
    for table in ("facts", "conflicts"):
        assert _rows(forward, table) == _rows(backward, table)


def test_a_source_changing_its_value_adds_a_row_and_a_conflict(dummy):
    conn = connect(":memory:")
    load_dataset(conn, dummy, no_song_identity)
    changed = copy.deepcopy(dummy)
    changed["facts"] = [dict(dummy["facts"][0], value="Venue Uno")]
    load_dataset(conn, changed, no_song_identity)
    values = {
        v
        for (v,) in conn.execute(
            "SELECT value FROM facts WHERE field='venue' AND source_id='dummy_a' AND show_date='2000-01-01'"
        )
    }
    assert values == {"Venue One", "Venue Uno"}


def test_early_and_late_shows_are_separate_events(dummy):
    conn = connect(":memory:")
    load_dataset(conn, dummy, no_song_identity)
    events = conn.execute(
        "SELECT show_number FROM events WHERE show_date='2000-02-02' ORDER BY 1"
    ).fetchall()
    assert events == [(1,), (2,)]


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d["facts"][0].update(show_date="not-a-date"),
        lambda d: d["facts"][0].update(show_number=0),
        lambda d: d["facts"][0].pop("source_ref"),
        lambda d: d["facts"][0].update(value=""),
    ],
)
def test_bad_record_loads_nothing(dummy, mutate):
    mutate(dummy)
    conn = connect(":memory:")
    with pytest.raises(DatasetError):
        load_dataset(conn, dummy, no_song_identity)
    assert conn.execute("SELECT COUNT(*) FROM facts").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM sources").fetchone()[0] == 0


def test_fact_for_unknown_source_is_rejected(dummy):
    dummy["facts"][0]["source_id"] = "nobody"
    conn = connect(":memory:")
    with pytest.raises(Exception):  # noqa: B017 - sqlite3.IntegrityError
        load_dataset(conn, dummy, no_song_identity)
    assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0


def test_exports_are_byte_identical_across_runs(dummy, tmp_path):
    conn = connect(":memory:")
    load_dataset(conn, dummy, no_song_identity)
    first = {p.name: p.read_bytes() for p in export_all(conn, tmp_path / "a")}
    load_dataset(conn, dummy, no_song_identity)
    second = {p.name: p.read_bytes() for p in export_all(conn, tmp_path / "b")}
    assert first == second
    assert set(first) == {f"{t}.csv" for t in TABLES}


def test_check_command_passes_on_dummy_data(tmp_path):
    assert check(DUMMY, tmp_path, no_song_identity) == 0


def test_cli_load_and_export(tmp_path):
    db = tmp_path / "c.db"
    assert main(["load", str(DUMMY), "--db", str(db)]) == 0
    assert main(["export", "--db", str(db), "--out", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "facts.csv").read_text().startswith("show_date,show_number,field")


def test_cli_reports_bad_dataset(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text('{"facts": [{"show_date": "x"}]}')
    assert main(["load", str(bad), "--db", str(tmp_path / "c.db")]) == 2
    assert "error:" in capsys.readouterr().err


def _setlist(songs, source="jerrybase", number=1):
    return {
        "show_date": "1970-02-14",
        "show_number": number,
        "source_id": source,
        "source_ref": f"https://example.test/{source}/{number}",
        "songs": songs,
    }


def _src(name="jerrybase"):
    return {"sources": [{"source_id": name, "name": name}]}


A = [
    {"set": "Set 1", "position": 1, "song": "Dark Star", "segue": True},
    {"set": "Set 1", "position": 2, "song": "St. Stephen"},
]


def test_setlist_loads_as_one_version_with_ordered_performances_and_segues():
    conn = connect(":memory:")
    load_dataset(conn, {**_src(), "setlists": [_setlist(list(reversed(A)))]}, no_song_identity)
    rows = conn.execute("SELECT position, song_raw, segue FROM performances ORDER BY position")
    assert rows.fetchall() == [(1, "Dark Star", 1), (2, "St. Stephen", 0)]
    assert conn.execute("SELECT COUNT(*) FROM setlist_versions").fetchone()[0] == 1


def test_changed_setlist_is_a_second_version_and_nothing_is_overwritten():
    conn = connect(":memory:")
    b = [{**A[0], "segue": False}, A[1]]
    for songs in (A, b, A):  # A, then B, then A again
        load_dataset(conn, {**_src(), "setlists": [_setlist(songs)]}, no_song_identity)
    assert conn.execute("SELECT COUNT(*) FROM setlist_versions").fetchone()[0] == 2
    assert conn.execute("SELECT COUNT(*) FROM performances").fetchone()[0] == 4


def test_two_shows_one_date_are_two_events_with_default_act():
    conn = connect(":memory:")
    load_dataset(
        conn,
        {**_src(), "setlists": [_setlist(A, number=1), _setlist(A, number=2)]},
        no_song_identity,
    )
    assert conn.execute("SELECT show_number, act_id FROM events ORDER BY 1").fetchall() == [
        (1, "grateful_dead"),
        (2, "grateful_dead"),
    ]


def test_changing_an_events_act_is_rejected():
    conn = connect(":memory:")
    ev = {"show_date": "1970-02-14", "show_number": 1}
    load_dataset(conn, {"events": [{**ev, "act_id": "dead_and_company"}]}, no_song_identity)
    with pytest.raises(DatasetError):
        load_dataset(conn, {"events": [{**ev, "act_id": "grateful_dead"}]}, no_song_identity)


def test_alias_cannot_move_to_another_song():
    conn = connect(":memory:")
    load_dataset(
        conn, {"songs": [{"song_id": "a", "name": "A", "aliases": ["Alpha"]}]}, no_song_identity
    )
    with pytest.raises(DatasetError):
        load_dataset(
            conn, {"songs": [{"song_id": "b", "name": "B", "aliases": ["Alpha"]}]}, no_song_identity
        )


def test_bad_setlist_loads_nothing():
    conn = connect(":memory:")
    bad = _setlist([A[0], {**A[1], "position": 1}])
    with pytest.raises(DatasetError):
        load_dataset(conn, {**_src(), "setlists": [bad]}, no_song_identity)
    assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0


def test_v1_database_is_migrated_with_rows_kept(tmp_path):
    path = tmp_path / "v1.db"
    old = sqlite3.connect(path)
    old.executescript(
        "CREATE TABLE sources (source_id TEXT PRIMARY KEY, name TEXT NOT NULL);"
        "CREATE TABLE events (show_date TEXT NOT NULL, show_number INTEGER NOT NULL,"
        " PRIMARY KEY (show_date, show_number));"
        "INSERT INTO events VALUES ('1970-02-14', 2);"
    )
    old.commit()
    old.close()
    conn = connect(path)
    assert conn.execute("SELECT show_date, show_number, act_id FROM events").fetchall() == [
        ("1970-02-14", 2, "grateful_dead")
    ]
    assert conn.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION


RECORDING_TABLES_DDL = (
    "CREATE TABLE recordings (source_id TEXT NOT NULL, recording_id TEXT NOT NULL,"
    " show_date TEXT NOT NULL, show_number INTEGER NOT NULL, source_ref TEXT NOT NULL);"
    "CREATE TABLE recording_facts (source_id TEXT NOT NULL, recording_id TEXT NOT NULL,"
    " field TEXT NOT NULL, value TEXT NOT NULL, source_ref TEXT NOT NULL);"
    "INSERT INTO recordings VALUES ('a', 'rec', '1977-05-08', 1, 'r');"
    "INSERT INTO recording_facts VALUES ('a', 'rec', 'taper', 'x', 'r');"
)


def test_a_database_holding_recording_tables_loses_them_and_keeps_its_shows(tmp_path):
    # Rule (ADR-0027): the catalogue holds shows only; connecting drops the recording tables.
    path = tmp_path / "v4.db"
    old = sqlite3.connect(path)
    old.executescript(
        "CREATE TABLE events (show_date TEXT NOT NULL, show_number INTEGER NOT NULL,"
        " act_id TEXT NOT NULL DEFAULT 'grateful_dead', PRIMARY KEY (show_date, show_number));"
        "INSERT INTO events VALUES ('1977-05-08', 1, 'grateful_dead');" + RECORDING_TABLES_DDL
    )
    old.commit()
    old.close()
    conn = connect(path)
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert not tables & {"recordings", "recording_facts"}
    assert conn.execute("SELECT * FROM events").fetchall() == [("1977-05-08", 1, "grateful_dead")]


def test_files_exported_with_recording_tables_import_and_export_without_them(tmp_path):
    # Rule (ADR-0027): an older export's recording files are not read back, and the next
    # export deletes them, while the show tables come through unchanged.
    events = "show_date,show_number,act_id\n1977-05-08,1,grateful_dead\n"
    (tmp_path / "events.csv").write_text(events, "utf-8")
    (tmp_path / "recordings.csv").write_text(
        "source_id,recording_id,show_date,show_number,source_ref\na,rec,1977-05-08,1,r\n",
        "utf-8",
    )
    (tmp_path / "recording_facts.csv").write_text(
        "source_id,recording_id,field,value,source_ref\na,rec,taper,x,r\n", "utf-8"
    )
    conn = connect(":memory:")
    import_all(conn, tmp_path, no_song_identity)
    export_all(conn, tmp_path)
    assert (tmp_path / "events.csv").read_text("utf-8") == events
    assert not (tmp_path / "recordings.csv").exists()
    assert not (tmp_path / "recording_facts.csv").exists()


def _claims(source, ref):
    return "thing" if (source, ref) == ("b", "r1") else None


def _venue(source, value):
    return {
        "show_date": "1970-02-14",
        "show_number": 1,
        "field": "venue",
        "value": value,
        "source_id": source,
        "source_ref": f"https://example.test/{source}",
    }


def _rewrite(path, keep, blank=()):
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        columns = list(reader.fieldnames or [])
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows({**r, **dict.fromkeys(blank, "")} for r in rows if keep(r))


def test_import_derives_the_same_tables_as_load(tmp_path):
    # Rule: load and import rebuild the derived tables through one step, so importing files
    # with every derived value removed gives back the tables the load derived.
    data = {
        "sources": [{"source_id": "a", "name": "A"}, {"source_id": "b", "name": "B"}],
        "facts": [_venue("a", "Fillmore"), _venue("b", "Winterland")],
        "songs": [{"song_id": "wheel", "name": "The Wheel"}],
        "setlists": [
            _setlist([{"set": "Set 1", "position": 1, "song": "Wheel"}], source="a"),
            _setlist(
                [{"set": "Set 1", "position": 1, "song": "Thing", "source_song_ref": "r1"}],
                source="b",
            ),
        ],
    }
    loaded = connect(":memory:")
    load_dataset(loaded, data, _claims)
    export_all(loaded, tmp_path)
    _rewrite(tmp_path / "conflicts.csv", lambda r: False)
    _rewrite(tmp_path / "song_aliases.csv", lambda r: False)
    _rewrite(tmp_path / "songs.csv", lambda r: r["song_id"] == "wheel")
    _rewrite(tmp_path / "performances.csv", lambda r: True, blank=("song_id",))
    imported = connect(":memory:")
    import_all(imported, tmp_path, _claims)
    derived = ("conflicts", "songs", "song_aliases", "performances")
    assert all(_rows(loaded, t) for t in derived)
    assert {t: _rows(imported, t) for t in derived} == {t: _rows(loaded, t) for t in derived}
