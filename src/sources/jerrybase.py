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


def to_dataset(events: list[Event]) -> dict[str, Any]:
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
        data["events"].append(dict(key))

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
