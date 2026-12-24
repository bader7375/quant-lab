"""Round 114 tools: closed-end funds, price against daily worth. Nothing after 2019-12-31 is loaded unless R114_OPEN=1 (only the registered exam sets it).
Data: <RE_WORK>/../r114/cef (fetch114.py, fetch114b.py, events114.py)."""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(os.environ.get("RE_WORK", ".").rstrip("/")); DATA = os.path.join(BASE, "r114", "cef"); OPEN = os.environ.get("R114_OPEN") == "1"; CUT = "2019-12-31"
WRONG = {"BMEZ", "BSTZ"}                                     # Yahoo's worth ticker belongs to another fund (BME, BST)
sys.path.insert(0, HERE); import fetch114 as F
GROUP = {s: g for g, v in list(F.L.items())[::-1] for s in v.split()}


def rd(f, end=None):
    d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); d = d[(d.close > 0)]; end = end or (None if OPEN else CUT)
    if not OPEN and str(end)[:10] > CUT: raise SystemExit("the exam years are closed")
    return d.loc[:end]


def panel(end=None, tax=0.):
    """dates x funds: P price, N worth (same footing), G gap, O next-open prices and A closes with distributions in, V dollars traded, bad = the day the worth jumped alone."""
    ev = json.load(open(os.path.join(DATA, "events.json"))); spy = rd(os.path.join(BASE, "r113", "funds", "etf", "SPY.csv"), end); idx = spy.index[spy.index >= "1998-10-01"]; D = {}
    for f in sorted(os.listdir(os.path.join(DATA, "price"))):
        s = f[:-4]; w = os.path.join(DATA, "worth", f"X{s}X.csv")
        if s in WRONG or not os.path.exists(w): continue
        p, n = rd(os.path.join(DATA, "price", f), end), rd(w, end).close
        if len(p) < 60 or len(n) < 60: continue
        n = n.reindex(p.index); fac = np.ones(len(p))
        for d, r in ev.get(s, {}).get("split", []):        # is the worth series split too? it jumped by 1/r near that day: then it is not, and is put on the price's footing
            i = p.index.searchsorted(pd.Timestamp(d))
            if i < 5 or i >= len(p) - 1 or abs(np.log(r)) < .02: continue
            q = np.log(n).ffill(); jumps = [q.iloc[j] - q.iloc[j - 1] for j in range(max(1, i - 4), min(len(p), i + 5))]; k = int(np.nanargmin([abs(z + np.log(r)) for z in jumps])) + max(1, i - 4)
            if abs(jumps[k - max(1, i - 4)] + np.log(r)) < max(.12, .25 * abs(np.log(r))): fac[:k] /= r
        n = n * fac; a = p.adjclose
        if tax:                                              # part of every distribution is lost
            rp = p.close.pct_change().fillna(0); ra = p.adjclose.pct_change().fillna(0); a = (1 + rp + (1 - tax) * (ra - rp)).cumprod()
        k = a / p.close; o = p.open.where((p.open > 0) & ((p.open / p.close - 1).abs() < .25), p.close) * k
        D[s] = pd.DataFrame(dict(P=p.close, N=n, O=o, A=a, V=p.close * p.volume, H=np.fmax(p.high, p.close), L=np.fmin(p.low.where(p.low > 0), p.close)))
    al = lambda q: pd.DataFrame({s: D[s][q] for s in D}).reindex(idx).astype(float); Z = {k: al(k) for k in ("P", "N", "O", "A", "V", "H", "L")}; G = Z["P"] / Z["N"] - 1
    dn, dp = np.log(Z["N"]).diff(), np.log(Z["P"]).diff(); bad = ((dn - dp).abs() > .15) & (dn.abs() > .10) | (G < -.70) | (G > 1.5); Z["G"] = G.where(~bad & ((G > -.70) & (G < 1.5))); Z["bad"] = bad; Z["spy"] = spy.adjclose.reindex(idx); return Z


def gapz(G, n=250):
    m = G.rolling(n, min_periods=int(.8 * n)).mean(); s = G.rolling(n, min_periods=int(.8 * n)).std(); return (G - m) / s.clip(lower=.005)


def usable(Z, minval=5e5, wait=250):
    G = Z["G"]; return Z["P"].notna() & G.notna() & (G.notna().rolling(270, min_periods=1).sum() >= 230) & (Z["P"] >= 2) & (Z["V"].fillna(0).rolling(60, min_periods=40).median() >= minval) & ~(Z["bad"].astype(float).rolling(wait, min_periods=1).max() > 0)
