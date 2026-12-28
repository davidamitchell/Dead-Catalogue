"""Home pages for groups of shows (W-0145): what counts as a show, and what a song's expected
number of shows is."""

from __future__ import annotations

from src.catalogue import Catalogue
from src.grouppages import group_pages
from src.groups import months, seasons, song_figures
from src.showbook import Play, Show


def _show(date: str, songs: str, number: int = 1) -> Show:
    plays = tuple(Play(s, s.title(), "Set 1", False) for s in songs.split())
    return Show(date, number, "Hall", "Town, CA", plays)


# Every month needs a show for a page; May 1970 and May 1971 are the ones looked at.
SHOWS = [
    *(_show(f"1969-{m:02d}-01", "z") for m in range(1, 13)),
    _show("1970-05-01", "a b"),
    _show("1970-05-02", ""),
    _show("1970-06-01", "a"),
    _show("1971-05-01", "b"),
    _show("1971-06-01", "c"),
]
BOOK = Catalogue.build(SHOWS, frozenset())


def test_expected_shows_come_from_the_same_years():
    may = [s for s in BOOK.every if s.month == 5 and s.year > 1969]
    found = {f.song: (f.shows, f.expected) for f in song_figures(BOOK, may)}
    # 1970: A in both setlists, B in one; 1971: B and C in one of two. May has one of each year's
    # setlists. Z was played only in years May is not counted in, so it is not expected at all.
    assert found == {"a": (1, 1.0), "b": (2, 1.0), "c": (0, 0.5)}


def test_a_month_page_counts_every_show_and_says_how_many_have_a_setlist():
    pages = group_pages(BOOK, months(BOOK.every))
    assert len(pages) == 13
    may = pages["may.html"]
    assert "<dt>Shows</dt><dd>4, 23.5% of all</dd><dt>With a setlist</dt><dd>3</dd>" in may
    assert "Every show (4)" in may and "../shows/1970-05-02.html" in may
    less = may[may.index("Less than expected") :]
    assert '<span>C</span><span class="count">0 shows, 0.5 expected</span>' in less
    assert (
        '<a href="may.html"><span>May</span><span class="count">4 shows, 1969 to 1971</span>'
        in (pages["index.html"])
    )


def test_every_show_is_in_one_season_and_a_season_links_its_three_months():
    kind = seasons(BOOK.every)
    assert sorted(s.key for g in kind.groups for s in g.shows) == [s.key for s in BOOK.every]
    winter = group_pages(BOOK, kind, [(months(BOOK.every), None)])["winter.html"]
    linked = [m for m in ("december", "january", "february", "march") if f"{m}.html" in winter]
    assert linked == ["december", "january", "february"]


def test_years_tied_for_the_most_shows_are_all_named():
    july = group_pages(BOOK, months(BOOK.every))["july.html"]
    year = '<a href="../years.html#{0}"><time>{0}</time></a>'
    assert f"<dt>Busiest year</dt><dd>{year.format(1969)}: 1 show</dd>" in july
    june = group_pages(BOOK, months(BOOK.every))["june.html"]
    tied = ", ".join(year.format(y) for y in (1969, 1970, 1971))
    assert f"<dt>Busiest years</dt><dd>{tied}: 1 show each</dd>" in june
