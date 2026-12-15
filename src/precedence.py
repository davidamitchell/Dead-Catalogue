"""Precedence (ADR-0020): which source's value is shown for an event field.

Precedence only chooses what the resolved view shows. It never deletes a stored
fact or a conflict. A field with sources that disagree and no rule is reported as
unresolved; the first source never wins by default.
"""

from __future__ import annotations

import sqlite3
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.config import ConfigError

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config" / "precedence.yaml"

# Event fields that have one true value, so two values are a conflict. Other
# fields (personnel, tags) are sets and never conflict. This list moves to the
# YAML configuration with the precedence rules (W-0021).
SINGLE_VALUED_FIELDS = ("venue", "city", "location", "show_label")


@dataclass(frozen=True)
class Precedence:
    """Per field, source ids from most to least trusted."""

    fields: dict[str, list[str]] = field(default_factory=dict)


@dataclass(frozen=True)
class Resolved:
    show_date: str
    show_number: int
    field: str
    value: str
    source_id: str
    status: str


def load_precedence(path: Path = DEFAULT_PATH) -> Precedence:
    raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    fields = raw.get("fields") if isinstance(raw, dict) else None
    if not isinstance(fields, dict):
        raise ConfigError(f"{path}: expected a 'fields' mapping")
    rules: dict[str, list[str]] = {}
    for name, sources in fields.items():
        if not isinstance(sources, list) or len(set(sources)) != len(sources):
            raise ConfigError(f"{path}: {name}: a list of distinct source ids is needed")
        rules[str(name)] = [str(s) for s in sources]
    return Precedence(rules)


def resolve(conn: sqlite3.Connection, rules: Precedence) -> list[Resolved]:
    """One row per event and single-valued field, reading the stored facts as they are."""
    marks = ", ".join("?" for _ in SINGLE_VALUED_FIELDS)
    seen: dict[tuple[str, int, str], dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for date, number, name, value, source in conn.execute(
        f"SELECT show_date, show_number, field, value, source_id FROM facts "
        f"WHERE field IN ({marks})",
        SINGLE_VALUED_FIELDS,
    ):
        seen[(date, number, name)][source].add(value)
    out = []
    for (date, number, name), by_source in sorted(seen.items()):
        order = rules.fields.get(name, [])
        ranked = sorted(by_source, key=lambda s: (order.index(s) if s in order else len(order), s))
        values = {v for vs in by_source.values() for v in vs}
        if len(values) == 1:
            value, source, status = next(iter(values)), ranked[0], "resolved"
        elif not any(s in order for s in by_source):
            value, source, status = "", "", "unresolved: no rule"
        elif len(by_source[ranked[0]]) > 1:
            value, source = "", ""
            status = f"unresolved: {ranked[0]} gives several values"
        else:
            source = ranked[0]
            value, status = next(iter(by_source[source])), "resolved"
        out.append(Resolved(date, number, name, value, source, status))
    return out


def chosen_setlists(
    conn: sqlite3.Connection, preference: Sequence[str]
) -> dict[tuple[str, int], tuple[str, str]]:
    """Per event, the setlist version used for it, as (source, content hash); its variant is
    given by `shown_variants`.

    The `setlist` rule: the first source in `preference` that has a setlist for the event.
    Within that source the highest content hash is taken, an arbitrary but repeatable pick
    until W-0022 records which version is current. Sources not in `preference` are not used.
    """
    ranks = {source: rank for rank, source in reversed(list(enumerate(preference)))}
    best: dict[tuple[str, int], tuple[int, str, str]] = {}
    for date, number, source, version in conn.execute(
        "SELECT show_date, show_number, source_id, MAX(content_hash) FROM performances"
        " GROUP BY show_date, show_number, source_id"
    ):
        if source not in ranks:
            continue
        current = best.get((date, number))
        if current is None or ranks[source] < current[0]:
            best[(date, number)] = (ranks[source], source, version)
    return {event: (source, version) for event, (_, source, version) in best.items()}


def shown_variants(
    conn: sqlite3.Connection, preference: Sequence[str]
) -> dict[tuple[str, int], str]:
    """Per event, the setlist variant shown for it: the variant of the version that the
    `setlist` rule picks (`chosen_setlists`). There is no second rule for variants."""
    chosen = chosen_setlists(conn, preference)
    shown: dict[tuple[str, int], str] = {}
    for date, number, source, version, variant in conn.execute(
        "SELECT v.show_date, v.show_number, s.source_id, s.content_hash, s.variant_id"
        " FROM variant_sources s JOIN setlist_variants v ON v.variant_id = s.variant_id"
    ):
        if chosen.get((date, number)) == (source, version):
            shown[(date, number)] = variant
    return shown
