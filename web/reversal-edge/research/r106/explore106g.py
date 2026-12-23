"""Exploration G (design years): is it the stock choice or just the calm weather? Random picks, costs, late trades, the short-history ranker,
simple extra filters and sizes on the calm-only leaders book; A 25% beside it unless said."""
import numpy as np, pandas as pd, explore106c as C, explore106e as E, multi106 as MU, sim106 as S, prep106 as PR
P, d, el, fin, wx, last, Q = C.P, C.d, C.el, C.fin, C.wx, C.last, C.Q; q = Q["pred"]; A, L, show = E.A, E.L, E.show; calm_out = wx >= 1; al = np.ones(len(d), bool)
ms = np.nan_to_num(P["ms"], nan=0.); ix = pd.Series(P["idx"].values); r = np.log(ix).diff(); sd = r.rolling(60, min_periods=40).std().shift(20); m20 = (np.log(ix / ix.shift(20)) / (sd * np.sqrt(20))).values
if __name__ == "__main__":
    base = lambda **k: L(out=calm_out, **k)
    print("-- candidate"); show("A + leaders weekly, calm only", [A(), base()]); show("leaders weekly alone, calm only", [base()]); show("A + leaders daily p10, calm only", [A(), base(score=Q["p10"], when=al)])
    print("-- stress"); show("weekly: costs 0.8%", [A(), base()], side=.004); show("weekly: one day late", [A(), base()], late=1); show("daily p10: costs 0.8%", [A(), base(score=Q["p10"], when=al)], side=.004); show("daily p10: one day late", [A(), base(score=Q["p10"], when=al)], late=1)
    show("weekly alone: costs 0.8%", [base()], side=.004); show("weekly alone: one day late", [base()], late=1)
    print("-- random picks: the same book with a random score (new random order each week, held with the same average turnover)")
    rng = np.random.default_rng(7); out = {e: [] for e, _, _ in C.ER}
    for k in range(40):
        # a smooth random score: AR(1) noise per stock, so that names stay in the top half for weeks as the real score does
        e_ = rng.standard_normal(el.shape); a = .97; x = np.empty(el.shape); x[0] = e_[0]
        for t in range(1, len(d)): x[t] = a * x[t - 1] + np.sqrt(1 - a * a) * e_[t]
        rk = pd.DataFrame(np.where(el, x, np.nan)).rank(axis=1, pct=True).fillna(-1).values
        eq, inv, tr, _ = MU.account(P, [base(score=rk)], start="2004-01-01")
        for e, a_, b_ in C.ER: p = S.perf(eq, a_, b_); out[e].append((p["g"], p["dd"], len(tr) / 16))
    real = MU.account(P, [base()], start="2004-01-01")[0]
    for e, a_, b_ in C.ER:
        x = np.array(out[e]); p = S.perf(real, a_, b_); print(f"   {e}: random growth {np.median(x[:,0])*100:+.1f}% ({np.quantile(x[:,0],.1)*100:+.1f} to {np.quantile(x[:,0],.9)*100:+.1f}), fall {np.median(x[:,1])*100:.0f}%, {np.median(x[:,2]):.0f} trades/yr | ours {p['g']*100:+.1f}% / {p['dd']*100:.0f}%, beats {np.mean(x[:,0]<p['g'])*100:.0f}% of 40")
    print("-- extra filters and sizes (weekly, calm only)"); v = P["vol"]; vp = pd.DataFrame(np.where(el, v, np.nan)).rank(axis=1, pct=True).values
    show("buy only above the 100-day average", [A(), base(extra=P["Cl"] > P["ma"][100])]); show("buy only above the 50-day average", [A(), base(extra=P["Cl"] > P["ma"][50])]); show("skip the wildest 20%", [A(), base(extra=vp <= .8)])
    show("sizes 1/15 x 1.6%/vol (0.3-1.5)", [A(), base(size=np.clip(.016 / v, .3, 1.5) / 15)]); show("sizes 1/15 x 2.0%/vol (0.5-1.25)", [A(), base(size=np.clip(.020 / v, .5, 1.25) / 15)])
    show("+ out when 20-day mkt move <= -1.5", [A(), L(out=calm_out | (m20 <= -1.5))]); show("+ out when 20-day mkt move <= -1.25", [A(), L(out=calm_out | (m20 <= -1.25))]); show("+ out when 20-day mkt move <= -1.75", [A(), L(out=calm_out | (m20 <= -1.75))]); show("+ out when 20-day mkt move <= -2", [A(), L(out=calm_out | (m20 <= -2.))])
    print("-- the short-history ranker (like the live one), 2013-19 only"); R = pd.read_parquet(f"{PR.OUT}/rank_short.parquet"); qs = np.nan_to_num(PR.add_rank(P, R), nan=-1.); q10 = np.nan_to_num(PR.add_rank(P, R, col="p10"), nan=-1.)
    show("A + leaders weekly (short ranker)", [A(), base(score=qs)]); show("same + 20-day brake -1.5", [A(), L(out=calm_out | (m20 <= -1.5), score=qs)]); show("A + leaders daily p10 (short ranker)", [A(), base(score=q10, when=al)]); show("A + leaders daily pred (short ranker)", [A(), base(score=qs, when=al)])
    show("storm-out weekly (short ranker)", [A(), L(score=qs)])
