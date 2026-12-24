"""Round 108, step 4 (opened US data, 2004-26): how much of the result hangs on things the exam could not see?
 - failed companies put back in the list (the 11 that Yahoo still has: Fannie Mae, Freddie Mac, First Republic, Luckin, Big Lots, Canoo, Maxeon, Sunworks, Athersys, Arrival, Electric Last Mile, Spirit);
 - random bankruptcies: some trades end at zero;
 - only the largest shares (by money traded a day at that time);
 - trades at the next CLOSE instead of the next open; only the own market as weather gauge (both are needed for the old years, where opens are missing and world funds do not exist)."""
import lab108 as L, data107 as D, strict107 as ST2, clean107 as CL, pool107 as P, final107 as F7, numpy as np, pandas as pd, os, sys, glob, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
GR = "FNMA FMCC FRCB LKNCY BIGGQ GOEVQ MAXNQ SUNWQ ATHXQ ARVLF ELMSQ FLYYQ".split(); HALF = dict(w=.025, w2=.0125)


def panel(extra=(), minval=20e6, top=None, minage=250, wait=250, start="2002-01-01", end=None):
    """data107.us_panel with extra files, another money line, or only the 'top' most traded shares of each day."""
    E = {}; B = {}
    for f in sorted(glob.glob(os.path.join(D.ST, "us", "*.csv"))) + [os.path.join(D.ST, "dead", s + ".csv") for s in extra]:
        s = os.path.basename(f)[:-4]
        if s in D.DROP: continue
        d = CL.read(f).loc[start:end]; d = d.loc[D.BAD[s]:] if s in D.BAD else d
        if len(d) < 60: continue
        k, _ = CL.fix(d); _, B[s] = ST2.jumps(d.close * k, clean=True); E[s] = pd.DataFrame(dict(o=d.open * k, h=d.high * k, l=d.low * k, c=d.close * k, v=d.volume, val=d.volume * d.close))
    idx = E["IBM"].index; al = lambda q: pd.DataFrame({s: E[s][q] for s in E}).reindex(idx).astype("float32" if q in "hlv" else float); C, O, H, Lo, V, X = (al(q) for q in ("c", "o", "h", "l", "v", "val")); O = O.where((O > 0) & ((O / C - 1).abs() < .6), C)
    med = X.fillna(0).rolling(60, min_periods=40).median(); el = C.notna() & (C.notna().cumsum() >= minage) & (med >= minval) & (V > 0) & ~(pd.DataFrame(B).reindex(idx, fill_value=False).fillna(False).astype(float).rolling(wait, min_periods=1).max() > 0)
    if top: el = el & (med.where(el).rank(axis=1, ascending=False) <= top)
    return P.readings(C, O, pd.DataFrame(np.fmax(H, np.fmax(O, C)), idx, C.columns), pd.DataFrame(np.fmin(Lo.where(Lo > 0), np.fmin(O, C)), idx, C.columns), V, el)


def one(a):
    nm, X, kw, mode = a; W = P.World(["us"], {"us": X}); G = F7.gate(W, D.gauge())
    if "own" in mode: G = np.full((len(W.dates), 1), 9.)
    if "close" in mode: W.pan["Of"] = W.pan["Cf"]
    r = W.go(L.book(W, G, **kw)); n = len(W.names); return L.line(nm, *([r[0], r[2], r[1]])), [(W.names[t.j], str(W.dates[t.d1].date()), t.net, t.k) for t in r[2].itertuples() if W.names[t.j][3:] in GR], r, W.dates


def deaths(r, dates, p, seed, k=1):
    """some trades of half k end at zero: the loss is taken on the day the trade would have ended."""
    eq, inv, tr = r; g = np.random.default_rng(seed); e = eq.pct_change(fill_method=None).fillna(0).values.copy(); T = len(e)
    hit = tr[(tr.k == k) & (g.random(len(tr)) < p)]
    for a in hit.itertuples(): e[a.xo if a.xo > 0 else T - 1] -= a.w * (1 + a.net) * eq.values[max(a.d1 - 1, 0)] / eq.values[max((a.xo if a.xo > 0 else T - 1) - 1, 0)] if np.isfinite(eq.values[max(a.d1 - 1, 0)]) else 0.
    return pd.Series((1 + e).cumprod(), eq.index).where(eq.notna())


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: base, gr, t200, t400 = [f.result() for f in (ex.submit(panel), ex.submit(panel, GR), ex.submit(panel, (), 20e6, 200), ex.submit(panel, (), 20e6, 400))]
    J = [("THE RULE", base, {}, ""), ("half the size", base, HALF, ""), ("with the 12 failed companies put back", gr, {}, ""), ("half the size, failed companies put back", gr, HALF, ""), ("only the 200 most traded shares", t200, {}, ""), ("only the 400 most traded shares", t400, {}, ""), ("half the size, 200 most traded", t200, HALF, ""), ("own market as the only gauge", base, {}, "own"), ("trades at the next close", base, {}, "close"), ("next close, own gauge", base, {}, "own close"), ("half the size, next close, own gauge", base, HALF, "own close")]
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex: R = list(ex.map(one, J))
    print(" " * 58 + " ".join(f"{e[0]:>10s}" for e in L.ERAS)); print("\n".join(x[0] for x in R)); print("trades in the failed companies: " + "; ".join(f"{a[3:]} {b} {100*n:+.0f}% ({'bad' if k else 'calm'} half)" for a, b, n, k in R[2][1]))
    for i, nm in ((0, "THE RULE"), (1, "half the size")):
        for k, p in ((1, .005), (1, .01), (1, .02), (0, .001), (0, .002)):
            q = [L.measure(deaths(R[i][2], R[i][3], p, z, k)) for z in range(40)]; g = np.array([x[0]["04-26"]["g"] for x in q]); d = np.array([x[0]["04-26"]["dd"] for x in q]); print(f"{nm}, {'bad' if k else 'calm'} half: {100*p:.1f}% of the trades end at zero (40 draws): growth 2004-26 middle {100*np.median(g):+.1f}% (worst draw {100*g.min():+.1f}%), worst fall middle {100*np.median(d):.1f}% (worst draw {100*d.max():.1f}%)")
