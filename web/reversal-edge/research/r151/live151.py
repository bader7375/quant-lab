"""Round 151, part A: the walk-forward test of the rule that is traded today (Strategy A).
Menu: every setting of the rule that somebody could have chosen. Each January the best setting of the past (growth a year / worst fall, all years since 2013) trades the coming year. Only the traded years count.
The accounts are whole accounts of one setting each; on 1 January the walk moves to the account of its new choice (the cost of that move is left out and said so).
Usage: RE_WORK=... python3 live151.py check | run          (check: today's setting gives the strategy book's numbers; nothing is judged)"""
import os, sys, json, time, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../r99", "../r106", "../tadawul")]
MENU = dict(lines=[(-1.97, -1.62), (-2.22, -1.87), (-2.47, -2.12), (-2.72, -2.37)], gate=[-.93, -1.18, -1.43, -1.68], hold=[20, 30, 40, 60], order=["vol", "deep", "ranker", "calm"], places=[(5, .05), (10, .025), (20, .0125)], day=[2, 99])
LIVE = dict(lines=(-2.22, -1.87), gate=-1.18, hold=40, order="vol", places=(10, .025), day=2); KEYS = list(MENU)
WORDS = dict(lines="how deep the fall must be", gate="how bad the market must be", hold="sessions held", order="which share first", places="places x size", day="most buys a day")
WIN = {"2016-19": ("2016-01-01", "2019-12-31"), "2016-26": ("2016-01-01", "2026-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}


def settings(): return [dict(zip(KEYS, v)) for v in itertools.product(*MENU.values())]


def signals(B, s, gated=True):
    from engine import first_touch
    ZF = first_touch(B.ZC, s["lines"][0]).values; wf = first_touch(B.ZW, s["lines"][1]); ix = np.searchsorted(B.dates.values, wf.index.values); W = np.zeros((B.T, B.N), bool); W[ix] = wf.reindex(columns=B.cols).fillna(False).values; W[-1] = False
    S = (ZF | W) & (np.nan_to_num(B.MS, nan=9.) <= s["gate"])[:, None] & B.EL
    if gated: S = S & (B.PM > 0)[:, None] & (np.nan_to_num(B.PCT, nan=-1) >= .5) & ~B.LOSS
    return S


def accounts(B, S_, start, end=None, gated=True, side=.002, late=0, part=(0, 1)):
    """-> daily changes of the account of every setting (settings x sessions)"""
    import leaders as LD; rank = {"vol": np.nan_to_num(B.VOL, nan=-9e9), "calm": -np.nan_to_num(B.VOL, nan=9e9), "deep": -np.nan_to_num(np.asarray(B.ZC), nan=9.), "ranker": np.nan_to_num(B.PCT, nan=-1.) if B.PCT is not None else None}; o = {}; memo = {}
    for i, s in enumerate(S_):
        if i % part[1] != part[0]: continue
        k = (s["lines"], s["gate"], s["hold"])
        if k not in memo:
            SH = B.shadow(signals(B, s, gated), hold=s["hold"]); X = np.zeros((B.T, B.N), bool)
            if len(SH): X[SH.i.values, SH.j.values] = True
            memo = {k: X}
        eq, _, _, _ = LD.run(B, [dict(cand=memo[k], rank=rank[s["order"]], cap=s["hold"], slots=s["places"][0], w=s["places"][1], per_day=s["day"])], start=start, end=end, side=side, late=late); o[i] = eq.loc[start:end].pct_change().fillna(0.).values
    return o


def perf(r, dates, a, b):
    m = (dates >= pd.Timestamp(a)) & (dates <= pd.Timestamp(b)); x = np.cumprod(1 + r[..., m], -1); d = dates[m]; y = (d[-1] - d[0]).days / 365.25; g = x[..., -1] ** (1 / y) - 1; pk = np.maximum.accumulate(np.concatenate([np.ones(x.shape[:-1] + (1,)), x], -1), -1)[..., 1:]; dd = (1 - x / pk).max(-1); return g, dd, g / np.maximum(dd, 1e-4)


def book(work=None):
    import saudi; return saudi.load(work)[0]


if __name__ == "__main__":
    t0 = time.time(); B = book(); i = settings().index(LIVE); r = accounts(B, [LIVE], "2013-01-01")[0]; d = B.dates[B.dates >= pd.Timestamp("2013-01-01")]
    for a, b in (("2013-01-01", "2019-12-31"), ("2020-01-01", "2026-12-31"), ("2023-01-01", "2026-12-31")): g, dd, _ = perf(r, d, a, b); print(f"today's setting {a[:4]}-{b[2:4]}: {100*g:+.1f}% a year, worst fall {100*dd:.1f}%")
    print(len(settings()), "settings; today's is number", i, "|", round(time.time() - t0, 1), "s")
