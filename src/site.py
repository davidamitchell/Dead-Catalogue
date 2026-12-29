"""Build the data files the Pages site reads (W-0059, ADR-0029).

Reads the stored exports (ADR-0011) into a scratch database, derives the resolved shows,
and writes one compact JSON file per view. The files are build output, never committed.
Two builds of unchanged data write identical bytes. A new view adds one entry to `VIEWS`.
"""

from __future__ import annotations

import calendar
import csv
import json
import math
import tempfile
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from contextlib import closing
from dataclasses import dataclass, replace
from itertools import groupby
from pathlib import Path
from typing import Any

import yaml

from src.affinity import affinity, segue_pairs
from src.catalogue import Catalogue
from src.config import ConfigError
from src.eras import find_eras
from src.export import import_all
from src.grouppages import group_pages, venues
from src.groups import Kind, months, people, seasons, states
from src.leads import page_leads
from src.lineup import keyboard_eras, lineup_changes, split_chance, stints, with_and_without
from src.markup import Names
from src.pages import slug, write_pages
from src.peoplepages import people_pages
from src.places import load_states
from src.precedence import load_precedence
from src.registry import configured_song_identity
from src.repertoire import BUST_OUT_GAP, bust_outs, song_lives
from src.runs import find_runs
from src.schema import connect
from src.settwo import STAGES, second_set_flow
from src.showbook import Play, Show, every_show
from src.showmap import show_map
from src.showpages import show_pages
from src.slots import SLOTS, first_set_openers, set_break_handovers, song_slots
from src.songpages import TOP, song_pages
from src.suites import find_returns, find_suites
from src.surprise import SurpriseRules, era_ranks, score_shows
from src.transitions import END, KINDS, START, count_transitions, typical_shows, year_steps
from src.turnover import activity, footprints, survival

CONFIG = Path(__file__).resolve().parent.parent / "config" / "explore.yaml"
UNHEARD, DEBUT = 1, 2
"""Song flags in the surprise file; docs/js/oddities.js reads the same values."""


@dataclass(frozen=True)
class SiteSettings:
    full_setlist_min_songs: int
    surprise: SurpriseRules
    min_expected_avoided: float = 3.0
    suite_min_length: int = 3
    suite_min_shows: int = 5
    returns_between: int = 3
    slot_min_plays: int = 5
    river_songs: int = 40
    affinity_songs: int = 100
    segue_share: float = 0.5
    era_min_shows: int = 3
    era_components: int = 10
    era_min_segment: int = 6
    run_max_gap: int = 2
    run_months: int = 6
    drums_space: frozenset[str] = frozenset()
    lineup_max_absence: int = 5
    lineup_min_stint: int = 3
    lineup_still_months: int = 12
    keyboards: tuple[str, ...] = ()
    compare_musician: str = ""
    skip_sets: tuple[str, ...] = ()
    unidentified_prefix: str = "unidentified-"
    length_min_song: int = 20
    small_year: int = 20
    length_min_year: int = 5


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
            min_expected_avoided=float(raw["transitions"]["min_expected_avoided"]),
            suite_min_length=int(raw["suites"]["min_length"]),
            suite_min_shows=int(raw["suites"]["min_shows"]),
            returns_between=int(raw["suites"]["returns_between"]),
            slot_min_plays=int(raw["slots"]["min_plays"]),
            river_songs=int(raw["turnover"]["river_songs"]),
            affinity_songs=int(raw["affinity"]["songs"]),
            segue_share=float(raw["affinity"]["segue_share"]),
            era_min_shows=int(raw["eras"]["min_shows"]),
            era_components=int(raw["eras"]["components"]),
            era_min_segment=int(raw["eras"]["min_segment"]),
            run_max_gap=int(raw["runs"]["max_gap_days"]),
            run_months=int(raw["runs"]["months_around"]),
            drums_space=frozenset(str(x) for x in raw["drums_space"]),
            lineup_max_absence=int(raw["lineup"]["max_absence"]),
            lineup_min_stint=int(raw["lineup"]["min_stint"]),
            lineup_still_months=int(raw["lineup"]["still_months"]),
            keyboards=tuple(str(x) for x in raw["lineup"]["keyboards"]),
            compare_musician=str(raw["lineup"]["compare"]),
            skip_sets=tuple(str(x).lower() for x in raw["skip_sets"]),
            unidentified_prefix=str(raw["unidentified_prefix"]).lower(),
            length_min_song=int(raw["lengths"]["min_song"]),
            small_year=int(raw["small_year"]),
            length_min_year=int(raw["lengths"]["min_year"]),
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
    eras = era_ranks(
        scored, rules.prior_months, settings.full_setlist_min_songs, rules.min_prior_shows
    )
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
            "era": era,
            "songs": [
                [index[x.song], x.bits, (UNHEARD if x.unheard else 0) | (DEBUT if x.debut else 0)]
                for x in item.songs
            ],
        }
        for item, era in zip(scored, eras, strict=True)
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
    back = bust_outs(shows, settings.surprise.non_song)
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
                "back": list(back.get(life.song, ())),
            }
            for life in song_lives(shows, settings.surprise.non_song)
        ],
        "notes": {
            "shows_with_setlist": len(shows),
            "unmatched_rows": sum(1 for s in shows for p in s.plays if not p.song),
            "small_year": settings.small_year,
            "bust_out_gap": BUST_OUT_GAP,
            "segments": sorted(
                {p.name for s in shows for p in s.plays if p.song in settings.surprise.non_song}
            ),
        },
    }


