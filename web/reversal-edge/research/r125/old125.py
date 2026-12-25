"""Round 125: the January rebound with prices only.   python3 old125.py known   (2005/06-2025/26, years already open)      python3 old125.py old   (1989/90-2004/05, once, only if step 1 holds)"""
import os, sys, json, glob, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, x)) for x in ("../r114",)]
import fetch114 as F
BASE = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); DATA = os.path.join(BASE, "r114", "cef", "price"); KIND = ("bond", "muni", "preferred"); GROUP = {s: g for g, v in list(F.L.items())[::-1] for s in v.split()}
ERA = {"known": (2005, 2025), "old": (1989, 2004)}


REAL = {("PFD", "2008-10-13")}                                     # checked by hand in round 114: a real one-day move
UNITS = {"DHY"}                                                      # its payouts are in the units of 2026 (ten times too large on old prices): left out in the old years
RATIO = np.log([2, 3, 4, 5, 6, 8, 10, 20])


def mend(d, s, told=None):
    """units only (addendum A). A one-day move of the close by a factor of 1.7 or more is no market move for a fund of bonds: back within two sessions = a wrong print, left out; near a whole ratio = a split that Yahoo did not carry back, the days before are put on the new footing."""
    d = d.copy(); d["k"] = 1.                                    # k: what a day's payout share must be multiplied with (payouts already in new units on old prices)
    for _ in range(12):
        x = np.log(d.close.values); j = [k for k in np.flatnonzero(np.abs(np.diff(x)) > np.log(1.7)) + 1 if (s, str(d.index[k].date())) not in REAL]
        if not j: break
        k = j[-1]; m = x[k] - x[k - 1]; back = [q for q in (1, 2) if k + q < len(x) and abs(x[k + q] - x[k - 1]) < .15]
        if back: d = d.drop(d.index[k:k + back[0]]); told is not None and told.append((s, str(d.index[k - 1].date()), "wrong print after this day, left out")); continue
        r = RATIO[np.abs(RATIO - abs(m)).argmin()]
        if abs(r - abs(m)) > .15: told is not None and told.append((s, str(d.index[k].date()), f"factor {np.exp(m):.2f}: neither, fund left out before this day")); d = d.iloc[k:]; continue
        f = np.exp(np.sign(m) * r); d.iloc[:k, [d.columns.get_loc(c) for c in ("close", "adjclose")]] *= f; d.iloc[:k, d.columns.get_loc("k")] *= min(f, 1 / f); told is not None and told.append((s, str(d.index[k].date()), f"split, factor {f:.3g}"))
    return d


def load(first, last, told=None):
    """prices of the era only: closes, closes with payouts in (a day's payout above 10% is left out), volumes. Nothing after February of the last turn is read, nothing before the year before the first."""
    a, b = f"{first-1}-06-01", f"{last+1}-03-10"; P, A, V = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(DATA, "*.csv"))):
        s = os.path.basename(f)[:-4]
        if GROUP.get(s) not in KIND or (s in UNITS and last < 2005): continue
        d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); d = mend(d[d.close > 0].loc[a:b], s, told)
        if len(d) < 260: continue
        rp = d.close.pct_change(); pay = (d.adjclose.pct_change() - rp).fillna(0) * d.k; pay[(pay < 2e-4) | (pay > .10)] = 0; P[s] = d.close; A[s] = (1 + rp.fillna(0) + pay).cumprod(); V[s] = d.volume
    P, A, V = [pd.DataFrame(x) for x in (P, A, V)]; days = P.index[P.notna().sum(1) >= .5 * P.notna().sum(1).rolling(60, min_periods=1).median()]              # New York sessions: days on which at least half of the funds have a price
    return P.reindex(days), A.reindex(days), V.reindex(days)


