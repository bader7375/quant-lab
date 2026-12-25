"""Round 131: the large shares of 42 other countries (lists written from memory in rounds 72 and 107), as the test the US-taught score has never seen.
python3 world131.py fetch      prices of round 72's 24 markets with highs, lows and volume (Yahoo) -> <root>/world/<market>/*.csv       (round 107's 18 markets are on the disk)
python3 world131.py facts      the same 48 facts in every market -> <root>/<design|open>/world.npz      (nothing after 2019 without R131_OPEN=1)"""
import os, sys, json, glob, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import panel131 as P, facts131 as F
sys.path.insert(0, os.path.join(P.HERE, "../r72")); W72 = os.path.join(P.ROOT, "world"); W107 = os.path.join(P.TOP, "r107", "stocks", "new"); SUN = {"qatar", "dubai", "abudhabi", "kuwait", "egypt", "israel"}


def fetch(threads=6):
    import world as W, yf
    from concurrent.futures import ThreadPoolExecutor
    J = [(mk, s + W.SUF[mk]) for mk in W.LISTS for s in W.LISTS[mk]]; J = [(mk, s) for mk, s in J if not os.path.exists(f"{W72}/{mk}/{s}.csv")]; [os.makedirs(f"{W72}/{mk}", exist_ok=True) for mk in W.LISTS]; t0 = time.time(); bad = []

    def one(a):
        try:
            if yf.daily(a[1], f"{W72}/{a[0]}") is None: bad.append(a[1])
        except Exception as e: bad.append(f"{a[1]}: {str(e)[:40]}")
    with ThreadPoolExecutor(threads) as ex: list(ex.map(one, J))
    print(len(J), "asked,", len(bad), "without data,", f"{time.time()-t0:.0f} s"); print({mk: len(glob.glob(f"{W72}/{mk}/*.csv")) for mk in W.LISTS}); print("without:", " ".join(bad)[:600])


def markets(): return {**{os.path.basename(d): d for d in sorted(glob.glob(f"{W107}/*")) if len(glob.glob(d + "/*.csv")) >= 15}, **{os.path.basename(d): d for d in sorted(glob.glob(f"{W72}/*")) if len(glob.glob(d + "/*.csv")) >= 15}}


def market(a):
    """one market as tables; Yahoo's wrong one-day jumps outside the US are taken out (round 107's rule), days on which almost nobody traded are dropped."""
    import clean107 as CL, strict107 as ST
    mk, folder = a; D = {}; B = {}
    for f in sorted(glob.glob(folder + "/*.csv")):
        d = CL.read(f).loc["1985-01-01":P.END]
        if len(d) < 300: continue
        k, _ = CL.fix(d); z, b = ST.jumps(d.close * k); k = k * z; f0 = lambda x: x.where(x > 0); D[os.path.basename(f)[:-4]] = pd.DataFrame(dict(o=f0(d.open) * k, h=f0(d.high) * k, l=f0(d.low) * k, c=d.close * k, v=d.volume, val=d.volume * d.close)); B[os.path.basename(f)[:-4]] = b & (z == z.shift(1).fillna(1.))
    if len(D) < 15: return mk, None
    idx = pd.DatetimeIndex(sorted(set().union(*[x.index for x in D.values()]))); al = lambda q: pd.DataFrame({s: D[s][q] for s in D}).reindex(idx); M = {k: al(k) for k in ("o", "h", "l", "c", "v", "val")}; M["v"] = M["v"].where(M["v"] > 0); n = (M["v"].notna()).sum(1); med = n.rolling(21, min_periods=1).median().shift(1).fillna(n); keep = ~((n < .3 * med) & (med >= 5)) & (n > 0)
    M = {k: v.loc[keep].where(M["v"].loc[keep].notna()).values.astype("float32") for k, v in M.items()}; dates = idx[keep.values]; o, c = M["o"], M["c"]; bad = ~(o > 0) | (np.abs(o / c - 1) > .25); oc = np.where(bad, c, o); M["h"] = np.fmax(M["h"], np.fmax(oc, c)); M["l"] = np.fmin(M["l"], np.fmin(oc, c)); M["o"] = np.where(bad, np.nan, o).astype("float32"); M["v"] = np.nan_to_num(M["v"]); M["val"] = np.nan_to_num(M["val"])
    M["big"] = pd.DataFrame(B).reindex(idx, fill_value=False).fillna(False).loc[keep.values].values.astype(bool); cols = list(D)
    X = F.table(dates, M, np.array(["?"] * len(cols)), line=0.); Y = F.results(dates, M, X["ti"], X["si"]); F_ = X["F"].copy()
    for k in ("secmom", "secrev", "peers5", "peers20", "peers120", "relsec"): F_[:, list(F.FACTS).index(k)] = np.nan               # no sector list and too few shares for look-alikes: unknown there
    return mk, dict(ti=X["ti"], day=dates.values[X["ti"]].astype("datetime64[D]"), si=X["si"], rk=X["rk"], P=F.places(F_, X["ti"]), Y=Y, n=len(cols), first=str(dates[0].date()), last=str(dates[-1].date()))


def facts():
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); os.environ["NUMBA_NUM_THREADS"] = "1"
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 3))) as ex: R = dict(x for x in ex.map(market, list(markets().items())) if x[1])
    os.makedirs(P.DIR, exist_ok=True); names = sorted(R); np.savez(f"{P.DIR}/world.npz", names=np.array(names), mk=np.concatenate([np.full(len(R[m]["ti"]), i, "int16") for i, m in enumerate(names)]), **{k: np.concatenate([R[m][k] for m in names]) for k in ("ti", "day", "si", "rk", "P", "Y")})
    print(P.TAG, len(names), "markets,", sum(len(R[m]["ti"]) for m in names), "rows,", f"{time.time()-t0:.0f} s"); print("; ".join(f"{m} {R[m]['n']} from {R[m]['first'][:4]}" for m in names))


if __name__ == "__main__": dict(fetch=fetch, facts=facts)[sys.argv[1]]()
