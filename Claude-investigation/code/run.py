"""Runner. python3 -I run.py OUTDIR MODE
MODE: primary | sens | valid
"""

import json, os, sys, collections, time, math, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from stats import most_played, pair_test, bh, wilson
from scipy.stats import kendalltau

OUT, MODE = sys.argv[1], sys.argv[2]
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")))
DEC = CFG["decades"]
AF = CFG["affinity"]


def load(variant="primary"):
    return json.load(open(os.path.join(OUT, f"consensus_{variant}.json")))


def decade_of(y):
    for k, (a, b) in DEC.items():
        if a <= y <= b:
            return k


def slot_classes(sets):
    """sets: list of list [cid,label,seg]. returns dict song->set(classes)."""
    out = collections.defaultdict(set)
    sets = [s for s in sets if any(c for c, l, _ in s)]
    if not sets:
        return out
    enc_idx = (
        len(sets) - 1
        if len(sets) >= 2 and sum(1 for c, l, _ in sets[-1] if l in ("S",)) <= 3
        else None
    )
    for k, st in enumerate(sets):
        songs = [(c, l) for c, l, _ in st]
        sidx = [i for i, (c, l) in enumerate(songs) if c]
        if not sidx:
            continue
        if k == enc_idx:
            for i in sidx:
                out[songs[i][0]].add("encore")
            continue
        if k == 0:
            out[songs[sidx[0]][0]].add("opener")
        out[songs[sidx[-1]][0]].add("set_closer")
        for i, (c, l) in enumerate(songs):
            if l == "DS":
                nxt = [j for j in sidx if j > i]
                if nxt and not any(songs[j][1] == "DS" for j in range(i + 1, nxt[0])):
                    out[songs[nxt[0]][0]].add("post_drums")
    return out


def units_for(shows, level="show", with_ds=False, lin=None, segdef="full"):
    """returns list of units: dict(id, year, half, songs:set, perf:Counter, seg:set(pairs), slots)"""
    U = []
    for r in shows:
        if lin:
            b = r["by_lin"].get(lin)
            if not b:
                continue
            songs, perf, full, adj, sets, ds = (
                set(b["songs"]),
                collections.Counter(b["perf"]),
                b["full"],
                b["adj"],
                b["sets"],
                b["ds"],
            )
            segp = (
                set(tuple(p) for p in (full if segdef == "full" else adj))
                if b["seginfo"]
                else set()
            )
        else:
            songs, perf, sets, ds = (
                set(r["songs"]),
                collections.Counter(r["perf"]),
                r["sets"],
                r["ds"],
            )
            segp = set(tuple(p) for p in (r["full"] if segdef == "full" else r["adj"]))
        half = "H1" if int(r["date"][5:7]) <= 6 else "H2"
        if level == "show":
            s2 = set(songs)
            if with_ds and ds:
                # Drums/Space as items: presence from set structure labels
                for st in sets:
                    for c, l, _ in st:
                        pass
                s2 |= {"<drums/space>"}
            U.append(
                dict(
                    id=r["date"],
                    year=r["year"],
                    half=half,
                    songs=s2,
                    perf=perf,
                    seg=segp,
                    slots=slot_classes(sets),
                )
            )
        else:  # set level
            for k, st in enumerate(sets):
                ss = set(c for c, l, _ in st if c)
                if not ss:
                    continue
                sp = set(p for p in segp if p[0] in ss and p[1] in ss)
                U.append(
                    dict(
                        id=f"{r['date']}#{k}",
                        year=r["year"],
                        half=half,
                        songs=ss,
                        perf=collections.Counter(c for c, l, _ in st if c),
                        seg=sp,
                        slots={},
                    )
                )
    return U


def lineage_segue_share(shows, pairs_needed):
    """per lineage share of co-occurrences that are segue-linked (full chain) -> pair -> max share over lineages."""
    best = collections.defaultdict(float)
    detail = collections.defaultdict(dict)
    for lin in ("DL", "CMU", "SN", "AO"):
        co = collections.Counter()
        sg = collections.Counter()
        for r in shows:
            b = r["by_lin"].get(lin)
            if not b or not b["seginfo"]:
                continue
            ss = set(b["songs"])
            fl = set(tuple(p) for p in b["full"])
            for p in pairs_needed:
                if p[0] in ss and p[1] in ss:
                    co[p] += 1
                    if p in fl:
                        sg[p] += 1
        for p in pairs_needed:
            if co[p]:
                sh = sg[p] / co[p]
                detail[p][lin] = (sg[p], co[p])
                best[p] = max(best[p], sh)
    return best, detail


