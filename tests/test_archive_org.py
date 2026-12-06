"""Offline tests for the archive.org adapter, using the saved 1977-05-08 fixtures."""

from __future__ import annotations

import hashlib
from pathlib import Path

import httpx

from src.db import connect, load_dataset
from src.export import export_all
from src.fetch import Fetcher
from src.sources.archive_org import collect

FIX = Path(__file__).parent / "fixtures" / "archive_org"


def _fetcher(tmp_path: Path) -> Fetcher:
    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/robots.txt":
            return httpx.Response(404)
        if path == "/advancedsearch.php":
            return httpx.Response(200, content=(FIX / "search.json").read_bytes())
        name = path.rsplit("/", 1)[-1]
        return httpx.Response(200, content=(FIX / "metadata" / f"{name}.json").read_bytes())

    client = httpx.Client(
        transport=httpx.MockTransport(handler),
        headers={"user-agent": "dead-catalogue-test (+https://example.test/contact)"},
    )
    return Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)


def test_all_recordings_attach_to_one_event(tmp_path: Path) -> None:
    data = collect(_fetcher(tmp_path), "1977-05-08", lambda _i: [1])
    assert len(data["recordings"]) == 23
    assert {(r["show_date"], r["show_number"]) for r in data["recordings"]} == {("1977-05-08", 1)}
    assert {r["source_id"] for r in data["recordings"] + data["recording_facts"]} == {"archive_org"}
    assert all(
        r["source_ref"].startswith("https://archive.org/metadata/") for r in data["recording_facts"]
    )
    # the venue is spelled several ways; each spelling is kept, none dropped
    venues = {f["value"] for f in data["recording_facts"] if f["field"] == "venue"}
    assert len(venues) > 1
    assert sum(1 for f in data["recording_facts"] if f["field"] == "stream_only") == 15


def test_second_run_gives_same_rows_and_exports(tmp_path: Path) -> None:
    data = collect(_fetcher(tmp_path), "1977-05-08", lambda _i: [1])
    conn = connect(tmp_path / "c.db")
    first = load_dataset(conn, data)
    one = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in export_all(conn, tmp_path / "a")
    }
    second = load_dataset(conn, data)
    two = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in export_all(conn, tmp_path / "b")
    }
    assert first == second and one == two
    assert first.events == 1 and first.recordings == 23
