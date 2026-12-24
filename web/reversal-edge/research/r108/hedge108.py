"""Round 108, step 3 (opened data): the same trades, plus an inverse index position against them. The part of the profit that is only 'the market went up' goes away, and so should the crash.
h = size of the inverse position for each 1 of shares held. It is changed only when it is more than 10% of the account away from where it should be, costs 0.2% a side, 0.9% a year of fund fee, earns no interest,
and always follows one day late (yesterday's holdings against today's market)."""
import lab108 as L, numpy as np, pandas as pd, sys, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor


def positions(W, eq, tr, side=.002):
    """share of the account held at each close, by market and half (days x markets x 2)."""
    T = len(W.dates); Cf = W.pan["Cf"]; e = eq.values; o = np.zeros((T, len(W.mks), 2))
    for a in tr.itertuples():
        x = a.xo if a.xo > 0 else T; base = e[a.d1 - 1] if a.d1 > 0 and np.isfinite(e[a.d1 - 1]) else 1.; o[a.d1:x, W.mk[a.j], a.k] += a.w * base / (a.entry * (1 + side)) * Cf[a.d1:x, a.j]
    return o / np.where(np.isfinite(e), e, 1.)[:, None, None]


def hedged(eq, pos, ref, h, band=.10, side=.002, fee=.009):
    """pos: days x markets; ref: days x markets of the inverse fund's index (daily change)."""
    r = eq.pct_change(fill_method=None).fillna(0).values; H = np.zeros(pos.shape[1]); o = np.zeros(len(r)); used = np.zeros(len(r))
    for t in range(1, len(r)):
        want = h * pos[t - 1]; c = 0.
        if abs(want.sum() - H.sum()) > band or (want.sum() == 0 and H.sum() > 0): c = side * np.abs(want - H).sum(); H = want.copy()
        o[t] = r[t] - (H * ref[t]).sum() - c - fee / 252 * H.sum(); H = H * (1 + ref[t]) if False else H; used[t] = H.sum()
    return pd.Series((1 + np.where(np.isfinite(eq.values), o, 0)).cumprod(), eq.index).where(eq.notna()), used


if __name__ == "__main__":
    s = sys.argv[1]; W, G = L.world(s); eq, inv, tr = W.go(L.book(W, G)); pos = positions(W, eq, tr); chk = np.nanmax(np.abs(pos.sum((1, 2)) - inv.values)[eq.notna().values]); print(f"== {s}: rebuilt holdings against the engine: biggest difference {chk:.1e}\n" + " " * 58 + " ".join(f"{e[0]:>10s}" for e in L.ERAS)); print(L.line("THE RULE, no hedge", eq, tr, inv))
    own = W.avg.values; spy = L.X7.fund("SPY", W.dates).pct_change(fill_method=None).reindex(W.dates).fillna(0).values[:, None]; spyn = np.repeat(spy, pos.shape[1], 1); z = {"calm half": pos[:, :, 0], "both halves": pos.sum(2)}
    for who in z:
        for nm, ref in (("own market's average", own), ("S&P 500", spyn)):
            for h in (.25, .5, .75, 1., 1.25): q, u = hedged(eq, z[who], ref, h); print(L.line(f"{who} against {nm}, h = {h}", q) + f" | inverse held {100*u.mean():.0f}% on average, stocks + inverse at most {100*np.nanmax(u + inv.values):.0f}%")
    k0 = tr.k == 0
    for nm, h in (("calm half alone", "calm"), ("bad half alone", "bad")): e2, i2, t2 = W.go(L.book(W, G, halves=h)); print(L.line(nm + ", no hedge", e2, t2, i2)); p2 = positions(W, e2, t2).sum(2); q, u = hedged(e2, p2, own, 1.); print(L.line(nm + ", own average, h = 1", q)); q, u = hedged(e2, p2, spyn, 1.); print(L.line(nm + ", S&P 500, h = 1", q))
    b = np.array([np.polyfit(own[a.d1 + 1:max(a.xo, a.d1 + 3), W.mk[a.j]], W.r[a.d1 + 1:max(a.xo, a.d1 + 3), a.j], 1)[0] if a.xo > a.d1 + 5 else np.nan for a in tr.itertuples()]); print(f"how much the bought shares move for 1% of their market (middle of the trades): calm {np.nanmedian(b[k0]):.2f}, bad {np.nanmedian(b[~k0]):.2f}")