def affinity(
    U, nrand, strat="year", seg_thr=0.5, shows_for_share=None, seed=7, share_override=None
):
    app = collections.Counter(s for u in U for s in u["songs"])
    elig = sorted(s for s, n in app.items() if n >= AF["min_song_appearances"])
    rows = [u["songs"] for u in U]
    if strat == "year":
        keys = [u["year"] for u in U]
    elif strat == "half":
        keys = [(u["year"], u["half"]) for u in U]
    else:
        keys = [0] * len(U)
    segu = collections.defaultdict(set)
    for k, u in enumerate(U):
        for p in u["seg"]:
            segu[tuple(sorted(p))].add(k)
    res = pair_test(rows, keys, segu, elig, nrand, seed=seed)
    # segue share exclusion
    share = (
        share_override
        if share_override is not None
        else (lineage_segue_share(shows_for_share, list(res))[0] if shows_for_share else {})
    )
    for p, d in res.items():
        d["seg_removed"] = len(segu.get(p, ()))
        d["seg_share_max"] = share.get(p, 0.0)
        d["raw_co"] = d["obs"] + d["seg_removed"]
        d["excluded_segue"] = d["seg_share_max"] > seg_thr
        d["appA"] = app[p[0]]
        d["appB"] = app[p[1]]
    aff = [
        p
        for p, d in res.items()
        if not d["excluded_segue"]
        and d["obs"] >= AF["min_observed"]
        and d["mean"] >= AF["min_expected"]
    ]
    anti = [
        p
        for p, d in res.items()
        if not d["excluded_segue"] and d["mean"] >= CFG["anti_affinity"]["min_expected"]
    ]
    qa = bh([res[p]["p_hi"] for p in aff])
    qn = bh([res[p]["p_lo"] for p in anti])
    for p, q in zip(aff, qa):
        res[p]["q_hi"] = float(q)
    for p, q in zip(anti, qn):
        res[p]["q_lo"] = float(q)
    return dict(
        res=res,
        elig=elig,
        aff=aff,
        anti=anti,
        n_units=len(U),
        n_pairs=len(res),
        untestable=sum(
            1
            for p, d in res.items()
            if not d["excluded_segue"] and d["mean"] < CFG["anti_affinity"]["min_expected"]
        ),
        excluded=[p for p, d in res.items() if d["excluded_segue"]],
    )


def slot_driven(U, a, b, thr=CFG["anti_affinity"]["slot_share"]):
    for cls in CFG["anti_affinity"]["slot_classes"]:
        ok = True
        for s in (a, b):
            n = sum(1 for u in U if s in u["songs"])
            k = sum(1 for u in U if cls in u["slots"].get(s, ()))
            if n == 0 or k / n < thr:
                ok = False
                break
        if ok:
            return cls
    return None


def top_lists(A, Aun=None, U=None, n=20):
    res = A["res"]
    sig_aff = sorted(
        [p for p in A["aff"] if res[p]["q_hi"] < AF["fdr"]], key=lambda p: -res[p]["z"]
    )
    sig_anti = sorted(
        [p for p in A["anti"] if res[p]["q_lo"] < AF["fdr"]], key=lambda p: res[p]["z"]
    )
    out = dict(aff=sig_aff, anti=sig_anti)
    if Aun is not None:
        ru = Aun["res"]
        un_aff = set(p for p in Aun["aff"] if ru[p].get("q_hi", 1) < AF["fdr"])
        un_anti = set(p for p in Aun["anti"] if ru[p].get("q_lo", 1) < AF["fdr"])
        out["era_aff"] = sorted(un_aff - set(sig_aff), key=lambda p: -ru[p]["z"])
        out["era_anti"] = sorted(un_anti - set(sig_anti), key=lambda p: ru[p]["z"])
        if U is not None:
            sd = {p: slot_driven(U, *p) for p in sig_anti}
            out["anti_clean"] = [p for p in sig_anti if not sd[p]]
            out["anti_slot"] = [(p, sd[p]) for p in sig_anti if sd[p]]
            out["era_anti_slot"] = {p: slot_driven(U, *p) for p in out["era_anti"][:40]}
    return out


