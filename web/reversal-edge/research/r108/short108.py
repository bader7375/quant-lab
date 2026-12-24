"""Round 108, step 7 (opened data): is the short list of heavily traded US shares better in general, or only at the one setting? 54 neighbour settings for each length of the list, both costs, a day late,
and random shares from the same short list on the same days (is it the dip, or only the list?)."""
import lab108 as L, stress108 as ST, size108 as Z, data107 as D, pool107 as P, final107 as F7, luck107 as LK, walk107 as WK, numpy as np, pandas as pd, sys, os, pickle
from concurrent.futures import ProcessPoolExecutor
NS = [50, 75, 100, 125, 150, 200, 250, 300, 400, 0]


def world(n): W = P.World(["us"], {"us": Z.us(n) if n else D.features("us")}); return W, F7.gate(W, D.gauge())
def one(n):
    W, G = world(n); o = []; M = []
    for g in WK.GRID: e, i, t = W.go(L.book(W, G, **{k: g[k] for k in ("entry", "line", "sell", "cap")})); q, sh, g15, w = L.measure(e); M.append([q["04-26"]["g"], q["04-26"]["dd"], sh, w, len(t) / 22.97, q["04-26"]["g"] / w, min(q[k]["g"] for k in ("04-12", "13-19", "20-26"))])
    M = np.array(M); r = W.go(L.book(W, G)); nm = f"{n} most traded" if n else "all (about 700)"; o.append(L.line(nm, r[0], r[2], r[1])); a = W.go(L.book(W, G), side=.004)[0]; b = W.go(L.book(W, G), late=1)[0]; f = lambda e: " ".join(f"{100*S['g']:+5.1f}/{100*S['dd']:4.1f}" for S in L.measure(e)[0].values()); o.append(f"    0.8% costs {f(a)}   a day late {f(b)}")
    md = np.median(M, 0); o.append(f"    54 neighbours, middle one: growth {100*md[0]:+.1f}, worst fall {100*md[1]:.1f}, Sharpe {md[2]:.2f} (lowest {M[:,2].min():.2f}), growth / average fall {md[5]:.2f}, trades a year {md[4]:.0f}; lowest growth in any period {100*M[:,6].min():+.1f}")
    tr = r[2].copy(); tr["xe"] = np.where(tr.xo > 0, tr.xo, len(W.dates) - 1); yr = W.dates[tr.d1.values]; el = W["el"]; pools = {"any share of the short list": el, "any strong share of the short list": el & (W["mom6"] >= .8)}
    for k, p in pools.items():
        x = np.array([[np.nansum((v * tr.w.values)[(yr >= a) & (yr <= b)]) for _, a, b in L.ERAS] for v in (LK.swap(W, tr, p, z) for z in range(60))]); me = [np.nansum((tr.net.values * tr.w.values)[(yr >= a) & (yr <= b)]) for _, a, b in L.ERAS]; o.append(f"    against {k}: " + "  ".join(f"{e[0]} {100*me[i]:+.0f} | {100*np.median(x[:, i]):+.0f} beats {100*(x[:, i] < me[i]).mean():.0f}%" for i, e in enumerate(L.ERAS)))
    return "\n".join(o)


if __name__ == "__main__":
    todo = [int(x) for x in sys.argv[1:]] or NS
    with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex: list(ex.map(Z.us, [n for n in todo if n and not os.path.exists(os.path.join(Z.KEEP, f"us_top{n}.pkl"))]))
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex: print("\n".join([" " * 58 + " ".join(f"{e[0]:>10s}" for e in L.ERAS)] + list(ex.map(one, todo))))
