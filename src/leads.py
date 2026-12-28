"""Each page's lead (W-0097, docs/page-register.md): the numbers a reader sees first, above any
control. A lead is data, not sentences: a list of [value, label] pairs per page, read from the
views the site build has already made, so every figure matches the page below it. A third part
lists the names in the pair that have a page, each as [kind, name] in the order they appear;
docs/js/lead.js makes them links (W-0154).
"""

from __future__ import annotations

import math
from collections import Counter
from statistics import median
from typing import Any

Lead = list[list[Any]]


def _n(x: float) -> str:
    return f"{round(x):,}"


def _songs_named(*names: str) -> list[list[str]]:
    return [["song", name] for name in names]


def _home(v: dict[str, Any]) -> Lead:
    shows = v["shows"]["shows"]
    years = sorted({s[0][:4] for s in shows})
    return [
        [_n(len(shows)), "shows with a setlist"],
        [f"{years[0]} to {years[-1]}", "years"],
        [_n(len(v["repertoire"]["songs"])), "songs"],
        [_n(len({(s[2], s[3]) for s in shows})), "venues, as the sources name them"],
    ]


def _songs(v: dict[str, Any]) -> Lead:
    songs = v["repertoire"]["songs"]
    top = max(songs, key=lambda s: (s["shows"], s["name"]))
    gap = max((s for s in songs if s["gap"]), key=lambda s: (s["gap"][0], s["name"]))
    return [
        [_n(len(songs)), "songs"],
        [top["name"], f"most played: {_n(top['shows'])} shows", _songs_named(top["name"])],
        [
            gap["name"],
            f"longest gap: {_n(gap['gap'][0])} shows, back {gap['gap'][2]}",
            [["song", gap["name"]], ["show", gap["gap"][2]]],
        ],
    ]


def _across(v: dict[str, Any]) -> Lead:
    per = {y: len(d["shows"]) for y, d in v["years"]["years"].items()}
    busiest = max(per, key=lambda y: (per[y], y))
    return [
        [_n(sum(per.values())), "shows with a setlist"],
        [busiest, f"busiest year: {per[busiest]} shows", [["year", busiest]]],
        [_n(len(per)), "years"],
    ]


def _runs(v: dict[str, Any]) -> Lead:
    runs = v["runs"]["runs"]
    return [
        [_n(len(runs)), "runs of nights at one venue"],
        [
            _n(sum(len(r["repeated"]) for r in runs)),
            "songs repeated within a run, counted once per run",
        ],
        [_n(sum(r["expected"] for r in runs)), "what chance would give"],
    ]


def _settwo(v: dict[str, Any]) -> Lead:
    decades = v["settwo"]["decades"].values()
    sets = sum(d["sets"] for d in decades)
    drums = sum(d["with_drums"] for d in decades)
    before = [n for d in decades for n in d["before"]]
    after = [n for d in decades for n in d["after"]]
    return [
        [_n(sets), "second sets"],
        [f"{round(100 * drums / sets)}%", "had Drums or Space"],
        [f"{median(before):g} and {median(after):g}", "typical songs before and after them"],
    ]


def _oddities(v: dict[str, Any]) -> Lead:
    """The show the page's list puts first by default: full setlists only, ranked by how much
    odder it was than nearby shows, then by bits above expected."""
    sv = v["surprise"]
    scored = [s for s in sv["shows"] if s["excess"] is not None]
    full = [
        s
        for s in scored
        if s["era"] is not None and len(s["songs"]) >= sv["notes"]["full_setlist_min_songs"]
    ]
    odd = min(full, key=lambda s: (-s["era"], -s["excess"], s["date"], s["n"]))
    day = odd["date"] if odd["n"] == 1 else f"{odd['date']} (show {odd['n']})"
    return [
        [
            day,
            f"oddest full show: {odd['venue']}, odder than {odd['era']:.0f}% of nearby shows",
            [["show", odd["date"], odd["n"]]],
        ],
        [_n(len(scored)), "shows scored"],
    ]


def _repertoire(v: dict[str, Any]) -> Lead:
    songs = v["repertoire"]["songs"]
    top = max(songs, key=lambda s: (s["shows"], s["name"]))
    rare = sum(1 for s in songs if s["shows"] == 1)
    return [
        [_n(len(songs)), "songs"],
        [top["name"], f"most played: {_n(top['shows'])} shows", _songs_named(top["name"])],
        [_n(rare), "songs played at one show only"],
    ]


def _turnover(v: dict[str, Any]) -> Lead:
    songs = v["repertoire"]["songs"]
    end = max(s["last"] for s in songs)[:4]
    debuts = Counter(s["first"][:4] for s in songs)
    lasts = Counter(s["last"][:4] for s in songs if s["last"][:4] != end)
    d = max(debuts, key=lambda y: (debuts[y], y))
    lst = max(lasts, key=lambda y: (lasts[y], y))
    return [
        [d, f"most debuts: {debuts[d]} songs", [["year", d]]],
        [
            lst,
            f"most songs played for the last time (before {end}): {lasts[lst]}",
            [["year", lst]],
        ],
    ]