def transitions_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Every transition with its count, segues and via-segment count, plus show counts per song.

    Node 0 is START and node 1 is END. Each edge carries its expected count under the
    stratified null model (src/transitions.py); `avoided` lists, per song, the songs never seen
    after it although the null expects at least `min_expected_avoided`.
    """
    found = count_transitions(shows, settings.surprise.non_song, settings.min_expected_avoided)
    split = year_steps(shows, settings.surprise.non_song)
    years_seen = sorted(split.shows)
    names = {START: "Set start", END: "Set end"}
    for show in shows:
        for play in show.plays:
            if play.song and play.song not in settings.surprise.non_song:
                names.setdefault(play.song, play.name)
    for a, b in found.edges:
        for node in (a, b):
            names.setdefault(node, f"{node[1:]} (unmatched)")
    order = [START, END] + sorted(n for n in names if n not in (START, END))
    index = {n: i for i, n in enumerate(order)}
    non_song = settings.surprise.non_song
    typical = typical_shows(
        shows, non_song, settings.full_setlist_min_songs, settings.surprise.smoothing
    )
    return {
        "typical": {
            year: {
                "date": show.date,
                "n": show.number,
                "venue": show.venue,
                "place": show.location,
                "bits": score,
                "shows_that_year": sum(1 for s in shows if s.date[:4] == year),
                "sets": [
                    [label, [p.name for p in rows if p.song not in non_song]]
                    for label, rows in groupby(show.plays, key=lambda p: p.set_label)
                ],
            }
            for year, (show, score) in typical.items()
        },
        "songs": [names[n] for n in order],
        "shows_with": [found.shows_with.get(n, 0) for n in order],
        "edges": sorted(
            [index[a], index[b], e.count, e.segues, e.via_segment, round(e.expected, 2)]
            for (a, b), e in found.edges.items()
        ),
        # Per year and kind of set, so the page can rebuild counts and the null for any
        # window of years (W-0134): [year, kind, from, to, count, segues, via segment].
        "years": years_seen,
        "kinds": list(KINDS),
        "year_steps": sorted(
            [years_seen.index(y), KINDS.index(k), index[a], index[b], *row]
            for (y, k, a, b), row in split.steps.items()
        ),
        "year_shows_with": sorted(
            [years_seen.index(y), index[song], n] for (y, song), n in split.shows_with.items()
        ),
        "year_shows": [split.shows[y] for y in years_seen],
        "avoided": {
            str(index[a]): [[index[b], round(e, 2)] for b, e in songs]
            for a, songs in sorted(found.avoided.items(), key=lambda kv: index[kv[0]])
        },
        "notes": {
            "shows_with_setlist": found.shows,
            "min_expected_avoided": settings.min_expected_avoided,
            "typical_min_songs": settings.full_setlist_min_songs,
            "smoothing": settings.surprise.smoothing,
            "segments": sorted(
                {p.name for s in shows for p in s.plays if p.song in settings.surprise.non_song}
            ),
        },
    }


def suites_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Suites (fixed runs of songs) and returns (a song played again later in the same show)."""
    non_song = settings.surprise.non_song
    names: dict[str, str] = {}
    for show in shows:
        for play in show.plays:
            if play.song:
                names.setdefault(play.song, play.name)
    suites = find_suites(shows, non_song, settings.suite_min_length, settings.suite_min_shows)
    returns = find_returns(shows, non_song, settings.returns_between)
    return {
        "suites": [
            {
                "songs": [names[x] for x in s.songs],
                "shows": s.shows,
                "first": s.first,
                "last": s.last,
                "segue_links": list(s.segue_links),
            }
            for s in suites
        ],
        "returns": [
            {
                "song": names[r.song],
                "shows": r.shows,
                "first": r.first,
                "last": r.last,
                "between": [[[names[x] for x in run], n] for run, n in r.between],
            }
            for r in returns
        ],
        "notes": {
            "shows_with_setlist": len(shows),
            "min_length": settings.suite_min_length,
            "min_shows": settings.suite_min_shows,
            "segments": sorted({p.name for s in shows for p in s.plays if p.song in non_song}),
        },
    }


