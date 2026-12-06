"""Spike (W-0039): which fetches can be skipped or made cheap, per source.

Each probe URL is fetched twice through the polite client with a zero TTL and a
saved cache, so the second request is a revalidation. The report records the
status codes the servers answered (200 or 304), the validators they send, and a
few discovery queries that might replace many per-item requests.
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import httpx

from src.fetch import Fetcher, FetchError

UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"
ARCHIVE = "https://archive.org/advancedsearch.php"
FIELDS = "fl%5B%5D=identifier&fl%5B%5D=date&fl%5B%5D=addeddate&fl%5B%5D=publicdate"
PROBES = {
    "jerrybase year list": "https://jerrybase.com/events?year=1977",
    "jerrybase event page": "https://jerrybase.com/events/19770509-01",
    "jerrybase sitemap": "https://jerrybase.com/sitemap.xml",
    "deadlists year list": "https://www.deadlists.com/browse.php?year=1977",
    "deadlists show page": "https://www.deadlists.com/index.php?show=1145&embed=1",
    "deadlists sitemap": "https://www.deadlists.com/sitemap.xml",
    "archive.org item metadata": "https://archive.org/metadata/gd1977-05-09.135189.mtx.dusborne.flac16",
    "archive.org one date": f"{ARCHIVE}?q=collection%3AGratefulDead+AND+date%3A1977-05-09&{FIELDS}&rows=100&output=json",
    "archive.org whole year in one query": f"{ARCHIVE}?q=collection%3AGratefulDead+AND+date%3A%5B1977-01-01+TO+1977-12-31%5D&{FIELDS}&rows=1000&output=json",
    "archive.org added since a date": f"{ARCHIVE}?q=collection%3AGratefulDead+AND+addeddate%3A%5B2026-01-01+TO+2026-12-31%5D&{FIELDS}&rows=50&sort%5B%5D=addeddate+desc&output=json",
}


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = Path("build/revalidation")
    seen: list[tuple[str, int]] = []

    def record(response: httpx.Response) -> None:
        seen.append((str(response.request.url), response.status_code))

    report: dict[str, dict[str, object]] = {}
    with httpx.Client(
        headers={"user-agent": UA}, timeout=30, event_hooks={"response": [record]}
    ) as client:
        fetcher = Fetcher(client, out / "_cache", default_ttl=0.0)
        for name, url in PROBES.items():
            item: dict[str, object] = {"url": url}
            for round_number in (1, 2):
                before = len(seen)
                try:
                    page = fetcher.get(url)
                except FetchError as exc:
                    item[f"round{round_number}"] = f"error: {exc}"
                    break
                item[f"round{round_number}"] = [s for _, s in seen[before:]] or "no request"
                item["bytes"] = len(page.body)
                item["validators"] = {
                    k: v for k, v in page.headers.items() if k.lower() in VALIDATORS
                }
                if "advancedsearch" in url:
                    response = json.loads(page.text)["response"]
                    item["num_found"] = response["numFound"]
                    item["sample"] = response["docs"][:3]
            report[name] = item
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for name, item in report.items():
        print(name, {k: v for k, v in item.items() if k != "url"})
    return 0


VALIDATORS = {"etag", "last-modified", "cache-control", "expires", "age"}

if __name__ == "__main__":
    sys.exit(main())
