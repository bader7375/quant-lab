"""Round 153, the eleventh rule: the ladder of 1901 (PREREG.md).   python3 ladder153.py sa | world      practice years only"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r151", "../r152", "../r147", "../tadawul", "../../fable")]
from concurrent.futures import ProcessPoolExecutor
import family151 as F, lines151 as L
from numba import njit


@njit(cache=True)
def ladders(C, O, F_, M, el, i0, i1, lots, step, wait, side):
    """-> rows (first evening, share, last day, lots bought, result on the money of all lots, deepest paper loss on that money, 1 = came back)"""
    T, N = C.shape; o = []
    for j in range(N):
        t = i0
        while t < i1:
            if not (el[t, j] and np.isfinite(M[t, j]) and np.isfinite(C[t, j]) and C[t, j] < M[t, j] and F_[t - 1, j] >= M[t - 1, j]): t += 1; continue
            top = M[t, j]; n = 0; cost = 0.; sh = 0.; want = 1; low = 0.; u = t; back = 0; end = min(T - 1, t + wait)
            while u < end:
                u += 1                                                           # the next session: orders at its open
                op = O[u, j] if np.isfinite(O[u, j]) else F_[u, j]
                if back: break
                while n < want and np.isfinite(O[u, j]): cost += 1. / lots; sh += (1. / lots) / (op * (1 + side)); n += 1
                v = sh * F_[u, j] - cost; low = min(low, v)
                if np.isfinite(C[u, j]):
                    if C[u, j] >= top: back = 1
                    want = max(want, min(lots, 1 + int(np.floor((1 - C[u, j] / top) / step + 1e-9))))
            px = O[u, j] if np.isfinite(O[u, j]) else F_[u, j]; o.append((t, j, u, n, sh * px * (1 - side) - cost, low, back)); t = u + 1
    return o


def judge(W, a, b):
    C = W.C; M = L.rmean(np.where(np.isfinite(C), C, np.nan), 250, 200); i0, i1 = max(251, int(np.searchsorted(W.dates, pd.Timestamp(a)))), int(np.searchsorted(W.dates, pd.Timestamp(b), side="right")) - 1; R = pd.DataFrame(ladders(C, W.O, W.F, M, W.el, i0, min(i1, len(C) - 2), 21, .01, 750, .002), columns=["i", "j", "k", "lots", "res", "low", "back"])
    R["avg"] = W.idx[np.minimum(R.k.values, len(W.idx) - 1)] / W.idx[R.i.values + 1] - 1; R["open"] = (R.back == 0) & (R.k >= len(C) - 2); return R


def tell(R, W):
    R = R[~R.open]; y = W.dates.year.values * 4 + (W.dates.month.values - 1) // 3; q = y[R.i.values + 1]; g = R.back == 1; f = lambda x: round(100 * float(x), 2); m, t = F.tmonth(R.res.values, q); d, u = F.tmonth((R.res - R.avg).values, q)
    return dict(ladders=len(R), won=round(100 * float((R.res > 0).mean())), came_back=round(100 * float(g.mean())), gain_when_won=f(R.res[R.res > 0].mean()), loss_when_not=f(R.res[R.res <= 0].mean()) if (R.res <= 0).any() else None, not_back=f(R.res[~g].mean()) if (~g).any() else None, sessions=int((R.k - R.i).mean()), full=round(100 * float((R.lots == 21).mean())), deepest=f(R.low.min()), deeper_than_20=round(100 * float((R.low < -.2).mean())), result=f(m), t=round(float(t), 1), average_share=f(R.avg.mean()), over=f(d), t_over=round(float(u), 1), part_of_all_gains_lost=round(100 * float(-R.res[R.res <= 0].sum() / R.res[R.res > 0].sum())))


def country(mk):
    import world152 as W2
    try: W = W2.world(mk); return mk, tell(judge(W, "2004-01-01", "2019-12-31"), W)
    except Exception as e: return mk, repr(e)


if __name__ == "__main__":
    if sys.argv[1] == "sa":
        import library as LB; from back147 import lim; D = LB.panel(start="2001-01-01", end="2019-12-31"); W = F.World(D["O"].values, D["H"].values, D["L"].values, D["C"].values, D["VAL"].fillna(0).values, (D["elig"] & (D["VAL"].rolling(60, min_periods=20).median() >= 3e6)).values, D["C"].index, np.array([lim(d) for d in D["C"].index]), which=["m"]); R = judge(W, "2004-01-01", "2019-12-31"); O = tell(R, W); O["by first year"] = {int(y): [len(g), round(100 * float(g.res.mean()), 1), round(100 * float((g.res > 0).mean()))] for y, g in R[~R.open].groupby(W.dates.year.values[R[~R.open].i.values])}
    else:
        import world152 as W2
        with ProcessPoolExecutor(3) as ex: Q = {k: v for k, v in ex.map(country, W2.FOLD) if isinstance(v, dict) and v["ladders"] >= 20}
        x = np.array([v["over"] for v in Q.values()]); O = dict(countries=len(Q), ladders=sum(v["ladders"] for v in Q.values()), won=round(float(np.mean([v["won"] for v in Q.values()]))), result=round(float(np.mean([v["result"] for v in Q.values()])), 2), average_share=round(float(np.mean([v["average_share"] for v in Q.values()])), 2), over=round(float(x.mean()), 2), t_over=round(float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))), 1), above=int((x > 0).sum()), deepest=min(v["deepest"] for v in Q.values()))
    json.dump(O, open(os.path.join(HERE, f"ladder153_{sys.argv[1]}.json"), "w"), indent=1); [print(k, v) for k, v in O.items()]
