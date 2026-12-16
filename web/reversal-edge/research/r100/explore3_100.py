"""Round 100, exploration 3 (design eras only): the calm-weather shock bounce. On a day the equal-weight market fell at least m
while the weather was calm or clouds (market momentum above -1.18), buy the 3 chosen stocks among those that fell at least s, at
the next open; sell after h sessions or at the first up close. Per day (each shock day counts once), at 0.4% and 0.8% costs.
Usage: RE_WORK=<work folder> python3 explore3_100.py > explore3_100.out"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r100data as RD
from explore100 import ERAS
from explore2_100 import pick


def day_results(B, X, a, b, m, s, how, hold, cost=.004, calm=True, k=3):
    d = B.dates; ia, ib = np.searchsorted(d.values, np.datetime64(a)), np.searchsorted(d.values, np.datetime64(b), side="right")
    mret = np.nan_to_num(np.expm1(B.mret.values), nan=0.); Of, Cl, Cf, T = B.Of, B.Cl, B.Cf, B.T; side = cost / 2; out = []
    for t in range(ia, ib):
        if mret[t] > -m or (calm and X["wx"][t] >= 2) or t + 2 >= T: continue
        cand = np.where(B.EL[t] & (np.nan_to_num(X["r1"][t], nan=9) <= -s) & np.isfinite(Cl[t + 1]))[0]; js = pick(B, X, t, cand, how, k)
        if not len(js): continue
        d1 = t + 1; res = []
        for j in js:
            if hold == "up":
                xo = d1 + 5
                for q in range(5):
                    if d1 + q < T and Cf[d1 + q, j] > Cf[d1 + q - 1, j]: xo = d1 + q + 1; break
            else: xo = d1 + hold
            if xo >= T: continue
            res.append(Of[xo, j] * (1 - side) / (Of[d1, j] * (1 + side)) - 1)
        if res: out.append((d[t], float(np.mean(res)), len(res)))
    return pd.DataFrame(out, columns=["date", "avg", "n"])


def summ(D, yrs):
    if len(D) < 5: return None
    t = D.avg.mean() / (D.avg.std(ddof=1) / np.sqrt(len(D))) if D.avg.std() > 0 else np.nan; y = D.groupby(D.date.dt.year).avg.mean()
    return dict(days=len(D) / yrs, trades=D.n.sum() / yrs, avg=float(D.avg.mean()), win=float((D.avg > 0).mean()), t=float(t), worst=float(D.avg.min()), yp=int((y > 0).sum()), yn=int(len(y)))


if __name__ == "__main__":
    panels = {era: RD.panel(kind, end=b) for era, (kind, a, b) in ERAS.items()}; RES = {}
    f = lambda r: f"{100 * r['avg']:+5.2f}% d{100 * r['win']:3.0f}% t{r['t']:+4.1f} y{r['yp']}/{r['yn']} worst {100 * r['worst']:+5.1f}%" if r else "n/a"
    print("per shock day: average of its (up to 3) trades | share of days that made money | t | years positive | worst day")
    for how in ("most volatile", "biggest fall", "most stretched", "random"):
        for m in (.01, .015, .02):
            for s in (.0, .02, .03, .05):
                for hold in (1, 2, "up"):
                    line = []
                    for era, (kind, a, b) in ERAS.items():
                        B, X = panels[era]; yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
                        r4 = summ(day_results(B, X, a, b, m, s, how, hold), yrs); r8 = summ(day_results(B, X, a, b, m, s, how, hold, cost=.008), yrs)
                        RES[f"{how}|{m}|{s}|{hold}|{era}"] = dict(c4=r4, c8=r8)
                        line.append(f"{era}: {r4['days'] if r4 else 0:4.1f} days {r4['trades'] if r4 else 0:5.1f} trades/yr | {f(r4)} | at 0.8% {100 * r8['avg'] if r8 else 0:+5.2f}%")
                    print(f"{how:14s} mkt -{100 * m:.1f}% stock -{100 * s:.0f}% hold {str(hold):3s} " + "  ||  ".join(line), flush=True)
        print()
    json.dump(RES, open(os.path.join(HERE, "explore3_100.json"), "w"), indent=1, default=float)
