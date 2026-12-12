"""Compare the pinned datasets with each other, source against source (read-only).

Piece B of the discovery (W-0040, W-0043). Each dataset is read as delivered into a
list of rows (date, the source's own show key, venue, ordered song titles). Nothing is
compared with our canonical data. It reports, per source: dates, range, the repeated
setlist check, and how the source numbers several shows on one date; then the dates
that only one source has.

Run: python -m scripts.compare_sources > build/source_comparison.md
"""

from __future__ import annotations

import collections
import csv
import json
import re
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent / "Claude-investigation" / "data"
csv.field_size_limit(sys.maxsize)
FIRST, LAST = "1965-01-01", "1995-12-31"


@dataclass
class Row:
    date: str
    key: str = ""
    venue: str = ""
    songs: tuple[str, ...] | None = None


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", t.lower())


def iso(s: str) -> str:
    s = s.strip()
    for fmt in (
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%d-%m-%Y",
        "%m/%d/%y",
        "%m/%d/%Y",
        "%B %d, %Y",
    ):
        try:
            d = datetime.strptime(s, fmt)
        except ValueError:
            continue
        if fmt == "%m/%d/%y" and d.year > 2030:
            d = d.replace(year=d.year - 100)
        return d.strftime("%Y-%m-%d")
    return ""


