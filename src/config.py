"""Collection configuration (config/acts.yaml): the acts the catalogue holds.

How a source finds an act is that source's own option in config/sources.yaml.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config" / "acts.yaml"


class ConfigError(ValueError):
    pass


# The catalogue's own curated source: hand-written song aliases and the matcher's decisions.
# It is the core's, not a connector's, so the core may name it.
CATALOGUE = "catalogue"


@dataclass(frozen=True)
class Act:
    act_id: str
    name: str


@dataclass(frozen=True)
class Config:
    acts: list[Act]
    songs: list[dict[str, Any]] = field(default_factory=list)
    recheck_weeks: int = 8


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
                )
            )
        except (KeyError, TypeError) as exc:
            raise ConfigError(f"{path}: bad act entry {item!r}") from exc
    ids = [a.act_id for a in acts]
    if len(set(ids)) != len(ids):
        raise ConfigError(f"{path}: duplicate act_id")
    weeks = raw.get("recheck_weeks", 8)
    if not isinstance(weeks, int) or isinstance(weeks, bool) or weeks < 1:
        raise ConfigError(f"{path}: recheck_weeks must be a positive whole number")
    return Config(
        recheck_weeks=weeks,
        acts=acts,
        songs=_load_songs(path.with_name("songs.yaml")),
    )


def _load_songs(path: Path) -> list[dict[str, Any]]:
    """Curated aliases: spellings that normalisation cannot resolve (W-0032)."""
    if not path.exists():
        return []
    raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    items = raw.get("songs") if isinstance(raw, dict) else None
    if not isinstance(items, list):
        raise ConfigError(f"{path}: expected a 'songs' list")
    songs = []
    for item in items:
        try:
            aliases = [str(a) for a in item["aliases"]]
            songs.append(
                {"song_id": str(item["song_id"]), "name": str(item["name"]), "aliases": aliases}
            )
        except (KeyError, TypeError) as exc:
            raise ConfigError(f"{path}: bad song entry {item!r}") from exc
    return songs
