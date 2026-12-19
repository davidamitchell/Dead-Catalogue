"""Build the data files the Pages site reads (W-0059, ADR-0029).

Reads the stored exports (ADR-0011) into a scratch database, derives the resolved shows,
and writes one compact JSON file per view. The files are build output, never committed.
Two builds of unchanged data write identical bytes. A new view adds one entry to `VIEWS`.
"""

from __future__ import annotations

import gzip
import json
import tempfile
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from src.config import ConfigError
from src.export import import_all
from src.precedence import load_precedence
from src.registry import configured_song_identity
from src.repertoire import song_lives
from src.schema import connect
from src.showbook import Show, resolved_shows
from src.surprise import SurpriseRules, score_shows

CONFIG = Path(__file__).resolve().parent.parent / "config" / "explore.yaml"
MAX_GZIPPED_BYTES = 1_000_000
UNHEARD, DEBUT = 1, 2
"""Song flags in the surprise file; docs/js/oddities.js reads the same values."""


class SiteFileTooLargeError(Exception):
    pass


@dataclass(frozen=True)
class SiteSettings:
    full_setlist_min_songs: int
    surprise: SurpriseRules


def load_settings(path: Path = CONFIG) -> SiteSettings:
    try:
        raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
        s = raw["surprise"]
        return SiteSettings(
            full_setlist_min_songs=int(raw["full_setlist_min_songs"]),
            surprise=SurpriseRules(
                prior_months=int(s["prior_months"]),
                min_prior_shows=int(s["min_prior_shows"]),
                smoothing=float(s["smoothing"]),
                non_song=frozenset(str(x) for x in raw["non_song"]),
            ),
        )
    except (yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
        raise ConfigError(f"{path}: {exc}") from exc


def surprise_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """The surprise view: per show its place, score, baseline, excess and each song's bits.

    Songs are given by index into `songs` to keep the file small, with flags UNHEARD (not in
    the prior window) and DEBUT. Unmatched setlist rows are counted, not listed.
    """
    rules = settings.surprise
    scored = score_shows(shows, rules)
    index: dict[str, int] = {}
    names: list[str] = []
    for show in shows:
        for play in show.plays:
            if play.song and play.song not in index:
                index[play.song] = len(names)
                names.append(play.name)
    segments = sorted({names[index[s]] for s in rules.non_song if s in index})
    rows = [
        {
            "date": item.show.date,
            "n": item.show.number,
            "venue": item.show.venue,
            "place": item.show.location,
            "score": item.score,
            "baseline": item.baseline,
            "excess": item.excess,
            "songs": [
                [index[x.song], x.bits, (UNHEARD if x.unheard else 0) | (DEBUT if x.debut else 0)]
                for x in item.songs
            ],
        }
        for item in scored
    ]
    return {
        "songs": names,
        "shows": rows,
        "notes": {
            "shows_with_setlist": len(shows),
            "scored": sum(1 for r in rows if r["score"] is not None),
            "unmatched_rows": sum(1 for s in shows for p in s.plays if not p.song),
            "full_setlist_min_songs": settings.full_setlist_min_songs,
            "prior_months": rules.prior_months,
            "min_prior_shows": rules.min_prior_shows,
            "segments": segments,
        },
    }


def repertoire_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Per song: first and last play, shows played, shows per year, and the longest gap."""
    years = sorted({int(s.date[:4]) for s in shows})
    shows_per_year = dict.fromkeys(years, 0)
    for s in shows:
        shows_per_year[int(s.date[:4])] += 1
    return {
        "years": years,
        "shows_per_year": [shows_per_year[y] for y in years],
        "songs": [
            {
                "name": life.name,
                "first": life.first,
                "last": life.last,
                "shows": life.shows,
                "per_year": [life.per_year.get(y, 0) for y in years],
                "gap": [
                    life.longest_gap.shows,
                    life.longest_gap.before,
                    life.longest_gap.after,
                    float(f"{life.longest_gap.chance:.3g}"),
                ]
                if life.longest_gap
                else None,
            }
            for life in song_lives(shows, settings.surprise.non_song)
        ],
        "notes": {
            "shows_with_setlist": len(shows),
            "unmatched_rows": sum(1 for s in shows for p in s.plays if not p.song),
            "segments": sorted(
                {p.name for s in shows for p in s.plays if p.song in settings.surprise.non_song}
            ),
        },
    }


VIEWS: dict[str, Callable[[list[Show], SiteSettings], dict[str, Any]]] = {
    "surprise": surprise_view,
    "repertoire": repertoire_view,
}


def write_view(out_dir: Path, name: str, view: dict[str, Any]) -> Path:
    body = json.dumps(view, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    size = len(gzip.compress(body, mtime=0))
    if size > MAX_GZIPPED_BYTES:
        raise SiteFileTooLargeError(f"{name}: {size} bytes gzipped, over {MAX_GZIPPED_BYTES}")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.json"
    path.write_bytes(body)
    return path


def build_site_data(data_dir: Path, out_dir: Path) -> list[Path]:
    """Write every view's file from the stored exports in `data_dir`."""
    settings = load_settings()
    with (
        tempfile.TemporaryDirectory() as scratch,
        closing(connect(Path(scratch) / "site.db")) as conn,
    ):
        import_all(conn, data_dir, configured_song_identity())
        shows = resolved_shows(conn, load_precedence())
    return [write_view(out_dir, name, build(shows, settings)) for name, build in VIEWS.items()]
