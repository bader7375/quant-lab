"""Round 129, data check: other days of selling.  If some dates of the list were a day too early, selling at the open of D would show a payout nobody got; a later sale would lose it again.   R128_OPEN=1 R121_OPEN=1 python3 exits129.py"""
import os, sys, numpy as np, pandas as pd; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r128")); import lib128 as L, yearly129 as Y
if __name__ == "__main__":
    assert L.OPEN; A = {}
    for m in ("saudi", "kuwait", "qatar", "dubai"):
        P = L.saudi() if m == "saudi" else L.gulf(m); f = (3, 1) if m == "saudi" else (2, 1); _, E = Y.yearly(P, f, (6, 30)); T = L.trade(P, E, 7, 0); T = T[(T.date >= ("2013" if m == "saudi" else "2010")) & (T.i + 8 < len(P["d"]))].copy()
        for h in (0, 1, 2, 3, 5):
            i = T.i.values + h; a = T.a.values; j = T.j.values; T[f"c{h}"] = P["C"][i, j] / P["O"][a, j] - 1 - L.COST; T[f"x{h}"] = T[f"c{h}"] - (np.exp(P["cum"][i] - P["cum"][a]) * np.sqrt(np.exp(P["cum"][i + 1] - P["cum"][i])) - 1)
        A[m] = T
    A["the three Gulf markets"] = pd.concat([A[m] for m in ("kuwait", "qatar", "dubai")]); A["all four"] = pd.concat([A["saudi"], A["the three Gulf markets"]])
    print("after 0.4% costs / over the own market (t by weeks); sold at the ...\n" + f"{'':24s}{'n':>5s}{'open of D':>22s}" + "".join(f"{'close of D' + ('+' + str(h) if h else ''):>22s}" for h in (0, 1, 2, 3, 5)))
    for nm, T in A.items():
        for y, q in (("all years", T), ("from 2020", T[T.date >= "2020"])): print(f"{nm if y == 'all years' else '   from 2020':24s}{len(q):5d}{100*q.r.mean():+9.2f} /{100*q.x.mean():+6.2f} ({L.tw(q):.1f})" + "".join(f"{100*q[f'c{h}'].mean():+9.2f} /{100*q[f'x{h}'].mean():+6.2f} ({L.tw(q, f'x{h}'):.1f})" for h in (0, 1, 2, 3, 5)))
