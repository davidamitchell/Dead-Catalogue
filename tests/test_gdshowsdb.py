"""gdshowsdb connector: reads a local YAML dataset and follows shows found elsewhere."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.config import ConfigError
from src.connector import Period, ReadContext, ShowRef, Stored
from src.registry import SourceSpec, make_connectors
from src.sources.gdshowsdb import create

FIXTURES = Path(__file__).parent / "fixtures" / "gdshowsdb"

ACT_NAMES = {"grateful_dead": "Grateful Dead"}


def _connector():
    return create("gdshowsdb", "local", {"path": str(FIXTURES)})


def _show(date: str, number: int = 1) -> ShowRef:
    return ShowRef("jerrybase", date, number, "Grateful Dead", "")


def _read(shows: list[ShowRef], month: int = 5, year: int = 1977):
    ctx = ReadContext(fetcher=None, stored=Stored(), shows=shows)  # type: ignore[arg-type]
    return _connector().read(Period(year, month), ctx)


def test_a_known_show_gets_its_setlist_and_venue_facts():
    batch = _read([_show("1977-05-08")])
    [setlist] = batch.data["setlists"]
    assert (setlist["show_date"], setlist["show_number"], setlist["source_id"]) == (
        "1977-05-08",
        1,
        "gdshowsdb",
    )
    assert [(s["set"], s["position"], s["song"], s["segue"]) for s in setlist["songs"]] == [
        ("Set 1", 1, "New Minglewood Blues", False),
        ("Set 1", 2, "Loser", True),
        ("Set 2", 3, "Scarlet Begonias", True),
        ("Set 2", 4, "Fire On The Mountain", False),
    ]
    facts = {(f["field"], f["value"]) for f in batch.data["facts"]}
    assert facts == {
        ("venue", "Barton Hall, Cornell University"),
        ("location", "Ithaca, NY"),
    }
    assert setlist["source_ref"] == "22222222-2222-4222-8222-222222222221"


def test_only_shows_other_sources_found_are_read():
    batch = _read([_show("1977-05-08")])
    assert [s["show_date"] for s in batch.data["setlists"]] == ["1977-05-08"]
    assert batch.skipped == []


def test_a_date_with_two_shows_here_is_skipped_with_a_reason_not_guessed():
    batch = _read([_show("1977-05-09")])
    assert batch.data["setlists"] == []
    [(date, reason)] = batch.skipped
    assert date == "1977-05-09" and "gdshowsdb" in reason


def test_a_date_with_two_known_shows_is_skipped_because_the_numbers_are_not_comparable():
    batch = _read([_show("1977-05-08", 1), _show("1977-05-08", 2)])
    assert batch.data["setlists"] == []
    assert [d for d, _ in batch.skipped] == ["1977-05-08"]


def test_a_known_show_the_dataset_lacks_is_skipped_with_a_reason():
    batch = _read([_show("1977-05-10")])
    assert batch.data["setlists"] == []
    assert [d for d, _ in batch.skipped] == ["1977-05-10"]


def test_a_missing_year_file_skips_the_shows_and_does_not_fail():
    batch = _read([_show("1978-05-08")], year=1978)
    assert batch.data["setlists"] == []
    assert len(batch.skipped) == 1


def test_it_makes_no_requests_and_is_a_shows_connector():
    connector = _connector()
    assert (connector.kind, connector.source_id) == ("shows", "gdshowsdb")


def test_it_needs_a_local_reader_and_a_path():
    with pytest.raises(ConfigError):
        create("gdshowsdb", "remote", {"path": str(FIXTURES)})
    with pytest.raises(ConfigError):
        create("gdshowsdb", "local", {})


def test_the_registry_builds_it_from_configuration_alone():
    spec = SourceSpec("gdshowsdb", "src.sources.gdshowsdb:create", "local", {"path": str(FIXTURES)})
    [made] = make_connectors([spec], ACT_NAMES)
    assert made.source_id == "gdshowsdb"
