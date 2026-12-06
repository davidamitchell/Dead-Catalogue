"""Assemble tables. python3 -I report.py OUTDIR > report_tables.md"""

import json, os, sys, pickle, collections, difflib, math

OUT = sys.argv[1]
P = pickle.load(open(os.path.join(OUT, "primary.pkl"), "rb"))
SENS = (
    pickle.load(open(os.path.join(OUT, "sens.pkl"), "rb"))
    if os.path.exists(os.path.join(OUT, "sens.pkl"))
    else {}
)
VAL = (
    pickle.load(open(os.path.join(OUT, "valid.pkl"), "rb"))
    if os.path.exists(os.path.join(OUT, "valid.pkl"))
    else {}
)
F = json.load(open(os.path.join(OUT, "consensus_primary.json")))
DEC = {"1960s": (1965, 1969), "1970s": (1970, 1979), "1980s": (1980, 1989), "1990s": (1990, 1995)}
dec = lambda y: next((k for k, (a, b) in DEC.items() if a <= y <= b), None)
MAP = [
    l.split("\t") for l in open(os.path.join(OUT, "canonical_mapping.tsv")).read().splitlines()[1:]
]
methods = collections.defaultdict(collections.Counter)
raws = collections.defaultdict(set)
for raw, n, c, h in MAP:
    methods[c][h] += 1
    raws[c].add(raw)
pr = lambda *a: print(*a)
f3 = lambda x: f"{x:.3f}"
pp = lambda p: f"{p[0]} + {p[1]}"

# ---------- flags per decade ----------
pr("## T1 Show counts and completeness flags per decade")
pr(
    "| decade | years | shows (aligned, all flags) | COMPLETE | PARTIAL | SETLIST_UNKNOWN | strict (all lineages agree) |"
)
pr("|---|---|---|---|---|---|---|")
for d, (a, b) in DEC.items():
    S = [r for r in F if dec(r["year"]) == d]
    c = collections.Counter(r["flag"] for r in S)
    pr(
        f"| {d} | {a}-{b} ({b - a + 1}) | {len(S)} | {c['COMPLETE']} | {c['PARTIAL']} | {c['SETLIST_UNKNOWN']} | {sum(1 for r in S if r['strict'])} |"
    )
pr(f"\nFirst dated show in data: {min(r['date'] for r in F)}; last: {max(r['date'] for r in F)}")
# agreement support of COMPLETE shows
pr("\n## T1b Which lineages agree with the consensus in COMPLETE shows")
for d in DEC:
    c = collections.Counter()
    for r in F:
        if dec(r["year"]) != d or r["flag"] != "COMPLETE":
            continue
        ag = tuple(sorted(l for l, b in r["by_lin"].items() if set(b["songs"]) == set(r["songs"])))
        c[len(ag)] += 1
        if len(ag) == 2:
            c["pair " + "-".join(ag)] += 1
    pr(d, dict(sorted(c.items(), key=lambda x: str(x[0]))))

# ---------- most played ----------
pr("\n## T2 Most played (COMPLETE shows; appearances = shows containing song)")
for d, R in P.items():
    n = R["n_shows"]
    pr(f"\n### {d} (n = {n} COMPLETE shows)")
    pr(
        "| rank | song | appearances | total performances | rate | 95% Wilson | P(rank 1) bootstrap |"
    )
    pr("|---|---|---|---|---|---|---|")
    for r in R["most"][:10]:
        pr(
            f"| {r['rank']} | {r['song']} | {r['app']} | {r['perf']} | {f3(r['rate'])} | {f3(r['lo'])}-{f3(r['hi'])} | {f3(r['p_rank1'])} |"
        )
    tied = [r["song"] for r in R["most"] if r["p_rank1"] >= 0.01]
    lead = R["most"][0]
    pr(
        f"\nLeader P(rank1) = {f3(lead['p_rank1'])}: "
        + (
            "holds (>=0.95)"
            if lead["p_rank1"] >= 0.95
            else "STATISTICAL TIE among: " + ", ".join(tied)
        )
    )

# ---------- least played ----------
allshows = [r for r in F if r["flag"] != "SETLIST_UNKNOWN" and r.get("songs")]
career = collections.defaultdict(list)
for r in allshows:
    for s in r["songs"]:
        career[s].append(r["date"])
complete_app = collections.defaultdict(collections.Counter)
for r in F:
    if r["flag"] == "COMPLETE":
        for s in r["songs"]:
            complete_app[dec(r["year"])][s] += 1
