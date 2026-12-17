"""Round 104 exploration, part 3, DESIGN YEARS ONLY (cut at 2019-12-31): the trend book next to the swing strategies in one account.
Strategy A and Swing 3 a day are rebuilt with round 99's engine (it reproduces the strategy book exactly) on the same frozen panel.
One account: the swing strategy at its own sizes, the trend book scaled to the rest (A: up to 25% -> trend at 75%), so the account is
never more than 100% invested; the account's daily return is the sum of the two (both sized off their own accounts)."""
import os, sys, pickle, numpy as np, pandas as pd
import r104data as D, trendsim as TS
from explore104 import sets, LIVE
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r99"))
import r99

END = "2019-12-31"; B, X = D.live(end=END); U, E = sets(B, X); P = LIVE; a0 = P[0][1]
S = pickle.load(open(D.SNAP, "rb")); n = int(np.searchsorted(S["dates"].values, np.datetime64(END), side="right"))
BB = r99.saudi_book(S, n); assert (BB.dates == B.dates).all()
rk = -np.nan_to_num(X["vol"], nan=9); storm = X["wx"] >= 2
RULES = {"B120 MA100": (E["B120"], dict(exit_kind="ma", ma_key="sma100")), "B250 MA100": (E["B250"], dict(exit_kind="ma", ma_key="sma100")),
         "B55 ATR5": (E["B55"], dict(exit_kind="atr", k_atr=5.0)), "B250 ATR5": (E["B250"], dict(exit_kind="atr", k_atr=5.0))}


def line(nm, eq):
    s_ = " | ".join(f"{p} {TS.perf(eq, a, b)['g']:+.1%} DD {TS.perf(eq, a, b)['dd']:.1%} ratio {TS.perf(eq, a, b)['ratio']:.2f}" for p, a, b in P)
    print(f"  {nm:44s} {s_}")


def acct(*parts):
    r = sum(k * eq.pct_change().fillna(0) for k, eq in parts); return (1 + r).cumprod()


def main():
    SW = {}
    for key in ("A", "swing3"):
        eq, tk, _ = r99.run(BB, r99.rule_of(key), start=a0); SW[key] = eq
        print(f"{r99.BASES[key]['name']} rebuilt: {TS.perf(eq, *P[0][1:])}")
    for nm, (sig, kw) in RULES.items():
        print(f"\n# {nm}, dividend payers, storm exit")
        eqT, inv, tr = TS.simulate(B, X, sig & U["paid"], rk, **kw, start=a0, force_exit=storm, regime=~storm)
        eqTa, _, _ = TS.simulate(B, X, sig & U["all"], rk, **kw, start=a0, force_exit=storm, regime=~storm)
        rT = eqT.pct_change().loc[a0:END]
        for key, scale in (("A", .75), ("swing3", .5)):
            rS = SW[key].pct_change().loc[a0:END]; m = lambda x: (1 + x).resample("ME").prod() - 1
            print(f"  correlation with {key}: daily {rT.corr(rS):+.2f}, monthly {m(rT).corr(m(rS)):+.2f}")
            line(f"{r99.BASES[key]['name']} alone", SW[key])
            line(f"trend book at {scale:.0%} alone", acct((scale, eqT)))
            line(f"{r99.BASES[key]['name']} + trend at {scale:.0%}", acct((1, SW[key]), (scale, eqT)))
            line(f"{r99.BASES[key]['name']} + trend, all stocks, {scale:.0%}", acct((1, SW[key]), (scale, eqTa)))


if __name__ == "__main__":
    main()
