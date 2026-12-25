"""Round 129: the account once more with the strict count (every payout once, true dividend dates from the opening prices).   R128_OPEN=1 R121_OPEN=1 python3 account129.py"""
import os, sys, pickle, numpy as np, pandas as pd; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r128")); import lib128 as L, yearly129 as Y, redate129 as RD, account128 as AC
if __name__ == "__main__":
    assert L.OPEN; M = {}
    for m in ("saudi", "kuwait", "qatar", "dubai"):
        P = L.saudi() if m == "saudi" else L.gulf(m); f = (3, 1) if m == "saudi" else (2, 1); _, E = Y.yearly(P, f, (6, 30)); E = E[(E.date >= "2013") & (E.i + 5 < len(P["d"]))]; P2, E2 = RD.recount(P, E); M[m] = (P2, E2)
    day = pd.DatetimeIndex(M["saudi"][0]["d"]); day = day[(day >= "2012-12-30") & (day <= "2026-12-23")]; A = pickle.load(open(os.path.join(L.TOP, "r107", "saudi_long109.pkl"), "rb"))["A"].reindex(day, method="ffill").pct_change().fillna(0)
    def bk(ms, w=.025, cost=.004, close=False):
        r = pd.Series(0., day)
        for m in ms:
            P, E = M[m]; q = L.trade(P, E, 7, 0); q = q[q.date >= "2013"]
            if close: P = {**P, "O": P["O"].copy()}; P["O"][q.b.values, q.j.values] = P["C"][q.b.values, q.j.values]                                       # sold at the close of D* instead of its open
            x = AC.path(P, q, day, w, 20, cost / 2)[0]; r = r + x.groupby(day[np.minimum(day.searchsorted(x.index), len(day) - 1)]).sum().reindex(day).fillna(0)
        return r
    G = ("kuwait", "qatar", "dubai"); print(f"growth a year / worst fall, strict count{'':34s}" + "".join(f"{p[0]:>16s}" for p in AC.P)); O = {}
    for nm, r in (("Strategy A alone", A), ("with the Saudi yearly payouts, 2.5% each", A + bk(("saudi",))), ("with the Gulf yearly payouts, 2.5% each", A + bk(G)), ("  double costs on them", A + bk(G, cost=.008)), ("  sold at the close of the day", A + bk(G, close=True)), ("  sold at the close, double costs", A + bk(G, cost=.008, close=True)), ("the Gulf payouts alone, 2.5% each", bk(G))): O[nm] = [AC.perf(r, *p[1:]) for p in AC.P]; print(f"   {nm:70s}" + "".join(f"{x:+9.1f} /{y:5.1f}" for x, y in O[nm]))
    for m in G: q = L.trade(*M[m], 7, 0); print(f"   {m}: trades a year since 2020: {(q.date >= '2020').sum()/7:.0f}")
