"""The connector check step: a changed layout fails the month with a named error (ADR-0003 IMP-002).

Each case feeds a source's own saved fixture with its structure removed, not an empty but
valid page, and expects LayoutError. Markers are those the fixtures show.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from src.connector import LayoutError, Period, ReadContext, ShowRef, Stored
from src.sources import deadlists, jerrybase
from src.sources.deadlyarchive import create as create_deadlyarchive
from src.sources.gdshowsdb import create as create_gdshowsdb

FIX = Path(__file__).parent / "fixtures"


def _text(*parts: str) -> str:
    return FIX.joinpath(*parts).read_text(encoding="utf-8")


REDESIGNED = "<html><body><main><div class='grid'>Coming soon</div></main></body></html>"


# deadlists year page: one article.show-card per show, each with <strong> date and [data-url]


def test_deadlists_year_page_without_show_cards_is_a_layout_error():
    with pytest.raises(LayoutError, match="deadlists"):
        deadlists.parse_year(REDESIGNED)


def test_deadlists_year_card_without_its_date_or_link_is_a_layout_error():
    year = _text("deadlists", "year_1977_may.html")
    with pytest.raises(LayoutError, match="deadlists"):
        deadlists.parse_year(year.replace("<strong>", "<b>").replace("</strong>", "</b>"))
    with pytest.raises(LayoutError, match="deadlists"):
        deadlists.parse_year(year.replace("data-url=", "data-href="))


# deadlists show page: p.band-label, p.show-total and section.set


@pytest.mark.parametrize(
    "marker", ['class="band-label"', 'class="show-total"', 'class="panel set"'], ids=str
)
def test_deadlists_show_page_missing_a_marker_is_a_layout_error(marker):
    html = _text("deadlists", "show_1114_embed.html")
    assert marker in html
    with pytest.raises(LayoutError, match="deadlists"):
        deadlists.parse_show(html.replace(marker, 'class="x"'), "1114")


def test_deadlists_layout_change_fails_the_month_instead_of_skipping_every_date(tmp_path):
    import httpx

    from src.fetch import Fetcher

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(200, text=REDESIGNED)

    client = httpx.Client(
        transport=httpx.MockTransport(handler), headers={"user-agent": "t (+https://x.test)"}
    )
    fetcher = Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)
    with pytest.raises(LayoutError):
        deadlists.collect(fetcher, 1977, [("1977-05-08", 1, "Grateful Dead")])


# jerrybase year list: a table headed Date, Venue, Band, Category, Act Type


def test_jerrybase_year_page_without_the_events_table_is_a_layout_error():
    with pytest.raises(LayoutError, match="jerrybase"):
        jerrybase.parse_year(REDESIGNED)


def test_jerrybase_year_table_with_renamed_headings_is_a_layout_error():
    html = _text("jerrybase", "year_1970_jan_feb.html")
    with pytest.raises(LayoutError, match="jerrybase"):
        jerrybase.parse_year(html.replace("<th>Venue</th>", "<th>Place</th>"))


def test_jerrybase_year_table_with_a_valid_header_and_no_rows_is_a_valid_empty_year():
    html = _text("jerrybase", "year_1970_jan_feb.html")
    header_only = html[: html.index("<tbody>")] + "<tbody></tbody></table></body></html>"
    assert jerrybase.parse_year(header_only) == []


def test_jerrybase_year_row_that_lost_its_event_link_or_cells_is_a_layout_error():
    html = _text("jerrybase", "year_1970_jan_feb.html")
    with pytest.raises(LayoutError, match="jerrybase"):
        jerrybase.parse_year(html.replace('href="/events/', 'href="/shows/'))
    with pytest.raises(LayoutError, match="jerrybase"):
        jerrybase.parse_year(html.replace("<td>Private</td><td>Side-Project</td>", "", 1))


# jerrybase event page: <h4> headings for date and venue; the Setlist heading is optional


def test_jerrybase_event_page_without_its_headings_is_a_layout_error():
    with pytest.raises(LayoutError, match="jerrybase"):
        jerrybase.parse_event(REDESIGNED, "19770508-01")


def test_jerrybase_event_page_without_a_setlist_is_valid_and_has_no_songs():
    # live pages for events with no known setlist have no Setlist heading (1965-12-04)
    html = _text("jerrybase", "event_19770508-01.html")
    assert ">Setlist<" in html
    event = jerrybase.parse_event(html.replace(">Setlist<", ">Musicians<"), "19770508-01")
    assert event.songs == []


# gdshowsdb year file: keys YYYY/MM/DD[/N] holding mappings with a :uuid


def _gdshowsdb(tmp_path: Path, text: str):
    (tmp_path / "1977.yaml").write_text(text, encoding="utf-8")
    return create_gdshowsdb("gdshowsdb", "local", {"path": str(tmp_path)})


def _ctx(date: str = "1977-05-08") -> ReadContext:
    shows = [ShowRef("jerrybase", date, 1, "Grateful Dead", "")]
    return ReadContext(fetcher=None, config=None, stored=Stored(), shows=shows)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "text",
    [
        "",  # nothing at all
        "- just\n- a list\n",  # not a mapping of dates
        "shows:\n  :uuid: x\n",  # keys are no longer dates
        "1977/05/08: not a show\n",  # a date that holds no mapping
        "1977/05/08:\n  :venue: Barton Hall\n",  # a show without its :uuid
    ],
    ids=["empty", "list", "keys", "scalar", "no-uuid"],
)
def test_gdshowsdb_year_file_that_lost_its_structure_is_a_layout_error(tmp_path, text):
    with pytest.raises(LayoutError, match="gdshowsdb"):
        _gdshowsdb(tmp_path, text).read(Period(1977, 5), _ctx())


def test_gdshowsdb_song_without_its_name_is_a_layout_error(tmp_path):
    text = "1977/05/08:\n  :uuid: u\n  :sets:\n  - :songs:\n    - :uuid: s\n      :segued: false\n"
    with pytest.raises(LayoutError, match="gdshowsdb"):
        _gdshowsdb(tmp_path, text).read(Period(1977, 5), _ctx())


# deadlyarchive: shows.csv has date, venue, city, state; setlists.csv has show_date, set_name, title


def _deadlyarchive(tmp_path: Path, shows: str | None = None, setlists: str | None = None):
    for name in ("shows.csv", "setlists.csv"):
        shutil.copy(FIX / "deadlyarchive" / name, tmp_path / name)
    if shows is not None:
        (tmp_path / "shows.csv").write_text(shows, encoding="utf-8")
    if setlists is not None:
        (tmp_path / "setlists.csv").write_text(setlists, encoding="utf-8")
    return create_deadlyarchive("deadlyarchive", "local", {"path": str(tmp_path)})


@pytest.mark.parametrize("column", ["date", "venue", "city", "state"])
def test_deadlyarchive_shows_file_missing_a_column_is_a_layout_error(tmp_path, column):
    text = _text("deadlyarchive", "shows.csv").replace(column, column + "_x", 1)
    with pytest.raises(LayoutError, match="deadlyarchive"):
        _deadlyarchive(tmp_path, shows=text).read(Period(1977, 5), _ctx())


@pytest.mark.parametrize("column", ["show_date", "set_name", "title"])
def test_deadlyarchive_setlist_file_missing_a_column_is_a_layout_error(tmp_path, column):
    text = _text("deadlyarchive", "setlists.csv").replace(column, column + "_x", 1)
    with pytest.raises(LayoutError, match="deadlyarchive"):
        _deadlyarchive(tmp_path, setlists=text).read(Period(1977, 5), _ctx())


def test_deadlyarchive_empty_file_is_a_layout_error(tmp_path):
    with pytest.raises(LayoutError, match="deadlyarchive"):
        _deadlyarchive(tmp_path, shows="").read(Period(1977, 5), _ctx())
