"""Round 129, for the picture in the terminal (information only, years already open): what a holder had around the true dividend date D*, payout included, minus what the average share of the same market gave.  Opening prices, the purchase (open of D-7) = 0, before costs, so the point at D* is the gain of the trade over the market plus the 0.4% costs.
R128_OPEN=1 R121_OPEN=1 python3 path129.py   ->  path129.json"""
import os, sys, json, numpy as np, pandas as pd; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r128")); import lib128 as L, yearly129 as Y, redate129 as R
LO, HI = -15, 10


def paths(P, T):
    """share minus market at each open D-15 .. D+10, both 0 at the open of D-7; a broken price or a day outside the data leaves a gap"""
    n = len(P["d"]); k = np.arange(LO, HI + 1); at = T.i.values[:, None] + k; ok = (at >= 0) & (at < n); at = np.clip(at, 0, n - 1); j = T.j.values[:, None]; b = [-7 - LO]; o, m = P["O"][at, j], P["cum"][at]; v = o / o[:, b] - np.exp(m - m[:, b]); ok &= np.isfinite(v)
    bad = np.array([[P["jump"][min(a, b):max(a, b) + 1, z].any() for b in row] for a, row, z in zip(T.i.values - 7, at, T.j.values)]); return np.where(ok & ~bad, v, np.nan)


if __name__ == "__main__":
    assert L.OPEN; A, V = {}, {}
    for m in ("saudi", "kuwait", "qatar", "dubai"):
        P = L.saudi() if m == "saudi" else L.gulf(m); f = (3, 1) if m == "saudi" else (2, 1); _, E = Y.yearly(P, f, (6, 30)); E = E[(E.date >= ("2013" if m == "saudi" else "2010")) & (E.i + 5 < len(P["d"]))]; P2, E2 = R.recount(P, E); T = L.trade(P2, E2, 7, 0); A[m], V[m] = T, paths(P2, T)
    o = {"k": list(range(LO, HI + 1)), "n": {}, "all": {}, "since20": {}, "trades": {}}; G = ("kuwait", "qatar", "dubai"); T = {**A, "gulf": pd.concat([A[m] for m in G])}; W = {**V, "gulf": np.vstack([V[m] for m in G])}
    for m in ("saudi", "gulf") + G:
        t, v = T[m], W[m]; new = (t.date >= "2020").values; o["all"][m] = [round(100 * float(x), 2) for x in np.nanmean(v, 0)]; o["since20"][m] = [round(100 * float(x), 2) for x in np.nanmean(v[new], 0)]
        o["n"][m] = [len(t), int(new.sum())]; o["trades"][m] = {q: [len(z), round(100 * z.r.mean(), 2), round(100 * float((z.r > 0).mean())), round(100 * z.x.mean(), 2), round(float(L.tw(z)), 1), round(len(z) / yr, 1)] for q, z, yr in (("all", t, 13.98 if m == "saudi" else 16.98), ("since20", t[new], 6.98))}
        print(f"{m:7s} {o['trades'][m]}\n   all     " + " ".join(f"{x:+.2f}" for x in o["all"][m]) + "\n   from 20 " + " ".join(f"{x:+.2f}" for x in o["since20"][m]))
    json.dump(o, open(os.path.join(HERE, "path129.json"), "w"), separators=(",", ":"))
