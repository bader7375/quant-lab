"""Round 107: the rule in its daily form. One evening at a time, from nothing but the prices up to that evening; written apart from the exam's code, which it must reproduce.
evening(...)   tonight's readings.      Desk   a book that places tomorrow's orders and fills them at the open."""
import numpy as np, pandas as pd
R = dict(calm=-.59, lead=.8, dip=-1.5, sell=1., hold=20, deep=-2.22, a_day=(3, 2), places=(20, 20), size=(.05, .025))


def evening(C, X, gauge, el=None, minval=20e6, minage=250, wait=250):
    """C: adjusted closes, X: value traded (sessions x shares, at least the last 430 sessions). gauge: the world gauge known this evening (yesterday's).
    el: which shares may be bought on each of the last 121 evenings; None = the US rule ($20m a day in the middle of 60 sessions, 250 sessions of history, no one-day move above 60% in 250 sessions). -> readings of tonight."""
    c = C.values[-430:].astype(float); v = X.values[-430:].astype(float); T, N = c.shape; have = np.isfinite(c); r = np.full_like(c, np.nan); r[1:] = np.clip(np.log(c[1:] / c[:-1]), -.25, .25)
    D = 121
    if el is None:
        v0 = np.where(np.isfinite(v), v, 0.); older = np.isfinite(C.values[:-430]).sum(0) if len(C) > 430 else np.zeros(N); age = older + np.cumsum(have, 0); el = np.zeros((D, N), bool); a = pd.DataFrame(c).ffill().values; big = np.zeros((T, N), bool)
        with np.errstate(all="ignore"): big[1:] = have[1:] & (np.abs(np.log(a[1:] / a[:-1])) > np.log(1.6))
        for q in range(D): t = T - D + q; el[q] = have[t] & (age[t] >= minage) & (np.median(v0[max(0, t - 59):t + 1], 0) >= minval) & (v0[t] > 0) & ~big[max(0, t - wait + 1):t + 1].any(0)
    m = np.array([np.nanmean(np.where(e, x, np.nan)) if (e & np.isfinite(x)).any() else np.nan for e, x in zip(el, r[-D:])]); weather = np.nansum(m[-60:]) / (np.nanstd(m[-120:-60], ddof=1) * np.sqrt(60)) if np.isfinite(m[-120:]).sum() >= 100 else np.nan

    def z(k):
        a = r[-k:]; n = np.isfinite(a).sum(0); b = r[-k - 60:-k]; nb = np.isfinite(b).sum(0)
        with np.errstate(all="ignore"): sd = np.nanstd(b, 0, ddof=1); o = np.nansum(a, 0) / (sd * np.sqrt(k))
        return np.where((n >= max(1, int(.8 * k))) & (nb >= 39), o, np.nan)
    import warnings; warnings.simplefilter("ignore"); z3 = z(3); S = (z(10) + z(20) + z(60)) / 3; up = pd.Series(np.where(el[-1], c[-1] / c[-121] - 1, np.nan)).rank(pct=True).values
    return dict(weather=weather, world=gauge, el=el[-1], z3=z3.astype("float32"), S=S.astype("float32"), up=up.astype("float32"))


class Desk:
    """the account: cash, positions by half (0 calm, 1 bad weather), tomorrow's orders."""
    def __init__(s, side=.002): s.cash = 1.; s.pos = ({}, {}); s.buys = ([], []); s.sells = (set(), set()); s.eq = 1.; s.side = side; s.trades = []; s.hist = []

    def morning(s, day, O, traded):
        """fills at the open; O: opens (last known price for a share that does not trade today, used for sales only)."""
        for h in (0, 1):
            for j in sorted(s.sells[h]): p = s.pos[h].pop(j); s.cash += p["sh"] * O[j] * (1 - s.side); s.trades.append((h, j, p["day"], day, O[j] * (1 - s.side) / (p["px"] * (1 + s.side)) - 1))
            s.sells[h].clear()
        for h in (0, 1):
            for j in s.buys[h]:
                amt = R["size"][h] * s.eq
                if j in s.pos[h] or len(s.pos[h]) >= R["places"][h] or not traded[j] or s.cash < amt * .999: continue
                s.cash -= amt; s.pos[h][j] = dict(sh=amt / (O[j] * (1 + s.side)), px=O[j], day=day, n=0)
            s.buys[h].clear()

    def night(s, day, Cl, e):
        """marks the book at the close and writes tomorrow's orders."""
        s.eq = s.cash + sum(p["sh"] * Cl[j] for h in (0, 1) for j, p in s.pos[h].items()); s.hist.append((day, s.eq)); calm = np.isfinite(e["weather"]) and e["weather"] > R["calm"]
        want = [(np.flatnonzero(e["el"] & (e["up"] >= R["lead"]) & (e["z3"] <= R["dip"])), e["up"]) if calm and np.isfinite(e["world"]) and e["world"] > R["calm"] else (np.zeros(0, int), e["up"]), (np.flatnonzero(e["el"] & (e["S"] <= R["deep"])), -e["S"]) if np.isfinite(e["weather"]) and not calm else (np.zeros(0, int), e["S"])]
        for h in (0, 1):
            for j, p in s.pos[h].items():
                p["n"] += 1
                if e["z3"][j] > R["sell"] or p["n"] >= R["hold"]: s.sells[h].add(j)
            c, o = want[h]; c = [j for j in c if j not in s.pos[h]]; c.sort(key=lambda j: (-o[j], j)); s.buys[h].extend(c[:max(0, min(R["a_day"][h], R["places"][h] - (len(s.pos[h]) - len(s.sells[h]))))])
