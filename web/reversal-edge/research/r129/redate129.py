"""Round 129, data check: are some dates of the list a day or two off?  The night into the true dividend date shows a jump down of about the payout.  A payout whose price opened almost unchanged on D (less than a quarter of the payout lower) but opened at least half of the payout lower on another day of D-2 .. D+3
gets that day as its true date D*, and the trade is counted again with it (bought seven sessions before D*, sold at its open).  Without any such day it is 'no fall found' and shown apart.   R128_OPEN=1 R121_OPEN=1 python3 redate129.py"""
import os, sys, numpy as np, pandas as pd; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r128")); import lib128 as L, yearly129 as Y


def redate(P, E):
    """D* for every row of E.  Works on prices WITHOUT payouts: raw close and raw open (= clean open / factor)."""
    C, O, R = P["C"], P["O"], P["raw"]; ro = O * R / C; o = []
    for x in E.itertuples():
        f = lambda i: 1 - ro[i, x.j] / R[i - 1, x.j] if 1 <= i < len(P["d"]) else np.nan
        y = x.div / R[x.i - 1, x.j]; q = {k: f(x.i + k) / y for k in (-2, -1, 0, 1, 2, 3)}
        if q[0] >= .25: o.append(0); continue
        k = [z for z in (1, -1, 2, -2, 3) if q[z] >= .5]; o.append(max(k, key=lambda z: q[z]) if k else 9)
    return np.array(o)


def recount(P, E, k=7):
    """the payout is moved to D*: the prices with payouts are corrected between D and D*"""
    P2 = {**P, "C": P["C"].copy(), "O": P["O"].copy()}; sh = redate(P, E); E2 = E.copy(); E2["shift"] = sh
    for x in E2[(E2["shift"] != 0) & (E2["shift"] != 9)].itertuples():
        g = np.log(1 - x.div / P["raw"][x.i - 1, x.j]); a, b = sorted((x.i, x.i + x.shift)); s = 1 if x.shift > 0 else -1; P2["C"][a:b, x.j] *= np.exp(s * g); P2["O"][a:b, x.j] *= np.exp(s * g)     # days between the listed and the true date still carry (or no longer carry) the payout
    E2["i"] = E2.i + np.where(np.isin(sh, (0, 9)), 0, sh); return P2, E2


if __name__ == "__main__":
    assert L.OPEN; A = {}
    for m in ("saudi", "kuwait", "qatar", "dubai"):
        P = L.saudi() if m == "saudi" else L.gulf(m); f = (3, 1) if m == "saudi" else (2, 1); _, E = Y.yearly(P, f, (6, 30)); E = E[(E.date >= ("2013" if m == "saudi" else "2010")) & (E.i + 5 < len(P["d"]))]; T0 = L.trade(P, E, 7, 0); P2, E2 = recount(P, E); T = L.trade(P2, E2, 7, 0); C = Y.closes(P2, T); T["cr"], T["cx"] = C.r, C.x; A[m] = T; n = T["shift"].value_counts()
        print(f"{m:7s} as listed {100*T0.r.mean():+.2f} / {100*T0.x.mean():+.2f} (t {L.tw(T0):.1f}, n {len(T0)}) | true date = listed {n.get(0,0)}, a day later {n.get(1,0)}, two or three later {n.get(2,0)+n.get(3,0)}, earlier {n.get(-1,0)+n.get(-2,0)}, no fall found {n.get(9,0)}")
    A["the three Gulf markets"] = pd.concat([A[m] for m in ("kuwait", "qatar", "dubai")]); A["all four"] = pd.concat([A["saudi"], A["the three Gulf markets"]]); print("\nwith the true dates: after 0.4% costs / over the own market (t by weeks)" + f"\n{'':24s}{'n':>5s}{'sold at the open of D*':>30s}{'at the close of D*':>26s}{'open, without the ones where no fall was found':>50s}")
    for nm, T in A.items():
        for y, q in (("all years", T), ("from 2020", T[T.date >= "2020"])): z = q[q["shift"] != 9]; print(f"{nm if y == 'all years' else '   from 2020':24s}{len(q):5d}{100*q.r.mean():+18.2f} /{100*q.x.mean():+6.2f} ({L.tw(q):.1f}){100*q.cr.mean():+14.2f} /{100*q.cx.mean():+6.2f} ({L.tw(q, 'cx'):.1f}){100*z.r.mean():+30.2f} /{100*z.x.mean():+6.2f} ({L.tw(z):.1f}), n {len(z)}")
