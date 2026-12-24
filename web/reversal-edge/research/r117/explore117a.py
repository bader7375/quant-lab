"""Round 117, design years only: does a paper that fell more than its look-alikes, its company's other papers or all papers come back?  python3 explore117a.py"""
import lib117 as L, numpy as np, pandas as pd, time, warnings; warnings.filterwarnings("ignore")
E = [("08-11", "2008-01-01", "2011-12-31"), ("12-15", "2012-01-01", "2015-12-31"), ("16-19", "2016-01-01", "2019-12-31")]
if __name__ == "__main__":
    assert not L.OPEN; t0 = time.time(); Z = L.panel(); el = L.usable(Z); al = L.alike(Z); print(Z["P"].shape, "usable papers a day:", {y: int(el.loc[str(y)].sum(1).median()) for y in range(2006, 2020)}, f"{time.time()-t0:.0f}s"); lp = np.log(Z["A"].ffill(limit=5)); O = Z["O"]
    near = pd.DataFrame(np.nan, el.index, el.columns)
    for a, b, j, top, c in al: near.iloc[a:b, j] = c
    print("how alike the look-alikes are (link of five-session moves):", {y: round(float(near.where(el).loc[str(y)].stack().median()), 2) for y in range(2006, 2020)})
    Y = {h: (O.shift(-1 - h) / O.shift(-1) - 1).where(lambda x: x.abs() < .8) for h in (5, 10, 20, 40)}; day = lambda s: pd.DatetimeIndex(s.index); M = Z["M"]; Yl = {h: (O.shift(-2 - h) / O.shift(-2) - 1).where(lambda x: x.abs() < .8) for h in (5, 10, 20, 40)}
    def link(S, y): a = S.where(el & y.notna()).rank(axis=1, pct=True); b = y.where(a.notna()).rank(axis=1, pct=True); a = a.sub(a.mean(axis=1), axis=0); b = b.sub(b.mean(axis=1), axis=0); return ((a * b).sum(axis=1) / np.sqrt((a ** 2).sum(axis=1) * (b ** 2).sum(axis=1))).where(a.notna().sum(axis=1) >= 15)
    def low(S, y, q=.1): r = S.where(el & y.notna()).rank(axis=1, pct=True); d = y.sub(y.where(el).mean(axis=1), axis=0); return d.where(r <= q)
    pay = Z["X"]; print("\nfall against ..., over n sessions: rank link with the next h sessions (from the next open) | the tenth that fell most: points above the average paper in 20 sessions, and the same a day late")
    for nm, w in (("look-alikes", 0), ("twins", 1), ("all papers", 2), ("nothing (own fall)", None)):
        for n in (1, 3, 5, 10, 20, 60, 120):
            x = lp - lp.shift(n); rel = x if w is None else x - L.others(Z, el, al, x)[w]; d1 = lp.diff(); d1 = d1 if w is None else d1 - L.others(Z, el, al, d1)[w]; s = d1.rolling(120, min_periods=60).std().clip(lower=.001); S = rel / (s * np.sqrt(n))
            q = {h: -link(S, Y[h]) for h in (5, 20)}; g = low(S, Y[20]).stack(); gl = low(S, Yl[20]).stack(); dt = g.index.get_level_values(0); dl = gl.index.get_level_values(0)
            print(f"{nm:20s} n {n:3d}" + "".join(f" | {e} {q[5].loc[a:b].mean():+.3f} {q[20].loc[a:b].mean():+.3f}  {100*g[(dt >= a) & (dt <= b)].mean():+.2f} late {100*gl[(dl >= a) & (dl <= b)].mean():+.2f}" for e, a, b in E), flush=True)
    print(f"{time.time()-t0:.0f}s")
