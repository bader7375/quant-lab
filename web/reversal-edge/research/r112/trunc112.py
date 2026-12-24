"""Round 112, section 9: every fact rebuilt from raw files cut at a date must equal the full build up to that date.
python3 trunc112.py <market> <cut>      (sa_old: cuts up to 2012; sa and us: any)"""
import os, sys
mk, cut = sys.argv[1], sys.argv[2]; os.environ["R112_END"] = cut
import numpy as np, pandas as pd, lib112 as L
if mk == "sa_old":
    M = L.saudi_old(); k = M["C"].index <= cut
    for q in ("C", "O", "V", "PX", "el", "ms", "model"): M[q] = M[q][k]
else: M = dict(sa=L.saudi, us=L.us)[mk]()
A = L.facts(M); F = L.load(mk); d = A["dates"]; T = len(d); assert (F["dates"][:T] == d).all() and d[-1] <= pd.Timestamp(cut); ci = [F["cols"].index(c) for c in A["cols"]]; bad = {}
gone = [c for c in F["cols"] if c not in A["cols"]]; assert not np.isfinite(F["Cf"][:T][:, [F["cols"].index(c) for c in gone]]).any(1).any() or mk == "us", "a stock is missing"
el = A["el"]; same_el = bool((F["el"][:T][:, ci] == el).all()); other = int(F["el"][:T][:, [F["cols"].index(c) for c in gone]].sum()) if gone else 0
for q in A["F"]:
    x, y = np.where(el, A["F"][q], np.nan), np.where(el, F["F"][q][:T][:, ci], np.nan); w = np.isfinite(x) != np.isfinite(y); e = np.abs(np.nan_to_num(x) - np.nan_to_num(y)); bad[q] = (int(w.sum()), float(e[~w].max()), int((e[~w] > 1e-4).sum()))
ms = np.nanmax(np.abs(A["ms"] - F["ms"][:T]))
print(f"{mk} cut {cut}: {T} sessions, {len(ci)} stocks, liquid list the same: {same_el} (stock-days of stocks absent from the cut: {other}); weather off by at most {ms:.1e}"); print("   " + "  ".join(f"{q} {v[0]}/{v[1]:.0e}/{v[2]}" for q, v in bad.items()) + "   (known-or-not differs / largest gap / gaps above 0.0001)")
