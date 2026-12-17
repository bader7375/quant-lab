"""Round 104: the trend book, day by day. Signals at the close, trades at the next open, `side` cost per side (0.2% = 0.4% round trip),
idle money earns nothing unless cash=True. A position is w x the account at the previous close; at most `slots` positions and
`per_day` new buys a day (higher `rank` first). Exits, checked at each close and sold at the next open:
  "atr":  the close falls more than k_atr x ATR(20, at the signal) below the highest close since the buy (a trailing stop);
  "ma":   the close is below the moving average X[ma_key];
  cap:    optional, sold after `cap` sessions.
late=1 makes every buy and every sale one session later (the stress test)."""
import numpy as np, pandas as pd


def _exit_now(kind, c, peak, atr_e, k_atr, ma):
    if not np.isfinite(c): return False
    if kind == "atr": return c < peak - k_atr * atr_e
    if kind == "ma": return np.isfinite(ma) and c < ma
    if kind == "both": return c < peak - k_atr * atr_e or (np.isfinite(ma) and c < ma)
    raise ValueError(kind)


def simulate(B, X, cand, rank, exit_kind="atr", k_atr=3.0, ma_key="sma100", cap=None, slots=20, w=0.05, per_day=3, side=0.002,
             regime=None, start=None, end=None, cash=False, late=0, pick=None, force_exit=None, size=None, log=None, final=None):
    """-> (equity Series, invested-share Series, trades DataFrame). pick: optional function(t, list of candidate j, k) -> chosen
    list (used for random picks); otherwise the top of `rank`. force_exit: bool per close, sell everything at the next open.
    size: optional table of position sizes (fraction of the account) used instead of w. log: optional list that receives
    (close t, stock j, code) for every candidate and what became of it (1 chosen, -1 day limit, 0 no free slot, -7 weather,
    -9 not traded at the open, -4 not enough cash); final: optional dict that receives the sales and buys pending after the
    last close. Neither changes what is traded."""
    T = B.T; Of, Cl, Cf = B.Of, B.Cl, B.Cf; atr = X["atr"]; ma = X.get(ma_key) if exit_kind in ("ma", "both") else None
    s = 0 if start is None else int(np.searchsorted(B.dates.values, np.datetime64(start)))
    e = T if end is None else int(np.searchsorted(B.dates.values, np.datetime64(end), side="right"))
    rk = np.where(np.isfinite(rank), rank, -np.inf)
    cash_ = 1.0; pos = {}; buys = {}; sells = {}; eq = np.full(T, np.nan); inv = np.full(T, np.nan); out = []; eq_prev = 1.0
    for t in range(s, e):
        for j in [j for j, d in sells.items() if d == t]:                       # sales at the open
            p = pos.pop(j); del sells[j]; px = Of[t, j]; cash_ += p["sh"] * px * (1 - side)
            out.append((p["i"], j, p["d1"], p["px"], t, px, px * (1 - side) / (p["px"] * (1 + side)) - 1, p["w"]))
        for j, i in sorted([(j, i) for j, (d, i) in buys.items() if d == t], key=lambda x: -rk[x[1], x[0]]):   # buys at the open
            del buys[j]
            if j in pos or len(pos) >= slots or not (np.isfinite(Cl[t, j]) and Of[t, j] > 0):
                if log is not None: log.append((i, j, 0 if (j not in pos and len(pos) >= slots) else -9))
                continue
            ww = w if size is None else size[i, j]; amt = ww * eq_prev
            if cash_ < amt * 0.999:
                if log is not None: log.append((i, j, -4))
                continue
            cash_ -= amt; pos[j] = dict(sh=amt / (Of[t, j] * (1 + side)), px=Of[t, j], d1=t, i=i, peak=Of[t, j], atr=atr[i, j], w=ww)
        if cash: cash_ *= 1 + B.rate[t]
        held = sum(p["sh"] * Cf[t, j] for j, p in pos.items()); eq[t] = cash_ + held; inv[t] = held / eq[t]; eq_prev = eq[t]
        for j, p in pos.items():                                               # exits at the close
            c = Cl[t, j]
            if np.isfinite(c): p["peak"] = max(p["peak"], c)
            if j in sells: continue
            if (force_exit is not None and force_exit[t]) or _exit_now(exit_kind, c, p["peak"], p["atr"], k_atr, None if ma is None else ma[t, j]) \
                    or (cap is not None and t - p["d1"] + 1 >= cap):
                sells[j] = t + 1 + late
        if regime is not None and not regime[t]:
            if log is not None: log.extend((t, j, -7) for j in np.where(cand[t])[0] if j not in pos)
            continue
        c_ = [j for j in np.where(cand[t])[0] if j not in pos and j not in buys and np.isfinite(atr[t, j])]
        if not c_: continue
        free = slots - (len(pos) - sum(1 for j in sells if sells[j] <= t + 1 + late)) - len(buys)
        k = min(per_day, free)
        if k <= 0:
            if log is not None: log.extend((t, j, 0) for j in c_)
            continue
        ch = pick(t, c_, k) if pick is not None else sorted(c_, key=lambda j: -rk[t, j])[:k]
        for j in ch: buys[j] = (t + 1 + late, t)
        if log is not None:
            chs = set(ch); log.extend((t, j, 1 if j in chs else (-1 if k == per_day else 0)) for j in c_)
    if final is not None: final.update(sells=sorted(j for j, d in sells.items() if d >= e), buys=sorted((j, i) for j, (d, i) in buys.items() if d >= e))
    for j, p in pos.items():                                                    # still held at the end: marked at the last close
        px = Cf[e - 1, j]; out.append((p["i"], j, p["d1"], p["px"], None, px, px * (1 - side) / (p["px"] * (1 + side)) - 1, p["w"]))
    tr = pd.DataFrame(out, columns=["i", "j", "d1", "entry", "xo", "exit", "net", "w"])
    return pd.Series(eq, index=B.dates), pd.Series(inv, index=B.dates), tr


