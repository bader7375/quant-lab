"""Rounds 147 and 148, second calculation: the analyst's own tables, ranks and account (written by another member of the team, before the exam), with the exam's evenings worked out once more in separate code.
Nothing is imported from back147, exam147 or hot148. R147_OPEN=1 python3 second147.py -> second147.json (run after both exams)"""
import os, json, pickle, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
assert os.environ.get("R147_OPEN") == "1"; HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["RE_WORK"].rstrip("/")
old = os.getcwd(); os.chdir(f"{WORK}/r27"); sys.path.insert(0, os.path.join(HERE, "../strat26")); from sectors import industry; os.chdir(old)
S = pickle.load(open(f"{WORK}/r100_snapshot.pkl", "rb")); C = S["PC"]; O, H, L, V, VAL, EL = (S[k].reindex(index=C.index, columns=C.columns) for k in ("O", "H", "L", "V", "VAL", "elig")); d = pd.DatetimeIndex(C.index); cols = [str(c) for c in C.columns]
EL = EL.fillna(False).values.astype(bool) & (VAL.rolling(60, min_periods=20).median().values >= 3e6); O, H, L, C, V, VAL = (x.values.astype(float).copy() for x in (O, H, L, C, V, VAL)); T, N = C.shape; ok = np.isfinite(C) & (C > 0) & np.isfinite(O) & (O > 0)
for X in (O, H, L, C, V, VAL): X[~ok] = np.nan
roll = lambda A, n, f, mp: getattr(pd.DataFrame(A).rolling(n, min_periods=mp), f)().values
def lag(A, k=1): B = np.full(A.shape, np.nan); B[k:] = A[:-k]; return B
Cf = pd.DataFrame(C).ffill().values; step = np.log(C / lag(Cf)); br = np.isfinite(step) & (np.abs(step) > np.log(1.25)); fac = np.exp(np.cumsum(np.where(br, step, 0.)[::-1], 0)[::-1]); fac = np.vstack([fac[1:], np.ones((1, N))]); O, H, L, C = O * fac, H * fac, L * fac, C * fac; Cf = pd.DataFrame(C).ffill().values; pc = lag(Cf)      # earlier prices are scaled so that a company event is no step
pos = np.where(np.isfinite(C), np.arange(T)[:, None], np.nan); cons = (np.arange(T)[:, None] - lag(pd.DataFrame(pos).ffill().values)) == 1; gap = np.r_[0, np.diff(d.values).astype("timedelta64[D]").astype(int)]; week = lambda x: x.dayofweek in ((6, 0, 1, 2, 3) if x >= pd.Timestamp("2013-06-29") else (5, 6, 0, 1, 2))
hole = np.array([t > 0 and sum(week(x) for x in pd.date_range(d[t - 1], d[t])[1:-1]) > 0 for t in range(T)]); cons &= ~hole[:, None]; r1 = np.where(cons, C / pc - 1, np.nan); g = O / pc - 1; buyable = ok & ~(g >= .094); lock = g <= -.094; sell = pd.DataFrame(np.where(ok & ~lock, O, np.nan)).bfill(limit=10).values; sell = np.where(np.isfinite(sell), sell, Cf); EL &= ok
e1 = np.where(EL, r1, np.nan); mk = np.nanmean(e1, 1); mk[np.isfinite(e1).sum(1) < 10] = np.nan; med60 = roll(VAL, 60, "median", 20); tv = pd.Series(np.nansum(np.where(EL, VAL, np.nan), 1)); busy = (tv / tv.rolling(20, min_periods=12).median().shift(1)).values
# blocked evenings, worked out from day to day
block = np.zeros(T, bool); left = 0
for t in range(T):
    left = 15 if gap[t] >= 6 else max(0, left - 1); block[t] = left > 0
for y in range(2010, 2027):
    for m in (2, 5, 8, 11): i = np.flatnonzero((d.year == y) & (d.month == m)); block[i[-5:]] = True
    for m in (3, 6, 9, 12):
        f = pd.Timestamp(y, m, 1); f += pd.Timedelta(days=(4 - f.dayofweek) % 7 + 14); i = np.searchsorted(d.values, np.datetime64(f), side="right") - 1
        if i >= 0 and (d[i].year, d[i].month) == (y, m): block[i:i + 3] = True
