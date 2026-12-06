"""jerrybase adapter (W-0006, W-0007).

jerrybase is show-based: the event id `YYYYMMDD-NN` carries the date and the show
number, and the page lists the setlist with segue marks, personnel, and the
archive.org items recorded at that show. Parsing is deterministic (BeautifulSoup).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from bs4 import BeautifulSoup, Tag

from src.config import Config
from src.fetch import Fetcher

SOURCE_ID = "jerrybase"
SOURCE_NAME = "Jerrybase"
BASE = "https://jerrybase.com"
ARCHIVE_DETAILS = "https://archive.org/details/"
EVENT_ID = re.compile(r"^(\d{4})(\d{2})(\d{2})-(\d{2})$")
LABEL = re.compile(r"\b(Early|Late)\s*$")


@dataclass
class Event:
    show_date: str
    show_number: int
    ref: str
    label: str = ""
    venue: str = ""
    location: str = ""
    tags: list[str] = field(default_factory=list)
    musicians: list[str] = field(default_factory=list)
    songs: list[dict[str, Any]] = field(default_factory=list)
    archive_ids: list[str] = field(default_factory=list)
    shnids: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class YearRow:
    event_id: str
    date_text: str
    label: str
    venue: str
    band: str
    category: str
    act_type: str


def year_url(year: int) -> str:
    return f"{BASE}/events?year={year}"


def parse_year(html: str) -> list[YearRow]:
    """Read a jerrybase year list. Rows are shows, sessions, private and cancelled events."""
    soup = BeautifulSoup(html, "html.parser")
    table = next((t for t in soup.find_all("table") if "Venue" in t.get_text()), None)
    rows: list[YearRow] = []
    if table is None:
        return rows
    for tr in table.select("tbody tr"):
        cells = tr.find_all("td")
        link = tr.find("a", href=re.compile(r"^/events/\d{8}-\d{2}$"))
        if len(cells) < 6 or link is None:
            continue
        date_cell = " ".join(cells[0].get_text(" ", strip=True).split())
        label = LABEL.search(date_cell)
        rows.append(
            YearRow(
                event_id=str(link["href"]).rsplit("/", 1)[-1],
                date_text=date_cell.split(" ")[0],
                label=label.group(1) if label else "",
                venue=cells[1].get_text(" ", strip=True),
                band=cells[2].get_text(" ", strip=True),
                category=cells[4].get_text(" ", strip=True),
                act_type=cells[5].get_text(" ", strip=True),
            )
        )
    return rows


def select_events(
    rows: list[YearRow], config: Config, month: str | None = None
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Pick the rows to collect. Returns ([(event_id, act_id)], [(event_id, reason)]).

    Skipped rows are returned with the reason, never dropped silently.
    """
    by_band = {(a.jerrybase_band, a.jerrybase_act_type): a.act_id for a in config.acts}
    chosen: list[tuple[str, str]] = []
    skipped: list[tuple[str, str]] = []
    for row in rows:
        if month and not row.date_text.startswith(month):
            continue
        act = by_band.get((row.band, row.act_type))
        if act is None:
            continue  # another band: out of scope by configuration, not a skipped show
        if row.category not in config.include_categories:
            skipped.append((row.event_id, f"category {row.category}"))
        elif row.date_text.endswith("-00") or "-00-" in row.date_text:
            skipped.append((row.event_id, "date has no day or month"))
        else:
            chosen.append((row.event_id, act))
    return chosen, skipped


def event_url(event_id: str) -> str:
    return f"{BASE}/events/{event_id}"


