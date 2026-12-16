"""Round 100, exploration 2 (design eras only): market shock days. On a day the equal-weight market fell at least m, buy stocks
that fell (several choices of which ones, at most 3 a day), hold h sessions or sell by a rule. Counted per day: each shock day's
trades average to one number, so a crash day with 100 falling stocks counts once, as a book limited to 3 buys a day would see it.
Usage: RE_WORK=<work folder> python3 explore2_100.py > explore2_100.out"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r100data as RD
from explore100 import outcomes, ERAS
OUTS = ("h1", "h2", "h3", "h5", "h10", "up", "ma5")


def pick(B, X, t, cand, how, k=3):
    """the k stocks a book would buy at close t among candidates (indices), by `how`."""
    if not len(cand): return cand
    if how == "most volatile": key = -np.nan_to_num(B.VOL[t, cand], nan=-9)
    elif how == "biggest fall": key = np.nan_to_num(X["r1"][t, cand], nan=9)
    elif how == "most stretched": key = np.nan_to_num(B.ZC.values[t, cand], nan=9)
    elif how == "random": key = np.random.default_rng(t).random(len(cand))
    else: raise ValueError(how)
    return cand[np.argsort(key, kind="stable")[:k]]


def run(B, X, a, b, m, s, how, weather=None, k=3):
    d = B.dates; ia, ib = np.searchsorted(d.values, np.datetime64(a)), np.searchsorted(d.values, np.datetime64(b), side="right")
    mret = np.nan_to_num(np.expm1(B.mret.values), nan=0.); days = [t for t in range(ia, ib) if mret[t] <= -m and (weather is None or (X["wx"][t] >= 2) == (weather == "storm"))]
    tt, jj = [], []
    for t in days:
        cand = np.where(B.EL[t] & (np.nan_to_num(X["r1"][t], nan=9) <= -s) & (t + 1 < B.T) & np.isfinite(B.Cl[min(t + 1, B.T - 1)]))[0]
        for j in pick(B, X, t, cand, how, k): tt.append(t); jj.append(j)
    tt, jj = np.array(tt, int), np.array(jj, int); yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
    if not len(tt): return dict(days=len(days) / yrs, n=0)
    o, ok = outcomes(B, X, tt, jj); res = dict(days=len(days) / yrs, n=int(ok.sum()), py=ok.sum() / yrs)
    for kk in OUTS:
        v = o[kk][ok]; t_ = tt[ok]; m_ = np.isfinite(v); v, t_ = v[m_], t_[m_]
        if len(v) < 10: res[kk] = None; continue
        dm = pd.Series(v).groupby(t_).mean(); tst = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))) if len(dm) > 2 and dm.std() > 0 else np.nan
        yr = pd.Series(v).groupby(d[t_].year).mean()
        res[kk] = dict(avg=float(v.mean()), win=float((v > 0).mean()), day_avg=float(dm.mean()), t=float(tst), day_win=float((dm > 0).mean()), yrs_pos=int((yr > 0).sum()), yrs=int(len(yr)))
    return res


if __name__ == "__main__":
    RES = {}
    panels = {era: RD.panel(kind, end=b) for era, (kind, a, b) in ERAS.items()}
    f = lambda r, kk: (f"{100 * r[kk]['day_avg']:+5.2f}% d{100 * r[kk]['day_win']:3.0f}% t{r[kk]['t']:+4.1f} y{r[kk]['yrs_pos']}/{r[kk]['yrs']}" if r.get(kk) else "   n/a")
    print("each cell: average result per shock day (each day counts once), share of shock days that made money, t, years with a positive average")
    for how in ("most volatile", "biggest fall", "most stretched", "random"):
        for m in (.015, .02, .025, .03, .04):
            for s in (0.0, .03, .05):
                line = []
                for era, (kind, a, b) in ERAS.items():
                    B, X = panels[era]; r = run(B, X, a, b, m, s, how); RES[f"{how}|{m}|{s}|{era}"] = r
                    line.append(f"{era}: {r['days']:4.1f} days/yr {r.get('py', 0):5.1f} trades | h1 {f(r, 'h1')} | h3 {f(r, 'h3')} | h5 {f(r, 'h5')} | ma5 {f(r, 'ma5')}")
                print(f"{how:14s} market -{100 * m:.1f}% stock -{100 * s:.0f}%  " + "  ||  ".join(line), flush=True)
        print()
    print("== weather split, most volatile 3, stock -3%:")
    for m in (.015, .02, .025, .03):
        for w in ("calm", "storm"):
            line = []
            for era, (kind, a, b) in ERAS.items():
                B, X = panels[era]; r = run(B, X, a, b, m, .03, "most volatile", weather=w); RES[f"w|{w}|{m}|{era}"] = r
                line.append(f"{era}: {r['days']:4.1f} days/yr | h1 {f(r, 'h1')} | h3 {f(r, 'h3')} | h5 {f(r, 'h5')} | ma5 {f(r, 'ma5')}")
            print(f"market -{100 * m:.1f}% {w:5s}  " + "  ||  ".join(line), flush=True)
    json.dump(RES, open(os.path.join(HERE, "explore2_100.json"), "w"), indent=1, default=float)
