"""Round 120: the picker followed each January with past years only.   R114_OPEN=1 python3 promise120.py"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r114")); import lib114 as L, books114 as B, explore114d as D4
P = [("10-19", "2010-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("10-26", "2010-01-01", "2026-12-23")]


def engines():
    R = pickle.load(open(os.path.join(L.BASE, "r114", "rule_open.pkl"), "rb")); bill = R["bill"]; po = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); SA = pickle.load(open(os.path.join(L.BASE, "r107", "saudi_long109.pkl"), "rb")); br = pickle.load(open(os.path.join(L.BASE, "r114", "brake118.pkl"), "rb"))["R"]
    E = {"A": SA["A"], "L50": SA["L50"], "L75": SA["L75"], **{f"R{k}": D4.pot(*po[(l, .002, 0)][:2], bl=bill) for k, l in ((1, "8 x 5% + 20 x 2.5%"), (1.5, "8 x 7.5% + 20 x 3.75%"), (2, "8 x 10% + 20 x 5%"))}, "D2.5": br[("none", 0, .025)][0], "D5": br[("none", 0, .05)][0]}
    X = pd.concat({k: v.dropna().loc["2004-12-30":] for k, v in E.items()}, axis=1, sort=True).ffill().loc["2004-12-30":"2026-12-23"]; X = X.bfill(); assert X.index[0].year == 2004 and X.notna().all().all() and (X.iloc[:6].max() / X.iloc[:6].min() < 1.02).all(); return X / X.iloc[0]


def yearly(X):
    """for every engine its path inside each year, from 1 at the last day of the year before; a mix is a weighted sum of these paths because shares are set back each January."""
    o = {}
    for y in range(2005, 2027): i = np.flatnonzero(X.index.year == y); assert i[0] > 0; o[y] = (X.values[i] / X.values[i[0] - 1], X.index[i])
    return o


def perf(p, d, a, b):
    s = pd.Series(p, d); q = s.loc[a:b]; k = s.index.get_loc(q.index[0]); q = s.iloc[max(0, k - 1):s.index.get_loc(q.index[-1]) + 1]; yr = (q.index[-1] - q.index[0]).days / 365.25; return (q.iloc[-1] / q.iloc[0]) ** (1 / yr) - 1, float((1 - q / q.cummax()).max())


if __name__ == "__main__":
    t0 = time.time(); X = engines(); cols = list(X.columns); Y = yearly(X); G = np.arange(0, 11) / 10; mixes = {}
    for s in ("A", "L50", "L75"):
        for k in ("R1", "R1.5", "R2"):
            for ws in G:
                for wr in G:
                    if ws + wr > 1.0001: continue
                    wd = round(1 - ws - wr, 1)
                    for d in (("D2.5",) if wd < .05 else ("D2.5", "D5")):
                        w = np.zeros(len(cols)); w[cols.index(s)] += ws; w[cols.index(k)] += wr; w[cols.index(d)] += wd; key = tuple(np.round(w, 2)); mixes[key] = (s if ws else "-", ws, k if wr else "-", wr, d if wd else "-", wd)
    W = np.array(list(mixes)); two = np.array([mixes[tuple(w)][5] == 0 for w in np.round(W, 2)]); print(len(W), "mixes,", int(two.sum()), "of them with two pots", f"{time.time()-t0:.0f}s"); T = {y: Y[y][0] @ W.T for y in Y}                      # year -> days x mixes, from 1
    lev = {}; pk = np.ones(len(W)); v = np.ones(len(W)); dd = np.zeros(len(W)); past = {}                       # growth and worst fall up to the end of each year
    for y in range(2005, 2027):
        q = v * T[y]; m = np.maximum(np.maximum.accumulate(q, 0), pk); dd = np.maximum(dd, (1 - q / m).max(0)); pk = m[-1]; v = q[-1]; past[y] = (v ** (1 / (y - 2004)) - 1, dd.copy())
    for w_, nm in (([1, 0, 0, 0, 0, 0, 0, 0], "A"), ([0, 0, 0, 0, 0, 0, 1, 0], "D2.5"), ([0, .5, 0, 0, .5, 0, 0, 0], "half L50, half R1.5")): i = int(np.abs(W - np.array(w_)).sum(1).argmin()); print(f"check, {nm}: growth 2005-26 {100*past[2026][0][i]:.1f}, worst fall {100*past[2026][1][i]:.1f}")
    days = np.concatenate([Y[y][1] for y in range(2010, 2027)]); d0 = pd.DatetimeIndex([X.index[X.index < "2010-01-01"][-1]]).append(pd.DatetimeIndex(days)); O = {}
    def follow(lim, ok, margin=1.):
        p = [np.ones(1)]; c = {}
        for y in range(2010, 2027): g, f_ = past[y - 1]; z = ok & (f_ <= lim * margin); i = int(np.where(z, g, -9).argmax()) if z.any() else int(np.where(ok, f_, 9).argmin()); c[y] = mixes[tuple(np.round(W[i], 2))]; p.append(p[-1][-1] * T[y][:, i])
        return np.concatenate(p), c
    al = np.ones(len(W), bool); print(f"\n{'asked for a fall of at most':46s}" + "".join(f"{n:>13s}" for n, *_ in P) + "   growth a year / worst fall")
    for nm, ok in (("two pots", two), ("three pots", al)):
        for mg in (1., .8, .67):
            for lim in (.08, .10, .12, .15, .20, .25):
                p, c = follow(lim, ok, mg); r = [perf(p, d0, a, b) for _, a, b in P]; O[f"{nm}|{mg}|{lim}"] = dict(perf=[[round(float(x), 4) for x in q] for q in r], choices={y: list(v) for y, v in c.items()}); print(f"{nm + f', limit {100*lim:.0f}%' + ('' if mg == 1 else f', past at most {100*mg:.0f}% of it'):46s}" + "".join(f"{100*g:+7.1f}/{100*f_:4.1f} " for g, f_ in r) + ("   " + "; ".join(f"{y}: {v[0]} {100*v[1]:.0f}, {v[2]} {100*v[3]:.0f}, {v[4]} {100*v[5]:.0f}" for y, v in c.items() if y in (2010, 2015, 2020, 2026)) if mg == 1 else ""))
    print("\nthe best mix with hindsight (what the picker shows today), 2010-26:")
    for nm, ok in (("two pots", two), ("three pots", al)):
        for lim in (.10, .15, .20): g, f_ = past[2026]; i = int(np.where(ok & (f_ <= lim), g, -9).argmax()); p = np.concatenate([np.ones(1)] + [np.nan] * 0); q = [np.ones(1)]; [q.append(q[-1][-1] * T[y][:, i]) for y in range(2010, 2027)]; r = [perf(np.concatenate(q), d0, a, b) for _, a, b in P]; m = mixes[tuple(np.round(W[i], 2))]; O[f"hindsight|{nm}|{lim}"] = dict(perf=[[round(float(x), 4) for x in z] for z in r], mix=list(m)); print(f"{nm + f', limit {100*lim:.0f}%':46s}" + "".join(f"{100*a:+7.1f}/{100*b:4.1f} " for a, b in r) + f"   {m[0]} {100*m[1]:.0f}, {m[2]} {100*m[3]:.0f}, {m[4]} {100*m[5]:.0f}")
    q = lambda nm, lim, k: O[f"{nm}|1.0|{lim}"]["perf"][k]; r = lambda nm, lim, k: q(nm, lim, k)[0] / q(nm, lim, k)[1]; LM = (.10, .15, .20); z = [("1 two pots: worst fall at most a quarter above the limit (10, 15, 20%)", all(q("two pots", l, 3)[1] <= 1.25 * l for l in LM)), ("2 three pots: the same", all(q("three pots", l, 3)[1] <= 1.25 * l for l in LM)), ("3 three pots: more growth per point of fall, 2010-26 and 2020-26, in two of three limits each", all(sum(r("three pots", l, k) > r("two pots", l, k) for l in LM) >= 2 for k in (3, 1)))]
    print("\nLines"); [print(("HOLDS " if ok else "FAILS ") + nm) for nm, ok in z]; json.dump(O, open(os.path.join(HERE, "promise120.json"), "w"), indent=0); print(f"{time.time()-t0:.0f}s")
