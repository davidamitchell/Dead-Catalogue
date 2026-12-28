"""People home pages (W-0143): a landing page of every musician named, and a page each.

Stints are Lineup's, counted over the shows with a setlist. A song arrived with a musician when
its first show fell inside one of their stints and left with them when its last did, the rule
Lineup's keyboard chair uses; a song still played near the band's last show has not left.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence

from src.catalogue import Catalogue
from src.grouppages import all_shows, facts, landings, related_groups
from src.groups import Group, Kind
from src.lineup import Stint, still_played_from
from src.markup import Html, join, tag
from src.pages import (
    bar_rows,
    count,
    link_rows,
    measure,
    more,
    page,
    page_href,
    section,
    year_bars,
)
from src.repertoire import SongLife
from src.showbook import musician


def people_pages(
    book: Catalogue, people: Kind, stints: Sequence[Stint], still_months: int
) -> dict[str, str]:
    """The landing page and every musician's page, as file name to HTML."""
    pages = landings(people)
    still = still_played_from(book.shows[-1].date, still_months)
    for person in people.groups:
        mine = [s for s in stints if s.musician == person.name]
        others = Kind("people", "Played alongside", [g for g in people.groups if g != person])

        def in_a_stint(day: str, mine: Sequence[Stint] = mine) -> bool:
            return any(s.first <= day <= s.last for s in mine)

        lives = book.lives.values()
        arrived = [x for x in lives if in_a_stint(x.first)]
        left = [x for x in lives if in_a_stint(x.last) and x.last < still]
        body = join(
            tag("p", tag("a", "People", href="index.html"), class_="crumb"),
            tag("h1", person.name),
            facts(book, person),
            _by_year(book, person),
            _instruments(person),
            _stints(mine),
            related_groups(person, others, None, "Shows together (count)"),
            _songs(
                book,
                "Songs first played",
                "Songs whose first show fell in a stint (date, shows in all)",
                [(x.first, x) for x in arrived],
            ),
            _songs(
                book,
                "Songs last played",
                f"Songs whose last show fell in a stint, before {still} (date, shows in all)",
                [(x.last, x) for x in left],
            ),
            all_shows(person),
            more("../lineup.html", "Every stint and lineup change in Lineup"),
            more("../glossary.html", "What each measure means"),
            sep="\n",
        )
        pages[f"{person.address}.html"] = page(person.name, body)
    return pages


def _by_year(book: Catalogue, person: Group) -> Html:
    held = Counter(s.year for s in book.every)
    mine = Counter(s.year for s in person.shows)
    share = {y: mine[y] / n for y, n in held.items()}
    peak = f"highest {max(share.values()):.0%}"
    return section(
        "By year",
        f"Share of each year's shows (%), {min(share)} to {max(share)}",
        year_bars(share, peak, f"{person.name}: share of shows per year, {peak}"),
    )


def _instruments(person: Group) -> Html | None:
    found: Counter[str] = Counter()
    for show in person.shows:
        named = (x for x in show.personnel if musician(x) == person.name and " - " in x)
        found.update({part.strip() for x in named for part in x.split(" - ", 1)[1].split(",")})
    if not found:
        return None
    rows = sorted(found.items(), key=lambda x: (-x[1], x[0]))
    return section(
        "Instruments",
        "Shows the sources name each at (count)",
        bar_rows([(name, n, str(n)) for name, n in rows], ("Instrument", "Shows")),
    )


def _stints(stints: Iterable[Stint]) -> Html:
    rows = [
        tag(
            "tr",
            *(
                tag("td", tag("a", tag("time", day), href=page_href("shows", day)))
                for day in (s.first, s.last)
            ),
            tag("td", f"{s.shows:,}", class_="num"),
        )
        for s in stints
    ]
    head = tag("tr", tag("th", "First"), tag("th", "Last"), tag("th", "Shows", class_="num"))
    table = tag("table", tag("thead", head), tag("tbody", *rows), class_="perf middle")
    return section(
        measure("Stints", "stint"),
        "First and last show with a setlist in each, and the number of them (count)",
        tag("div", table, class_="scroll"),
    )


def _songs(
    book: Catalogue, heading: str, subtitle: str, dated: list[tuple[str, SongLife]]
) -> Html | None:
    """A closed list, by date: a founder's can hold nearly every song."""
    if not dated:
        return None
    dated.sort(key=lambda x: (x[0], x[1].name))
    rows = link_rows(
        (book.song_href(x.song), x.name, join(tag("time", day), f", {count(x.shows, 'show')}"))
        for day, x in dated
    )
    listed = tag("details", tag("summary", count(len(dated), "song")), rows)
    return section(heading, subtitle, listed)