def slots_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Per song: slot counts per year (in `SLOTS` order) and plays per tenth of the show."""
    non_song = settings.surprise.non_song
    names: dict[str, str] = {}
    for show in shows:
        for play in show.plays:
            if play.song:
                names.setdefault(play.song, play.name)
    found = song_slots(shows, non_song)
    order = sorted(found, key=lambda s: (-found[s].plays, names[s], s))
    openers = first_set_openers(shows, non_song)
    handovers = set_break_handovers(shows, non_song)
    return {
        # Set-one closer to set-two opener (W-0139): [closer, opener, shows, chance].
        "handovers": sorted(
            ([names[a], names[b], n, round(e, 2)] for (a, b), (n, e) in handovers.items()),
            key=lambda r: (r[0], -r[2], r[1]),
        ),
        "slots": list(SLOTS),
        "openers": {
            str(y): sorted(([names[s], n] for s, n in c.items()), key=lambda x: (-x[1], x[0]))
            for y, c in sorted(openers.items())
        },
        "songs": [
            {
                "name": names[s],
                "plays": found[s].plays,
                "years": {y: [c[k] for k in SLOTS] for y, c in sorted(found[s].by_year.items())},
                "position": found[s].position,
            }
            for s in order
        ],
        "notes": {
            "shows_with_setlist": len(shows),
            "min_plays": settings.slot_min_plays,
            "small_year": settings.small_year,
            "segments": sorted({p.name for s in shows for p in s.plays if p.song in non_song}),
        },
    }


def _changes(shows: list[Show], settings: SiteSettings) -> list[list[Any]]:
    found = lineup_changes(shows, settings.lineup_max_absence, settings.lineup_min_stint)
    return [[c.date, list(c.joined), list(c.left)] for c in found]


def _shows_per_year(shows: list[Show]) -> dict[int, int]:
    return dict(Counter(int(s.date[:4]) for s in shows))


def _river_activity(
    shows: list[Show], lives: list[Any], years: list[int], settings: SiteSettings
) -> dict[str, Any]:
    """The river by decayed activity (W-0061 part 2, W-0131): the most active songs of the
    full span, each year's mean activity per song, and every song's total."""
    non_song = settings.surprise.non_song
    dated = [
        (s.date, frozenset(p.song for p in s.plays if p.song and p.song not in non_song))
        for s in sorted(shows, key=lambda s: (s.date, s.number))
    ]
    act = activity(dated, years)
    names = {life.song: life for life in lives}
    ranked = sorted(
        (s for s in act.per_year if s in names),
        key=lambda s: (-sum(act.per_year[s]), names[s].name),
    )[: settings.river_songs]
    ranked.sort(key=lambda s: (names[s].first, names[s].name))
    return {
        "half_life_days": act.half_life,
        "songs": [names[s].name for s in ranked],
        "per_year": [act.per_year[s] for s in ranked],
        "all_per_year": act.all_per_year,
    }


def turnover_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """The repertoire as a whole: footprint per year, the river, survival and play gaps."""
    lives = song_lives(shows, settings.surprise.non_song)
    years = sorted({y for life in lives for y in life.per_year})
    biggest = sorted(lives, key=lambda life: (-life.shows, life.name))[: settings.river_songs]
    biggest.sort(key=lambda life: (life.first, life.name))
    gaps = [g for life in lives for g in life.gaps]
    edges = [0, 1, 2, 5, 10, 25, 50, 100, 250, 500]
    return {
        "years": years,
        "footprint": [
            [f.year, f.size, f.effective, f.turnover, f.shows, f.in_sample]
            for f in footprints(lives, _shows_per_year(shows), settings.small_year)
        ],
        "river": {
            "songs": [life.name for life in biggest],
            "per_year": [[life.per_year.get(y, 0) for y in years] for life in biggest],
            "all_per_year": [sum(life.per_year.get(y, 0) for life in lives) for y in years],
            "activity": _river_activity(shows, lives, years, settings),
        },
        "survival": [list(step) for step in survival(lives)],
        "lineup": _changes(shows, settings),
        "gaps": {
            "edges": edges,
            "counts": [
                sum(1 for g in gaps if lo <= g < hi)
                for lo, hi in zip(edges, [*edges[1:], math.inf], strict=True)
            ],
        },
        "notes": {
            "shows_with_setlist": len(shows),
            "songs": len(lives),
            "small_year": settings.small_year,
        },
    }


def affinity_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Per window (the whole span, then each decade): the most played songs in cluster order,
    their show counts, co-occurring shows for every pair (upper triangle, row by row), and
    the pairs that are mostly segue-linked."""
    names = {p.song: p.name for s in shows for p in s.plays if p.song}
    windows: dict[str, list[Show]] = {"All years": list(shows)}
    for show in shows:
        windows.setdefault(f"{show.date[:3]}0s", []).append(show)
    out = {}
    for label, group in windows.items():
        found = affinity(
            group, settings.surprise.non_song, settings.affinity_songs, settings.segue_share
        )
        size = len(found.songs)
        out[label] = {
            "songs": [names[s] for s in found.songs],
            "shows": found.shows,
            "counts": list(found.counts),
            "together": [
                found.together.get((i, j), 0) for i in range(size) for j in range(i + 1, size)
            ],
            "segue_linked": sorted([i, j] for i, j in found.segue_linked),
        }
    # Every show's songs and segued pairs, so the page can rebuild the matrix for any window
    # of years (W-0138). Songs are numbered in key order, which the clustering's ties follow.
    non_song = settings.surprise.non_song
    keys = sorted({p.song for s in shows for p in s.plays if p.song and p.song not in non_song})
    at = {k: i for i, k in enumerate(keys)}
    return {
        "windows": out,
        "catalogue": {
            "songs": [names[k] for k in keys],
            "shows": [
                [
                    int(s.date[:4]),
                    sorted({at[p.song] for p in s.plays if p.song in at}),
                    sorted(sorted(at[x] for x in pair) for pair in segue_pairs(s, non_song)),
                ]
                for s in shows
            ],
        },
        "notes": {"segue_share": settings.segue_share, "songs": settings.affinity_songs},
    }


