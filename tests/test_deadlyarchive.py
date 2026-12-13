"""deadlyarchive connector: reads two local CSV files and follows shows found elsewhere."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.config import ConfigError
from src.connector import Period, ReadContext, ShowRef, Stored
from src.registry import SourceSpec, make_connectors
from src.sources.deadlyarchive import create

FIXTURES = Path(__file__).parent / "fixtures" / "deadlyarchive"

ACT_NAMES = {"grateful_dead": "Grateful Dead"}


def _show(date: str, number: int = 1) -> ShowRef:
    return ShowRef("jerrybase", date, number, "Grateful Dead", "")


def _read(shows: list[ShowRef], path: Path = FIXTURES):
    connector = create("deadlyarchive", "local", {"path": str(path)})
    ctx = ReadContext(fetcher=None, stored=Stored(), shows=shows)  # type: ignore[arg-type]
    return connector.read(Period(1977, 5), ctx)


def test_a_known_show_gets_its_setlist_in_file_order_with_normalised_set_names():
    [setlist] = _read([_show("1977-05-08")]).data["setlists"]
    assert [(s["set"], s["position"], s["song"], s["segue"]) for s in setlist["songs"]] == [
        ("Set 1", 1, "New Minglewood Blues", False),
        ("Set 1", 2, "Loser", False),
        ("Set 2", 3, "Scarlet Begonias", False),
        ("Set 2", 4, "Fire On The Mountain", False),
        ("Set 3", 5, "One More Saturday Night", False),
    ]
    assert (setlist["show_date"], setlist["show_number"]) == ("1977-05-08", 1)
    assert setlist["source_ref"] == "setlists.csv 1977-05-08"


def test_venue_and_location_facts_come_from_the_shows_file():
    facts = _read([_show("1977-05-08")]).data["facts"]
    assert {(f["field"], f["value"]) for f in facts} == {
        ("venue", "Barton Hall, Cornell University"),
        ("location", "Ithaca, NY"),
    }


def test_a_show_without_a_setlist_still_gives_its_venue():
    batch = _read([_show("1977-05-07")])
    assert batch.data["setlists"] == []
    assert ("venue", "Boston Garden") in {(f["field"], f["value"]) for f in batch.data["facts"]}


def test_an_unnamed_set_is_kept_under_an_explicit_label():
    [setlist] = _read([_show("1977-05-09")]).data["setlists"]
    assert setlist["songs"][0]["set"] == "Unlabelled set"


def test_a_date_with_several_known_shows_is_skipped_with_a_reason():
    batch = _read([_show("1977-05-08", 1), _show("1977-05-08", 2)])
    assert batch.data["setlists"] == [] and batch.data["facts"] == []
    assert [d for d, _ in batch.skipped] == ["1977-05-08"]


def test_a_known_show_the_dataset_lacks_is_skipped_with_a_reason():
    batch = _read([_show("1977-05-10")])
    assert [d for d, _ in batch.skipped] == ["1977-05-10"]


def test_it_needs_a_local_reader_and_a_path_with_both_files(tmp_path):
    with pytest.raises(ConfigError):
        create("deadlyarchive", "remote", {"path": str(FIXTURES)})
    with pytest.raises(ConfigError):
        create("deadlyarchive", "local", {"path": str(tmp_path)})


def test_the_registry_builds_it_from_configuration_alone():
    spec = SourceSpec(
        "deadlyarchive", "src.sources.deadlyarchive:create", "local", {"path": str(FIXTURES)}
    )
    [made] = make_connectors([spec], ACT_NAMES)
    assert made.source_id == "deadlyarchive"


def test_comment_lines_in_the_setlist_file_are_ignored():
    [setlist] = _read([_show("1977-05-09")]).data["setlists"]
    assert [s["song"] for s in setlist["songs"]] == ["Jack Straw"]
