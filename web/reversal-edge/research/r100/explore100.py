"""Round 100, exploration on the design eras only (2004-12 library, price only; 2013-19 frozen live panel cut at 2019-12-31):
what a buy at the next open after a short-term oversold signal made, held 1-10 sessions or sold by a simple rule, after 0.4%
round trip. Every signal is counted (no portfolio); a stock's signal needs a traded open the next session.
Usage: RE_WORK=<work folder> python3 explore100.py > explore100.out"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r100data as RD
from engine import first_touch
SIDE = .002
ERAS = {"2004-12": ("old", "2004-01-01", "2012-12-31"), "2013-19": ("live", "2013-01-01", "2019-12-31")}
HS = (1, 2, 3, 5, 10)


def ft(cond):
    c = np.nan_to_num(cond, nan=0).astype(bool); p = np.zeros_like(c); p[1:] = c[:-1]; return c & ~p


def signals(B, X):
    T, N = B.T, B.N; nanle = lambda a, v: np.nan_to_num(a, nan=9e9) <= v; nange = lambda a, v: np.nan_to_num(a, nan=-9e9) >= v
    mret = np.nan_to_num(B.mret.values, nan=0.)
    r5 = X["r5"]; rk = pd.DataFrame(r5).where(B.EL).rank(axis=1, pct=True).values; dec = np.nan_to_num(rk, nan=1.) <= .10
    S = {"z10 -2.0": ft(nanle(X["z10"], -2.0)), "z10 -2.5": ft(nanle(X["z10"], -2.5)), "z10 -3.0": ft(nanle(X["z10"], -3.0)),
         "z5 -2.0": ft(nanle(X["z5"], -2.0)), "z5 -2.5": ft(nanle(X["z5"], -2.5)), "z5 -3.0": ft(nanle(X["z5"], -3.0)),
         "rsi2 5": ft(nanle(X["rsi2"], 5)), "rsi2 10": ft(nanle(X["rsi2"], 10)),
         "streak 3": X["streak"] == 3, "streak 4": X["streak"] == 4, "streak 5": X["streak"] == 5,
         "shock z1 -2.5": nanle(X["z1"], -2.5), "shock z1 -3": nanle(X["z1"], -3), "shock z1 -4": nanle(X["z1"], -4),
         "drop 5%": nanle(X["r1"], -.05), "drop 7%": nanle(X["r1"], -.07), "limit-down 9.5%": nanle(X["r1"], -.095),
         "bb -2": ft(nanle(X["zb"], -2.0)), "bb -2.5": ft(nanle(X["zb"], -2.5)),
         "5d loser decile": ft(dec),
         "capitulation": nanle(X["r1"], -.03) & nange(X["vspike"], 3),
         "gap-down recovered": nanle(X["gap"], -.02) & nange(X["intra"], .01),
         "intraday reversal": nanle(X["lowd"], -.05) & nange(X["r1"], -.01),
         "panic-day loser": (mret <= np.log(1 - .025))[:, None] & nanle(X["r1"], -.05)}
    return {k: v & B.EL for k, v in S.items()}


def outcomes(B, X, ev_t, ev_j):
    """net results for events (t, j): fixed holds and rule exits. Entry at the open t+1 (the stock must trade that day)."""
    Of, Cl, T = B.Of, B.Cl, B.T; d1 = ev_t + 1; ok = (d1 < T) & np.isfinite(Cl[np.minimum(d1, T - 1), ev_j]); e = np.where(ok, Of[np.minimum(d1, T - 1), ev_j], np.nan)
    net = lambda x: x * (1 - SIDE) / (1 + SIDE) - 1; out = {}
    for h in HS:
        xo = d1 + h; v = np.where(xo < T, Of[np.minimum(xo, T - 1), ev_j], np.nan); out[f"h{h}"] = net(v / e)
    Cf = B.Cf; MA5 = X["ma5"]
    for nm, cap, cond in (("up", 5, lambda s: Cf[s, ev_j] > Cf[s - 1, ev_j]), ("ma5", 10, lambda s: Cf[s, ev_j] > np.nan_to_num(MA5[s, ev_j], nan=9e9))):
        xo = d1 + cap; done = np.zeros(len(ev_t), bool)
        for k in range(cap):
            s = np.minimum(d1 + k, T - 1); hit = ~done & (d1 + k < T) & cond(s); xo = np.where(hit, d1 + k + 1, xo); done |= hit
        v = np.where(xo < T, Of[np.minimum(xo, T - 1), ev_j], np.nan); out[nm] = net(v / e); out[nm + "_held"] = (xo - d1).astype(float)
    return out, ok


def summ(t, v, years):
    m = np.isfinite(v); t, v = t[m], v[m]
    if len(v) < 20: return None
    s = pd.Series(v).groupby(t).mean(); tt = s.mean() / (s.std(ddof=1) / np.sqrt(len(s))) if len(s) > 2 and s.std() > 0 else np.nan
    return dict(n=int(len(v)), py=len(v) / years, avg=float(v.mean()), win=float((v > 0).mean()), t=float(tt), days=int(len(s)))


if __name__ == "__main__":
    RES = {}
    for era, (kind, a, b) in ERAS.items():
        B, X = RD.panel(kind, end=b); d = B.dates; ia, ib = np.searchsorted(d.values, np.datetime64(a)), np.searchsorted(d.values, np.datetime64(b), side="right")
        years = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25; S = signals(B, X); RES[era] = {}
        print(f"\n######## {era}: {B.N} stocks, {d[ia].date()} to {d[ib - 1].date()} (data end {d[-1].date()})", flush=True)
        tt, jj = np.where(B.EL[ia:ib]); tt = tt + ia; base, _ = outcomes(B, X, tt, jj)
        line = lambda o: " | ".join(f"{k} {100 * o[k]['avg']:+5.2f}% {100 * o[k]['win']:3.0f}%" for k in ("h1", "h2", "h3", "h5", "h10", "up", "ma5") if o.get(k))
        bo = {k: summ(tt, base[k], years) for k in ("h1", "h2", "h3", "h5", "h10", "up", "ma5")}; RES[era]["all liquid stock-days"] = bo
        print(f"{'all liquid stock-days':24s} {bo['h1']['py']:7.0f}/yr | " + line(bo))
        for nm, M in S.items():
            t_, j_ = np.where(M[ia:ib]); t_ = t_ + ia
            o, ok = outcomes(B, X, t_, j_); res = {k: summ(t_[ok], o[k][ok], years) for k in ("h1", "h2", "h3", "h5", "h10", "up", "ma5")}
            res["up_held"] = float(np.nanmean(o["up_held"][ok])) if ok.any() else None; res["ma5_held"] = float(np.nanmean(o["ma5_held"][ok])) if ok.any() else None
            wx = X["wx"][t_[ok]]; up = X["up200"][t_[ok], j_[ok]]
            for lab, m in (("calm", wx <= 1), ("storm", wx >= 2), ("uptrend", up == True), ("downtrend", up == False)):
                for k in ("h3", "ma5"): res[f"{k}_{lab}"] = summ(t_[ok][m], o[k][ok][m], years)
            RES[era][nm] = res
            if res["h1"] is None: print(f"{nm:24s} too few"); continue
            print(f"{nm:24s} {res['h1']['py']:7.1f}/yr | " + line(res) + f" | held up {res['up_held']:.1f}, ma5 {res['ma5_held']:.1f}", flush=True)
        print("  by weather and trend (h3 / ma5 exit; avg, won, t):")
        for nm in S:
            r = RES[era][nm]; f = lambda x: f"{100 * x['avg']:+5.2f}% {100 * x['win']:3.0f}% t{x['t']:+4.1f} ({x['py']:5.1f}/yr)" if x else "n/a"
            print(f"  {nm:22s} calm {f(r.get('h3_calm'))} / {f(r.get('ma5_calm'))} | storm {f(r.get('h3_storm'))} / {f(r.get('ma5_storm'))} | "
                  f"uptrend {f(r.get('ma5_uptrend'))} | downtrend {f(r.get('ma5_downtrend'))}")
    json.dump(RES, open(os.path.join(HERE, "explore100.json"), "w"), indent=1, default=float)
