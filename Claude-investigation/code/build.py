"""Canonicalise each lineage, align shows across lineages, flag completeness, build consensus.
Run: python3 -I build.py OUTDIR [variant]
variant: primary | alt_split (Sunshine Daydream & WRS split, '<song> jam' -> song)
"""

import json, os, re, sys, collections, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm
from lineages import LINS, SEGINFO, fam
import canon as C

OUT = sys.argv[1]
VAR = sys.argv[2] if len(sys.argv) > 2 else "primary"
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")))
INC = re.compile(CFG["incomplete_note_regex"], re.I)

shows = {l: json.load(open(os.path.join(OUT, f"shows_{l}.json"))) for l in LINS}
# reference vocabulary from DL raw titles
dl_vocab = set()
for s in shows["DL"]:
    for st in s["sets"]:
        for i in st:
            n = norm(i["t"])
            dl_vocab.add(C.DL_FIX.get(n, n) if n in C.DL_FIX else n)
dl_vocab.discard(None)
dl_vocab |= {"weather report suite", "hey jude"}
for k in [
    "weather report suite prelude",
    "weather report suite part 1",
    "hey jude reprise",
    "sunshine daydream",
    "playing in band reprise",
]:
    dl_vocab.discard(k)
if VAR == "alt_split":
    C.ALIAS.pop("sunshine daydream", None)
    C.DL_FIX.pop("sunshine daydream", None)
    for k in list(C.ALIAS):
        if C.ALIAS[k] == "weather report suite":
            C.ALIAS[k] = "wrs part 1" if ("part" in k) else "wrs prelude"
    dl_vocab |= {"sunshine daydream", "wrs prelude", "wrs part 1"}
canon = C.Canon(dl_vocab)


def mapitem(raw):
    cid, how = canon.map(raw)
    if VAR == "alt_split" and cid is None and how == "song_jam_nonsong":
        base = norm(raw)[:-4].strip()
        c2, h2 = canon.map(base)
        if c2:
            return c2, "alt_jam_to_song"
    return cid, how


def is_drumspace(raw):
    n = norm(raw)
    return bool(re.search(r"\b(drums?|drumz|space|rhythm devils|beam)\b", n))


AO_MODE = [False]


def canon_sets(sets):
    """sets: list of list of {t, seg}. Returns list of sets, each list of (cid or None, label, seg_after)."""
    out = []
    for st in sets:
        items = []
        for it in st:
            parts, trailing = C.split_raw(it["t"])
            for k, p in enumerate(parts):
                cid, how = mapitem(p)
                if AO_MODE[0] and cid and cid not in OTHER_VOCAB:
                    AO_DROPPED[cid] += 1
                    cid = None
                lab = "DS" if (cid is None and is_drumspace(p)) else ("NS" if cid is None else "S")
                seg = True if k < len(parts) - 1 else (it["seg"] if it["seg"] is not None else None)
                items.append([cid, lab, seg])
        out.append(items)
    return out


def chains(items):
    """items flat ordered list [cid,lab,seg]; returns set of frozenset pairs segue-linked (full chain) and adjacent-only."""
    full, adj = set(), set()
    run = []
    for k, (cid, lab, seg) in enumerate(items):
        run.append(cid)
        if not seg:
            songs = [c for c in run if c]
            for a in range(len(songs)):
                for b in range(a + 1, len(songs)):
                    if songs[a] != songs[b]:
                        full.add(frozenset((songs[a], songs[b])))
            run = []
    if run:
        songs = [c for c in run if c]
        for a in range(len(songs)):
            for b in range(a + 1, len(songs)):
                if songs[a] != songs[b]:
                    full.add(frozenset((songs[a], songs[b])))
    for k in range(len(items) - 1):
        if items[k][2] and items[k][0] and items[k + 1][0] and items[k][0] != items[k + 1][0]:
            adj.add(frozenset((items[k][0], items[k + 1][0])))
    return full, adj


# C2: titles from AO count as songs only if the canonical id occurs in at least one other lineage
OTHER_VOCAB = set()
for _l in [x for x in LINS if x != "AO"]:
    for _s in shows[_l]:
        for _st in _s["sets"]:
            for _i in _st:
                for _p in C.split_raw(_i["t"])[0]:
                    _c, _h = mapitem(_p)
                    if _c:
                        OTHER_VOCAB.add(_c)
AO_DROPPED = collections.Counter()

