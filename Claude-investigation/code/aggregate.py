"""7.3 aggregate check vs gdql (Relisten-derived; NOT independent of AO lineage). python3 -I aggregate.py RAW OUT"""

import json, sys, os, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm
import canon as C

RAW, OUT = sys.argv[1], sys.argv[2]
vocab = set(
    l.split("\t")[2]
    for l in open(os.path.join(OUT, "canonical_mapping.tsv")).read().splitlines()[1:]
    if l.split("\t")[3] in ("exact",)
)
vocab |= {"weather report suite", "hey jude"}
cn = C.Canon(vocab)
G = json.load(open(os.path.join(RAW, "gdql_gdql/shows_with_lengths.json")))
F = json.load(open(os.path.join(OUT, "consensus_primary.json")))
DEC = {"1960s": (1965, 1969), "1970s": (1970, 1979), "1980s": (1980, 1989), "1990s": (1990, 1995)}
dec = lambda y: next((k for k, (a, b) in DEC.items() if a <= y <= b), None)
g = collections.defaultdict(collections.Counter)
gs = collections.Counter()
for s in G:
    d = dec(int(s["date"][:4]))
    if not d:
        continue
    gs[d] += 1
    songs = set()
    for st in s["sets"]:
        for it in st["songs"]:
            for p in C.split_raw(it["name"])[0]:
                c, h = cn.map(p)
                if c:
                    songs.add(c)
    g[d].update(songs)
c = collections.defaultdict(collections.Counter)
cs = collections.Counter()
for r in F:
    if r["flag"] == "SETLIST_UNKNOWN":
        continue
    d = dec(r["year"])
    cs[d] += 1
    c[d].update(set(r["songs"]))
res = {}
for d in DEC:
    top = [s for s, _ in c[d].most_common(15)]
    res[d] = dict(
        gdql_shows=gs[d],
        consensus_shows_with_setlist=cs[d],
        rows=[(s, c[d][s], g[d][s], g[d][s] - c[d][s]) for s in top],
        gdql_top5=g[d].most_common(5),
    )
json.dump(res, open(os.path.join(OUT, "aggregate_check.json"), "w"), indent=1)
for d, v in res.items():
    print(d, v["gdql_shows"], v["consensus_shows_with_setlist"], v["rows"][:6], v["gdql_top5"])
