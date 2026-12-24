"""Round 107: one repair for every price file, made before the exam and applied to the design years too.
Yahoo's adjusted close = close x k; k steps up on a dividend day by the dividend's size d. A true dividend of size d pulls the raw price down by about d.
Wrong correction: d above 3% although the raw price fell by less than half of it, or a step DOWN of k by more than 0.5% (a negative dividend). On such a day the step is taken out (the raw move counts).
The rest of the loader is round 72's (wpanel.panel), line by line: history kept only after the last one-day move above 60%, holiday rows out, at least 250 sessions of history, traded on 80% of the last 60 days."""
import os, glob, numpy as np, pandas as pd


def fix(d):
    """d: a Yahoo file with close and adjclose. -> corrected factor k (adjusted = close x k), number of days repaired."""
    k = d.adjclose / d.close; q = (k / k.shift(1)).fillna(1.); raw = d.close.pct_change().fillna(0.); wrong = ((q - 1 > .03) & (raw > -(q - 1) / 2)) | (q < .995); q = q.where(~wrong, 1.); z = q.cumprod(); return z * (k.iloc[-1] / z.iloc[-1]), int(wrong.sum())


def read(f, need=("close", "adjclose")):
    d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); return d[(d.close > 0) & d.adjclose.notna() & (d.adjclose > 0)]


def panel(folder, min_rows=750, jump=np.log(1.6), drop=(), minstocks=12, end=None):
    D = {}; cut = rep = 0
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        s = os.path.basename(f)[:-4]
        if s in drop: continue
        d = read(f).loc[:end]
        if len(d) < min_rows: continue
        k, n = fix(d); rep += n; a = d.close * k; lr = np.log(a).diff().abs(); big = lr[lr > jump]
        if len(big): d = d.loc[big.index[-1]:].iloc[1:]; k = k.loc[d.index]; cut += 1
        if len(d) < min_rows: continue
        D[s] = pd.DataFrame({"o": d.open * k, "l": d.low * k, "h": d.high * k, "c": d.close * k, "v": d.volume})
    if len(D) < minstocks: return None
    idx = sorted(set().union(*[x.index for x in D.values()])); al = lambda q: pd.DataFrame({s: D[s][q] for s in D}).reindex(idx); C, O, V = al("c"), al("o"), al("v")
    bad = (V <= 0) | V.isna() | C.isna(); C = C.mask(bad); O = O.mask(bad); cnt = (~bad).sum(1); med = cnt.rolling(21, min_periods=1).median().shift(1).fillna(cnt); keep = ~((cnt < .3 * med) & (med >= 5)); C, O, bad = C.loc[keep], O.loc[keep], bad.loc[keep]
    O = O.where((O / C - 1).abs() <= .25, C); traded = (~bad).astype(float).rolling(60, min_periods=40).mean() >= .8; elig = C.notna() & (C.notna().cumsum() >= 250) & traded; elig = elig & (elig.sum(1) >= 10).values[:, None]
    L = al("l").reindex(C.index).mask(bad); L = L.where(L <= np.minimum(O, C), np.minimum(O, C)); H = al("h").reindex(C.index).mask(bad); H = H.where(H >= np.maximum(O, C), np.maximum(O, C)); return dict(C=C, O=O, L=L, H=H, V=V.loc[keep].mask(bad), elig=elig, cut=cut, n=len(D), repaired=rep)
