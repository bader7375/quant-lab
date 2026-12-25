"""Round 134, step 2: the marks. R (nothing learned) and T (trees that must respect four directions), taught anew every January on all earlier years only.
python3 learn134.py [T] [TU] [TW]      -> <root>/r134/<design|open>/marks_<version>.npz (for us200, us1000 and, in the exam, us2000; TU taught on the US only, TW on the other countries only: for information)"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import facts134 as F, lightgbm as lgb
P = F.P; GAP = 25; SEEDS = (1, 2, 3); H = list(F.HZ).index(10)
PAR = dict(objective="regression", learning_rate=.05, num_leaves=8, feature_fraction=.6, bagging_fraction=.5, bagging_freq=1, max_bin=127, monotone_constraints=[F.FACTS[k] for k in F.NAMES], monotone_constraints_method="basic", verbose=-1, num_threads=int(os.environ.get("LGB", 2)))


def rule(X, w=None):
    """R before it becomes a place. calm: place of the 120-session change x normal(-z3); other weather: normal(-S)."""
    k = F.NAMES.index; return np.where(X[:, k("weather")] > F.CALM, X[:, k("up120")] * F.ndtr(-X[:, k("z3")]), F.ndtr(-X[:, k("S")]))


def place(z, t): x = pd.Series(np.asarray(z, "float64")); g = x.groupby(np.asarray(t)); return ((g.rank() - .5) / g.transform("count")).values                    # 0 to 1 inside the evening's list


def lessons():
    """every third evening of the US 1-1,000 from 1980 and of the other countries from 1997: facts, aim (10 sessions, minus the list's average, cut at +-20%), day, weight."""
    u = np.load(f"{F.ROOT}/us1000.npz"); g = (u["ti"] % 3 == 0) & np.isfinite(u["Y"][:, H]); t = u["ti"][g]; y = u["Y"][g, H]; y = y - pd.Series(y).groupby(t).transform("mean").values; n = pd.Series(1, t).groupby(level=0).transform("size").values; A = dict(X=u["X"][g], y=np.clip(y, -.2, .2), day=u["dates"][t], end=u["dates"][np.minimum(t + GAP, len(u["dates"]) - 1)], w=1. / n, us=np.ones(len(y), bool))
    o = np.load(f"{F.ROOT}/world.npz"); g = np.isfinite(o["Y"][:, H]); key = o["mk"][g].astype("int64") * 100000 + o["ti"][g]; y = o["Y"][g, H]; y = y - pd.Series(y).groupby(key).transform("mean").values; n = pd.Series(1, key).groupby(level=0).transform("size").values; day = o["day"][g]
    B = dict(X=o["X"][g], y=np.clip(y, -.2, .2), day=day, end=day + np.timedelta64(int(GAP * 7 / 5) + 3, "D"), w=1. / n, us=np.zeros(len(y), bool)); return {k: np.concatenate([A[k], B[k]]) for k in A}


def teach(L, sel):
    X, y, w = L["X"][sel], L["y"][sel], L["w"][sel]; w = w / w.mean(); p = dict(PAR, min_data_in_leaf=max(200, int(.005 * .5 * len(y)))); d = lgb.Dataset(X, y, weight=w, free_raw_data=False, params=dict(max_bin=127)); return [lgb.train(dict(p, seed=s, bagging_seed=s, feature_fraction_seed=s), d, 200) for s in SEEDS]


def main(VS=("T",)):
    t0 = time.time(); L = lessons(); print(P.TAG, len(L["y"]), "lessons", int(L["us"].sum()), "of them US", f"{time.time()-t0:.0f} s", flush=True); lists = ["us200", "us1000"] + (["us2000"] if P.OPEN else []); D = {n: np.load(f"{F.ROOT}/{n}.npz") for n in lists}; yr = {n: D[n]["dates"].astype("datetime64[Y]").astype(int)[D[n]["ti"]] + 1970 for n in lists}; X = {n: D[n]["X"] for n in lists}
    O = {f"{v}_{n}": np.full(len(yr[n]), np.nan, "float32") for v in VS for n in lists}; years = range(2020, 2027) if P.OPEN else range(2004, 2020); USE = {}
    for y in years:
        past = L["end"] < np.datetime64(f"{y}-01-01")
        for v, s in (("T", past), ("TU", past & L["us"]), ("TW", past & ~L["us"])):
            if v not in VS: continue
            B = teach(L, s)
            for n in lists: g = yr[n] == y; O[f"{v}_{n}"][g] = np.mean([b.predict(X[n][g], num_threads=int(os.environ.get("LGB", 2))) for b in B], 0)
            if v == "T": g = np.mean([b.feature_importance("gain") for b in B], 0); USE[y] = dict(zip(F.NAMES, (100 * g / g.sum()).round(1).tolist())); [b.save_model(f"{F.ROOT}/T{y}_{i}.txt") for i, b in enumerate(B)]
        print(" ".join(VS), y, int(past.sum()), "lessons", f"{time.time()-t0:.0f} s", flush=True)
    [np.savez(f"{F.ROOT}/marks_{v}.npz", **{k: x for k, x in O.items() if k.startswith(v + "_")}) for v in VS]
    if "T" in VS: json.dump(USE, open(f"{F.ROOT}/use.json", "w")); print("what the trees lean on, first and last lesson:", {k: (USE[min(USE)][k], USE[max(USE)][k]) for k in F.NAMES})


if __name__ == "__main__": main(tuple(sys.argv[1:]) or ("T",))
