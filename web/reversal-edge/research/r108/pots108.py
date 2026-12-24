"""Round 108, step 8 (opened data): two pots of money. Saudi pot: Strategy A alone (live today) or with the Leaders of round 106. US pot: the rebound rule on the N most traded US shares, places of 5% or 10% of the pot.
How full does the US pot get, and what do the two pots do together (set back to their shares every January)?"""
import lab108 as L, size108 as Z, together108 as T, pool107 as P, data107 as D, final107 as F7, numpy as np, pandas as pd, os, sys, pickle
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(L.HERE, "../r106")); sys.path.insert(0, os.path.join(L.HERE, "../../fable"))
SZ = {"20 x 5% + 20 x 2.5%": {}, "13 x 7.5% + 13 x 3.75%": dict(slots=13, w=.075, slots2=13, w2=.0375), "10 x 10% + 10 x 5%": dict(slots=10, w=.10, slots2=10, w2=.05)}


def us(a):
    n, z = a; W = P.World(["us"], {"us": Z.us(n) if n else D.features("us")}); G = F7.gate(W, D.gauge()); e, i, t = W.go(L.book(W, G, **SZ[z])); late = W.go(L.book(W, G, **SZ[z]), late=1)[0]; hi = W.go(L.book(W, G, **SZ[z]), side=.004)[0]; return e, i, t, late, hi


def saudi():
    import r106 as R6, leaders as LD
    B, X = R6.live_book(); A = LD.strategy_a(B) if "strategy_a" in dir(LD) else None; o = {}
    try: loss = X.get("loss")
    except Exception: loss = None
    for nm, e in (("A alone", [A]), ("A + Leaders 25%", [A, LD.engine(B, loss=loss, w=.025)]), ("A + Leaders 50%", [A, LD.engine(B, loss=loss, w=.05)]), ("A + Leaders 75%", [A, LD.engine(B, loss=loss)])): o[nm] = LD.run(B, e, start="2013-01-01")[0].dropna()
    return o


if __name__ == "__main__":
    f = os.path.join(D.ROOT, "saudi_accounts.pkl")
    if not os.path.exists(f): pickle.dump(saudi(), open(f, "wb"))
    SA = pickle.load(open(f, "rb")); J = [(n, z) for n in (100, 150, 200) for z in SZ]
    with ProcessPoolExecutor(3) as ex: U = dict(zip(J, ex.map(us, J)))
    pickle.dump({k: (v[0], v[1], v[3], v[4]) for k, v in U.items()}, open(os.path.join(D.ROOT, "us_pots.pkl"), "wb")); print(" " * 58 + " ".join(f"{e[0]:>10s}" for e in L.ERAS))
    for (n, z), (e, i, t, late, hi) in U.items(): x = i.loc["2004":]; print(L.line(f"US pot: {n} most traded, {z}", e, t, i) + f" | in use: middle day {100*x.median():.0f}%, 9 of 10 days below {100*x.quantile(.9):.0f}%, 99 of 100 below {100*x.quantile(.99):.0f}%, most {100*x.max():.0f}%")
    print("\nSaudi pot alone and both pots:\n" + " " * 66 + " ".join(f"{e[0]:>10s}" for e in T.E3))
    for k, e in SA.items(): T.show("Saudi pot: " + k, e)
    for k, e in SA.items():
        for (n, z), v in U.items():
            if z.startswith("13"): continue
            for s in (.5,) if z.startswith("20") else (.4, .5, .6): T.show(f"{100*(1-s):.0f}% {k} + {100*s:.0f}% US {n} ({z})", T.mix([(1 - s, e), (s, v[0].dropna())]))
