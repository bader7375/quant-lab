"""Round 144, second calculation in separate code (nothing imported from learn144, exam144 or second136): option swings row by row from the quote tables, the level, the chance tables, the errors and the penalties.
R131_OPEN=1 R144_OPEN=1 python3 second144.py       -> second144.json; run after exam144.py"""
import os, json, numpy as np, pandas as pd
assert os.environ.get("R144_OPEN") == "1"
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); z = np.load(f"{TOP}/r136/open/rows.npz"); A4 = np.load(f"{TOP}/r136/open/sig_A.npz")["s"].astype(float)          # formula A as round 136 stored it, 5, 10, 21, 42 sessions
d = pd.DatetimeIndex(z["dates"]); ti, si, busy, cols = z["ti"], z["si"], z["busy"] <= 200, [str(c) for c in z["cols"]]; HZ = (5, 10, 21, 42); yr = d.year.values[ti]; rep = pd.DataFrame(z["X"], columns=[str(x) for x in z["names"]])[["u"]]
# option swings, share by share
new = {h: np.full(len(ti), np.nan) for h in HZ}; f = pd.concat([pd.read_pickle(f"{TOP}/r144/chain_{y}.pkl")[["day", "sym", "days", "at"]].assign(sym=lambda x: x["sym"].astype(str)) for y in range(2019, 2027)]); f = f[(f["at"] >= .05) & (f["at"] <= 5)]; ev = pd.DatetimeIndex(np.sort(f.day.unique())); sess = np.searchsorted(d.values, ev.values, side="right") - 1 + 1          # + 1: a quote counts from the next evening on (amendment of 26 December 2026)
want = busy & (d.values[ti] >= np.datetime64("2019-02-01")); by = {k: g for k, g in f.groupby("sym", sort=False)}; rows_of = {}
for r in np.flatnonzero(want): rows_of.setdefault(si[r], []).append(r)
for j, R in rows_of.items():
    g = by.get(cols[j].replace("-", "."))
    if g is None: continue
    G = {k: (x.days.values.astype(float), x["at"].values.astype(float)) for k, x in g.sort_values("days").groupby("day")}
    have = np.searchsorted(ev.values, np.array(list(G), dtype="datetime64[ns]")); have.sort(); hs = sess[have]
    for r in R:
        k = np.searchsorted(sess, ti[r], side="right") - 1                         # the last evening with quotes of any share
        if k < 0 or ti[r] - sess[k] > 5: continue
        q = [G[ev[e]] for e in have[hs == sess[k]]]
        if not q: continue
        days, a = q[-1] if len(q) == 1 else (np.concatenate([x[0] for x in q]), np.concatenate([x[1] for x in q])); o = np.argsort(days, kind="stable"); days, a = days[o], a[o]; var = a * a * days / 365
        for h in HZ:
            H = round(h * 7 / 5); t = float(np.interp(H, days, var)) if days[0] <= H <= days[-1] else var[0] * H / days[0] if H < days[0] else var[-1] * H / days[-1]; new[h][r] = .5 * np.log(max(t, 1e-9) / H * 365 / 252)
print("rows with an option swing:", int(np.isfinite(new[21]).sum()))
# the level: average gap to formula A over everything known 45 sessions before the quarter began -- here on the busy list AND all other rows, so the other rows are needed too
q0 = d.to_period("Q"); first = {p: int(np.flatnonzero(q0 == p)[0]) for p in q0.unique()}; out = dict(lines={})
main = json.load(open(os.path.join(HERE, "exam144.json"))); lev = json.load(open(f"{TOP}/r144/levels144.json")); J = {}
for i, h in enumerate(HZ):
    c = np.array([lev[str(h)].get(str(p), np.nan) for p in q0[ti]]); J[h] = np.where(np.isfinite(new[h]) & np.isfinite(c), .5 * A4[:, i] + .5 * new[h] + c, np.nan)
own = {}
for i, h in enumerate(HZ):                                                       # the level again, from the busy rows alone: must be close to the stored one
    v = []
    for p in q0.unique():
        if p < pd.Period("2020Q1"): continue
        g = np.isfinite(new[h]) & np.isfinite(A4[:, i]) & (ti <= first[p] - 45); v.append([-.5 * float(np.mean(new[h][g] - A4[g, i])), lev[str(h)].get(str(p), np.nan)])
    own[h] = [round(float(np.nanmean([a - b for a, b in v])), 4), round(float(np.nanmax(np.abs([a - b for a, b in v]))), 4)]
