"""Round 114, design years only: small falls, timing of the worth, does the score carry over between kinds of funds, luck.  python3 explore114c.py [risk|time|luck]"""
import books114 as B, lib114 as L, learn114 as T4, numpy as np, pandas as pd, sys, os
from concurrent.futures import ThreadPoolExecutor
row = B.row


def bill(idx, end=None):
    """the 13-week US bill's yearly rate less 0.25 points of cost (as in round 113), known the evening before, earned per session."""
    q = pd.read_csv(os.path.join(L.BASE, "r113", "funds", "rates", "IRX.csv"), index_col=0, parse_dates=True).close; q = q[q > -1].loc[:L.last(end)]; return ((q.reindex(q.index.union(idx)).ffill().reindex(idx).shift(1).fillna(0) - .25).clip(lower=0) / 100 / 252)


def kinds(W): T, N = W.el.shape; return lambda *k: np.broadcast_to(np.isin(W.grp, k)[None, :], (T, N))
def swing(W, w=.05, ref=.004, lo=.3, hi=1.2): v = np.log(W.C.ffill()).diff().rolling(60, min_periods=40).std(); return (w * (ref / v).clip(lo, hi)).values
def weather(W, m):
    r = np.log(W.C.ffill()).diff().where(W.el.shift(1).fillna(False) & m); k = np.log1p((np.exp(r) - 1).mean(axis=1).fillna(0)); s = k.rolling(60, min_periods=40).std(); return (k.rolling(60, min_periods=48).sum() / (s.shift(60) * np.sqrt(60))).fillna(-9).values


_W = None
def _rb(a):
    global _W
    if _W is None: _W = B.World()
    t, m, n, seed, rt = a; return random_books(_W, t, m, n, seed, rt)


def random_books(W, t, mask, n=400, seed=114, rate=None, size=None, start="2005-01-01", side=.002):
    """the same buying days, holding times and sizes, but a random usable fund each time."""
    g = np.random.default_rng(seed); T, N = W.el.shape; el = W.el.values & mask; can = [np.flatnonzero(el[i]) for i in range(T)]; i = t.i.values.astype(int); x = np.where(t.xo.values > 0, t.xo.values, T + 5).astype(int); w = t.w.values; per = E_ = B.E; out = []
    for _ in range(n):
        c = np.zeros((T, N), bool); ex = np.zeros((T, N), bool); sz = np.full((T, N), np.nan); hold = {}
        for k in range(len(i)):
            q = can[i[k]]; j = -1
            for _t in range(6):
                j_ = int(q[g.integers(len(q))])
                if hold.get(j_, -1) < i[k] and not c[i[k], j_]: j = j_; break
            if j < 0: continue
            c[i[k], j] = True; sz[i[k], j] = w[k]; hold[j] = x[k]
            if x[k] - 1 < T: ex[x[k] - 1, j] = True
        e, _i, _t2 = W.go([dict(cand=c, rank=np.zeros((T, N)), exit=ex, regime=None, slots=200, w=.05, per_day=200, cap=0, size=sz)], rate=rate, start=start, side=side); out.append([B.perf(e, a, b) for _, a, b in per])
    return np.array([[p["g"] for p in o] for o in out]), np.array([[p["dd"] for p in o] for o in out])


