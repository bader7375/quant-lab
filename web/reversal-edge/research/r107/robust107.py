"""Round 107, step 14 (design years only): is the find real? Trades a day later, at the next close, only the more traded half, and the flattery taken out. Then the same rule on Saudi and on funds."""
import pool107 as P, brake107 as B, lib107 as M, resid107 as R7, numpy as np, pandas as pd, sys, os, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor


def rule(W, entry=-1.5, line=.8, sell=1., cap=20, gate=True, slots=20, rk="mom6", per_day=5, extra=None):
    ok = W["MS"] > -.59
    if gate: ok = ok & (B.world(W)[0] > -.59)
    c = ok & (W[rk] >= line) & (W["z3"] <= entry)
    if extra is not None: c = c & extra
    return W.eng(c, W[rk], cap, slots=slots, w=1 / slots, per_day=per_day, exit=W["z3"] > sell)


def saudi_feats():
    PN = pickle.load(open(os.path.join(os.environ["RE_WORK"], "r106/panel.pkl"), "rb")); C = PN["C"].loc[:M.CUT]; al = lambda k: PN[k].reindex(index=C.index, columns=C.columns) if k in PN else None
    O = al("O"); H = al("H"); L = al("L"); V = al("V"); H = C if H is None else H; L = C if L is None else L; V = C * 0 + 1 if V is None else V; return P.readings(C, O, H, L, V, al("elig").fillna(False).astype(bool))


def fund_feats(groups=M.EQ):
    Q = M.cached("design"); g = Q["group"].isin(groups); C = Q["C"].loc[:, g.values]; k = C.columns; el = M.distinct(C, Q["V"][k], Q["elig"][k], .95); return P.readings(C, Q["O"][k], Q["H"][k], Q["L"][k], Q["V"][k] / C, el)


def job(a):
    s, nm = a; W = G[s]
    if nm == "as planned": r = W.go(rule(W))
    elif nm == "a day late": r = W.go(rule(W), late=1)
    elif nm == "0.8% a round trip": r = W.go(rule(W), side=.004)
    elif nm == "trades at the next CLOSE": q = W.pan; W.pan = {**q, "Of": q["Cf"]}; r = W.go(rule(W)); W.pan = q
    elif nm == "no world gate": r = W.go(rule(W, gate=False))
    elif nm == "12-1 month leaders": r = W.go(rule(W, rk="mom12"))
    elif nm == "sell z3>0.5": r = W.go(rule(W, sell=.5))
    elif nm == "entry z3<-2": r = W.go(rule(W, entry=-2.))
    elif nm == "10 places of 10%": r = W.go(rule(W, slots=10, per_day=3))
    elif nm == "random days, same stocks pool": rng = np.random.default_rng(11); c = (W["MS"] > -.59) & (B.world(W)[0] > -.59) & (W["mom6"] >= .8) & (rng.random(W["z3"].shape) < .04); r = W.go(W.eng(c, rng.random(c.shape), 9, slots=20, w=.05, per_day=5))
    elif nm == "random stocks, random days": rng = np.random.default_rng(12); c = (W["MS"] > -.59) & (B.world(W)[0] > -.59) & (rng.random(W["z3"].shape) < .008); r = W.go(W.eng(c, rng.random(c.shape), 9, slots=20, w=.05, per_day=5))
    return s, nm, P.row(nm, r, wide=34)


if __name__ == "__main__":
    G = {"ALL 21": P.World(P.OLD), "8 DEVELOPED": P.World(B.DEV), "SAUDI (library)": P.World(["saudi"], {"saudi": saudi_feats()}, start="2002-06-01"), "FUNDS (country, sector, broad)": P.World(["funds"], {"funds": fund_feats()})}
    N = ["as planned", "a day late", "0.8% a round trip", "trades at the next CLOSE", "no world gate", "12-1 month leaders", "sell z3>0.5", "entry z3<-2", "10 places of 10%", "random days, same stocks pool", "random stocks, random days"]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(job, [(s, n) for s in G for n in N]))
    for s in G: print(f"== {s}\n" + " " * 34 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(x for q, n, x in R if q == s))
