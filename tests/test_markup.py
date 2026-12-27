"""The site build never writes a page whose markup breaks HTML's rules (the Output Rule)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.markup import InvalidPageError, tag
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
