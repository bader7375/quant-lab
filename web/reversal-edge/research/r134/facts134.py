"""Round 134, step 1: 13 facts of every share on every evening, from daily open, high, low and close alone, and what the next two weeks brought.
The recipe is written once (`matrices`) and used for the US, for the other countries, and as the pattern for the page's own code.
python3 facts134.py us | world      -> <root>/r134/<design|open>/{us200,us1000,us2000}.npz, world.npz"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r131"))
import panel131 as P, facts131 as F1
from numba import njit
from scipy.special import ndtr
ROOT = os.path.join(P.TOP, "r134", P.TAG)
# name: direction the learner must respect (+1 more is better, -1 less is better, 0 free)
FACTS = dict(up120=1, up250=1, high=0, z3=-1, own3=0, S=0, jump=0, gap3=0, low=0, wild=-1, weather=0, mdip=0, crowd=0); NAMES = list(FACTS); PLACES = ("up120", "up250", "high", "wild"); CALM = -.59; HZ = (5, 10, 20)


def rolls(x, k, need):                                                   # sum over the last k sessions, unknown when fewer than `need` are known
    return pd.DataFrame(x).rolling(k, min_periods=need).sum().values


def std60(x): return pd.DataFrame(x).rolling(60, min_periods=40).std().values


def lag(x, k): y = np.full_like(x, np.nan); y[k:] = x[:-k]; return y


def matrices(o, h, l, c, gauge):
    """o,h,l,c: sessions x shares. gauge: the shares that make the market's average (sessions x shares, True/False). Returns the facts as tables, the places still to be made inside each list."""
    lc = np.log(F1.ffill(np.asarray(c, "float64"))); r = np.clip(np.diff(lc, axis=0, prepend=np.full((1, lc.shape[1]), np.nan)), -.25, .25); n = np.maximum((gauge & np.isfinite(r)).sum(1), 1); m = np.where(gauge & np.isfinite(r), r, 0.).sum(1) / n; O = {}
    sd = std60(r); sm = std60(m[:, None])[:, 0]; z = lambda k: rolls(r, k, max(1, int(.8 * k))) / (lag(sd, k) * np.sqrt(k)); z3 = z(3); O["z3"] = z3.astype("float32"); O["S"] = ((z(10) + z(20) + z(60)) / 3).astype("float32")
    O["weather"] = rolls(m[:, None], 60, 48)[:, 0] / (lag(sm, 60) * np.sqrt(60)); O["mdip"] = rolls(m[:, None], 3, 3)[:, 0] / (lag(sm, 3) * np.sqrt(3)); O["crowd"] = (gauge & (z3 <= -1.5)).sum(1) / np.maximum((gauge & np.isfinite(z3)).sum(1), 1)
    r0 = np.nan_to_num(r); k = 250; a = lambda x: rolls(x, k, k); sr, srm = a(r0), a(r0 * m[:, None]); s1, s2 = a(m[:, None]), a((m * m)[:, None]); beta = (srm - sr * s1 / k) / np.maximum(s2 - s1 * s1 / k, 1e-12); del sr, srm
    s3 = lag(sd, 3); q = s3 * np.sqrt(3); O["own3"] = ((rolls(r0, 3, 3) - beta * rolls(m[:, None], 3, 3)) / q).astype("float32"); O["jump"] = (pd.DataFrame(r).rolling(3, min_periods=2).min().values / s3).astype("float32")
    g = np.log(np.where(np.asarray(o) > 0, o, np.nan)) - lag(lc, 1); O["gap3"] = (rolls(np.where(np.isfinite(g) & (np.abs(g) < .5), g, 0.), 3, 3) / q).astype("float32")
    H = pd.DataFrame(np.asarray(h, "float64")).rolling(3, min_periods=1).max().values; L = pd.DataFrame(np.asarray(l, "float64")).rolling(3, min_periods=1).min().values; w = H - L; O["low"] = np.where(w > 0, np.clip((np.exp(lc) - L) / np.where(w > 0, w, 1), 0, 1), .5).astype("float32")
    O["wild"] = sd.astype("float32"); O["up120"] = (lc - lag(lc, 120)).astype("float32"); O["up250"] = (lag(lc, 21) - lag(lc, 250)).astype("float32"); O["high"] = (lc - pd.DataFrame(lc).rolling(250, min_periods=200).max().values).astype("float32"); return O, z3


