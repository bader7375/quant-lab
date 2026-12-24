"""Round 112: do the numbers the page works out by itself (from its daily documents) equal the research code's?   R112_OPEN=1 python3 check_page.py <page_facts.json>"""
import sys, os, json, numpy as np, lib112 as L
Q = json.load(open(sys.argv[1])); B = L.load("sa"); d = B["dates"]; i = int(np.flatnonzero(d == Q["asof"])[0]); col = {s: j for j, s in enumerate(B["cols"])}; S = [s for s in Q["at"]["model"]]; J = [col[s] for s in S]; bad = 0
print("day", Q["asof"], "| stocks on the page", len(S), "| stocks in the research list", int(B["el"][i].sum()), "| the same list:", set(S) == {B["cols"][j] for j in np.flatnonzero(B["el"][i])})
for k, m in Q["at"].items():
    a = np.array([np.nan if m[s] is None else m[s] for s in S], float); f = B["F"][k][i][J]; p = np.where(np.isfinite(f), B["P"][k][i][J], np.nan); same = np.isfinite(a) == np.isfinite(p); g = np.nanmax(np.abs(a - p)); print(f"  {k:12s} known on both sides {same.mean()*100:5.1f}%   largest difference of place {g:.4f}   {[ (s, None if np.isnan(x) else round(x,3), None if np.isnan(y) else round(float(y),3)) for s, x, y in zip(S, a, p) if (np.isfinite(x) != np.isfinite(y)) or abs(x - y) > .02][:4]}"); lk = float(np.corrcoef(a, p)[0, 1]) if k == "model" else 1.; third_ = float(np.mean(np.floor(np.minimum(a, .999) * 3) == np.floor(np.minimum(p, .999) * 3))) if k == "model" else 1.
    if k == "model": print(f"      the daily system trains the same recipe by itself, so this one is judged by its link with the research copy: {lk:.3f}, the same third for {100*third_:.0f} of 100 stocks"); bad += int((~same).sum() + (lk < .95) + (third_ < .85))
    else: bad += int((~same).sum() + (np.abs(a - p) > .02).sum())
M_ = L.saudi(); assert list(M_["C"].columns) == list(B["cols"]); O = M_["O"].astype(float).fillna(M_["C"].astype(float).ffill()).values      # a day without trade: the last close, as the page does (halts112.py: it changes no answer)
for k, rows in Q["past"].items():
    day = rows[-1]; t = i - int(k); r = {x[0]: x for x in rows[:-1]}; z = [abs(r[s][1] - B["S"][t][col[s]]) for s in S if r[s][1] is not None and np.isfinite(B["S"][t][col[s]])]; m = [abs(r[s][2] - B["F"]["model"][t][col[s]]) for s in S if r[s][2] is not None and np.isfinite(B["F"]["model"][t][col[s]])]; e = min(t + 41, i); nx = []
    if t + 41 <= i: nx = [abs(r[s][3] - (O[t + 41][col[s]] / O[t + 1][col[s]] * .998 / 1.002 - 1)) for s in S if r[s][3] is not None]
    print(f"  {k:>3s} sessions back: day {day[1]} = {str(d[t].date()).replace('-', '')} | weather {day[2]} against {B['ms'][t]:.2f} | stretch gap {max(z):.3f} | score gap {max(m):.3f} | result gap {'(not finished)' if not nx else f'{max(nx):.4f}'}"); print("      ", " ".join(day[3].split())[:330])
# the report card: the same weeks worked out here, with the page's own stretch and stock-model score, the research code's facts and the research prices
G = json.load(open(os.path.join(L.HERE, "ground112_model.json"))); W = {k: round(v, 1) for k, v in json.load(open(os.path.join(L.HERE, "scale112.json")))["sizes"].items()}; from pandas import Series; g1, g2, g3 = [], [], []


def third(v, x): r = Series(v).rank().values; n = len(v); return x[r > 2 * n / 3].mean() - x[r <= n / 3].mean()


for row in Q.get("card", []):
    t = int(np.flatnonzero(d == str(row["d"]))[0]); a = {q[0]: q for q in row["P"]}; s = [k for k in S if a[k][1] is not None and a[k][2] is not None and np.isfinite(O[t + 41][col[k]] / O[t + 1][col[k]])]; j = [col[k] for k in s]; x = 100 * (O[t + 41][j] / O[t + 1][j] - 1); z = np.array([a[k][1] for k in s]); m = np.array([a[k][2] / 100 for k in s]); st = int(B["ms"][t] <= L.STORM)
    key = [f"{st}|{int(np.digitize(q, G['edges'], right=True))}|{min(2, int(u * 3 + 1e-9))}" for q, u in zip(z, m)]; v = np.array([G["patches"][k]["above"] if k in G["patches"] and G["patches"][k]["same"] else 0 for k in key]); g1.append(abs(x[v > 0].mean() - x[v < 0].mean() - row["map"]) if row["map"] is not None else 0); g2.append(abs(third(m, x) - row["model"]))
    if row["scale"] is not None:
        tot = np.zeros(len(s))
        for k, w in ([("model", 2.3)] if st else W.items()):
            f = m if k == "model" else B["F"][k][t][j].astype(float); r = Series(f).rank().values; ok = np.isfinite(f); p = (r - .5) / ok.sum(); u = np.unique(f[ok]); gap = p[f == u[-1]][0] - p[f == u[0]][0] if 1 < len(u) <= 3 else 2 / 3; tot += np.where(ok, w * (p - .5) / gap, 0)
        g3.append(abs(third(tot.round(9), x) - row["scale"]))
if g1: print(f"the report card: {len(g1)} weeks; largest gap for the colours {max(g1):.3f} points, for the stock model alone {max(g2):.3f}, for the scale {max(g3):.3f} ({len(g3)} weeks)"); print("   colours, page:", [round(r["map"], 1) for r in Q["card"] if r["map"] is not None][-12:], "| scale, page:", [round(r["scale"], 1) for r in Q["card"] if r["scale"] is not None][-12:])
print("ALL THE SAME" if not bad else f"{bad} differences")
