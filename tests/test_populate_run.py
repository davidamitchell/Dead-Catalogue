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
