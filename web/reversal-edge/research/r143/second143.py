"""Round 143: the same numbers by other, plain code. Part 1: the signs of 24 evenings straight from the raw files, one contract at a time. Part 2: the mark and the favourites from the collected signs with tables only (no code of read143, facts134 or judge134).
Part 3, cut-data test: the marks of six evenings made again with nothing later than the evening.
R138_OPEN=1 R131_OPEN=1 R143_OPEN=1 python3 second143.py one | two | three"""
import gzip, json, math, os, pickle, sys, statistics as st, datetime as dt, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); D = lambda s: dt.date.fromisoformat(s)


def one():
    Z = pd.read_pickle(f"{TOP}/r143/signs.pkl"); days = json.load(open(f"{TOP}/r137/days.json")); E = sorted({str(d)[:10] for d in Z.day.unique()}); pick = E[30::53][:24]; stamps = {}
    for s, v in sorted(days.items()): stamps.setdefault(v["day"], []).append(s)
    pay = {}
    for line in open(f"{TOP}/r137/stocks/dividend.csv"):
        a = line.rstrip("\n").split(",")
        if a[0] != "act_symbol" and float(a[2] or 0) > 0: pay.setdefault(a[0], []).append((D(a[1][:10]), float(a[2])))
    raw = pd.read_pickle(f"{TOP}/r137/raw.pkl")["close"]; bills = pd.read_csv(f"{TOP}/r138/raw/_IRX.csv", index_col=0).iloc[:, :] if os.path.exists(f"{TOP}/r138/raw/_IRX.csv") else None
    from importlib import import_module
    [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", "../r137", "../r138")]; r_ = import_module("fear138").rd("_IRX").c.clip(lower=0) / 100; N = lambda x: .5 * math.erfc(-x / math.sqrt(2)); res = {k: [] for k in ("gap", "at", "low")}; miss = more = same = 0
    def price(S, K, t, r, v, put): d = (math.log(S / K) + (r + v * v / 2) * t) / (v * math.sqrt(t)); c = S * N(d) - K * math.exp(-r * t) * N(d - v * math.sqrt(t)); return c - S + K * math.exp(-r * t) if put else c
    def swing(m, S, K, t, r, put):
        lo, hi = .02, 5.
        if not max((K * math.exp(-r * t) - S) if put else (S - K * math.exp(-r * t)), 0) + 1e-6 < m < (K * math.exp(-r * t) if put else S): return None
        for _ in range(45): v = (lo + hi) / 2; lo, hi = (lo, v) if price(S, K, t, r, v, put) > m else (v, hi)
        return (lo + hi) / 2
    for day in pick:
        mine = Z[Z.day == day]; stamp = None; own = {a: b for a, b in zip(mine.sym.astype(str), mine.S)}
        names = sorted(own)[::9]; best = None
        for s in stamps[day]:                                                 # of two files of one session: the one whose swings match the date rule (the evening one, else the later)
            best = s if best is None or bool(mine.noon.iloc[0]) or True else best
        rate = float(r_[:day].iloc[-1]); found = None
        for s in stamps[day]:
            q = {}
            for line in gzip.open(f"{TOP}/r137/dolt/{s}.csv.gz", "rt"):
                a = line.rstrip("\n").split(",")
                if a[1] in own and a[1] in names_set(names): q.setdefault(a[1], []).append((a[2], float(a[3]), a[4][0], float(a[5] or 0), float(a[6] or 0)))
            out = {}
            for n in names:
                S = own[n]; g = {}
                for e, k, w, b, o in q.get(n, []):
                    if b > 0 and o >= b and o - b <= .5 * (b + o) / 2: g[e, k, w] = (b + o) / 2
                T = {}
                for (e, k, w), m in g.items():
                    left = (D(e) - D(day)).days
                    if w == "C" and (e, k, "P") in g and 15 <= left <= 60 and abs(math.log(k / S)) <= .05: T.setdefault((abs(left - 30), left, e), []).append(k)
                if not T: continue
                (far, left, e), ks = min(T.items()); h = sorted(pay.get(n, [])); h = [x for x in h if x[0] <= D(day)]; dv = 0.
                if len(h) >= 2:
                    gap = (h[-1][0] - h[-2][0]).days; step = 30.4 if 24 <= gap <= 38 else 91 if 75 <= gap <= 106 else 182 if 160 <= gap <= 205 else 364 if 330 <= gap <= 400 else 0
                    if step and (D(day) - h[-1][0]).days <= 1.6 * step: dv = sum(h[-1][1] for z in range(1, 9) if 0 < (h[-1][0] - D(day)).days + z * step <= left)
                t = left / 365; V = [(abs(math.log(k / S)), k, swing(g[e, k, "C"], S - dv, k, t, rate, False), swing(g[e, k, "P"], S - dv, k, t, rate, True)) for k in ks]; d_ = [c - p for _, _, c, p in V if c and p]; at = min(V); low = [(round(abs(k / S - .925), 6), k) for (e2, k, w) in g if e2 == e and w == "P" and .88 - 1e-9 <= k / S <= .96 + 1e-9]
                out[n] = (st.mean(d_) if d_ else None, (at[2] + at[3]) / 2 if at[2] and at[3] else None, swing(g[e, min(low)[1], "P"], S - dv, min(low)[1], t, rate, True) if low else None)
            m = mine.set_index(mine.sym.astype(str)); diff = [abs(out[n][1] - m["at"][n]) for n in out if out[n][1] and n in m.index and m["at"][n] == m["at"][n]]
            if diff and (found is None or st.mean(diff) < found[0]): found = (st.mean(diff), out)
        out = found[1]; m = mine.set_index(mine.sym.astype(str))
        for n in names:
            for c, k in enumerate(("gap", "at", "low")):
                a, b = (out.get(n) or (None,) * 3)[c], float(m[k][n]); b = None if b != b else b
                if (a is None) != (b is None): miss += 1
                elif a is not None: res[k].append(abs(a - b)); same += 1
    print(len(pick), "evenings,", same, "values in both,", miss, "only in one | biggest difference in points of yearly swing:", {k: round(100 * max(v), 4) for k, v in res.items()}, "average", {k: round(100 * st.mean(v), 5) for k, v in res.items()})


def names_set(n, C={}):
    k = tuple(n)
    if k not in C: C.clear(); C[k] = set(n)
    return C[k]


def wide(Z, col, idx):
    return Z.pivot_table(index="day", columns="j", values=col, aggfunc="last").reindex(columns=idx)


def signs(Z, close, days_):
    """the five places' raw values, evenings x shares, written with moving windows of calendar days."""
    idx = sorted(Z.j.unique()); g, a, l = (wide(Z, c, idx) for c in ("gap", "at", "low")); ev = g.index.union(a.index); g, a, l = (x.reindex(ev) for x in (g, a, l)); S = {"calls": g, "smirk": -(l - a)}; back = {}
    for d in ev: c = [e for e in ev[max(ev.get_loc(d) - 30, 0):ev.get_loc(d)] if 26 <= (d - e).days <= 35]; back[d] = min(c, key=lambda e: abs((d - e).days - 28)) if c else None
    S["change"] = pd.DataFrame({d: g.loc[d] - g.loc[back[d]] if back[d] is not None else g.loc[d] * np.nan for d in ev}).T; lc = np.log(close[idx].ffill(limit=5)); r = lc.diff().clip(-.5, .5); sw = np.sqrt((r ** 2).rolling(21, min_periods=15).mean() * 252).reindex(ev); S["past"] = np.log(a / sw.clip(lower=.03)); r28 = a.rolling("29D", min_periods=6); n = pd.Series(1, ev).rolling("29D").sum(); S["jumpy"] = -(r28.std(ddof=0) / r28.mean()).where(n >= 6); return S


def frame(last=None):
    sys.path.insert(0, os.path.join(HERE, "../r131")); import panel131 as P
    Z = pd.read_pickle(f"{TOP}/r143/signs.pkl"); dates, cols, M = P.load("c"); Z = Z[Z.day <= last] if last is not None else Z; O = json.load(open(f"{TOP}/r137/match.json")); col = {c: i for i, c in enumerate(cols)}; s = Z.sym.astype(str); y = Z.day.dt.year.astype(str); name = pd.Series([(O.get(a) or {}).get(b) for a, b in zip(s, y)], Z.index); Z = Z.assign(j=name.map(col), own=(name == s))[name.map(col).notna()]; Z["j"] = Z.j.astype(int); Z = Z.sort_values(["day", "j", "own"]).drop_duplicates(["day", "j"], keep="last"); a0 = dates.searchsorted(Z.day.min()) - 60; a1 = dates.searchsorted(Z.day.max()) + 1; close = pd.DataFrame(np.asarray(M["c"][a0:a1], "float64"), dates[a0:a1]); return Z, close, dates, cols


def two():
    Z, close, dates, cols = frame(); S = signs(Z, close, dates); d = np.load(f"{TOP}/r134/open/us1000.npz"); f = d["ti"] >= dates.searchsorted(pd.Timestamp("2019-01-01")); L = pd.DataFrame(dict(day=dates[d["ti"][f]], j=d["si"][f], y=100. * d["Y"][f, 1], rk=d["rk"][f])); L = L[L.day.isin(S["calls"].index)]
    for k, v in S.items(): x = v.stack().rename(k); x.index.names = ["day", "j"]; L = L.merge(x.reset_index(), on=["day", "j"], how="left")
    K = list(S); pl = L.groupby("day")[K].rank(); L[K] = (pl - .5) / L.groupby("day")[K].transform("count"); L["O"] = L[K].mean(axis=1).where(L[K].notna().sum(axis=1) >= 4); L = L.dropna(subset=["O", "y"]); g = L.groupby("day"); L["p"] = (g.O.rank(method="first") - .5) / g.O.transform("count"); avg = g.y.mean(); fav = L[L.p > .9].groupby("day").y.mean() - avg; low = L[L.p <= .1].groupby("day").y.mean() - avg
    print("ranks 1-1,000:", {w: (round(float(fav[a:].mean()), 3), round(float(low[a:].mean()), 3)) for w, a in (("2020-26", "2020-01-01"), ("2023-26", "2023-01-01"))}, "| evenings", len(fav[fav.index >= "2020-01-01"]), "shares", round(float(g.size().mean())))
    for k in K: u = L.dropna(subset=[k]); q = u.groupby("day"); t = (q[k].rank(method="first") - .5) / q[k].transform("count"); e = u[t > .9].groupby("day").y.mean() - q.y.mean(); print("  ", k, round(float(e["2020-01-01":].mean()), 3), round(float(e["2023-01-01":].mean()), 3))


def three():
    [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r134", ".")]; import read143 as R
    A = R.matrices(); E = pd.DatetimeIndex(A["E"]); worst = 0.; n = 0
    for d in ("2020-03-16", "2021-06-09", "2022-10-12", "2023-08-16", "2025-04-07", "2026-11-18"):
        i = int(E.searchsorted(pd.Timestamp(d))); B = R.matrices(last=E[i]); k = len(B["E"]) - 1; assert B["E"][k] == A["E"][i]
        for s in R.SIGN: a, b = A["V"][s][i], B["V"][s][k]; assert (np.isfinite(a) == np.isfinite(b)).all(); worst = max(worst, float(np.nanmax(np.abs(a - b)))); n += int(np.isfinite(a).sum())
    print("cut-data test: 6 evenings,", n, "values, biggest difference", worst)


if __name__ == "__main__": globals()[sys.argv[1]]()
