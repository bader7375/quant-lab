"""Round 114, design years only: last choices before the exam - rank among bond-type funds only, peers of the same type, neighbours of the chosen rule.  python3 explore114e.py"""
import books114 as B, explore114c as C3, explore114d as D4, lib114 as L, numpy as np, pandas as pd, pickle, os


class Bond(B.World):
    """only bond-type funds (bonds, munis, preferred shares): ranks, peers and weather among themselves; the score itself is learned from all funds."""
    def __init__(s, **k):
        super().__init__(**k); m = np.isin(s.grp, ["bond", "muni", "preferred"]); s.all_el = s.el; s.el = s.el & m; r = np.log(s.C.ffill()).diff(); s.peer = (1 + (np.exp(r) - 1).where(s.el.shift(1).fillna(False)).mean(axis=1).fillna(0)).cumprod()


if __name__ == "__main__":
    assert not L.OPEN; W = Bond(); rt = C3.bill(W.dates); R = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); e, i, _ = R[("8 x 7.5% + 20 x 3.75%", .002, 0)]; e = e.loc[:L.CUT]; i = i.loc[:L.CUT]
    print("average bond-type fund (no costs)            " + B.f(W.peer.loc["2004-12-31":])); print("US pot now (Rebound x1.5, rest in bills)      " + B.f(D4.pot(e, i, bl=rt)))
    base = dict(w=.025)
    for nm, k in (("RULE: best 5%, out below the middle, 20 x 2.5%", {}), ("best 2.5%", dict(buy=.975)), ("best 10%", dict(buy=.9)), ("out below .4", dict(sell=.4)), ("out below .6", dict(sell=.6)), ("15 places", dict(slots=15)), ("25 places", dict(slots=25)), ("2 buys a day", dict(per_day=2)), ("best 10%, 30 places", dict(buy=.9, slots=30)), ("20 x 3%", dict(w=.03)), ("20 x 4%", dict(w=.04)), ("20 x 5%", dict(w=.05)), ("sold after 20 sessions at the latest", dict(cap=20)), ("line only", dict(name="line")), ("tree only", dict(name="tree")), ("simple gap Z 60", dict(name="simple"))):
        k = dict(k); nmz = k.pop("name", "both"); b, inv, t = B.row(W, nm, [W.engine(nmz, **{**base, **k})], rate=rt.values); print(f"{'':44s}" + "in the US pot " + B.f(D4.pot(e, i, b, inv.iloc[:, 0], rt)) + "  invested " + " ".join(f"{100*inv.iloc[:, 0].loc[a:c].mean():.0f}%" for _, a, c in B.E))