@njit(cache=True)
def bounce(of, z3, ti, sj, hold):
    """sold at the open after the first close with z3 above +1, or after `hold` sessions. -> entry day, exit day (-1: not finished)"""
    n = len(ti); a = np.full(n, -1); b = np.full(n, -1); T = of.shape[0]
    for k in range(n):
        d = ti[k] + 1; j = sj[k]
        if d >= T or not of[d, j] > 0: continue
        a[k] = d; t = d
        while t < T and not (z3[t, j] > 1 or t - d + 1 >= hold): t += 1
        if t + 1 < T: b[k] = t + 1
    return a, b


def rows(dates, M, O, z3, el, first, step=1):
    """el: the list (sessions x shares). One row per share and evening: facts (places inside this list), results against the list's own average."""
    wk = np.arange(first, len(dates), step); ei, sj = np.nonzero(el[wk]); ti = wk[ei]; X = np.empty((len(ti), len(NAMES)), "float32")
    for q, k in enumerate(NAMES):
        x = O[k]; X[:, q] = x[ti] if x.ndim == 1 else x[ti, sj]
    df = pd.DataFrame({k: X[:, NAMES.index(k)] for k in PLACES}); g = df.groupby(ti); n = g.transform("count"); pl = (g.rank() - .5) / n                     # places from 0 to 1 inside the list
    for k in PLACES: X[:, NAMES.index(k)] = pl[k].values
    c = F1.ffill(np.asarray(M["c"], "float32"), 60); o = np.asarray(M["o"], "float32"); of = pd.DataFrame(np.where(np.isfinite(o) & (o > 0), o, c)).bfill(limit=3).values.astype("float64"); T = len(dates); Y = np.full((len(ti), len(HZ) + 2), np.nan, "float32")
    for q, k in enumerate(HZ): b = ti + 1; e = b + k; g = e < T; Y[g, q] = np.minimum(of[e[g], sj[g]] / of[b[g], sj[g]] - 1, 2.)
    a, b = bounce(of, z3, ti.astype("int64"), sj.astype("int64"), 20); g = (a >= 0) & (b >= 0); Y[g, len(HZ)] = np.minimum(of[b[g], sj[g]] / of[a[g], sj[g]] - 1, 2.); Y[g, len(HZ) + 1] = b[g] - a[g]
    dr = of[1:] / of[:-1] - 1; ok = el[:-1] & np.isfinite(dr) & (np.abs(dr) < 2); avg = np.r_[0., np.where(ok, dr, 0.).sum(1) / np.maximum(ok.sum(1), 1)]; A = np.cumprod(1 + avg)      # the list's average share from open to open (members of the evening before)
    return dict(ti=ti.astype("int32"), si=sj.astype("int32"), X=X, Y=Y, A=A)


def us():
    t0 = time.time(); dates, cols, M = P.load(); M = {k: np.asarray(v) for k, v in M.items()}; M["big"] = np.load(f"{P.DIR}/big.npy"); el, med = F1.eligible(M["c"], M["v"], M["val"], M["big"], dates); rk = pd.DataFrame(np.where(el, med, np.nan)).rank(axis=1, ascending=False, method="first").values
    O, z3 = matrices(M["o"], M["h"], M["l"], M["c"], rk <= 200); os.makedirs(ROOT, exist_ok=True); f = int(np.searchsorted(dates.values, np.datetime64("1980-01-01"))); print(f"facts {time.time()-t0:.0f} s", flush=True)
    for n, lo, hi in (("us200", 0, 200), ("us1000", 0, 1000)) + ((("us2000", 1000, 2000),) if P.OPEN else ()):
        R = rows(dates, M, O, z3, (rk > lo) & (rk <= hi), f); R["rk"] = rk[R["ti"], R["si"]].astype("int16"); np.savez(f"{ROOT}/{n}.npz", dates=dates.values.astype("datetime64[D]"), cols=np.array(cols), **R); print(P.TAG, n, len(R["ti"]), "rows", f"{time.time()-t0:.0f} s", flush=True)