def jload(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8", errors="replace"))


def db(rel: str) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{ROOT / rel}?mode=ro", uri=True)


def rows_of(rel: str) -> list[dict[str, str]]:
    with (ROOT / rel).open(newline="", encoding="utf-8", errors="replace") as f:
        return list(csv.DictReader(f))


def seq(pairs) -> dict[str, tuple[str, ...]]:
    """Group (group_key, order, title) into ordered title tuples."""
    g: dict[str, list] = collections.defaultdict(list)
    for k, o, t in pairs:
        g[k].append((o, t))
    return {k: tuple(t for _, t in sorted(v, key=lambda x: x[0])) for k, v in g.items()}


def num(x) -> float:
    try:
        return float(re.sub(r"[^0-9.]", "", str(x)) or 0)
    except ValueError:
        return 0.0


def gdshowsdb() -> list[Row]:
    out = []
    for p in sorted((ROOT / "jefmsmit__gdshowsdb/data/gdshowsdb").glob("19*.yaml")):
        for key, v in (yaml.safe_load(p.read_text()) or {}).items():
            songs = tuple(s[":name"] for st in v.get(":sets", []) for s in st.get(":songs", []))
            out.append(
                Row(
                    iso(key[:10].replace("/", "-")),
                    key,
                    v.get(":venue", ""),
                    songs or None,
                )
            )
    return out


def deadlyarchive() -> list[Row]:
    base = "ednunezg__deadlyarchive-data/"
    sl = collections.defaultdict(list)
    for i, r in enumerate(rows_of(base + "setlists.csv")):
        sl[r["show_date"]].append((i, r["title"]))
    return [
        Row(r["date"][:10], r["date"], r["venue"], tuple(t for _, t in sl[r["date"]]) or None)
        for r in rows_of(base + "shows.csv")
    ]


def walrus() -> list[Row]:
    return [
        Row(
            r["date"],
            "",
            r["venue"],
            tuple(s for k in ("set1", "set2", "encore") for s in r["sets"].get(k, [])) or None,
        )
        for r in jload("WalrusQuant__gdScraper/grateful_dead_setlists.json")
    ]


def jgrosch() -> list[Row]:
    return [
        Row(iso(r["show_date"]), r.get("show_key", ""), r["venue"])
        for r in jload("jgrosch510__GDeadSetLists/Data/setlists.json")
        if r["band"] == "Grateful Dead"
    ]


def gdql() -> list[Row]:
    return [
        Row(
            r["date"],
            "",
            r["venue"]["name"],
            tuple(s["name"] for st in r["sets"] for s in st["songs"]) or None,
        )
        for r in jload("gdql__gdql/shows_with_lengths.json")
    ]


def deadrank() -> list[Row]:
    sl = seq(
        ((r["showno"], r["date"]), (num(r["setno"]), num(r["trackno"])), r["song"])
        for r in rows_of("jzimmerman135__deadrank/data/shows.csv")
    )
    return [Row(iso(d), n, "", t) for (n, d), t in sl.items()]


def maximinus_db() -> list[Row]:
    out = []
    for dec in ("60s", "70s", "80s", "90s"):
        d = jload(f"maximinus__ArchiveDownload/data/db_parsed/grateful_dead_{dec}.json")
        for key, v in d.items():
            songs = tuple(
                s for st in v.get(":sets", []) for s in st[":songs"] if isinstance(s, str)
            )
            out.append(Row(iso(key[:10].replace("/", "-")), key, v[":venue"], songs or None))
    return out


def maximinus_archive() -> list[Row]:
    out = []
    for dec in ("60s", "70s", "80s", "90s"):
        for r in jload(f"maximinus__ArchiveDownload/data/archive_parsed/grateful_dead_{dec}.json"):
            d = f"{r['year']:04d}-{r['month']:02d}-{r['day']:02d}"
            out.append(Row(d, "", r["venue"], tuple(s["song"] for s in r["songs"]) or None))
    return out


def maximinus_gd() -> list[Row]:
    c = db("maximinus__GratefulDeadDatabase/GDD/database/gd.db")
    return [Row(d, str(i), "") for d, i in c.execute("select date, [index] from shows")]


def lunardrift() -> list[Row]:
    out = []
    for rows in jload("LunarDrift__gddb/data/data.json").values():
        for r in rows:
            sl = r.get("setlist") or {}
            songs = tuple(s for v in sl.values() for s in v) if isinstance(sl, dict) else ()
            out.append(Row(r["date"], str(r.get("show_id", "")), r["venue"], songs or None))
    return out


def deadbot() -> list[Row]:
    base = "markdavenport328__deadbot/data/canonical/"
    songs = {r["song_id"]: r["title"] for r in rows_of(base + "songs.csv")}
    sl = seq(
        (
            r["show_id"],
            (num(r["set_number"]), num(r["position_in_set"])),
            songs.get(r["song_id"], r["song_id"]),
        )
        for r in rows_of(base + "performances.csv")
    )
    return [
        Row(r["show_date"], r["show_id"], "", sl.get(r["show_id"]))
        for r in rows_of(base + "shows.csv")
    ]


def touring_map() -> list[Row]:
    base = "grateful-dead-touring-map__grateful-dead-touring-map/data/"
    sl = seq(
        (r["show_id"], (num(r["position"]),), r["song"] or r["raw_name"])
        for r in rows_of(base + "setlist-entries.csv")
    )
    return [
        Row(r["date"], f"{r['show_id']}|seq={r['show_seq']}", r["venue"], sl.get(r["show_id"]))
        for r in rows_of(base + "shows-clean.csv")
    ]


def jerrybase_db() -> list[Row]:
    c = db("jvmjr__GratefulDeadAutoTagger/JerryBase.db")
    q = """select e.event_key, e.year, e.month, e.day, e.early_late, e.public, e.canceled,
           e.type_code, e.id from events e join acts a on a.id = e.act_id
           where a.gd = 1 and e.type_code = 'show' and e.public = 1 and e.canceled = 0"""
    songs: dict[int, list] = collections.defaultdict(list)
    for eid, song_id, o in c.execute(
        """select s.event_id, g.song_id, s.seq_no * 1000 + g.seq_no from event_songs g
           join event_sets s on s.id = g.event_set_id"""
    ):
        songs[eid].append((o, f"song{song_id}"))
    out = []
    for key, y, m, d, el, pub, can, tc, eid in c.execute(q):
        out.append(
            Row(
                f"{y:04d}-{m:02d}-{d:02d}",
                f"{key}|{el or ''}|{tc}|public={pub}|canceled={can}",
                "",
                tuple(t for _, t in sorted(songs.get(eid, []))) or None,
            )
        )
    return out


def conair() -> list[Row]:
    c = db("Conair94__Grateful-Dead-Setlist-Dynamics/data/raw/grateful_dead.db")
    sl = seq(
        (sid, (num(st), num(sq)), t)
        for sid, st, sq, t in c.execute(
            "select show_id, set_id, song_sequence, title from show_songs"
        )
    )
    return [
        Row(d[:10], sid, v, sl.get(sid))
        for sid, d, v in c.execute("select show_id, show_date, venue_name from shows")
    ]


def noah() -> list[Row]:
    c = db("noahgorstein__truckin-through-time/database.db")
    sl = seq(
        (cid, num(o), t)
        for cid, o, t in c.execute(
            """select s.concert_id, ss."order", g.title from setlistsong ss
               join setlist s on s.id = ss.setlist_id join song g on g.id = ss.song_id"""
        )
    )
    return [
        Row(d[:10], str(i), "", sl.get(i)) for i, d in c.execute("select id, date from concert")
    ]


def mclain() -> list[Row]:
    c = db("mclainwilkinson__Grateful-Dead-Datamining/setlists.sqlite")
    return [Row(iso(d), "", v) for d, v in c.execute("select date, venue from GD_SHOWS")]


def adart() -> list[Row]:
    return [
        Row(r["date"], r["id"], r["venue"])
        for r in jload("adart1002__grateful-dead/data-pipeline/output/shows.json")
    ]


def wyvern() -> list[Row]:
    return [
        Row(k[:10], k, v["venue"])
        for k, v in jload("wyvernkalyx__DeadEditor/DeadEditor/Data/shows.json").items()
    ]


def kedar() -> list[Row]:
    return [
        Row(iso(x["date"]), "", x["venue"])
        for grp in jload("kedardes__grateful-web-base/data/deadTour.json")["deadTour"]
        for x in grp
    ]


def mjrouser() -> list[Row]:
    sl = seq(
        ((r["date"], r["event_id"]), (num(r["song_n"]),), r["song"])
        for r in rows_of("mjrouser__deadbox/timemachine/metadata/set_breaks.csv")
        if r["artist"] == "GratefulDead"
    )
    return [Row(d, e, "", t) for (d, e), t in sl.items()]


def lukegalt() -> list[Row]:
    base = "luke-galt__grateful-dead-exploratory-analysis/data/jerrybase_setlists_precleaned.csv"
    sl = seq(
        ((r["date"], r["venue"]), (num(r["set_label"]), num(r["position_in_set"])), r["song"])
        for r in rows_of(base)
    )
    return [Row(iso(d[:10]), "", v, t) for (d, v), t in sl.items()]


def joseph() -> list[Row]:
    return [
        Row(iso(r["Date"]), "", "", tuple(s.strip() for s in r["Setlist"].split(",")) or None)
        for r in rows_of("joseph-dixon__Grateful-Dead-Setlist-Classifier/cleaned_dead_setlists.csv")
    ]


LOADERS = {
    "gdshowsdb": gdshowsdb,
    "deadlyarchive-data": deadlyarchive,
    "gdScraper (CMU)": walrus,
    "GDeadSetLists": jgrosch,
    "gdql": gdql,
    "deadrank (setlist.fm)": deadrank,
    "ArchiveDownload db_parsed": maximinus_db,
    "ArchiveDownload archive_parsed": maximinus_archive,
    "GratefulDeadDatabase gd.db": maximinus_gd,
    "gddb (LunarDrift)": lunardrift,
    "deadbot": deadbot,
    "touring-map": touring_map,
    "JerryBase.db": jerrybase_db,
    "Setlist-Dynamics": conair,
    "truckin-through-time": noah,
    "Datamining": mclain,
    "adart1002": adart,
    "DeadEditor": wyvern,
    "grateful-web-base": kedar,
    "deadbox": mjrouser,
    "exploratory-analysis (JerryBase csv)": lukegalt,
    "Setlist-Classifier": joseph,
}


def main() -> None:
    data: dict[str, list[Row]] = {}
    errors: dict[str, str] = {}
    for name, fn in LOADERS.items():
        try:
            rows = [r for r in fn() if FIRST <= r.date <= LAST]
            data[name] = rows
        except Exception as e:  # noqa: BLE001 - report the failure and go on
            errors[name] = f"{type(e).__name__}: {e}"

    print("# Source against source, 1965-1995\n")
    print("## Per source\n")
    print("| source | rows | distinct dates | first | last | dates with 2+ rows | with setlist |")
    print("|---|---|---|---|---|---|---|")
    dates: dict[str, set[str]] = {}
    for n, rows in data.items():
        ds = collections.Counter(r.date for r in rows)
        dates[n] = set(ds)
        multi = sum(1 for v in ds.values() if v > 1)
        withsl = sum(1 for r in rows if r.songs and len(r.songs) >= 4)
        print(
            f"| {n} | {len(rows)} | {len(ds)} | {min(ds, default='')} | {max(ds, default='')} | {multi} | {withsl} |"
        )
    for n, e in errors.items():
        print(f"\nFAILED {n}: {e}")

    print("\n## Same ordered setlist on two different dates, within one source\n")
    for n, rows in data.items():
        by: dict[tuple, set[str]] = collections.defaultdict(set)
        for r in rows:
            if r.songs and len(r.songs) >= 4:
                by[tuple(norm(s) for s in r.songs)].add(r.date)
        rep = sorted(sorted(v) for v in by.values() if len(v) > 1)
        print(f"- {n}: {len(rep)} repeated; {rep[:6]}")

    print("\n## How each source marks several shows on one date (examples)\n")
    for n, rows in data.items():
        ds = collections.defaultdict(list)
        for r in rows:
            ds[r.date].append(r.key)
        ex = [(d, k) for d, k in sorted(ds.items()) if len(k) > 1][:2]
        print(f"- {n}: {ex}")

    print("\n## Dates held by only one source, by source\n")
    for n in data:
        others = set().union(*(v for m, v in dates.items() if m != n))
        only = sorted(dates[n] - others)
        print(f"- {n}: {len(only)} only here; first {only[:8]}")

    print("\n## Number of sources holding each date\n")
    cnt = collections.Counter(d for v in dates.values() for d in v)
    hist = collections.Counter(cnt.values())
    for k in sorted(hist):
        print(f"- held by {k} sources: {hist[k]} dates")

    print("\n## Dates where sources disagree on how many shows there were\n")
    per: dict[str, dict[str, int]] = collections.defaultdict(dict)
    for n, rows in data.items():
        if n == "ArchiveDownload archive_parsed":  # one row per recording, not per show
            continue
        for d, c in collections.Counter(r.date for r in rows).items():
            per[d][n] = c
    disagree = {
        d: v for d, v in per.items() if any(c > 1 for c in v.values()) and len(set(v.values())) > 1
    }
    print(
        f"{len(disagree)} dates have 2+ shows in at least one source and a different count in another.\n"
    )
    for d in sorted(disagree)[:12]:
        by = collections.defaultdict(list)
        for n, c in disagree[d].items():
            by[c].append(n)
        print(
            f"- {d}: " + "; ".join(f"{c} show(s): {len(v)} sources" for c, v in sorted(by.items()))
        )


if __name__ == "__main__":
    main()
