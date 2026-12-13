"""Run the source exploration through the polite fetch client and write build/explore/."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import httpx

from src.explore import explore
from src.fetch import Fetcher

UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"


# Starting points only. Each run's artifact shows where to go next.
SEEDS: dict[str, list[str]] = {
    "archive_org": [
        "https://archive.org/metadata/gd1977-05-08.sbd.cube.87486.flac16",
        "https://archive.org/advancedsearch.php?q=collection%3AGratefulDead+AND+date%3A1970-02-14&fl%5B%5D=identifier&rows=50&output=json",
    ],
    "jerrybase": [
        "https://www.jerrybase.com/",
        "https://www.jerrybase.com/events?year=1977",
        "https://www.jerrybase.com/events?year=1970",
        "https://www.jerrybase.com/sitemap.xml.gz",
        "https://www.jerrybase.com/events/19770508-01",
        "https://www.jerrybase.com/events/19700214-01",
        "https://www.jerrybase.com/events/19700214-02",
    ],
    "etree": ["http://db.etree.org/"],
    "jerrygarcia": [
        "https://jerrygarcia.com/",
        "https://jerrygarcia.com/shows/",
        "https://jerrygarcia.com/sitemap_index.xml",
        "https://jerrygarcia.com/show-sitemap.xml",
        "https://jerrygarcia.com/show/1977-05-08-barton-hall-cornell-u-ithaca-ny-usa/",
    ],
    "deadlists": [
        "https://www.deadlists.com/",
        "https://www.deadlists.com/browse.php?year=1977",
        "https://www.deadlists.com/browse.php?date=1977-05-08",
        "https://www.deadlists.com/browse.php?year=1970",
        "https://www.deadlists.com/index.php?show=1114&embed=1",
    ],
}


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = Path("build/explore")
    with httpx.Client(headers={"user-agent": UA}, timeout=30) as client:
        fetcher = Fetcher(client, out / "_cache")
        outcome = explore(fetcher, SEEDS, out)
    for url, result in outcome.items():
        print(f"{result}\t{url}")
    for host, names in sorted(fetcher.signals.items()):
        print(f"signals\t{host}\t{','.join(sorted(names))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
