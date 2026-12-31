"""Round 151: the document behind the page's tab "Walk-forward" (lab/walk). It opens nothing new: 2020-26 comes from the exam files, 2009-19 is the practice walk again (yearB, the same function), the fan is the 1,536 accounts of exam A.
RE_WORK=... python3 page151.py <out folder>   -> walk.json (about 40 KB) and walk151_years.json here (what each January promised and paid, 2009-26)"""
import os, sys, json, numpy as np, pandas as pd, warnings, multiprocessing as mp; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r147", "../r152", "../tadawul", "../../fable")]
from concurrent.futures import ProcessPoolExecutor
import exam151 as E, live151 as LV, family151 as F
J = lambda n: json.load(open(os.path.join(HERE, n)))


def practice():
    """January 2009 to 2019: the best rule of the five years before, on the library's prices (nothing after 2019 is read)"""
    import library as LB; from back147 import lim
    D = LB.panel(start="2001-01-01", end="2019-12-31"); el = (D["elig"] & (D["VAL"].rolling(60, min_periods=20).median() >= 3e6)).values
    E.W = F.World(D["O"].values, D["H"].values, D["L"].values, D["C"].values, D["VAL"].fillna(0).values, el, D["C"].index, np.array([lim(d) for d in D["C"].index])); V = F.names(); ys = range(2009, 2020); o = []
    with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: Q = list(ex.map(E.yearB, ys))
    for y, (M, top, keep) in zip(ys, Q):
        g = M[M.n1 > 0]; f = lambda ix: (100 * float(M.o1[ix].sum() / max(M.n1[ix].sum(), 1)), int(M.n1[ix].sum())); beh = {b: round(f([i for i in g.index if V[i][0] == b])[0], 2) for b in "riatx"}; i = top[0] if top else None
        o.append(dict(year=y, rule=list(V[i]) if top else None, promised=round(100 * float(M.on[i]), 2) if top else None, paid=round(f([i])[0], 2) if top else None, trades=f([i])[1] if top else 0, best5=round(f(top[:5])[0], 2) if top else None, best20=round(f(top)[0], 2) if top else None, all=round(f(list(g.index))[0], 2), beh=beh))
    return o


def fan():
    with ProcessPoolExecutor(3) as ex: P = list(ex.map(E.acc, [(p, "run") for p in range(3)]))
    M = {}; [M.update(p[0]) for p in P]; d = pd.DatetimeIndex(P[0][1]); S_ = LV.settings(); R = np.array([M[i] for i in range(len(S_))]); L = S_.index(LV.LIVE); A = J("exam151_A_run.json"); out = {}
    w = np.zeros(len(d))
    for c in A["choices_all"]: m = d.year == c["year"]; w[m] = R[c["setting"]][m] if c["promised"] > 0 else 0.
    for a in ("2016-01-01", "2020-01-01", "2023-01-01"):
        m = d >= pd.Timestamp(a); q = np.cumprod(1 + R[:, m], 1); step = 5 if a < "2019" else 5; ix = np.arange(m.sum())[::step]; ix = np.r_[ix, m.sum() - 1] if ix[-1] != m.sum() - 1 else ix; dd = d[m][ix]; pc = np.percentile(q[:, ix], (5, 25, 50, 75, 95), axis=0); r3 = lambda x: [int(round(1e4 * (float(v) - 1))) for v in x]   # change since the start in hundredths of a percent
        out[a[:4]] = dict(d=[int(x.strftime("%Y%m%d")) for x in dd], today=r3(np.cumprod(1 + R[L][m])[ix]), walk=r3(np.cumprod(1 + w[m])[ix]), p5=r3(pc[0]), p25=r3(pc[1]), p50=r3(pc[2]), p75=r3(pc[3]), p95=r3(pc[4]))
    p = {k: LV.perf(w, d, *v) for k, v in LV.WIN.items()}
    for k in p: assert abs(100 * p[k][0] - A["walk_all"][k][0]) < .011, (k, p[k], A["walk_all"][k])                # the same walk as in the exam
    def walk(c_):
        z = np.zeros(len(d))
        for c in c_: m = d.year == c["year"]; z[m] = R[c["setting"]][m] if c["promised"] > 0 else 0.
        return z
    two = lambda r, k: [round(100 * float(np.median(x)), 4) for x in LV.perf(r, d, *LV.WIN[k])[:2]]; K = tuple(LV.WIN)     # four decimals, so that a rounded number on the page is rounded once
    T = dict(today={k: two(R[L], k) for k in K}, walk_all={k: two(w, k) for k in K}, walk_five={k: two(walk(A["choices_five"]), k) for k in K}, walk_near={k: two(walk(A["choices_near"]), k) for k in K}, middle_of_menu={k: two(R, k) for k in K})
    for n in T:
        for k in K: assert all(abs(x - y) < .0051 for x, y in zip(T[n][k], A[n][k][:2])), (n, k, T[n][k], A[n][k])          # the exam's own numbers, before they were rounded
    return out, dict(A, **T), len(S_)


