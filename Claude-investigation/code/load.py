"""Load each lineage independently into a common show table.
Output: out/shows_<LIN>.json : list of {lin, date, venue, city, slot, sets:[[{t:raw_title, seg:bool_segue_into_next}]], notes}
Run: python3 -I load.py RAWDIR OUTDIR
"""

import json, os, re, sys, html, yaml, sqlite3, collections, subprocess

RAW, OUT = sys.argv[1], sys.argv[2]


def w(lin, shows):
    json.dump(shows, open(os.path.join(OUT, f"shows_{lin}.json"), "w"), indent=0)
    print(lin, len(shows), "shows", sum(1 for s in shows if any(s["sets"])), "nonempty")


# ---- DL: gdshowsdb (Deadlists-derived) ----
def load_dl():
    base = os.path.join(RAW, "jefmsmit_gdshowsdb/data/gdshowsdb")
    shows = []
    for y in range(1965, 1996):
        d = yaml.safe_load(open(os.path.join(base, f"{y}.yaml")))
        for k, v in d.items():
            parts = str(k).split("/")
            date = "-".join(parts[:3])
            slot = int(parts[3]) if len(parts) > 3 else 0
            sets = []
            for st in v.get(":sets") or []:
                sets.append(
                    [
                        {"t": s[":name"], "seg": bool(s.get(":segued"))}
                        for s in (st.get(":songs") or [])
                    ]
                )
            shows.append(
                dict(
                    lin="DL",
                    date=date,
                    venue=v.get(":venue") or "",
                    city=v.get(":city") or "",
                    slot=slot,
                    sets=sets,
                    notes="",
                )
            )
    w("DL", shows)


# ---- CMU: Leone/Stratton archive via gdScraper (no segue info retained) ----
def load_cmu():
    m = json.load(open(os.path.join(RAW, "WalrusQuant_gdScraper/grateful_dead_setlists.json")))
    shows = []
    for x in m:
        if not x["date"]:
            continue
        sets = [
            [{"t": t, "seg": bool(re.search(r"(-+>|>)\s*$", t))} for t in x["sets"].get(k, [])]
            for k in ("set1", "set2", "encore")
        ]
        sets = [s for s in sets if s]
        shows.append(
            dict(
                lin="CMU",
                date=x["date"],
                venue=x["venue"] or "",
                city=x["city"] or "",
                slot=0,
                sets=sets,
                notes=" | ".join(x["notes"]),
            )
        )
    w("CMU", shows)


# ---- SN: setlists.net-style user DB (jgrosch510) ----
def split_set(s):
    s = html.unescape(s).replace("\r", "")
    s = re.sub(r"\\\s*\n\s*(?=[a-z])", "", s)  # 'Dru\\\nms' -> 'Drums'
    s = re.sub(r"\s*\\\s*\n\s*", " ", s)  # 'Eyes Of\\\nThe World' -> 'Eyes Of The World'
    out = []
    for chunk in re.split(r"\n\s*\n|\n(?=E:)", s):
        chunk = chunk.strip()
        if not chunk:
            continue
        chunk = re.sub(r"^(E|Encore)\s*:\s*", "", chunk)
        items = []
        for c in re.split(r",|\n", chunk):
            segs = [p.strip() for p in re.split(r"\s*-?>\s*", c)]
            for i, p in enumerate(segs):
                if p:
                    items.append({"t": p, "seg": i < len(segs) - 1})
        out.append(items)
    return out


def load_sn():
    d = json.load(open(os.path.join(RAW, "jgrosch510_GDeadSetLists/Data/setlists.json")))
    shows = []
    for x in d:
        mm, dd, yy = x["show_date"].split("/")
        if "?" in x["show_date"]:
            continue
        date = f"19{yy}-{mm}-{dd}"
        sets = []
        for k in ("set_1", "set_2", "set_3"):
            if x[k].strip():
                sets += split_set(x[k])
        shows.append(
            dict(
                lin="SN",
                date=date,
                venue=x["venue"] or "",
                city=x["city"] or "",
                slot=0,
                sets=sets,
                notes=x.get("comment") or "",
                user=x["show_user_id"],
                key=x["rec_id"],
            )
        )
    w("SN", shows)


# ---- AO: archive.org recording tracklists (agtilden) ----
def load_ao():
    db = os.path.join(OUT, "ao.db")
    if not os.path.exists(db):
        con = sqlite3.connect(db)
        con.executescript(open(os.path.join(RAW, "agtilden_grateful-dead-db/schema.sql")).read())
        con.executescript(open(os.path.join(RAW, "agtilden_grateful-dead-db/seed.sql")).read())
        con.commit()
        con.close()
    con = sqlite3.connect(db)
    venues = dict(con.execute("select id,title from venue"))
    conc = {
        cid: (date, venues.get(vid, ""))
        for cid, date, vid in con.execute("select id,date,venue_id from concert")
    }
    recs = collections.defaultdict(list)
    for rid, cid in con.execute("select id,concert_id from recording"):
        recs[cid].append(rid)
    tracks = collections.defaultdict(list)
    for rid, tn, tr, title in con.execute(
        "select recording_id,tracknumber,is_transition,title from setlist order by recording_id,tracknumber"
    ):
        title = (title or "").replace("\\/", "/").replace("\\>", ">")
        title = re.sub(r"\s*//\s*(?=[a-z])", "", title)  # 'Dru//ms' tape-flip marker inside a word
        title = re.sub(r"\s*//\s*", " ", title)  # 'Eyes Of//The World'
        tracks[rid].append(
            {"t": title, "seg": bool(tr) or bool(re.search(r"(->|>)\s*$", title or ""))}
        )
    shows = []
    for cid, (date, venue) in conc.items():
        # each recording kept separately; merged at analysis time (3.3: multiple recordings = one show)
        shows.append(
            dict(
                lin="AO",
                date=date,
                venue=venue,
                city="",
                slot=0,
                sets=[],
                recs={r: tracks.get(r, []) for r in recs.get(cid, [])},
                notes="",
                key=cid,
            )
        )
    w("AO", shows)


for f in (load_dl, load_cmu, load_sn, load_ao):
    f()
