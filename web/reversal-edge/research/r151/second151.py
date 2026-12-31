"""Rounds 151-152: the two results that passed, worked out a second time from the raw price table with plain loops and pandas (no function of the first calculation is used).
R151_OPEN=1 RE_WORK=... python3 second151.py feet | dips        prints both numbers side by side"""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ["RE_WORK"]
if os.environ.get("R151_OPEN") != "1": raise SystemExit("closed")
S = pickle.load(open(f"{W}/r100_snapshot.pkl", "rb")); C, O, H, L, V = (S[k].astype(float) for k in ("PC", "O", "H", "L", "VAL")); el = S["elig"].reindex(index=C.index, columns=C.columns).fillna(False).astype(bool); C = C.where(C > 0); O = O.reindex(index=C.index, columns=C.columns).where(C.notna()); O = O.where(O > 0); H, L, V = (x.reindex(index=C.index, columns=C.columns) for x in (H, L, V)); V = V.fillna(0)
ok = el & (V.rolling(60, min_periods=20).median() >= 3e6) & C.notna(); P = (H.fillna(C) + L.fillna(C) + C) / 3; Q = (V / P).where((V > 0) & P.notna()); D = C.index; F = C.ffill(); T = len(D)


def atr14(s):
    pc = F[s].shift(1); h, l = H[s].fillna(C[s]), L[s].fillna(C[s]); tr = (pd.concat([h, pc], axis=1).max(axis=1) - pd.concat([l, pc], axis=1).min(axis=1)).where(C[s].notna()); return tr.rolling(14, min_periods=7).mean()


