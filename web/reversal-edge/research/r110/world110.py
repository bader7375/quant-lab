"""Round 110 (PREREG.md; opened data, information only): Rebound 100's rule as a third pot in other countries, next to the Saudi and the US pot.
python3 world110.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__))
for p in ("../r109", "../r108", "../r107"): sys.path.insert(0, os.path.join(H, p))
import crash109 as C, risk109 as RK, lab108 as L, pool107 as P, data107 as D, together108 as T, numpy as np, pandas as pd, pickle, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
EU = "germany netherlands switzerland sweden norway denmark finland austria".split(); FAR = "japan australia singapore hongkong canada".split(); SETS = {"easy": EU + FAR, "europe": EU, "far": FAR, "all": None}
E = [("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("04-26", "2004-01-01", "2026-12-23")]; F = os.path.join(D.ROOT, "feat108")
SZ = {"1": dict(slots=8), "1.5": dict(slots=8, w=.075, w2=.0375), "2": dict(slots=8, w=.10, w2=.05)}
def go(a): k, side, late = a; return W_.go(L.book(W_, G_, **SZ[k]), side=side, late=late, start="2004-01-01")
def f(e): return " ".join(f"{100*S.perf(e, a, b)['g']:+5.1f}/{100*S.perf(e, a, b)['dd']:4.1f}" for _, a, b in E)


if __name__ == "__main__":
    out = {}; print(f"{'':52s}" + " ".join(f"{e[0]:>10s}" for e in E))
    for s, m in SETS.items():
        m = m or sorted(x[:-7] for x in os.listdir(F) if x.endswith("_hi.pkl")); X = {k: pickle.load(open(os.path.join(F, k + "_hi.pkl"), "rb")) for k in m}; W_ = P.World(list(X), X); G_ = np.full((len(W_.dates), 1), 9.); J = [("1", .002, 0), ("1", .003, 0), ("1", .004, 0), ("1", .002, 1)] + ([("1.5", .002, 0), ("1.5", .003, 0), ("1.5", .004, 0), ("2", .003, 0)] if s == "easy" else []); n = pd.DataFrame(W_["el"], W_.dates).sum(1); del X
        with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(go, J))
        for j, (e, i, t) in zip(J, R): print(f"world pot, {s} ({len(m)}), {j[0]}x, {200*j[1]:.1f}% costs{', a day late' if j[2] else '':12s}   ".ljust(52) + f(e) + f" | {len(t)/22.98:3.0f} a year, {100*(t.net>0).mean():2.0f}% won, mean {100*t.net.mean():+5.2f}%, in use {100*float(i.loc['2004':].mean()):2.0f}%; list {n.loc['2004':].median():.0f} a day", flush=True); out[f"{s}|{j[0]}|{200*j[1]:.1f}|{j[2]}"] = e
    SA = C.saudi(); R9 = pickle.load(open(RK.F, "rb")); us = {k: R9[(v, .002, 0)][0].loc["2003-12-31":] for k, v in C.US.items()}; w = out["easy|1.5|0.6|0"]; mix = lambda *q: T.mix(list(q)); PL = {}
    print("\nthe US pot, 1.5x".ljust(53) + f(us["1.5"]))
    for nm, s_, k in (("careful", "L50", "1.5"), ("careful, no Leaders", "A", "1.5"), ("bold", "L75", "2")):
        z = out["easy|1.5|0.6|0"] if k == "1.5" else out["easy|2|0.6|0"]
        for lab, e in ((f"{nm}: 50 Saudi / 50 US", mix((.5, SA[s_]), (.5, us[k]))), (f"{nm}: 50 / 25 US / 25 world (0.6%)", mix((.5, SA[s_]), (.25, us[k]), (.25, z))), (f"{nm}: 34 / 33 / 33", mix((.34, SA[s_]), (.33, us[k]), (.33, z)))): PL[lab] = e; print(lab.ljust(52) + f(e) + " | growth for 1% of fall: " + " ".join(f"{S.perf(e, a, b)['g']/S.perf(e, a, b)['dd']:4.2f}" for _, a, b in E))
    M = pd.concat({"Saudi (Leaders 50%)": SA["L50"], "US": us["1.5"], "world": w}, axis=1, sort=True).ffill().loc["2004":].resample("ME").last().pct_change().dropna(); print("\nhow much they move together (monthly):\n" + M.corr().round(2).to_string())
    a, b = PL["careful: 50 Saudi / 50 US"], PL["careful: 50 / 25 US / 25 world (0.6%)"]; r = lambda e, k: S.perf(e, *E[k][1:])["g"] / S.perf(e, *E[k][1:])["dd"]; g = lambda e, k: S.perf(e, *E[k][1:])["g"]; ok = [sum(r(b, k) > r(a, k) for k in (0, 1, 2)) >= 2 and r(b, 4) > r(a, 4), g(b, 4) >= g(a, 4) - .005, all(g(w, k) > 0 for k in (0, 1, 2)), g(out["easy|1.5|0.8|0"], 2) > 0]
    print("\npass lines: " + ", ".join(f"{i+1}: {'yes' if x else 'NO'}" for i, x in enumerate(ok)) + f" -> {'PASSED (paper only)' if all(ok) else 'not passed: the plan stays at two pots'}")
