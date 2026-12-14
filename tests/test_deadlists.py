"""deadlists: year list, setlist parsing, and attaching only where the date is unambiguous."""

from __future__ import annotations

from pathlib import Path

import httpx

from src.connector import no_song_identity
from src.dataset import merge_rows
from src.fetch import Fetcher
from src.load import load_dataset
from src.schema import connect
from src.sources import deadlists, jerrybase

FIX = Path(__file__).parent / "fixtures"
SHOW = (FIX / "deadlists" / "show_1114_embed.html").read_text(encoding="utf-8")
YEAR = (FIX / "deadlists" / "year_1977_may.html").read_text(encoding="utf-8")


def _fetcher(tmp_path, show_html=SHOW, show_status=200):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        if request.url.path == "/browse.php":
            return httpx.Response(200, text=YEAR)
        if show_status != 200:
            return httpx.Response(show_status)
        return httpx.Response(200, text=show_html)

    client = httpx.Client(
        transport=httpx.MockTransport(handler), headers={"user-agent": "t (+https://x.test)"}
    )
    return Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)


def test_year_list_gives_one_show_id_per_date():
    rows = deadlists.parse_year(YEAR)
    ids = {r.show_date: r.show_id for r in rows}
    assert ids["1977-05-08"] == "1114"
    assert len(ids) == len(rows)


def test_show_has_sets_segues_and_the_page_total():
    show = deadlists.parse_show(SHOW, "1114")
    assert (show.band, show.venue, show.location) == (
        "Grateful Dead",
        "Barton Hall - Cornell University",
        "Ithaca, NY",
    )
    assert show.declared_total == len(show.songs) == 20
    assert [s["set"] for s in show.songs][:1] == ["Set 1"]
    assert show.songs[6]["song"] == "Lazy Lightnin'" and show.songs[6]["segue"] is True
    assert {s["set"] for s in show.songs} == {"Set 1", "Set 2", "Encore"}


def test_single_show_date_gets_a_setlist_and_venue_facts(tmp_path):
    part, skipped = deadlists.collect(
        _fetcher(tmp_path), 1977, [("1977-05-08", 1, "Grateful Dead")]
    )
    assert skipped == []
    assert part["setlists"][0]["source_id"] == "deadlists"
    assert {f["field"] for f in part["facts"]} == {"venue", "location"}


def test_ambiguous_dates_and_wrong_band_are_skipped_with_a_reason(tmp_path):
    f = _fetcher(tmp_path)
    part, skipped = deadlists.collect(
        f, 1977, [("1977-05-08", 1, "Grateful Dead"), ("1977-05-08", 2, "Grateful Dead")]
    )
    assert part["setlists"] == [] and "several events" in skipped[0][1]
    part, skipped = deadlists.collect(f, 1977, [("1977-05-08", 1, "New Riders")])
    assert part["setlists"] == [] and "not 'New Riders'" in skipped[0][1]
    part, skipped = deadlists.collect(f, 1977, [("1977-02-01", 1, "Grateful Dead")])
    assert "0 deadlists shows" in skipped[0][1]


def test_truncated_page_is_not_loaded(tmp_path):
    broken = SHOW.replace("20 Songs", "25 Songs")
    part, skipped = deadlists.collect(
        _fetcher(tmp_path, broken), 1977, [("1977-05-08", 1, "Grateful Dead")]
    )
    assert part["setlists"] == [] and "page says 25" in skipped[0][1]


def test_two_sources_give_two_setlist_versions_and_no_first_source_wins(tmp_path):
    event = jerrybase.parse_event(
        (FIX / "jerrybase" / "event_19770508-01.html").read_text(encoding="utf-8"), "19770508-01", 1
    )
    data = jerrybase.to_dataset([event])
    part, _ = deadlists.collect(_fetcher(tmp_path), 1977, [("1977-05-08", 1, "Grateful Dead")])
    merge_rows(data, part)
    conn = connect(tmp_path / "x.db")
    load_dataset(conn, data, no_song_identity)
    sources = {
        r[0]
        for r in conn.execute(
            "SELECT source_id FROM setlist_versions WHERE show_date = '1977-05-08'"
        )
    }
    assert sources == {"jerrybase", "deadlists"}
    venues = {
        r[0]
        for r in conn.execute(
            "SELECT value FROM facts WHERE field = 'venue' AND show_date = '1977-05-08'"
        )
    }
    assert len(venues) >= 2
    assert conn.execute("SELECT COUNT(*) FROM conflicts WHERE field = 'venue'").fetchone()[0] >= 1


def test_a_failing_show_page_is_skipped_and_recorded_not_fatal(tmp_path):
    f = _fetcher(tmp_path, show_status=404)
    part, skipped = deadlists.collect(f, 1977, [("1977-05-08", 1, "Grateful Dead")])
    assert part["setlists"] == [] and "fetch failed" in skipped[0][1]
    assert part["unattached"][0]["show_date"] == "1977-05-08"
    assert part["unattached"][0]["source_id"] == "deadlists"


def test_every_skip_is_kept_as_an_unattached_record(tmp_path):
    part, skipped = deadlists.collect(
        _fetcher(tmp_path), 1977, [("1977-02-01", 1, "Grateful Dead")]
    )
    assert [(u["show_date"], u["reason"]) for u in part["unattached"]] == [
        (date, reason) for date, reason in skipped
    ]


def test_a_stored_show_page_is_not_requested_again(tmp_path):
    wanted = [("1977-05-08", 1, "Grateful Dead")]
    # the show page always fails, so any request for it would show up as a skip
    _, asked = deadlists.collect(_fetcher(tmp_path / "a", show_status=500), 1977, wanted)
    part, skipped = deadlists.collect(
        _fetcher(tmp_path / "b", show_status=500), 1977, wanted, held={("1977-05-08", 1)}
    )
    assert len(asked) == 1
    assert skipped == [] and part["setlists"] == [] and part["unattached"] == []


def test_a_setlist_entry_with_no_song_name_is_left_out_by_both_parsers():
    jerry = (
        '<h2>Setlist</h2><div class="stacked-field"><strong>Two - 1:35:00</strong>'
        '<span class="text-nowrap"><a href="/s/1">Truckin</a> &gt;</span>'
        '<span class="text-nowrap"><a href="/s/2"> </a></span>'
        '<span class="text-nowrap"><a href="/s/3">Stella Blue</a></span></div>'
    )
    from bs4 import BeautifulSoup

    parsed = jerrybase._parse_setlist(BeautifulSoup(jerry, "html.parser"))
    assert [(s["song"], s["position"]) for s in parsed] == [("Truckin", 1), ("Stella Blue", 2)]

    html = SHOW.replace("<tbody>", "<tbody><tr><td> </td></tr>", 1)
    names = [s["song"] for s in deadlists.parse_show(html, "1114").songs]
    assert "" not in names
    assert [s["position"] for s in deadlists.parse_show(html, "1114").songs] == list(
        range(1, len(names) + 1)
    )