class Old:
    def __init__(s, era):
        s.first, s.last = ERA[era]; P, A, V = load(s.first, s.last); s.d = P.index; s.names = np.array(P.columns); s.kind = np.array([GROUP[x] for x in s.names]); m = P.rolling(250, min_periods=240).mean(); sd = P.rolling(250, min_periods=240).std(); s.z = ((P - m) / sd.clip(lower=.01)).values
        s.el = (P.notna() & (P.rolling(250, min_periods=1).count() >= 240) & (P >= 2) & ((V.fillna(0) > 0).rolling(60, min_periods=40).mean() >= .8)).values & np.isfinite(s.z); s.P = P.ffill(limit=5).values; s.A = A.ffill(limit=10).values; s.ends = np.flatnonzero(np.r_[s.d.to_period("M")[1:] != s.d.to_period("M")[:-1], False]); s.m = s.d.to_period("M")


def event(D, i, side=.002, late=0, pay=True, everyone=False, only=None):
    """i = number of the month end. Signal on the fifth-last session, in at the next close, out at the close of the first session after the next month's end."""
    e = D.ends[i]; t = e - 4; p0 = D.ends[i - 12] if D.m[e].month == 12 else t - 247
    if p0 < 0 or i + 1 >= len(D.ends): return None
    a, b = t + 1 + late, D.ends[i + 1] + 1 + late
    if b >= len(D.d): return None
    ok = D.el[t] & (np.isin(D.kind, only) if only else True); al = np.flatnonzero(ok & np.isfinite(D.P[p0])); c = al if everyone else al[D.P[t, al] < D.P[p0, al]]
    if len(al) < 8: return None
    n = len(al) if everyone else int(np.clip(round(.3 * len(al)), 8, 40)); q = c[np.argsort(D.z[t, c], kind="stable")][:n]; X = D.A if pay else D.P
    if not len(q): return dict(t=D.d[t], a=D.d[a], b=D.d[b], year=D.d[t].year, n=0, can=len(al), net=0., low=0., pick=[])      # no fund fell: nothing is bought, the pot earns nothing
    w = X[a:b + 1, q] / X[a, q]; w = pd.DataFrame(w).ffill().values; path = w.mean(1) * (1 - side) / (1 + side); return dict(t=D.d[t], a=D.d[a], b=D.d[b], year=D.d[t].year, n=len(q), can=len(al), net=float(path[-1] - 1), low=float(min(0, path.min() - 1)), pick=[str(x) for x in D.names[q]])


