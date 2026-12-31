"""Round 152, the exam (PREREG.md), opened once; needs R151_OPEN=1 (R151_REHEARSE=1 runs the same program on 2013-19).
python3 exam152.py A         which habits last (three windows, and year by year)
python3 exam152.py B sa      the own dip record in Saudi        python3 exam152.py B world    in 40 other countries"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r151", "../r147", "../tadawul", "../../fable")]
from concurrent.futures import ProcessPoolExecutor
import family151 as F, habits152 as H, own152 as OW, dips152 as D2
REH = os.environ.get("R151_REHEARSE") == "1"
if os.environ.get("R151_OPEN") != "1" and not REH and __name__ == "__main__": raise SystemExit("closed: set R151_OPEN=1 (once, after PREREG.md is pushed)")
Y0, Y1, YC = (2013, 2019, 2016) if REH else (2020, 2026, 2023); STEP = ((2010, 2012), (2013, 2015), (2016, 2019)) if REH else ((2017, 2019), (2020, 2022), (2023, 2026)); T0 = time.time(); say = lambda *a: print(*a, flush=True)
LASTED = "beta alone calm jumps limit lumps night fill push spread illiq wick".split(); TRICKS = "shake trap snap keep defend".split()
def save(name, o): json.dump(o, open(os.path.join(os.environ["RE_WORK"] if REH else HERE, f"exam152_{name}.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


def saudi():
    os.environ["R147_OPEN"] = "0" if REH else "1"; from back147 import P, lim
    D = P("live"); return F.World(D.O, D.H, D.L, D.C, D.V, D.el, D.dates, np.array([lim(d) for d in D.dates]), which=["m", "q"]), D


def partA():
    W, D = saudi(); A = H.daily(W.O, W.H, W.L, W.C, W.V, W.el, W.up); y = W.year; win = lambda a, b: H.year(A, (y >= a) & (y <= b), least=(300, 200)); S = [win(*q) for q in STEP]; L1, L2 = H.last(S[0], S[1]), H.last(S[1], S[2]); Yr = {v: H.year(A, y == v) for v in range(Y0 - 1, Y1 + 1)}; O = dict(last=str(W.dates[-1].date()), windows=[f"{a}-{b}" for a, b in STEP], habits={})
    for k in H.NAME:
        if k == "ticket": continue
        yy = [H.last(Yr[v][[k]].reindex(columns=list(H.NAME)), Yr[v + 1][[k]].reindex(columns=list(H.NAME)), tries=2)[k][0] for v in range(Y0 - 1, Y1)]; O["habits"][k] = dict(words=H.NAME[k], first=round(L1[k][0], 2), second=round(L2[k][0], 2), shares=L2[k][2], by_year=[round(float(v), 2) for v in yy], year_to_year=round(float(np.nanmean(yy)), 2), lasts=bool(L1[k][0] >= .25 and L2[k][0] >= .25), middle=round(float(np.nanmedian(S[2][k])), 4))
    q = O["habits"]; O["lasted_again"] = [k for k in LASTED if q[k]["lasts"]]; O["tricks_that_do_not_last"] = [k for k in TRICKS if not q[k]["lasts"]]; O["lines"] = {"1 at least 9 of 12 last again": len(O["lasted_again"]) >= 9, "2 at least 4 of 5 tricks do not last": len(O["tricks_that_do_not_last"]) >= 4}
    save("A", O); [say(f"{k:7} {v['first']:+.2f} {v['second']:+.2f} | year to year {v['year_to_year']:+.2f} {v['by_year']} | {'LASTS' if v['lasts'] else 'does not last'} | {v['words'][:70]}") for k, v in q.items()]; say(O["lines"], len(O["lasted_again"]), len(O["tricks_that_do_not_last"]), round(time.time() - T0), "s")


def thirds(D, R, years, names=None):
    """dips of the traded years with the third of their share (2 = best record)"""
    o = []
    for y in years:
        r = R[y].dropna()
        if len(r) < 12: continue
        if names is not None: r = pd.Series(names.permutation(r.values), r.index)
        q = D[(D.y == y) & D.j.isin(r.index)]; o.append(q.assign(g=q.j.map(pd.qcut(r.rank(method="first"), 3, labels=False))))
    return pd.concat(o, ignore_index=True)


def record(P, y, back=5, k=30, least=5): p = P[(P.y >= y - back) & (P.ys < y)]; m = p.on.mean(); a = p.groupby("j").on.agg(["sum", "size"]); a = a[a["size"] >= least]; return (a["sum"] + k * m) / (a["size"] + k) - m


def diff(q, a, b=9999):
    """best third minus worst third, with t: months as groups"""
    q = q[(q.y >= a) & (q.y <= b)]; hi, lo = q[q.g == 2], q[q.g == 0]; d = hi.on.mean() - lo.on.mean(); u = pd.concat([(hi.on - hi.on.mean()) / len(hi), -(lo.on - lo.on.mean()) / len(lo)]); m = pd.concat([hi.mon, lo.mon]); s = u.groupby(m.values).sum().values; return 100 * d, d / np.sqrt((s ** 2).sum() * len(s) / (len(s) - 1))


def partB_sa():
    W, _ = saudi(); T = OW.trades(W, OW.signals(W)); D = T[T.way == "dip"]; Z = T[T.way != "dip"]; Ys = range(Y0, Y1 + 1); O = dict(last=str(W.dates[-1].date())); own = {y: record(D, y) for y in Ys}; q = thirds(D, own, Ys)
    for nm, a in ((f"{Y0}-{Y1}", Y0), (f"{YC}-{Y1}", YC)):
        z = q[q.y >= a]; O[nm] = dict(best_minus_worst=[round(float(v), 2) for v in diff(q, a)], thirds={w: [round(100 * float(v), 2) if i == 0 else round(float(v), 1) for i, v in enumerate(F.tmonth(z[z.g == g].on.values, z[z.g == g].mon.values))] + [int((z.g == g).sum())] for w, g in (("best", 2), ("middle", 1), ("worst", 0))}, back_at_the_line={w: round(100 * float((z[z.g == g].k - z[z.g == g].i < 20).mean())) for w, g in (("best", 2), ("worst", 0))})
    yy = {y: round(100 * float(g[g.g == 2].on.mean() - g[g.g == 0].on.mean()), 2) for y, g in q.groupby("y")}; O["by_year"] = yy; oth = {}
    for y in Ys: p = Z[(Z.y >= y - 5) & (Z.ys < y)]; w = p.on - p.way.map(p.groupby("way").on.mean()); a = w.groupby(p.j).agg(["sum", "size"]); a = a[a["size"] >= 20]; oth[y] = a["sum"] / (a["size"] + 30)
    O["sorted by the other records"] = [round(float(v), 2) for v in diff(thirds(D, oth, Ys), Y0)]; rng = np.random.default_rng(152); mix = [diff(thirds(D, own, Ys, rng), Y0)[0] for _ in range(100)]; O["names mixed"] = dict(beats=int((np.array(mix) < O[f"{Y0}-{Y1}"]["best_minus_worst"][0]).sum()), middle=round(float(np.median(mix)), 2), highest=round(max(mix), 2))
    info = {}; TB = D2.table(W, depths=(1.5, 2., 2.5))
    for z in (1.5, 2.5): d = TB[TB.depth == z]; info[f"dips of {z}"] = [round(float(v), 2) for v in diff(thirds(d, {y: record(d, y) for y in Ys}, Ys), Y0)]
    for b in (3, 10): info[f"record of {b} years"] = [round(float(v), 2) for v in diff(thirds(D, {y: record(D, y, back=b) for y in Ys}, Ys), Y0)]
    G = OW.signals(W)["dip"]; late = np.vstack([np.zeros((1, G[0].shape[1]), bool), G[0][:-1]]); DL = OW.trades(W, {"dip": (late, G[1], G[2])}); info["bought a day late"] = [round(float(v), 2) for v in diff(thirds(DL, {y: record(DL, y) for y in Ys}, Ys), Y0)]
    c = D.assign(on=F.net(D.raw, .008) - D.avg); z = thirds(c, own, Ys); info["best third after 0.8%"] = round(100 * float(z[z.g == 2].on.mean()), 2); O["shown too"] = info
    a, b = O[f"{Y0}-{Y1}"]["best_minus_worst"], O[f"{YC}-{Y1}"]["best_minus_worst"]; O["lines"] = {"1 best minus worst": a[0] > 0 and a[1] >= 2 and b[0] > 0, "2 better in 5 of 7 years": sum(v > 0 for v in yy.values()) >= 5, "3 other records under half": O["sorted by the other records"][0] < .5 * a[0], "4 real names beat 95 of 100": O["names mixed"]["beats"] >= 95}
    save("B_sa", O); [say(k, json.dumps(v)) for k, v in O.items()]; say(round(time.time() - T0), "s")


def country(mk):
    import world152 as W2
    try: T = W2.trades(mk); Ys = range(Y0, Y1 + 1); q = thirds(T, {y: record(T, y) for y in Ys}, Ys); return mk, [100 * float(q[(q.g == g) & (q.y >= a)].on.mean()) for a in (Y0, YC) for g in (2, 0)] + [len(q)]
    except Exception as e: return mk, repr(e)


def partB_world():
    os.environ["R152_OPEN"] = "0" if REH else "1"; import world152 as W2
    with ProcessPoolExecutor(3) as ex: R = dict(ex.map(country, W2.FOLD))
    A = {k: v for k, v in R.items() if not isinstance(v, str)}; O = dict(countries=len(A), left_out={k: v for k, v in R.items() if k not in A})
    for i, nm in ((0, f"{Y0}-{Y1}"), (2, f"{YC}-{Y1}")): x = np.array([v[i] - v[i + 1] for v in A.values()]); O[nm] = dict(best=round(float(np.mean([v[i] for v in A.values()])), 2), worst=round(float(np.mean([v[i + 1] for v in A.values()])), 2), difference=round(float(x.mean()), 2), t=round(float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))), 1), above=int((x > 0).sum()))
    O["by_country"] = {k: round(v[0] - v[1], 2) for k, v in A.items()}; O["lines"] = {"5 forty countries": O[f"{Y0}-{Y1}"]["difference"] > 0 and O[f"{Y0}-{Y1}"]["t"] >= 2 and O[f"{Y0}-{Y1}"]["above"] >= 27}; save("B_world", O); [say(k, json.dumps(v)) for k, v in O.items()]; say(round(time.time() - T0), "s")


if __name__ == "__main__":
    a = sys.argv[1:]; partA() if a[0] == "A" else partB_sa() if a[1] == "sa" else partB_world()
