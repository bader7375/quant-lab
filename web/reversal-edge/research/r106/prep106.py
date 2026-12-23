"""Round 106: everything the books need on the 2001-2019 library, at each close: prices as arrays, trend measures, market weather, rank."""
import os, sys, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.environ.get("RE_WORK", "."), "r106")
for p in ("../r104", "../../fable"): sys.path.insert(0, os.path.join(HERE, p))
from engine import Book, stretch_z
import r104data as R4


def prep(PN, rank=None, regime_from=None):
    """PN: a panel dict (C, O, H, L, V, VAL, elig). rank: long table (date, sym, pred) or None. -> dict of arrays (dates x stocks)."""
    C, O, H, L, VAL, elig = (PN[k] for k in ("C", "O", "H", "L", "VAL", "elig"))
    B = Book(C=C, O=O, elig=elig, week="W-THU"); X = R4.trend_feats(C, H, L, VAL); X.update(R4.market(B, C, VAL, elig))
    P = dict(B=B, dates=B.dates, cols=B.cols, Of=B.Of, Cl=B.Cl, Cf=B.Cf, atr=X["atr"], elig=elig.values.astype(bool), X=X, wx=X["wx"], ms=B.MS, vol=X["vol"], liq=X["liq"], z=B.ZC.values,
             idx=pd.Series(X["idx"], index=B.dates), idx_up=X["idx_up200"])
    Cp = C.where(C > 0)
    P["ma"] = {k: Cp.rolling(k, min_periods=int(.8 * k)).mean().values for k in (20, 50, 100, 150, 200)}
    P["hi"] = {k: Cp.rolling(k, min_periods=int(.9 * k)).max().values for k in (20, 40, 60, 90, 120, 180, 250)}
    if rank is not None: P["pct"] = add_rank(P, rank)
    return P


def add_rank(P, rank, col="pred", minval=3e6):
    """percentile of the score among the day's liquid stocks (the live list's own measure: rank within the SAR 3m+ universe)."""
    s = rank.pivot(index="date", columns="sym", values=col).reindex(index=P["dates"], columns=P["cols"])
    return s.where(pd.DataFrame(P["elig"], index=P["dates"], columns=P["cols"])).rank(axis=1, pct=True).values


def library_prep(rank_name=None):
    PN = pickle.load(open(f"{OUT}/panel.pkl", "rb")); return prep(PN, None if rank_name is None else pd.read_parquet(f"{OUT}/rank_{rank_name}.parquet"))
