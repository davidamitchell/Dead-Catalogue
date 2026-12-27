"""People home pages (W-0143): identity, and which songs arrived and left with a musician."""

from __future__ import annotations

from src.catalogue import Catalogue
from src.groups import people
from src.lineup import stints
from src.peoplepages import people_pages
from src.showbook import Play, Show, musician


def _show(date: str, songs: str, *personnel: str) -> Show:
    plays = tuple(Play(s, s.title(), "Set 1", False) for s in songs.split())
    who = frozenset(personnel)
    return Show(date, 1, "Hall", "Town", plays, frozenset(map(musician, who)), personnel=who)


JERRY = "Jerry Garcia - electric guitar (lead), vocals"
SHOWS = [
    _show("1970-01-01", "a", JERRY),
    _show("1970-01-02", "a b", JERRY, "Tom Constanten - keyboards"),
    _show("1970-01-03", "b", JERRY, "Tom Constanten - keyboards, harpsichord"),
    _show("1970-01-04", "a", "Jerry Garcia - acoustic guitar, vocals"),
    _show("1972-01-01", "a", JERRY),
]


def _pages() -> dict[str, str]:
    book = Catalogue.build(SHOWS, frozenset())
    spells = stints(book.shows, max_absence=0, min_stint=1)
    return people_pages(book, people(book.every), spells, still_months=12)


def test_a_musician_is_one_person_whatever_instruments_are_named():
    pages = _pages()
    assert set(pages) == {"index.html", "jerry-garcia.html", "tom-constanten.html"}
    jerry = pages["jerry-garcia.html"]
    assert "<dt>Shows</dt><dd>5, 100.0% of all</dd>" in jerry
    assert '<tr><td>vocals</td><td class="num">5</td>' in jerry
    assert '<tr><td>acoustic guitar</td><td class="num">1</td>' in jerry


def test_songs_arrive_and_leave_with_the_stint_their_first_or_last_show_fell_in():
    pages = _pages()
    tom = pages["tom-constanten.html"]
    first = tom[tom.index("Songs first played") : tom.index("Songs last played")]
    last = tom[tom.index("Songs last played") : tom.index("Every show")]
    assert "songs/b.html" in first and "songs/a.html" not in first
    assert "songs/b.html" in last and "songs/a.html" not in last
    # A is still played at the band's last show, so it left with nobody.
    jerry = pages["jerry-garcia.html"]
    assert "songs/a.html" not in jerry[jerry.index("Songs last played") :]
