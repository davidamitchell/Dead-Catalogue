"""Collection configuration (config/acts.yaml). Adding a band is a config change."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config" / "acts.yaml"


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Act:
    act_id: str
    name: str
    jerrybase_band: str
    jerrybase_act_type: str


@dataclass(frozen=True)
class Config:
    acts: list[Act]
    include_categories: list[str]


def load(path: Path = DEFAULT_PATH) -> Config:
    raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("acts"), list) or not raw["acts"]:
        raise ConfigError(f"{path}: expected a non-empty 'acts' list")
    acts = []
    for item in raw["acts"]:
        try:
            acts.append(
                Act(
                    act_id=str(item["act_id"]),
                    name=str(item["name"]),
                    jerrybase_band=str(item["jerrybase"]["band"]),
                    jerrybase_act_type=str(item["jerrybase"]["act_type"]),
                )
            )
        except (KeyError, TypeError) as exc:
            raise ConfigError(f"{path}: bad act entry {item!r}") from exc
    ids = [a.act_id for a in acts]
    if len(set(ids)) != len(ids):
        raise ConfigError(f"{path}: duplicate act_id")
    categories = raw.get("include_categories", ["Public"])
    if not isinstance(categories, list) or not categories:
        raise ConfigError(f"{path}: include_categories must be a non-empty list")
    return Config(acts=acts, include_categories=[str(c) for c in categories])
