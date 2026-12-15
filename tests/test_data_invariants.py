"""Rules the committed data must obey, checked over `data/*.csv` (not only that it reloads)."""

from __future__ import annotations

import csv
import sqlite3
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest

from src.derive import rebuild_conflicts
from src.export import import_all
from src.registry import configured_song_identity, date_level_rules, load_sources
from src.schema import RETIRED_TABLES, connect

DATA = Path(__file__).parent.parent / "data"
FIRST_DATE = "1965-01-01"
LAST_DATE = "1995-12-31"


def _csv_rows(name: str) -> list[dict[str, str]]:
    with (DATA / f"{name}.csv").open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture(scope="module")
def committed(tmp_path_factory: pytest.TempPathFactory) -> Iterator[sqlite3.Connection]:
    conn = connect(tmp_path_factory.mktemp("invariants") / "committed.db")
    import_all(conn, DATA, configured_song_identity())
    yield conn
    conn.close()


@pytest.fixture(scope="module")
def date_level_sources() -> list[str]:
    """Sources whose records carry a date but no show number (declared by their connectors)."""
    return sorted(date_level_rules(load_sources()))


def test_the_sources_without_a_show_number_are_found(date_level_sources: list[str]) -> None:
    assert date_level_sources


@pytest.mark.parametrize("table", ["facts", "setlist_versions", "performances"])
def test_a_date_level_record_sits_on_at_most_one_event(
    committed: sqlite3.Connection, date_level_sources: list[str], table: str
) -> None:
    marks = ", ".join("?" for _ in date_level_sources)
    spread = committed.execute(
        f"""
        SELECT source_id, source_ref, COUNT(DISTINCT show_date || '#' || show_number)
        FROM {table} WHERE source_id IN ({marks})
        GROUP BY source_id, source_ref
        HAVING COUNT(DISTINCT show_date || '#' || show_number) > 1
        """,
        date_level_sources,
    ).fetchall()
    assert spread == []


@pytest.mark.parametrize("table", ["facts", "setlist_versions", "performances"])
def test_no_date_level_record_sits_on_a_date_with_several_shows(
    committed: sqlite3.Connection, date_level_sources: list[str], table: str
) -> None:
    marks = ", ".join("?" for _ in date_level_sources)
    crowded = committed.execute(
        f"""
        SELECT DISTINCT t.source_id, t.show_date FROM {table} t
        WHERE t.source_id IN ({marks})
          AND (SELECT COUNT(*) FROM events e WHERE e.show_date = t.show_date) > 1
        """,
        date_level_sources,
    ).fetchall()
    assert crowded == []


def test_conflicts_are_exactly_what_the_facts_derive(committed: sqlite3.Connection) -> None:
    stored = {tuple(r.values()) for r in _csv_rows("conflicts")}
    rebuild_conflicts(committed)
    derived = {tuple(str(v) for v in row) for row in committed.execute("SELECT * FROM conflicts")}
    assert stored == derived


def test_the_show_numbers_of_every_date_run_from_one_with_no_gap() -> None:
    by_date: dict[str, list[int]] = {}
    for row in _csv_rows("events"):
        by_date.setdefault(row["show_date"], []).append(int(row["show_number"]))
    gapped = {
        day: sorted(numbers)
        for day, numbers in by_date.items()
        if sorted(numbers) != list(range(1, len(numbers) + 1))
    }
    assert gapped == {}


def test_no_file_of_a_retired_table_is_committed() -> None:
    assert [t for t in RETIRED_TABLES if (DATA / f"{t}.csv").exists()] == []


def _in_range(text: str) -> bool:
    """A full date must be real and in range. A partial date (YYYY or YYYY-MM, which a source
    gives when it knows no more, recorded as unattached) must fall in a year of the range."""
    if len(text) <= 7:
        year = text[:4]
        return year.isdigit() and FIRST_DATE[:4] <= year <= LAST_DATE[:4]
    try:
        parsed = date.fromisoformat(text)
    except ValueError:
        return False
    return date.fromisoformat(FIRST_DATE) <= parsed <= date.fromisoformat(LAST_DATE)


def test_every_date_is_within_the_years_of_the_band() -> None:
    outside = [
        (path.name, row["show_date"])
        for path in sorted(DATA.glob("*.csv"))
        for row in _csv_rows(path.stem)
        if "show_date" in row and not _in_range(row["show_date"])
    ]
    assert outside == []


def test_every_event_holds_at_least_one_record(committed: sqlite3.Connection) -> None:
    empty = committed.execute(
        """
        SELECT e.show_date, e.show_number FROM events e
        WHERE NOT EXISTS (SELECT 1 FROM facts t
                          WHERE t.show_date = e.show_date AND t.show_number = e.show_number)
          AND NOT EXISTS (SELECT 1 FROM setlist_versions t
                          WHERE t.show_date = e.show_date AND t.show_number = e.show_number)
        """
    ).fetchall()
    assert empty == []


def test_a_jerrybase_show_number_is_its_place_among_that_dates_jerrybase_pages(
    committed: sqlite3.Connection,
) -> None:
    """jerrybase numbers a day's pages in the order played (ADR-0026), so a stored number
    that differs from the page's rank on its date would split a show on the next live run."""
    pages: dict[str, set[tuple[str, int]]] = {}
    for show_date, number, ref in committed.execute(
        "SELECT DISTINCT show_date, show_number, source_ref FROM facts WHERE source_id = 'jerrybase'"
    ):
        pages.setdefault(show_date, set()).add((ref, number))
    wrong = [
        (show_date, ref, number, place)
        for show_date, held in pages.items()
        for place, (ref, number) in enumerate(sorted(held), start=1)
        if number != place
    ]
    assert wrong == []


def test_every_source_setlist_version_maps_to_exactly_one_variant(
    committed: sqlite3.Connection,
) -> None:
    """Variants are derived from every source's setlist version, so none is left out or split."""
    off = committed.execute(
        """
        SELECT v.show_date, v.show_number, v.source_id, v.source_ref, v.content_hash,
               (SELECT COUNT(*) FROM variant_sources s JOIN setlist_variants sv
                  ON sv.variant_id = s.variant_id
                WHERE sv.show_date = v.show_date AND sv.show_number = v.show_number
                  AND s.source_id = v.source_id AND s.source_ref = v.source_ref
                  AND s.content_hash = v.content_hash) AS n
        FROM setlist_versions v
        WHERE n != 1
        """
    ).fetchall()
    assert off == []


def test_every_show_with_a_setlist_has_at_least_one_variant(committed: sqlite3.Connection) -> None:
    missing = committed.execute(
        """
        SELECT DISTINCT v.show_date, v.show_number FROM setlist_versions v
        WHERE NOT EXISTS (SELECT 1 FROM setlist_variants s
                          WHERE s.show_date = v.show_date AND s.show_number = v.show_number)
        """
    ).fetchall()
    assert missing == []
