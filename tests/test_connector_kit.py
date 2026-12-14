"""The building blocks the core hands every connector (src/connector_kit.py)."""

from __future__ import annotations

import pytest

from src.config import ConfigError
from src.connector import Period
from src.connector_kit import ShowsConnector, require_reader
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


def test_require_reader_rejects_a_reader_the_connector_does_not_build():
    require_reader("x", "local", "local")
    with pytest.raises(ConfigError, match="x: the remote reader is not built; only the local"):
        require_reader("x", "remote", "local")
    with pytest.raises(ConfigError, match="only the remote and local readers are built"):
        require_reader("x", "other", "remote", "local")


def test_a_shows_connector_has_nothing_new_to_report_and_is_a_shows_kind():
    class Mine(ShowsConnector):
        pass

    connector = Mine("m")
    assert (connector.kind, connector.source_id) == ("shows", "m")
    assert connector.new_dates(Period(1977, 5), None) == set()  # type: ignore[arg-type]
