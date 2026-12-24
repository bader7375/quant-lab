"""Round 107: the strict loader, for every foreign market, in the design years and in the exam. Round 72's loader threw away a share's history before its last one-day move above 60%: that removes wrong prices,
but also real crashes, and it needs to know the future. Here nothing is thrown away and every choice that is not certain goes AGAINST the rule:
  a one-day fall of 37.5% to 70%         stays in as a real loss (even if it is a split Yahoo forgot), unless the price is back within 10% in 10 sessions (a wrong print);
  a fall of more than 70%, or a rise of more than 60%    is a change of unit or a forgotten split: no gain and no loss is booked that day (a real jump of +60% is given up);
  after any of these the share is left alone for 250 sessions, as in the design.
Files are cut at the last day first, so the panel of any evening can be rebuilt exactly."""
import clean107 as CL, os, glob, numpy as np, pandas as pd
J = np.log(1.6)


def jumps(a, clean=False):
    """a: closes with dividends in. -> (factor that takes the wrong moves out, days of a move above 60%). clean=True (US files): every move is real."""
    lr = np.log(a).diff().fillna(0.).values; big = np.abs(lr) > J; w = np.zeros(len(a), bool)
    if not clean:
        w = (lr > J) | (lr < np.log(.30)); v = np.log(a.values)
        for i in np.flatnonzero(big & ~w):
            if (np.abs(v[i + 1:i + 11] - v[i - 1]) < .10).any(): w[i] = True
    return pd.Series(np.exp(-np.cumsum(np.where(w, lr, 0.))), a.index), pd.Series(big, a.index)


def panel(folder, drop=(), end=None, wait=250, minage=250):
    D = {}; B = {}; rep = n = 0
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        s = os.path.basename(f)[:-4]
        if s in drop: continue
        d = CL.read(f).loc[:end]; d = d[d.volume > 0]
        if len(d) < 60: continue
        k, m = CL.fix(d); rep += m; q, b = jumps(d.close * k); k = k * q / q.iloc[-1]; n += int(b.sum()); D[s] = pd.DataFrame({"o": d.open * k, "l": d.low * k, "h": d.high * k, "c": d.close * k, "v": d.volume}); B[s] = b
    if len(D) < 12: return None
    idx = sorted(set().union(*[x.index for x in D.values()])); al = lambda q: pd.DataFrame({s: D[s][q] for s in D}).reindex(idx); C, O, V = al("c"), al("o"), al("v"); bad = C.isna(); cnt = (~bad).sum(1); med = cnt.rolling(21, min_periods=1).median().shift(1).fillna(cnt); keep = ~((cnt < .3 * med) & (med >= 5)); C, O, V, bad = C.loc[keep], O.loc[keep], V.loc[keep], bad.loc[keep]
    O = O.where((O / C - 1).abs() <= .25, C); traded = (~bad).astype(float).rolling(60, min_periods=40).mean() >= .8; jb = pd.DataFrame(B).reindex(idx, fill_value=False).fillna(False).astype(float).loc[keep].rolling(wait, min_periods=1).max() > 0
    elig = C.notna() & (C.notna().cumsum() >= minage) & traded & ~jb; elig = elig & (elig.sum(1) >= 10).values[:, None]; L = al("l").reindex(C.index); H = al("h").reindex(C.index); L = L.where(L <= np.minimum(O, C), np.minimum(O, C)); H = H.where(H >= np.maximum(O, C), np.maximum(O, C)); return dict(C=C, O=O, L=L, H=H, V=V, elig=elig, n=len(D), repaired=rep, jumps=n)
