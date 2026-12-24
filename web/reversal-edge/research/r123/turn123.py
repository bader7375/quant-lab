"""Round 123: the turn of the year in income funds.   python3 turn123.py   (14 turns, to January 2019)      R114_OPEN=1 python3 turn123.py   (all 21, only if step 1 holds)"""
import os, sys, json, pickle, time, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, x)) for x in ("../r114", "../r106")]
import lib114 as L
KIND = ("bond", "muni", "preferred"); FIRST = 2005; LAST = 2025 if L.OPEN else 2018


class Data:
    def __init__(s, end=None):
        Z = L.panel(end=end); s.Z = Z; s.d = Z["P"].index; s.names = np.array(Z["P"].columns); s.kind = np.isin([L.GROUP.get(x) for x in s.names], KIND); s.el = L.usable(Z).values & s.kind[None, :]; s.P = Z["P"].ffill().values; s.G = Z["G"].values; s.Gf = Z["G"].ffill(limit=5).values; s.z = L.gapz(Z["G"]).values
        s.O = Z["O"].bfill(limit=5).ffill().values; s.A = Z["A"].ffill().values; m = s.d.to_period("M"); s.ends = np.flatnonzero(np.r_[m[1:] != m[:-1], False]); s.m = m                       # last session of each month (the last, unfinished one is left out)


def choose(D, t, p0, n=40, fell=True, score=None):
    """what the evening of session t knows: all usable income funds, and the n that fell since session p0 and stand furthest below their own usual gap."""
    ok = D.el[t] & np.isfinite(D.z[t]); allf = np.flatnonzero(ok); c = np.flatnonzero(ok & (D.P[t] < D.P[p0])) if fell else allf; s = np.nan_to_num(D.z[t] if score is None else -score[t], nan=9e9); return allf, c[np.argsort(s[c], kind="stable")][:n]


def event(D, i, back=4, n=40, fell=True, score=None, late=0, side=.002, sell="end", rng=None):
    """i = number of the month end (index in D.ends). Signal `back` sessions before that month's last session."""
    e = D.ends[i]; t = e - back; ye = D.m[e].month == 12; p0 = D.ends[i - 12] if ye else t - 247; x = {"mid": D.ends[i] + 10, "end": D.ends[i + 1], "feb": D.ends[i + 2] if i + 2 < len(D.ends) else -9}[sell]; a, b = t + 1 + late, x + 1 + late
    if p0 < 0 or x < 0 or b >= len(D.d): return None
    allf, pick = choose(D, t, p0, n, fell, score); pick = rng.choice(allf, min(n, len(allf)), replace=False) if rng is not None else pick; assert np.isfinite(D.O[a, allf]).all() and np.isfinite(D.O[b, allf]).all()
    r = lambda q: D.O[b, q] / D.O[a, q] * (1 - side) / (1 + side) - 1; g = lambda q: np.log1p(D.Gf[x, q]) - np.log1p(D.G[t, q])
    if not len(pick): return dict(t=t, a=a, b=b, x=x, n=0, can=len(allf), net=0., gap=np.nan, allnet=float(r(allf).mean()) if len(allf) else np.nan, allgap=np.nan, pot=0., pick=pick)
    return dict(t=t, a=a, b=b, x=x, n=len(pick), can=len(allf), net=float(r(pick).mean()), gap=float(np.nanmean(g(pick))), allnet=float(r(allf).mean()), allgap=float(np.nanmean(g(allf))), pot=float(r(pick).sum() / n), pick=pick)


def years(D, **k):
    q = {}
    for i in range(12, len(D.ends) - 1):
        y = D.m[D.ends[i]]
        if y.month == 12 and FIRST <= y.year <= LAST:
            v = event(D, i, **k)
            if v is not None: q[y.year] = v
    return pd.DataFrame(q).T
def others(D, **k): q = [event(D, i, **k) for i in range(12, len(D.ends) - 1) if D.m[D.ends[i]].month != 12 and FIRST <= D.m[D.ends[i]].year <= LAST]; return pd.DataFrame([v for v in q if v is not None and v["n"] > 0])
def t_(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
def welch(a, b): a, b = [np.asarray(x, float) for x in (a, b)]; a, b = a[np.isfinite(a)], b[np.isfinite(b)]; return a.mean() - b.mean(), (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


if __name__ == "__main__":
    t0 = time.time(); D = Data(); Y = years(D); S1 = Y[Y.index <= 2018]; H = others(D); H1 = H[[D.d[t].year <= 2018 for t in H.t]]; O = {}
    print(f"{'turn':8s}{'bought':>12s}{'sold':>12s}{'funds':>7s}{'of':>5s}{'after costs %':>15s}{'gap part':>10s}{'all funds %':>13s}{'their gap':>11s}")
    for y, v in Y.iterrows(): print(f"{y}/{str(y+1)[2:]:5s}{str(D.d[v.a].date()):>12s}{str(D.d[v.b].date()):>12s}{v.n:7d}{v.can:5d}{100*v.net:+15.2f}{100*v.gap:+10.2f}{100*v.allnet:+13.2f}{100*v.allgap:+11.2f}")
    f = lambda q: f"after costs {100*q.net.mean():+.2f}% (above 0 in {(q.net > 0).sum()} of {len(q)}, worst {100*q.net.min():+.1f}%), gap part {100*q.gap.astype(float).mean():+.2f} (t {t_(q.gap):+.1f}), all funds {100*q.allnet.mean():+.2f}%, their gap {100*q.allgap.astype(float).mean():+.2f}"
    print("\n14 turns to 2018/19: " + f(S1)); print("the same choice in the other eleven months: " + f(H1)); df, tw = welch(S1.gap, H1.gap); dn, tn = welch(S1.net, H1.net); print(f"turn of the year minus other months: gap part {100*df:+.2f} points (t {tw:+.1f}), after costs {100*dn:+.2f} points (t {tn:+.1f})")
    a = S1.net.mean() >= .01 and (S1.net > 0).sum() >= 10; b = S1.gap.astype(float).mean() >= .005 and t_(S1.gap) >= 2; c = df > 0 and tw >= 2
    print("step 1: (a)", "HOLDS" if a else "FAILS", "(b)", "HOLDS" if b else "FAILS", "(c)", "HOLDS" if c else "FAILS", "|", "step 2 allowed" if a and b and c else "the round ends"); print(f"{time.time()-t0:.0f}s")
    if L.OPEN: pickle.dump(dict(Y=Y, H=H), open(os.path.join(L.BASE, "r114", "turn123.pkl"), "wb"))
