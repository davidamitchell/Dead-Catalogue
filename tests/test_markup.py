"""The site build never writes a page whose markup breaks HTML's rules (the Output Rule)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.markup import InvalidPageError, Names, tag
from src.pages import NAV, page, write_pages


@pytest.mark.parametrize(
    "body",
    [
        '<a href="x"><a href="y">nested link</a></a>',
        "<ul><p>not an item</p></ul>",
        "<div><span>closed out of order</div></span>",
        '<p id="x"></p><p id="x"></p>',
        "<p><div>block in a paragraph</div></p>",
        "<div>never closed",
        "<details><p>no summary</p></details>",
        "<dl><dt>a term alone</dt></dl>",
    ],
)
def test_a_page_with_broken_markup_stops_the_build_and_writes_nothing(tmp_path, body):
    with pytest.raises(InvalidPageError, match=r"songs/b\.html"):
        write_pages(tmp_path / "songs", {"a.html": page("A", ""), "b.html": page("B", body)})
    assert not (tmp_path / "songs").exists()


def test_a_value_from_the_data_cannot_break_the_markup():
    built = tag("a", 'Truckin\' <"&">', href='x" onclick="y')
    assert built == (
        '<a href="x&quot; onclick=&quot;y">Truckin&#x27; &lt;&quot;&amp;&quot;&gt;</a>'
    )


def test_every_hand_written_page_carries_the_same_navigation():
    for path in Path("docs").glob("*.html"):
        nav = path.read_text(encoding="utf-8").split("<nav>")[1].split("</nav>")[0]
        assert tuple(re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', nav)) == NAV, path.name


NAMED = Names(frozenset({"Althea", "1977"}), frozenset({"1977-05-08"}))


@pytest.mark.parametrize(
    "body",
    [
        "<p>Althea</p>",
        "<table><tr><td>Althea</td></tr></table>",
        "<p>First played 1977-05-08 at Barton Hall</p>",
        '<table><tr><td class="num">1977-05-08</td></tr></table>',
    ],
)
def test_a_name_with_a_page_left_as_plain_text_stops_the_build(tmp_path, body):
    """W-0154, ADR-0035."""
    with pytest.raises(InvalidPageError, match=r"a\.html"):
        write_pages(tmp_path / "songs", {"a.html": page("A", body)}, named=NAMED)


@pytest.mark.parametrize(
    "body",
    [
        '<p><a href="althea.html">Althea</a>, first on <a href="x">1977-05-08</a></p>',
        "<h1>Althea</h1>",
        "<details><summary>1977</summary><p>Shows</p></details>",
        "<svg><text>1977</text></svg>",
        '<table><tr><td class="num">1977</td></tr></table>',
        '<table><tr><td class="venue">Althea</td></tr></table>',
        "<p>1977-05-09 had no show, and Altheas is another word</p>",
    ],
)
def test_links_headings_labels_charts_and_counts_pass(tmp_path, body):
    write_pages(tmp_path / "songs", {"a.html": page("A", body)}, named=NAMED)
    assert (tmp_path / "songs" / "a.html").exists()


def test_every_page_script_that_makes_links_loads_the_link_helpers_first():
    for path in Path("docs").glob("*.html"):
        scripts = re.findall(r'<script src="([^"]+)"', path.read_text(encoding="utf-8"))
        assert scripts[0] == "js/links.js", path.name
