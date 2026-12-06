"""archive.org adapter (W-0005).

archive.org is recording-based: one show has many recordings, and the metadata
is user supplied, so every value is stored as a fact with its source reference
and none is treated as authoritative. "Circulating" means every item in the
GratefulDead search result for the date (all sit in the etree collection).

The Internet Archive gives a date but no show number. Until show matching
(W-0031) exists, `show_number` is passed in by the caller, so a two-show date
must not be loaded through this adapter yet.
"""

from __future__ import annotations

import json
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


def parse_search(body: str) -> list[str]:
    docs = json.loads(body)["response"]["docs"]
    return sorted(d["identifier"] for d in docs)


def _as_text(value: Any) -> str:
    if isinstance(value, list):
        return "; ".join(str(v) for v in value)
    return str(value).strip()


def parse_metadata(body: str, show_date: str, show_number: int) -> dict[str, list[dict[str, Any]]]:
    """Turn one item's metadata into a recording row and facts."""
    meta = json.loads(body)["metadata"]
    identifier = meta["identifier"]
    ref = f"{METADATA_URL}{identifier}"
    key = {"show_date": show_date, "show_number": show_number}
    facts = []
    for src_key, field in FIELDS.items():
        value = _as_text(meta[src_key]) if src_key in meta else ""
        if value:
            facts.append(
                {**key, "field": field, "value": value, "source_id": SOURCE_ID, "source_ref": ref}
            )
    collections = meta.get("collection", [])
    if "stream_only" in collections:
        facts.append(
            {
                **key,
                "field": "stream_only",
                "value": "yes",
                "source_id": SOURCE_ID,
                "source_ref": ref,
            }
        )
    recording = {**key, "source_id": SOURCE_ID, "recording_id": identifier, "source_ref": ref}
    return {"facts": facts, "recordings": [recording]}


def collect(fetcher: Fetcher, show_date: str, show_number: int = 1) -> dict[str, Any]:
    """Fetch and parse every archive.org recording of one date into a dataset."""
    identifiers = parse_search(fetcher.get(search_url(show_date)).text)
    data: dict[str, Any] = {
        "sources": [{"source_id": SOURCE_ID, "name": SOURCE_NAME}],
        "facts": [],
        "recordings": [],
    }
    for identifier in identifiers:
        part = parse_metadata(
            fetcher.get(f"{METADATA_URL}{identifier}").text, show_date, show_number
        )
        data["facts"].extend(part["facts"])
        data["recordings"].extend(part["recordings"])
    return data
