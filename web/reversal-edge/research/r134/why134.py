"""Round 134, addendum: round 133's four facts (moves of sessions with and without a company report) on every evening and share of this round's lists.
python3 why134.py       -> <root>/r134/<design|open>/why_<list>.npz: Q (place inside the evening's list, 0 to 1; .5 = no reports known), quiet3 (was there a report among the last 3 sessions?)"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import facts134 as F; [sys.path.insert(0, os.path.join(F.HERE, p)) for p in ("../r132", "../r133")]
import facts133 as W, filings132 as R
P, F1 = F.P, F.F1


def table(lists=("us200", "us1000") + (("us2000",) if P.OPEN else ())):
    """the lines of facts133.table for other rows: the market of the beta is the average of every share that could be bought, as there."""
    t0 = time.time(); dates, cols, M = P.load(); C = R.mine(); D = pickle.load(open(f"{P.TOP}/r133/reports.pkl", "rb")); big = np.load(f"{P.DIR}/big.npy"); el, _ = F1.eligible(np.asarray(M["c"]), np.asarray(M["v"]), np.asarray(M["val"]), big, dates)
    lc = np.log(F1.ffill(np.asarray(M["c"], "float32"))).astype("float64"); r = np.diff(lc, axis=0, prepend=np.nan); r[~np.isfinite(r)] = np.nan; mk = np.nan_to_num(np.nanmean(np.where(el, r, np.nan), 1)); r0 = np.nan_to_num(r); T, N = r.shape; f = int(np.searchsorted(dates.values, np.datetime64("2003-06-01")))
    r, r0, mk = r[f:], r0[f:], mk[f:]; T = len(mk); dt = dates[f:]; ok = np.isfinite(r); roll = lambda a: pd.DataFrame(a).rolling(250, min_periods=200).sum().values; n = roll(ok.astype(float)); m2 = mk[:, None]; sr, sm = roll(r0), roll(np.where(ok, m2, 0.)); srm, smm, srr = roll(r0 * m2), roll(np.where(ok, m2 * m2, 0.)), roll(r0 * r0)
    vm = smm / n - (sm / n) ** 2; b = (srm / n - sr / n * sm / n) / vm; se = np.sqrt(np.maximum(srr / n - (sr / n) ** 2 - b * b * vm, 1e-12)); del srm, smm, srr, sr, sm; G = np.zeros((T, N), bool); eight = np.full((T, N), -10 ** 6, "int32")
    for j, s in enumerate(cols):
        x = D.get(C.get(s))
        if x is None: continue
        k = W.sessions(dt, x[0]); g = (k < T) & (k > 0); G[:, j] = W.flags(T, k[g]); u = k[g & (x[1] == 0)]; eight[u, j] = u; eight[:, j] = np.maximum.accumulate(eight[:, j])
    A = {q: (np.cumsum(np.where(g, r0, 0.), 0), np.cumsum(np.where(g, m2, 0.), 0)) for q, g in (("quiet", ~G), ("news", G))}; cg = np.cumsum(G, 0).astype("int32"); print(P.TAG, f"tables {time.time()-t0:.0f} s", flush=True)
    for nme in lists:
        z = np.load(f"{F.ROOT}/{nme}.npz"); ti, si = z["ti"], z["si"]; g = np.flatnonzero(dates.values[ti] >= np.datetime64("2005-01-01")); t, s = ti[g] - f, si[g]
        def part(q, h): a, c = A[q]; L = lambda x: x[t, s] - x[t - h, s]; return (L(a) - b[t, s] * L(c)) / (se[t, s] * np.sqrt(h))
        known = t - eight[t, s] <= 275; X = {"quiet5": part("quiet", 5), "quiet20": part("quiet", 20), "news20": part("news", 20), "news60": part("news", 60)}; v = np.zeros(len(g)); by = pd.Series(t)
        for k, sg in W.FACTS.items(): x = pd.Series(np.where(known, X[k], np.nan)); q = x.groupby(t); v += np.nan_to_num(((q.rank() - .5) / q.transform("count") - .5).values) * sg
        q = pd.Series(v).groupby(t); full = np.full(len(ti), np.nan, "float32"); full[g] = ((q.rank() - .5) / q.transform("count")).values; rep = np.full(len(ti), -1, "int8"); rep[g] = np.where(known, (cg[t, s] - cg[t - 3, s]) > 0, -1); np.savez(f"{F.ROOT}/why_{nme}.npz", Q=full, report3=rep, **{k: (lambda a, w: (a.__setitem__(g, np.where(known, w, np.nan)), a)[1])(np.full(len(ti), np.nan, "float32"), w) for k, w in X.items()})
        print(P.TAG, nme, len(g), "rows,", f"{known.mean():.0%} with reports, a report among the last 3 sessions {np.mean(rep[g][known] == 1):.0%} | {time.time()-t0:.0f} s", flush=True)


if __name__ == "__main__": table()
