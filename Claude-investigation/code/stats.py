"""Statistical engine: most played, least played, curveball affinity / anti-affinity."""

import numpy as np, random, math, collections, itertools


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def bh(p):
    p = np.asarray(p, float)
    n = len(p)
    if n == 0:
        return p
    o = np.argsort(p)
    q = np.empty(n)
    prev = 1.0
    for rank in range(n, 0, -1):
        i = o[rank - 1]
        prev = min(prev, p[i] * n / rank)
        q[i] = prev
    return q


def most_played(units, songs_of, perf_of, top=10, draws=10000, seed=1):
    """units: list of unit ids; songs_of[u]: set; perf_of[u]: Counter."""
    songs = sorted(set(s for u in units for s in songs_of[u]))
    idx = {s: i for i, s in enumerate(songs)}
    X = np.zeros((len(units), len(songs)), np.int32)
    for r, u in enumerate(units):
        for s in songs_of[u]:
            X[r, idx[s]] = 1
    app = X.sum(0)
    tot = collections.Counter()
    for u in units:
        tot.update(perf_of[u])
    order = sorted(range(len(songs)), key=lambda i: (-app[i], songs[i]))
    rng = np.random.default_rng(seed)
    n = len(units)
    win = np.zeros(len(songs))
    for b in range(0, draws, 500):
        W = rng.multinomial(n, [1 / n] * n, size=min(500, draws - b)).astype(np.int32)
        C = W @ X
        mx = C.max(1, keepdims=True)
        ties = C == mx
        win += (ties / ties.sum(1, keepdims=True)).sum(0)  # split ties fractionally
    win /= draws
    rows = []
    for rnk, i in enumerate(order, 1):
        lo, hi = wilson(app[i], n)
        rows.append(
            dict(
                rank=rnk,
                song=songs[i],
                app=int(app[i]),
                perf=int(tot[songs[i]]),
                rate=app[i] / n,
                lo=lo,
                hi=hi,
                p_rank1=float(win[i]),
            )
        )
    return rows


class Curveball:
    def __init__(self, rows_by_stratum, seed):
        self.strata = [[set(r) for r in rs] for rs in rows_by_stratum]
        self.rng = random.Random(seed)

    def trade(self, rows):
        if len(rows) < 2:
            return
        a, b = self.rng.sample(range(len(rows)), 2)
        A, B = rows[a], rows[b]
        oa = A - B
        ob = B - A
        if not oa or not ob:
            return
        pool = list(oa | ob)
        self.rng.shuffle(pool)
        k = len(oa)
        common = A & B
        rows[a] = common | set(pool[:k])
        rows[b] = common | set(pool[k:])

    def run(self, nsamples, burn=10, thin=1):
        for rows in self.strata:
            for _ in range(burn * len(rows)):
                self.trade(rows)
        for _ in range(nsamples):
            for rows in self.strata:
                for _ in range(thin * len(rows)):
                    self.trade(rows)
            yield [r for rows in self.strata for r in rows]


def pair_test(unit_rows, strata_keys, seg_units, elig, nrand, seed=7):
    """unit_rows: list of sets of song ids (one per unit, in fixed order);
    strata_keys: list of stratum key per unit; seg_units: dict pair(tuple sorted)->set(unit index) segue-linked;
    elig: list of eligible song ids. Returns dict pair -> stats."""
    order = sorted(range(len(unit_rows)), key=lambda i: strata_keys[i])
    groups = collections.OrderedDict()
    for i in order:
        groups.setdefault(strata_keys[i], []).append(i)
    pos = [i for g in groups.values() for i in g]  # unit index in sampled order
    rows_by = [[unit_rows[i] for i in g] for g in groups.values()]
    eidx = {s: k for k, s in enumerate(elig)}
    m = len(elig)

    def mat(rows):
        X = np.zeros((len(rows), m), np.float32)
        for r, row in enumerate(rows):
            for s in row:
                k = eidx.get(s)
                if k is not None:
                    X[r, k] = 1
        return X

    inv = np.empty(len(pos), int)
    inv[np.array(pos)] = np.arange(len(pos))  # original unit -> row in sampled order
    # segue corrections
    sp = [
        (eidx[a], eidx[b], inv[u])
        for (a, b), us in seg_units.items()
        if a in eidx and b in eidx
        for u in us
    ]
    spi = np.array([x[0] for x in sp], int)
    spj = np.array([x[1] for x in sp], int)
    spu = np.array([x[2] for x in sp], int)

    def co(X):
        Cm = X.T @ X
        if len(sp):
            v = X[spu, spi] * X[spu, spj]
            np.subtract.at(Cm, (spi, spj), v)
            np.subtract.at(Cm, (spj, spi), v)
        return Cm

    obsX = mat([unit_rows[i] for i in pos])
    OBS = co(obsX)
    S1 = np.zeros((m, m))
    S2 = np.zeros((m, m))
    GE = np.zeros((m, m))
    LE = np.zeros((m, m))
    cb = Curveball(rows_by, seed)
    for rows in cb.run(nrand):
        Cm = co(mat(rows))
        S1 += Cm
        S2 += Cm * Cm
        GE += Cm >= OBS
        LE += Cm <= OBS
    mean = S1 / nrand
    sd = np.sqrt(np.maximum(S2 / nrand - mean**2, 0))
    app = obsX.sum(0)
    res = {}
    for i, j in itertools.combinations(range(m), 2):
        a, b = elig[i], elig[j]
        z = (
            (OBS[i, j] - mean[i, j]) / sd[i, j]
            if sd[i, j] > 0
            else (
                0.0
                if OBS[i, j] == mean[i, j]
                else math.copysign(float("inf"), OBS[i, j] - mean[i, j])
            )
        )
        res[(a, b)] = dict(
            obs=float(OBS[i, j]),
            mean=float(mean[i, j]),
            sd=float(sd[i, j]),
            z=float(z),
            lift=float(OBS[i, j] / mean[i, j]) if mean[i, j] > 0 else float("nan"),
            p_hi=(1 + GE[i, j]) / (1 + nrand),
            p_lo=(1 + LE[i, j]) / (1 + nrand),
        )
    return res
