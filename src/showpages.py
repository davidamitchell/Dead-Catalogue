"""Show home pages (W-0142): a landing page of every show by year, and a page per show.

The number of songs, the average debut year and its rank follow One show (docs/js/show.js), the
gap follows the song pages, and a run is found as Runs finds it, but over every show held.
"""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from collections.abc import Mapping, Sequence
from datetime import date
from itertools import groupby

from src.catalogue import Catalogue
from src.groups import Group, Kind
from src.markup import Html, join, tag
from src.pages import (
    bar_rows,
    count,
    lead,
    link_rows,
    measure,
    minutes,
    more,
    page,
    page_href,
    section,
    show_day,
    show_name,
    show_rows,
    show_when,
    stats,
    steps,
    weekday_link,
    year_link,
)
from src.places import place
from src.runs import Run
from src.showbook import Show

HOME = "shows/index.html"
Key = tuple[str, int]
NO_STATES: Mapping[str, str] = {}


def show_pages(
    book: Catalogue,
    runs: Sequence[Run],
    kinds: Sequence[Kind] = (),
    people: Sequence[Group] = (),
    states: Mapping[str, str] = NO_STATES,
) -> dict[str, str]:
    """The landing page and every show's page, as file name to HTML."""
    away = _gaps(book)
    debut_years = _debut_years(book)
    ranked = sorted(sum(ys) / len(ys) for ys in debut_years.values() if ys)
    run_of = {s.key: run for run in runs for s in run.shows}
    same_day: dict[str, list[Show]] = {}
    for show in book.every:
        same_day.setdefault(show.date[5:], []).append(show)

    member_of: dict[Key, list[tuple[Kind, Group]]] = {}
    for kind in kinds:
        for group in kind.groups:
            for s in group.shows:
                member_of.setdefault(s.key, []).append((kind, group))

    played: dict[Key, list[Group]] = {}
    for person in people:
        for s in person.shows:
            played.setdefault(s.key, []).append(person)

    pages = {"index.html": _landing(book)}
    for i, show in enumerate(book.every):
        before = book.every[i - 1] if i else None
        after = book.every[i + 1] if i + 1 < len(book.every) else None
        years = debut_years.get(show.key, [])
        run = run_of.get(show.key)
        others = [s for s in same_day[show.date[5:]] if s.date != show.date]
        nights = [s for s in run.shows if s.key != show.key] if run else []
        body = join(
            tag("p", tag("a", "Shows", href="index.html"), class_="crumb"),
            tag("h1", show_when(show), f" · {show.venue or 'Venue not recorded'}"),
            _steps(before, after),
            _facts(show, years, ranked, states),
            *_setlist(book, show, away),
            _debut_chart(years) if years else None,
            _musicians(played.get(show.key, [])),
            _context(member_of.get(show.key, [])),
            section("The same run", "Other shows of this run at the venue", show_rows(nights))
            if nights
            else None,
            section(
                "On this date",
                f"Shows on {_day_month(show.date)} in other years",
                show_rows(others),
            )
            if others
            else None,
            _elsewhere(show),
            sep="\n",
        )
        pages[f"{show_name(show)}.html"] = page(f"{show_day(show)} {show.venue}".strip(), body)
    return pages


def _day_month(day: str) -> str:
    d = date.fromisoformat(day)
    return f"{d.day} {d:%B}"


def _gaps(book: Catalogue) -> dict[tuple[Key, str], int | None]:
    """For each show and song, the shows with a setlist since the song was last played; None at
    its first show."""
    last: dict[str, int] = {}
    out: dict[tuple[Key, str], int | None] = {}
    for i, show in enumerate(book.shows):
        for song in book.songs_at(show):
            out[show.key, song] = i - last[song] - 1 if song in last else None
            last[song] = i
    return out


def _debut_years(book: Catalogue) -> dict[Key, list[int]]:
    """For each show, the year each of its songs was first played."""
    return {
        s.key: sorted(int(book.lives[x].first[:4]) for x in book.songs_at(s)) for s in book.shows
    }


def _facts(show: Show, years: list[int], ranked: list[float], states: Mapping[str, str]) -> Html:
    rows: list[tuple[str, str]] = [
        ("Day", weekday_link(show.date)),
        ("Place", place(show.location, states) or "Not recorded"),
    ]
    if years:
        mean = sum(years) / len(years)
        newer = 100 * bisect_left(ranked, mean) // len(ranked)
        rows += [
            ("Different songs", str(len(years))),
            (
                measure("Average debut year of its songs", "debut-year"),
                f"{mean:.1f}, newer than {newer}% of shows",
            ),
        ]
    if "official-release" in show.tags:
        rows.append(("Officially released", "All or part"))
    return stats(rows)


