"""Run selection and settings are read from arguments and the environment."""

from __future__ import annotations

import pytest

from src.runplan import RunSettings, Selection, parse_selection


def test_no_arguments_select_may_1977():
    assert parse_selection([]) == Selection(years=[1977], months=[5])


def test_a_year_alone_selects_may():
    assert parse_selection(["1969"]) == Selection(years=[1969], months=[5])


def test_a_year_range_and_listed_months():
    sel = parse_selection(["1967-1969", "1", "3"])
    assert sel == Selection(years=[1967, 1968, 1969], months=[1, 3])


def test_all_selects_every_month_and_blank_months_are_ignored():
    assert parse_selection(["1970", "all"]).months == list(range(1, 13))
    assert parse_selection(["1970", "", "2"]).months == [2]


def test_a_year_that_is_not_a_number_raises_value_error():
    with pytest.raises(ValueError):
        parse_selection(["not-a-year"])


def test_batch_keys_run_year_by_year_and_month_by_month():
    assert Selection([1967, 1968], [1, 12]).batch_keys() == [
        "1967-01",
        "1967-12",
        "1968-01",
        "1968-12",
    ]


def test_the_default_run_id_names_the_selection():
    assert Selection([1967, 1968], [1, 3]).default_run_id() == "populate-1967-1968-1-3"


def test_settings_read_the_environment_once():
    s = RunSettings.from_environ({"RESUME": "1", "RUN_ID": "populate-9", "BUDGET_MINUTES": "2"})
    assert s == RunSettings(resume=True, run_id="populate-9", budget_minutes=2.0)


def test_settings_default_to_no_resume_no_id_and_no_budget():
    s = RunSettings.from_environ({})
    assert not s.resume and s.run_id is None
    assert s.seconds_left() > 1e9


def test_an_empty_resume_variable_is_not_a_resume():
    assert not RunSettings.from_environ({"RESUME": ""}).resume


def test_settings_name_the_github_run_and_its_page():
    s = RunSettings.from_environ(
        {
            "GITHUB_RUN_ID": "123",
            "GITHUB_SERVER_URL": "https://github.com",
            "GITHUB_REPOSITORY": "o/r",
        }
    )
    assert s.run_url == "https://github.com/o/r/actions/runs/123"
    assert s.ledger_id("populate-9") == "populate-123"


def test_settings_outside_actions_keep_the_run_id_and_have_no_page():
    s = RunSettings.from_environ({})
    assert s.run_url is None
    assert s.ledger_id("populate-9") == "populate-9"
