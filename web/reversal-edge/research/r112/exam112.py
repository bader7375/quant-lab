"""Round 112, THE EXAM (PREREG.md, section 5). Everything it uses was frozen and pushed before 2020-26 was opened; it is run once.
R112_OPEN=1 python3 exam112.py            facts must be built first: R112_OPEN=1 python3 lib112.py build sa | us"""
import os, sys, json, numpy as np, pandas as pd, lib112 as L, design112 as D, ground112 as G
assert L.OPEN, "needs R112_OPEN=1"
P = [("20-26", "2020-01-01", "2026-12-31"), ("23-26", "2023-01-01", "2026-12-31"), ("20-22", "2020-01-01", "2022-12-31")]
J = json.load(open(D.OUT)); W, ST, BUILD = J["weights"], J["storm"], J["build"]; O = {}


def run(mk, score, a, b, late=0, weather=None, only=None, h=40):
    B = L.load(mk) if mk not in D.M else D.M[mk]; D.M.setdefault(mk, B); X = L.result(B, h, late); q = L.judge(score, X, B["el"], L.weeks(B, a, b, h, weather, late), only); q = q[np.isfinite(q[:, 1])]
    return dict(link=100 * q[:, 1].mean(), spread=100 * q[:, 2].mean(), t=L.nw(q[:, 1]), tspread=L.nw(q[:, 2]), heavy=100 * q[:, 3].mean(), light=100 * q[:, 4].mean(), weeks=len(q)) if len(q) >= 5 else None


f = lambda r: "        -          " if r is None else f"{r['link']:+5.1f} {r['spread']:+6.2f} (t {r['t']:+4.1f})"
if __name__ == "__main__":
    print(f"frozen: build {BUILD}, weights {W}, in storms {ST}"); H = {}
    for mk in ("sa", "us"):
        B = L.load(mk); D.M[mk] = B; H[mk] = {b: D.height(B, b, W, ST) for b in ("B0", "B1", "B2")}; fell = np.nan_to_num(B["S"], nan=9.) <= -1; print(f"\n== {mk}: the height of the map. Rank link x 100, heavy third minus light third over 40 sessions in points (t of the link)")
        for nm, kw in (("all stocks", {}), ("stocks that fell (stretch -1 or lower)", dict(only=fell)), ("a day late", dict(late=1)), ("20 sessions", dict(h=20)), ("not storm", dict(weather="not storm")), ("storm", dict(weather="storm"))):
            for b in ("B0", "B1", "B2"):
                r = {n: run(mk, H[mk][b], x, y, **kw) for n, x, y in P}; O[f"{mk}|{nm}|{b}"] = r; print(f"  {nm:40s}{b}{' <- the weight' if b == BUILD else '             '}  " + "   ".join(f"{n} {f(v)}" for n, v in r.items()))
        print(f"  one at a time, not storm | storm (information)")
        for k in L.FACTS:
            if k not in B["F"]: continue
            s = np.where(np.isfinite(B["F"][k]), B["P"][k], np.nan); r = {n: run(mk, s, x, y, weather="not storm") for n, x, y in P[:2]}; z = {n: run(mk, s, x, y, weather="storm") for n, x, y in P[:2]}; O[f"{mk}|{k}"] = dict(calm=r, storm=z); print(f"    {k:12s} weight {W.get(k, '-')} | " + "   ".join(f"{n} {f(v)}" for n, v in r.items()) + " | " + "   ".join(f"{n} {f(v)}" for n, v in z.items()))
    S = lambda mk, nm, n, b=BUILD: O[f"{mk}|{nm}|{b}"][n]; ok = {
        "1 Saudi: heavy beats light in 2020-26 and 2023-26, t 1.65 or more in 2020-26": S("sa", "all stocks", "20-26")["spread"] > 0 and S("sa", "all stocks", "23-26")["spread"] > 0 and S("sa", "all stocks", "20-26")["t"] >= 1.65,
        "2 Saudi: its link is above the stock model's own in both": all(S("sa", "all stocks", n)["link"] > S("sa", "all stocks", n, "B0")["link"] for n in ("20-26", "23-26")),
        "3 Saudi, stocks that fell: heavy beats light in both": all(S("sa", "stocks that fell (stretch -1 or lower)", n)["spread"] > 0 for n in ("20-26", "23-26")),
        "4 US: heavy beats light in both": all(S("us", "all stocks", n)["spread"] > 0 for n in ("20-26", "23-26")),
        "5 a day late changes no sign": all(np.sign(S(m, "a day late", n)["spread"]) == np.sign(S(m, "all stocks", n)["spread"]) for m in ("sa", "us") for n in ("20-26", "23-26"))}
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in ok.items()]; print("  =>", "THE WEIGHT PASSED" if all(ok.values()) else "THE WEIGHT DID NOT PASS"); print(); g = G.compare(P[:2])
    json.dump(dict(frozen=dict(build=BUILD, weights=W, storm=ST), lines={k: bool(v) for k, v in ok.items()}, passed=bool(all(ok.values())), tables=O, ground=g), open(os.path.join(L.HERE, "exam112.json"), "w"), indent=1, default=float)