def _steps(before: Show | None, after: Show | None) -> Html:
    def step(show: Show | None) -> tuple[str, str] | None:
        return (f"{show_name(show)}.html", show_when(show)) if show else None

    return steps("show", step(before), step(after))


def _setlist(book: Catalogue, show: Show, away: dict[tuple[Key, str], int | None]) -> list[Html]:
    if not show.plays:
        left_out = ", ".join(show.left_out)
        missing = (
            f"No setlist for the show, only: {left_out}" if left_out else "No setlist recorded"
        )
        return [
            tag("h2", "Setlist"),
            tag("p", missing, class_="muted"),
        ]
    sets: list[Html] = []
    seen: set[str] = set()
    for label, plays in groupby(show.plays, key=lambda p: p.set_label):
        rows = [tag("tr", tag("th", label or "No set label", colspan=3, scope="rowgroup"))]
        for p in plays:
            known = p.song in book.lives
            name = f"{p.name} >" if p.segue else p.name
            gap = ""
            if known and p.song not in seen:
                n = away[show.key, p.song]
                gap = "debut" if n is None else str(n)
            rows.append(
                tag(
                    "tr",
                    tag("td", tag("a", name, href=book.song_href(p.song)) if known else name),
                    tag("td", minutes(p.seconds) if p.seconds is not None else "", class_="num"),
                    tag("td", gap, class_="num"),
                    # The first time a song is played carries its address, for links to it here.
                    id=book.named[p.song] if known and p.song not in seen else None,
                )
            )
            seen.add(p.song)
        sets.append(tag("tbody", *rows))
    head = tag(
        "tr",
        tag("th", "Song"),
        tag("th", measure("Length", "length"), class_="num"),
        tag("th", measure("Gap", "gap-between-plays"), class_="num"),
    )
    table = tag("table", tag("thead", head), *sets, class_="perf middle setlist")
    return [
        section(
            "Setlist",
            "Length in minutes where timed; gap in shows since the song was last played; > runs into the next",
            tag("div", table, class_="scroll"),
        ),
    ]


def _debut_chart(years: list[int]) -> Html:
    rows = [(year_link(y), n, str(n)) for y, n in sorted(Counter(years).items())]
    return section(
        "Songs by debut year",
        "The show's songs by the year each was first played (songs)",
        bar_rows(rows, ("Year", "Songs")),
    )


def _musicians(people: list[Group]) -> Html | None:
    if not people:
        return None
    return section(
        "Musicians",
        "Who the sources name at this show, with all their shows (count)",
        link_rows(
            (page_href("people", g.address), g.name, count(len(g.shows), "show")) for g in people
        ),
    )


def _context(groups: list[tuple[Kind, Group]]) -> Html | None:
    """The groups the show belongs to, each a link with its number of shows."""
    if not groups:
        return None
    return section(
        "In context",
        "What this show belongs to (shows)",
        link_rows(
            (page_href(kind.folder, g.address), g.name, count(len(g.shows), "show"))
            for kind, g in groups
        ),
    )


def _elsewhere(show: Show) -> Html:
    links = []
    if show.plays:
        links.append(more(f"../show.html#{show_name(show)}", "Segues and returns in One show"))
    year = show.date[:4]
    links.append(more(f"../years.html#{year}", f"{year} in Year in review"))
    links.append(more("../glossary.html", "What each measure means"))
    return join(*links, sep="\n")


def _landing(book: Catalogue) -> str:
    by_year = {y: list(g) for y, g in groupby(book.every, key=lambda s: s.date[:4])}
    busiest = max(by_year, key=lambda y: (len(by_year[y]), y))
    panels = [
        tag("details", tag("summary", f"{year} ({len(shows)})"), show_rows(shows))
        for year, shows in by_year.items()
    ]
    body = join(
        tag("h1", "Shows"),
        lead(
            [
                (f"{len(book.every):,}", "shows"),
                (f"{len(book.shows):,}", "with a setlist"),
                (year_link(busiest), f"busiest year: {len(by_year[busiest])} shows"),
            ]
        ),
        section("By year", "Every show (shows in the year)", *panels),
        more("../search.html", "Find shows by song in Setlist search"),
        more("../weekdays.html", "Shows by weekday"),
        sep="\n",
    )
    return page("Shows", body, HOME)
