"""Show home pages (W-0142): every show has a page, and its figures follow the views'."""

from __future__ import annotations

import re

from src.catalogue import Catalogue
from src.runs import find_runs
from src.showbook import Play, Show
from src.showpages import show_pages

SEGMENTS = frozenset({"drums"})


def _show(date: str, songs: str, number: int = 1, venue: str = "Hall") -> Show:
    rows = tuple(Play(s, s.title(), "Set 1", False, 61.0) for s in songs.split())
    return Show(date, number, venue, "Town, CA", rows)


SHOWS = [
    _show("1970-05-01", "a b"),
    _show("1970-05-02", "a drums", number=1),
    _show("1970-05-02", "", number=2),
    _show("1971-05-01", "b c b", venue="Park"),
]


def _pages() -> dict[str, str]:
    book = Catalogue.build(SHOWS, SEGMENTS)
    return show_pages(book, find_runs(book.every, SEGMENTS, max_gap=2, months=24))


def test_every_show_is_listed_and_has_a_page_with_or_without_a_setlist():
    pages = _pages()
    assert set(pages) == {
        "index.html",
        "1970-05-01.html",
        "1970-05-02.html",
        "1970-05-02-2.html",
        "1971-05-01.html",
    }
    for name in set(pages) - {"index.html"}:
        assert f'href="../shows/{name}"' in pages["index.html"]
    assert "No setlist recorded" in pages["1970-05-02-2.html"]


def test_the_setlist_gives_each_songs_gap_once_and_an_address_to_land_on():
    page = _pages()["1971-05-01.html"]
    # B was last played at the first show: one show with a setlist between, none counted for the
    # show without one. Played twice here, it is one target and one gap.
    row = '<tr id="b"><td><a href="../songs/b.html">B</a></td><td class="num">1:01</td><td class="num">1</td></tr>'
    assert row in page
    assert page.count('id="b"') == 1
    assert (
        '<tr id="c"><td><a href="../songs/c.html">C</a></td><td class="num">1:01</td><td class="num">debut</td></tr>'
        in page
    )


def test_a_show_links_its_run_its_neighbours_and_the_same_date_in_other_years():
    first = _pages()["1970-05-01.html"]
    run = first[first.index("The same run") : first.index("On this date")]
    assert '<a href="../shows/1970-05-02.html">' in run
    assert '<a href="../shows/1971-05-01.html">' in first[first.index("On this date") :]
    # Previous and next say so in words; the end with no show says there is none (W-0155).
    assert (
        '<a href="1970-05-02.html" rel="next" class="step-link"><strong>Next show ›</strong>'
        "<span><time>1970-05-02</time></span></a>" in first
    )
    assert "<strong>‹ Previous show</strong><span>None</span></span>" in first
    assert 'rel="prev"' not in first
    # They come straight after the heading, as on One show and Year in review (W-0176).
    assert re.search(r'</h1>\s*<nav class="steps"', first)


def test_a_show_whose_only_sets_were_left_out_says_what_was_recorded():
    session = Show("1970-05-03", 1, "Studio", "Town, CA", (), left_out=("Session",))
    page = show_pages(Catalogue.build([*SHOWS, session], SEGMENTS), [])["1970-05-03.html"]
    assert "No setlist for the show, only: Session" in page and "No setlist recorded" not in page


def test_a_run_links_its_nights_without_a_setlist():
    shows = [_show("1970-05-01", "a"), _show("1970-05-02", ""), _show("1970-05-03", "a")]
    book = Catalogue.build([*shows, _show("1970-06-01", "a", venue="Park")], SEGMENTS)
    page = show_pages(book, find_runs(book.every, SEGMENTS, 2, 6))["1970-05-01.html"]
    run = page[page.index("The same run") :]
    assert "../shows/1970-05-02.html" in run and "../shows/1970-05-03.html" in run