def showmap_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """The show map (each full show's two coordinates), the eras, and the lineup changes."""
    non_song = settings.surprise.non_song
    placed = show_map(shows, non_song, settings.full_setlist_min_songs)
    eras = find_eras(
        shows, non_song, settings.era_min_shows, settings.era_components, settings.era_min_segment
    )
    return {
        "shows": [[s.date, s.number, s.venue, s.location, x, y] for s, x, y in placed],
        "eras": [[e.start, e.end, e.shows] for e in eras],
        "lineup": _changes(shows, settings),
        "notes": {
            "shows_with_setlist": len(shows),
            "min_songs": settings.full_setlist_min_songs,
            "min_shows": settings.era_min_shows,
            "components": settings.era_components,
            "min_segment": settings.era_min_segment,
        },
    }


def years_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Year in review: per year, its shows, top songs, debuts, last plays, venues, the oddest
    and the most typical show. Comparisons with the year before are made in the page."""
    non_song = settings.surprise.non_song
    rules = settings.surprise
    lives = song_lives(shows, non_song)
    scored = score_shows(shows, rules)
    eras = era_ranks(
        scored, rules.prior_months, settings.full_setlist_min_songs, rules.min_prior_shows
    )
    typical = typical_shows(shows, non_song, settings.full_setlist_min_songs, rules.smoothing)
    out: dict[str, Any] = {}
    final = max(s.date for s in shows)[:4]
    for year in sorted({s.date[:4] for s in shows}):
        group = [s for s in shows if s.date[:4] == year]
        y = int(year)
        plays = sorted(
            ((life.per_year[y], life.name) for life in lives if y in life.per_year),
            key=lambda x: (-x[0], x[1]),
        )
        odd = [
            (era, item.excess, item.show)
            for item, era in zip(scored, eras, strict=True)
            if era is not None
            and item.excess is not None
            and item.show.date[:4] == year
            and len(item.songs) >= settings.full_setlist_min_songs
        ]
        oddest = max(odd, key=lambda x: (x[0], x[1]), default=None)
        venues = Counter(s.venue for s in group if s.venue)
        months = Counter(int(s.date[5:7]) for s in group)
        out[year] = {
            "shows": [
                [
                    s.date,
                    s.number,
                    s.venue,
                    s.location,
                    sum(1 for p in s.plays if p.song and p.song not in non_song),
                    int("official-release" in s.tags),
                ]
                for s in group
            ],
            "top": [[name, n] for n, name in plays[:10]],
            "songs": len(plays),
            "debuts": sorted(life.name for life in lives if life.first[:4] == year),
            "lasts": [] if year == final else sorted(x.name for x in lives if x.last[:4] == year),
            "venues": [[v, n] for v, n in sorted(venues.items(), key=lambda x: (-x[1], x[0]))[:5]],
            "months": [months.get(m, 0) for m in range(1, 13)],
            "oddest": [oddest[2].date, oddest[2].venue, oddest[0], oddest[2].number]
            if oddest
            else None,
            "typical": [typical[year][0].date, typical[year][0].venue, typical[year][0].number]
            if year in typical
            else None,
        }
    return {"years": out, "notes": {"shows_with_setlist": len(shows)}}


def shows_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Every show's setlist for the show page: per set its label and rows of [song index,
    segued into the next row, is a segment]. Unmatched rows keep their raw name."""
    non_song = settings.surprise.non_song
    index: dict[str, int] = {}
    names: list[str] = []

    def at(song: str, name: str) -> int:
        key = song or f"?{name}"
        if key not in index:
            index[key] = len(names)
            names.append(name if song else f"{name} (unmatched)")
        return index[key]

    rows = []
    for show in shows:
        sets = [
            [label, [[at(p.song, p.name), int(p.segue), int(p.song in non_song)] for p in group]]
            for label, group in (
                (k, list(g)) for k, g in groupby(show.plays, key=lambda p: p.set_label)
            )
        ]
        rows.append(
            [
                show.date,
                show.number,
                show.venue,
                show.location,
                int("official-release" in show.tags),
                sets,
            ]
        )
    return {"songs": names, "shows": rows, "notes": {"shows_with_setlist": len(shows)}}


