"""Round 119: trees, a straight line and small neural nets on the same 42 facts.   python3 learners119.py sa|us [open]      (without "open" nothing after 2019 is loaded)"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
BASE = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); MOD = os.path.join(BASE, "r112", "model"); HZ = (5, 10, 20, 60); HERE = os.path.dirname(os.path.abspath(__file__)); _D = FE = None; OPEN = "open" in sys.argv; CUT = pd.Timestamp("2026-12-31" if OPEN else "2019-12-31")


def load(mk):
    global _D, FE
    if _D is None: _D = pd.read_parquet(os.path.join(MOD, f"{mk}.parquet")); _D = _D[_D.date <= CUT]; FE = [f for f in json.load(open(os.path.join(MOD, f"{mk}_feats.json"))) if not f.startswith("x_")]; _D["qm"] = _D[[f"q{h}" for h in HZ]].mean(axis=1, skipna=False)
    return _D


def line(a):
    mk, q = a; D = load(mk); a_ = pd.Timestamp(q); b_ = a_ + (pd.offsets.QuarterEnd(0) if mk == "sa" else pd.offsets.YearEnd(0)); d = np.sort(D.ti[D.date < a_].unique()); te = D[(D.date >= a_) & (D.date <= b_)]; o = []
    for h in HZ:
        tr = D[(D.ti <= d.max() - (h + 2)) & D[f"q{h}"].notna()]; tr = tr[tr.ti % 2 == 0] if mk == "sa" else tr; A = np.nan_to_num(tr[FE].values.astype(float)); w = np.linalg.solve(A.T @ A + 100 * np.eye(A.shape[1]), A.T @ tr[f"q{h}"].values); o.append(np.nan_to_num(te[FE].values.astype(float)) @ w)
    return te.ti.values, te.si.values, np.array(o)


def net(a):
    from sklearn.neural_network import MLPRegressor
    mk, y, seed = a; D = load(mk); a_ = pd.Timestamp(f"{y}-01-01"); d = np.sort(D.ti[D.date < a_].unique()); tr = D[(D.ti <= d.max() - (max(HZ) + 2)) & D.qm.notna()]; tr = tr.sample(min(len(tr), 120000), random_state=seed); te = D[(D.date >= a_) & (D.date <= f"{y}-12-31")]
    m = MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1e-2, batch_size=2048, learning_rate_init=2e-3, max_iter=12, early_stopping=False, random_state=seed).fit(np.nan_to_num(tr[FE].values) * 3.46, tr.qm.values * 3.46); return te.ti.values, te.si.values, m.predict(np.nan_to_num(te[FE].values) * 3.46)


if __name__ == "__main__":
    t0 = time.time(); mk = sys.argv[1]; D = load(mk); print(mk, len(D), "rows", len(FE), "facts", D.date.min().date(), D.date.max().date(), flush=True); Z = pickle.load(open(os.path.join(MOD, f"{mk}_pred.pkl"), "rb")); T, N = Z["M0"].shape; first = 2013 if mk == "sa" else 1994; last = CUT.year; rk = lambda X: pd.DataFrame(X).rank(axis=1, pct=True).values; out = {}
    with ProcessPoolExecutor(4) as ex:
        qs = pd.date_range(f"{first}-01-01", f"{last}-{'10' if mk == 'sa' else '01'}-01", freq="QS" if mk == "sa" else "YS"); X = np.full((len(HZ), T, N), np.nan)
        for i, j, p in ex.map(line, [(mk, str(q.date())) for q in qs]): X[:, i, j] = p
        out["L"] = (sum(rk(x) for x in X) / len(HZ)).astype("float32"); print("line", f"{time.time()-t0:.0f}s", flush=True); Y = np.zeros((5, T, N)); Y[:] = np.nan
        for (m_, y, s), (i, j, p) in zip([(mk, y, s) for y in range(first, last + 1) for s in range(5)], ex.map(net, [(mk, y, s) for y in range(first, last + 1) for s in range(5)])): Y[s, i, j] = p
        out["N"] = (sum(rk(y) for y in Y) / 5).astype("float32"); print("nets", f"{time.time()-t0:.0f}s", flush=True)
    pickle.dump(out, open(os.path.join(BASE, "r112", "model", f"{mk}_pred119{'_open' if OPEN else ''}.pkl"), "wb"))
