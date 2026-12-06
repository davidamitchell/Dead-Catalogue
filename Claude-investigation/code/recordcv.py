"""7.1 record-level cross validation + exclusive-agreement copying test. python3 -I recordcv.py OUTDIR"""

import json, sys, os, collections, itertools

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lineages import LINS, SEGINFO

OUT = sys.argv[1]
F = json.load(open(os.path.join(OUT, "consensus_primary.json")))
DEC = {"1960s": (1965, 1969), "1970s": (1970, 1979), "1980s": (1980, 1989), "1990s": (1990, 1995)}
dec = lambda y: next(k for k, (a, b) in DEC.items() if a <= y <= b)
L = LINS
rows = []
for d in DEC:
    S = [r for r in F if dec(r["year"]) == d]
    for a, b in itertools.combinations(L, 2):
        ina = [r for r in S if a in r["lineages"]]
        inb = [r for r in S if b in r["lineages"]]
        both = [r for r in S if a in r["lineages"] and b in r["lineages"]]
        ne = [r for r in both if a in r["by_lin"] and b in r["by_lin"]]
        if not ina or not inb:
            rows.append(dict(decade=d, pair=f"{a}-{b}", note="no overlap (coverage)"))
            continue
        exact = sum(1 for r in ne if set(r["by_lin"][a]["songs"]) == set(r["by_lin"][b]["songs"]))
        tp = sum(len(set(r["by_lin"][a]["songs"]) & set(r["by_lin"][b]["songs"])) for r in ne)
        na = sum(len(r["by_lin"][a]["songs"]) for r in ne)
        nb = sum(len(r["by_lin"][b]["songs"]) for r in ne)
        # segue agreement: adjacent song pairs present in both lineages' song sets
        sa = sb = sab = 0
        if all(x in SEGINFO for x in (a, b)):
            for r in ne:
                A = set(map(tuple, r["by_lin"][a]["adj"]))
                B = set(map(tuple, r["by_lin"][b]["adj"]))
                common = set(r["by_lin"][a]["songs"]) & set(r["by_lin"][b]["songs"])
                A = {p for p in A if p[0] in common and p[1] in common}
                B = {p for p in B if p[0] in common and p[1] in common}
                sa += len(A)
                sb += len(B)
                sab += len(A & B)
        types = collections.Counter()
        for r in ne:
            A = set(r["by_lin"][a]["songs"])
            B = set(r["by_lin"][b]["songs"])
            if A == B:
                continue
            if A < B:
                types[f"{a} subset (songs missing in {a})"] += 1
            elif B < A:
                types[f"{b} subset (songs missing in {b})"] += 1
            elif len(A ^ B) <= 2:
                types["1-2 song swap/title mismatch"] += 1
            else:
                types["larger disagreement"] += 1
        rows.append(
            dict(
                decade=d,
                pair=f"{a}-{b}",
                shows_a=len(ina),
                shows_b=len(inb),
                aligned=len(both),
                align_rate_vs_smaller=round(len(both) / min(len(ina), len(inb)), 3),
                both_nonempty=len(ne),
                exact_match_rate=round(exact / len(ne), 3) if ne else None,
                precision_b_vs_a=round(tp / nb, 3) if nb else None,
                recall_b_vs_a=round(tp / na, 3) if na else None,
                segue_adj_jaccard=round(sab / (sa + sb - sab), 3) if (sa + sb - sab) else None,
                disagreement_types=dict(types.most_common()),
            )
        )
json.dump(rows, open(os.path.join(OUT, "record_cv.json"), "w"), indent=1)
for r in rows:
    print(r)
# exclusive agreement test: shows with >= 4 non-empty lineages (all four in the default run).
# A pair agrees exclusively if its two song sets are equal and differ from every other present lineage.
ex = collections.Counter()
opp = collections.Counter()
n4 = 0
for r in F:
    present = [x for x in L if x in r["by_lin"]]
    if len(present) < 4:
        continue
    n4 += 1
    sets = {l: frozenset(r["by_lin"][l]["songs"]) for l in present}
    for a, b in itertools.combinations(present, 2):
        opp[f"{a}-{b}"] += 1
        if sets[a] == sets[b] and all(sets[a] != sets[o] for o in present if o not in (a, b)):
            ex[f"{a}-{b}"] += 1
print("shows with >=4 lineages non-empty:", n4, "exclusive pairwise agreements:", dict(ex))
json.dump(
    dict(n4=n4, exclusive=ex, opportunities=opp),
    open(os.path.join(OUT, "exclusive_agreement.json"), "w"),
)