if __name__ == "__main__":
    assert not L.OPEN; part = sys.argv[1] if len(sys.argv) > 1 else "risk"; W = B.World(); g = kinds(W); bl = g("bond", "muni", "preferred"); allf = g("bond", "muni", "preferred", "equity"); rt = bill(W.dates).values; vb = swing(W); print("bills a year: " + " ".join(f"{n} {100*(np.expm1(np.log1p(pd.Series(rt, W.dates).loc[a:b]).mean()*252)):.1f}" for n, a, b in B.E))
    def sized(**k): s = k.pop("size", None); x = W.engine("both", **k); x.update({"size": s} if s is not None else {}); return [x]
    if part == "risk":
        wb = weather(W, bl); wa = weather(W, allf)
        for nm, k in (("bond-like 20 x 5%", dict(mask=bl)), ("bond-like 30 x 3.3%", dict(mask=bl, slots=30, w=1 / 30)), ("bond-like by swing", dict(mask=bl, size=vb)), ("bond-like by swing, 30 places", dict(mask=bl, size=vb, slots=30)), ("bond-like by swing, top tenth, 30 places", dict(mask=bl, size=vb, slots=30, buy=.9)), ("bond-like by swing, top tenth, sell .4, 30", dict(mask=bl, size=vb, slots=30, buy=.9, sell=.4)),
                      ("all by swing", dict(size=vb)), ("all by swing, 30 places", dict(size=vb, slots=30)), ("all by swing, top tenth, 30 places", dict(size=vb, slots=30, buy=.9)), ("all by swing, top tenth, 40 places", dict(size=vb, slots=40, buy=.9)), ("all by swing, top tenth, sell .4, 40", dict(size=vb, slots=40, buy=.9, sell=.4))):
            row(W, nm + ", bills", sized(**dict(k)), rate=rt)
        for nm, w, k in (("bond-like 20 x 5%, out in the funds' storm", wb, dict(mask=bl)), ("bond-like 20 x 5%, no buys in the storm", wb, dict(mask=bl, leave=False)), ("bond-like by swing 30, out in the storm", wb, dict(mask=bl, size=vb, slots=30)), ("all by swing 40 top tenth, out in the storm", wa, dict(size=vb, slots=40, buy=.9)), ("all by swing 40 top tenth, no buys in storm", wa, dict(size=vb, slots=40, buy=.9, leave=False))):
            for c in (-.59, -1.18): row(W, f"{nm} ({c})", sized(regime=w > c, **dict(k)), rate=rt)
        for d in (1, 2): row(W, f"all by swing 40 top tenth, {d} buys a day", sized(size=vb, slots=40, buy=.9, per_day=d), rate=rt); row(W, f"bond-like 20 x 5% top tenth, {d} buys a day", sized(mask=bl, buy=.9, per_day=d), rate=rt)
    if part == "time":
        Z = W.Z; Zs = dict(Z); Zs["N"] = Z["N"].ffill(limit=5).shift(1); Zs["G"] = (Z["P"] / Zs["N"] - 1).where(Z["G"].notna()); s1 = -L.gapz(Zs["G"], 60); s0 = -L.gapz(Z["G"], 60); mk = W.peer.pct_change().fillna(0); beta = 1.0
        for nm, sc in (("simple gap Z 60, today's worth", s0), ("simple gap Z 60, yesterday's worth", s1), ("simple gap Z 250, today's worth", -L.gapz(Z["G"], 250)), ("simple gap Z 250, yesterday's worth", -L.gapz(Zs["G"], 250))): row(W, nm, [W.engine(score=sc, mask=bl)], rate=rt)
        for nm, v in (("score of yesterday, bought next open", 1), ("score of two days ago", 2)): row(W, "both, " + nm, [W.engine(score=W.score["both"].shift(v), mask=bl)], rate=rt)
    if part == "luck":
        from concurrent.futures import ProcessPoolExecutor
        for nm, m, k in (("bond-like 20 x 5%", bl, dict(mask=bl)), ("all by swing 40 top tenth", allf, dict(size=vb, slots=40, buy=.9))):
            e, i, t = row(W, nm, sized(**dict(k)), rate=rt); p = [B.perf(e, a, b) for _, a, b in B.E]
            with ProcessPoolExecutor(4) as ex: R = list(ex.map(_rb, [(t, m, 25, 100 + q, rt) for q in range(4)]))
            G = np.vstack([r[0] for r in R]); D = np.vstack([r[1] for r in R]); print("   100 random books: middle " + "  ".join(f"{n} {100*np.median(G[:, z]):+.1f}/{100*np.median(D[:, z]):.1f} (best tenth from {100*np.quantile(G[:, z], .9):+.1f}); beaten {100*(G[:, z] < p[z]['g']).mean():.0f}%" for z, (n, _, _) in enumerate(B.E)))