def parse_event(html: str, event_id: str) -> Event:
    m = EVENT_ID.match(event_id)
    if not m:
        raise ValueError(f"bad jerrybase event id: {event_id!r}")
    year, month, day, number = m.groups()
    event = Event(f"{year}-{month}-{day}", int(number), event_url(event_id))
    soup = BeautifulSoup(html, "html.parser")

    headings = [h for h in soup.find_all("h4") if isinstance(h, Tag)]
    if headings:
        label = LABEL.search(headings[0].get_text(" ", strip=True))
        event.label = label.group(1) if label else ""
    if len(headings) > 1:
        links = [a.get_text(strip=True) for a in headings[1].find_all("a")]
        if links:
            event.venue = links[0]
        if len(links) > 1:
            event.location = links[1]

    event.tags = [b.get_text(strip=True) for b in soup.select("#event_tags .badge")]
    musicians = soup.select_one("#musicians-content")
    if musicians:
        for br in musicians.find_all("br"):
            br.replace_with("|")
        event.musicians = [
            " ".join(part.split()) for part in musicians.get_text().split("|") if part.strip()
        ]
    event.songs = _parse_setlist(soup)

    for table in soup.find_all("table"):
        if "SHNID" not in table.get_text():
            continue
        for row in table.select("tbody tr"):
            cells = row.find_all("td")
            if not cells:
                continue
            event.shnids.append(cells[0].get_text(strip=True))
            for a in row.find_all("a", href=True):
                href = str(a["href"])
                if href.startswith(ARCHIVE_DETAILS):
                    event.archive_ids.append(href[len(ARCHIVE_DETAILS) :])
    event.archive_ids = sorted(set(event.archive_ids))
    event.shnids = sorted(set(event.shnids))
    return event


def _parse_setlist(soup: BeautifulSoup) -> list[dict[str, Any]]:
    heading = next(
        (h for h in soup.find_all("h2") if h.get_text(strip=True) == "Setlist"),
        None,
    )
    if heading is None:
        return []
    songs: list[dict[str, Any]] = []
    for block in heading.find_all_next("div", class_="stacked-field"):
        strong = block.find("strong")
        if strong is None:
            if songs:
                break
            continue
        set_label = strong.get_text(strip=True)
        for span in block.select("span.text-nowrap"):
            link = span.find("a")
            if link is None:
                continue
            after = span.get_text(" ", strip=True)
            songs.append(
                {
                    "set": set_label,
                    "position": len(songs) + 1,
                    "song": link.get_text(strip=True),
                    "segue": after.rstrip().endswith(">"),
                    "source_song_ref": str(link.get("href", "")),
                }
            )
    return songs


def to_dataset(events: list[Event], acts: dict[str, str] | None = None) -> dict[str, Any]:
    """Turn parsed events into a loadable dataset. Everything cites the event page."""
    data: dict[str, Any] = {
        "sources": [{"source_id": SOURCE_ID, "name": SOURCE_NAME}],
        "events": [],
        "facts": [],
        "setlists": [],
        "recordings": [],
    }
    for e in events:
        key = {"show_date": e.show_date, "show_number": e.show_number}
        act_id = (acts or {}).get(e.ref.rsplit("/", 1)[-1])
        data["events"].append({**key, "act_id": act_id} if act_id else dict(key))

        def fact(name: str, value: str, e: Event = e, key: dict[str, Any] = key) -> None:
            if value:
                data["facts"].append(
                    {
                        **key,
                        "field": name,
                        "value": value,
                        "source_id": SOURCE_ID,
                        "source_ref": e.ref,
                    }
                )

        fact("venue", e.venue)
        fact("location", e.location)
        fact("show_label", e.label)
        for tag in e.tags:
            fact("tag", tag)
        for line in e.musicians:
            fact("personnel", line)
        if e.songs:
            data["setlists"].append(
                {**key, "source_id": SOURCE_ID, "source_ref": e.ref, "songs": e.songs}
            )
        for archive_id in e.archive_ids:
            data["recordings"].append(
                {**key, "source_id": SOURCE_ID, "recording_id": archive_id, "source_ref": e.ref}
            )
    return data


def collect(fetcher: Fetcher, event_ids: list[str]) -> list[Event]:
    return [parse_event(fetcher.get(event_url(i)).text, i) for i in event_ids]