recs = collections.defaultdict(dict)  # (date) -> lin -> list of show records
placeholder_re = re.compile(r"^\d+ songs$")
for lin in LINS:
    for s in shows[lin]:
        if lin == "AO":
            per = []
            AO_MODE[0] = True
            for rid, tr in sorted(s["recs"].items()):
                cs = canon_sets([tr])
                per.append(cs[0])
            AO_MODE[0] = False
            songs = set(c for r in per for c, l, _ in r if c)
            ds = set()
            full = set()
            adj = set()
            total = collections.Counter()
            for r in per:
                f, a = chains(r)
                full |= f
                adj |= a
            best = max(per, key=lambda r: len(set(c for c, l, _ in r if c)), default=[])
            for c, l, _ in best:
                if c:
                    total[c] += 1
            nonsong_ds = any(l == "DS" for r in per for c, l, _ in r)
            rec = dict(
                lin=lin,
                date=s["date"],
                venue=s["venue"],
                city="",
                slot=0,
                songs=sorted(songs),
                full=sorted(sorted(p) for p in full),
                adj=sorted(sorted(p) for p in adj),
                ds=nonsong_ds,
                perf=dict(total),
                sets=[[[c, l, sg] for c, l, sg in best]],
                notes="",
                placeholder=False,
                nrec=len(per),
                seginfo=True,
            )
        else:
            cs = canon_sets(s["sets"])
            flat = [x for st in cs for x in st]
            full, adj = set(), set()
            if lin in SEGINFO:
                for st in cs:  # segue chains do not cross set boundaries
                    f, a = chains(st)
                    full |= f
                    adj |= a
            perf = collections.Counter(c for c, l, _ in flat if c)
            ph = any(placeholder_re.match(norm(i["t"])) for st in s["sets"] for i in st)
            rec = dict(
                lin=lin,
                date=s["date"],
                venue=s["venue"],
                city=s["city"],
                slot=s["slot"],
                songs=sorted(perf),
                full=sorted(sorted(p) for p in full),
                adj=sorted(sorted(p) for p in adj),
                ds=any(l == "DS" for _, l, _ in flat),
                perf=dict(perf),
                sets=cs,
                notes=s.get("notes", ""),
                placeholder=ph,
                seginfo=lin in SEGINFO,
                user=s.get("user"),
            )
        recs[rec["date"]].setdefault(lin, []).append(rec)

# ---- within-lineage duplicate resolution (SN user duplicates) & multi-show dates ----
dup_log = []


def vsim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


aligned = []  # list of dict date, slot, lin->rec
align_log = []
for date in sorted(recs):
    byl = recs[date]
    # SN: collapse duplicates of the same show; prefer non-empty 'system' record, else longest
    if "SN" in byl and len(byl["SN"]) > 1:
        groups = []
        for r in byl["SN"]:
            for g in groups:
                if vsim(g[0]["venue"], r["venue"]) > 0.6 or not r["venue"] or not g[0]["venue"]:
                    g.append(r)
                    break
            else:
                groups.append([r])
        new = []
        for g in groups:
            g2 = sorted(
                g,
                key=lambda r: (
                    len(r["songs"]) > 0,
                    (r.get("user") or "").lower() == "system",
                    len(r["songs"]),
                ),
                reverse=True,
            )
            if len(g) > 1:
                dif = len(set(tuple(x["songs"]) for x in g if x["songs"])) > 1
                dup_log.append(
                    dict(date=date, n=len(g), kept=g2[0].get("user"), setlists_disagree=dif)
                )
                g2[0]["sn_dup_disagree"] = dif
            new.append(g2[0])
        byl["SN"] = new
    nmax = max(len(v) for v in byl.values())
    if nmax == 1:
        aligned.append(dict(date=date, multi=False, recs={l: v[0] for l, v in byl.items()}))
    else:
        # multi-show date: anchor on DL slots if present, else lineage with most records; match by venue similarity
        anchor = (
            "DL" if "DL" in byl and len(byl["DL"]) == nmax else max(byl, key=lambda l: len(byl[l]))
        )
        for k, a in enumerate(byl[anchor]):
            m = {anchor: a}
            for l, v in byl.items():
                if l == anchor:
                    continue
                if len(v) == 1 and nmax > 1:
                    # single record vs multiple anchors: assign to the anchor with best venue match only
                    sims = [vsim(x["venue"], v[0]["venue"]) for x in byl[anchor]]
                    if sims.index(max(sims)) == k:
                        m[l] = v[0]
                else:
                    sims = [vsim(a["venue"], x["venue"]) for x in v]
                    if sims and max(sims) > 0.5:
                        m[l] = v[sims.index(max(sims))]
            aligned.append(dict(date=date, multi=True, recs=m))
        align_log.append(dict(date=date, counts={l: len(v) for l, v in byl.items()}))

