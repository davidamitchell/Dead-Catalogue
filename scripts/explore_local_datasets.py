"""Read-only spike (W-0042): compare two local third-party datasets with data/ for one year.

Writes nothing to the database. Prints a JSON report.
Usage: python scripts/explore_local_datasets.py [YEAR]
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from src.songs import normalise

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT / "Claude-investigation" / "data"


def rows(name: str) -> list[dict[str, str]]:
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def loose(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def ours(year: str) -> dict[str, Any]:
    events = [e for e in rows("events.csv") if e["show_date"].startswith(year)]
    facts = [f for f in rows("facts.csv") if f["show_date"].startswith(year)]
    perf = [p for p in rows("performances.csv") if p["show_date"].startswith(year)]
    recs = [r for r in rows("recordings.csv") if (r["show_date"] or "").startswith(year)]
    return {"events": events, "facts": facts, "perf": perf, "recs": recs}


def gdshowsdb(year: str) -> dict[str, dict[str, Any]]:
    path = LOCAL / "jefmsmit__gdshowsdb" / "data" / "gdshowsdb" / f"{year}.yaml"
    return {k.replace("/", "-"): v for k, v in yaml.safe_load(path.read_text()).items()}


def deadlyarchive(year: str) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    base = LOCAL / "ednunezg__deadlyarchive-data"
    with (base / "shows.csv").open(newline="", encoding="utf-8") as fh:
        shows = [r for r in csv.DictReader(fh) if r["date"].startswith(year)]
    with (base / "setlists.csv").open(newline="", encoding="utf-8") as fh:
        sets = [r for r in csv.DictReader(fh) if (r["show_date"] or "").startswith(year)]
    return shows, sets


def main() -> None:
    year = sys.argv[1] if len(sys.argv) > 1 else "1977"
    mine = ours(year)
    our_dates = {e["show_date"] for e in mine["events"]}
    our_numbers = Counter(e["show_date"] for e in mine["events"])
    gd = gdshowsdb(year)
    da_shows, da_sets = deadlyarchive(year)
    da_dates = {r["date"] for r in da_shows}

    report: dict[str, Any] = {
        "year": year,
        "ours": {"events": len(mine["events"]), "dates": len(our_dates)},
        "dates_with_several_events_in_ours": sorted(d for d, n in our_numbers.items() if n > 1),
    }

    # Show identity
    report["gdshowsdb"] = {
        "dates": len(gd),
        "key_format": next(iter(gd)),
        "only_in_gdshowsdb": sorted(set(gd) - our_dates),
        "only_in_ours": sorted(our_dates - set(gd)),
        "show_number_in_key": any(len(k) > 10 for k in gd),
    }
    report["deadlyarchive"] = {
        "dates": len(da_dates),
        "rows": len(da_shows),
        "show_number_column": "show_number" in (da_shows[0] if da_shows else {}),
        "only_in_deadlyarchive": sorted(da_dates - our_dates),
        "only_in_ours": sorted(our_dates - da_dates),
    }

    # Venue and location against our two sources
    ours_venue: dict[str, set[str]] = {}
    ours_loc: dict[str, set[str]] = {}
    for f in mine["facts"]:
        if f["field"] == "venue":
            ours_venue.setdefault(f["show_date"], set()).add(loose(f["value"]))
        elif f["field"] == "location":
            ours_loc.setdefault(f["show_date"], set()).add(loose(f["value"]))
    gd_venue_same = gd_loc_same = compared = 0
    for date, show in gd.items():
        if date not in ours_venue:
            continue
        compared += 1
        gd_venue_same += loose(show[":venue"]) in ours_venue[date]
        gd_loc_same += loose(f"{show[':city']}, {show[':state']}") in ours_loc.get(date, set())
    da_venue_same = da_loc_same = da_compared = 0
    for r in da_shows:
        if r["date"] not in ours_venue:
            continue
        da_compared += 1
        da_venue_same += loose(r["venue"]) in ours_venue[r["date"]]
        da_loc_same += loose(f"{r['city']}, {r['state']}") in ours_loc.get(r["date"], set())
    report["venue_agreement"] = {
        "gdshowsdb": {
            "compared": compared,
            "venue_equal": gd_venue_same,
            "location_equal": gd_loc_same,
        },
        "deadlyarchive": {
            "compared": da_compared,
            "venue_equal": da_venue_same,
            "location_equal": da_loc_same,
        },
    }

    # Setlists: song count per date and title match against our song names
    our_songs = {normalise(s["name"]): s["song_id"] for s in rows("songs.csv")} | {
        normalise(a["alias"]): a["song_id"] for a in rows("song_aliases.csv")
    }
    our_count: dict[str, Counter[str]] = {}
    for p in mine["perf"]:
        our_count.setdefault(p["show_date"], Counter())[p["source_id"]] += 1
    gd_titles = [
        (d, s[":name"]) for d, v in gd.items() for st in v.get(":sets") or [] for s in st[":songs"]
    ]
    da_titles = [(r["show_date"], r["title"]) for r in da_sets]
    gd_hit = sum(normalise(t) in our_songs for _, t in gd_titles)
    da_hit = sum(normalise(t) in our_songs for _, t in da_titles)
    same_count: Counter[tuple[str, str, str]] = Counter()
    for label, titles in (("gdshowsdb", gd_titles), ("deadlyarchive", da_titles)):
        per_date = Counter(d for d, _ in titles)
        for date, n in per_date.items():
            for src, m in our_count.get(date, {}).items():
                same_count[(label, src, "equal" if m == n else "different")] += 1
    report["setlists"] = {
        "gdshowsdb_rows": len(gd_titles),
        "gdshowsdb_titles_matching_our_songs": gd_hit,
        "gdshowsdb_unmatched_titles": sorted(
            {t for _, t in gd_titles if normalise(t) not in our_songs}
        )[:25],
        "deadlyarchive_rows": len(da_titles),
        "deadlyarchive_titles_matching_our_songs": da_hit,
        "deadlyarchive_unmatched_titles": sorted(
            {t for _, t in da_titles if normalise(t) not in our_songs}
        )[:25],
        "deadlyarchive_no_song_id": sum(r["song_id"] == "no_match" for r in da_sets),
        "deadlyarchive_set_names": dict(Counter(r["set_name"] for r in da_sets)),
        "song_count_per_show_vs_ours": {"|".join(k): v for k, v in sorted(same_count.items())},
        "gdshowsdb_has_segue_flag": any(
            s.get(":segued")
            for _, v in gd.items()
            for st in v.get(":sets") or []
            for s in st[":songs"]
        ),
    }

    # Recordings: archive identifiers named by deadlyarchive against ours
    ours_ids = {r["recording_id"] for r in mine["recs"]}
    named: set[str] = set()
    for r in da_shows:
        for url in json.loads(r["ia_sources"] or "[]"):
            named.add(url.rsplit("/", 1)[-1])
    report["recordings"] = {
        "ours": len(ours_ids),
        "deadlyarchive_named": len(named),
        "named_and_ours": len(named & ours_ids),
        "named_not_ours": len(named - ours_ids),
        "ours_not_named": len(ours_ids - named),
    }
    print(json.dumps(report, indent=1, default=str))


if __name__ == "__main__":
    main()
