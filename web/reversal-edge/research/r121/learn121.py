"""Round 121: the three schools, one model per January and holding time, scores for every Gulf share.   python3 learn121.py            (years up to 2019; with R121_OPEN=1 also 2020-26 for the school chosen on the design years)"""
import lib121 as L, os, sys, json, pickle, time, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor

if __name__ == "__main__":
    t0 = time.time(); T = [L.table(mk) for mk in L.MK]; FE = T[0][2]; G = pd.concat([d for _, d, _ in T], ignore_index=True); sa, fe = L.saudi_rows(); assert list(fe) == list(FE); first, last = int(os.environ.get("R121_FIRST", 2006)), int(L.END[:4]); X = G[FE].values; te = {y: np.flatnonzero((G.date.dt.year == y).values) for y in range(first, last + 1)}; te = {y: i for y, i in te.items() if len(i)}
    schools = sys.argv[1].split(",") if len(sys.argv) > 1 else ["S", "G", "B"]; L._T.update(FE=FE, sa=sa, gulf=G[G.ti % 2 == 0], te=te, X=X); jobs = [(s, y, h) for y in te for s in schools for h in L.HZ if s != "G" or y >= 2006][::-1]; Z = {s: np.zeros(len(G)) for s in schools}; n = {}
    with ProcessPoolExecutor(4) as ex:
        for s, y, h, p, k in ex.map(L.fit, jobs): i = te[y]; Z[s][i] += pd.Series(p).groupby([G.mk.values[i], G.ti.values[i]]).rank(pct=True).values / len(L.HZ); n[s, y] = k
    for s in schools: G["s_" + s] = np.where(np.isin(np.arange(len(G)), np.concatenate(list(te.values()))), Z[s], np.nan).astype("float32")
    pickle.dump(dict(P={mk: T[i][0] for i, mk in enumerate(L.MK)}, D=G[["mk", "date", "ti", "si"] + ["s_" + s for s in schools]]), open(os.path.join(L.ROOT, f"scores_{L.END}.pkl" if "R121_END" in os.environ else f"scores{L.TAG}.pkl"), "wb")); print(len(jobs), "models; training rows in the last year:", {s: n[s, last] for s in schools}, f"{time.time()-t0:.0f}s")
