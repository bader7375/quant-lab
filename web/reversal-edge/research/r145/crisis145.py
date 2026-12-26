"""Round 145, the head of research's condition: the one common wind must first survive 2008 and 2009 (practice years; nothing after 2009 is used for them).
The tie r (how much of a surprise all shares share) is learned from the evenings up to the end of 2007 only: 1994-2004 (the old table of round 136) and 2006-07. The chance tables hold every result known before each quarter, old years included.
Dies if in any kind of book the loss named for 5 of 100 evenings is passed on more than 10 of 100 evenings of 2008-09, or as often as when every share stands alone.
python3 crisis145.py wind       -> crisis145.json
python3 crisis145.py crash      how far does a share follow when the average share falls or rises: 2000-04 and 2006-19 -> crash145.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wind145 as W
from wind145 import N, S2, F, norm, HZ, BOOKS, BINS, NB, SIM, LO, HI_
import pickle


def two():
    """the old years (formula A of 1994-2004, taught on what came before) and the newer ones (2006-19, taught from 2005 on)."""
    Do = N.Data(S2.OLD); f = f"{S2.OLD}/book.pkl"; q = pickle.load(open(f, "rb")); Bo = S2.Book.__new__(S2.Book); Bo.__dict__ = dict({k: v for k, v in q.items() if k not in ("D", "H")}, D=Do, H={}); Bo.ev = np.unique(Do.ti); Bo.row = np.searchsorted(Bo.ev, Do.ti); assert len(Bo.sig[21]) == len(Do.ti)
    D = N.Data(); assert D.dates[-1] <= pd.Timestamp("2019-12-31"); return Do, Bo, D, W.L4.formula(D, range(2006, 2020))          # made once, kept in the work folder


def table(Bo, B, h, t0):
    """like S2.Book.table, with the old years' results added."""
    C = Bo.counts(h, "busy").sum(0) + B.counts(h, "busy")[B.ev <= t0 - N.GAP].sum(0); every = C.sum((0, 1)); T = np.empty((2, len(S2.LEVELS), NB + 1))
    for i in range(2):
        for j in range(len(S2.LEVELS)): c = C[i, j] if C[i, j].sum() >= 500 else C[:, j].sum(0) if C[:, j].sum() >= 500 else every; T[i, j] = np.r_[0, np.cumsum(c)] / c.sum()
    return T


def tie(D, B, h, get, first_year, last_year):
    """evening by evening: the shared part of the surprise."""
    s, p, R = B.sig[h], B.p[h], D.z[f"R{h}"].astype(float); ok = np.isfinite(s) & np.isfinite(R) & (R > -1) & D.busy & (D.year >= first_year) & (D.year <= last_year); o = {}; per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; tab = {}
    for t in np.unique(D.ti[ok]):
        j = np.flatnonzero(ok & (D.ti == t))
        if len(j) < 50: continue
        q = per[t]
        if q not in tab: tab[q] = get(h, first[q])
        z = np.log1p(R[j]) / (np.exp(s[j]) * np.sqrt(h)); g = norm.ppf(W.places(W.cdfs(tab[q], p[j], s[j]), z)); o[t] = g.mean() ** 2 - g.var() / len(g)
    return pd.Series(o)


