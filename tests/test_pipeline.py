"""End to end on saved responses: fetch, parse, match, load, export, query."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import httpx
import pytest

from src.connector import Period, ReadContext, ShowRef, Stored, no_song_identity
from src.dataset import merge_rows
from src.export import export_all, import_all
from src.fetch import Fetcher
from src.load import load_dataset
from src.schema import connect
from src.sources import jerrybase
from src.sources.archive_org import ArchiveOrgConnector

FIX = Path(__file__).parent / "fixtures"
EVENTS = {"19700214-01": 1, "19700214-02": 2, "19770508-01": 1}


def _fetcher(tmp_path: Path, seen: list[str] | None = None) -> Fetcher:
    def handler(request: httpx.Request) -> httpx.Response:
        url = request.url
        if seen is not None and url.path != "/robots.txt":
            seen.append(f"{url.host}{url.path}")
        if url.path == "/robots.txt":
            return httpx.Response(404)
        if url.host == "jerrybase.com":
            name = url.path.rsplit("/", 1)[-1]
            return httpx.Response(
                200, content=(FIX / "jerrybase" / f"event_{name}.html").read_bytes()
            )
        if url.path == "/advancedsearch.php":
            q = url.params["q"]
            file = "search_1970-02-14.json" if "1970-02-14" in q else "search.json"
            return httpx.Response(200, content=(FIX / "archive_org" / file).read_bytes())
        name = url.path.rsplit("/", 1)[-1]
        saved = FIX / "archive_org" / "metadata" / f"{name}.json"
        if saved.exists():
            return httpx.Response(200, content=saved.read_bytes())
        # 1970 items were never saved in full; give them the minimum metadata
        body = {"metadata": {"identifier": name, "collection": ["etree"]}}
        return httpx.Response(200, content=json.dumps(body).encode())

    client = httpx.Client(
        transport=httpx.MockTransport(handler),
        headers={"user-agent": "dead-catalogue-test (+https://example.test/contact)"},
    )
    return Fetcher(client, tmp_path / "cache", sleep=lambda _s: None)


def build_dataset(fetcher, numbers, *, archive_index=None, known_recordings=()):
    """Shows from saved jerrybase pages, then their recordings through the archive.org connector."""
    events = jerrybase.collect(fetcher, numbers)
    data = jerrybase.to_dataset(events)
    shows = [
        ShowRef(
            "jerrybase", e.show_date, e.show_number, "Grateful Dead", e.label, tuple(e.archive_ids)
        )
        for e in events
    ]
    stored = Stored(recordings={"archive_org": set(known_recordings)})
    connector = ArchiveOrgConnector(year_index=archive_index is not None, index=archive_index)
    ctx = ReadContext(fetcher, stored, shows)
    for year in sorted({e.show_date[:4] for e in events}):
        for month in sorted({e.show_date[5:7] for e in events if e.show_date[:4] == year}):
            period = Period(int(year), int(month))
            ctx = ReadContext(fetcher, stored, shows, connector.new_dates(period, ctx))
            merge_rows(data, connector.read(period, ctx).data)
    return data


@pytest.fixture
def loaded(tmp_path: Path):
    data = build_dataset(_fetcher(tmp_path), EVENTS)
    conn = connect(tmp_path / "c.db")
    load_dataset(conn, data, no_song_identity)
    return conn, data


def test_three_events_two_on_one_date(loaded):
    conn, _ = loaded
    rows = conn.execute("SELECT show_date, show_number FROM events ORDER BY 1, 2").fetchall()
    assert rows == [("1970-02-14", 1), ("1970-02-14", 2), ("1977-05-08", 1)]


def test_every_1977_recording_attaches_to_the_one_event(loaded):
    conn, _ = loaded
    n = conn.execute(
        "SELECT COUNT(DISTINCT recording_id) FROM recordings "
        "WHERE source_id = 'archive_org' AND show_date = '1977-05-08' AND show_number = 1"
    ).fetchone()[0]
    assert n == 23


def test_recording_spanning_both_1970_shows_attaches_to_both(loaded):
    conn, _ = loaded
    rows = conn.execute(
        "SELECT show_number FROM recordings WHERE source_id = 'archive_org' "
        "AND recording_id LIKE 'gd70-02-14.early-late%' ORDER BY 1"
    ).fetchall()
    assert rows == [(1,), (2,)]


def test_label_in_identifier_decides_when_jerrybase_has_no_link(loaded):
    conn, _ = loaded
    row = conn.execute(
        "SELECT value FROM facts WHERE field = 'recording_attachment' "
        "AND value LIKE '%clugston.flac1644: %'"
    ).fetchall()
    assert row and all("label late in identifier" in r[0] for r in row)


def test_setlist_has_segues_and_source_song_ids(loaded):
    conn, _ = loaded
    got = conn.execute(
        "SELECT song_raw, segue, source_song_ref FROM performances "
        "WHERE show_date = '1970-02-14' AND show_number = 1 ORDER BY position"
    ).fetchall()
    assert [g[0] for g in got] == [
        "Cold Rain And Snow",
        "Dark Star",
        "Saint Stephen",
        "The Eleven",
        "Turn On Your Lovelight",
    ]
    assert [g[1] for g in got] == [0, 1, 1, 1, 0]
    assert got[1][2] == "/songs/1052"


def test_most_played_song_query_runs_on_loaded_data(loaded):
    conn, _ = loaded
    top = conn.execute(
        "SELECT source_song_ref, COUNT(*) c FROM performances "
        "GROUP BY source_song_ref ORDER BY c DESC, source_song_ref LIMIT 1"
    ).fetchone()
    assert top[1] >= 2  # Saint Stephen is played twice at Cornell and once in 1970


def test_personnel_are_whole_lines_and_do_not_create_conflicts(loaded):
    conn, _ = loaded
    lines = {
        r[0]
        for r in conn.execute(
            "SELECT value FROM facts WHERE field = 'personnel' AND show_date = '1977-05-08'"
        )
    }
    assert "Jerry Garcia - electric guitar (lead), vocals" in lines
    assert conn.execute("SELECT COUNT(*) FROM conflicts").fetchone()[0] == 0


def test_recording_details_belong_to_the_recording_not_the_event(loaded):
    conn, _ = loaded
    # the venue is spelled several ways across recordings; none of that is an event conflict
    venues = conn.execute(
        "SELECT COUNT(DISTINCT value) FROM recording_facts WHERE field = 'venue'"
    ).fetchone()[0]
    assert venues > 1
    assert conn.execute("SELECT COUNT(*) FROM facts WHERE field = 'taper'").fetchone()[0] == 0


def test_second_load_and_second_build_give_identical_exports(tmp_path, loaded):
    conn, data = loaded
    one = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in export_all(conn, tmp_path / "a")
    }
    load_dataset(conn, data, no_song_identity)
    two = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in export_all(conn, tmp_path / "b")
    }
    assert one == two
    again = build_dataset(_fetcher(tmp_path / "second"), EVENTS)
    assert again == data


def test_loading_the_same_data_on_top_of_restored_files_changes_nothing(tmp_path, loaded):
    conn, data = loaded
    one = {p.name: p.read_bytes() for p in export_all(conn, tmp_path / "a")}
    restored = connect(tmp_path / "restored.db")
    import_all(restored, tmp_path / "a", no_song_identity)
    load_dataset(restored, data, no_song_identity)
    two = {p.name: p.read_bytes() for p in export_all(restored, tmp_path / "b")}
    assert one == two


def test_stored_recordings_and_a_year_index_mean_no_archive_org_request(loaded, tmp_path):
    conn, _ = loaded
    rows = conn.execute(
        "SELECT show_date, recording_id FROM recordings WHERE source_id = 'archive_org'"
    ).fetchall()
    index: dict[str, list[str]] = {}
    for date, recording in rows:
        index.setdefault(date, []).append(recording)
    seen: list[str] = []
    data = build_dataset(
        _fetcher(tmp_path / "again", seen),
        EVENTS,
        archive_index=index,
        known_recordings={r for _, r in rows},
    )
    assert not [u for u in seen if u.startswith("archive.org")]
    assert [u for u in seen if u.startswith("jerrybase.com")]
    assert data["events"]
    assert not [r for r in data["recordings"] if r["source_id"] == "archive_org"]