def turns(D, **k): return pd.DataFrame([v for i in range(12, len(D.ends)) if D.m[D.ends[i]].month == 12 and D.first <= D.d[D.ends[i]].year <= D.last for v in [event(D, i, **k)] if v])
def others(D, **k): return pd.DataFrame([v for i in range(12, len(D.ends)) if D.m[D.ends[i]].month != 12 and D.first <= D.d[D.ends[i]].year <= D.last for v in [event(D, i, **k)] if v and v["n"]])
def t_(x): x = np.asarray(x, float); return x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
def welch(a, b): a, b = np.asarray(a, float), np.asarray(b, float); return a.mean() - b.mean(), (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
def say(x): return f"{100*x.net.mean():+.2f}% (above 0 in {(x.net > 0).sum()} of {len(x)}, worst {100*x.net.min():+.1f}%, middle {100*x.net.median():+.2f}%)"


if __name__ == "__main__":
    era = sys.argv[1]; bill = pd.read_csv(os.path.join(BASE, "r107", "bench", "IRX.csv"), index_col=0, parse_dates=True).close; bill = bill[bill > -1]
    if era == "old": assert json.load(open(os.path.join(HERE, "known125.json")))["step1"], "step 1 has not held: the old years stay closed"
    D = Old(era); Y = turns(D); H = others(D); paid = np.array([bill.loc[:v.a].iloc[-1] / 100 * (v.b - v.a).days / 365 for v in Y.itertuples()]); ex = Y.net.values - paid
    print(f"{'turn':9s}{'bought':>12s}{'sold':>12s}{'funds':>7s}{'of':>5s}{'after 0.4% costs':>18s}{'lowest on the way':>19s}{'bills paid':>12s}")
    for v, b in zip(Y.itertuples(), paid): print(f"{v.year}/{str(v.year+1)[2:]:4s}{str(v.a.date()):>12s}{str(v.b.date()):>12s}{v.n:7d}{v.can:5d}{100*v.net:+18.2f}{100*v.low:+19.1f}{100*b:+12.2f}")
    d, t = welch(Y.net, H.net); print("\nall turns " + say(Y) + f", deepest point on the way {100*Y.low.min():+.1f}% ({int(Y.year[Y.low.idxmin()])})"); print("the same choice in the other eleven months " + say(H) + f" | difference {100*d:+.2f} points, t {t:+.1f}"); print(f"after bills {100*ex.mean():+.2f}%, t {t_(ex):+.1f}")
    O = dict(era=era, mean=float(Y.net.mean()), up=int((Y.net > 0).sum()), n=len(Y), worst=float(Y.net.min()), low=float(Y.low.min()), others=float(H.net.mean()), diff=[d, t], bills=[float(ex.mean()), float(t_(ex))], turns={int(v.year): [round(v.net, 4), round(v.low, 4), v.n, v.can] for v in Y.itertuples()})
    if era == "known": O["step1"] = bool(Y.net.mean() >= .022); print("step 1:", "HOLDS" if O["step1"] else "FAILS", f"(needs +2.2% or more, the real rule made +3.68%); last 7 turns {100*Y.net.tail(7).mean():+.2f}% against +2.30%")
    else:
        L1 = Y.net.mean() >= .01 and (Y.net > 0).sum() >= 11; L2 = d > 0 and t >= 2; L3 = ex.mean() > 0 and t_(ex) >= 2; O["lines"] = [bool(L1), bool(L2), bool(L3)]; print("line 1:", "HOLDS" if L1 else "FAILS", "| line 2:", "HOLDS" if L2 else "FAILS", "| line 3:", "HOLDS" if L3 else "FAILS"); e = Y[Y.year <= 1999]; print(f"the {len(e)} turns before 2001: " + say(e))
    for nm, k in {"costs 0.8%": dict(side=.004), "costs 1.2%": dict(side=.006), "one day later": dict(late=1), "without payouts": dict(pay=False), "all usable funds": dict(everyone=True), "municipal funds only": dict(only=["muni"]), "bond funds only": dict(only=["bond"])}.items():
        x, h = turns(D, **k), others(D, **k); O[nm] = float(x.net.mean()); print(f"  {nm:22s} " + say(x) + f" | other months {100*h.net.mean():+.2f}%")
    # the evening knows nothing of later days: prices cut there give the same funds
    ok = 0
    for i in [i for i in range(12, len(D.ends)) if D.m[D.ends[i]].month == 12 and D.first <= D.d[D.ends[i]].year <= D.last][::5]:
        t0 = D.ends[i] - 4; C = Old.__new__(Old); C.__dict__.update(D.__dict__); P, A, V = load(D.first, D.last); P, V = P.loc[:D.d[t0]], V.loc[:D.d[t0]]; m = P.rolling(250, min_periods=240).mean().iloc[-1]; sd = P.rolling(250, min_periods=240).std().iloc[-1]; z = (P.iloc[-1] - m) / sd.clip(lower=.01); el = P.iloc[-1].notna() & (P.iloc[-250:].notna().sum() >= 240) & (P.iloc[-1] >= 2) & ((V.iloc[-60:].fillna(0) > 0).mean() >= .8) & np.isfinite(z)
        pe = P.ffill(limit=5).loc[:f"{D.d[t0].year-1}-12-31"].iloc[-1]; al = [s for s in P.columns if el[s] and np.isfinite(pe[s])]; c = [s for s in al if P.iloc[-1][s] < pe[s]]; n = int(np.clip(round(.3 * len(al)), 8, 40)); q = sorted(c, key=lambda s: z[s])[:n]; v = event(D, i); ok += set(q) == set(v["pick"])
        print(f"  cut on the evening of {D.d[t0].date()}: the same funds" if set(q) == set(v["pick"]) else f"  cut on {D.d[t0].date()}: DIFFERENT {set(q) ^ set(v['pick'])}")
    json.dump(O, open(os.path.join(HERE, f"{era}125.json"), "w"), indent=0)