def table(A):
    """growth a year / worst fall, four accounts, three windows"""
    k = ("2016-26", "2020-26", "2023-26"); return dict(win=k, today=[A["today"][x][:2] for x in k], walk=[A["walk_all"][x][:2] for x in k], five=[A["walk_five"][x][:2] for x in k], near=[A["walk_near"][x][:2] for x in k], mid=[A["middle_of_menu"][x][:2] for x in k], better=[A["today_better_than"][x] for x in k])


if __name__ == "__main__":
    out = sys.argv[1]; Y = practice(); B = J("exam151_B_vwap.json"); PL = J("exam151_B_plain.json")
    for c in B["choices"]: y = str(c["year"]); Y.append(dict(year=c["year"], rule=c["rule"], promised=c["promised"], paid=c["paid"], trades=c["trades"], best5=None, best20=None, all=B["all_rules_over"][y], beh={b: v[y] for b, v in B["by_behaviour"].items()}))
    json.dump(Y, open(os.path.join(HERE, "walk151_years.json"), "w"), indent=0); fn, A, n = fan(); g = lambda D, k: [D[k]["over"], D[k]["t_over"], D[k]["trades"]]; ch = [dict(y=c["year"], d=LV.MENU["lines"].index(tuple(c["lines"])), m=LV.MENU["gate"].index(c["gate"]), h=LV.MENU["hold"].index(c["hold"]), o=LV.MENU["order"].index(c["order"]), p=LV.MENU["places"].index(tuple(c["places"])), b=LV.MENU["day"].index(c["day"])) for c in A["choices_all"]]
    W = dict(v=1, asof=A["last"], n=n, fan=fn, table=table(A), choices=ch, live=dict(d=1, m=1, h=2, o=0, p=1, b=0), menu={k: [list(x) if isinstance(x, tuple) else x for x in v] for k, v in LV.MENU.items()}, lines=[bool(x) for x in A["lines"].values()], splits=A["splits"], below=A["below_middle"], middle_place=A["middle_place_of_the_best"], close=A["close_to_today"], by_year=dict(today=A["by_year"]["today"], walk=A["by_year"]["walk"]),
             vwap=dict(n=len(F.names()), last=B["last"], years=[[c["year"], c["promised"], c["paid"], c["trades"], c["rule"], c["all"], [c["beh"][b] for b in "riatx"]] for c in Y], best={k: g(B, k) for k in B if k.startswith("best")}, plain={k: g(PL, k) for k in PL if k.startswith("best")}))
    s = json.dumps(W, separators=(",", ":")); open(os.path.join(out, "walk.json"), "w").write(s); print(len(s), "bytes"); pr, pa = np.array([c["promised"] for c in Y], float), np.array([c["paid"] for c in Y], float)
    for a, b in ((2009, 2019), (2020, 2026), (2009, 2026)): m = np.array([a <= c["year"] <= b for c in Y]); print(a, b, "promised", round(np.nanmean(pr[m]), 2), "paid", round(np.nanmean(pa[m]), 2), "years above 0:", int((pa[m] > 0).sum()), "of", int(m.sum()), "| weighted by trades", round(float(sum(c["paid"] * c["trades"] for c, k in zip(Y, m) if k) / sum(c["trades"] for c, k in zip(Y, m) if k)), 2))
    [print(c["year"], c["rule"], c["promised"], "->", c["paid"], c["trades"], "best5", c["best5"], "best20", c["best20"], "all", c["all"], c["beh"]) for c in Y]
