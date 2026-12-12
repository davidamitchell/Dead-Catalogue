"""deadlists adapter (W-0037).

deadlists is show-based, with one setlist per show and timed songs. Its year list
(`browse.php?year=`) gives a show id per date; the setlist is a second request
(`index.php?show=<id>&embed=1`). It carries no show number, so it attaches only to
a date with exactly one event and exactly one deadlists show. Anything else is
returned as skipped with a reason, not guessed.
"""

from __future__ import annotations

import re
from collections.abc import Container
from dataclasses import dataclass
from typing import Any

from bs4 import BeautifulSoup

from src.config import ConfigError
from src.connector import Batch, Kind, Period, ReadContext
from src.fetch import Fetcher, FetchError

SOURCE_ID = "deadlists"
SOURCE_NAME = "The Deadlists Project"
BASE = "https://www.deadlists.com"
SHOW_ID = re.compile(r"show=(\d+)")
DATE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
SET_NAMES = {"One": "Set 1", "Two": "Set 2", "Three": "Set 3"}
TOTAL = re.compile(r"^(\d+) Songs?$")


@dataclass(frozen=True)
class YearRow:
    show_id: str
    show_date: str


@dataclass(frozen=True)
class Show:
    show_id: str
    band: str
    venue: str
    location: str
    declared_total: int
    songs: list[dict[str, Any]]


def year_url(year: int) -> str:
    return f"{BASE}/browse.php?year={year}"


def show_url(show_id: str) -> str:
    return f"{BASE}/index.php?show={show_id}&embed=1"


def parse_year(html: str) -> list[YearRow]:
    rows = []
    soup = BeautifulSoup(html, "html.parser")
    for card in soup.select("article.show-card"):
        date = card.find("strong")
        holder = card.select_one("[data-url]")
        if date is None or holder is None:
            continue
        match = DATE.match(date.get_text(strip=True))
        ref = SHOW_ID.search(str(holder["data-url"]))
        if match is None or ref is None:
            continue
        month, day, year = (int(g) for g in match.groups())
        rows.append(YearRow(ref.group(1), f"{year:04d}-{month:02d}-{day:02d}"))
    return rows


def _set_label(heading: str) -> str:
    name = heading.split("–")[0].strip()
    return SET_NAMES.get(name, name)


def _song(cell: str) -> tuple[str, bool]:
    text = cell.strip()
    segue = text.endswith(">")
    return (text[:-1].strip() if segue else text), segue


def parse_show(html: str, show_id: str) -> Show:
    soup = BeautifulSoup(html, "html.parser")

    def text_of(selector: str) -> str:
        found = soup.select_one(selector)
        return found.get_text(strip=True) if found else ""

    city = text_of('a[href*="type=city"]')
    state = text_of('a[href*="type=state"]')
    total = TOTAL.match(text_of("p.show-total"))
    songs: list[dict[str, Any]] = []
    for panel in soup.select("section.set"):
        heading = panel.find("h2")
        if heading is None:
            continue
        label = _set_label(heading.get_text(strip=True))
        for row in panel.select("tbody tr"):
            first = row.find("td")
            if first is None:
                continue
            name, segue = _song(first.get_text())
            if not name:
                continue
            songs.append({"set": label, "position": len(songs) + 1, "song": name, "segue": segue})
    return Show(
        show_id=show_id,
        band=text_of("p.band-label"),
        venue=text_of('a[href*="type=venue"]'),
        location=", ".join(part for part in (city, state) if part),
        declared_total=int(total.group(1)) if total else -1,
        songs=songs,
    )


def collect(
    fetcher: Fetcher,
    year: int,
    wanted: list[tuple[str, int, str]],
    held: Container[tuple[str, int]] = (),
) -> tuple[dict[str, Any], list[tuple[str, str]]]:
    """Setlists and venue facts for the wanted (date, show number, band name) shows.

    A show in `held` is already stored, so its page is not requested again.

    Returns (dataset part, skipped [(date, reason)]).
    """
    data: dict[str, Any] = {
        "sources": [{"source_id": SOURCE_ID, "name": SOURCE_NAME}],
        "facts": [],
        "setlists": [],
        "unattached": [],
    }
    skipped: list[tuple[str, str]] = []

    def skip(date: str, reason: str, ref: str) -> None:
        skipped.append((date, reason))
        data["unattached"].append(
            {"source_id": SOURCE_ID, "source_ref": ref, "show_date": date, "reason": reason}
        )

    try:
        rows = parse_year(fetcher.get(year_url(year)).text)
    except FetchError as exc:
        for date, _number, _band in wanted:
            skip(date, f"year list fetch failed: {exc}", year_url(year))
        return data, skipped
    by_date: dict[str, list[YearRow]] = {}
    for row in rows:
        by_date.setdefault(row.show_date, []).append(row)
    events_per_date: dict[str, int] = {}
    for date, _number, _band in wanted:
        events_per_date[date] = events_per_date.get(date, 0) + 1

    for date, number, band in wanted:
        cards = by_date.get(date, [])
        if events_per_date[date] != 1:
            skip(date, "several events on the date; deadlists has no show number", year_url(year))
            continue
        if len(cards) != 1:
            skip(date, f"{len(cards)} deadlists shows on the date", year_url(year))
            continue
        if (date, number) in held:
            continue
        ref = show_url(cards[0].show_id)
        try:
            show = parse_show(fetcher.get(ref).text, cards[0].show_id)
        except FetchError as exc:
            skip(date, f"fetch failed: {exc}", ref)
            continue
        if show.band != band:
            skip(date, f"band is {show.band!r}, not {band!r}", ref)
            continue
        if not show.songs or show.declared_total != len(show.songs):
            skip(date, f"parsed {len(show.songs)} songs, page says {show.declared_total}", ref)
            continue
        key = {"show_date": date, "show_number": number}
        data["setlists"].append(
            {**key, "source_id": SOURCE_ID, "source_ref": ref, "songs": show.songs}
        )
        for name, value in (("venue", show.venue), ("location", show.location)):
            if value:
                data["facts"].append(
                    {
                        **key,
                        "field": name,
                        "value": value,
                        "source_id": SOURCE_ID,
                        "source_ref": ref,
                    }
                )
    return data, skipped


class DeadlistsConnector:
    """Shows connector that follows: setlists and venue facts for shows other connectors found."""

    kind: Kind = "shows"

    def __init__(self, source_id: str = SOURCE_ID) -> None:
        self.source_id = source_id

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        return set()

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        wanted = [(s.show_date, s.show_number, s.act_name) for s in ctx.shows]
        data, not_added = collect(ctx.fetcher, period.year, wanted, ctx.stored.held(self.source_id))
        skipped = [(date, f"deadlists: {reason}") for date, reason in not_added]
        return Batch(data=data, skipped=skipped)


def create(source_id: str, reader: str, options: dict[str, Any]) -> DeadlistsConnector:
    if reader != "remote":
        raise ConfigError(f"{source_id}: the {reader} reader is not built yet")
    return DeadlistsConnector(source_id)
