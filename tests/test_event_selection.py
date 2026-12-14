"""Year-list parsing, act configuration and event selection."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from src import config as cfg
from src.connector import Period, ReadContext, Stored
from src.fetch import Fetcher
from src.pipeline import build_month
from src.registry import load_sources, make_connectors
from src.sources import jerrybase
from src.sources.archive_org import ArchiveOrgConnector
from src.sources.deadlists import DeadlistsConnector
from src.sources.jerrybase import JerrybaseConnector

FIX = Path(__file__).parent / "fixtures"


NAMES = {"grateful_dead": "Grateful Dead", "nrps": "New Riders"}
GD = {"band": "Grateful Dead", "act_type": "GD", "act_id": "grateful_dead"}
NRPS = {"band": "New Riders of the Purple Sage", "act_type": "Side-Project", "act_id": "nrps"}


def _selection(*acts, categories=("Public",)):
    return jerrybase.Selection.from_options(
        "jerrybase", {"acts": list(acts), "include_categories": list(categories)}
    )


def _row(event_id: str, date: str, band: str, category: str, act_type: str) -> str:
    return (
        f'<tr><td><a href="/events/{event_id}">{date}</a></td><td>Hall</td><td>{band}</td>'
        f"<td></td><td>{category}</td><td>{act_type}</td><td>x</td></tr>"
    )


def _year(*rows: str) -> str:
    head = "".join(
        f"<th>{h}</th>" for h in ("Date", "Venue", "Band", "Songs", "Category", "Act Type", "id")
    )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def test_year_fixture_parses_early_and_late_rows():
    rows = jerrybase.parse_year((FIX / "jerrybase" / "year_1970_jan_feb.html").read_text())
    by_id = {r.event_id: r for r in rows}
    assert by_id["19700214-01"].label == "Early" and by_id["19700214-02"].label == "Late"
    assert {r.band for r in rows} >= {"Grateful Dead", "New Riders of the Purple Sage"}
    assert {r.category for r in rows} >= {"Public", "Canceled"}


def test_selection_uses_config_and_reports_skips():
    html = _year(
        _row("19700214-01", "1970-02-14 [Sat] Early", "Grateful Dead", "Public", "GD"),
        _row("19700215-01", "1970-02-15 [Sun]", "Grateful Dead", "Canceled", "GD"),
        _row(
            "19700216-01",
            "1970-02-16 [Mon]",
            "New Riders of the Purple Sage",
            "Public",
            "Side-Project",
        ),
        _row("19700200-01", "1970-02-00 [Sun]", "Grateful Dead", "Public", "GD"),
    )
    chosen, skipped = jerrybase.select_events(jerrybase.parse_year(html), _selection(GD), "1970-02")
    assert chosen == [("19700214-01", "grateful_dead")]
    assert skipped == [
        ("19700215-01", "category Canceled"),
        ("19700200-01", "date has no day or month"),
    ]


def test_a_band_is_added_by_the_sources_options_alone():
    html = _year(
        _row(
            "19700216-01",
            "1970-02-16 [Mon]",
            "New Riders of the Purple Sage",
            "Public",
            "Side-Project",
        ),
    )
    chosen, _ = jerrybase.select_events(jerrybase.parse_year(html), _selection(GD, NRPS))
    assert chosen == [("19700216-01", "nrps")]


def test_the_categories_kept_are_the_sources_option():
    html = _year(_row("19700215-01", "1970-02-15 [Sun]", "Grateful Dead", "Canceled", "GD"))
    rows = jerrybase.parse_year(html)
    kept, _ = jerrybase.select_events(rows, _selection(GD, categories=("Public", "Canceled")))
    assert kept == [("19700215-01", "grateful_dead")]


@pytest.mark.parametrize(
    "options",
    [
        {},
        {"acts": []},
        {"acts": [{"band": "A"}]},
        {"acts": [GD], "include_categories": []},
    ],
)
def test_bad_source_options_are_rejected(options):
    with pytest.raises(cfg.ConfigError):
        jerrybase.create("jerrybase", "remote", options, NAMES)


def test_the_committed_options_select_the_grateful_dead():
    [spec] = [s for s in load_sources() if s.id == "jerrybase"]
    connector = jerrybase.create(spec.id, spec.reader, spec.options, NAMES)
    assert connector.selection.acts == {("Grateful Dead", "GD"): "grateful_dead"}


@pytest.mark.parametrize(
    "text",
    [
        "acts: []",
        "nothing: 1",
        "acts: [{act_id: a}]",
        "recheck_weeks: 0\nacts: [{act_id: a, name: A}]",
    ],
)
def test_bad_config_is_rejected(tmp_path, text):
    path = tmp_path / "acts.yaml"
    path.write_text(text)
    with pytest.raises(cfg.ConfigError):
        cfg.load(path)


def _month_fetcher(tmp_path, seen):
    year_html = _year(
        _row("19700214-01", "1970-02-14 [Sat] Early", "Grateful Dead", "Public", "GD"),
        _row("19700214-02", "1970-02-14 [Sat] Late", "Grateful Dead", "Public", "GD"),
        _row("19700215-01", "1970-02-15 [Sun]", "Grateful Dead", "Canceled", "GD"),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        url = request.url
        if url.path == "/robots.txt":
            return httpx.Response(404)
        seen.append(f"{url.host}{url.path}")
        if url.host == "www.deadlists.com":
            # a valid year page that has no show on these dates
            return httpx.Response(
                200, text=(FIX / "deadlists" / "year_1977_may.html").read_text(encoding="utf-8")
            )
        if url.host == "jerrybase.com" and url.path == "/events":
            return httpx.Response(200, text=year_html)
        if url.host == "jerrybase.com":
            name = url.path.rsplit("/", 1)[-1]
            return httpx.Response(
                200, content=(FIX / "jerrybase" / f"event_{name}.html").read_bytes()
            )
        if url.path == "/advancedsearch.php":
            return httpx.Response(
                200, content=(FIX / "archive_org" / "search_1970-02-14.json").read_bytes()
            )
        name = url.path.rsplit("/", 1)[-1]
        return httpx.Response(200, json={"metadata": {"identifier": name, "collection": ["etree"]}})

    client = httpx.Client(
        transport=httpx.MockTransport(handler), headers={"user-agent": "t (+https://x.test)"}
    )
    return Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)


def _month(fetcher, index=None, held=()):
    """One month through the three connectors; `index` stands in for the archive.org year list."""
    archive = ArchiveOrgConnector(year_index=index is not None, index=index)
    stored = Stored(pages={"jerrybase": set(held)})
    connectors = [
        JerrybaseConnector(_selection(GD), act_names=NAMES),
        DeadlistsConnector(),
        archive,
    ]
    return build_month(fetcher, cfg.load(), connectors, 1970, 2, stored)


def test_build_month_loads_events_with_their_act_and_a_reason_for_skips(tmp_path):
    fetcher = _month_fetcher(tmp_path, [])
    data, skipped = _month(fetcher)
    assert skipped[0] == ("19700215-01", "category Canceled")
    assert all(reason.startswith("deadlists:") for _, reason in skipped[1:])
    assert {(e["show_number"], e["act_id"]) for e in data["events"]} == {
        (1, "grateful_dead"),
        (2, "grateful_dead"),
    }
    assert data["acts"] == [{"act_id": "grateful_dead", "name": "Grateful Dead"}]


def test_a_show_carries_the_catalogue_act_name_not_the_sources_band_string(tmp_path):
    fetcher = _month_fetcher(tmp_path, [])
    connector = JerrybaseConnector(_selection(GD), act_names={"grateful_dead": "The Dead"})
    batch = connector.read(Period(1970, 2), ReadContext(fetcher, Stored()))
    assert {s.act_name for s in batch.shows} == {"The Dead"}


def test_an_act_the_catalogue_does_not_hold_is_a_configuration_error():
    options = {"acts": [GD]}
    with pytest.raises(cfg.ConfigError, match="grateful_dead"):
        jerrybase.create("jerrybase", "remote", options, {"nrps": "New Riders"})


def test_every_row_uses_the_configured_source_id(tmp_path):
    fetcher = _month_fetcher(tmp_path, [])
    connector = JerrybaseConnector(_selection(GD), "renamed", NAMES)
    data = connector.read(Period(1970, 2), ReadContext(fetcher, Stored())).data
    ids = {
        row.get("source_id")
        for table in ("facts", "setlists", "recordings", "unattached")
        for row in data[table]
    }
    assert ids == {"renamed"}


def test_the_committed_configuration_names_only_acts_the_catalogue_holds():
    names = {a.act_id: a.name for a in cfg.load().acts}
    make_connectors(load_sources(), names)


HELD = {("1970-02-14", 1), ("1970-02-14", 2)}


def _event_pages(seen):
    return [u for u in seen if u.startswith("jerrybase.com/events/")]


def test_a_stored_event_with_no_new_recording_is_not_fetched_again(tmp_path):
    seen: list[str] = []
    data, _ = _month(_month_fetcher(tmp_path, seen), index={}, held=HELD)
    assert _event_pages(seen) == []
    assert data["events"] == []


def test_a_new_recording_on_the_date_brings_its_events_back(tmp_path):
    seen: list[str] = []
    data, _ = _month(
        _month_fetcher(tmp_path, seen), index={"1970-02-14": ["gd1970-02-14.new"]}, held=HELD
    )
    assert sorted(_event_pages(seen)) == [
        "jerrybase.com/events/19700214-01",
        "jerrybase.com/events/19700214-02",
    ]
    assert len(data["events"]) == 2


def test_stored_events_are_ignored_without_a_year_index(tmp_path):
    seen: list[str] = []
    _month(_month_fetcher(tmp_path, seen), held=HELD)
    assert len(_event_pages(seen)) == 2


def _numbered(*rows: str) -> dict[str, int]:
    return jerrybase.number_of_the_day(jerrybase.parse_year(_year(*rows)))


def test_the_year_fixture_numbers_each_day_from_one_in_the_order_played():
    rows = jerrybase.parse_year((FIX / "jerrybase" / "year_1970_jan_feb.html").read_text())
    chosen, _ = jerrybase.select_events(rows, _selection(GD))
    by_id = {r.event_id: r for r in rows}
    numbers = jerrybase.number_of_the_day([by_id[i] for i, _ in chosen])
    # the site's suffixes are 02 and 03 here: its 01 that day is not a selected event
    assert numbers["19700103-02"] == 1 and numbers["19700103-03"] == 2
    assert numbers["19700214-01"] == 1 and numbers["19700214-02"] == 2
    assert numbers["19700204-01"] == 1  # the other "Late" row that day is another band
    # on every two-show date of the fixture, Early has the lower suffix: label and suffix agree
    shows_on = {by_id[i].date_text: [j for j in numbers if j[:8] == i[:8]] for i in numbers}
    for row_id, number in numbers.items():
        if len(shows_on[by_id[row_id].date_text]) == 2:
            assert number == {"Early": 1, "Late": 2}[by_id[row_id].label]


def test_a_lone_show_with_a_high_suffix_is_show_one():
    assert _numbered(_row("19771104-05", "1977-11-04 [Fri]", "Grateful Dead", "Public", "GD")) == {
        "19771104-05": 1
    }


def test_suffix_order_numbers_unlabelled_shows_and_closes_gaps():
    numbers = _numbered(
        _row("19700515-04", "1970-05-15 [Fri]", "Grateful Dead", "Public", "GD"),
        _row("19700515-02", "1970-05-15 [Fri]", "Grateful Dead", "Public", "GD"),
    )
    assert numbers == {"19700515-02": 1, "19700515-04": 2}


def test_early_and_late_labels_decide_the_order_over_the_suffix():
    numbers = _numbered(
        _row("19700103-02", "1970-01-03 [Sat] Late", "Grateful Dead", "Public", "GD"),
        _row("19700103-03", "1970-01-03 [Sat] Early", "Grateful Dead", "Public", "GD"),
    )
    assert numbers == {"19700103-03": 1, "19700103-02": 2}


def test_labels_that_do_not_tell_the_shows_apart_leave_the_suffix_order():
    numbers = _numbered(
        _row("19700204-02", "1970-02-04 [Wed] Late", "Grateful Dead", "Public", "GD"),
        _row("19700204-01", "1970-02-04 [Wed] Late", "Grateful Dead", "Public", "GD"),
        _row("19700205-03", "1970-02-05 [Thu] Late", "Grateful Dead", "Public", "GD"),
        _row("19700205-01", "1970-02-05 [Thu]", "Grateful Dead", "Public", "GD"),
    )
    assert numbers == {"19700204-01": 1, "19700204-02": 2, "19700205-01": 1, "19700205-03": 2}


def test_the_connector_reports_the_derived_number_and_keeps_the_page_as_reference(tmp_path):
    year_html = _year(
        _row("19700214-02", "1970-02-14 [Sat]", "Grateful Dead", "Public", "GD"),
        _row("19700214-01", "1970-02-14 [Sat]", "Jerry Garcia", "Private", "Side-Project"),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        if request.url.path == "/events":
            return httpx.Response(200, text=year_html)
        name = request.url.path.rsplit("/", 1)[-1]
        return httpx.Response(200, content=(FIX / "jerrybase" / f"event_{name}.html").read_bytes())

    client = httpx.Client(
        transport=httpx.MockTransport(handler), headers={"user-agent": "t (+https://x.test)"}
    )
    fetcher = Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)
    batch = JerrybaseConnector(_selection(GD), act_names=NAMES).read(
        Period(1970, 2), ReadContext(fetcher, Stored())
    )
    assert [(s.show_date, s.show_number) for s in batch.shows] == [("1970-02-14", 1)]
    assert {(f["show_number"], f["source_ref"]) for f in batch.data["facts"]} == {
        (1, "https://jerrybase.com/events/19700214-02")
    }
