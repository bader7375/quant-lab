"""Round 128, second check after the exam: rule A sold at the CLOSE of D or at the next open instead of the open of D (an opening price can be an old one; a close is a trade).
R128_OPEN=1 R121_OPEN=1 python3 closes128.py"""
import numpy as np, pandas as pd, lib128 as L
S = L.saudi(); M = dict(saudi=(S, L.events(S))); [M.__setitem__(m, (lambda g: (g, L.events(g, (2, 1), (6, 30))))(L.gulf(m))) for m in ("kuwait", "qatar", "dubai")]
print("after 0.4% costs, over the own market (t by weeks) | bought at the open of D-7"); al = {}
for m, (P, E) in M.items():
    E = E[(E.kind == "assembly") & (E.y >= .02) & (E.date >= ("2013" if m == "saudi" else "2010"))]; T = L.trade(P, E, 7, 0); a, i, j = T.a.values, T.b.values, T.j.values; O, C, cum = P["O"], P["C"], P["cum"]; stale = np.abs(O[i, j] / (C[i - 1, j] / (1 - T.y.values)) - 1) < .002       # the opening price (with the payout added back) = yesterday's close without any fall
    half = np.sqrt(np.exp(cum[i + 1] - cum[i]))                                                              # the market from the open of D to its close: half of open to open
    T["xo"] = T.x; T["xc"] = (C[i, j] / O[a, j] - 1) - (np.exp(cum[i] - cum[a]) * half - 1) - .004; T["xn"] = (O[i + 1, j] / O[a, j] - 1) - (np.exp(cum[i + 1] - cum[a]) - 1) - .004; T["rc"] = C[i, j] / O[a, j] - 1 - .004; T["rn"] = O[i + 1, j] / O[a, j] - 1 - .004; T["stale"] = stale; al[m] = T
    for e, u, z in (("to 2019", "2010", "2019-12-31"), ("2020-26", "2020", "2026-12-31")):
        g = T[(T.date >= u) & (T.date <= z)]; f = lambda c: f"{100*g[c].mean():+.2f}% (t {L.tw(g.assign(x=g[c])):.1f})"
        print(f"  {m:7s}{e:>8s} n {len(g):4d} | sold at the open of D {f('xo')} | at the close of D {f('xc')} | at the next open {f('xn')} | not over the market: {100*g.r.mean():+.2f}%, {100*g.rc.mean():+.2f}%, {100*g.rn.mean():+.2f}% | opening price without any fall: {100*g.stale.mean():.0f}%")
G = pd.concat([al[m] for m in ("kuwait", "qatar", "dubai")]); f = lambda c: f"{100*G[c].mean():+.2f}% (t {L.tw(G.assign(x=G[c])):.1f})"; print(f"  the three Gulf markets, all years, n {len(G)}: open of D {f('xo')} | close of D {f('xc')} | next open {f('xn')}"); H = G[~G.stale]; print(f"  the same without opening prices that did not fall at all, n {len(H)}: open of D {100*H.xo.mean():+.2f}% (t {L.tw(H.assign(x=H.xo)):.1f})")
T = al["saudi"]; T = T[T.date >= "2020"]; H = T[~T.stale]; print(f"  Saudi 2020-26 without such opening prices, n {len(H)}: open of D {100*H.xo.mean():+.2f}% (t {L.tw(H.assign(x=H.xo)):.1f})")
