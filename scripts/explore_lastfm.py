"""Spike (W-0056): what does the Last.fm API send back for the owner's own listening?

Calls a few read-only methods through the polite client and records, for each, the status,
the pacing and caching headers, and the shape of the JSON (keys only, no values). The key and
user come from the environment; the key never reaches a log, an error or the cache
(`redact_url`). Nothing here stores listening data.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import httpx

from src.fetch import Fetcher, FetchError, RobotsDisallowedError, redact_url

UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"
API = "https://ws.audioscrobbler.com/2.0/"
PROBES = {
    "recent tracks": {"method": "user.getrecenttracks", "limit": "5"},
    "top artists": {"method": "user.gettopartists", "limit": "5", "period": "overall"},
    "artist tracks (Grateful Dead)": {
        "method": "user.getartisttracks",
        "artist": "Grateful Dead",
        "limit": "5",
    },
    "artist info (Grateful Dead)": {"method": "artist.getinfo", "artist": "Grateful Dead"},
    "track info": {
        "method": "track.getinfo",
        "artist": "Grateful Dead",
        "track": "Friend of the Devil",
    },
}


def shape(value: Any, depth: int = 0) -> Any:
    """Keys and types only, so no listening data is written out."""
    if isinstance(value, dict):
        return {k: shape(v, depth + 1) for k, v in value.items()} if depth < 4 else "object"
    if isinstance(value, list):
        return [shape(value[0], depth + 1)] if value else []
    return type(value).__name__


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    key, user = os.environ.get("LASTFM_API_KEY", ""), os.environ.get("LASTFM_USER", "")
    if not key or not user:
        print("LASTFM_API_KEY and LASTFM_USER must be set")
        return 2
    out = Path("build/lastfm")
    out.mkdir(parents=True, exist_ok=True)
    fetcher = Fetcher(
        httpx.Client(headers={"user-agent": UA}, timeout=30), Path("build/lastfm_cache")
    )
    report: dict[str, Any] = {}
    for name, params in PROBES.items():
        query = {**params, "api_key": key, "format": "json"}
        if params["method"].startswith("user."):
            query["user"] = user
        url = f"{API}?{urlencode(query)}"
        entry: dict[str, Any] = {"url": redact_url(url)}
        try:
            page = fetcher.get(url)
            entry.update(status=page.status, headers=page.headers)
            try:
                entry["shape"] = shape(json.loads(page.body))
            except ValueError:
                entry["shape"] = "not JSON"
        except RobotsDisallowedError:
            entry["robots"] = "disallowed"
        except FetchError as exc:
            entry.update(error=str(exc), status=exc.status)
        report[name] = entry
    report["_limit_headers_seen"] = {h: sorted(v) for h, v in fetcher.signals.items()}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True), encoding="utf-8")
    print(
        json.dumps({k: v.get("status", v.get("robots")) for k, v in report.items() if k[0] != "_"})
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
