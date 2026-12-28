"""What every resource page shares (W-0099, W-0142, ADR-0032): the template, the navigation, the
blocks pages are built from, the links to a show, a year or a weekday, and writing the pages out.

A name that has a page is always a link to it (ADR-0035); `write_pages` checks that it is.

A page's folder sits one level below the site, so its links start with `../`. Pages are build
output, never committed (ADR-0011).
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from datetime import date
from html import escape
from pathlib import Path

from src.markup import NOTHING, Html, Names, check_page, join, tag
from src.showbook import Show

NAV = (
    ("index.html", "Dead Catalogue"),
    ("songs/index.html", "Songs"),
    ("shows/index.html", "Shows"),
    ("people/index.html", "People"),
    ("states/index.html", "States"),
    ("months/index.html", "Months"),
    ("seasons/index.html", "Seasons"),
    ("years.html", "Year in review"),
    ("across.html", "Across the years"),
    ("show.html", "One show"),
    ("runs.html", "Runs"),
    ("settwo.html", "Set two"),
    ("oddities.html", "Oddities"),
    ("repertoire.html", "Repertoire"),
    ("turnover.html", "Turnover"),
    ("walker.html", "Song walker"),
    ("suites.html", "Suites"),
    ("affinity.html", "Affinity"),
    ("slots.html", "Slots"),
    ("showmap.html", "Show map"),
    ("lineup.html", "Lineup"),
    ("lengths.html", "Song length"),
)


def page(title: str, body: str, current: str = "", canonical: str = "", script: str = "") -> str:
    """The one template: head, the site's navigation (paths relative to the pages folder, one level below the site), body."""
    links = "\n    ".join(
        f'<a href="../{href}"{' aria-current="page"' if href == current else ""}>{escape(name)}</a>'
        for href, name in NAV
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · Dead Catalogue</title>
  <link rel="stylesheet" href="../site.css">{f'{chr(10)}  <link rel="canonical" href="{canonical}">' if canonical else ""}
</head>
<body>
  <header class="site"><nav>
    {links}
  </nav></header>
  <main class="res">
{body}
  </main>
{script}
</body>
</html>
"""


def more(href: str, text: str) -> Html:
    """A link that stands alone, drawn as a list row so its tap target is 78px high."""
    return Html(
        f'    <ul class="links"><li><a href="{href}"><span>{escape(text)}</span></a></li></ul>'
    )


def slug(name: str) -> str:
    """An address made from a song's name (W-0121): lower case, runs of other characters as one
    hyphen, so "Ain't It Crazy (The Rub)" is "ain-t-it-crazy-the-rub"."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def minutes(seconds: float) -> str:
    t = round(seconds)
    return f"{t // 60}:{t % 60:02d}"


def bar_rows(rows: Iterable[tuple[str, int, str]], head: tuple[str, str]) -> Html:
    """A table whose last column draws each value as a bar: values stay visible as numbers."""
    rows = list(rows)
    top = max((n for _, n, _ in rows), default=0) or 1
    body = "\n".join(
        f"      <tr>{tag('td', label)}"
        f'<td class="num">{escape(shown)}</td>'
        f'<td class="barcell"><span class="bar" style="width:{round(100 * n / top)}%"></span></td></tr>'
        for label, n, shown in rows
    )
    return Html(
        f'    <div class="scroll"><table class="bars">\n'
        f'      <thead><tr><th>{escape(head[0])}</th><th class="num">{escape(head[1])}</th><th></th></tr></thead>\n'
        f"      <tbody>\n{body}\n      </tbody>\n    </table></div>"
    )


def year_bars(heights: Mapping[int, float], note: str, label: str) -> Html:
    """Bars for a run of years, each height from 0 to 1, with a note on the scale at the top."""
    years = sorted(heights)
    w, h, left, bottom = 320, 120, 4, 18
    step = (w - 2 * left) / len(years)
    bars = []
    for i, y in enumerate(years):
        bh = heights[y] * (h - bottom - 18)
        if bh:
            bars.append(
                f'<rect x="{left + i * step + 1:.1f}" y="{h - bottom - bh:.1f}" width="{step - 2:.1f}" '
                f'height="{bh:.1f}" fill="var(--series-1)"></rect>'
            )
    ticks = "".join(
        f'<text x="{left + i * step + step / 2:.1f}" y="{h - 4}" text-anchor="middle">{y}</text>'
        for i, y in enumerate(years)
        if y % 10 == 0
    )
    ticks += f'<text x="{left}" y="12">{escape(note)}</text>'
    return Html(
        f'    <svg class="mini" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
        f'<line x1="{left}" x2="{w - left}" y1="{h - bottom}" y2="{h - bottom}" stroke="var(--rule)"></line>'
        f'{"".join(bars)}<g class="axis">{ticks}</g></svg>'
    )


def page_href(folder: str, address: str) -> str:
    """A page's address from another resource folder."""
    return f"../{folder}/{address}.html"


def count(n: int, one: str) -> str:
    return f"{n:,} {one}" if n == 1 else f"{n:,} {one}s"


def show_day(show: Show) -> str:
    """A show's date, naming the show of the day when it is not the first."""
    return show.date if show.number == 1 else f"{show.date} (show {show.number})"


def show_when(show: Show) -> Html:
    """A show's date as `show_day` words it, marked as a date."""
    return join(tag("time", show.date), show_day(show).removeprefix(show.date))


def show_name(show: Show) -> str:
    """The show's address without its folder or ending: the date, and the show of the day after
    a dash when it is not the first."""
    return show.date if show.number == 1 else f"{show.date}-{show.number}"


def show_href(show: Show, song_address: str = "") -> str:
    """The show's page, from another resource folder; with a song's address, at that song."""
    return page_href("shows", show_name(show)) + (f"#{song_address}" if song_address else "")


def show_link(show: Show) -> Html:
    return tag("a", show_when(show), href=show_href(show))


def year_link(year: int | str) -> Html:
    return tag("a", year_text(year), href=f"../years.html#{year}")


def year_text(year: int | str) -> Html:
    return tag("time", str(year))


def weekday_link(day: str) -> Html:
    name = f"{date.fromisoformat(day):%A}"
    return tag("a", name, href=f"../weekdays.html?day={name.lower()}")


def measure(name: str, entry: str) -> Html:
    """A measure's name, linked to what it counts (docs/js/measures.js holds the entries)."""
    return tag("a", name, href=f"../glossary.html#{entry}")


def lead(figures: Iterable[tuple[str, str]]) -> Html:
    """The page's key figures, first on the page: numbers, never sentences (W-0097)."""
    items = [
        tag("div", tag("strong", value), tag("span", label), class_="lead-item")
        for value, label in figures
    ]
    return tag("div", *items, class_="lead", role="group", aria_label="Key figures")


def link_rows(rows: Iterable[tuple[str, str, str]]) -> Html:
    """A list of links, each a (address, name, figure) row 78px high."""
    items = [
        tag(
            "li",
            tag("a", tag("span", name), tag("span", figure, class_="count"), href=href),
        )
        for href, name, figure in rows
    ]
    return tag("ul", join(*items, sep="\n"), class_="links")


def show_rows(shows: Iterable[Show]) -> Html:
    """A row per show: its day, then its venue and place."""
    return link_rows(
        (show_href(s), show_when(s), ", ".join(x for x in (s.venue, s.location) if x))
        for s in shows
    )


def section(heading: str, subtitle: str, *content: str) -> Html:
    """A heading, the line naming the measure, unit and period, and the content."""
    return join(tag("h2", heading), tag("p", subtitle, class_="chart-sub"), *content, sep="\n")


def stats(rows: Iterable[tuple[str, str]]) -> Html:
    # A value that is only a link is a full touch target; a link in a phrase is not.
    alone = re.compile(r"<a [^>]*>(?:(?!</a>).)*</a>")
    return tag(
        "dl",
        *(
            join(tag("dt", k), tag("dd", v, class_="alone" if alone.fullmatch(v) else None))
            for k, v in rows
        ),
        class_="stats",
    )


def steps(thing: str, before: tuple[str, str] | None, after: tuple[str, str] | None) -> Html:
    """Previous and next (W-0155), each an (address, name) link; an end with nothing keeps its
    place so the other does not move. The view pages draw the same with docs/js/links.js."""

    def one(word: str, rel: str, to: tuple[str, str] | None) -> Html:
        label = tag("strong", f"‹ {word} {thing}" if rel == "prev" else f"{word} {thing} ›")
        if to is None:
            return tag("span", label, tag("span", "None"), class_="step-link")
        return tag("a", label, tag("span", to[1]), href=to[0], rel=rel, class_="step-link")

    links = (one("Previous", "prev", before), one("Next", "next", after))
    return tag("nav", *links, class_="steps", aria_label=f"Previous and next {thing}")


def write_pages(out_dir: Path, pages: dict[str, str], named: Names = NOTHING) -> list[Path]:
    """Check every page, then write them and remove any page left from an earlier build. A page
    that breaks the format's rules, or that names something in `named` without a link to it,
    raises before anything is written."""
    checked: set[str] = set()
    for name, text in pages.items():
        if text not in checked:
            check_page(f"{out_dir.name}/{name}", text, named)
            checked.add(text)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.html"):
        if old.name not in pages:
            old.unlink()
    written = []
    for name, text in sorted(pages.items()):
        path = out_dir / name
        path.write_text(text, encoding="utf-8")
        written.append(path)
    return written
