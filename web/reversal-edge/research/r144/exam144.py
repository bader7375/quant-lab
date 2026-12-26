"""Round 144, step 3: the exam of the joined forecast (half formula A, half the option prices), 2020-26 with the check on 2023-26, once. Plan: PREREG.md.
R131_OPEN=1 python3 exam144.py rehearse            invented option swings (formula A + chance): the joined forecast must NOT win; and with a known gain it must win
R131_OPEN=1 python3 exam144.py trunc               the truncation test (forecasts only, no result is shown) -> trunc144.json
R131_OPEN=1 R144_OPEN=1 python3 exam144.py exam    -> exam144.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", ".")]
import second136 as S2, learn136 as N, judge136 as J, facts136 as F, learn144 as L4
AGE = 1          # amendment of 26 December 2026: a quote counts from the NEXT evening on, because the source writes the evening of day t at 06:33 UTC of day t+1 (dolt_log), after the page's morning update
HZ = N.HZ; W = {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}; HI = [(.8, .9), (.9, .95), (.95, .98), (.98, 1.0001)]; TRAP = np.log(1.5)


def twin(B):
    """the same book with formula A alone."""
    A = S2.Book.__new__(S2.Book); A.__dict__ = dict(B.__dict__); A.sig = B.A; A.H = {}; return A


def gain(D, rows, Q, QA, Y, side=None, w=None):
    """how much smaller the log-loss of Q is than that of QA, each question divided by the loss of always saying its average; evening by evening -> mean (in % of that loss), t."""
    c = np.ones(len(N.CELLS), bool) if side is None else (J.DOWN if side == "d" else ~J.DOWN); w = np.ones(len(rows), bool) if w is None else w
    if w.sum() < 200: return None
    m = np.nanmean(Y[w][:, c], 0); z = np.nanmean(J.loss(np.tile(np.clip(m, 1e-3, 1 - 1e-3), (int(w.sum()), 1)), Y[w][:, c]), 0); d = np.nanmean((J.loss(QA[w][:, c], Y[w][:, c]) - J.loss(Q[w][:, c], Y[w][:, c])) / z, 1); e = pd.Series(d).groupby(D.ti[rows][w]).mean().values; return round(100 * float(np.nanmean(e)), 2), round(J.nw(e), 1)


def lines(D, B, tag, limit=2., full=True):
    """all lines of the plan for one version. B: learn144.Joined"""
    t0 = time.time(); A = twin(B); O = {}; ok = {}; rows = np.flatnonzero(B.new & D.busy & (D.year >= 2020)); yr = D.year[rows]; win = {k: (yr >= a) & (yr <= b) for k, (a, b) in W.items()}; print(f"\n== {tag}: {len(rows)} cases, {len(np.unique(D.ti[rows]))} evenings, {len(rows)/max(len(np.unique(D.ti[rows])),1):.0f} shares an evening")
    C, Q, Y = S2.promises(B, rows, HZ, F.XS, 99, "busy"); _, QA, _ = S2.promises(A, rows, HZ, F.XS, 99, "busy")
    # 1 better chances
    O["1 gain"] = {k: {n: gain(D, rows, Q, QA, Y, s, w) for n, s in (("all", None), ("floors", "d"), ("ceilings", "u"))} for k, w in win.items()}; g = O["1 gain"]; ok["1 better chances"] = g["2020-26"]["all"][1] >= 2.5 and g["2023-26"]["all"][1] >= 4 and all(v[0] > 0 for x in g.values() for v in x.values()); O["1 the boss's line, t of 4 in 2020-26 too"] = bool(g["2020-26"]["all"][1] >= 4); print("  1 gain in % of the loss (t):", g, "| t of 4 in 2020-26 too:", O["1 the boss's line, t of 4 in 2020-26 too"])
    O["1 years"] = {int(y): gain(D, rows, Q, QA, Y, None, yr == y) for y in np.unique(yr)}; print("    by year:", O["1 years"])
    # 2 the size
    E = {k: L4.swing_error(B, B.new & D.busy & (D.year >= a) & (D.year <= b)) for k, (a, b) in W.items()}; by = {int(y): L4.swing_error(B, B.new & D.busy & (D.year == y)) for y in np.unique(yr)}; good = sum(np.mean([v[h][1] - v[h][0] for h in HZ]) < 0 for v in by.values()); O["2 size"] = dict(E, years=by, good=int(good)); O["2 less error in %"] = {k: round(100 * float(np.mean([v[h][1] / v[h][0] - 1 for h in HZ])), 1) for k, v in E.items()}; ok["2 the size"] = all(E[k][h][1] < E[k][h][0] for k in E for h in HZ) and good >= 6 and O["2 less error in %"]["2020-26"] <= -3; print("  2 error of the size [A, joined, option price alone without its level, cases]:", E, f"| smaller in {good} of {len(by)} years; change in %:", O["2 less error in %"])
    # 3 the 20 safest. Judged on floors alone (amendment); ceilings are reported
    O["3 safest"] = {}; O["3 worst evenings"] = {}; good3 = True; q21 = D.z["R21"][rows].astype("float64"); q21 = np.where(q21 > -1, q21, np.nan); fell = pd.Series(q21).groupby(D.ti[rows]).mean(); bad = set(fell.index[fell <= fell.quantile(.10)])          # the tenth of evenings after which the average share fell most
    for s in "du":
        c = C.index((21, .10, s)); f = pd.DataFrame(dict(t=D.ti[rows], n=Q[:, c], a=QA[:, c], y=Y[:, c], yr=yr)).dropna(); f["kn"], f["ka"] = f.groupby("t").n.rank(method="first"), f.groupby("t").a.rank(method="first"); three = lambda x: [round(100 * float(x.y[x.kn <= 20].mean()), 2), round(100 * float(x.y[x.ka <= 20].mean()), 2), round(100 * float(x.y.mean()), 2)]
        for k, (a, b) in W.items(): r = O["3 safest"][f"{s} {k}"] = three(f[(f.yr >= a) & (f.yr <= b)]); good3 &= s == "u" or r[0] <= r[1]
        r = O["3 worst evenings"][s] = three(f[f.t.isin(bad)]) + [len(bad), round(100 * float(fell[list(bad)].mean()), 1)]; good3 &= s == "u" or r[0] <= r[1] + 2
    ok["3 the 20 safest floors"] = bool(good3); print("  3 the 20 safest, 10% and 21 sessions, broke of 100 [joined, A, all shares]:", O["3 safest"], "| the tenth of evenings after which the average share fell most [.., evenings, average fall in %]:", O["3 worst evenings"])
    # 4 honest
    O["4 honest"] = {}; fine = {}
    for k, w in win.items():
        for s in "du":
            c = np.array([x[2] == s for x in C]); r = J.honest(Q, Y, w, c, J.GROUPS); ra = J.honest(QA, Y, w, c, J.GROUPS); O["4 honest"][f"{s} {k}"] = [r, ra]; fine[s, k] = all(t >= q - limit for a, _, n, q, t in r if n >= 500 and a >= .8); print(f"  4 {'floors  ' if s == 'd' else 'ceilings'} {k}: joined {J.say(r)}\n{'':28s}A      {J.say(ra)}")
    ok["4 honest floors"] = all(fine["d", k] for k in W); ok["4 honest ceilings"] = all(fine["u", k] for k in W)
    # 5 the traps: option prices expect half as much again as the formula
    gapx = B.x[21][rows] - B.A[21][rows]; tr = np.isfinite(gapx) & (gapx >= TRAP); O["5 traps"] = dict(cases=int(tr.sum()), evenings=int(len(np.unique(D.ti[rows][tr]))), gain={k: gain(D, rows, Q, QA, Y, None, tr & w) for k, w in win.items()})
    for s in "du": c = C.index((21, .10, s)); y = Y[tr][:, c]; O["5 traps"][s] = [round(100 * float(np.nanmean(y)), 1), round(100 * float(np.nanmean(QA[tr][:, c][np.isfinite(y)])), 1), round(100 * float(np.nanmean(Q[tr][:, c][np.isfinite(y)])), 1)]
    v = O["5 traps"]["gain"]; ok["5 the traps"] = bool(v["2020-26"] and v["2020-26"][0] > 0 and v["2020-26"][1] >= 2 and v["2023-26"] and v["2023-26"][0] > 0); print("  5 traps (10%, 21 sessions: broke, A said, joined said):", O["5 traps"])
    # 6 other shares
    o = np.flatnonzero(B.new & ~D.busy & (D.z["busy"] <= 1000) & (D.year >= 2020)); o = o[(D.ti[o] - D.ti[o].min()) % 15 == 0]; _, Qo, Yo = S2.promises(B, o, HZ, F.XS, 99, "busy"); _, Qa, _ = S2.promises(A, o, HZ, F.XS, 99, "busy"); O["6 others"] = {k: gain(D, o, Qo, Qa, Yo, None, (D.year[o] >= a) & (D.year[o] <= b)) for k, (a, b) in W.items()}; ok["6 other shares"] = all(v and v[0] > 0 for v in O["6 others"].values()); print("  6 shares ranked 201 to 1,000:", O["6 others"], f"({len(o)} cases)")
    O["lines"] = {k: bool(v) for k, v in ok.items()}; print("  " + "  ".join(f"{'HOLDS' if v else 'FAILS'} {k}" for k, v in O["lines"].items()), f"| {time.time()-t0:.0f} s", flush=True); return O


def short(D, B):
    """only line 1 and the size, for the stress tests."""
    A = twin(B); rows = np.flatnonzero(B.new & D.busy & (D.year >= 2020)); yr = D.year[rows]; _, Q, Y = S2.promises(B, rows, HZ, F.XS, 99, "busy"); _, QA, _ = S2.promises(A, rows, HZ, F.XS, 99, "busy"); E = L4.swing_error(B, B.new & D.busy & (D.year >= 2020)); return dict(gain={k: gain(D, rows, Q, QA, Y, None, (yr >= a) & (yr <= b)) for k, (a, b) in W.items()}, size={h: v[:2] for h, v in E.items()})


def data():
    t0 = time.time(); D = N.Data(); cols = [str(c) for c in D.z["cols"]]; opt = L4.charged(D.dates, cols, range(2019, 2027)); opt = (opt[0] + AGE, opt[1], opt[2]); print(f"{len(opt[0])} evenings with quotes, {np.isfinite(opt[1][:, :, 4]).sum(1).mean():.0f} shares an evening | {time.time()-t0:.0f} s", flush=True); base = L4.formula(D, range(2007, 2027)); print(f"formula A ready | {time.time()-t0:.0f} s", flush=True); return D, opt, base


def rehearse():
    D, opt, base = data(); rng = np.random.default_rng(144); noise = lambda a, x: np.where(np.isfinite(x), a + rng.normal(0, .18, len(a)) + .08, np.nan); O = dict(invented=lines(D, L4.Joined(D, base, opt, wrong=noise), "option swings invented: formula A + chance (no new knowledge)"))
    y = {h: D.z[f"y{h}"].astype("float64") for h in F.TIMES if f"y{h}" in D.z}; k = [0]
    def knows(a, x):                                                             # half of the true surprise is known: the exam must see it. y7, y15, y30 are not stored as sizes: they take the nearest one
        h = F.TIMES[k[0]]; k[0] += 1; t = y.get(h, y[min(HZ, key=lambda q: abs(q - h))]); t = np.where(np.isfinite(t), t, a); return np.where(np.isfinite(x), a + .5 * (t - a) + rng.normal(0, .18, len(a)), np.nan)
    O["knows"] = lines(D, L4.Joined(D, base, opt, wrong=knows), "option swings that know half of the surprise"); json.dump(O, open(f"{L4.OUT}/rehearsal144.json", "w"), indent=1, default=str)


def trunc():
    """no look-ahead: everything after a cut thrown away (rows, results, option quotes, level, chance table), the forecasts of the last evenings before the cut must stay the same to the last digit."""
    D, opt, base = data(); full = L4.Joined(D, base, opt); O = []; ses, X, G = opt; keys = [k for k in D.z if k not in ("dates", "cols")]
    for cut in ("2020-03-20", "2021-11-12", "2023-08-18", "2026-06-26"):
        t = int(np.searchsorted(D.dates.values, np.datetime64(cut), side="right")) - 1; m = D.ti <= t; E = N.Data.__new__(N.Data); E.__dict__ = dict(D.__dict__); E.z = {k: (v[m] if np.ndim(v) and len(v) == len(m) else v) for k, v in D.z.items()}; E.X = D.X[m]; E.ti = D.ti[m]; E.year = D.year[m]; E.busy = D.busy[m]; E.dates = D.dates[:t + 1]
        for h in F.TIMES:                                                             # results that end after the cut are not known yet
            for k in (f"y{h}", f"R{h}", f"lo{h}", f"hi{h}"):
                if k in E.z: v = E.z[k].astype("float64").copy(); v[E.ti + h > t] = np.nan; E.z[k] = v
        b = S2.Book.__new__(S2.Book); b.__dict__ = dict(base.__dict__, D=E, H={}); b.sig = {h: base.sig[h][m] for h in F.TIMES}; b.p = {h: base.p[h][m] for h in F.TIMES}; b.row = base.row[m]; b.ev = base.ev[base.ev <= t]                # formula A itself was put through this test in round 136
        J2 = L4.Joined(E, b, (ses[ses <= t], X[ses <= t], G[ses <= t])); rows = np.flatnonzero(J2.new & E.busy & (E.ti > t - 60)); idx = np.flatnonzero(m)[rows]; g1 = max(float(np.nanmax(np.abs(J2.sig[h][rows] - full.sig[h][idx]))) for h in F.TIMES); _, Q1, _ = S2.promises(J2, rows, HZ, F.XS, 99, "busy"); _, Q2, _ = S2.promises(full, idx, HZ, F.XS, 99, "busy"); g2 = float(np.nanmax(np.abs(Q1 - Q2))); O.append(dict(cut=cut, cases=len(rows), swing=g1, chance=g2, ok=bool(len(rows) > 100 and g1 < 1e-9 and g2 < 1e-9))); print(f"cut {cut}: {len(rows)} cases, largest difference of the swing {g1:.1e}, of a chance {g2:.1e} -> {'PASS' if O[-1]['ok'] else 'FAIL'}", flush=True)
    json.dump(O, open(os.path.join(HERE, "trunc144.json"), "w"), indent=1); print("truncation test:", "PASS at every cut" if all(o["ok"] for o in O) else "FAIL")


def exam():
    assert os.environ.get("R144_OPEN") == "1"; D, opt, Y = data(); B = L4.Joined(D, Y, opt); json.dump(B.level, open(f"{L4.OUT}/levels144.json", "w")); O = dict(joined=lines(D, B, "the joined forecast, half and half")); ses, X, G = opt; T = {}
    T["level from what came (another way)"] = short(D, L4.Joined(D, Y, opt, level="came")); T["weights taught every quarter"] = short(D, L4.Joined(D, Y, opt, level="taught")); T["the same evening"] = short(D, L4.Joined(D, Y, (ses - AGE, X, G))); T["six sessions old"] = short(D, L4.Joined(D, Y, (ses + 5, X, G)))                                        # the last: what the page would know when nobody renews its list for a week
    for w in (.25, .4, .6, .75, 1.): T[f"share of the option price {w}"] = short(D, L4.Joined(D, Y, opt, share=w))
    rng = np.random.default_rng(1440)
    def mixed(a, x):                                                               # luck: the option swings of the same evening handed to the wrong shares
        o = x.copy()
        for t in np.unique(D.ti[np.isfinite(x)]): i = np.flatnonzero((D.ti == t) & np.isfinite(x)); o[i] = rng.permutation(x[i])
        return o
    T["handed to the wrong shares"] = short(D, L4.Joined(D, Y, opt, wrong=mixed)); O["stress"] = T; [print(f"  {k:32s} {v}") for k, v in T.items()]; json.dump(O, open(os.path.join(HERE, "exam144.json"), "w"), indent=1, default=str)


if __name__ == "__main__": dict(rehearse=rehearse, trunc=trunc, exam=exam)[sys.argv[1]]()
