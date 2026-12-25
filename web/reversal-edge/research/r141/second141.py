"""Round 141 checked with separate, plain code (US, 1980-2019): the sizes of S1 from the closes alone, and the account value rebuilt trade by trade from the trade list.
python3 second141.py"""
import os, sys, math, statistics as st; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import size141 as Z, numpy as np
from concurrent.futures import ProcessPoolExecutor


def swing(c, i, n):
    """root of the average squared move of the last n sessions up to session i, moves cut at 40%; None if too few."""
    q = []
    for t in range(i - n + 1, i + 1):
        if t < 1 or not math.isfinite(c[t]): continue
        k = t - 1
        while k >= max(t - 6, 0) and not math.isfinite(c[k]): k -= 1            # a gap of up to five sessions is bridged
        if k < max(t - 6, 0): continue
        q.append(max(-.4, min(.4, math.log(c[t] / c[k]))) ** 2)
    return math.sqrt(sum(q) / len(q)) if len(q) >= int(.7 * n) else None


def fair(c, i): v = [swing(c, i, n) for n in (21, 63, 250)]; return None if None in v else math.exp(sum(math.log(max(x, math.sqrt(1e-7))) for x in v) / 3)


def main():
    import world111 as W1
    W, _ = W1.long("all"); C, el = W["C"], W["el"]; f, med, use = Z.swings(W); rng = np.random.default_rng(5); days = np.flatnonzero((W.dates >= "1981-01-01") & (W.dates <= "2019-12-31")); worst = 0.; n = 0
    for i in rng.choice(days, 40, replace=False):
        J = np.flatnonzero(el[i]); v = {j: fair(C[:, j].astype(float), i) for j in J}; k = [x for x in v.values() if x]
        for j in J[:25]:
            if v[j]: worst = max(worst, abs(v[j] / f[i, j] - 1)); n += 1
        worst = max(worst, abs(st.median(k) / med[i] - 1))
    print(f"forecasts: {n} shares on 40 evenings, largest difference {100 * worst:.3f}%")
    for v in ("S0", "S1"):
        eq, inv, tr = Z.run(W, "1980-01-01", "2019-12-31", v); x, y = Z.scale(W, v); t = tr[["i", "j", "k", "w", "net"]]; b = np.where(t.k.values == 0, .05 * x[t.i, t.j], .025 * y[t.i, t.j]); print(v, len(t), "trades; planned size against the size in the account, largest difference in points:", round(100 * float(np.max(np.abs(np.minimum(b, 1) - t.w))), 3), "| sum of size x result:", round(100 * float((t.w * t.net).sum()), 1), "| growth of the logs:", round(100 * float(np.log(eq.dropna().iloc[-1] / eq.dropna().iloc[0])), 1))


if __name__ == "__main__": main()
