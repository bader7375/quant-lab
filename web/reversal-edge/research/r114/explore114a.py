"""Round 114, design years only: does a wide gap close, and does the buyer earn more than the peers? Every reading, 2001-2012 and 2013-2019.  python3 explore114a.py"""
import lib114 as L, numpy as np, pandas as pd
E = [("01-07", "2001-01-01", "2007-12-31"), ("08-12", "2008-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31")]
if __name__ == "__main__":
    assert not L.OPEN; Z = L.panel(); G, O, el = Z["G"], Z["O"], L.usable(Z); z = L.gapz(G); print("middle gap Z of all usable funds, lowest days:", z.where(el).median(axis=1).sort_values().head(5).round(1).to_dict())
    for h in (10, 20, 40, 60):
        F = (O.shift(-1 - h) / O.shift(-1) - 1).where(el); F = F.where(F.abs() < 1.5); peer = F.mean(axis=1); X = F.sub(peer, axis=0); print(f"\nbought at the next open, held {h} sessions, before costs: average by gap Z today (above the peers of the same day, each day counts once)")
        for a, b in ((-9, -3), (-3, -2.5), (-2.5, -2), (-2, -1.5), (-1.5, -1), (-1, 0), (0, 1), (1, 2), (2, 9)):
            m = el & (z > a) & (z <= b); o = f"  Z {a:+.1f} to {b:+.1f} "
            for n, s, e in E: q = F.where(m).loc[s:e]; y = X.where(m).loc[s:e]; d = y.mean(axis=1).dropna(); o += f" | {n}: {int(m.loc[s:e].sum().sum()):6d} fund-days {100*q.stack().mean():+5.2f}% above peers {100*d.mean():+5.2f}% (t {d.mean()/d.std()*np.sqrt(len(d)/h):+4.1f})"
            print(o)
    ic = {}
    for nm, s in (("gap Z 250", z), ("gap Z 60", L.gapz(G, 60)), ("gap Z 500", L.gapz(G, 500)), ("gap itself", G), ("gap change 5 days", G - G.shift(5)), ("gap change 20 days", G - G.shift(20))):
        F = (O.shift(-21) / O.shift(-1) - 1).where(el); a = s.where(el & F.notna()).rank(axis=1); b = F.where(a.notna()).rank(axis=1); c = a.corrwith(b, axis=1); print(f"rank link with the next 20 sessions, {nm:20s} " + "  ".join(f"{n} {c.loc[s1:e1].mean():+.3f}" for n, s1, e1 in E))