vocab = sorted(set(career))
pr("\n## T3 Least played (COMPLETE shows)")
for d, (a, b) in DEC.items():
    C = complete_app[d]
    mn = min(C.values())
    tied = sorted(s for s, v in C.items() if v == mn)
    dist = {k: sum(1 for v in C.values() if v == k) for k in range(1, 6)}
    pr(
        f"\n### {d}: minimum nonzero appearances = {mn}; songs tied at minimum = {len(tied)}; distribution 1..5 = {dist}"
    )
    zero = sorted(s for dd in DEC if dd != d for s in complete_app[dd] if s not in C)
    zero = sorted(set(zero))
    pr(
        f"Songs with zero COMPLETE-show appearances in this decade but >=1 COMPLETE-show appearance in another decade: {len(zero)} (list in out/zero_{d}.json)"
    )
    json.dump(zero, open(os.path.join(OUT, f"zero_{d}.json"), "w"))
    pr(
        "| song | category | all-shows appearances (career) | first | last | lineages showing it in its COMPLETE show(s) | mapping methods | nearest other title (ratio) | audit flag |"
    )
    pr("|---|---|---|---|---|---|---|---|---|")
    cats = collections.Counter()
    for s in tied:
        dates = sorted(career[s])
        tot = len(dates)
        inside = sum(1 for x in dates if dec(int(x[:4])) == d)
        if tot == 1:
            cat = "played once ever"
        elif dec(int(dates[0][:4])) == d and dec(int(dates[-1][:4])) == d:
            cat = "debuted and dropped within decade"
        elif (tot - inside) / tot > 0.5:
            cat = "mainly played in other decades"
        else:
            cat = "other"
        cats[cat] += 1
        lin = set()
        for r in F:
            if r["flag"] == "COMPLETE" and dec(r["year"]) == d and s in r["songs"]:
                lin |= {l for l, bb in r["by_lin"].items() if s in bb["songs"]}
        near = difflib.get_close_matches(s, [v for v in vocab if v != s], 1, 0)
        ratio = difflib.SequenceMatcher(None, s, near[0]).ratio() if near else 0
        m = dict(methods.get(s, {}))
        flag = []
        if ratio >= 0.8:
            flag.append("possible variant of " + near[0])
        if set(m) <= {"unmapped"}:
            flag.append("title not in DL vocabulary")
        if "fuzzy" in m:
            flag.append("fuzzy-mapped raw titles")
        pr(
            f"| {s} | {cat} | {tot} | {dates[0]} | {dates[-1]} | {','.join(sorted(lin))} ({len(lin)}) | {m} | {near[0] if near else ''} ({ratio:.2f}) | {'; '.join(flag) or 'none'} |"
        )
    pr(f"Category counts: {dict(cats)}")
    # PARTIAL-inclusive view with lineage support (confirmed vs unverified)
    Cp = collections.Counter()
    sup = collections.defaultdict(set)
    for r in F:
        if dec(r["year"]) != d or r["flag"] == "SETLIST_UNKNOWN":
            continue
        for l, bb in r["by_lin"].items():
            for s in bb["songs"]:
                sup[s].add(l)
        for s in set(s for bb in r["by_lin"].values() for s in bb["songs"]):
            Cp[s] += 1
    single = [s for s, v in Cp.items() if v == 1]
    conf = sorted(s for s in single if len(sup[s]) >= 2)
    unv = sorted(s for s in single if len(sup[s]) < 2)
    pr(
        f'Sensitivity (COMPLETE+PARTIAL, any lineage): singletons = {len(single)}; confirmed by >=2 lineages = {len(conf)}; single-lineage "unverified" = {len(unv)}'
    )
    pr(f"  confirmed: {conf}")
    pr(f"  unverified: {unv}")

# ---------- affinity ----------
pr("\n## T4 Affinity (stratified curveball within year, 5000 draws, BH 5%)")
for d, R in P.items():
    A = R["A"]
    res = A["res"]
    T = R["T"]
    pr(
        f"\n### {d}: eligible songs {len(A['elig'])}; pairs {A['n_pairs']}; segue-excluded {len(A['excluded'])}; affinity-tested {len(A['aff'])}; survivors {len(T['aff'])}; unstratified survivors {len(T['era_aff']) + len(T['aff'])}"
    )
    pr(
        "Top 20 by z among affinity-tested pairs (findings are only the pairs with q < 0.05; the rest are shown for transparency):"
    )
    pr(
        "| pair | observed (non-segue) | null mean | lift | z | segue-linked removed | p | q | unstratified q |"
    )
    pr("|---|---|---|---|---|---|---|---|---|")
    for p in sorted(A["aff"], key=lambda p: -res[p]["z"])[:20]:
        x = res[p]
        u = R["Aun_res"].get(p, {})
        pr(
            f"| {pp(p)} | {x['obs']:.0f} | {x['mean']:.1f} | {x['lift']:.2f} | {x['z']:.2f} | {x['seg_removed']} | {x['p_hi']:.4f} | {x['q_hi']:.3f} | {u.get('q_hi', float('nan')):.3f} |"
        )
    if T["era_aff"]:
        pr(
            f"Unstratified-only survivors (era-driven): {len(T['era_aff'])}; top: "
            + "; ".join(pp(p) for p in T["era_aff"][:15])
        )
    exl = sorted(A["excluded"], key=lambda p: -res[p]["seg_share_max"])
    json.dump(
        [(p, res[p]["seg_share_max"], res[p]["seg_removed"], res[p]["raw_co"]) for p in exl],
        open(os.path.join(OUT, f"segue_excluded_{d}.json"), "w"),
    )
    pr(
        f"Segue-excluded pairs (>50% linked in some lineage): {len(exl)}; first 12: "
        + "; ".join(f"{pp(p)} ({res[p]['seg_share_max']:.2f})" for p in exl[:12])
        + f" (full list out/segue_excluded_{d}.json)"
    )

