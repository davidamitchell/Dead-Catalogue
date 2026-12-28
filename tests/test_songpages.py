"""Song resource pages (W-0099): the figures each page states, and pages that need no script."""

from __future__ import annotations

from src.showbook import Play, Show
from src.songpages import song_pages

SEGMENTS = frozenset({"drums"})


def _show(date: str, rows: list[tuple[str, str, float | None]]) -> Show:
    return Show(
        date,
        1,
        "Venue",
        "Place",
        tuple(Play(s, s.title(), label, False, sec) for s, label, sec in rows),
    )


SHOWS = [
    _show(
        "1970-01-01",
        [
            ("a", "Set 1", 300.0),
            ("b", "Set 1", None),
            ("drums", "Set 1", None),
            ("c", "Set 1", None),
        ],
    ),
    _show("1971-01-01", [("a", "Set 1", 420.0), ("b", "Set 1", None)]),
    _show("1975-01-01", [("c", "Set 1", None), ("a", "Set 1", 360.0)]),
]


def test_a_song_page_states_the_figures_its_views_define():
    pages = song_pages(SHOWS, SEGMENTS, length_min_song=3, min_expected=3)
    a = pages["a.html"]
    assert "<dt>Shows played</dt><dd>3</dd>" in a
    assert (
        '<dt>First show</dt><dd class="alone"><a href="../shows/1970-01-01.html#a"><time>1970-01-01</time></a></dd>'
        in a
    )
    assert "Show opener (2 of 3 plays)" in a  # the slot it most often fills
    assert "6:00 over 3 timed performances" in a  # median of 300, 360, 420 seconds
    # Neighbours skip segments (A > B, and C before A), and link to the song's own page.
    assert '<a href="b.html"><span>B</span><span class="count">2</span></a>' in a
    assert '<a href="c.html"><span>C</span><span class="count">1</span></a>' in a
    # A song under the timed minimum gets no median, and says why.
    assert "Not given: 0 timed performances, under 3" in pages["b.html"]


def test_the_landing_pages_list_every_song_in_each_order():
    pages = song_pages(SHOWS, SEGMENTS, length_min_song=3, min_expected=3)
    assert {"index.html", "by-shows.html", "by-first.html"} <= set(pages)
    for name in ("index.html", "by-shows.html", "by-first.html"):
        assert all(f">{s}</span>" in pages[name] for s in ("A", "B", "C"))
    by_shows = pages["by-shows.html"]
    assert by_shows.index(">A<") < by_shows.index(">B<")  # 3 shows before 2


def test_a_song_is_reached_at_its_name_and_at_its_id():
    shows = [Show("1970-01-01", 1, "V", "P", (Play("jb-1", "Uncle John's Band", "Set 1", False),))]
    pages = song_pages(shows, SEGMENTS, length_min_song=3, min_expected=3)
    assert pages["uncle-john-s-band.html"] == pages["jb-1.html"]
    assert '<a href="uncle-john-s-band.html">' in pages["index.html"]


def test_every_performance_gives_its_gap_in_shows_and_in_days():
    c = song_pages(SHOWS, SEGMENTS, length_min_song=3, min_expected=3)["c.html"]
    table = c[c.index('<table class="perf">') :]
    assert '<span class="g-shows">debut</span>' in table
    # C at 1970-01-01 then 1975-01-01: one show between, 1,826 days.
    assert '<span class="g-shows">1</span><span class="g-days">1826 days</span>' in table
    # The date links to the show with the song marked.
    assert 'href="../shows/1975-01-01.html#c"' in table


def test_the_landing_page_gives_each_songs_gap_at_the_end_of_the_data():
    index = song_pages(SHOWS, SEGMENTS, length_min_song=3, min_expected=3)["index.html"]
    # B last played 1971-01-01: one show after it, 1,461 days to the last show on 1975-01-01.
    b = index[index.index(">B</span>") :]
    assert '<span class="g-shows">1 show</span><span class="g-days">1461 days</span>' in b


def test_bustouts_rank_shows_by_the_gap_of_the_song_they_brought_back():
    page = song_pages(SHOWS, SEGMENTS, length_min_song=3, min_expected=3)["bustouts.html"]
    by_shows = page[page.index('class="scroll g-shows"') : page.index('class="scroll g-days"')]
    # 1975-01-01 brought back C after one show and B never returned: it ranks first.
    assert by_shows.index("1975-01-01") < by_shows.index("1971-01-01")
    assert '<a href="c.html">C</a> (1)' in by_shows
    by_days = page[page.index('class="scroll g-days"') :]
    assert '<a href="c.html">C</a> (1826)' in by_days


def test_a_song_first_played_at_the_second_show_of_a_day_links_that_show():
    """Two shows on one date: the first-show link opens the show the song was played at."""
    early = _show("1969-06-20", [("a", "Set 1", None)])
    late = Show("1969-06-20", 2, "Venue", "Place", (Play("b", "B", "Set 1", False, None),))
    pages = song_pages([early, late, *SHOWS], SEGMENTS, length_min_song=3, min_expected=3)
    assert (
        '<a href="../shows/1969-06-20-2.html#b"><time>1969-06-20</time> (show 2)</a>'
        in (pages["b.html"])
    )
