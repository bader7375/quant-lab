"""Round 152: the same question in 41 other countries (about 45 large shares each) with the same code: does a share's own record of coming back to its VWAP last?
Loader: round 107's repaired price files (clean107.panel). Nothing after 2019-12-31 is read without R152_OPEN=1."""
import os, sys, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r107", "../r151", "../r147")]
import own152 as OW, family151 as F
OPEN = os.environ.get("R152_OPEN") == "1"; SC = os.environ["RE_SCRATCH"].rstrip("/"); END = None if OPEN else "2019-12-31"
DROP = set("ATCO-B.ST VOLV-A.ST INVE-A.ST INDU-A.ST SSAB-B.ST MAERSK-A.CO CARL-A.CO ROCK-A.CO HLUN-A.CO VENDB.OL STEAV.HE KESKOA.HE ORNAV.HE ANDINA-A.SN".split())
FOLD = {os.path.basename(d.rstrip("/")): d for d in sorted(glob.glob(SC + "/world/*/") + glob.glob(SC + "/r107/stocks/new/*/")) if len(os.listdir(d)) >= 15}


def world(mk):
    import clean107 as CL; q = CL.panel(FOLD[mk], drop=DROP, end=END); C = q["C"]
    if C is None: return None
    a = lambda k: q[k].reindex(index=C.index, columns=C.columns).values.astype(float); V = a("V") * C.values; el = q["elig"].reindex(index=C.index, columns=C.columns).fillna(False).values.astype(bool); return F.World(a("O"), a("H"), a("L"), C.values.astype(float), V, el, C.index, None, which=["m", "q"])


def trades(mk, cost=.004, ways=("dip",)):
    W = world(mk); S = OW.signals(W); T = OW.trades(W, {k: S[k] for k in ways}); T["net"] = F.net(T.raw, cost); T["on"] = T.net - T.avg; T["mk"] = mk; T["n"] = W.C.shape[1]; T["mup"] = W.mup[T.i.values - 1]; return T


def record(g, y, back=5, k=30, least=5):
    """each share's own record at the start of year y: average result over the average share in the last five years, pulled toward the average of all"""
    p = g[(g.y >= y - back) & (g.ys < y)]; m = p.on.mean(); a = p.groupby("j").on.agg(["sum", "size"]); a = a[a["size"] >= least]; return (a["sum"] + k * m) / (a["size"] + k)


def sorted_(g, years, groups=3, back=5, k=30, least=5, need=12, names=None):
    """the trades of the traded years with the group of their share (groups - 1 = best record)"""
    o = []
    for y in years:
        r = record(g, y, back, k, least)
        if len(r) < need: continue
        if names is not None: r = pd.Series(names.permutation(r.values), r.index)
        q = g[(g.y == y) & g.j.isin(r.index)].copy(); q["grp"] = q.j.map(pd.qcut(r.rank(method="first"), groups, labels=False)); q["rec"] = q.j.map(r); o.append(q)
    return pd.concat(o, ignore_index=True) if o else None
