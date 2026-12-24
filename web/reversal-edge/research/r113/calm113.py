"""Round 113, part B (PREREG.md, addendum B): the S&P 500 fund in calm weather for the US pot's free money. R113_OPEN=1 python3 calm113.py"""
import lib113 as L, exam113 as X, numpy as np, pandas as pd, json, os, itertools, pickle
E = [("72-89", "1972-01-01", "1989-12-31"), ("90-12", "1990-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("72-26", "1972-01-01", "2026-12-23")]
f = lambda e: "  ".join(f"{n} {100*p['g']:+5.1f}/{100*p['dd']:4.1f}" for n, p in ((n, L.perf(e, a, b)) for n, a, b in E))


def index():
    """one series: close c and trade price x of each session (index to 1979, fund with dividends to 1993, SPY from 1994 with opens)."""
    g = pd.read_csv(os.path.join(L.BASE, "r107", "bench", "GSPC.csv"), index_col=0, parse_dates=True).close.loc["1970":"1979"]; v = L.rd(L.find("VFINX")).adjclose.loc["1979-12-31":"1993-12-31"]; s = L.rd(os.path.join(L.DATA, "etf", "SPY.csv")).loc["1993-12-31":]
    r = pd.concat([g.pct_change().fillna(0), v.pct_change().fillna(0).loc["1980":], s.adjclose.pct_change().loc["1994":]]); c = (1 + r).cumprod(); o = (s.open / s.close).reindex(c.index).fillna(1.); return c, c * o


def signal(c, line=-.59, brake=-1.5):
    m = np.log(c).diff(); sd = m.rolling(60, min_periods=40).std(); ms = m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60)); fa = m.rolling(20, min_periods=16).sum() / (sd.shift(20) * np.sqrt(20)); return (ms.fillna(-9) > line) & (fa.fillna(-9) > brake)


def book(c, x, on, bl, side=.002, late=0):
    """all of the money in the fund while on, bills otherwise; decided at a close, traded at the next session's price x. -> equity, share invested at each close."""
    on = on.shift(1 + late, fill_value=False).values; C, X, b = c.values, x.values, bl.values; e = np.empty(len(C)); h = False; v = 1.
    for t in range(len(C)):
        if t: v *= (X[t] / C[t - 1]) if h else (1 + b[t - 1])
        if on[t] != h: v *= 1 - side; h = bool(on[t])
        v *= (C[t] / X[t]) if h else 1; e[t] = v
    return pd.Series(e, c.index), pd.Series(on.astype(float), c.index)


def part(e, i, bl, share):
    """`share` of the free money in the book, the rest in bills (rebalanced daily, cost inside pot through the invested share)."""
    r = share * e.pct_change().fillna(0) + (1 - share) * bl.shift(1).fillna(0); return (1 + r).cumprod(), i * share


if __name__ == "__main__":
    c, x = index(); bl = L.bill(c.index); S = signal(c); st = "1971-12-31"; out = {}
    V = {"H1 calm weather": S, "H2 above its 200-day average": c > c.rolling(200, min_periods=180).mean(), "H3 always": c > 0}; p0 = X.pot(1.5, bl=bl, start=st); print(f"{'':52s}" + "  ".join(f"{n:>10s}" for n, _, _ in E).replace("  ", "      ", 0)); print(f"{'S&P 500 always owned':50s}" + f(c.loc[st:])); print(f"{'government bills':50s}" + f((1 + bl).cumprod().loc[st:])); print(f"{'US pot: Rebound x1.5, free money earns nothing':50s}" + f(X.pot(1.5, start=st))); print(f"{'US pot: Rebound x1.5 + bills':50s}" + f(p0)); out["bills"] = f(p0); K = {}
    for n, on in V.items():
        e, i = book(c, x, on, bl); K[n] = (e, i); print(f"{n + ', alone':50s}" + f(e.loc[st:]) + f"   in {100*i.loc['1972':].mean():.0f}% of the time, {(i.diff().abs().loc['1972':].sum()/2/55):.1f} round trips a year"); out[n] = f(e.loc[st:])
        for sh in (.5, 1.): q, j = part(e, i, bl, sh); p = X.pot(1.5, q, j, bl, start=st); print(f"{'  US pot: Rebound + ' + n[:2] + f' in {100*sh:.0f}% of the free money':50s}" + f(p)); out[f"pot|{n[:2]}|{sh}"] = f(p); K[(n[:2], sh)] = p
    g = lambda e, k: L.perf(e, *E[k][1:]); P1 = {sh: K[("H1", sh)] for sh in (.5, 1.)}; print("\npass lines"); ok = {}
    for sh, p in P1.items():
        a = [g(p, k)["g"] - g(p0, k)["g"] for k in range(4)]; l1 = all(z >= .015 for z in a); l2 = (g(p, 5)["dd"] <= .25 if sh == .5 else True) and g(p, 3)["g"] / g(p, 3)["dd"] >= .85 * g(p0, 3)["g"] / g(p0, 3)["dd"]; st_ = []
        for lab, kw in (("0.8% costs", dict(side=.004)), ("a day late", dict(late=1))): e, i = book(c, x, S, bl, **kw); q, j = part(e, i, bl, sh); z = X.pot(1.5, q, j, bl, start=st); d = [g(z, k)["g"] - g(p0, k)["g"] for k in range(4)]; st_.append(sum(y >= .015 for y in d) >= 3); print(f"  {100*sh:.0f}% of the free money, {lab:12s} " + f(z) + "  above bills: " + " ".join(f"{100*y:+.1f}" for y in d))
        nb = []
        for ln, br in itertools.product((-.8, -.59, -.4), (-1.2, -1.5, -1.8)): e, i = book(c, x, signal(c, ln, br), bl); q, j = part(e, i, bl, sh); z = X.pot(1.5, q, j, bl, start=st); nb.append(g(z, 5)["g"] - g(p0, 5)["g"])
        ok[sh] = [bool(l1), bool(l2), bool(all(st_)), bool(min(nb) > 0)]; print(f"  {100*sh:.0f}%: above the pot with bills by " + " ".join(f"{100*y:+.1f}" for y in a) + f" -> line 1 {'yes' if l1 else 'NO'}; worst fall 1972-2026 {100*g(p,5)['dd']:.1f}%, growth per fall 2020-26 {g(p,3)['g']/g(p,3)['dd']:.2f} against {g(p0,3)['g']/g(p0,3)['dd']:.2f} -> line 2 {'yes' if l2 else 'NO'}; line 3 {'yes' if all(st_) else 'NO'}; neighbours {100*min(nb):+.1f} to {100*max(nb):+.1f} -> line 4 {'yes' if min(nb) > 0 else 'NO'}   VERDICT {'PASS' if all(ok[sh]) else 'FAIL'}")
    out["passed"] = {str(k): v for k, v in ok.items()}; json.dump(out, open(os.path.join(L.HERE, "calm113.json"), "w"), indent=1); pickle.dump(K, open(os.path.join(L.BASE, "r113", "calm.pkl"), "wb"))
