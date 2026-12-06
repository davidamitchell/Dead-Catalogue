"""Offline tests for the exploration capture."""

from __future__ import annotations

import json
from pathlib import Path

import httpx

from src.explore import explore, slug
from src.fetch import Fetcher


def test_records_headers_body_and_failures(tmp_path: Path) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        if request.url.host == "bad.test":
            return httpx.Response(403)
        return httpx.Response(200, text="<html/>", headers={"RateLimit-Remaining": "9"})

    client = httpx.Client(
        transport=httpx.MockTransport(handler), headers={"user-agent": "t/1 (+https://x.test)"}
    )
    fetcher = Fetcher(client, tmp_path / "c", sleep=lambda _s: None)
    seeds = {"good": ["https://good.test/"], "bad": ["https://bad.test/x"]}
    outcome = explore(fetcher, seeds, tmp_path / "out")

    assert outcome["https://good.test/"] == "200"
    assert "403" in outcome["https://bad.test/x"]
    saved = json.loads(
        (tmp_path / "out/good" / f"{slug('https://good.test/')}.headers.json").read_text()
    )
    assert saved["status"] == 200 and saved["headers"]["ratelimit-remaining"] == "9"
    assert (tmp_path / "out/good" / f"{slug('https://good.test/')}.body").read_bytes() == b"<html/>"
    assert "error" in json.loads(
        (tmp_path / "out/bad" / f"{slug('https://bad.test/x')}.headers.json").read_text()
    )
