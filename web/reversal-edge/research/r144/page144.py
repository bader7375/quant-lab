"""Round 144 on the page: writes the document lab/usiv (what option prices expect, per share) and the numbers for the sentence "when the market fell hard".
R131_OPEN=1 R144_OPEN=1 python3 page144.py iv <out.json> <us/latest.json of the page> <evening>        the option swing of every share on the page with quotes, the level, the joined chance table, what may be shown
R131_OPEN=1 R144_OPEN=1 python3 page144.py storm                                                        floors and ceilings when the average share fell or rose hard, 1994-2004 and 2007-26 -> storm144.json
No prices are written, only swings. Source of the quotes: DoltHub, post-no-preference/options (CC BY-SA 4.0)."""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import learn144 as L4
from learn144 import N, S2, J, F, HZ, OUT
AGE = 1; CUT = [(80, 90), (90, 95), (95, 98), (98, 100)]


def shown():
    """the page's table: from what the formula promised to the lowest figure that came true (round 136)."""
    return json.load(open(os.path.join(F.P.TOP, "usopt", "usopt.json")))["shown"]


def low(q, tab): x = np.array(tab, float); return np.interp(100 * q, x[:, 0], x[:, 1])


def iv(out, scan, evening):
    import exam144 as X4
    D, opt, base = X4.data(); B = L4.Joined(D, base, opt); per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; Q = pd.Period(evening, "Q"); t0 = first[Q] if Q in first else len(D.dates); T = {}
    for h in HZ:
        t = B.table(h, t0, 99, "busy"); T[h] = []
        for r in np.round(t.reshape(-1, t.shape[-1]) * 1e5).astype(int): a = int(np.argmax(r > 0)); b = int(np.argmax(r >= 1e5)); T[h].append([a] + r[a:b + 1].tolist())
    nxt = len(D.dates) + 5; lev = {str(Q): [round(float(B.level[h][str(Q)]), 4) for h in F.TIMES]}; g = {h: np.isfinite(B.x[h]) & np.isfinite(B.A[h]) & (D.ti <= nxt - N.GAP) for h in F.TIMES}; lev[str(Q + 1)] = [round(-L4.SHARE * float(np.mean((B.x[h] - B.A[h])[g[h]])), 4) for h in F.TIMES]
    u = json.load(open(scan)); u = u.get("data", u); sym = [r["sym"] for r in u["scan"]]; dates = D.dates[D.dates < pd.Timestamp(evening)].append(pd.DatetimeIndex([evening])); ses, X, G = L4.charged(dates, sym, [int(evening[:4])]); k = int(np.argmax(ses == len(dates) - 1)); assert ses[k] == len(dates) - 1; sh = {}
    gm = np.nanmedian(G[max(0, k - 19):k + 1], 0)
    for j, s in enumerate(sym):
        if np.isfinite(X[k, j]).all(): sh[s] = dict(o=[int(round(1000 * v)) for v in X[k, j].tolist()], g=None if not np.isfinite(gm[j]) else round(100 * float(gm[j]), 1))
    json.dump(dict(v=1, asof=evening, source="DoltHub, post-no-preference/options, CC BY-SA 4.0", times=list(F.TIMES), share=L4.SHARE, level=lev, T=T, sh=sh), open(out, "w"), separators=(",", ":")); print(len(sh), "of", len(sym), "shares with option prices;", os.path.getsize(out), "bytes; level", lev)


def storm():
    """what the page would have said (never more than came true) and what held, by how far the average share had moved on the last day."""
    tab = shown(); O = {}; rowsets = []
    D = N.Data(); B = L4.formula(D, range(2007, D.year.max() + 1)); rowsets.append((D, B, np.flatnonzero(D.busy & (D.year >= 2009)), "busy")); Do = N.Data(S2.OLD); q = pickle.load(open(f"{S2.OLD}/book.pkl", "rb")); Bo = S2.Book.__new__(S2.Book); Bo.__dict__ = dict({k: v for k, v in q.items() if k not in ("D", "H")}, D=Do, H={}); Bo.ev = np.unique(Do.ti); Bo.row = np.searchsorted(Bo.ev, Do.ti); rowsets.append((Do, Bo, np.flatnonzero(Do.busy & (Do.year >= 1994) & (Do.year <= 2004)), "busy")); A = []
    for D, B, rows, lst in rowsets:
        C, P, Y = S2.promises(B, rows, HZ, F.XS, 99, lst)
        for c, (h, x, s) in enumerate(C):
            r = D.z[f"R{h}"][rows].astype(float); m = pd.Series(r).groupby(D.ti[rows]).transform("mean").values; v = low(1 - P[:, c], tab[s]); k = np.isfinite(Y[:, c]) & np.isfinite(v) & (v >= 80); A.append(pd.DataFrame(dict(h=h, s=s, v=v[k], held=1 - Y[k, c], m=m[k], t=D.dates.values[D.ti[rows][k]])))
    A = pd.concat(A); print(len(A), "promises, years", sorted(set(pd.DatetimeIndex(A.t.unique()).year)))
    for s in "du":
        z = A[A.s == s]; m = z.m if s == "d" else -z.m
        for nm, lo, hi in (("hard", -9, -.10), ("fell", -.10, -.05), ("else", -.05, 9)):
            for h in HZ:
                w = z[(z.h == h) & (m > lo) & (m <= hi)]; O[f"{s}|{nm}|{h}"] = [int(w.t.nunique())] + [[round(float(q.v.mean()), 1), round(100 * float(q.held.mean()), 1), len(q)] if len(q := w[(w.v >= a) & (w.v < b)]) >= 100 else None for a, b in CUT]; print(s, nm, h, O[f"{s}|{nm}|{h}"])
    json.dump(O, open(os.path.join(HERE, "storm144.json"), "w"), indent=1)


if __name__ == "__main__": dict(iv=iv, storm=storm)[sys.argv[1]](*sys.argv[2:])
