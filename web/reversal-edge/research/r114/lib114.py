"""Round 114 tools: closed-end funds, price against daily worth. Nothing after 2019-12-31 is loaded unless R114_OPEN=1 (only the registered exam sets it).
Data: <RE_WORK>/../r114/cef (fetch114.py, fetch114b.py, events114.py)."""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(os.environ.get("RE_WORK", ".").rstrip("/")); DATA = os.path.join(BASE, "r114", "cef"); OPEN = os.environ.get("R114_OPEN") == "1"; CUT = "2019-12-31"
WRONG = {"BMEZ", "BSTZ", "FXBY", "RFMZ", "RMMZ"}              # Yahoo's worth ticker belongs to another fund (BME, BST, RFM, RMM; the last two were found after the exam, see RESULTS.md); FXBY is not on an exchange
REAL = {("PFD", "2008-10-13"), ("TYG", "2020-03-19"), ("SRV", "2009-04-09")}; FROM = {"SRV": "2011-07-01"}      # checked by hand: two real one-day moves, one stretch of broken worth prints
sys.path.insert(0, HERE); import fetch114 as F
GROUP = {s: g for g, v in list(F.L.items())[::-1] for s in v.split()}


def raw(f): d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); return d[(d.close > 0)]
def last(end=None):
    end = end or (None if OPEN else CUT)
    if not OPEN and str(end)[:10] > CUT: raise SystemExit("the exam years are closed")
    return end
def rd(f, end=None): return raw(f).loc[:last(end)]


NICE = np.log([2, 3, 4, 5, 6, 8, 10, 20]); NICE = np.r_[-NICE[::-1], NICE]; BIG = np.log(1.7)


def mend(p, n, s=""):
    """Units only. Yahoo puts old prices on today's share count, sometimes only in part, and the worth usually not at all. Where price and worth part by a factor of 1.7 or more in one day, one of the two changed its unit:
    the series that jumped is put on one footing (nearest whole split ratio), a value that is back the next day is a wrong print and is left out. A real crash moves both and is untouched. Returns price table, worth."""
    p = p.copy(); n = n.reindex(p.index).copy(); q = ["open", "high", "low", "close", "adjclose"]
    units = []
    for _ in range(12):
        lp, ln = np.log(p.close.values), np.log(n.ffill().values); x = lp - ln; dx = np.diff(x, prepend=x[0]); js = np.flatnonzero(np.abs(np.nan_to_num(dx)) > BIG); done = True
        for t in js[::-1]:
            if (s, str(p.index[t].date())) in REAL: continue
            if t + 1 < len(x) and np.isfinite(x[t + 1]) and abs(x[t + 1] - x[t - 1]) < .25: n.iloc[t] = np.nan; done = False; break
            dp, dn = lp[t] - lp[t - 1], ln[t] - ln[t - 1]; k = NICE[np.abs(NICE - dx[t]).argmin()]
            if abs(k - dx[t]) > .15: continue
            if abs(dp) > abs(dn): p.iloc[:t, [p.columns.get_loc(c) for c in q]] *= np.exp(k); units.append((t, float(np.exp(-abs(k)))))
            else: n.iloc[:t] *= np.exp(-k)
            done = False; break
        if done: break
    # distributions: Yahoo's dividend-adjusted price holds wrong ones (paid in new units on old prices, or ten times too large). What a day's distribution was: the part of the adjusted move the price did not make.
    dp = np.diff(np.log(p.close.values), prepend=np.log(p.close.values[0])); a0 = np.log(np.maximum(p.adjclose.values, 1e-300)); d = np.clip(np.nan_to_num(np.diff(a0, prepend=a0[0]) - dp), 0, None); d[d < 2e-4] = 0
    for t, r in units: d[:t] *= r                                                     # old prices left in old units, distributions already in new ones
    ln = np.log(n.ffill().values); dn = np.diff(ln, prepend=ln[0]); dn = np.nan_to_num(np.minimum(dn, np.r_[dn[1:], 0])); wrong = (d > .05) & (dn > -.5 * d); d[wrong] = 0          # a real large payment takes the worth down by as much; if it did not, no payment is booked
    d = np.minimum(d, .5); p["adjclose"] = p.close.iloc[-1] * np.exp((dp + d).cumsum() - (dp + d).sum()); return p, n


def panel(end=None, tax=0.):
    """dates x funds: P price, N worth (same units, see mend), G gap, O next-open prices and A closes with distributions in, V dollars traded, bad = the day the worth jumped alone."""
    spy = rd(os.path.join(BASE, "r113", "funds", "etf", "SPY.csv"), end); idx = spy.index[spy.index >= "1998-10-01"]; D = {}
    for f in sorted(os.listdir(os.path.join(DATA, "price"))):
        s = f[:-4]; w = os.path.join(DATA, "worth", f"X{s}X.csv")
        if s in WRONG or not os.path.exists(w): continue
        p, n = mend(raw(os.path.join(DATA, "price", f)), raw(w).close, s); n = n.where(n.index >= pd.Timestamp(FROM.get(s, "1990-01-01"))); p, n = p.loc[:last(end)], n.loc[:last(end)]
        if len(p) < 60 or n.notna().sum() < 60: continue
        a = p.adjclose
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
