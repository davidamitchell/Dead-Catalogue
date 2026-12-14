"""Offline tests for the archive.org adapter, using the saved 1977-05-08 fixtures."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import httpx

from src.connector import no_song_identity
from src.export import export_all
from src.fetch import Fetcher
from src.load import load_dataset
from src.schema import connect
from src.sources.archive_org import collect, search_year

FIX = Path(__file__).parent / "fixtures" / "archive_org"


def _fetcher(tmp_path: Path, seen: list[str] | None = None) -> Fetcher:
    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(str(request.url))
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
    first = load_dataset(conn, data, no_song_identity)
    one = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in export_all(conn, tmp_path / "a")
    }
    second = load_dataset(conn, data, no_song_identity)
    two = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in export_all(conn, tmp_path / "b")
    }
    assert first == second and one == two
    assert first.events == 1 and first.recordings == 23


def test_a_recording_already_stored_is_not_fetched_again(tmp_path: Path) -> None:
    everything = collect(_fetcher(tmp_path / "a"), "1977-05-08", lambda _i: [1])
    stored = {r["recording_id"] for r in everything["recordings"]}
    left_out = sorted(stored)[0]
    seen: list[str] = []
    data = collect(
        _fetcher(tmp_path / "b", seen), "1977-05-08", lambda _i: [1], known=stored - {left_out}
    )
    assert [r["recording_id"] for r in data["recordings"]] == [left_out]
    assert [u for u in seen if "/metadata/" in u] == [f"https://archive.org/metadata/{left_out}"]


def _year_fetcher(tmp_path: Path, seen: list[str]) -> Fetcher:
    docs = [
        {"identifier": f"gd{n}", "date": d}
        for n, d in enumerate(
            ["1977-05-09T00:00:00Z", "1977-05-08T00:00:00Z", "1977-05-09T00:00:00Z"] * 2
        )
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        seen.append(str(request.url))
        rows = int(request.url.params["rows"])
        page = int(request.url.params["page"])
        body = {"response": {"numFound": len(docs), "docs": docs[(page - 1) * rows : page * rows]}}
        return httpx.Response(200, content=json.dumps(body).encode())

    client = httpx.Client(
        transport=httpx.MockTransport(handler),
        headers={"user-agent": "dead-catalogue-test (+https://example.test/contact)"},
    )
    return Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)


def test_one_year_search_pages_through_every_item_and_groups_them_by_date(tmp_path: Path) -> None:
    seen: list[str] = []
    found = search_year(_year_fetcher(tmp_path, seen), 1977, rows=4)
    assert len(seen) == 2
    assert found == {
        "1977-05-08": ["gd1", "gd4"],
        "1977-05-09": ["gd0", "gd2", "gd3", "gd5"],
    }


def test_an_item_with_empty_metadata_is_unattached_not_a_failure(tmp_path: Path) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(200, content=b"{}")

    client = httpx.Client(
        transport=httpx.MockTransport(handler),
        headers={"user-agent": "dead-catalogue-test (+https://example.test/contact)"},
    )
    fetcher = Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)
    data = collect(fetcher, "1974-05-01", lambda _i: [1], identifiers=["gone-item"])
    assert data["recordings"] == []
    assert [u["reason"] for u in data["unattached"]] == ["item metadata is empty"]
