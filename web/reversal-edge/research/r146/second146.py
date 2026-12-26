"""Round 146, second calculation: the plain mix once more from the closes alone, share by share, in separate code (nothing imported from chance146 or the rounds before it).
R146_OPEN=1 python3 second146.py -> second146.json. Asked again: honesty of promises, error of the size, calmest fifth. One difference on purpose: here the chance table is one curve per level made with plain counting instead of overlapping levels."""
import os, json, pickle, numpy as np, pandas as pd, sys, warnings; warnings.filterwarnings("ignore")
assert os.environ.get("R146_OPEN") == "1"; HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["RE_WORK"].rstrip("/"); sys.path.insert(0, os.path.join(HERE, "../tadawul"))
import library as LB
def sd(r, k): return r.rolling(k, min_periods=int(.7 * k)).std()
R_ = []
for nm in ("old", "live"):
    if nm == "old": P = LB.panel(start="2001-01-01", end="2012-12-31"); C, VAL, EL = P["C"], P["VAL"], P["elig"]; a, b = "2003-06-01", "2012-12-31"
    else: S = pickle.load(open(f"{WORK}/r100_snapshot.pkl", "rb")); C, VAL, EL = S["PC"], S["VAL"], S["elig"]; a, b = "2013-01-01", "2099-01-01"
    VAL, EL = (x.reindex(index=C.index, columns=C.columns) for x in (VAL, EL)); d = C.index; ln = np.log(C.where(C > 0)); r = ln.diff(); r = r.where(r.abs() <= .25); mix = np.sqrt(sd(r, 20) * sd(r, 250)).fillna(sd(r, 60)); sixty = sd(r, 60); ok = EL.fillna(False).astype(bool) & (VAL.rolling(60, min_periods=20).median() >= 3e6) & C.notna(); ff = C.ffill(); start = max(300, int(np.searchsorted(d.values, np.datetime64(a))))
    for t in range(start, len(d), 5):
        if d[t] > pd.Timestamp(b): break
        j = np.flatnonzero(ok.values[t] & np.isfinite(mix.values[t]) & np.isfinite(sixty.values[t]))
        for h in (5, 10, 21):
            if t + h >= len(d): continue
            z = np.log(ff.values[t + h, j] / C.values[t, j]); y = np.sqrt(np.nanmean(np.nan_to_num(r.values[t + 1:t + h + 1][:, j], nan=np.nan) ** 2, 0)); R_.append(pd.DataFrame(dict(day=d[t], end=d[t + h], h=h, z=z, mix=np.maximum(mix.values[t, j], 1e-4), sixty=np.maximum(sixty.values[t, j], 1e-4), came=y)))
T = pd.concat(R_); T = T[np.isfinite(T.z) & (T.z.abs() < 2)]; T["year"] = T.day.dt.year; T["q"] = T.day.dt.to_period("Q"); edges = np.array([0, .0162, .0297, .0529, 9]); T["lev"] = np.searchsorted(edges, T.mix.values) - 1; out = {}
T = T[T.year >= 2004]; T["u"] = T.z / (T.mix * np.sqrt(T.h)); ask = [(x, s) for x in (.03, .05, .10, .15) for s in "du"]; res = []
for h, Th in T.groupby("h"):
    for q in Th.q[Th.year >= 2020].unique():
        te = Th[Th.q == q]; past = Th[Th.end < q.start_time]
        for lv, g in te.groupby("lev"):
            u = np.sort(past.u[past.lev == lv].values); u = u if len(u) >= 500 else np.sort(past.u.values)
            for x, s in ask:
                k = (np.log(1 - x) if s == "d" else np.log(1 + x)) / (g.mix * np.sqrt(h)); p = np.searchsorted(u, k.values) / len(u); hold = 1 - p if s == "d" else p; came = (np.exp(g.z) - 1 >= -x) if s == "d" else (np.exp(g.z) - 1 <= x); res.append(pd.DataFrame(dict(h=h, x=x, s=s, year=g.year.values, said=hold, came=came.values.astype(float), day=g.day.values)))
A = pd.concat(res)
for k, a in (("2020-26", 2020), ("2023-26", 2023)):
    g = A[A.year >= a]; o = {}
    for (s, h), v in g.groupby(["s", "h"]):
        for lo, hi in ((.8, .9), (.9, .95), (.95, .98)): w = v[(v.said >= lo) & (v.said < hi)]; o[f"{s}{h} {int(lo*100)}+"] = [round(100 * w.said.mean(), 1), round(100 * w.came.mean(), 1), len(w)]
    out[k] = dict(honest=o, short_by_more_than_2=[n for n, v in o.items() if v[1] < v[0] - 2]); t = T[(T.year >= a) & (T.came > 0)]; out[k]["size"] = {int(h): [round(float(np.sqrt(np.mean((np.log(v.came) - np.log(v[c])) ** 2))), 4) for c in ("mix", "sixty")] for h, v in t.groupby("h")}
    w = g[(g.h == 10) & (g.x == .05) & (g.s == "d")].copy(); w["r"] = w.groupby("day").said.rank(pct=True, ascending=False); out[k]["calmest fifth broke, all"] = [round(100 * (1 - w.came[w.r <= .2].mean()), 1), round(100 * (1 - w.came.mean()), 1)]; print(k, "| said, came, cases:", o, "\n   short by more than 2 points:", out[k]["short_by_more_than_2"], "| error of the size [mix, last 60 closes]:", out[k]["size"], "| 5% floor, 10 sessions, broke [calmest fifth, all]:", out[k]["calmest fifth broke, all"])
json.dump(out, open(os.path.join(HERE, "second146.json"), "w"), indent=1)
