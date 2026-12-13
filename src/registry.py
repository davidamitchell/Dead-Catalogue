"""Choose and build connectors from config/sources.yaml (ADR-0019).

Each entry names a factory as "module:function". The registry imports it by that
text, so the core carries no import of any connector.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

import yaml

from src.config import ConfigError
from src.connector import (
    INCOMPLETE,
    ActNames,
    Batch,
    Connector,
    DateLevelRule,
    LayoutError,
    Period,
    ReadContext,
    SongIdentity,
)
from src.fetch import FetchError

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config" / "sources.yaml"
READERS = ("remote", "local")
# what on_error: skip steps over: the source could not be reached, or no longer looks right
SOURCE_FAILURES = (FetchError, LayoutError)


@dataclass(frozen=True)
class SourceSpec:
    id: str
    factory: str
    reader: str = "remote"
    options: dict[str, Any] = field(default_factory=dict)
    enabled: bool = True
    # first and last year the source is asked about; months outside are not requested
    years: tuple[int, int] | None = None
    # "skip": a failed request skips this source for the month and the run goes on
    on_error: str = "fail"
    # how often held pages are fetched again; None uses recheck_weeks in config/acts.yaml
    recheck_weeks: int | None = None


def _years(path: Path, source: str, value: Any) -> tuple[int, int] | None:
    if value is None:
        return None
    if (
        not isinstance(value, list)
        or len(value) != 2
        or not all(isinstance(y, int) and not isinstance(y, bool) for y in value)
        or value[0] > value[1]
    ):
        raise ConfigError(f"{path}: {source}: years must be [first, last]")
    return (value[0], value[1])


def load_sources(path: Path = DEFAULT_PATH) -> list[SourceSpec]:
    raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("sources"), list) or not raw["sources"]:
        raise ConfigError(f"{path}: expected a non-empty 'sources' list")
    specs: list[SourceSpec] = []
    for item in raw["sources"]:
        if not isinstance(item, dict) or not item.get("id") or ":" not in str(item.get("factory")):
            raise ConfigError(f"{path}: each source needs an id and a 'module:function' factory")
        reader = item.get("reader", "remote")
        if reader not in READERS:
            raise ConfigError(f"{path}: {item['id']}: reader must be one of {READERS}")
        options = item.get("options") or {}
        if not isinstance(options, dict):
            raise ConfigError(f"{path}: {item['id']}: options must be a mapping")
        sid = str(item["id"])
        enabled = item.get("enabled", True)
        if not isinstance(enabled, bool):
            raise ConfigError(f"{path}: {sid}: enabled must be true or false")
        on_error = item.get("on_error", "fail")
        if on_error not in ("fail", "skip"):
            raise ConfigError(f"{path}: {sid}: on_error must be fail or skip")
        weeks = item.get("recheck_weeks")
        if weeks is not None and (
            not isinstance(weeks, int) or isinstance(weeks, bool) or weeks < 1
        ):
            raise ConfigError(f"{path}: {sid}: recheck_weeks must be a positive whole number")
        specs.append(
            SourceSpec(
                sid,
                str(item["factory"]),
                reader,
                dict(options),
                enabled,
                _years(path, sid, item.get("years")),
                on_error,
                weeks,
            )
        )
    ids = [s.id for s in specs]
    if len(set(ids)) != len(ids):
        raise ConfigError(f"{path}: duplicate source id")
    return specs


class Guarded:
    """Applies a source's years and on_error settings around its connector."""

    def __init__(self, inner: Connector, spec: SourceSpec) -> None:
        self._inner = inner
        self._spec = spec
        self.source_id = inner.source_id
        self.kind = inner.kind

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def _outside(self, period: Period) -> bool:
        years = self._spec.years
        return years is not None and not years[0] <= period.year <= years[1]

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        if self._outside(period):
            return set()
        try:
            return self._inner.new_dates(period, ctx)
        except SOURCE_FAILURES:
            if self._spec.on_error == "skip":
                return None
            raise

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        if self._outside(period):
            return Batch(data={}, skipped=[(period.prefix, f"{self.source_id}: outside years")])
        try:
            return self._inner.read(period, ctx)
        except SOURCE_FAILURES as exc:
            if self._spec.on_error != "skip":
                raise
            reason = f"{INCOMPLETE}: {self.source_id} skipped after {exc}"
            return Batch(data={}, skipped=[(period.prefix, reason)])


def _factory_module(spec: SourceSpec) -> Any:
    module_name, _, _ = spec.factory.partition(":")
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise ConfigError(f"{spec.id}: cannot load {spec.factory}: {exc}") from exc


def date_level_rules(specs: list[SourceSpec]) -> dict[str, DateLevelRule]:
    """The rule of every configured source whose connector has no show number (enabled or not)."""
    rules = {spec.id: getattr(_factory_module(spec), "MULTI_SHOW_RULE", None) for spec in specs}
    return {source_id: rule for source_id, rule in rules.items() if rule is not None}


@cache
def configured_song_identity() -> SongIdentity:
    """The song identity of every configured source, enabled or not, from config/sources.yaml."""
    return song_identity(load_sources())


def song_identity(specs: list[SourceSpec]) -> SongIdentity:
    """Resolve (source id, song reference) to a canonical song id, or None.

    A connector module that names songs by a reference of its own offers `song_identity(ref)`;
    sources that do not offer one never claim a song.
    """
    by_source = {s.id: getattr(_factory_module(s), "song_identity", None) for s in specs}

    def identity(source_id: str, ref: str) -> str | None:
        resolve = by_source.get(source_id)
        return resolve(ref) if resolve is not None and ref else None

    return identity


def make_connectors(specs: list[SourceSpec], act_names: ActNames) -> list[Connector]:
    """Build each enabled connector, in the configured order.

    Each factory is called as `create(source_id, reader, options, act_names)`; a connector that
    names acts in its options checks them against `act_names` (the acts the catalogue holds).
    """
    made: list[Connector] = []
    for spec in specs:
        if not spec.enabled:
            continue
        _, _, function = spec.factory.partition(":")
        try:
            factory = getattr(_factory_module(spec), function)
        except AttributeError as exc:
            raise ConfigError(f"{spec.id}: cannot load {spec.factory}: {exc}") from exc
        connector = factory(spec.id, spec.reader, spec.options, act_names)
        guarded = spec.years is not None or spec.on_error != "fail"
        made.append(Guarded(connector, spec) if guarded else connector)
    return made