def runs_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Multi-night runs: per run its shows, venue, songs, the songs repeated, and chance."""
    names = {p.song: p.name for s in shows for p in s.plays if p.song}
    found = find_runs(shows, settings.surprise.non_song, settings.run_max_gap, settings.run_months)
    return {
        "runs": [
            {
                "venue": r.shows[0].venue,
                "place": r.shows[0].location,
                "dates": [s.date for s in r.shows],
                "numbers": [s.number for s in r.shows],
                "songs": r.songs,
                "repeated": sorted(names[x] for x in r.repeated),
                "expected": r.expected,
            }
            for r in found
        ],
        "notes": {"max_gap": settings.run_max_gap, "months": settings.run_months},
    }


def settwo_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Second-set flow per decade: sets, sets with Drums or Space, songs before and after
    them, and the commonest songs at each stage with their counts."""
    names = {p.song: p.name for s in shows for p in s.plays if p.song}
    found = second_set_flow(shows, settings.surprise.non_song, settings.drums_space)
    return {
        "stages": list(STAGES),
        "decades": {
            decade: {
                "sets": f.sets,
                "with_drums": f.with_drums,
                "before": sorted(f.before),
                "after": sorted(f.after),
                "top": {
                    stage: [
                        [names[s], n]
                        for s, n in sorted(c.items(), key=lambda x: (-x[1], names[x[0]]))[:8]
                    ]
                    for stage, c in f.stages.items()
                },
            }
            for decade, f in sorted(found.items())
        },
    }


