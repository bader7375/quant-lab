"""Round 111, step 4: the 55-year accounts of round 109 (risk109.py) again, on the complete list. Same sizes, same costs, same file format; read by the round 109 scripts when REB=111 is set.
REB=111 python3 risk111.py        -> <root>/risk111.pkl"""
import os, sys; os.environ["REB"] = "111"
import world111 as W1, risk109 as RK, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
if __name__ == "__main__":
    RK.WB, RK.WA = W1.long("all")
    with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: R = {a: (e, i, t) for a, e, i, t in ex.map(RK.job, [(k, c, 0) for k in RK.K for c in RK.COST] + [(k, .002, 1) for k in RK.K])}
    pickle.dump(R, open(RK.F, "wb")); print(len(R), "accounts ->", os.path.basename(RK.F))
