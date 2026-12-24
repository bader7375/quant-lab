"""Round 121, design years only (nothing after 2019 is loaded): why the frozen weekly book trades so much in the Gulf, and calmer forms of it. Every variant is printed."""
import judge121 as J, lib121 as L, os, pickle, sys, numpy as np, pandas as pd
assert not L.OPEN; Q = pickle.load(open(os.path.join(L.ROOT, "scores.pkl"), "rb")); PER = [("06-12", "2006-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("13-19", "2013-01-01", "2019-12-31")]; col = "s_B"; Bk = {}; Sc = {}
for mk in L.MK:
    P, D = Q["P"][mk], Q["D"][Q["D"].mk == mk]; B = L.book(P); s = np.full(P["C"].shape, np.nan); s[D.ti.values, D.si.values] = D[col].values; Bk[mk] = B; Sc[mk] = pd.DataFrame(s, B.dates)


def eng(mk, buy=.9, sell=.5, day=4, smooth=0, weather="calm", every=1, tz=None):
    B, s = Bk[mk], Sc[mk]; s = s.rolling(smooth, min_periods=max(1, smooth // 2)).mean() if smooth else s; q = np.nan_to_num(pd.DataFrame(np.where(B.EL, s.values, np.nan)).rank(axis=1, pct=True).values, nan=-1.); fin = np.isfinite(B.Cl); ms = np.nan_to_num(B.MS, nan=-9.); f = np.nan_to_num(L.LE.fast(B), nan=-9.); nobuy = (ms <= -.59) | (f <= -1.5); out = dict(calm=nobuy, storm=(ms <= -1.18) | (f <= -1.5), deep=(ms <= -1.18), never=np.zeros(B.T, bool))[weather]
    when = L.fifth(B.dates, day); k = np.cumsum(when); when = when & (k % every == 0); return B, dict(cand=B.EL & (q >= buy) & when[:, None] & ~nobuy[:, None], rank=q, exit=((q < sell) & (q >= 0) & fin & when[:, None]) | out[:, None], out=out)


def show(nm, slots=10, w=.075, side=J.SIDE, late=0, days=False, **k):
    r = []
    for dd in (range(5) if days else (4,)):
        E = {mk: eng(mk, day=dd, **k) for mk in L.MK}; e, inv, tr, miss = J.run(E, "2006-01-01", "2019-12-31", side=side, late=late, slots=slots, w=w); r.append((e, inv, tr))
    p = [[J.perf(e, a, b) for _, a, b in PER] for e, *_ in r]; m = np.array([[(x["g"], x["dd"]) for x in q] for q in p]).mean(0); t = r[-1][2]; d = r[-1][0].index; t = t[d[t.d1.values] >= pd.Timestamp("2013-01-01")]
    print(f"{nm:74s}" + "".join(f"{100*g:+7.1f}/{100*f:4.1f}" for g, f in m) + f"  | {len(t)/7:4.0f} trades a year, {100*t.net.mean():+.2f}% each, {100*(t.net > 0).mean():.0f}% won, {float((t.xo.where(t.xo > 0) - t.d1).mean()):.0f} sessions, at work {100*r[-1][1].sum(axis=1).loc['2013':].mean():.0f}%", flush=True); return m


print(f"{'growth a year / worst fall, 0.8% costs (13-19 is the last pair)':74s}" + "".join(f"{p:>12s}" for p, *_ in PER)); show("the frozen form"); show("  mean of the five weekdays", days=True)
for mk in L.MK: B = Bk[mk]; o = eng(mk)[1]["out"]; i = B.dates >= "2013-01-01"; print(f"   {mk}: calm on {100*(~o[i]).mean():.0f}% of days, the weather switches {int((np.diff(o[i].astype(int)) != 0).sum())/7:.1f} times a year")
for wx in ("storm", "deep", "never"): show(f"sell everything only in: {wx}", weather=wx)
for sm in (10, 20, 40): show(f"score averaged over {sm} sessions", smooth=sm)
for se in (.4, .3, .2): show(f"sell below {100*se:.0f}%", sell=se)
for ev in (2, 4): show(f"decide every {ev} weeks", every=ev)
print("two or three together"); G = [(wx, sm, se, ev) for wx in ("storm", "never") for sm in (0, 20) for se in (.5, .3) for ev in (1, 4)]
for wx, sm, se, ev in G: show(f"weather {wx}, average {sm}, sell below {100*se:.0f}%, every {ev} weeks", weather=wx, smooth=sm, sell=se, every=ev)
