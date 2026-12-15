"""The building blocks the core hands every connector (src/connector_kit.py)."""

from __future__ import annotations

from src.dataset import merge_rows


def test_merge_rows_adds_new_keys_and_skips_rows_already_held_keeping_order():
    into = {"a": [{"n": 1}]}
    merge_rows(into, {"a": [{"n": 2}, {"n": 1}, {"n": 2}], "b": [{"n": 3}]})
    assert into == {"a": [{"n": 1}, {"n": 2}], "b": [{"n": 3}]}


def test_merge_rows_is_not_quadratic():
    rows = [{"n": n} for n in range(20000)]
    into: dict[str, list[dict[str, int]]] = {}
    merge_rows(into, {"a": rows})
    merge_rows(into, {"a": rows})
    assert len(into["a"]) == 20000