if sys.argv[1] == "feet":
    ev = [t for t in range(int(np.searchsorted(D, pd.Timestamp("2020-01-01"))), T - 21, 5)]; late = ((P * Q).rolling(250000 if False else 20, min_periods=1).sum() / Q.rolling(20, min_periods=1).sum() / P.where(Q.notna() | P.notna()).rolling(20, min_periods=16).mean() - 1).where(Q.notna().rolling(20).sum() >= 16); day = pd.DataFrame(np.nan, D[ev], C.columns); br = pd.DataFrame(np.nan, D[ev], C.columns)
    for s in C.columns:
        if not ok[s].iloc[ev].any(): continue
        p, q, v, c, l = P[s].values, Q[s].values, V[s].where(Q[s].notna()).values, C[s].values, np.fmin(L[s].fillna(C[s]).values, C[s].values); A = atr14(s).values; lo20 = pd.Series(l).rolling(20, min_periods=12).min().shift(1).values; mv = pd.Series(np.where(V[s] > 0, V[s], np.nan)).rolling(60, min_periods=36).mean().values
        for t in ev:
            if not ok[s].iat[t]: continue
            w = v[max(0, t - 249):t + 1]
            if np.isfinite(w).any():
                a = max(0, t - 249) + int(np.flatnonzero(w == np.nanmax(w))[-1]); g = [z for z in range(a, t + 1) if np.isfinite(q[z])]
                if len(g) >= 3: pp, qq = p[g], q[g]; m = (pp * qq).sum() / qq.sum(); sd = max(np.sqrt((qq * (pp - m) ** 2).sum() / qq.sum()), .5 * A[t] if np.isfinite(A[t]) else 0); day.at[D[t], s] = (c[t] - m) / sd if sd > 1e-4 * m else np.nan
            x = [V[s].iat[z] / mv[z] for z in range(max(0, t - 59), t + 1) if np.isfinite(lo20[z]) and np.isfinite(c[z]) and np.isfinite(mv[z]) and V[s].iat[z] > 0 and l[z] < lo20[z] < c[z]]; br.at[D[t], s] = sum(x)
    R = (O.shift(-21) / O.shift(-1) - 1); res = []
    for t in ev:
        i = D[t]; k = ok.loc[i]; k = k[k].index; r = lambda x: (x.rank() - .5) / x.notna().sum() - .5; a = pd.concat([-r(late.loc[i, k]), r(day.loc[i, k]), -r(br.loc[i, k])], axis=1); m = a.fillna(0).mean(axis=1).where(a.notna().sum(axis=1) >= 2); y = R.loc[i, k]; g = m.notna() & y.notna() & (y.abs() < .8)
        if g.sum() >= 30: res.append((i, m[g].corr(y[g], method="spearman")))
    z = pd.Series(dict(res)); f = lambda x: (100 * x.mean(), (lambda b: b.mean() / b.std(ddof=1) * np.sqrt(len(b)))(x.values[:len(x) // 4 * 4].reshape(-1, 4).mean(1))); J = json.load(open(os.path.join(HERE, "exam151_C_sa.json")))["20 sessions"]
    for nm, a in (("2020-26", "2020"), ("2023-26", "2023")): m, t = f(z.loc[a:]); print(f"footprints {nm}: second calculation {m:+.2f} (t {t:+.1f}), first {J[nm]['ic'][0]:+.2f} (t {J[nm]['ic'][1]:+.1f})")
else:
    rows = []; bad = np.log(F).diff().abs()                                     # a step over 25% is a company event: the trade does not count
    r = np.log(F).diff(); lim = np.where(D < pd.Timestamp("2003-01-01"), .10, .10); OO = O.shift(-1) / O - 1; el1 = ok; av = OO.where(el1.shift(0) & (OO.abs() <= .25)); avg = None
    oo = O / O.shift(1) - 1; m = oo.where(ok.shift(1).fillna(False) & ok.shift(1).notna() & (oo.abs() <= .25)); idx = (1 + pd.Series([m.iloc[t][ok.iloc[t - 1]].mean() if t else np.nan for t in range(T)], D).fillna(0)).cumprod().values
    for s in C.columns:
        q, p = Q[s], P[s]; n = q.notna().rolling(20).sum(); sw = q.rolling(20, min_periods=1).sum(); vw = ((p * q).rolling(20, min_periods=1).sum() / sw).where(n >= 16); vv = ((p * p * q).rolling(20, min_periods=1).sum() / sw - vw ** 2).clip(lower=0) ** .5; A = atr14(s); sd = pd.concat([vv, .5 * A], axis=1).max(axis=1); d = ((C[s] - vw) / sd.where(sd > 1e-4 * vw)).values; c, o, v, f, k, st = C[s].values, O[s].values, V[s].values, F[s].values, ok[s].values, bad[s].values; w = vw.values; t = 1
        while t < T - 1:
            if not (k[t] and d[t] <= -2 and not d[t - 1] <= -2 and np.isfinite(o[t + 1]) and v[t + 1] > 0 and o[t + 1] < f[t] * 1.094): t += 1; continue
            e = t + 1
            while e < T - 1 and not c[e] >= w[e] and e - t < 20: e += 1
            x = e + 1
            while x < T and (not np.isfinite(o[x]) or o[x] <= f[x - 1] * .906): x += 1
            if x >= T: break
            if np.nanmax(st[t + 1:x + 1]) <= .25: rows.append((s, t + 1, x, o[x] / o[t + 1] - 1))
            t = e + 1
    Z = pd.DataFrame(rows, columns=["s", "i", "x", "raw"]); Z["on"] = (1 + Z.raw) * .998 / 1.002 - 1 - (idx[Z.x] / idx[Z.i] - 1); Z["y"] = D[Z.i - 1].year; Z["ys"] = D[Z.x].year; Z["mon"] = D[Z.i].year * 12 + D[Z.i].month; o = []
    for y in range(2020, 2027):
        b = Z[(Z.y >= y - 5) & (Z.ys < y)]; g = b.groupby("s").on; n = g.size(); rec = ((g.sum() + 30 * b.on.mean()) / (n + 30))[n >= 5]; third = pd.qcut(rec.rank(method="first"), 3, labels=False); q = Z[(Z.y == y) & Z.s.isin(rec.index)]; o.append(q.assign(g=q.s.map(third)))
    q = pd.concat(o); J = json.load(open(os.path.join(HERE, "../r152/exam152_B_sa.json")))
    for nm, a in (("2020-2026", 2020), ("2023-2026", 2023)): z = q[q.y >= a]; print(f"own dip record {nm}: best third minus worst third, second calculation {100*(z[z.g==2].on.mean()-z[z.g==0].on.mean()):+.2f} on {len(z)} dips, first {J[nm]['best_minus_worst'][0]:+.2f} on {sum(v[2] for v in J[nm]['thirds'].values())} dips")
