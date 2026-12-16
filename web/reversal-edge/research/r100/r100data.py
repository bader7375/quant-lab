"""Round 100 data: the two design-era panels and the short-term features. Nothing here reads past the end date it is given.
snapshot(): freeze the live Saudi panel (with high, low, volume) into <work>/r100_snapshot.pkl (2026-12-16 close).
panel(era, end): dict of aligned arrays for "old" (Tadawul library 2001-2012, price only) or "live" (the frozen live panel, cut at end)."""
import os, sys, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../tadawul"): sys.path.insert(0, os.path.join(HERE, _p))
from engine import Book, stretch_z
import swingbook as SBk
WORK = os.environ.get("RE_WORK", ""); SNAP = os.path.join(WORK, "r100_snapshot.pkl")


def snapshot():
    import saudi
    BY, PB = saudi.load(); P = PB.P; ix, cx = PB.dates, PB.cols
    al = lambda x: x.reindex(index=ix, columns=cx)
    keep = dict(C=PB.C, dates=ix, cols=list(cx), EL=np.asarray(PB.EL), O=al(P["O"]), H=al(P["H"]), L=al(P["L"]), V=al(P["V"]), VAL=al(P["VAL"]), PC=al(P["C"]),
                elig=al(P["elig"]), cash=P["cash"], pm=PB.pm, PCT=PB.PCT, LOSS=np.asarray(PB.LOSS, bool), GATE=np.asarray(PB.GATE, bool))
    pickle.dump(keep, open(SNAP, "wb"), protocol=4); return keep


def turn_index(C, VAL, elig):
    """the equal-weight market of liquid stocks (the Market returned rule's index) and its fall from the 250-session high."""
    C = C.where(C > 0); r = np.log(C).diff().clip(-.25, .25); el = elig & (VAL.rolling(60, min_periods=20).median() >= 3e6) & C.notna()
    rr = r.where(el); n = el.sum(1).replace(0, np.nan); thin = n < 0.6 * n.rolling(60, min_periods=10).median().shift(1)
    idx = np.exp(rr.mean(1).fillna(0).cumsum()); fall = idx / idx.rolling(250, min_periods=120).max() - 1
    return idx.where(~thin), fall.where(~thin)


def panel(era, end=None, n=None):
    """era "old": the library 2001-2012 (price only). era "live": the frozen live panel with its gates, cut at `end` (a date) or
    to its first n sessions. Returns the Book and the extra tables."""
    if era == "old":
        import library as LB
        P = LB.panel(start="2001-01-01", end="2012-12-31"); C, O, H, L, VAL, elig = P["C"], P["O"], P["H"], P["L"], P["VAL"], P["elig"]
        B = Book(C=C, O=O, elig=elig, week="W-THU"); gate = None
    else:
        S = pickle.load(open(SNAP, "rb")); ix = S["dates"]
        k = n if n is not None else (int(np.searchsorted(ix.values, np.datetime64(end), side="right")) if end is not None else len(ix))
        cut = lambda x: x.iloc[:k]
        C, O, H, L, VAL, elig = cut(S["C"]), cut(S["O"]), cut(S["H"]), cut(S["L"]), cut(S["VAL"]), cut(S["elig"])
        el = pd.DataFrame(S["EL"][:k], index=ix[:k], columns=S["cols"])
        B = Book(C=C, O=O, elig=el, week="W-THU", pm=S["pm"], pct=S["PCT"], loss=S["LOSS"][:k], cash=S["cash"], ms_elig=elig)
        gate = (np.nan_to_num(B.PCT, nan=-1.0) >= .5) & (B.PM > 0)[:, None] & ~B.LOSS
        C, H, L = C.reindex(columns=B.cols), H.reindex(columns=B.cols), L.reindex(columns=B.cols)
    _, fall = turn_index(C, VAL.reindex(index=B.dates, columns=B.cols), elig.reindex(index=B.dates, columns=B.cols))
    X = feats(B, C, H.reindex(index=B.dates, columns=B.cols), L.reindex(index=B.dates, columns=B.cols), VAL.reindex(index=B.dates, columns=B.cols))
    X.update(fall=fall.reindex(B.dates).values, gate=gate, wx=SBk.prep(B)["wx"], val=VAL.reindex(index=B.dates, columns=B.cols).values,
             idx=_.reindex(B.dates).values)
    return B, X


def feats(B, C, H, L, VAL):
    """short-term features at each close, from data up to that close."""
    Cp = C.where(C > 0); lr = np.log(Cp).diff().clip(-.25, .25); sd = lr.rolling(60, min_periods=40).std()
    z = lambda k: (lr.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k)))
    r1 = Cp / Cp.shift(1) - 1; d = Cp.diff(); up = d.clip(lower=0); dn = -d.clip(upper=0)
    au, ad = up.ewm(alpha=.5, adjust=False).mean(), dn.ewm(alpha=.5, adjust=False).mean(); rsi2 = (100 - 100 / (1 + au / ad.where(ad > 0))).where(ad > 0, 100.0).where(Cp.notna())
    s = np.zeros(C.shape, dtype=np.int16); dv = (d < 0).values
    for t in range(1, C.shape[0]): s[t] = np.where(dv[t], s[t - 1] + 1, 0)
    ma20 = Cp.rolling(20, min_periods=20).mean(); sd20 = Cp.rolling(20, min_periods=20).std(ddof=0); zb = (Cp - ma20) / sd20.where(sd20 > 0)
    ma5 = Cp.rolling(5, min_periods=5).mean(); ma200 = Cp.rolling(200, min_periods=150).mean()
    O = B.C.copy(); O[:] = np.where(np.isfinite(B.Cl), B.Of, np.nan)                      # the day's open where the stock traded
    gap = O / Cp.shift(1) - 1; intra = Cp / O - 1; rng = (H - L); clv = ((Cp - L) / rng.where(rng > 0))
    lowd = L / Cp.shift(1) - 1; vspike = VAL / VAL.rolling(60, min_periods=20).median().shift(1)
    r5 = Cp / Cp.shift(5) - 1
    return dict(r1=r1.values, z1=(lr / sd).values, z5=z(5).values, z10=z(10).values, rsi2=rsi2.values, streak=s, zb=zb.values, ma5=ma5.values, up200=(Cp > ma200).values,
                gap=gap.values, intra=intra.values, clv=clv.values, lowd=lowd.values, vspike=vspike.values, r5=r5.values, vol=sd.values)
