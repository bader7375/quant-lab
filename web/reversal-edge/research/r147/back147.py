"""Round 147: "Money is back" (analyst 5's card 1), rebuilt from its words only, with my own tables and my own account.
Evening: the average liquid share rose 0.5% or more and the money traded by all of them was at least 1.4 times its usual day (middle of the 20 sessions before).
Next open: 10 shares, a tenth of the account each. Sold at the open 5 sessions later. New signals while holding are ignored. Idle money earns nothing.
Which 10: of the 60 most traded, the best sum of three ranks: moves most with the market (120 sessions), furthest below its one-year high, furthest behind its own sector over 5 sessions.
python3 back147.py practice                    2004-2019, nothing later is loaded
R147_OPEN=1 python3 back147.py exam            2020-26 once, only after PREREG.md is pushed -> exam147.json"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../strat26", "../tadawul", "../../fable")]
WORK = os.environ["RE_WORK"].rstrip("/"); OPEN = os.environ.get("R147_OPEN") == "1"; EPS = 1e-9


class P:                                                                         # one price table with everything known at each close
    def __init__(s, kind, last=None):
        old = os.getcwd(); os.chdir(os.path.join(WORK, "r27")); sys.path.insert(0, os.path.join(HERE, "../strat26"))
        try: from sectors import industry                                       # it reads two small files next to the work folder
        finally: os.chdir(old)
        if kind == "old":
            import library as LB
            D = LB.panel(start="2001-01-01", end="2012-12-31"); C, O, H, L, VAL, el = (D[k] for k in ("C", "O", "H", "L", "VAL", "elig"))
        else:
            S = pickle.load(open(f"{WORK}/r100_snapshot.pkl", "rb")); C, O, H, L, VAL, el = (S[k] for k in ("PC", "O", "H", "L", "VAL", "elig"))
        end = pd.Timestamp("2019-12-31") if not OPEN else C.index[-1]; end = min(end, pd.Timestamp(last)) if last else end; k = int(np.searchsorted(C.index.values, np.datetime64(end), side="right")); ix, cx = C.index[:k], list(C.columns)
        f = lambda x: x.reindex(index=C.index, columns=cx).iloc[:k]; C, O, H, L, VAL = (f(x).astype(float) for x in (C, O, H, L, VAL)); el = f(el).fillna(False).astype(bool); C, O = C.where(C > 0), O.where(O > 0); O = O.where(C.notna()); s.dates, s.cols = ix, [str(c) for c in cx]
        s.sector = np.array([industry(c.split("~")[0].split(".")[0]) for c in s.cols]); s.O, s.C, s.H, s.L, s.V = O.values, C.values, H.values, L.values, VAL.fillna(0).values; s.F = C.ffill().values
        med = VAL.rolling(60, min_periods=20).median(); s.med = med.values; s.el = el.values & (s.med >= 3e6) & np.isfinite(s.C); r = np.log(C).diff(); r = r.where(r.abs() <= .25).values; s.r = r                                  # a step over 25% is a company event or a fault, never a gain
        el_y = np.vstack([np.zeros((1, len(cx)), bool), s.el[:-1]]); use = np.where(el_y, r, np.nan); s.mk = np.nanmean(use, 1); s.mk = np.where(np.isfinite(use).sum(1) >= 20, s.mk, np.nan); s.pct = np.nanmean(np.where(el_y, np.expm1(r), np.nan), 1)
        tot = np.where(el_y, s.V, 0).sum(1); s.busy = tot / pd.Series(tot).rolling(20, min_periods=15).median().shift(1).values; s.tot = tot

    def signal(s, up=.005, money=1.4): return (np.nan_to_num(s.pct, nan=-1) >= up - EPS) & (np.nan_to_num(s.busy) >= money)

    def facts(s, t):                                                             # the three facts of every share, from data up to the close of session t
        a = max(0, t - 119); R, m = s.r[a:t + 1], s.mk[a:t + 1]; g = np.isfinite(R) & np.isfinite(m)[:, None]; n = g.sum(0); M = np.where(g, m[:, None], 0.); X = np.where(g, R, 0.); mm, xm = M.sum(0) / np.maximum(n, 1), X.sum(0) / np.maximum(n, 1); beta = ((M - mm) * (X - xm) * g).sum(0) / np.maximum((np.square(M - mm) * g).sum(0), 1e-12); beta = np.where(n >= 60, beta, np.nan)
        y = s.F[max(0, t - 249):t + 1]; far = s.F[t] / np.nanmax(np.where(np.isfinite(y), y, -1), 0) - 1; r5 = np.nansum(s.r[t - 4:t + 1], 0); behind = np.full(len(r5), np.nan)
        for q in np.unique(s.sector): j = (s.sector == q) & s.el[t]; behind[s.sector == q] = r5[s.sector == q] - (r5[j].mean() if j.any() else np.nan)
        return beta, far, behind

    def score(s, t, top=60, parts=(1, 1, 1)):
        e = np.flatnonzero(s.el[t]); e = e[np.argsort(-s.med[t][e])][:top]; v = np.zeros(len(e))
        for x, sg, w in zip(s.facts(t), (1, -1, -1), parts):
            if w: v += pd.Series(sg * x[e]).rank(pct=True).fillna(.5).values
        return e, v

    def pick(s, t, n=10, top=60, parts=(1, 1, 1)): e, v = s.score(t, top, parts); return e[np.argsort(-v, kind="stable")]


def lim(d): return .05 if pd.Timestamp("2006-02-25") <= d <= pd.Timestamp("2006-03-31") else .10


def account(p, sig, choose, a, b, h=5, side=.002, late=0, n=10):
    """equal places, orders filled at the next open; a share that opens at its upper limit is not bought, one that opens at its lower limit is sold at the first later open."""
    i0, i1 = int(np.searchsorted(p.dates.values, np.datetime64(a))), int(np.searchsorted(p.dates.values, np.datetime64(b), side="right")) - 1; cash, pos, out, plan, eq, tr = 1., {}, None, None, [], []
    for t in range(i0, i1 + 1):
        up = lim(p.dates[t])
        if pos and t >= out:
            for j in list(pos):
                o = p.O[t, j]; pc = p.F[t - 1, j]
                if (np.isfinite(o) and o > pc * (1 - up * .94)) or t - out >= 10: q, px, t0 = pos.pop(j); o = o if np.isfinite(o) else p.F[t, j]; cash += q * o * (1 - side); tr.append((t0, t, j, o * (1 - side) / (px * (1 + side)) - 1))
        if plan is not None and t == plan[0]:
            if not pos:
                js = [j for j in plan[1] if np.isfinite(p.O[t, j]) and p.O[t, j] < p.F[t - 1, j] * (1 + up * .94)][:n]; A = cash
                for j in js: q = A / n / (p.O[t, j] * (1 + side)); cash -= A / n; pos[j] = (q, p.O[t, j], t)
                out = t + h
            plan = None
        eq.append(cash + sum(q * p.F[t, j] for j, (q, _, _) in pos.items())); d = t - late
        if d >= i0 and sig[d] and (not pos or t + 1 >= out): plan = (t + 1, choose(d))
    return np.array(eq), p.dates[i0:i1 + 1], tr


def perf(eq, d): y = (d[-1] - d[0]).days / 365.25; e = np.r_[1., eq]; return 100 * (e[-1] ** (1 / y) - 1), 100 * (1 - e / np.maximum.accumulate(e)).max()


ERA = {"2004-08": ("old", "2004-01-01", "2008-12-31"), "2009-12": ("old", "2009-01-01", "2012-12-31"), "2013-16": ("live", "2013-08-13", "2016-12-31"), "2017-19": ("live", "2017-01-01", "2019-12-31")}


def practice():
    t0 = time.time(); T = {k: P(k) for k in ("old", "live")}; O = {}
    def row(nm, up=.005, money=1.4, **kw):
        pk = {k: kw.pop(k) for k in ("top", "parts") if k in kw}; n = kw.pop("n", 10); w = []
        for e, (k, a, b) in ERA.items():
            p = T[k]; choose = (lambda d, p=p: p.pick(d, n, **pk)) if n < 999 else (lambda d, p=p: np.flatnonzero(p.el[d])); s = p.signal(up, money)
            if n >= 999: eq, dd, tr = every(p, s, a, b, **kw)
            else: eq, dd, tr = account(p, s, choose, a, b, n=n, **kw)
            g, f = perf(eq, dd); w.append((round(g, 1), round(f, 1), len(tr) / ((dd[-1] - dd[0]).days / 365.25), 100 * np.mean([x[3] for x in tr]) if tr else np.nan))
        O[nm] = w; print(f"{nm:34s} " + " | ".join(f"{g:+5.1f} / {f:4.1f} ({x:+.2f}%, {m:.0f})" for g, f, m, x in w), flush=True)
    print("growth a year / worst fall (average trade after costs, trades a year)", list(ERA)); row("the rule, 0.4%"); row("0.8%", side=.004); row("one day late", late=1); row("the average share", n=999); row("money 1.3x", money=1.3); row("money 1.5x", money=1.5); row("market up 0.3%", up=.003); row("market up 1.0%", up=.01); row("sold after 3", h=3); row("sold after 7", h=7); row("5 shares", n=5); row("20 shares", n=20); row("without beta", parts=(0, 1, 1)); row("without the high", parts=(1, 0, 1)); row("without the sector", parts=(1, 1, 0))
    json.dump(O, open(os.path.join(HERE, "practice147.json"), "w"), indent=1); print(f"{time.time()-t0:.0f} s")


def every(p, sig, a, b, h=5, side=.002, late=0):
    """the same evenings, but all liquid shares in equal parts."""
    i0, i1 = int(np.searchsorted(p.dates.values, np.datetime64(a))), int(np.searchsorted(p.dates.values, np.datetime64(b), side="right")) - 1; t, eq, E, tr = i0, 1., [], []
    while t <= i1:
        if t - late >= i0 and sig[t - late] and t + 1 + h <= i1:
            j = np.flatnonzero(p.el[t - late] & np.isfinite(p.O[t + 1]) & (p.O[t + 1] < p.F[t] * (1 + .94 * lim(p.dates[t + 1])))); x = p.F[t + 1:t + 1 + h][:, j] / p.O[t + 1, j]; e = p.O[t + 1 + h, j]; e = np.where(np.isfinite(e), e, p.F[t + 1 + h, j]) / p.O[t + 1, j]; E.append(eq); E += list(eq * (1 - side) * np.nanmean(x, 1)); eq *= (1 - side) ** 2 * np.nanmean(e); tr.append((t + 1, t + 1 + h, -1, (1 - side) ** 2 * np.nanmean(e) - 1)); t += 1 + h
            if t <= i1 and False: pass
        else: E.append(eq); t += 1
    E = np.array(E[:i1 - i0 + 1]); return E, p.dates[i0:i0 + len(E)], tr


if __name__ == "__main__": dict(practice=practice)[sys.argv[1]]()