pr("\n## T5 Anti-affinity (stratified, lower tail, BH 5%)")
for d, R in P.items():
    A = R["A"]
    res = A["res"]
    T = R["T"]
    pr(
        f"\n### {d}: anti-tested {len(A['anti'])}; untestable (null mean <5) {A['untestable']}; survivors {len(T['anti'])} (clean {len(T['anti_clean'])}, slot-driven {len(T['anti_slot'])}); era-driven (unstratified only) {len(T['era_anti'])}"
    )
    for name, lst in (
        ("survives all controls", T["anti_clean"]),
        ("slot-driven", [p for p, c in T["anti_slot"]]),
    ):
        pr(f"\n{name} (top 20):")
        pr("| pair | observed | null mean | lift | z | q | slot class |")
        pr("|---|---|---|---|---|---|---|")
        sd = dict(T["anti_slot"])
        for p in lst[:20]:
            x = res[p]
            pr(
                f"| {pp(p)} | {x['obs']:.0f} | {x['mean']:.1f} | {x['lift']:.2f} | {x['z']:.2f} | {x['q_lo']:.4f} | {sd.get(p, '-')} |"
            )
    pr("\nera-driven (significant only without year strata, top 20):")
    pr("| pair | observed | unstratified null mean | z (unstrat) | stratified q |")
    pr("|---|---|---|---|---|")
    for p in T["era_anti"][:20]:
        u = R["Aun_res"][p]
        x = res[p]
        pr(
            f"| {pp(p)} | {u['obs']:.0f} | {u['mean']:.1f} | {u['z']:.2f} | {x.get('q_lo', float('nan')):.3f} |"
        )

# ---------- validation ----------
if VAL:
    pr(
        "\n## T6 Result-level validation: each lineage alone (all its non-empty shows in decade, 1000 draws)"
    )
    pr(
        "| decade | lineage | shows | rank-1 | P(rank1) | top-10 overlap w/ primary | Kendall tau top-50 | affinity survivors | anti survivors | Jaccard anti top-20 vs primary | anti #1 |"
    )
    pr("|---|---|---|---|---|---|---|---|---|---|---|")
    for d, v in VAL.items():
        for l, x in v.items():
            if "note" in x:
                pr(f"| {d} | {l} | {x['note']} |||||||||")
                continue
            pr(
                f"| {d} | {l} | {x['n']} | {x['rank1']} | {f3(x['rank1_p'])} | {x['top10_overlap']}/10 | {x['tau50']:.3f} | {x['n_aff_sig']} | {x['n_anti_sig']} | {x['anti_j']:.2f} | {pp(x['anti1']) if x['anti1'] else '-'} |"
            )
if SENS:
    pr("\n## T7 Sensitivity runs (1000 draws; segue thresholds reuse primary 5000-draw null)")
    pr(
        "| decade | run | shows/units | rank-1 (P) | top-10 overlap | tau top-50 | aff survivors | aff #1 | anti survivors | Jaccard anti top-20 | anti #1 |"
    )
    pr("|---|---|---|---|---|---|---|---|---|---|---|")
    for d, v in SENS.items():
        for name, x in v.items():
            if "note" in x:
                pr(f"| {d} | {name} | {x['note']} ||||||||")
                continue
            pr(
                f"| {d} | {name} | {x.get('n', '-')}/{x.get('units', '-')} | {x['rank1']} ({f3(x['rank1_p']) if 'rank1_p' in x else 'primary'}) | {x['top10_overlap']} | {x['tau50']:.3f} | {x['n_aff_sig']} | {pp(x['aff1']) if x['aff1'] else '-'} | {x['n_anti_sig']} | {x['anti_j']:.2f} | {pp(x['anti1']) if x['anti1'] else '-'} |"
            )
