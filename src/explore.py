"""Capture raw responses (status, headers, body) from each source for the W-0015 exploration."""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from src.fetch import Fetcher, FetchError

# Starting points only. Each run's artifact shows where to go next.
SEEDS: dict[str, list[str]] = {
    "archive_org": [
        "https://archive.org/metadata/gd1977-05-08.sbd.cube.87486.flac16",
    ],
    "jerrybase": ["https://www.jerrybase.com/"],
    "etree": ["http://db.etree.org/"],
    "jerrygarcia": ["https://jerrygarcia.com/"],
    "deadlists": ["https://www.deadlists.com/"],
}


def slug(url: str) -> str:
    parts = urlsplit(url)
    return re.sub(r"[^A-Za-z0-9]+", "_", f"{parts.netloc}{parts.path}{parts.query}").strip("_")[
        :100
    ]


def explore(fetcher: Fetcher, seeds: dict[str, list[str]], out: Path) -> dict[str, str]:
    """Fetch each seed and its robots.txt. Failures are recorded, never raised.

    Returns url -> outcome ("200", "robots disallowed", or the error text).
    """
    outcome: dict[str, str] = {}
    for source, urls in seeds.items():
        folder = out / source
        folder.mkdir(parents=True, exist_ok=True)
        origins = {f"{urlsplit(u).scheme}://{urlsplit(u).netloc}" for u in urls}
        targets = [(f"{o}/robots.txt", False) for o in sorted(origins)] + [(u, True) for u in urls]
        for url, check in targets:
            record: dict[str, object] = {"url": url}
            try:
                page = fetcher.get(url, check_robots=check)
            except FetchError as exc:
                record["error"] = str(exc)
                outcome[url] = str(exc)
            else:
                record.update(status=page.status, headers=page.headers, bytes=len(page.body))
                (folder / f"{slug(url)}.body").write_bytes(page.body)
                outcome[url] = str(page.status)
            (folder / f"{slug(url)}.headers.json").write_text(
                json.dumps(record, indent=1, sort_keys=True), encoding="utf-8"
            )
    return outcome