sig = (np.nan_to_num(mk, nan=-9) >= .005) & (np.nan_to_num(busy) >= 1.4) & ~block & ~hole
# the three ranks
lr = np.where(np.isfinite(np.log(C / pc)) & cons, np.log(C / pc), np.nan); ml = np.log1p(mk); M = np.where(np.isfinite(lr), ml[:, None], np.nan); R_ = np.where(np.isfinite(M), lr, np.nan); mean = lambda A: roll(A, 120, "mean", 60); beta = (mean(M * R_) - mean(M) * mean(R_)) / (mean(M * M) - mean(M) ** 2); far = Cf / roll(Cf, 250, "max", 60) - 1; r5 = Cf / lag(Cf, 5) - 1; sec = np.array([industry(c.split("~")[0].split(".")[0]) for c in cols]); behind = np.full((T, N), np.nan)
for q in np.unique(sec): j = sec == q; behind[:, j] = r5[:, j] - np.nanmean(np.where(EL[:, j], r5[:, j], np.nan), 1)[:, None]
rank = pd.DataFrame(np.where(EL, med60, np.nan)).rank(axis=1, ascending=False).values; top = (rank <= 60) & EL; score = sum(pd.DataFrame(np.where(top, s * x, np.nan)).rank(axis=1, pct=True).fillna(.5).values for s, x in ((1, beta), (-1, far), (-1, behind))); score = np.where(top, score, -9.)


def book(a, b, cost=.004, delay=0, h=5, n=10, part=.5):
    side = cost / 2; rows = np.flatnonzero((d >= a) & (d <= b)); cash, pos_, out, order, eq, tr = 1., {}, -1, None, [], []
    for t in range(rows[0], rows[-1] + 1):
        if pos_ and t >= out:
            for j, (q, p, t0) in pos_.items(): cash += q * sell[t, j] * (1 - side); tr.append((t0, sell[t, j] * (1 - side) / (p * (1 + side)) - 1))
            pos_ = {}
        if order is not None and t == order[0] and not pos_:
            js = [j for j in order[1] if buyable[t, j]][:n]; money = cash * part
            for j in js: q = money / n / (O[t, j] * (1 + side)); cash -= money / n; pos_[j] = (q, O[t, j], t)
            out = t + h
        eq.append(cash + sum(q * Cf[t, j] for j, (q, _, _) in pos_.items())); k = t - delay
        if k >= rows[0] and sig[k] and (not pos_ or t + 1 >= out): order = (t + 1, [j for j in np.argsort(-score[k], kind="stable") if score[k, j] > -9][:n + 3])
    e = np.r_[1., eq]; y = (d[rows[-1]] - d[rows[0]]).days / 365.25; ev = pd.Series([x[1] for x in tr], index=[x[0] for x in tr]).groupby(level=0).mean(); return [round(100 * (e[-1] ** (1 / y) - 1), 2), round(100 * float((1 - e / np.maximum.accumulate(e)).max()), 1), len(ev), round(100 * float(ev.mean()), 2)], [str(d[t - 1 - delay].date()) for t in ev.index]


W = {"2013-19 (practice)": ("2013-08-13", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}; out = {}; main = json.load(open(os.path.join(HERE, "exam147.json")))
for k, (a, b) in W.items(): r, ev = book(a, b); out[k] = dict(rule=r, dear=book(a, b, cost=.008)[0], late=book(a, b, delay=1)[0]); print(k, "[growth, worst fall, evenings, average trade]", out[k], "| main program:", {n: [v["growth"], v["fall"], v["evenings"], v["average"]] for n, v in main["rule"].items() if n.endswith(k)})
mine = {x[0] for x in main["evenings"]}; his = set(book(*W["2020-26"])[1]); out["evenings"] = dict(both=len(mine & his), only_main=sorted(mine - his), only_here=sorted(his - mine)); print("evenings:", out["evenings"])
# round 148: the hot mark
jump = V / lag(roll(V, 20, "median", 12)); hot = (r1 >= .03) & (jump >= 4) & EL; e = np.full((T, N), np.nan); e[:-1] = np.where(buyable[1:], O[1:], np.nan); s1 = np.full((T, N), np.nan); s1[:T - 2] = sell[2:]; go = s1 / e - 1; avg = np.nanmean(np.where(EL, go, np.nan), 1); m = hot & np.isfinite(go); n_ = m.sum(1); x = np.where(n_ > 0, np.where(m, go, 0).sum(1) / np.maximum(n_, 1), np.nan)
for k, (a, b) in W.items(): q = (d >= a) & (d <= b) & (n_ > 0) & np.isfinite(avg); v, w = 100 * x[q], 100 * (x - avg)[q]; out["hot " + k] = [round(float(v.mean()), 2), round(float(v.mean() / v.std() * np.sqrt(len(v))), 1), round(float(w.mean()), 2), round(float(w.mean() / w.std() * np.sqrt(len(w))), 1), int(q.sum())]; print("hot mark", k, "[raw, plain t, less the average share, plain t, evenings]", out["hot " + k])
json.dump(out, open(os.path.join(HERE, "second147.json"), "w"), indent=1)
