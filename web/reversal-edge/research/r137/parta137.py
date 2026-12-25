"""Round 137, part A: the five US shares with an index of their own option prices, and the index of selling puts on the S&P 500. Plan: PREREG.md.
R131_OPEN=1 python3 parta137.py      -> parta137.json. Needs r136 (rows.npz, book.pkl) and the index closes in <work top>/r136/cboe."""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136")]
import facts136 as F, learn136 as N; from judge136 import nw
FIVE = {"AAPL": "_VXAPL", "AMZN": "_VXAZN", "GOOGL": "_VXGOG", "GS": "_VXGS", "IBM": "_VXIBM"}; WIN = {"2011-19": (2011, 2019), "2020-26": (2020, 2026), "2023-26": (2023, 2026)}; C = f"{F.P.TOP}/r136/cboe"
idx = lambda n: pd.Series(dict((pd.Timestamp(a), b) for a, b in json.load(open(f"{C}/{n}.json")))).dropna().sort_index()


def main():
    dates, cols, M, *_ = F.tables(); cols = list(cols); D = N.Data(); assert len(dates) == len(D.z["dates"]) and str(dates[0])[:10] == str(D.z["dates"][0])[:10] and cols == list(D.z["cols"]); q = pickle.load(open(f"{N.ROOT}/book.pkl", "rb")); s21 = q["sig"][21]; R = []; O = {}
    for sym, f in FIVE.items():
        j = cols.index(sym); c = np.log(F.ffill(np.asarray(M["c"][:, j:j + 1], "float64"), 10)[:, 0]); r2 = np.nan_to_num(np.diff(c, prepend=np.nan)) ** 2; v = idx(f).reindex(dates).values; g = np.flatnonzero(D.z["si"] == j)
        for i in g:
            t = int(D.ti[i])
            if t + 21 >= len(dates) or not np.isfinite(v[t]) or not np.isfinite(s21[i]) or dates[t].year < 2011: continue
            R.append((sym, t, dates[t].year, np.log(v[t] / 100 * np.sqrt(21 / 252)), s21[i] + .5 * np.log(21), .5 * np.log(max(r2[t + 1:t + 22].sum(), 1e-8))))
    d = pd.DataFrame(R, columns=["sym", "t", "yr", "charged", "forecast", "came"]); d["gap"] = d.charged - d.came; d["x"] = d.charged - d.forecast; print(len(d), "evenings x shares;", d.groupby("sym").size().to_dict())
    for w, (a, b) in WIN.items():
        e = d[(d.yr >= a) & (d.yr <= b)]; m = e.groupby("t").gap.mean(); per = {s: round(float(x), 3) for s, x in e.groupby("sym").gap.mean().items()}; O[f"A1 {w}"] = dict(mean=round(float(m.mean()), 3), t=round(nw(m.values), 1), per=per, more=round(100 * float((e.gap > 0).mean()), 0), charged=round(100 * float(np.exp(e.charged).mean()) * np.sqrt(12), 1), came=round(100 * float(np.exp(e.came).mean()) * np.sqrt(12), 1))
        print(f"A1 {w}: charged {O[f'A1 {w}']['charged']}% a year, came {O[f'A1 {w}']['came']}%; ln(charged / came) {m.mean():+.3f} (t {nw(m.values):.1f}); by share {per}; more was charged than came in {O[f'A1 {w}']['more']:.0f} of 100")
    d["pl"] = np.nan
    for s, e in d.groupby("sym"):
        x = e.x.values; p = np.full(len(x), np.nan)
        for i in range(51, len(x)): w = x[i - 51:i + 1]; p[i] = (w < x[i]).mean() + .5 * (w == x[i]).mean()
        d.loc[e.index, "pl"] = p
    for w, (a, b) in WIN.items():
        e = d[(d.yr >= a) & (d.yr <= b) & d.pl.notna()]; u = e[e.pl > 2 / 3].groupby("t").gap.mean(); l = e[e.pl < 1 / 3].groupby("t").gap.mean(); al = pd.Series(np.arange(len(dates))).loc[sorted(e.t.unique())].index; A = np.where(e.pl > 2 / 3, 1., np.where(e.pl < 1 / 3, -1., 0.)); y = e.gap.values - e.groupby("sym").gap.transform("mean").values; k = A != 0; z = pd.Series(A[k] * y[k]).groupby(e.t.values[k]).mean(); O[f"A2 {w}"] = dict(upper=round(float(e.gap[e.pl > 2 / 3].mean()), 3), lower=round(float(e.gap[e.pl < 1 / 3].mean()), 3), t=round(nw(z.values), 1), n=[int((A == 1).sum()), int((A == -1).sum())])
        print(f"A2 {w}: ln(charged / came) when much was charged against the forecast {e.gap[e.pl > 2/3].mean():+.3f}, when little {e.gap[e.pl < 1/3].mean():+.3f} (t {nw(z.values):.1f}; {int((A == 1).sum())} and {int((A == -1).sum())} cases)")
        X = np.column_stack([e.charged, e.forecast, np.ones(len(e))]); co = np.linalg.lstsq(X, e.came.values, rcond=None)[0]; O[f"A2 {w}"]["weights"] = [round(float(v), 2) for v in co[:2]]; print(f"      best mix for what came: {co[0]:.2f} x the option price's swing + {co[1]:.2f} x the forecast")
    P, S = idx("_PUT"), idx("_SP500TR"); z = pd.DataFrame(dict(put=P, sp=S)).dropna()
    for w, (a, b) in {"2007-12": (2007, 2012), "2013-19": (2013, 2019), "2020-26": (2020, 2026), "2023-26": (2023, 2026)}.items():
        e = z[(z.index.year >= a - 1) & (z.index.year <= b)]; e = e[e.index >= e.index[e.index.year == a - 1][-1]] if (e.index.year == a - 1).any() else e; yrs = (e.index[-1] - e.index[0]).days / 365.25; O[f"A3 {w}"] = {k: [round(100 * float((e[k].iloc[-1] / e[k].iloc[0]) ** (1 / yrs) - 1), 1), round(100 * float((e[k] / e[k].cummax() - 1).min()), 1)] for k in ("put", "sp")}; print(f"A3 {w}: selling puts on the S&P 500 {O[f'A3 {w}']['put'][0]}% a year, worst fall {O[f'A3 {w}']['put'][1]}%; owning it {O[f'A3 {w}']['sp'][0]}%, {O[f'A3 {w}']['sp'][1]}%")
    a, b, c = O["A1 2020-26"], O["A1 2023-26"], O["A2 2020-26"]; O["lines"] = {"A1": bool(sum(v > 0 for v in a["per"].values()) >= 4 and a["mean"] > 0 and a["t"] >= 2 and b["mean"] > 0), "A2": bool(c["upper"] > c["lower"] and c["t"] >= 2 and O["A2 2023-26"]["upper"] > O["A2 2023-26"]["lower"])}; print(O["lines"]); json.dump(O, open(os.path.join(HERE, "parta137.json"), "w"), indent=1)


if __name__ == "__main__": main()