def wind():
    t0 = time.time(); Do, Bo, D, B = two(); print(f"two tables, {time.time()-t0:.0f} s", flush=True); O = dict(r={}, books={}); ok_all = True
    for h in HZ:
        lag = int(np.ceil(h / 5)) + 1; a = tie(Do, Bo, h, lambda h, t0: Bo.table(h, t0, 99, "busy"), 1996, 2004); b = tie(D, B, h, lambda h, t0: table(Bo, B, h, t0), 2006, 2007); a, b = a.iloc[:-lag], b.iloc[:-lag]; r = float(np.clip(np.r_[a.values, b.values].mean(), LO, HI_)); c = tie(D, B, h, lambda h, t0: table(Bo, B, h, t0), 2008, 2009); O["r"][h] = dict(used=round(r, 3), old=round(float(a.mean()), 3), y2006_07=round(float(b.mean()), 3), came_2008_09=round(float(c.mean()), 3))
        rng = np.random.default_rng(145 + h); s, p, R = B.sig[h], B.p[h], D.z[f"R{h}"].astype(float); ok = np.isfinite(s) & np.isfinite(R) & (R > -1) & D.busy & (D.year >= 2008) & (D.year <= 2009); per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; tab = {}; res = {k[0]: [] for k in BOOKS}; w = np.exp(s) * np.sqrt(h)
        for t in np.unique(D.ti[ok]):
            ja = np.flatnonzero(ok & (D.ti == t))
            if len(ja) < 50: continue
            q = per[t]
            if q not in tab: tab[q] = table(Bo, B, h, first[q])
            o = np.argsort(s[ja])
            for nm, m, who, dist, nput in BOOKS:
                j = ja[o[:m]] if who == "safe" else ja[o[-m:]] if who == "wild" else rng.choice(ja, m, replace=False); C = W.cdfs(tab[q], p[j], s[j]); put = np.arange(m) < nput; K = np.array([np.exp(np.interp(.10, C[i] + np.arange(len(BINS)) * 1e-12, BINS) * w[j[i]]) for i in range(m)]) if dist == 90 else np.where(put, 1 - dist, 1 + dist)
                real = float(W.pay(1 + R[j], K, put).mean()); one = rng.standard_normal((SIM, 1)); own = rng.standard_normal((SIM, m)); v = []
                for rr in (r, 0.): L = W.pay(W.ends(C, w[j], norm.cdf(np.sqrt(rr) * one + np.sqrt(1 - rr) * own)), K, put).mean(1); v += [float(np.quantile(L, .95)), float(np.quantile(L, .99)), float(L.mean())]
                res[nm].append([D.year[j[0]], real] + v)
        print(f"{h} sessions: the tie {O['r'][h]} | {time.time()-t0:.0f} s", flush=True)
        for nm, v in res.items():
            x = np.array(v); f = lambda y, c: round(100 * float((x[y, 1] > x[y, c] + 1e-12).mean()), 1); al = np.ones(len(x), bool); y8, y9 = x[:, 0] == 2008, x[:, 0] == 2009; O["books"][f"{h}|{nm}"] = d = dict(evenings=len(x), came=round(100 * float(x[:, 1].mean()), 2), said=round(100 * float(x[:, 4].mean()), 2), limit95=round(100 * float(x[:, 2].mean()), 1), over95=f(al, 2), y2008=f(y8, 2), y2009=f(y9, 2), over99=f(al, 3), alone95=f(al, 5), worst=round(100 * float(x[:, 1].max()), 1)); print(f"   {nm:38s} loss came {d['came']:.2f} (said {d['said']:.2f}), limit {d['limit95']:.1f}, passed on {d['over95']} of 100 evenings (2008: {d['y2008']}, 2009: {d['y2009']}), limit for 99 passed {d['over99']}, each alone {d['alone95']}, worst {d['worst']}")
    print("\nby kind of book, average of the four times:")
    for nm in (k[0] for k in BOOKS): a = np.mean([O["books"][f"{h}|{nm}"]["over95"] for h in HZ]); c = np.mean([O["books"][f"{h}|{nm}"]["alone95"] for h in HZ]); good = bool(a <= 10 and a < c); ok_all &= good; O.setdefault("verdict", {})[nm] = [round(float(a), 1), round(float(c), 1), good]; print(f"  {nm:38s} passed on {a:.1f} of 100 evenings, each alone {c:.1f} -> {'stays' if good else 'DIES'}")
    O["stays"] = bool(ok_all); print("THE IDEA", "STAYS" if ok_all else "DIES"); json.dump(O, open(os.path.join(HERE, "crisis145.json"), "w"), indent=1)


def crash():
    t0 = time.time(); Do, Bo, D, B = two(); T = pd.concat([W.crash(Do, Bo, range(2000, 2005)), W.crash(D, B, range(2006, 2020))]); print(f"{len(T)} rows, {time.time()-t0:.0f} s"); O = W.crash_say(T, {"2000-04": (2000, 2004), "2006-09": (2006, 2009), "2010-19": (2010, 2019), "2000-19": (2000, 2019)}); json.dump(O, open(os.path.join(HERE, "crash145.json"), "w"), indent=1)


if __name__ == "__main__": dict(wind=wind, crash=crash)[sys.argv[1]]()
