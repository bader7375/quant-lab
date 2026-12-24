"""Round 109: "Rebound 100" in its daily form. One evening at a time, from nothing but the prices up to that evening. Written apart from the exam's code, which it must reproduce (replay109.py).
evening(C, X)   tonight's list, weather and readings.      Desk(places, size)   a book that places tomorrow's orders and fills them."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r107"))
import rebound107 as RB, numpy as np, pandas as pd, copy
TOP, MONEY = 100, 20e6                                               # the 100 most traded shares, each with at least $20m traded on a middle day of the last 60


def allowed(C, X, nights=121, top=TOP, minval=MONEY, minage=250, wait=250):
    """for each of the last evenings: which shares may be bought. 250 sessions of history, traded that day, no one-day move above 60% in the last 250 sessions, enough money traded, and among the 'top' most traded."""
    T = min(len(C), nights + wait + 61); c = C.values[-T:].astype(float); v = X.values[-T:].astype(float); have = np.isfinite(c); v0 = np.where(np.isfinite(v), v, 0.); age = np.isfinite(C.values[:-T]).sum(0) + np.cumsum(have, 0) if len(C) > T else np.cumsum(have, 0)
    a = pd.DataFrame(c).ffill().values; big = np.zeros_like(have); out = np.zeros((nights, c.shape[1]), bool); med = None
    with np.errstate(all="ignore"): big[1:] = have[1:] & (np.abs(np.log(a[1:] / a[:-1])) > np.log(1.6))
    for q in range(nights):
        t = T - nights + q; med = np.median(v0[max(0, t - 59):t + 1], 0); ok = have[t] & (age[t] >= minage) & (med >= minval) & (v0[t] > 0) & ~big[max(0, t - wait + 1):t + 1].any(0); j = np.flatnonzero(ok); out[q, j[np.argsort(-med[j], kind="stable")][:top]] = True
    return out, med


def evening(C, X, **k): el, med = allowed(C, X, **k); return dict(RB.evening(C, X, 9., el=el), traded=med)


class Desk(RB.Desk):
    """calm weather: at most 8 places of 5%, 3 buys a day; bad weather: at most 20 places of 2.5%, 2 buys a day."""
    def __init__(s, places=(8, 20), size=(.05, .025), side=.002): super().__init__(side); s.r = dict(RB.R, places=places, size=size)
    def morning(s, *a): RB.R, keep = s.r, RB.R; super().morning(*a); RB.R = keep
    def night(s, *a): RB.R, keep = s.r, RB.R; super().night(*a); RB.R = keep