def jacc(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else float("nan")


def ser(d):
    if isinstance(d, dict):
        return {("|".join(k) if isinstance(k, tuple) else str(k)): ser(v) for k, v in d.items()}
    if isinstance(d, (list, tuple)):
        return [ser(x) for x in d]
    if isinstance(d, (np.floating, np.integer)):
        return d.item()
    return d


if MODE == "primary":
    F = load("primary")
    R = {}
    for dec in DEC:
        t0 = time.time()
        S = [r for r in F if decade_of(r["year"]) == dec and r["flag"] == "COMPLETE"]
        U = units_for(S)
        mp = most_played(
            [u["id"] for u in U],
            {u["id"]: u["songs"] for u in U},
            {u["id"]: u["perf"] for u in U},
            draws=CFG["most_played"]["bootstrap_draws"],
        )
        A = affinity(U, AF["n_rand_primary"], "year", 0.5, shows_for_share=S)
        Aun = affinity(U, AF["n_rand_primary"], "none", 0.5, shows_for_share=S, seed=11)
        T = top_lists(A, Aun, U)
        # segue threshold sensitivity reuses the same null (threshold changes only the exclusion set)
        share = {p: d["seg_share_max"] for p, d in A["res"].items()}
        R[dec] = dict(
            n_shows=len(S),
            years=sorted(set(u["year"] for u in U)),
            most=mp,
            A=A,
            Aun_res=Aun["res"],
            T=T,
            Aun_counts=dict(aff=len(Aun["aff"]), anti=len(Aun["anti"])),
            units=len(U),
        )
        print(
            dec,
            len(S),
            "shows",
            len(A["elig"]),
            "elig songs",
            len(A["aff"]),
            "aff-tested",
            len(A["anti"]),
            "anti-tested",
            "sig aff",
            len(T["aff"]),
            "sig anti",
            len(T["anti"]),
            f"{time.time() - t0:.0f}s",
            flush=True,
        )
    import pickle

    pickle.dump(R, open(os.path.join(OUT, "primary.pkl"), "wb"))


def lineage_segue_share_def(shows, pairs, segdef):
    best = collections.defaultdict(float)
    for lin in ("DL", "CMU", "SN", "AO"):
        co = collections.Counter()
        sg = collections.Counter()
        for r in shows:
            b = r["by_lin"].get(lin)
            if not b or not b["seginfo"]:
                continue
            ss = set(b["songs"])
            fl = set(tuple(p) for p in (b["full"] if segdef == "full" else b["adj"]))
            for p in pairs:
                if p[0] in ss and p[1] in ss:
                    co[p] += 1
                    sg[p] += p in fl
        for p in pairs:
            if co[p]:
                best[p] = max(best[p], sg[p] / co[p])
    return best


def summarize(dec, S, U, A, draws, P):
    mp = most_played(
        [u["id"] for u in U],
        {u["id"]: u["songs"] for u in U},
        {u["id"]: u["perf"] for u in U},
        draws=draws,
    )
    T = top_lists(A, None, None)
    pm = P[dec]["most"]
    pT = P[dec]["T"]
    top50p = [r["song"] for r in pm[:50]]
    cnt = {r["song"]: r["app"] for r in mp}
    tau = kendalltau([r["app"] for r in pm[:50]], [cnt.get(s, 0) for s in top50p]).statistic
    return dict(
        n=len(S),
        units=len(U),
        rank1=mp[0]["song"],
        rank1_p=mp[0]["p_rank1"],
        top10=[r["song"] for r in mp[:10]],
        top10_overlap=len(set(r["song"] for r in mp[:10]) & set(r["song"] for r in pm[:10])),
        tau50=tau,
        aff_top=T["aff"][:20],
        anti_top=T["anti"][:20],
        n_aff_sig=len(T["aff"]),
        n_anti_sig=len(T["anti"]),
        aff_j=jacc(T["aff"][:20], pT["aff"][:20]),
        anti_j=jacc(T["anti"][:20], pT["anti"][:20]),
        aff1=T["aff"][0] if T["aff"] else None,
        anti1=T["anti"][0] if T["anti"] else None,
        aff_tested=len(A["aff"]),
        anti_tested=len(A["anti"]),
        excluded=len(A["excluded"]),
    )


if MODE in ("sens", "valid"):
    import pickle

    P = pickle.load(open(os.path.join(OUT, "primary.pkl"), "rb"))
    NR = AF["n_rand_validation_and_sensitivity"]
    DR = CFG["most_played"]["bootstrap_draws_sensitivity_validation"]
    F = load("primary")
    Falt = load("alt_split")
    out = collections.defaultdict(dict)
    for dec in DEC:
        base = [r for r in F if decade_of(r["year"]) == dec and r["flag"] == "COMPLETE"]
        if MODE == "sens":
            runs = {}
            runs["include_PARTIAL"] = (
                [
                    r
                    for r in F
                    if decade_of(r["year"]) == dec and r["flag"] in ("COMPLETE", "PARTIAL")
                ],
                {},
                "year",
            )
            runs["drums_space_items"] = (base, dict(with_ds=True), "year")
            runs["alt_title_split"] = (
                [r for r in Falt if decade_of(r["year"]) == dec and r["flag"] == "COMPLETE"],
                {},
                "year",
            )
            runs["adjacent_only_segue"] = (base, dict(segdef="adj"), "year")
            runs["set_level"] = (base, dict(level="set"), "year")
            runs["year_half_strata(tour substitute)"] = (base, {}, "half")
            runs["exclude_uncertain_dates"] = ([r for r in base if not r["uncertain"]], {}, "year")
            runs["strict_all_lineages_agree"] = (
                [r for r in F if decade_of(r["year"]) == dec and r["strict"] and r.get("songs")],
                {},
                "year",
            )
            for name, (S, kw, strat) in runs.items():
                t0 = time.time()
                if not S:
                    out[dec][name] = dict(note="no shows")
                    continue
                U = units_for(S, **kw)
                pairs_tmp = None
                A = affinity(U, NR, strat, 0.5, shows_for_share=None, seed=21, share_override=None)
                share = lineage_segue_share_def(S, list(A["res"]), kw.get("segdef", "full"))
                # re-apply exclusion with the right share
                A = affinity(U, NR, strat, 0.5, seed=21, share_override=share) if share else A
                out[dec][name] = summarize(dec, S, U, A, DR, P)
                print(dec, name, f"{time.time() - t0:.0f}s", flush=True)
            # segue threshold variants reuse primary null
            A = P[dec]["A"]
            for thr in AF["segue_sensitivity"]:
                res = A["res"]
                aff = [
                    p
                    for p, d in res.items()
                    if d["seg_share_max"] <= thr
                    and d["obs"] >= AF["min_observed"]
                    and d["mean"] >= AF["min_expected"]
                ]
                anti = [
                    p
                    for p, d in res.items()
                    if d["seg_share_max"] <= thr and d["mean"] >= AF["min_expected"]
                ]
                qa = bh([res[p]["p_hi"] for p in aff])
                qn = bh([res[p]["p_lo"] for p in anti])
                sa = sorted(
                    [p for p, q in zip(aff, qa) if q < AF["fdr"]], key=lambda p: -res[p]["z"]
                )
                sn = sorted(
                    [p for p, q in zip(anti, qn) if q < AF["fdr"]], key=lambda p: res[p]["z"]
                )
                out[dec][f"segue_threshold_{thr}"] = dict(
                    aff_top=sa[:20],
                    anti_top=sn[:20],
                    aff_j=jacc(sa[:20], P[dec]["T"]["aff"][:20]),
                    anti_j=jacc(sn[:20], P[dec]["T"]["anti"][:20]),
                    aff1=sa[0] if sa else None,
                    anti1=sn[0] if sn else None,
                    n_aff_sig=len(sa),
                    n_anti_sig=len(sn),
                    excluded=sum(1 for d in res.values() if d["seg_share_max"] > thr),
                    rank1=P[dec]["most"][0]["song"],
                    top10_overlap=10,
                    tau50=1.0,
                )
        else:
            for lin in ("DL", "CMU", "SN", "AO"):
                t0 = time.time()
                S = [r for r in F if decade_of(r["year"]) == dec and lin in r["by_lin"]]
                if len(S) < 30:
                    out[dec][lin] = dict(note=f"coverage {len(S)} shows")
                    continue
                U = units_for(S, lin=lin)
                A0 = affinity(U, NR, "year", 0.5, seed=31, share_override={})
                share = lineage_segue_share_def(
                    [dict(by_lin={lin: r["by_lin"][lin]}) for r in S], list(A0["res"]), "full"
                )
                A = affinity(U, NR, "year", 0.5, seed=31, share_override=share)
                out[dec][lin] = summarize(dec, S, U, A, DR, P)
                print(dec, lin, f"{time.time() - t0:.0f}s", flush=True)
    pickle.dump(dict(out), open(os.path.join(OUT, f"{MODE}.pkl"), "wb"))
