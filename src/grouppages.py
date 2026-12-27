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
    lead,
    link_rows,
    more,
    page,
    section,
    show_rows,
    stats,
    year_bars,
)
from src.songpages import TOP

Extra = Callable[[Group], Html | None]


def count(n: int, one: str) -> str:
    return f"{n:,} {one}" if n == 1 else f"{n:,} {one}s"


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
    pages = _landings(kind, by_shows)
    for group in kind.groups:
        body = join(
            tag("p", tag("a", kind.title, href="index.html"), class_="crumb"),
            tag("h1", group.name),
            _facts(book, group),
            _by_year(book, group),
            *(_related(group, other, top) for other, top in related),
            *(extra(group) for extra in extras),
            *_songs(book, group),
            tag(
                "details",
                tag("summary", f"Every show ({len(group.shows):,})"),
                show_rows(group.shows),
            ),
            more("../glossary.html", "What each measure means"),
            sep="\n",
        )
        pages[f"{group.address}.html"] = page(group.name, body)
    return pages


def _facts(book: Catalogue, group: Group) -> Html:
    held = [s for s in group.shows if s.plays]
    per_year = Counter(s.year for s in group.shows)
    busiest = max(per_year, key=lambda y: (per_year[y], y))
    songs = {song for s in held for song in book.songs_at(s)}
    share = len(group.shows) / len(book.every)
    return stats(
        [
            ("Shows", f"{len(group.shows):,}, {share:.1%} of all"),
            ("With a setlist", f"{len(held):,}"),
            ("First show", group.shows[0].date),
            ("Last show", group.shows[-1].date),
            ("Busiest year", f"{busiest}, {count(per_year[busiest], 'show')}"),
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


def _related(group: Group, kind: Kind, top: int | None) -> Html | None:
    mine = {s.key for s in group.shows}
    shared = [(g, sum(1 for s in g.shows if s.key in mine)) for g in kind.groups]
    shared = [(g, n) for g, n in shared if n]
    if top is not None:
        shared = sorted(shared, key=lambda x: (-x[1], x[0].name))[:top]
    if not shared:
        return None
    cut = "The most" if top is not None else "All of them"
    return section(
        kind.title,
        f"Shows shared with each (count). {cut}",
        link_rows(
            (f"../{kind.folder}/{g.address}.html", g.name, count(n, "show")) for g, n in shared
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
    # When no song was played twice there is no most played song to name.
    if most and most[0].shows > 1:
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


def _landings(kind: Kind, by_shows: bool) -> dict[str, str]:
    top = max(kind.groups, key=lambda g: len(g.shows))
    low = min(kind.groups, key=lambda g: len(g.shows))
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
                    (top.name, f"most shows: {len(top.shows):,}"),
                    (low.name, f"fewest shows: {len(low.shows):,}"),
                ]
            ),
            tag("p", "Shows, first and last year", class_="chart-sub"),
            tag("nav", *sorts, class_="sorts", aria_label="Sort by") if by_shows else None,
            link_rows(
                (
                    f"{g.address}.html",
                    g.name,
                    f"{count(len(g.shows), 'show')}, {g.shows[0].year} to {g.shows[-1].year}",
                )
                for g in groups
            ),
            sep="\n",
        )
        pages[file] = page(kind.title, body, f"{kind.folder}/index.html")
    return pages
