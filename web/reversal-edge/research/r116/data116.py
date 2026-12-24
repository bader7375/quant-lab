"""Round 116 B: the main share index of each country (Yahoo, prices only). python3 data116.py  -> <base>/r116/index/*.csv and one line for each"""
import os, sys, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../r114"), os.path.join(HERE, "../edge26")]
import yf
BASE = os.environ.get("R116_BASE") or os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r116"); DIR = os.path.join(BASE, "index")
IX = dict(us=["^GSPC"], canada=["^GSPTSE"], uk=["^FTSE"], germany=["^GDAXI"], france=["^FCHI"], netherlands=["^AEX"], belgium=["^BFX"], switzerland=["^SSMI"], austria=["^ATX"], spain=["^IBEX"], italy=["FTSEMIB.MI"], portugal=["PSI20.LS"], greece=["GD.AT", "^ATG"], ireland=["^ISEQ"], denmark=["^OMXC20", "^OMXC25"], norway=["^OSEAX", "OSEBX.OL"], sweden=["^OMX"], finland=["^OMXH25"], poland=["WIG20.WA", "^WIG20"], hungary=["^BUX.BD"], czechia=["^PX", "PX.PR"], turkey=["XU100.IS"], israel=["^TA125.TA", "TA35.TA"], southafrica=["^J203.JO", "^JN0U.JO"], egypt=["^CASE30"], japan=["^N225"], hongkong=["^HSI"], china=["000001.SS"], taiwan=["^TWII"], korea=["^KS11"], singapore=["^STI"], malaysia=["^KLSE"], indonesia=["^JKSE"], thailand=["^SET.BK"], philippines=["PSEI.PS"], india=["^BSESN", "^NSEI"], pakistan=["^KSE", "^KSE100"], australia=["^AORD", "^AXJO"], newzealand=["^NZ50"], brazil=["^BVSP"], mexico=["^MXX"], argentina=["^MERV"], chile=["^IPSA"], peru=["^SPBLPGPT"], qatar=["^GNRI.QA", "^QSI"], kuwait=["^BKA.KW", "^KWSE"], dubai=["DFMGI.AE", "^DFMGI"], abudhabi=["FADGI.FGI", "^FTFADGI"], saudi=["^TASI.SR"])


def path(k): return os.path.join(DIR, k + ".csv")
def one(k):
    best = None
    if os.path.exists(path(k)): os.remove(path(k))
    for s in IX[k]:
        try: yf.daily(s, DIR)
        except Exception: continue
        p = os.path.join(DIR, s.replace("^", "") + ".csv")
        if os.path.exists(p):
            q = pd.read_csv(p, index_col=0, parse_dates=True); n = int((q.close > 0).sum())
            if n >= 1500 and (best is None or n > best[1]): best = (p, n, s)          # an index with less than six years is left out
    if best: q = pd.read_csv(best[0], index_col=0); q.to_csv(path(k))
    return k, best


def load(k, end=None):
    """closes without holes and without one-day errors (a jump of more than 20% that is taken back the next day)."""
    q = pd.read_csv(path(k), index_col=0, parse_dates=True).close; q = q[q > 0]; q = q[~q.index.duplicated()]; r = np.log(q).diff(); bad = (r.abs() > .2) & ((r + r.shift(-1)).abs() < .05); q = q[~bad]; return q.loc[:end] if end else q


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, IX))
    for k, b in R:
        if not b: print(f"{k:14s} nothing"); continue
        q = load(k); g = q.index.to_series().diff().dt.days; r = np.log(q).diff(); print(f"{k:14s} {b[2]:12s} {len(q):6d} days {q.index[0].date()} to {q.index[-1].date()}, longest hole {int(g.max())} days ({g.idxmax().date()}), days that did not move {100*(r == 0).mean():.1f}%, largest day {100*r.abs().max():.0f}%")
