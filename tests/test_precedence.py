"""Precedence: configuration picks a value per event field; nothing stored is changed."""

from __future__ import annotations

import pytest

from src.config import ConfigError
from src.connector import no_song_identity
from src.export import table_rows
from src.load import load_dataset
from src.precedence import Precedence, load_precedence, resolve
from src.schema import connect


def _db(*facts: tuple[str, str, str]):
    """Facts as (field, value, source) on one event."""
    conn = connect(":memory:")
    sources = sorted({s for _, _, s in facts})
    load_dataset(
        conn,
        {
            "sources": [{"source_id": s, "name": s} for s in sources],
            "events": [{"show_date": "1977-05-08", "show_number": 1}],
            "facts": [
                {
                    "show_date": "1977-05-08",
                    "show_number": 1,
                    "field": f,
                    "value": v,
                    "source_id": s,
                    "source_ref": f"ref-{s}",
                }
                for f, v, s in facts
            ],
        },
        no_song_identity,
    )
    return conn


def _one(conn, rules, field="venue"):
    return [r for r in resolve(conn, rules) if r.field == field]


def test_the_higher_ranked_source_wins_and_is_named():
    conn = _db(("venue", "Barton Hall", "a"), ("venue", "Barton Hall, Cornell", "b"))
    [got] = _one(conn, Precedence({"venue": ["b", "a"]}))
    assert (got.value, got.source_id, got.status) == ("Barton Hall, Cornell", "b", "resolved")


def test_changing_the_rule_changes_the_result_without_reloading():
    conn = _db(("venue", "Barton Hall", "a"), ("venue", "Barton Hall, Cornell", "b"))
    first = _one(conn, Precedence({"venue": ["a", "b"]}))[0].value
    second = _one(conn, Precedence({"venue": ["b", "a"]}))[0].value
    assert (first, second) == ("Barton Hall", "Barton Hall, Cornell")


def test_resolving_leaves_facts_and_conflicts_unchanged():
    conn = _db(("venue", "Barton Hall", "a"), ("venue", "Barton Hall, Cornell", "b"))
    before = {t: table_rows(conn, t)[1] for t in ("facts", "conflicts")}
    resolve(conn, Precedence({"venue": ["a", "b"]}))
    assert before == {t: table_rows(conn, t)[1] for t in before}
    assert len(before["conflicts"]) == 1


def test_a_disagreement_with_no_rule_is_unresolved_not_first_source_wins():
    conn = _db(("venue", "Barton Hall", "a"), ("venue", "Barton Hall, Cornell", "b"))
    [got] = _one(conn, Precedence({}))
    assert (got.value, got.source_id, got.status) == ("", "", "unresolved: no rule")


def test_a_source_that_disagrees_with_itself_leaves_the_field_unresolved():
    conn = _db(("venue", "Barton Hall", "a"), ("venue", "Barton", "a"), ("venue", "Other", "b"))
    [got] = _one(conn, Precedence({"venue": ["a", "b"]}))
    assert got.status == "unresolved: a gives several values"


def test_sources_that_agree_need_no_rule():
    conn = _db(("venue", "Barton Hall", "a"), ("venue", "Barton Hall", "b"))
    [got] = _one(conn, Precedence({}))
    assert (got.value, got.status) == ("Barton Hall", "resolved")


def test_a_source_missing_from_the_rule_ranks_below_listed_ones():
    conn = _db(("venue", "X", "z"), ("venue", "Y", "a"))
    [got] = _one(conn, Precedence({"venue": ["a"]}))
    assert (got.value, got.source_id) == ("Y", "a")


def test_the_rule_file_is_validated(tmp_path):
    path = tmp_path / "precedence.yaml"
    path.write_text("fields: {venue: [a, a]}")
    with pytest.raises(ConfigError):
        load_precedence(path)
    path.write_text("nothing: 1")
    with pytest.raises(ConfigError):
        load_precedence(path)


def test_the_committed_rules_load():
    assert "venue" in load_precedence().fields
