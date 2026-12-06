"""Choose and build connectors from config/sources.yaml (ADR-0019).

Each entry names a factory as "module:function". The registry imports it by that
text, so the core carries no import of any connector.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.config import ConfigError
from src.connector import Connector

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config" / "sources.yaml"
READERS = ("remote", "local")


@dataclass(frozen=True)
class SourceSpec:
    id: str
    factory: str
    reader: str = "remote"
    options: dict[str, Any] = field(default_factory=dict)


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
        specs.append(SourceSpec(str(item["id"]), str(item["factory"]), reader, dict(options)))
    ids = [s.id for s in specs]
    if len(set(ids)) != len(ids):
        raise ConfigError(f"{path}: duplicate source id")
    return specs


def make_connectors(specs: list[SourceSpec]) -> list[Connector]:
    """Build each connector, in the configured order."""
    made: list[Connector] = []
    for spec in specs:
        module_name, _, function = spec.factory.partition(":")
        try:
            factory = getattr(importlib.import_module(module_name), function)
        except (ImportError, AttributeError) as exc:
            raise ConfigError(f"{spec.id}: cannot load {spec.factory}: {exc}") from exc
        made.append(factory(spec.id, spec.reader, spec.options))
    return made
