"""Round 107: loaders for the exam. Every set goes through the same readings as the design (pool107.readings).
  us      US-listed shares (stocks107.US). Every move is real (US files are clean); a share is left alone for 250 sessions after a one-day move above 60%; one share class per company; at least $20m traded a day (middle of the last 60 sessions).
  new     18 countries never used before, through the strict loader (strict107): real crashes stay in, wrong prices give no gain.
  old     the 21 design countries again, now to the last day.   gulf: Dubai and Kuwait.   saudi: the Tadawul library.   funds: the US-listed funds (the world gauge, and a set of its own).
Everything after 2019-12-31 needs R107_OPEN=1.   Usage: python3 data107.py check  (counts and odd prices only: no rule, no result)"""
import lib107 as M, resid107 as R7, pool107 as P, os, sys, glob, pickle, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
import clean107 as CL, strict107 as ST2
ROOT = os.path.dirname(M.DATA); ST = os.path.join(ROOT, "stocks"); OPEN = os.environ.get("R107_OPEN") == "1"; TAG = "open" if OPEN else "design"; FEAT = os.path.join(ROOT, "feat_" + TAG)
NEW = "spain italy netherlands belgium sweden norway denmark finland poland greece austria portugal israel singapore newzealand chile vietnam pakistan".split(); GULF = ["dubai", "kuwait"]
DROP = set("GOOG FOX NWS UA PBR-A ATCO-B.ST VOLV-A.ST INVE-A.ST INDU-A.ST SSAB-B.ST MAERSK-A.CO CARL-A.CO ROCK-A.CO HLUN-A.CO VENDB.OL STEAV.HE KESKOA.HE ORNAV.HE ANDINA-A.SN".split())      # second share classes of a company already in the list
BAD = {"JCI": "2007-07-02", "ABEV": "2005-06-09"}                     # wrong prices found by the check before the exam: first day to keep (a spin-off half corrected; a price that had never traded)


def cut(x): return x if OPEN else x.loc[:M.CUT]


def us_panel(minval=20e6, minage=250, wait=250):
    D = {}; B = {}
    for f in sorted(glob.glob(os.path.join(ST, "us", "*.csv"))):
        s = os.path.basename(f)[:-4]
        if s in DROP: continue
        d = pd.read_csv(f, index_col=0, parse_dates=True); d = cut(d[~d.index.duplicated(keep="last")].sort_index()); d = d[(d.close > 0) & (d.adjclose > 0)]
        if s in BAD: d = d.loc[BAD[s]:]
        if len(d) < 60: continue
        k, _ = CL.fix(d); _, B[s] = ST2.jumps(d.close * k, clean=True); D[s] = pd.DataFrame(dict(o=d.open * k, h=d.high * k, l=d.low * k, c=d.close * k, v=d.volume, val=d.volume * d.close))
    idx = D["IBM"].index; al = lambda q: pd.DataFrame({s: D[s][q] for s in D}).reindex(idx).astype(float); C, O, H, L, V, X = (al(q) for q in ("c", "o", "h", "l", "v", "val"))
    O = O.where((O > 0) & ((O / C - 1).abs() < .6), C); H = pd.DataFrame(np.fmax(H, np.fmax(O, C)), idx, C.columns); L = pd.DataFrame(np.fmin(L.where(L > 0), np.fmin(O, C)), idx, C.columns)
    med = X.fillna(0).rolling(60, min_periods=40).median(); el = C.notna() & (C.notna().cumsum() >= minage) & (med >= minval) & (V > 0) & ~(pd.DataFrame(B).reindex(idx, fill_value=False).fillna(False).astype(float).rolling(wait, min_periods=1).max() > 0); return dict(C=C, O=O, H=H, L=L, V=V, elig=el)


def us_value():
    """value traded a day (dollars), the raw input of the $20m line, for the day-by-day replay."""
    C = us_panel()["C"]; o = {}
    for s in C.columns:
        d = CL.read(os.path.join(ST, "us", s + ".csv")); d = cut(d); d = d.loc[BAD[s]:] if s in BAD else d; o[s] = d.volume * d.close
    return pd.DataFrame(o).reindex(index=C.index, columns=C.columns).astype(float)


def panel(mk):
    if mk == "us": return us_panel()
    if mk == "saudi":
        PN = pickle.load(open(os.path.join(os.environ["RE_WORK"], "r106/panel.pkl"), "rb")); C = cut(PN["C"]); al = lambda k: PN[k].reindex(index=C.index, columns=C.columns) if k in PN else None; O = al("O"); H = al("H"); L = al("L"); V = al("V")
        return dict(C=C, O=O, H=C if H is None else H, L=C if L is None else L, V=C * 0 + 1 if V is None else V, elig=al("elig").fillna(False).astype(bool))
    if mk == "funds": Q = M.cached(TAG); k = Q["group"].isin(M.EQ).values; q = {n: Q[n].loc[:, k] for n in ("C", "O", "H", "L", "V")}; q["elig"] = M.distinct(q["C"], q["V"], Q["elig"].loc[:, k], .95); return q
    d = os.path.join(ST, "new", mk) if mk in NEW else [d for d in glob.glob(f"{R7.W}/*/{mk}") + glob.glob(f"{R7.W}/{mk}") if os.path.isdir(d)][0]; q = ST2.panel(d, drop=DROP, end=None if OPEN else M.CUT); return {k: q[k] for k in ("C", "O", "H", "L", "V", "elig")}


def features(mk):
    os.makedirs(FEAT, exist_ok=True); f = os.path.join(FEAT, mk + ".pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    q = panel(mk); X = P.readings(*(q[k] for k in ("C", "O", "H", "L", "V", "elig"))); pickle.dump(X, open(f, "wb")); return X


def gauge():
    """the world gauge: the average US-listed country, sector, industry and broad share fund, 60 sessions, in units of its normal swing (read one day late by whoever uses it)."""
    Q = M.cached(TAG); C = Q["C"]; eq = Q["group"].isin(M.EQ).values; m = np.log(C).diff().clip(-.25, .25).where(Q["elig"] & eq).mean(1); sd = m.rolling(60, min_periods=40).std(); return m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60))


def look(mk):
    q = panel(mk); C, el = q["C"], q["elig"]; r = np.log(C.ffill()).diff().where(C.notna()); big = r.abs().stack(); big = big[big > np.log(1.6)]; big = big[big.index.get_level_values(0) >= "2003-06-01"]; e = el.sum(1)
    back = [(d, s) for d, s in big.index if abs(r[s].loc[:d].iloc[-1] + r[s].loc[d:].iloc[1:6].sum()) < .25 * abs(r.at[d, s])]            # undone within a week: smells of a wrong price
    return mk, C.shape[1], str(C.index[0].date()), str(C.index[-1].date()), {y: int(e[e.index.year == y].median()) for y in range(2004, C.index[-1].year + 1, 2) if (e.index.year == y).any()}, [f"{s} {d.date()} {100*(np.exp(r.at[d, s])-1):+.0f}%" for d, s in big.index], [f"{s} {d.date()}" for d, s in back]


if __name__ == "__main__":
    S = ["us"] + NEW + GULF
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(look, S))
    for mk, n, a, b, e, big, back in R: print(f"{mk:12s} {n:4d} shares {a} to {b} | eligible (middle of the year) " + " ".join(f"{y}:{v}" for y, v in e.items()) + f" | one-day moves above 60%: {len(big)}" + (f" | undone within a week: {', '.join(back)}" if back else "")); print("     " + "; ".join(big)) if mk == "us" else None
