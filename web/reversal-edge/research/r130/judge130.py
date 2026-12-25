"""Round 130: rule L (plain) and rule M (learned), January against the other months.   python3 judge130.py   (step 1)      R130_OPEN=1 python3 judge130.py L|M wide|big   (step 2, once, only if step 1 chose it)"""
import sys, os, time, numpy as np, pandas as pd, lightgbm as lgb, lib130 as L
from concurrent.futures import ProcessPoolExecutor
from sklearn.linear_model import Ridge
MK = ["m20", "m250", "many"]; SH = [f for f in L.FE if f not in MK]; C = .996 / 1.004 if False else (1 - .002) / (1 + .002)


def fit(a):
    """taught by the evenings of earlier years only; mo = 12: December evenings, else all other months"""
    big, mo, y = a; D = _D[big]; dec = D.mo == 12 if mo == 12 else D.mo != 12; tr = D[dec & (D.yr < y) & (D.yr >= 1980)]; te = D[dec & (D.yr == y)]
    if mo != 12: tr = tr[tr.sell_yr < y]                                                                                               # results known before 1 January of the year
    if not len(te) or tr.yr.nunique() < 8: return None
    X, Z = tr[["p_" + f for f in SH] + MK].values, te[["p_" + f for f in SH] + MK].values; t = lgb.LGBMRegressor(n_estimators=250, learning_rate=.03, num_leaves=12, min_child_samples=max(100, len(tr) // 150), subsample=.7, subsample_freq=1, colsample_bytree=.5, reg_lambda=5., n_jobs=1, verbose=-1, random_state=130).fit(X, tr.q.values)
    r = Ridge(alpha=200.).fit(np.nan_to_num(X[:, :len(SH)]), tr.q.values); pl = lambda p: pd.Series(p).groupby(te.m.values).rank(pct=True).values; return te.index.values, pl(t.predict(Z)) + pl(r.predict(np.nan_to_num(Z[:, :len(SH)])))


def pick(q, rule): return q[q.r250 < 0].nsmallest(40, "r250") if rule == "L" else q[q.score.notna()].nlargest(40, "score")


def table(D, rule, col="ret", c=C):
    o = []
    for m, q in D.groupby("m"):
        x = pick(q, rule)
        if len(x) >= 10: o.append((m, q.yr.iloc[0], q.mo.iloc[0], (1 + x[col].mean()) * c - 1, q.ret.mean(), len(x), len(q)))
    T = pd.DataFrame(o, columns=["m", "yr", "mo", "r", "avg", "n", "all"]); T["x"] = T.r - T.avg; return T


def tt(a, b): return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


if __name__ == "__main__":
    t0 = time.time(); D0 = pd.read_pickle(f"{L.OUT}/rows{L.TAG}.pkl"); last = 2018 if not L.OPEN else 2025; _D = {}
    for big in (False, True):
        D = D0[D0.big].copy() if big else D0.copy(); D = D[D.groupby("m").ret.transform("size") >= 60]; D["avg"] = D.groupby("m").ret.transform("mean"); g = D.groupby("m"); P = g[SH].rank(pct=True) - .5; P.columns = ["p_" + f for f in SH]; D = pd.concat([D, P.astype("float32")], axis=1); D["q"] = g.ret.rank(pct=True) - .5; D["sell_yr"] = D.yr + (D.mo >= 11); _D[big] = D.reset_index(drop=True)
    jobs = [(b, mo, y) for b in (False, True) for mo in (12, 1) for y in range(1990, last + 1)]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex: R = list(ex.map(fit, jobs))
    for (b, mo, y), r in zip(jobs, R):
        if r is not None: _D[b].loc[r[0], "score"] = r[1]
    if not L.OPEN:
        print("Round 130, step 1: turns up to January 2019.  Average result of a turn after 0.4% costs / over the average share of the list\n"); best = []
        for big in (False, True):
            for rule in ("L", "M"):
                T = table(_D[big], rule); J = T[T.mo == 12]; N = T[T.mo != 12]; nm = f"{'big' if big else 'wide'} list, rule {rule}"; per = lambda a, z: (J[(J.yr >= a) & (J.yr <= z)], N[(N.yr >= a) & (N.yr <= z)]); j, n = per(2004, 2018); a_ = j.r.mean() >= .03 and (j.r > 0).sum() >= 10; t = tt(j.x, n.x); b_ = j.x.mean() - n.x.mean() >= .015 and t >= 2; c_ = j.r.min() >= -.15
                print(f"{nm}: 15 turns 2004/05-2018/19: January {100*j.r.mean():+.2f}% ({(j.r>0).sum()} of {len(j)} above 0, worst {100*j.r.min():+.1f}%), over the average share {100*j.x.mean():+.2f}; the other months {100*n.r.mean():+.2f}% / {100*n.x.mean():+.2f}; difference {100*(j.x.mean()-n.x.mean()):+.2f} points (t {t:.1f}) | (a) {a_} (b) {b_} (c) {c_}")
                print("      older: " + "; ".join(f"{a+1}-{z+1}: January {100*p.r.mean():+.1f}% / {100*p.x.mean():+.1f}, other months {100*q.r.mean():+.1f}% / {100*q.x.mean():+.1f} (t {tt(p.x, q.x):.1f})" for a, z in ((1971, 1979), (1980, 1989), (1990, 2003)) for p, q in (per(a, z),) if len(p) > 3))
                print("      by turn: " + "  ".join(f"{x.yr+1} {100*x.r:+.0f}/{100*x.x:+.0f}" for x in J[J.yr >= 1996].itertuples()))
                if a_ and b_ and c_: best.append((t, rule, big))
        print("\nstep 2:", f"yes, rule {max(best)[1]} on the {'big' if max(best)[2] else 'wide'} list" if best else "no, the round ends")
    else:
        rule, big = sys.argv[1], sys.argv[2] == "big"; T = table(_D[big], rule); J = T[(T.mo == 12) & (T.yr >= 2019)]; N = T[(T.mo != 12)]; print("by turn: " + "  ".join(f"{x.yr+1} {100*x.r:+.1f}/{100*x.x:+.1f}" for x in J.itertuples())); g = np.random.default_rng(130); z = np.zeros(200)
        for y in J.yr: q = _D[big]; q = q[(q.mo == 12) & (q.yr == y) & (q.r250 < 0)].ret.values; z += [(1 + g.choice(q, min(40, len(q)), replace=False).mean()) * C - 1 for _ in range(200)]
        z /= len(J); l = table(_D[big], rule, "late"); l = l[(l.mo == 12) & (l.yr >= 2019)]; A = T[(T.mo == 12) & (T.yr >= 2004)]; B = N[N.yr >= 2004]; ok = [J.r.mean() >= .02 and (J.r > 0).sum() >= 5, J.x.mean() >= .015, J.r.mean() > np.percentile(z, 95), J.r.mean() - .004 > 0 and l.r.mean() > 0, tt(A.x, B.x) >= 2]
        print(f"7 turns: {100*J.r.mean():+.2f}% ({(J.r>0).sum()} above 0), over the average share {100*J.x.mean():+.2f}, random fallen shares middle {100*np.median(z):+.2f}, 95th {100*np.percentile(z,95):+.2f}; a day late {100*l.r.mean():+.2f}; t of all turns {tt(A.x, B.x):.1f}\nlines: {ok}")
    print(f"{time.time()-t0:.0f}s")
