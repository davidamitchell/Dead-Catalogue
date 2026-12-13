"""The building blocks the core hands every connector (src/connector_kit.py)."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.config import ConfigError
from src.connector import Period, ShowRef
from src.connector_kit import REPO_ROOT, ShowsConnector, local_path, require_reader, shows_by_date
from src.dataset import (
    Skips,
    join_place,
    labelled,
    merge_rows,
    new_dataset,
    setlist_row,
    show_facts,
    unattached_row,
)


def test_a_new_dataset_names_its_source_and_starts_with_empty_tables():
    data = new_dataset("x", "The X")
    assert data == {
        "sources": [{"source_id": "x", "name": "The X"}],
        "facts": [],
        "setlists": [],
        "unattached": [],
    }


def test_a_new_dataset_can_name_other_tables():
    data = new_dataset("x", "The X", tables=("recordings", "unattached"))
    assert data == {
        "sources": [{"source_id": "x", "name": "The X"}],
        "recordings": [],
        "unattached": [],
    }


def test_an_unattached_row_carries_source_reference_date_and_reason():
    assert unattached_row("x", "1977-05-08", "why", "ref-1") == {
        "source_id": "x",
        "source_ref": "ref-1",
        "show_date": "1977-05-08",
        "reason": "why",
    }


def test_a_skip_is_recorded_as_unattached_and_as_a_dated_reason():
    data = new_dataset("x", "The X")
    skips = Skips("x", data)
    skips.record("1977-05-08", "no songs", "ref-1")
    assert data["unattached"] == [unattached_row("x", "1977-05-08", "no songs", "ref-1")]
    assert skips.skipped == [("1977-05-08", "no songs")]
    assert skips.labelled() == [("1977-05-08", "x: no songs")]


def test_labelled_prefixes_each_reason_with_the_source():
    assert labelled("x", [("d", "r")]) == [("d", "x: r")]


def test_show_facts_skip_empty_values_and_strip_the_rest_in_field_order():
    facts = show_facts(
        "x", "1977-05-08", 2, "ref", {"venue": " Barton Hall ", "location": "", "n": None}
    )
    assert facts == [
        {
            "show_date": "1977-05-08",
            "show_number": 2,
            "field": "venue",
            "value": "Barton Hall",
            "source_id": "x",
            "source_ref": "ref",
        }
    ]


def test_show_facts_skip_a_value_that_is_only_blanks():
    assert show_facts("x", "d", 1, "ref", {"venue": "  "}) == []


def test_join_place_keeps_the_parts_that_have_text():
    assert join_place("Ithaca", " NY ") == "Ithaca, NY"
    assert join_place(None, "NY", "") == "NY"
    assert join_place(None, "") == ""


def test_merge_rows_adds_new_keys_and_skips_rows_already_held_keeping_order():
    into = {"a": [{"n": 1}]}
    merge_rows(into, {"a": [{"n": 2}, {"n": 1}, {"n": 2}], "b": [{"n": 3}]})
    assert into == {"a": [{"n": 1}, {"n": 2}], "b": [{"n": 3}]}


def test_merge_rows_compares_nested_rows_by_value():
    songs = [{"song": "a", "tags": ["x"]}]
    into = {"setlists": [{"songs": songs}]}
    merge_rows(into, {"setlists": [{"songs": [{"song": "a", "tags": ["x"]}]}]})
    assert len(into["setlists"]) == 1


def test_merge_rows_leaves_duplicates_already_in_the_target_alone():
    into = {"a": [1, 1]}
    merge_rows(into, {"a": [1, 2]})
    assert into == {"a": [1, 1, 2]}


def test_merge_rows_is_not_quadratic():
    rows = [{"n": n} for n in range(20000)]
    into: dict[str, list[dict[str, int]]] = {}
    merge_rows(into, {"a": rows})
    merge_rows(into, {"a": rows})
    assert len(into["a"]) == 20000


def _show(date: str, number: int) -> ShowRef:
    return ShowRef("s", date, number, "Grateful Dead", "label")


def test_shows_by_date_keeps_only_the_period_and_groups_by_date():
    shows = [_show("1977-05-08", 1), _show("1977-05-08", 2), _show("1977-06-01", 1)]
    grouped = shows_by_date(shows, Period(1977, 5))
    assert list(grouped) == ["1977-05-08"]
    assert [s.show_number for s in grouped["1977-05-08"]] == [1, 2]


def test_local_path_needs_the_path_option():
    with pytest.raises(ConfigError, match="'path' is required"):
        local_path("x", {})


def test_local_path_resolves_a_relative_path_from_the_repository_root():
    assert local_path("x", {"path": "data/y"}) == REPO_ROOT / "data" / "y"


def test_local_path_keeps_an_absolute_path():
    assert local_path("x", {"path": "/tmp/y"}) == Path("/tmp/y")


def test_require_reader_rejects_a_reader_the_connector_does_not_build():
    require_reader("x", "local", "local")
    with pytest.raises(ConfigError, match="x: the remote reader is not built; only the local"):
        require_reader("x", "remote", "local")
    with pytest.raises(ConfigError, match="only the remote and local readers are built"):
        require_reader("x", "other", "remote", "local")


def test_a_setlist_row_cites_its_source_and_page():
    songs = [{"set": "Set 1", "position": 1, "song": "A"}]
    assert setlist_row("x", "1977-05-08", 2, "ref", songs) == {
        "show_date": "1977-05-08",
        "show_number": 2,
        "source_id": "x",
        "source_ref": "ref",
        "songs": songs,
    }


def test_a_shows_connector_has_nothing_new_to_report_and_is_a_shows_kind():
    class Mine(ShowsConnector):
        pass

    connector = Mine("m")
    assert (connector.kind, connector.source_id) == ("shows", "m")
    assert connector.new_dates(Period(1977, 5), None) == set()  # type: ignore[arg-type]
