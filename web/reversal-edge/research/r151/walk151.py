"""Round 151: the walk. Each January the machine looks at the five years before, gives every variant one mark, takes the best one and trades it for one year. Only the traded years count.
Mark of a variant = the weaker of two t-values of its trades in those five years: after costs, and after costs against the average share (trades of one month count as one group).
Half of the mark comes from its neighbours (next level, other width, next holding time), so that a lonely lucky setting does not win. Fewer than 40 trades or 20 months: no mark. No mark above zero: no trades that year."""
import numpy as np, pandas as pd, family151 as F
COST = .004


def marks(W, V, lev, a, b, cost=COST):
    o = []
    mon = W.dates.year.values * 12 + W.dates.month.values
    for v in V:
        x = W.rule(v, lev, a, b); n = len(x)
        if n < 40: o.append((n, np.nan, np.nan, np.nan, np.nan)); continue
        m = mon[x.i.values.astype(int)]
        if len(np.unique(m)) < 20: o.append((n, np.nan, np.nan, np.nan, np.nan)); continue
        r = F.net(x.raw.values, cost); p, tp = F.tmonth(r, m); q, tq = F.tmonth(r - x.avg.values, m); o.append((n, p, tp, q, tq))
    D = pd.DataFrame(o, columns=["n", "net", "t", "on", "t_on"]); D["own"] = D[["t", "t_on"]].min(axis=1).where(D.t.notna()); ix = {v: i for i, v in enumerate(V)}; own = D.own.values; s = np.full(len(V), np.nan)
    for v, i in ix.items():
        if not np.isfinite(own[i]): continue
        b_, k, w, l, m = v; L_ = F.LEVELS if b_ in "ria" else F.HOLDS; q = L_.index(l); nb = [(b_, k, w, L_[z], m) for z in (q - 1, q + 1) if 0 <= z < 3] + ([(b_, k, "a" if w == "s" else "s", l, m)] if b_ in "ria" else []); u = [own[ix[z]] for z in nb if z in ix and np.isfinite(own[ix[z]])]; s[i] = .5 * own[i] + .5 * (np.mean(u) if u else 0.)
    D["mark"] = s; return D


def walk(W, V, years, back=5, grow=None, top=1, keep=None, cost=COST, by="mark"):
    """-> the trades of the traded years, one row each, and what was chosen"""
    out, said = [], []
    for y in years:
        a, b = f"{(grow or y - back)}-01-01", f"{y - 1}-12-31"; lev = W.levels(a, b); D = marks(W, V, lev, a, b, cost); 
        if keep is not None: keep[y] = (lev, D)
        g = D[by].dropna(); g = g[g > 0].sort_values(ascending=False).index[:top]; said.append((y, [(V[i], round(float(D[by][i]), 2), int(D.n[i]), round(100 * float(D.net[i]), 2), round(100 * float(D.on[i]), 2)) for i in g]))
        for i in g: x = W.rule(V[i], lev, f"{y}-01-01", f"{y}-12-31", tail=80); x["v"] = i; x["y"] = y; out.append(x)
    return (pd.concat(out, ignore_index=True) if out else pd.DataFrame()), said


def tell(W, X, cost=COST, name=""):
    if len(X) == 0: return dict(name=name, n=0)
    r = F.net(X.raw.values, cost); mon = (W.dates.year.values * 12 + W.dates.month.values)[X.i.values.astype(int)]; a, t = F.tmonth(r, mon); b, u = F.tmonth(r - X.avg.values, mon); return dict(name=name, n=len(X), months=len(np.unique(mon)), net=round(100 * a, 2), t=round(t, 1), on=round(100 * b, 2), t_on=round(u, 1), won=round(100 * float((r > 0).mean())), held=round(float((X.k - X.i).mean()), 1))
