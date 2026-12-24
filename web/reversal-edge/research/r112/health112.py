"""Round 112, section 6: the accounts, apart from everything else (Yahoo has only four yearly accounts, usable 91 days after the year's end).
R112_OPEN=1 python3 health112.py sa | us      entries from 2023-04-01 to the last with a finished 40 sessions"""
import os, sys, json, numpy as np, pandas as pd, lib112 as L
CHECKS = ["profit", "cash", "cash covers profit", "profit up", "sales up", "good return", "low debt", "no new shares"]; START = "2023-04-01"
HALF = [(f"{a[:7]}", a, b) for a, b in (("2023-04-01", "2023-09-30"), ("2023-10-01", "2024-03-31"), ("2024-04-01", "2024-09-30"), ("2024-10-01", "2025-03-31"), ("2025-04-01", "2025-09-30"), ("2025-10-01", "2026-03-31"), ("2026-04-01", "2026-12-31"))]


def accounts(mk, cols):
    """per stock: year ends, and the figures of each year (nan = not served)."""
    o = {}
    for s in cols:
        f = os.path.join(L.ROOT, "accounts", mk, f"{s}.json")
        if not os.path.exists(f): continue
        d = json.load(open(f)); g = lambda k: {a: (float(v), c) for a, v, c in d.get(k, [])}; ni = g("NetIncome") or g("NetIncomeCommonStockholders")
        if not ni: continue
        sal, alt = g("TotalRevenue"), g("OperatingRevenue"); ye = sorted(ni); v = lambda q, a: q[a][0] if a in q else np.nan; T = {"ni": ni, "ocf": g("OperatingCashFlow"), "eq": g("StockholdersEquity"), "debt": g("TotalDebt")}
        o[s] = dict(ye=np.array(ye, "datetime64[D]"), cur=[ni[a][1] for a in ye], rev=np.array([v(sal, a) if a in sal else v(alt, a) for a in ye]), **{k: np.array([v(q, a) for a in ye]) for k, q in T.items()})
    return o


def scores(B, mk, ii, lag=91, stale=548):
    """for each weekly close: health (share of yes, at least 5 checks known), cheap (place inside the sector), and every check alone."""
    A = accounts(mk, B["cols"]); N = len(B["cols"]); sec = np.array(B["sector"]); t = L.day(B["dates"].values); home = "SAR" if mk == "sa" else "USD"; H = {}; C = {}; K = {}
    for i in ii:
        x = {k: np.full(N, np.nan) for k in ("ni", "ocf", "eq", "debt", "rev", "ni0", "rev0")}; cur = np.zeros(N, bool)
        for j in np.flatnonzero(B["el"][i]):
            a = A.get(B["cols"][j])
            if a is None: continue
            q = np.flatnonzero(a["ye"] + np.timedelta64(lag, "D") <= t[i])
            if not len(q) or (t[i] - a["ye"][q[-1]]).astype(int) > stale: continue
            q = q[-1]; cur[j] = a["cur"][q] == home
            for k in ("ni", "ocf", "eq", "debt", "rev"): x[k][j] = a[k][q]
            if q > 0 and 330 <= (a["ye"][q] - a["ye"][q - 1]).astype(int) <= 400: x["ni0"][j], x["rev0"][j] = a["ni"][q - 1], a["rev"][q - 1]
        with np.errstate(all="ignore"): roe = np.where(x["eq"] > 0, x["ni"] / x["eq"], np.where(np.isfinite(x["eq"]), -9, np.nan)); de = np.where(x["eq"] > 0, x["debt"] / x["eq"], np.where(np.isfinite(x["eq"]) & np.isfinite(x["debt"]), 99, np.nan)); ey = np.where(cur, x["ni"] / (B["PX"][i] * B["count"][i]), np.nan)
        def middle(v):
            m = np.full(N, np.nan)
            for s in set(sec[B["el"][i]]) - {"?"}:
                j = np.flatnonzero(B["el"][i] & (sec == s) & np.isfinite(v))
                if len(j) >= 4: m[j] = np.median(v[j])
            return m
        def yes(c, *need): return np.where(np.all([np.isfinite(n) for n in need], 0), c.astype(float), np.nan)
        mr, md, nn = middle(roe), middle(de), B["F"]["shares"][i]; Q = np.array([yes(x["ni"] > 0, x["ni"]), yes(x["ocf"] > 0, x["ocf"]), yes(x["ocf"] >= x["ni"], x["ocf"], x["ni"]), yes(x["ni"] > x["ni0"], x["ni"], x["ni0"]), yes(x["rev"] > x["rev0"], x["rev"], x["rev0"]), yes(roe >= mr, roe, mr), yes(de <= md, de, md), np.where(np.isfinite(x["ni"]), nn, np.nan)])
        kn = np.isfinite(Q).sum(0); H[i] = np.where(kn >= 5, np.nansum(Q, 0) / np.maximum(kn, 1), np.nan); K[i] = Q; c = np.full(N, np.nan)
        for s in set(sec[B["el"][i]]) - {"?"}:
            j = np.flatnonzero(B["el"][i] & (sec == s) & np.isfinite(ey))
            if len(j) >= 4: c[j] = (pd.Series(ey[j]).rank().values - .5) / len(j)
        C[i] = c
    return H, C, K


def table(mk):
    B = L.load(mk); X = L.result(B, 40); ii = L.weeks(B, START, "2026-12-31", 40); H, C, K = scores(B, mk, ii); out = {}; T = len(B["dates"]); N = len(B["cols"]); print(f"{mk}: {len(ii)} weeks, {B['dates'][ii[0]].date()} to {B['dates'][ii[-1]].date()}; stocks with a health score on a middle week: {np.median([np.isfinite(h).sum() for h in H.values()]):.0f} of {np.median([B['el'][i].sum() for i in ii]):.0f}")
    for nm, S in [("health", H), ("cheap", C)] + [("  " + c, {i: K[i][k] for i in ii}) for k, c in enumerate(CHECKS)]:
        M = np.full((T, N), np.nan)
        for i in ii: M[i] = S[i]
        q = L.judge(M, X, B["el"], ii); d = B["dates"][q[:, 0].astype(int)]; h = [(100 * q[(d >= a) & (d <= b), 2].mean()) if ((d >= a) & (d <= b)).any() else np.nan for _, a, b in HALF]; fell = np.nan_to_num(B["S"], nan=9.) <= -1; z = L.judge(M, X, B["el"], ii, only=fell); o = dict(link=100 * q[:, 1].mean(), spread=100 * q[:, 2].mean(), t=L.nw(q[:, 1]), halves=[float(x) for x in h], positive=int(sum(x > 0 for x in h if np.isfinite(x))), fallen=100 * z[:, 2].mean() if len(z) else np.nan, weeks=len(q)); out[nm.strip()] = {k: (v if isinstance(v, (list, int)) else float(v)) for k, v in o.items()}
        print(f"  {nm:22s} link {o['link']:+5.1f} (t {o['t']:+4.1f})  heavy minus light {o['spread']:+5.2f} points | half-years " + " ".join(f"{x:+5.1f}" for x in h) + f" | above 0 in {o['positive']} of 7 | among stocks that fell {o['fallen']:+5.2f} | {o['weeks']} weeks")
    json.dump(out, open(os.path.join(L.HERE, f"health112_{mk}.json"), "w"), indent=1)


if __name__ == "__main__": assert L.OPEN, "needs R112_OPEN=1"; table(sys.argv[1])
