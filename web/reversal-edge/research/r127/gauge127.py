"""Round 127: the fear gauge.   python3 gauge127.py design     (2005-2019 only)          R114_OPEN=1 python3 gauge127.py exam <line> <out> <days>     (once, after the addendum)"""
import os, sys, json, itertools, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, x)) for x in ("../r114", "../r123")]
import lib114 as L, turn123 as T
ERAS = [("2005-12", "2005-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31")]


class Data(T.Data):
    def __init__(s, kinds="income"):
        super().__init__(); inc = s.kind; k = inc if kinds == "income" else ~inc; s.el = L.usable(s.Z).values & k[None, :]; ok = s.el & np.isfinite(s.z); n = ok.sum(1); s.F = np.where(n >= 20, np.nansum(np.where(ok, s.z, 0), 1) / np.maximum(n, 1), np.nan); s.nf = n; s.two = {}
        if kinds == "income":
            for f in ("PCEF", "XMPT"):
                d = L.rd(os.path.join(L.BASE, "r114", "fof", f + ".csv")); q = d.adjclose / d.close; s.two[f] = ((d.open.where(d.open > 0, d.close) * q).reindex(s.d).bfill(limit=3).values, d.adjclose.reindex(s.d).ffill().values, s.d.searchsorted(d.index[0]) + 5)

    def path(s, t, a, b, side, basket=False):
        """value of 1 put in at the open of a: at each close from a to b-1, then at the open of b, after costs"""
        def one(O, A): return np.r_[A[a:b] / O[a], O[b] / O[a]]
        if s.two and not basket and all(a > v[2] for v in s.two.values()): w = np.mean([one(v[0], v[1]) for v in s.two.values()], 0); kind = "two"
        else: q = np.flatnonzero(s.el[t] & np.isfinite(s.O[a]) & np.isfinite(s.O[b])); w = np.vstack([s.A[a:b, q] / s.O[a, q], s.O[b, q] / s.O[a, q]]).mean(1); kind = "all"
        w = w / (1 + side); w[-1] *= 1 - side; return w, kind


def spells(D, line, out, days, first, last):
    i0, i1 = D.d.searchsorted(pd.Timestamp(first)), D.d.searchsorted(pd.Timestamp(last), side="right") - 1; o = []; t = i0
    while t < i1:
        if not (np.isfinite(D.F[t]) and D.F[t] <= line): t += 1; continue
        u = t + 1
        while u < i1 and not (out is not None and np.isfinite(D.F[u]) and D.F[u] >= out) and not (days and u - t >= days): u += 1
        o.append((t, u)); t = u + 1 if u < i1 else i1                                     # signal evenings: bought at the open of t+1, sold at the open of u+1; a new signal counts from the evening after the sale signal
    return o, i0, i1


def run(D, line, out, days, first, last, side=.002, late=0, basket=False, given=None):
    sp, i0, i1 = spells(D, line, out, days, first, last) if given is None else (given, D.d.searchsorted(pd.Timestamp(first)), D.d.searchsorted(pd.Timestamp(last), side="right") - 1); v = np.ones(i1 - i0 + 1); cur = 1.; tr = []; pos = 0
    for t, u in sp:
        a, b = t + 1 + late, min(u + 1 + late, i1)
        if b <= a: continue
        w, k = D.path(t, a, b, side, basket); v[pos:a - i0] = cur; v[a - i0:b - i0] = cur * w[:-1]; cur *= w[-1]; pos = b - i0; tr.append((str(D.d[t].date()), str(D.d[a].date()), str(D.d[b].date()), b - a, float(w[-1] - 1), float(min(0, w.min() - 1)), k, float(D.F[t])))
    v[pos:] = cur; y = (D.d[i1] - D.d[i0]).days / 365.25; dd = float((1 - v / np.maximum.accumulate(v)).max()); r = np.array([x[4] for x in tr]); return dict(g=float(cur ** (1 / y) - 1), dd=dd, n=len(tr), py=len(tr) / y, up=float((r > 0).mean()) if len(r) else np.nan, avg=float(r.mean()) if len(r) else np.nan, inn=float(sum(x[3] for x in tr) / (i1 - i0)), tr=tr, v=v, i0=i0)


if __name__ == "__main__":
    if sys.argv[1] == "design":
        assert not L.OPEN; D = Data(); S = pd.Series(D.F, D.d); print("the gauge, 2005-2019: funds on an average day", int(np.mean(D.nf[S.index >= "2005-01-01"])), "| share of evenings at or below -1, -1.5, -2, -2.5:", [round(float((S["2005":"2019"] <= x).mean()), 3) for x in (-1, -1.5, -2, -2.5)]); R = []
        for line, out, days in itertools.product((-1., -1.5, -2., -2.5), (None, -.5, 0.), (0, 20, 40, 60)):
            if out is None and not days: continue
            q = [run(D, line, out, days, a, b) for _, a, b in ERAS]; good = all(x["g"] > 0 and x["n"] and x["up"] >= .6 for x in q); often = all(x["py"] >= 1 for x in q); ratio = min(x["g"] / max(x["dd"], .005) for x in q); R.append((line, out, days, q, good, often, ratio))
        print(f"{'line in':>8s}{'out at':>8s}{'or days':>8s} | " + " | ".join(f"{e[0]}: growth/fall  trades a year  up  average  time in" for e in ERAS) + " | (1) (2) ratio")
        for line, out, days, q, good, often, ratio in R: print(f"{line:8.1f}{'-' if out is None else out:>8}{days or '-':>8} | " + " | ".join(f"{100*x['g']:+6.1f}/{100*x['dd']:4.1f} {x['py']:8.1f} {100*x['up']:9.0f}% {100*x['avg']:+8.2f}% {100*x['inn']:7.0f}%" for x in q) + f" | {'yes' if good else 'no':>3s} {'yes' if often else 'no':>3s} {ratio:5.2f}")
        ok = sorted([r for r in R if r[4] and r[5]], key=lambda r: -r[6]); print("\nmeets (1) and (2):", len(ok), "of", len(R)); [print("  ", r[:3], "ratio", round(r[6], 2)) for r in ok[:8]]
        if ok:
            r = ok[0]
            for x in r[3]: print("\n".join(f"   {t[0]}  gauge {t[7]:+.1f}  bought {t[1]}  sold {t[2]}  {t[3]:3d} sessions  {100*t[4]:+6.2f}%  lowest {100*t[5]:+6.1f}%  {t[6]}" for t in x["tr"]))