# ---- venue mismatch log for single-show dates ----
venue_mismatch = []
for a in aligned:
    vs = {l: r["venue"] for l, r in a["recs"].items() if r["venue"]}
    ls = list(vs)
    for i in range(len(ls)):
        for j in range(i + 1, len(ls)):
            if vsim(vs[ls[i]], vs[ls[j]]) < 0.5:
                venue_mismatch.append(
                    dict(date=a["date"], a=ls[i], b=ls[j], va=vs[ls[i]], vb=vs[ls[j]])
                )

# ---- completeness & consensus ----
TIER = CFG["tiers"]
RANK = {"A": 0, "B": 1, "C": 2}
final = []
for a in aligned:
    R = a["recs"]
    if not ("1965-01-01" <= a["date"] <= "1995-07-09"):
        continue
    ne = {l: r for l, r in R.items() if r["songs"]}
    notes = " ".join(r["notes"] or "" for r in R.values())
    inc_note = bool(INC.search(notes))
    ph = any(r["placeholder"] for r in R.values())
    uncertain = bool(re.search(r"\?|uncertain|circa|approx", notes, re.I))
    if not ne:
        flag, cons = "SETLIST_UNKNOWN", None
    else:
        top = min(RANK[TIER[l]] for l in ne)
        tops = [l for l in ne if RANK[TIER[l]] == top]
        topsets = set(tuple(ne[l]["songs"]) for l in tops)
        if len(topsets) > 1:
            flag, cons = "PARTIAL", tops[0]
            reason = "same_tier_disagree"
        else:
            cons = tops[0]
            agree = [l for l in ne if l not in tops and tuple(ne[l]["songs"]) in topsets]
            agree += tops[1:]
            agree = [
                l for l in agree if fam(l) != fam(cons)
            ]  # copies of the consensus source do not confirm it
            if (
                agree
                and not inc_note
                and not ph
                and not a["multi"]
                and not ne[cons].get("sn_dup_disagree")
            ):
                flag = "COMPLETE"
            else:
                flag = "PARTIAL"
    strict = (
        len(ne) >= 2
        and len(set(tuple(r["songs"]) for r in ne.values())) == 1
        and not inc_note
        and not ph
        and not a["multi"]
    )
    rec = dict(
        date=a["date"],
        year=int(a["date"][:4]),
        flag=flag,
        strict=strict,
        cons=cons,
        multi=a["multi"],
        lineages=sorted(R),
        nonempty=sorted(ne),
        inc_note=inc_note,
        placeholder=ph,
        uncertain=uncertain,
        venue=next((r["venue"] for r in R.values() if r["venue"]), ""),
    )
    if cons:
        cr = ne[cons]
        rec["songs"] = cr["songs"]
        rec["perf"] = cr["perf"]
        rec["ds"] = any(r["ds"] for r in ne.values())
        full = set(tuple(p) for l, r in ne.items() if r["seginfo"] for p in r["full"])
        adj = set(tuple(p) for l, r in ne.items() if r["seginfo"] for p in r["adj"])
        rec["full"] = sorted(full)
        rec["adj"] = sorted(adj)
        rec["full_by_lin"] = {l: r["full"] for l, r in ne.items() if r["seginfo"]}
        # set structure from DL when it has songs, else consensus lineage
        sl = "DL" if "DL" in ne else cons
        rec["sets"] = ne[sl]["sets"]
        rec["sets_src"] = sl
    rec["by_lin"] = {
        l: dict(
            songs=r["songs"],
            perf=r["perf"],
            ds=r["ds"],
            full=r["full"],
            adj=r["adj"],
            sets=r["sets"],
            seginfo=r["seginfo"],
        )
        for l, r in ne.items()
    }
    final.append(rec)

json.dump(final, open(os.path.join(OUT, f"consensus_{VAR}.json"), "w"))
if VAR == "primary":
    json.dump(
        dict(dup_log=dup_log, align_log=align_log, venue_mismatch=venue_mismatch),
        open(os.path.join(OUT, "align_logs.json"), "w"),
        indent=0,
    )
    with open(os.path.join(OUT, "canonical_mapping.tsv"), "w") as f:
        f.write("raw_title\tnormalized\tcanonical_id\tmethod\n")
        for raw, (n, cid, how) in sorted(canon.log.items(), key=lambda x: (x[1][2], x[0])):
            f.write(f"{raw}\t{n}\t{cid or '<NON-SONG>'}\t{how}\n")
    json.dump(AO_DROPPED.most_common(), open(os.path.join(OUT, "ao_only_titles_dropped.json"), "w"))
c = collections.Counter(
    (r["year"] // 10 * 10 if r["year"] < 1990 else 1990, r["flag"]) for r in final
)
print(VAR, sorted(c.items()))
print(
    "multi-show dates",
    len(align_log),
    "SN dup groups",
    len(dup_log),
    "venue mismatches",
    len(venue_mismatch),
)
