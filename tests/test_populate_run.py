"""The populate run end to end, offline: month building is replaced, everything else is real."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pytest

from src import populate_run
from src.fetch import FetchError
from src.runplan import RunSettings, Selection


def _month(key_year: int, key_month: int) -> dict[str, Any]:
    return {
        "sources": [{"source_id": "s", "name": "S"}],
        "facts": [
            {
                "show_date": f"{key_year}-{key_month:02d}-01",
                "show_number": 1,
                "field": "venue",
                "value": "V",
                "source_id": "s",
                "source_ref": "r",
            }
        ],
    }


@pytest.fixture
def out(tmp_path: Path) -> Path:
    return tmp_path / "out"


def _run(out: Path, build, settings: RunSettings | None = None, months=(1, 2)) -> int:
    populate_run.build_month = build  # restored by the fixture below
    return populate_run.populate(
        Selection([1967], list(months)),
        settings or RunSettings(),
        out,
        out.parent / "no-committed-data",
    )


@pytest.fixture(autouse=True)
def _restore_build_month():
    original = populate_run.build_month
    yield
    populate_run.build_month = original
    logging.getLogger().handlers.clear()


def test_a_clean_run_loads_every_month_and_verifies(out: Path):
    def build(fetcher, config, connectors, year, month, stored):
        return _month(year, month), []

    assert _run(out, build) == 0
    assert (out / "data" / "events.csv").exists()
    assert not (out / populate_run.CONTINUE).exists()


def test_a_fetch_failure_fails_the_run_after_the_other_months_load(out: Path):
    def build(fetcher, config, connectors, year, month, stored):
        if month == 1:
            raise FetchError("down")
        return _month(year, month), []

    assert _run(out, build) == 1
    assert "1967-02-01" in (out / "data" / "events.csv").read_text(encoding="utf-8")


def test_a_programming_error_propagates_with_its_traceback(out: Path):
    def build(fetcher, config, connectors, year, month, stored):
        raise KeyError("typo")

    with pytest.raises(KeyError):
        _run(out, build)


def test_an_exhausted_budget_leaves_the_continue_file(out: Path):
    def build(fetcher, config, connectors, year, month, stored):
        return _month(year, month), []

    assert _run(out, build, RunSettings(budget_minutes=0.0)) == 0
    assert (out / populate_run.CONTINUE).exists()


ACTIONS = RunSettings(
    run_id="populate-1",  # the first leg of the chain; the ledger names this leg instead
    github_run_id="777",
    run_url="https://github.com/o/r/actions/runs/777",
)


def _ledger(out: Path) -> list[dict[str, str]]:
    import csv

    with (out / "data" / "runs.csv").open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["status"] != "batch"]


def _ok(fetcher, config, connectors, year, month, stored):
    return _month(year, month), []


def test_a_finished_run_has_a_ledger_row_naming_its_github_run_and_page(out: Path):
    assert _run(out, _ok, ACTIONS) == 0
    [row] = _ledger(out)
    assert row["run_id"] == "populate-777"
    assert row["status"] == "ok"
    assert "https://github.com/o/r/actions/runs/777" in row["note"]
    assert "populate-1" in row["note"]  # the chain it belongs to


def test_a_run_with_failed_batches_still_has_a_failed_row_in_the_exports(out: Path):
    def build(fetcher, config, connectors, year, month, stored):
        if month == 1:
            raise FetchError("down")
        return _month(year, month), []

    assert _run(out, build, ACTIONS) == 1
    [row] = _ledger(out)
    assert (row["run_id"], row["status"]) == ("populate-777", "failed")


def test_a_run_that_stops_for_time_has_a_continued_row(out: Path):
    settings = RunSettings(github_run_id="777", budget_minutes=0.0)
    assert _run(out, _ok, settings) == 0
    assert [r["status"] for r in _ledger(out)] == ["continued"]


def test_a_crash_leaves_a_failed_row_and_still_raises(out: Path):
    def build(fetcher, config, connectors, year, month, stored):
        raise KeyError("typo")

    with pytest.raises(KeyError):
        _run(out, build, ACTIONS)
    assert [r["status"] for r in _ledger(out)] == ["failed"]


def test_an_interrupt_leaves_a_cancelled_row_and_the_finished_months(out: Path):
    def build(fetcher, config, connectors, year, month, stored):
        if month == 2:
            raise KeyboardInterrupt("signal 15")
        return _month(year, month), []

    with pytest.raises(KeyboardInterrupt):
        _run(out, build, ACTIONS)
    assert [r["status"] for r in _ledger(out)] == ["cancelled"]
    assert "1967-01-01" in (out / "data" / "events.csv").read_text(encoding="utf-8")


def test_earlier_ledger_rows_survive_a_later_failed_run(out: Path):
    assert _run(out, _ok, RunSettings(github_run_id="1")) == 0

    def build(fetcher, config, connectors, year, month, stored):
        raise KeyError("typo")

    committed = out / "data"
    populate_run.build_month = build
    with pytest.raises(KeyError):
        populate_run.populate(
            Selection([1967], [1]), RunSettings(github_run_id="2"), out, committed
        )
    assert [(r["run_id"], r["status"]) for r in _ledger(out)] == [
        ("populate-1", "ok"),
        ("populate-2", "failed"),
    ]