def lineup_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Lineup: each musician's stints, the changes at the exact show, the keyboard eras with
    the songs that arrived and left in each, and one musician's shows against the other shows
    of the same months."""
    non_song = settings.surprise.non_song
    absence, stint = settings.lineup_max_absence, settings.lineup_min_stint
    plays = {life.name: life.shows for life in song_lives(shows, non_song)}
    eras = keyboard_eras(
        shows, settings.keyboards, non_song, absence, stint, settings.lineup_still_months
    )
    who = settings.compare_musician
    c = with_and_without(shows, who, non_song)
    return {
        "stints": [[s.musician, s.first, s.last, s.shows] for s in stints(shows, absence, stint)],
        "changes": _changes(shows, settings),
        "keyboards": [
            {
                "players": list(e.players),
                "first": e.first,
                "last": e.last,
                "shows": e.shows,
                "arrived": [[n, plays[n]] for n in e.arrived],
                "left": [[n, plays[n]] for n in e.left],
            }
            for e in eras
            if e.players
        ],
        "compare": {
            "musician": who,
            "with_shows": c.with_shows,
            "without_shows": c.without_shows,
            "with_songs": round(c.with_songs, 2),
            "without_songs": round(c.without_songs, 2),
            "songs": [
                [n, a, b, round(split_chance(a, b, c.with_shows, c.without_shows), 4)]
                for n, a, b in c.songs
            ],
        },
        "notes": {
            "max_absence": absence,
            "min_stint": stint,
            "still_months": settings.lineup_still_months,
        },
    }


def lengths_view(shows: list[Show], settings: SiteSettings) -> dict[str, Any]:
    """Song length (W-0066): per song with enough timed performances, every timed
    performance and, per year with at least `length_min_year` of them, the 10th, 50th and
    90th percentiles. A performance that segued into the next song is flagged: its track
    usually runs into the transition."""
    non_song = settings.surprise.non_song
    by_song: dict[str, list[tuple[str, float, bool, int]]] = {}
    names: dict[str, str] = {}
    timed_plays = song_plays = 0
    for show in shows:
        for p in show.plays:
            if not p.song or p.song in non_song:
                continue
            song_plays += 1
            if p.seconds is None:
                continue
            timed_plays += 1
            names.setdefault(p.song, p.name)
            by_song.setdefault(p.song, []).append(
                (show.date, p.seconds, p.segue or p.track_segue, show.number)
            )

    def pct(xs: list[float], q: float) -> float:
        k = (len(xs) - 1) * q
        lo = int(k)
        hi = min(lo + 1, len(xs) - 1)
        return round(xs[lo] + (xs[hi] - xs[lo]) * (k - lo), 1)

    songs = []
    for song, rows in by_song.items():
        if len(rows) < settings.length_min_song:
            continue
        rows.sort()
        years = []
        for year, group in groupby(rows, key=lambda r: r[0][:4]):
            xs = sorted(r[1] for r in group)
            if len(xs) >= settings.length_min_year:
                years.append([int(year), len(xs), pct(xs, 0.1), pct(xs, 0.5), pct(xs, 0.9)])
        songs.append(
            {
                "name": names[song],
                "points": [[d, round(sec), int(seg), n] for d, sec, seg, n in rows],
                "years": years,
            }
        )
    songs.sort(key=lambda x: (-len(x["points"]), x["name"]))
    per_year: dict[str, list[int]] = {}
    for show in shows:
        tally = per_year.setdefault(show.date[:4], [0, 0])
        for p in show.plays:
            if p.song and p.song not in non_song:
                tally[0] += 1
                tally[1] += p.seconds is not None
    return {
        "songs": songs,
        "coverage": [[int(y), n, t] for y, (n, t) in sorted(per_year.items())],
        "notes": {
            "timed": timed_plays,
            "plays": song_plays,
            "min_song": settings.length_min_song,
            "min_year": settings.length_min_year,
        },
    }


VIEWS: dict[str, Callable[[list[Show], SiteSettings], dict[str, Any]]] = {
    "surprise": surprise_view,
    "repertoire": repertoire_view,
    "transitions": transitions_view,
    "suites": suites_view,
    "slots": slots_view,
    "turnover": turnover_view,
    "affinity": affinity_view,
    "showmap": showmap_view,
    "years": years_view,
    "shows": shows_view,
    "runs": runs_view,
    "settwo": settwo_view,
    "lineup": lineup_view,
    "lengths": lengths_view,
}


def performed(shows: list[Show], skip_sets: tuple[str, ...]) -> list[Show]:
    """Drop the sets that are not the Grateful Dead's show (a set label containing any of
    `skip_sets`, such as a soundcheck or an opening act)."""

    def kept(label: str) -> bool:
        return not any(word in label.lower() for word in skip_sets)

    return [
        replace(
            s,
            plays=tuple(p for p in s.plays if kept(p.set_label)),
            left_out=tuple(dict.fromkeys(p.set_label for p in s.plays if not kept(p.set_label))),
        )
        for s in shows
    ]


def write_view(out_dir: Path, name: str, view: dict[str, Any]) -> Path:
    body = json.dumps(view, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.json"
    path.write_bytes(body)
    return path


EXTRACTS = Path("extracts")


def site_shows(data_dir: Path, settings: SiteSettings, extracts: Path = EXTRACTS) -> list[Show]:
    """The shows with a setlist, which the views are built from."""
    return [show for show in stored_shows(data_dir, settings, extracts) if show.plays]


def stored_shows(data_dir: Path, settings: SiteSettings, extracts: Path = EXTRACTS) -> list[Show]:
    """Every show in the stored exports, without the sets that are not the show; a show with
    no setlist left has no plays."""
    with (
        tempfile.TemporaryDirectory() as scratch,
        closing(connect(Path(scratch) / "site.db")) as conn,
    ):
        import_all(conn, data_dir, configured_song_identity())
        shows = performed(every_show(conn, load_precedence()), settings.skip_sets)
    return unidentified(timed(shows, extracts / "durations.csv"), settings.unidentified_prefix)


def unidentified(shows: list[Show], prefix: str) -> list[Show]:
    """Make each placeholder for an unidentified song an unmatched row (song ""): it keeps its
    place and name in the setlist but counts as no song in any view."""
    return [
        replace(
            s,
            plays=tuple(
                replace(p, song="") if p.name.lower().startswith(prefix) else p for p in s.plays
            ),
        )
        for s in shows
    ]


def _with_time(play: Play, time: tuple[float, bool] | None) -> Play:
    if time is None:
        return play
    return replace(play, seconds=time[0], track_segue=time[1])


def timed(shows: list[Show], path: Path) -> list[Show]:
    """Add each matched duration (ADR-0031) to its play, joined on show, setlist position and
    song id, so a duration stored against a setlist since changed is left out."""
    if not path.exists():
        return shows
    with path.open(newline="", encoding="utf-8") as f:
        found = {
            (r["show_date"], int(r["show_number"]), int(r["position"]), r["song_id"]): (
                float(r["seconds"]),
                r["segue"] == "1",
            )
            for r in csv.DictReader(f)
        }
    return [
        replace(
            s,
            plays=tuple(
                _with_time(p, found.get((s.date, s.number, i, p.song)))
                for i, p in enumerate(s.plays, 1)
            ),
        )
        for s in shows
    ]


def names_with_pages(book: Catalogue, kinds: Sequence[Kind]) -> Names:
    """Every name and show date that has an address on the site, for the check that a page links
    them (ADR-0035)."""
    names = {life.name for life in book.lives.values()}
    names.update(group.name for kind in kinds for group in kind.groups)
    names.update(calendar.day_name)
    names.update(str(year) for year in book.setlists_per_year)
    return Names(frozenset(names), frozenset(s.date for s in book.every))


def links_view(book: Catalogue, by_person: Kind, state_names: Mapping[str, str]) -> dict[str, Any]:
    """The addresses the view pages link names to (docs/js/links.js)."""
    return {
        "songs": {life.name: book.named[song] for song, life in book.lives.items()},
        "people": {group.name: group.address for group in by_person.groups},
        "states": {code: [name, slug(name)] for code, name in sorted(state_names.items())},
    }


def build_site_data(data_dir: Path, out_dir: Path, pages_dir: Path | None = None) -> list[Path]:
    """Write every view's file from the stored exports in `data_dir`, and the resource
    pages into their folders under `pages_dir` when given (ADR-0032)."""
    settings = load_settings()
    every = stored_shows(data_dir, settings)
    shows = [show for show in every if show.plays]
    views = {name: build(shows, settings) for name, build in VIEWS.items()}
    written = [write_view(out_dir, name, view) for name, view in views.items()]
    written.append(write_view(out_dir, "leads", page_leads(views)))
    if pages_dir is not None:
        book = Catalogue.build(every, settings.surprise.non_song)
        by_month, by_season = months(book.every), seasons(book.every)
        state_names = load_states()
        by_state = states(book.every, state_names)
        by_person = people(book.every)
        kinds = [by_month, by_season, by_state]
        named = names_with_pages(book, [*kinds, by_person])
        written.append(write_view(out_dir, "links", links_view(book, by_person, state_names)))
        songs = song_pages(
            shows,
            settings.surprise.non_song,
            settings.length_min_song,
            settings.min_expected_avoided,
            settings.length_min_year,
        )
        written += write_pages(pages_dir / "songs", songs, named)
        runs = find_runs(
            book.every, settings.surprise.non_song, settings.run_max_gap, settings.run_months
        )
        written += write_pages(
            pages_dir / "shows",
            show_pages(book, runs, kinds, by_person.groups, state_names),
            named,
        )
        written += write_pages(
            pages_dir / "months",
            group_pages(book, by_month, [(by_season, None), (by_state, TOP)]),
            named,
        )
        written += write_pages(
            pages_dir / "seasons",
            group_pages(book, by_season, [(by_month, None), (by_state, TOP)]),
            named,
        )
        written += write_pages(
            pages_dir / "states",
            group_pages(book, by_state, [(by_season, None)], [venues], by_shows=True),
            named,
        )
        spells = stints(shows, settings.lineup_max_absence, settings.lineup_min_stint)
        written += write_pages(
            pages_dir / "people",
            people_pages(book, by_person, spells, settings.lineup_still_months),
            named,
        )
    return written