def tables(mk, folder):
    """one other market as tables (the lines of world131.market: Yahoo's wrong jumps taken out, days on which almost nobody traded dropped)."""
    sys.path.insert(0, os.path.join(HERE, "../r107")); import clean107 as CL, strict107 as ST, glob
    D = {}; B = {}
    for f in sorted(glob.glob(folder + "/*.csv")):
        d = CL.read(f).loc["1985-01-01":P.END]
        if len(d) < 300: continue
        k, _ = CL.fix(d); z, b = ST.jumps(d.close * k); k = k * z; f0 = lambda x: x.where(x > 0); s = os.path.basename(f)[:-4]; D[s] = pd.DataFrame(dict(o=f0(d.open) * k, h=f0(d.high) * k, l=f0(d.low) * k, c=d.close * k, v=d.volume, val=d.volume * d.close)); B[s] = b & (z == z.shift(1).fillna(1.))
    if len(D) < 15: return None
    idx = pd.DatetimeIndex(sorted(set().union(*[x.index for x in D.values()]))); al = lambda q: pd.DataFrame({s: D[s][q] for s in D}).reindex(idx); M = {k: al(k) for k in ("o", "h", "l", "c", "v", "val")}; M["v"] = M["v"].where(M["v"] > 0); n = (M["v"].notna()).sum(1); md = n.rolling(21, min_periods=1).median().shift(1).fillna(n); keep = ~((n < .3 * md) & (md >= 5)) & (n > 0)
    M = {k: v.loc[keep].where(M["v"].loc[keep].notna()).values.astype("float32") for k, v in M.items()}; dates = idx[keep.values]; o, c = M["o"], M["c"]; bad = ~(o > 0) | (np.abs(o / c - 1) > .25); oc = np.where(bad, c, o); M["h"] = np.fmax(M["h"], np.fmax(oc, c)); M["l"] = np.fmin(M["l"], np.fmin(oc, c)); M["o"] = np.where(bad, np.nan, o).astype("float32"); M["v"] = np.nan_to_num(M["v"]); M["val"] = np.nan_to_num(M["val"])
    M["big"] = pd.DataFrame(B).reindex(idx, fill_value=False).fillna(False).loc[keep.values].values.astype(bool); return dates, list(D), M


def one_market(a):
    mk, folder = a; q = tables(mk, folder)
    if q is None: return mk, None
    dates, cols, M = q; el, _ = F1.eligible(M["c"], M["v"], M["val"], M["big"], dates, 0.); O, z3 = matrices(M["o"], M["h"], M["l"], M["c"], el); n = el.sum(1); el = el & (n >= 15)[:, None]; f = int(np.searchsorted(dates.values, np.datetime64("1997-01-01")))
    if not el[f:].any(): return mk, None
    R = rows(dates, M, O, z3, el, max(f, 260), 3); R["day"] = dates.values[R["ti"]].astype("datetime64[D]"); R.pop("A"); return mk, R


def world():
    import world131 as W; from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); os.makedirs(ROOT, exist_ok=True)
    with ProcessPoolExecutor(4) as ex: R = {k: v for k, v in ex.map(one_market, list(W.markets().items())) if v is not None}
    names = sorted(R); np.savez(f"{ROOT}/world.npz", names=np.array(names), mk=np.concatenate([np.full(len(R[m]["ti"]), i, "int16") for i, m in enumerate(names)]), **{k: np.concatenate([R[m][k] for m in names]) for k in ("ti", "si", "X", "Y", "day")}); print(P.TAG, len(names), "markets,", sum(len(R[m]["ti"]) for m in names), "rows", f"{time.time()-t0:.0f} s")


if __name__ == "__main__": dict(us=us, world=world)[sys.argv[1]]()