print("level from the busy rows alone less the stored one (average, largest):", own)
for k, (a, b) in {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}.items():
    g = busy & (yr >= a) & (yr <= b); r = {}
    for i, h in enumerate(HZ): y = z[f"y{h}"].astype(float); m = g & np.isfinite(y) & np.isfinite(J[h]); r[h] = [round(float(np.sqrt(np.mean((y - A4[:, i])[m] ** 2))), 4), round(float(np.sqrt(np.mean((y - J[h])[m] ** 2))), 4), int(m.sum())]
    out["lines"]["size " + k] = r; print("error of the size", k, r, "| main program:", {h: [v[0], v[1], v[3]] for h, v in main["joined"]["2 size"][k].items()})
# chances with a plain table: outcomes in expected swings, three groups by size of the swing, no smoothing, taught on all earlier evenings of the same forecast (A before the option prices begin)
X = (.05, .10, .15, .20)
def penalties(S):
    P, Y = [], []
    for i, h in enumerate(HZ):
        s = S[h]; R = z[f"R{h}"].astype(float); zed = np.log1p(np.clip(R, -.9999, None)) / (np.exp(s) * np.sqrt(h)); grp = np.digitize(s, np.log([.018, .03])); ph = np.full((len(ti), 8), np.nan)
        for p in q0.unique():
            if p < pd.Period("2020Q1"): continue
            te = np.flatnonzero((q0[ti] == p) & busy & np.isfinite(J[h])); tr = busy & np.isfinite(zed) & (ti <= first[p] - 45)
            for w in range(3):
                t = np.sort(zed[tr & (grp == w)]); e = te[grp[te] == w]
                if not len(e) or len(t) < 500: continue
                for c, x in enumerate(X): sw = np.exp(s[e]) * np.sqrt(h); ph[e, 2 * c] = (np.searchsorted(t, np.log(1 - x) / sw) + .5) / (len(t) + 1); ph[e, 2 * c + 1] = 1 - (np.searchsorted(t, np.log(1 + x) / sw) + .5) / (len(t) + 1)
        P.append(ph); Y.append(np.column_stack([np.where(np.isfinite(R), (R < -x) if s_ == "d" else (R > x), np.nan) for x in X for s_ in "du"]))
    return np.concatenate(P, 1), np.concatenate(Y, 1)
S_A = {h: A4[:, i] for i, h in enumerate(HZ)}; S_J = {h: np.where(np.isfinite(J[h]), J[h], A4[:, i]) for i, h in enumerate(HZ)}; pa, Y = penalties(S_A); pj, _ = penalties(S_J); L = lambda p: np.where(np.isfinite(Y) & np.isfinite(p), -(Y * np.log(np.clip(p, 5e-4, 1 - 5e-4)) + (1 - Y) * np.log(np.clip(1 - p, 5e-4, 1 - 5e-4))), np.nan)
la, lj = L(pa), L(pj); both = np.isfinite(la) & np.isfinite(lj); la, lj = np.where(both, la, np.nan), np.where(both, lj, np.nan)
for k, (a, b) in {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}.items():
    g = busy & (yr >= a) & (yr <= b) & np.isfinite(J[21]); m = np.nanmean(Y[g], 0); base = -(m * np.log(m) + (1 - m) * np.log(1 - m)); e = pd.Series(np.nanmean((la[g] - lj[g]) / base, 1)).groupby(ti[g]).mean(); x = e.dropna().values; n = len(x); u = x - x.mean(); v = u @ u / n + sum(2 * (1 - q / 10) * (u[q:] @ u[:-q]) / n for q in range(1, 10)); out["lines"]["gain " + k] = [round(100 * float(x.mean()), 2), round(float(x.mean() / np.sqrt(v / n)), 1)]; print("smaller penalty, plain table,", k, out["lines"]["gain " + k], "| main program:", main["joined"]["1 gain"][k]["all"])
json.dump(out, open(os.path.join(HERE, "second144.json"), "w"), indent=1)
