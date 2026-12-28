"""Home pages for a kind of group (W-0145): a landing page listing its groups with their show
counts, and a page per group with its shows by year, its songs, related groups and every show.

Shows count every show held; songs count the shows with a setlist, and the page gives both.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence

from src.catalogue import Catalogue
from src.groups import Group, Kind, song_figures
from src.markup import Html, join, tag
from src.pages import (
    bar_rows,
    count,
    lead,
    link_rows,
    more,
    page,
    page_href,
    section,
    show_link,
    show_rows,
    stats,
    year_bars,
    year_link,
)
from src.songpages import TOP

Extra = Callable[[Group], Html | None]


def share_of(x: float) -> str:
    """A share as a percentage to one decimal, or two figures below 1%."""
    return f"{x:.1%}" if x >= 0.01 else f"{100 * x:.2g}%"


def group_pages(
    book: Catalogue,
    kind: Kind,
    related: Sequence[tuple[Kind, int | None]] = (),
    extras: Sequence[Extra] = (),
    by_shows: bool = False,
) -> dict[str, str]:
    """The landing page and every group's page, as file name to HTML. `related` names the kinds
    each page links to, with how many of each to list (None for all). `extras` are sections only
    this kind has. `by_shows` adds the landing page in order of shows."""
    pages = landings(kind, by_shows)
    for group in kind.groups:
        body = join(
            tag("p", tag("a", kind.title, href="index.html"), class_="crumb"),
            tag("h1", group.name),
            facts(book, group),
            _by_year(book, group),
            *(related_groups(group, other, top) for other, top in related),
            *(extra(group) for extra in extras),
            *_songs(book, group),
            all_shows(group),
            more("../glossary.html", "What each measure means"),
            sep="\n",
        )
        pages[f"{group.address}.html"] = page(group.name, body)
    return pages


def all_shows(group: Group) -> Html:
    summary = tag("summary", f"Every show ({len(group.shows):,})")
    return tag("details", summary, show_rows(group.shows))


def facts(book: Catalogue, group: Group) -> Html:
    held = [s for s in group.shows if s.plays]
    per_year = Counter(s.year for s in group.shows)
    most = max(per_year.values())
    busiest = [year_link(y) for y in sorted(per_year) if per_year[y] == most]
    songs = {song for s in held for song in book.songs_at(s)}
    share = len(group.shows) / len(book.every)
    return stats(
        [
            ("Shows", f"{len(group.shows):,}, {share_of(share)} of all"),
            ("With a setlist", f"{len(held):,}"),
            ("First show", show_link(group.shows[0])),
            ("Last show", show_link(group.shows[-1])),
            (
                "Busiest year" if len(busiest) == 1 else "Busiest years",
                join(
                    join(*busiest, sep=", "),
                    f": {count(most, 'show')}{' each' if len(busiest) > 1 else ''}",
                ),
            ),
            ("Different songs", str(len(songs))),
        ]
    )


def _by_year(book: Catalogue, group: Group) -> Html:
    per_year = Counter(s.year for s in group.shows)
    most = max(per_year.values())
    years = sorted({s.year for s in book.every})
    return section(
        "By year",
        f"Shows in each year (count), {years[0]} to {years[-1]}",
        year_bars(
            {y: per_year[y] / most for y in years},
            f"highest {most}",
            f"{group.name}: shows per year, highest {most}",
        ),
    )


def related_groups(
    group: Group, kind: Kind, top: int | None, measure: str = "Shows in each (count)"
) -> Html | None:
    mine = {s.key for s in group.shows}
    shared = [(g, sum(1 for s in g.shows if s.key in mine)) for g in kind.groups]
    shared = [(g, n) for g, n in shared if n]
    if top is not None:
        shared = sorted(shared, key=lambda x: (-x[1], x[0].name))[:top]
    if not shared:
        return None
    return section(
        kind.title,
        measure if top is None else f"The {len(shared)} with the most shows here (count)",
        link_rows((page_href(kind.folder, g.address), g.name, count(n, "show")) for g, n in shared),
    )


def venues(group: Group) -> Html | None:
    """The venues with the most of a group's shows, under the names the sources give them."""
    found = Counter(s.venue for s in group.shows if s.venue)
    top = sorted(found.items(), key=lambda x: (-x[1], x[0]))[:TOP]
    return section(
        "Venues",
        "The venue names with the most shows here, as the sources name them (shows)",
        bar_rows(
            [(tag("span", name, class_="venue"), n, str(n)) for name, n in top], ("Venue", "Shows")
        ),
    )


def _songs(book: Catalogue, group: Group) -> list[Html]:
    held = sum(1 for s in group.shows if s.plays)
    figures = song_figures(book, group.shows)

    def name(song: str) -> str:
        return book.lives[song].name

    def rows(chosen: Sequence[tuple[str, str]]) -> Html:
        return link_rows((book.song_href(song), name(song), text) for song, text in chosen)

    out = []
    most = sorted(figures, key=lambda f: (-f.shows, name(f.song)))[:TOP]
    # When no song was played twice there is nothing to rank or compare.
    if not most or most[0].shows < 2:
        return []
    out.append(
        section(
            "Most played",
            f"Shows that played the song, of {count(held, 'show')} with a setlist",
            rows([(f.song, count(f.shows, "show")) for f in most]),
        )
    )
    ranked = sorted(figures, key=lambda f: (f.expected - f.shows, name(f.song)))
    for heading, chosen in (
        ("More than expected", [f for f in ranked if f.shows > f.expected][:TOP]),
        ("Less than expected", [f for f in ranked[::-1] if f.shows < f.expected][:TOP]),
    ):
        if chosen:
            out.append(
                section(
                    heading,
                    "Shows with the song, and the number the same years would give",
                    rows(
                        [
                            (f.song, f"{count(f.shows, 'show')}, {f.expected:.1f} expected")
                            for f in chosen
                        ]
                    ),
                )
            )
    return out


def _span(group: Group) -> str:
    first, last = group.shows[0].year, group.shows[-1].year
    return str(first) if first == last else f"{first} to {last}"


def _named(group: Group) -> Html:
    return tag("a", group.name, href=f"{group.address}.html")


def landings(kind: Kind, by_shows: bool = False) -> dict[str, str]:
    top = max(kind.groups, key=lambda g: len(g.shows))
    fewest = min(len(g.shows) for g in kind.groups)
    low = [g for g in kind.groups if len(g.shows) == fewest]
    orders = {"index.html": ("Name", kind.groups)}
    if by_shows:
        ranked = sorted(kind.groups, key=lambda g: (-len(g.shows), g.name))
        orders["by-shows.html"] = ("Shows", ranked)
    pages = {}
    for file, (_, groups) in orders.items():
        sorts = [
            tag("a", label, href=href, aria_current="true" if href == file else None)
            for href, (label, _) in orders.items()
        ]
        body = join(
            tag("h1", kind.title),
            lead(
                [
                    (_named(top), f"most shows: {len(top.shows):,}"),
                    (_named(low[0]), f"fewest shows: {fewest:,}")
                    if len(low) == 1
                    else (str(len(low)), f"with the fewest shows: {fewest:,} each"),
                ]
            ),
            tag("p", "Shows, first and last year", class_="chart-sub"),
            tag("nav", *sorts, class_="sorts", aria_label="Sort by") if by_shows else None,
            link_rows(
                (
                    f"{g.address}.html",
                    g.name,
                    f"{count(len(g.shows), 'show')}, {_span(g)}",
                )
                for g in groups
            ),
            sep="\n",
        )
        pages[file] = page(kind.title, body, f"{kind.folder}/index.html")
    return pages
