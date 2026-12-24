"""Round 112: do the numbers the page works out by itself (from its daily documents) equal the research code's?   R112_OPEN=1 python3 check_page.py <page_facts.json>"""
import sys, json, numpy as np, lib112 as L
Q = json.load(open(sys.argv[1])); B = L.load("sa"); d = B["dates"]; i = int(np.flatnonzero(d == Q["asof"])[0]); col = {s: j for j, s in enumerate(B["cols"])}; S = [s for s in Q["at"]["model"]]; J = [col[s] for s in S]; bad = 0
print("day", Q["asof"], "| stocks on the page", len(S), "| stocks in the research list", int(B["el"][i].sum()), "| the same list:", set(S) == {B["cols"][j] for j in np.flatnonzero(B["el"][i])})
for k, m in Q["at"].items():
    a = np.array([np.nan if m[s] is None else m[s] for s in S], float); f = B["F"][k][i][J]; p = np.where(np.isfinite(f), B["P"][k][i][J], np.nan); same = np.isfinite(a) == np.isfinite(p); g = np.nanmax(np.abs(a - p)); print(f"  {k:12s} known on both sides {same.mean()*100:5.1f}%   largest difference of place {g:.4f}   {[ (s, None if np.isnan(x) else round(x,3), None if np.isnan(y) else round(float(y),3)) for s, x, y in zip(S, a, p) if (np.isfinite(x) != np.isfinite(y)) or abs(x - y) > .02][:4]}"); bad += int((~same).sum() + (np.abs(a - p) > .02).sum())
R = L.result(B, 40); O = B["Of"]
for k, rows in Q["past"].items():
    day = rows[-1]; t = i - int(k); r = {x[0]: x for x in rows[:-1]}; z = [abs(r[s][1] - B["S"][t][col[s]]) for s in S if r[s][1] is not None and np.isfinite(B["S"][t][col[s]])]; m = [abs(r[s][2] - B["F"]["model"][t][col[s]]) for s in S if r[s][2] is not None and np.isfinite(B["F"]["model"][t][col[s]])]; e = min(t + 41, i); nx = []
    if t + 41 <= i: nx = [abs(r[s][3] - (O[t + 41][col[s]] / O[t + 1][col[s]] * .998 / 1.002 - 1)) for s in S if r[s][3] is not None]
    print(f"  {k:>3s} sessions back: day {day[1]} = {str(d[t].date()).replace('-', '')} | weather {day[2]} against {B['ms'][t]:.2f} | stretch gap {max(z):.3f} | score gap {max(m):.3f} | result gap {'(not finished)' if not nx else f'{max(nx):.4f}'}"); print("      ", " ".join(day[3].split())[:330])
print("ALL THE SAME" if not bad else f"{bad} differences")
