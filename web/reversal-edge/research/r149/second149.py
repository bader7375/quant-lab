"""Round 149, second calculation written apart: straight from the price file, one share at a time, no code shared with free149.py. Also the cut-data test.
R149_OPEN=1 python3 second149.py <splits.json>     -> second149.json"""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); assert os.environ.get("R149_OPEN") == "1"
Z = pickle.load(open(os.path.join(os.environ["RE_WORK"], "r100_snapshot.pkl"), "rb")); O, C, V = Z["O"].astype(float), Z["PC"].astype(float), Z["VAL"].astype(float); C = C.where(C > 0); days = C.index[C.notna().sum(axis=1) >= 10]; O, C, V = O.where(O > 0).loc[days], C.loc[days], V.reindex(days)
S = json.load(open(sys.argv[1])); names = {str(c).split("~")[0].split(".")[0]: c for c in C.columns}; rich = V.rolling(60, min_periods=20).median() >= 3e6; old = C.notna().cumsum() >= 120
t = lambda x: x.mean() / x.std() * len(x) ** .5


def run(O, C, days, a, b):
    """a, b = sessions from the first cut-price session: bought at the open of a, sold at the open of b"""
    L = []
    for s, v in S.items():
        if s not in names: continue
        o, c = O[names[s]], C[names[s]].ffill()
        for day, ratio in v:
            if not 1.01 < ratio <= 3: continue
            x = days.searchsorted(pd.Timestamp(day))
            if x + max(a, b, 0) >= len(days) or x + min(a, b) < 130 or (days[x] - pd.Timestamp(day)).days > 6: continue
            i, k = x + a, x + b
            if np.isnan(o.iloc[i]) or o.iloc[i] >= c.iloc[i - 1] * 1.094: continue
            while (np.isnan(o.iloc[k]) or o.iloc[k] <= c.iloc[k - 1] * .906) and k < min(x + b + 10, len(days) - 1): k += 1
            w = np.log(c.iloc[i - 1:k + 1]).diff().abs().max()
            if w > .25: continue
            r = (o.iloc[k] if np.isfinite(o.iloc[k]) else c.iloc[k]) / o.iloc[i] - 1; e = rich.iloc[i - 1] & old.iloc[i - 1]; m = (O.iloc[k] / O.iloc[i] - 1)[e].dropna(); m = m[m.abs() < .6].mean(); L.append((days[i], s, r, (1 + r) * .998 / 1.002 - 1, r - m))
    return pd.DataFrame(L, columns=["day", "s", "raw", "net", "over"])


R = {}
for lab, a, b in (("the rule", -6, -1), ("the five sessions after", 0, 5), ("held over the meeting night", -6, 0)):
    d = run(O, C, days, a, b)
    for w, f, g in (("2013-19", "2013-08-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31")):
        q = d[(d.day >= f) & (d.day <= g)]; D = q.groupby("day")[["raw", "net", "over"]].mean(); R[f"{lab} | {w}"] = dict(trades=len(q), raw=round(100 * D.raw.mean(), 2), net=round(100 * D.net.mean(), 2), t=round(t(D.net), 1), over=round(100 * D.over.mean(), 2), t_over=round(t(D.over), 1), fell=round(100 * float((q.raw < 0).mean()))); print(f"{lab} | {w}", R[f"{lab} | {w}"])
full = run(O, C, days, -6, -1); ok = True
for cut in ("2021-06-30", "2022-09-29", "2024-05-30", "2026-03-31"):
    k = days.searchsorted(pd.Timestamp(cut), side="right"); p = run(O.iloc[:k], C.iloc[:k], days[:k], -6, -1); q = full[full.day.isin(p.day)].merge(p, on=["day", "s"], suffixes=("", "_cut")); same = len(p) and np.allclose(q.raw, q.raw_cut) and np.allclose(q.over, q.over_cut); ok &= bool(same); print("cut at", cut, len(p), "trades, the same:", bool(same))
R["cut-data test"] = "PASS" if ok else "FAIL"; json.dump(R, open(os.path.join(HERE, "second149.json"), "w"), indent=1)