def _walker(v: dict[str, Any]) -> Lead:
    t = v["transitions"]
    edges = [e for e in t["edges"] if e[0] > 1 and e[1] > 1 and e[0] != e[1]]
    a, b, count, segues, _, expected = max(edges, key=lambda e: (e[2], -e[0], -e[1]))
    return [
        [
            f"{t['songs'][a]} → {t['songs'][b]}",
            f"commonest step: {_n(count)} times",
            _songs_named(t["songs"][a], t["songs"][b]),
        ],
        [f"{count / expected:.1f}×", "chance"],
        [f"{round(100 * segues / count)}%", "segued"],
    ]


def _suites(v: dict[str, Any]) -> Lead:
    s = max(v["suites"]["suites"], key=lambda x: (x["shows"], len(x["songs"])))
    r = max(v["suites"]["returns"], key=lambda x: (x["shows"], x["song"]))
    return [
        [
            " > ".join(s["songs"]),
            f"commonest suite: {_n(s['shows'])} shows",
            _songs_named(*s["songs"]),
        ],
        [r["song"], f"commonest return: {_n(r['shows'])} shows", _songs_named(r["song"])],
    ]


def _affinity(v: dict[str, Any]) -> Lead:
    """The pairs the page lists first by default (segued pairs included), over all years."""
    w = v["affinity"]["windows"]["All years"]
    n, songs, counts, shows = len(w["songs"]), w["songs"], w["counts"], w["shows"]
    pairs = []
    k = 0
    for i in range(n):
        for j in range(i + 1, n):
            obs = w["together"][k]
            k += 1
            exp = counts[i] * counts[j] / shows
            if exp:
                pairs.append(((obs - exp) / math.sqrt(exp), obs, exp, songs[i], songs[j]))
    hi, lo = max(pairs), min(pairs)
    return [
        [
            f"{hi[3]} + {hi[4]}",
            f"most together: {hi[1]} shows, chance {hi[2]:.0f}",
            _songs_named(hi[3], hi[4]),
        ],
        [
            f"{lo[3]} + {lo[4]}",
            f"most apart over all years, eras mixed: {lo[1]} shows, chance {lo[2]:.0f}",
            _songs_named(lo[3], lo[4]),
        ],
    ]


def _slots(v: dict[str, Any]) -> Lead:
    s = v["slots"]
    out = []
    for slot, label in (
        ("show_opener", "show opener"),
        ("set_closer", "set closer"),
        ("encore", "encore"),
    ):
        k = s["slots"].index(slot)
        best = max(s["songs"], key=lambda x: (sum(c[k] for c in x["years"].values()), x["name"]))
        out.append(
            [
                best["name"],
                f"commonest {label}: {_n(sum(c[k] for c in best['years'].values()))} plays",
                _songs_named(best["name"]),
            ]
        )
    return out


def _showmap(v: dict[str, Any]) -> Lead:
    m = v["showmap"]
    longest = max(m["eras"], key=lambda e: (e[2], e[0]))
    return [
        [_n(len(m["shows"])), "shows placed"],
        [_n(len(m["eras"])), "eras found"],
        [
            f"{longest[0]} to {longest[1]}",
            f"longest era: {longest[2]} shows",
            [["year", longest[0]], ["year", longest[1]]],
        ],
    ]


def _lineup(v: dict[str, Any]) -> Lead:
    li = v["lineup"]
    most = max(s[3] for s in li["stints"])
    longest = sorted(s for s in li["stints"] if s[3] == most)
    names = ", ".join(s[0] for s in longest)
    span = f"{min(s[1] for s in longest)[:4]} to {max(s[2] for s in longest)[:4]}"
    each = " each" if len(longest) > 1 else ""
    return [
        [_n(len({s[0] for s in li["stints"]})), "musicians"],
        [_n(len(li["changes"])), "lineup changes"],
        [
            names,
            f"longest stint: {_n(most)} shows{each}, {span}",
            [["person", s[0]] for s in longest],
        ],
    ]


def _lengths(v: dict[str, Any]) -> Lead:
    le = v["lengths"]
    n = le["notes"]
    return [
        [f"{round(100 * n['timed'] / n['plays'])}%", "of plays timed"],
        [_n(len(le["songs"])), f"songs with at least {n['min_song']} timed plays"],
    ]


PAGES = {
    "index": _home,
    "songs": _songs,
    "across": _across,
    "runs": _runs,
    "settwo": _settwo,
    "oddities": _oddities,
    "repertoire": _repertoire,
    "turnover": _turnover,
    "walker": _walker,
    "suites": _suites,
    "affinity": _affinity,
    "slots": _slots,
    "showmap": _showmap,
    "lineup": _lineup,
    "lengths": _lengths,
}


def page_leads(views: dict[str, dict[str, Any]]) -> dict[str, Lead]:
    """Each page's lead from the built views (keyed by view file name)."""
    return {page: build(views) for page, build in PAGES.items()}
