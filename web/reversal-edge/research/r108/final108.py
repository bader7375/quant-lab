"""Round 108, step 12 (all opened data, US 1980-2026): how many places for calm weather, how many buys and how much money for bad weather, which list. 5 x 3 x 3 settings x 4 lists = 180 plans, every one kept.
make <list> | table | walk     walk = the honesty check: each January choose the plan that was best SO FAR (from 1980), follow it for one year, choose again."""
import lab108 as L, guard108 as G8, data107 as D, numpy as np, pandas as pd, sys, os, pickle, itertools, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
LISTS = (100, 150, 200, 300); SL, PD2, W2 = (6, 8, 10, 12, 20), (2, 3, 4), (.025, .0375, .05); GR = list(itertools.product(SL, PD2, W2)); F = lambda n: os.path.join(D.ROOT, f"final108_{n}.pkl")
def one(g): e, i, t = W.go(L.book(W, FR, slots=g[0], per_day2=g[1], w2=g[2]), start="1980-01-01"); return g, e, i, t[["i", "j", "d1", "xo", "net", "w", "k"]]
def sharpe(m): return m.mean() / m.std() * 12 ** .5 if m.std() > 0 else 0
def load(): return {(n,) + g: v for n in LISTS for g, v in pickle.load(open(F(n), "rb")).items()}


if __name__ == "__main__":
    if sys.argv[1] == "make":
        n = int(sys.argv[2]); W, FR = G8.lworld(n)
        with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = {g: (e, i, t) for g, e, i, t in ex.map(one, GR)}
        pickle.dump(R, open(F(n), "wb")); print(n, len(R), "plans")
    if sys.argv[1] == "table":
        R = load(); E = G8.E4; print("list, calm places of 5%, bad-weather buys a day x size | growth a year / worst fall " + " ".join(f"{e[0]:>10s}" for e in E) + " | Sharpe, growth per average fall, trades a year, won, in use, worst year, losing years of 47")
        for k, (e, i, t) in R.items():
            if k[2:] not in ((2, .025), (3, .025), (2, .0375), (3, .0375), (2, .05), (4, .05)): continue
            q = [S.perf(e, a, b) for _, a, b in E]; m = np.log(e.dropna()).resample("ME").last().diff().dropna(); y = e.resample("YE").last().pct_change().dropna(); print(f"{k[0]:3d} list {k[1]:2d} places {k[2]} x {100*k[3]:4.2f}%  " + " ".join(f"{100*x['g']:+5.1f}/{100*x['dd']:4.1f}" for x in q) + f" | {sharpe(m):4.2f} {q[-1]['g']/np.mean([x['dd'] for x in q[:-1]]):4.2f} {len(t)/46.98:3.0f} {100*(t.net>0).mean():2.0f}% {100*float(i.mean()):2.0f}% {100*y.min():+5.1f}% {(y<0).sum()}")
    if sys.argv[1] == "walk":
        R = load(); r = pd.DataFrame({k: v[0].pct_change() for k, v in R.items()}).fillna(0.); eq = (1 + r).cumprod(); mon = np.log(eq).resample("ME").last().diff(); E = [("85-89", "1985-01-01", "1989-12-31")] + G8.E4[1:-1] + [("85-26", "1985-01-01", "2026-12-23")]
        dd = (1 - eq / eq.cummax()).cummax(); yrs = range(1985, 2027)
        def pick(y, how):
            p = f"{y-1}-12-31"; mm = mon.loc[:p]; sh = mm.mean() / mm.std() * 12 ** .5; g = np.log(eq.loc[:p].iloc[-1]) / (y - 1980); f = dd.loc[:p].iloc[-1]
            if how == "Sharpe": return sh.idxmax()
            if how == "growth per worst fall": return (g / f).idxmax()
            lim = float(how.split("<=")[1][:-1]) / 100; ok = f <= lim; return (g[ok] if ok.any() else -f).idxmax()
        for how in ("Sharpe", "growth per worst fall", "most growth, worst fall so far <=15%", "most growth, worst fall so far <=20%"):
            c = {y: pick(y, how) for y in yrs}; x = pd.concat([r[c[y]].loc[str(y)] for y in yrs]); e = (1 + x).cumprod(); q = [S.perf(e, a, b) for _, a, b in E]; m = np.log(e).resample("ME").last().diff().dropna()
            print(f"{how:40s} " + " ".join(f"{E[i][0]}: {100*v['g']:+5.1f}/{100*v['dd']:4.1f}" for i, v in enumerate(q)) + f" | Sharpe {sharpe(m):.2f} | chosen: " + "; ".join(f"{a}-{b}: {k[0]} list, {k[1]} places, {k[2]} x {100*k[3]:.2f}%" for k, a, b in [(k, *(lambda z: (z[0], z[-1]))([y for y, _ in g])) for k, g in itertools.groupby(c.items(), key=lambda z: z[1])]))
        for k in ((100, 20, 2, .025), (100, 8, 2, .025), (100, 6, 2, .025), (150, 8, 2, .025), (200, 8, 2, .025)): e = eq[k].loc["1985":]; q = [S.perf(e, a, b) for _, a, b in E]; m = np.log(e).resample("ME").last().diff().dropna(); print(f"{'always ' + str(k):40s} " + " ".join(f"{E[i][0]}: {100*v['g']:+5.1f}/{100*v['dd']:4.1f}" for i, v in enumerate(q)) + f" | Sharpe {sharpe(m):.2f}")
