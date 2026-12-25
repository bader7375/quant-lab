"""Round 128, a check of the data after the exam: on a real dividend date the price really falls.  For every payout of rule A: how much of the payout did the share fall at the open and at the close of D (raw prices), and what part of the gain came before D?
R128_OPEN=1 R121_OPEN=1 python3 dates128.py"""
import numpy as np, pandas as pd, lib128 as L
S = L.saudi(); M = dict(saudi=(S, L.events(S))); [M.__setitem__(m, (lambda g: (g, L.events(g, (2, 1), (6, 30))))(L.gulf(m))) for m in ("kuwait", "qatar", "dubai")]; keep = {}
print(f"{'market':8s}{'years':>9s}{'n':>5s} | payout | fall at D as part of the payout: middle at the close | days around D with the biggest fall: D-2 D-1  D  D+1 D+2 | gain before D (to the last close with the payout)  night into D | over the market: before D, night")
for m, (P, E) in M.items():
    T = L.trade(P, E[(E.kind == "assembly") & (E.y >= .02)], 7, 0); T = T[T.date >= ("2013" if m == "saudi" else "2010")]; i, j = T.b.values, T.j.values; raw = P["raw"]; T["fc"] = -(raw[i, j] / raw[i - 1, j] - 1) / T.y; near = np.stack([raw[i + h, j] / raw[i + h - 1, j] - 1 for h in range(-2, 3)], 1); T["low"] = near.argmin(1) - 2
    T["pre"] = P["C"][i - 1, j] / P["O"][T.a.values, j] - 1; T["night"] = P["O"][i, j] / P["C"][i - 1, j] - 1; T["premk"] = np.exp(P["cum"][i] - P["cum"][T.a.values]) - 1; keep[m] = T
    for e, a, z in (("to 2019", "2010", "2019-12-31"), ("2020-26", "2020", "2026-12-31")):
        g = T[(T.date >= a) & (T.date <= z)]
        if len(g): c = g.low.value_counts(normalize=True).reindex(range(-2, 3)).fillna(0); print(f"{m:8s}{e:>9s}{len(g):5d} | {100*g.y.median():5.1f}% | {g.fc.median():6.2f}; below a quarter of the payout in {100*(g.fc<.25).mean():3.0f}% | " + " ".join(f"{100*v:3.0f}%" for v in c) + f" | {100*g.pre.mean():+.2f}%  {100*g.night.mean():+.2f}% | {100*(g.pre-g.premk).mean():+.2f}%")
print("\nonly payouts whose price fell by at least half of the payout on D itself (raw close to close, so surely a real date):")
for m, T in keep.items():
    for e, a, z in (("to 2019", "2010", "2019-12-31"), ("2020-26", "2020", "2026-12-31")): g = T[(T.date >= a) & (T.date <= z) & (T.fc >= .5)]; h = T[(T.date >= a) & (T.date <= z) & (T.fc < .5)]; print(f"  {m:8s}{e:>8s}: {len(g):4d} trades, after costs {100*g.r.mean():+.2f}%, over the market {100*g.x.mean():+.2f}% | the others: {len(h):4d}, {100*h.r.mean():+.2f}%, {100*h.x.mean():+.2f}%")
print("\nthe trade that never touches D: bought at the open of D-7, sold at the last close with the payout (after 0.4% costs, over the market):"); [print(f"  {m:8s} to 2019 {100*(T[T.date<'2020'].pre-T[T.date<'2020'].premk).mean()-.4:+.2f}%  2020-26 {100*(T[T.date>='2020'].pre-T[T.date>='2020'].premk).mean()-.4:+.2f}%  t by weeks, all years {L.tw(T.assign(x=T.pre-T.premk-.004)):.1f}") for m, T in keep.items()]
