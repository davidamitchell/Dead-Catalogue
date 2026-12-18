"""Resumable batches: each batch loads with its completion marker or not at all."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pytest

from src.batches import clear_markers, completed, run_batches, run_row
from src.connector import LayoutError
from src.export import export_all
from src.fetch import FetchError
from src.schema import connect
from tests.helpers import no_song_identity


def _data(day: str) -> dict[str, Any]:
    return {
        "sources": [{"source_id": "s", "name": "S"}],
        "facts": [
            {
                "show_date": day,
                "show_number": 1,
                "field": "venue",
                "value": "V",
                "source_id": "s",
                "source_ref": "r",
            }
        ],
    }


def _events(conn) -> list[str]:
    return [r[0] for r in conn.execute("SELECT show_date FROM events ORDER BY 1")]


def test_a_failed_batch_leaves_no_rows_or_marker_and_the_others_still_load():
    conn = connect(":memory:")

    def build(key: str) -> dict[str, Any]:
        if key == "1967-02":
            raise FetchError("boom")
        return _data(f"{key}-01")

    report = run_batches(
        conn, "r1", ["1967-01", "1967-02", "1967-03"], build, identity=no_song_identity
    )
    assert report.failed == {"1967-02": "FetchError: boom"}
    assert _events(conn) == ["1967-01-01", "1967-03-01"]
    assert completed(conn, "r1") == {"1967-01", "1967-03"}


def test_a_layout_change_fails_its_batch_and_the_others_still_load():
    conn = connect(":memory:")

    def build(key: str) -> dict[str, Any]:
        if key == "1967-02":
            raise LayoutError("page changed")
        return _data(f"{key}-01")

    report = run_batches(
        conn, "r1", ["1967-01", "1967-02", "1967-03"], build, identity=no_song_identity
    )
    assert report.failed == {"1967-02": "LayoutError: page changed"}
    assert _events(conn) == ["1967-01-01", "1967-03-01"]


def test_a_batch_that_breaks_while_loading_rolls_back_whole():
    conn = connect(":memory:")
    bad = _data("1967-01-01")
    bad["facts"].append({"show_date": "1967-01-02"})  # invalid: loads nothing
    report = run_batches(conn, "r1", ["1967-01"], lambda key: bad, identity=no_song_identity)
    assert list(report.failed) == ["1967-01"]
    assert _events(conn) == []
    assert completed(conn, "r1") == set()


def test_a_rerun_with_the_same_run_id_skips_completed_batches_and_retries_failed_ones():
    conn = connect(":memory:")
    calls: list[str] = []
    fail = {"1967-02"}

    def build(key: str) -> dict[str, Any]:
        calls.append(key)
        if key in fail:
            raise FetchError("slow")
        return _data(f"{key}-01")

    run_batches(conn, "r1", ["1967-01", "1967-02"], build, identity=no_song_identity)
    fail.clear()
    calls.clear()
    report = run_batches(conn, "r1", ["1967-01", "1967-02"], build, identity=no_song_identity)
    assert calls == ["1967-02"]
    assert report.skipped == ["1967-01"]
    assert report.failed == {}
    assert completed(conn, "r1") == {"1967-01", "1967-02"}


def test_a_new_run_id_does_not_skip_earlier_runs_batches():
    conn = connect(":memory:")
    run_batches(conn, "r1", ["1967-01"], lambda key: _data(f"{key}-01"), identity=no_song_identity)
    calls: list[str] = []
    run_batches(
        conn,
        "r2",
        ["1967-01"],
        lambda key: calls.append(key) or _data(f"{key}-01"),
        identity=no_song_identity,
    )
    assert calls == ["1967-01"]


def test_an_interrupt_stops_the_run_and_keeps_finished_batches():
    conn = connect(":memory:")

    def build(key: str) -> dict[str, Any]:
        if key == "1967-02":
            raise KeyboardInterrupt
        return _data(f"{key}-01")

    with pytest.raises(KeyboardInterrupt):
        run_batches(conn, "r1", ["1967-01", "1967-02", "1967-03"], build, identity=no_song_identity)
    assert completed(conn, "r1") == {"1967-01"}
    assert _events(conn) == ["1967-01-01"]


def test_a_killed_export_leaves_each_file_whole_and_no_temp_files(tmp_path: Path, monkeypatch):
    conn = connect(":memory:")
    run_batches(conn, "r1", ["1967-01"], lambda key: _data(f"{key}-01"), identity=no_song_identity)
    old = tmp_path / "old"
    export_all(conn, old)
    run_batches(conn, "r1", ["1967-02"], lambda key: _data(f"{key}-01"), identity=no_song_identity)
    new = tmp_path / "new"
    export_all(conn, new)
    live = tmp_path / "live"
    export_all(connect_from(old), live)
    real = os.replace
    seen = 0

    def dying(src, dst):
        nonlocal seen
        seen += 1
        if seen == 3:
            raise OSError("killed")
        real(src, dst)

    monkeypatch.setattr(os, "replace", dying)
    with pytest.raises(OSError):
        export_all(conn, live)
    monkeypatch.undo()
    names = sorted(p.name for p in live.iterdir())
    assert names == sorted(p.name for p in new.iterdir())
    for name in names:
        assert (live / name).read_bytes() in ((old / name).read_bytes(), (new / name).read_bytes())


def connect_from(data_dir: Path):
    from src.export import import_all

    conn = connect(":memory:")
    import_all(conn, data_dir, no_song_identity)
    return conn


def test_a_resume_keeps_the_first_runs_id_so_chained_resumes_still_match(tmp_path: Path):
    from src.batches import resolve_run_id

    assert resolve_run_id(tmp_path, "populate-1", resuming=False) == "populate-1"
    assert resolve_run_id(tmp_path, "populate-1", resuming=True) == "populate-1"
    assert resolve_run_id(tmp_path, "populate-2", resuming=True) == "populate-1"
    assert resolve_run_id(tmp_path, "populate-3", resuming=False) == "populate-3"


def test_a_run_past_its_deadline_starts_no_new_batch_and_says_it_stopped():
    conn = connect(":memory:")
    now = [0.0]

    def build(key: str) -> dict[str, Any]:
        now[0] += 10  # each batch takes ten seconds
        return _data(f"{key}-01")

    report = run_batches(
        conn,
        "r1",
        ["1967-01", "1967-02", "1967-03"],
        build,
        deadline=15,
        clock=lambda: now[0],
        identity=no_song_identity,
    )
    assert report.loaded == ["1967-01", "1967-02"]
    assert report.stopped is True
    assert completed(conn, "r1") == {"1967-01", "1967-02"}


def test_a_run_that_finishes_before_its_deadline_is_not_stopped():
    conn = connect(":memory:")
    report = run_batches(
        conn, "r1", ["1967-01"], lambda k: _data(f"{k}-01"), deadline=1e9, identity=no_song_identity
    )
    assert report.stopped is False


def test_each_batch_logs_progress_with_its_place_in_the_run(caplog):
    import logging

    conn = connect(":memory:")
    with caplog.at_level(logging.INFO, logger="batches"):
        run_batches(
            conn,
            "r1",
            ["1967-01", "1967-02"],
            lambda k: _data(f"{k}-01"),
            identity=no_song_identity,
        )
    lines = [r.event_fields for r in caplog.records if r.getMessage() == "progress"]
    assert [(f["done"], f["of"]) for f in lines] == [(1, 2), (2, 2)]
    assert lines[1]["batch"] == "1967-02"


def test_a_source_that_gave_nothing_is_named_in_a_partial_row():
    from src.batches import partial_rows

    skipped = [("x", "date unknown"), ("1985-07", "incomplete: jerrybase skipped after status 403")]
    assert partial_rows("r1", "1985-07", skipped) == [
        {
            "run_id": "r1",
            "started_at": "1985-07",
            "finished_at": "1985-07",
            "status": "partial",
            "note": "jerrybase skipped after status 403",
        }
    ]


def test_a_programming_error_in_a_batch_is_not_recorded_as_a_failure_and_rolls_back():
    conn = connect(":memory:")

    def build(key: str) -> dict[str, Any]:
        if key == "1967-02":
            raise KeyError("typo")
        return _data(f"{key}-01")

    with pytest.raises(KeyError):
        run_batches(conn, "r1", ["1967-01", "1967-02", "1967-03"], build, identity=no_song_identity)
    assert completed(conn, "r1") == {"1967-01"}


def test_a_programming_error_while_loading_is_not_swallowed():
    conn = connect(":memory:")

    def broken_export(key: str) -> None:
        raise AttributeError("bug")

    with pytest.raises(AttributeError):
        run_batches(
            conn,
            "r1",
            ["1967-01"],
            lambda k: _data(f"{k}-01"),
            after_load=broken_export,
            identity=no_song_identity,
        )


def test_clearing_markers_keeps_the_other_ledger_rows():
    conn = connect(":memory:")
    data = {**_data("1967-01-01"), "runs": [run_row("r1", "t0", "t1", "ok", "note")]}
    run_batches(conn, "r1", ["1967-01"], lambda key: data, identity=no_song_identity)
    assert completed(conn, "r1") == {"1967-01"}
    clear_markers(conn)
    assert completed(conn, "r1") == set()
    assert conn.execute("SELECT status FROM runs").fetchall() == [("ok",)]
