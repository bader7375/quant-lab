"""Round 108, step 9 (opened data): the rule in the only form that the old files allow: trades at the next CLOSE (opens before 2003 are often just yesterday's close), and the own market as the only weather gauge
(world funds did not exist). How much does that cost in 2004-26? This sets what can be expected of the exam. Also counts only: how many shares and days the closed files hold."""
import lab108 as L, size108 as Z, data107 as D, pool107 as P, final107 as F7, numpy as np, pandas as pd, sys, os, glob
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n, nm, kw, mode, side = a; W = P.World(["us"], {"us": Z.us(n) if n else D.features("us")}); G = F7.gate(W, D.gauge()) if "world" in mode else np.full((len(W.dates), 1), 9.)
    if "close" in mode: W.pan["Of"] = W.pan["Cf"]
    e, i, t = W.go(L.book(W, G, **kw), side=side); return L.line(nm, e, t, i)
if __name__ == "__main__":
    T = dict(slots=10, w=.10, slots2=10, w2=.05); J = []
    for n in (75, 100, 150, 200): J += [(n, f"{n} most traded, as in round 107", {}, "world", .002), (n, f"{n} most traded, own gauge only", {}, "", .002), (n, f"{n} most traded, next close, own gauge", {}, "close", .002)]
    J += [(100, "100 most traded, next close, own gauge, 0.8% costs", {}, "close", .004), (100, "100 most traded, next close, own gauge, calm half", dict(halves="calm"), "close", .002), (100, "100 most traded, next close, own gauge, bad half", dict(halves="bad"), "close", .002), (100, "100 most traded, 10 x 10% + 10 x 5%, next close, own gauge", T, "close", .002)]
    with ProcessPoolExecutor(3) as ex: print(" " * 58 + " ".join(f"{e[0]:>10s}" for e in L.ERAS) + "\n" + "\n".join(ex.map(one, J)))
    c = {}
    for root, nm in ((os.path.join(D.ST, "new"), "new"), (L.D.R7.W, "old")):
        for d in sorted(glob.glob(root + "/*") + glob.glob(root + "/*/*")):
            m = os.path.basename(d)
            if m not in D.NEW + P.OLD or not os.path.isdir(d): continue
            k = []
            for f in glob.glob(d + "/*.csv"):
                with open(f) as h: h.readline(); k.append(h.readline()[:10])
            c[m] = (len(k), sum(x < "1999" for x in k), sum(x < "2000-07" for x in k), sum(x < "2001-07" for x in k))
    print("foreign files (shares; with prices before 1999; before July 2000; before July 2001): " + "; ".join(f"{m} {v[0]}/{v[1]}/{v[2]}/{v[3]}" for m, v in c.items())); print("sum:", np.array(list(c.values())).sum(0))
