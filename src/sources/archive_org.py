"""archive.org adapter (W-0005).

archive.org is recording-based: one show has many recordings, and the metadata
is user supplied, so every value is stored as a fact with its source reference
and none is treated as authoritative. "Circulating" means every item in the
GratefulDead search result for the date (all sit in the etree collection).

The Internet Archive gives a date but no show number, so the caller supplies an
`assign` function (src/matching.py, W-0031) that returns the show numbers a
recording belongs to. An empty answer makes the recording unattached.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Collection
from typing import Any
from urllib.parse import quote

from src.fetch import Fetcher

SOURCE_ID = "archive_org"
SOURCE_NAME = "Internet Archive"
SEARCH_URL = "https://archive.org/advancedsearch.php"
METADATA_URL = "https://archive.org/metadata/"

# Metadata keys kept as facts, mapped to our field names.
FIELDS = {
    "venue": "venue",
    "coverage": "location",
    "source": "recording_source",
    "lineage": "lineage",
    "taper": "taper",
    "transferer": "transferer",
}


def search_url(show_date: str) -> str:
    query = quote(f"collection:GratefulDead AND date:{show_date}")
    return (
        f"{SEARCH_URL}?q={query}&fl%5B%5D=identifier&rows=100&sort%5B%5D=identifier+asc&output=json"
    )


def year_search_url(year: int, rows: int, page: int) -> str:
    query = quote(f"collection:GratefulDead AND date:[{year}-01-01 TO {year}-12-31]")
    return (
        f"{SEARCH_URL}?q={query}&fl%5B%5D=identifier&fl%5B%5D=date"
        f"&rows={rows}&page={page}&sort%5B%5D=identifier+asc&output=json"
    )


def search_year(fetcher: Fetcher, year: int, rows: int = 1000) -> dict[str, list[str]]:
    """Every item of one year in a few requests, grouped by show date (not one search per date)."""
    found: dict[str, list[str]] = {}
    seen = 0
    page = 1
    while True:
        response = json.loads(fetcher.get(year_search_url(year, rows, page)).text)["response"]
        docs = response["docs"]
        for doc in docs:
            if doc.get("date"):
                found.setdefault(doc["date"][:10], []).append(doc["identifier"])
        seen += len(docs)
        if not docs or seen >= response["numFound"]:
            return {d: sorted(ids) for d, ids in sorted(found.items())}
        page += 1


def parse_search(body: str) -> list[str]:
    docs = json.loads(body)["response"]["docs"]
    return sorted(d["identifier"] for d in docs)


def _as_text(value: Any) -> str:
    if isinstance(value, list):
        return "; ".join(str(v) for v in value)
    return str(value).strip()


def parse_metadata(
    body: str, show_date: str, show_numbers: list[int]
) -> dict[str, list[dict[str, Any]]]:
    """Turn one item's metadata into recording rows (one per show) and recording facts.

    The values describe the recording, not the show, so they go in `recording_facts`
    once per item however many shows the recording covers.
    """
    meta = json.loads(body)["metadata"]
    identifier = meta["identifier"]
    ref = f"{METADATA_URL}{identifier}"
    facts: list[dict[str, Any]] = []
    for src_key, field in FIELDS.items():
        value = _as_text(meta[src_key]) if src_key in meta else ""
        if value:
            facts.append(_fact(identifier, field, value, ref))
    if "stream_only" in meta.get("collection", []):
        facts.append(_fact(identifier, "stream_only", "yes", ref))
    recordings = [
        {
            "show_date": show_date,
            "show_number": n,
            "source_id": SOURCE_ID,
            "recording_id": identifier,
            "source_ref": ref,
        }
        for n in show_numbers
    ]
    return {"recording_facts": facts, "recordings": recordings}


def _fact(identifier: str, field: str, value: str, ref: str) -> dict[str, Any]:
    return {
        "source_id": SOURCE_ID,
        "recording_id": identifier,
        "field": field,
        "value": value,
        "source_ref": ref,
    }


def collect(
    fetcher: Fetcher,
    show_date: str,
    assign: Callable[[str], list[int]],
    *,
    identifiers: list[str] | None = None,
    known: Collection[str] = (),
) -> dict[str, Any]:
    """Fetch and parse the archive.org recordings of one date into a dataset.

    `identifiers` skips the per-date search when a year search already listed them;
    a recording in `known` is already stored, so its metadata is not requested again.
    """
    if identifiers is None:
        identifiers = parse_search(fetcher.get(search_url(show_date)).text)
    data: dict[str, Any] = {
        "sources": [{"source_id": SOURCE_ID, "name": SOURCE_NAME}],
        "recording_facts": [],
        "recordings": [],
        "unattached": [],
    }
    for identifier in identifiers:
        if identifier in known:
            continue
        numbers = assign(identifier)
        ref = f"{METADATA_URL}{identifier}"
        if not numbers:
            data["unattached"].append(
                {
                    "source_id": SOURCE_ID,
                    "source_ref": ref,
                    "show_date": show_date,
                    "reason": "no event could be decided",
                }
            )
            continue
        part = parse_metadata(fetcher.get(ref).text, show_date, numbers)
        data["recording_facts"].extend(part["recording_facts"])
        data["recordings"].extend(part["recordings"])
    return data
