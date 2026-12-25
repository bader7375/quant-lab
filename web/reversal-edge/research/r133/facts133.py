"""Round 133, step 1: moves with and without an official report, on the rows (evening x share) of round 131.
python3 facts133.py        -> <root>/r133/<design|open>/why.npz: F (rows x facts, raw), Z (stretch), last (0 no report in the last 20 sessions, 1 a report, 2 results), known"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r132", "../../fable")]
import panel131 as P, facts131 as F, filings132 as R
FACTS = dict(quiet5=-1, quiet20=-1, news20=1, news60=1); PLAIN = dict(all5=-1, all20=-1, all20b=1, all60=1); ROOT = os.path.join(P.TOP, "r133", P.TAG)


def sessions(dates, t):
    """the first session whose close (16:00 in New York) comes at or after the arrival."""
    close = (pd.DatetimeIndex(dates).tz_localize("America/New_York") + pd.Timedelta(hours=16)).tz_convert("UTC").tz_localize(None).values; return np.searchsorted(close, t, side="left")


def flags(T, k):
    """report sessions: the session of the report and the one after it."""
    g = np.zeros(T, bool); k = k[k < T]; g[k] = True; g[np.minimum(k + 1, T - 1)] = True; return g


def table():
    from engine import stretch_z
    t0 = time.time(); dates, cols, M = P.load("c"); z = np.load(f"{P.DIR}/facts.npz"); ti, si, mk = z["ti"], z["si"], z["mk"].astype("float64"); T, N = len(dates), len(cols); C = R.mine(); D = pickle.load(open(f"{P.TOP}/r133/reports.pkl", "rb")); lc = np.log(F.ffill(np.asarray(M["c"], "float32"))).astype("float64"); r = np.diff(lc, axis=0, prepend=np.nan); r0 = np.nan_to_num(r)
    ok = np.isfinite(r); w = 250; roll = lambda a: pd.DataFrame(a).rolling(w, min_periods=200).sum().values; n = roll(ok.astype(float)); m2 = mk[:, None]; sr, sm = roll(r0), roll(np.where(ok, m2, 0.)); srm, smm, srr = roll(r0 * m2), roll(np.where(ok, m2 * m2, 0.)), roll(r0 * r0); vm = smm / n - (sm / n) ** 2; b = (srm / n - sr / n * sm / n) / vm; se = np.sqrt(np.maximum(srr / n - (sr / n) ** 2 - b * b * vm, 1e-12)); print("betas", round(time.time() - t0), "s", flush=True)
    G = np.zeros((T, N), bool); lastk = np.full((T, N), -10 ** 6, "int32"); res = np.full((T, N), -10 ** 6, "int32"); eight = np.full((T, N), -10 ** 6, "int32")
    for j, s in enumerate(cols):
        x = D.get(C.get(s))
        if x is None: continue
        t, form, rs = x; k = sessions(dates, t); g = k < T; k, form, rs = k[g], form[g], rs[g]; G[:, j] = flags(T, k)
        for A, q in ((lastk, np.ones(len(k), bool)), (res, rs), (eight, form == 0)): u = k[q]; A[u, j] = u; A[:, j] = np.maximum.accumulate(A[:, j])
    def part(g, h):
        """the move of the marked sessions among the last h, market taken out, in own swings."""
        a, c = np.cumsum(np.where(g, r0, 0.), 0), np.cumsum(np.where(g, m2, 0.), 0); L = lambda x: x[ti, si] - x[ti - h, si]; return ((L(a) - b[ti, si] * L(c)) / (se[ti, si] * np.sqrt(h))).astype("float32")
    X = dict(quiet5=part(~G, 5), quiet20=part(~G, 20), news20=part(G, 20), news60=part(G, 60)); every = np.ones_like(G); X.update(all5=part(every, 5), all20=part(every, 20), all60=part(every, 60)); X["all20b"] = X["all20"]
    known = (ti - eight[ti, si] <= 275) & (dates.year.values[ti] >= 2005); Z = stretch_z(pd.DataFrame(np.asarray(M["c"], "float64"))); Z = (Z.values if hasattr(Z, "values") else Z)[ti, si].astype("float32"); last = np.where(ti - res[ti, si] < 20, 2, np.where(ti - lastk[ti, si] < 20, 1, 0)).astype("int8")
    F_ = np.column_stack([np.where(known, X[k], np.nan) for k in list(FACTS) + list(PLAIN)]).astype("float32"); os.makedirs(ROOT, exist_ok=True); np.savez(f"{ROOT}/why.npz", F=F_, names=np.array(list(FACTS) + list(PLAIN)), Z=Z, last=last, known=known); g = (z["rk"] <= 1000) & (dates.year.values[ti] >= 2005)
    print(P.TAG, f"{known[g].mean():.0%} of the rows of the 1,000 most traded since 2005 belong to a company that files 8-K; quiet sessions {1-G[dates.year.values >= 2005].mean():.0%} (all shares); last 20 sessions: none {np.mean(last[g & known] == 0):.0%}, a report {np.mean(last[g & known] == 1):.0%}, results {np.mean(last[g & known] == 2):.0%} | {time.time()-t0:.0f} s")


if __name__ == "__main__": table()