def shadow(B, X, cand, exit_kind="atr", k_atr=3.0, ma_key="sma100", cap=None, side=0.002, start=None, end=None):
    """every signal as its own trade (no slots): buy at the next open, sell by the exit rule; a stock's later signals are ignored
    while its trade is open. -> DataFrame i, j, d1, xo, net, held."""
    T = B.T; Of, Cl = B.Of, B.Cl; atr = X["atr"]; ma = X.get(ma_key) if exit_kind in ("ma", "both") else None
    s = 0 if start is None else int(np.searchsorted(B.dates.values, np.datetime64(start)))
    e = T if end is None else int(np.searchsorted(B.dates.values, np.datetime64(end), side="right"))
    out = []
    for j in range(B.N):
        nxt = -1
        for i in np.where(cand[s:e, j])[0] + s:
            if i < nxt or i + 1 >= e or not np.isfinite(atr[i, j]) or not (np.isfinite(Cl[i + 1, j]) and Of[i + 1, j] > 0): continue
            d1 = i + 1; px = Of[d1, j]; peak = px; xo = None
            for t in range(d1, e):
                c = Cl[t, j]
                if np.isfinite(c): peak = max(peak, c)
                if _exit_now(exit_kind, c, peak, atr[i, j], k_atr, None if ma is None else ma[t, j]) or (cap is not None and t - d1 + 1 >= cap):
                    xo = t + 1; break
            if xo is None or xo >= e: xp = B.Cf[e - 1, j]; xo_ = e
            else: xp = Of[xo, j]; xo_ = xo
            out.append((i, j, d1, xo, xp * (1 - side) / (px * (1 + side)) - 1, xo_ - d1)); nxt = xo_
    return pd.DataFrame(out, columns=["i", "j", "d1", "xo", "net", "held"])


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return dict(g=np.nan, dd=np.nan, ratio=np.nan, sh=np.nan)
    yrs = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    r = x.pct_change().dropna(); sh = r.mean() / r.std() * np.sqrt(250) if r.std() > 0 else np.nan
    return dict(g=g, dd=dd, ratio=g / dd if dd > 0 else np.nan, sh=sh)


def tstats(tr, B, a, b):
    if tr is None or not len(tr): return dict(n=0, py=0.0, win=np.nan, avg=np.nan, held=np.nan)
    d = B.dates; m = (d[tr.d1.values] >= pd.Timestamp(a)) & (d[tr.d1.values] <= pd.Timestamp(b)); x = tr[m]
    yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
    held = ((x.xo.fillna(B.T).astype(int) if "xo" in x else x.held) - x.d1).mean() if len(x) else np.nan
    return dict(n=int(len(x)), py=len(x) / yrs, win=float((x.net > 0).mean()) if len(x) else np.nan, avg=float(x.net.mean()) if len(x) else np.nan, held=held)


def row(eq, inv, tr, B, a, b):
    p = perf(eq, a, b); q = tstats(tr, B, a, b); ex = float(inv.loc[a:b].mean())
    return dict(p, **q, exp=ex)


def fmt(r):
    f = lambda x, s="{:+.1%}": "  n/a " if x is None or not np.isfinite(x) else s.format(x)
    return (f"{f(r['g'])} DD {f(r['dd'], '{:.1%}')} ratio {f(r['ratio'], '{:.2f}')} | {r['n']:4d} trades ({r['py']:4.1f}/yr) "
            f"win {f(r['win'], '{:.0%}')} avg {f(r['avg'])} held {f(r['held'], '{:.0f}')} | invested {f(r['exp'], '{:.0%}')}")


def episodes(eq, a, b, k=3):
    """the k worst falls of an account between a and b: depth, high -> low (and the date it was back at the high)."""
    x = eq.loc[a:b].dropna(); dd = x / x.cummax() - 1; out = []; used = np.zeros(len(x), bool)
    for _ in range(k):
        m = np.where(used, 0, dd.values).argmin()
        if dd.values[m] >= -0.03: break
        pk = x.iloc[:m + 1].values.argmax(); rec = np.where(x.values[m:] >= x.values[pk])[0]; r = m + rec[0] if len(rec) else len(x) - 1
        used[pk:r + 1] = True; out.append(f"{dd.values[m]:.1%} {x.index[pk].date()} -> {x.index[m].date()} (back {x.index[r].date() if len(rec) else 'not yet'})")
    return "; ".join(out)
