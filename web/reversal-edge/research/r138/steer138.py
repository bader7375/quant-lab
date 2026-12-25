"""Round 138, strategy B: own the market, let the forecast of its swing decide how much. Plan: PREREG.md. Engine, forecast and bills: fear138.py.
python3 steer138.py design   -> B1-B5 on the S&P 500 in 1960-89, 1990-2012, 2013-19, each against a constant share of the same average size -> steer138.json"""
import sys; from fear138 import *
VB = ("B1", "B2", "B3", "B4", "B5", "B6"); ORDER = ("B2", "B4", "B3", "B5", "B6")
P_B = {"1960-89": ("1960-01-01", "1989-12-31"), "1990-2012": ("1990-01-01", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31")}


def share(c, f, v, fear=None):
    """the wanted share of the market on every evening: c = closes, f = forecast (both a series by evening); fear = the market's fear index (B6 only)."""
    if v == "B6": p = fear / f; mid = p.dropna().expanding(min_periods=250).median().shift(1).reindex(p.index); return ((p / mid) ** 2).clip(upper=2).fillna(0)
    past = f.dropna().expanding(min_periods=250); m, p80 = past.median().shift(1), past.quantile(.8).shift(1); s20 = 100 * np.sqrt(252 * (np.log(c).diff() ** 2).rolling(20).mean()); m20 = s20.dropna().expanding(min_periods=250).median().shift(1)
    return {"B1": (m20 / s20).clip(upper=1), "B2": (m / f).clip(upper=1), "B3": ((m / f) ** 2).clip(upper=1), "B4": (p80 / f).clip(upper=1), "B5": (1.5 * m / f).clip(upper=2)}[v].fillna(0)


def run(k, gain, cash, cost=.004, idle=True, step=.1, late=1, hold=None):
    """close to close; k decided on evening t, done at the close of t + late. Moves only when the wanted share is `step` or more away from the held one. A share above 1 is money in the fund that moves twice as much (its cost: bills + 0.95% a year on the part above 1).
    hold = a constant share instead (set right when it is `step` away)."""
    w = k.fillna(0).values if hold is None else np.full(len(gain), float(hold)); g = gain.fillna(0).values; i = cash.fillna(0).values if idle else np.zeros(len(g)); n = len(g); R = np.zeros(n); H_ = np.zeros(n); x = 0.; turn = 0.
    for t in range(n):
        R[t] = x * g[t] + (1 - x) * (i[t] if x <= 1 else cash.values[t] + (.0095 + .0025) / 252); x = x * (1 + g[t]) / (1 + R[t]); q = w[t - late] if t >= late else (w[0] if hold is not None else 0.)
        if abs(q - x) >= step - 1e-12 or (t == 0 and hold is not None): R[t] = (1 + R[t]) * (1 - abs(q - x) * cost / 2) - 1; turn += abs(q - x); x = q
        H_[t] = x
    return pd.Series(R, gain.index), pd.Series(H_, gain.index), turn


def against(k, gain, cash, a, b, **o):
    """the steered share and a constant share of the same average size, in one window."""
    g, i, q = gain[a:b], cash[a:b], k[a:b]; R, held, turn = run(q, g, i, **o); mean = float(held.iloc[2:].mean()); C, _, _ = run(None, g, i, hold=mean, **o); s, c = judge(R, i, a, b), judge(C, i, a, b)
    return dict(steered=s, constant=c, share=round(100 * mean), turn=round(turn / (len(g) / 252), 1), more=round(s["growth"] - c["growth"], 2), less=round(c["fall"] - s["fall"], 1), gain=round(s["ratio"] - c["ratio"], 3))


def market(c, tr=None):
    """daily gain of a holding of the S&P 500: with payouts from 1988 on (total return index), before that the price alone."""
    g = c.pct_change()
    if tr is not None: t = tr.reindex(c.index).pct_change(); g = t.where(t.notna(), g)
    return g.fillna(0)


if __name__ == "__main__":
    D = dials(); gain = market(D.sp, rd("_SP500TR").c); idx = D["1960":].index; cash = bills(D.index); O = {}
    for v in VB:
        k = share(D.sp, D.f, v, D.vix); W = P_B if v != "B6" else {"1990-2012": ("1991-01-14", "2012-12-31"), "2013-19": P_B["2013-19"]}; O[v] = {n: against(k, gain, cash, a, b) for n, (a, b) in W.items()}; O[v]["score"] = round(min(O[v][n]["gain"] for n in W), 3)
        print(v, "| " + " | ".join(f"{n}: {O[v][n]['steered']['growth']:+.1f} / {O[v][n]['steered']['fall']} vs constant {O[v][n]['share']}%: {O[v][n]['constant']['growth']:+.1f} / {O[v][n]['constant']['fall']}, more {O[v][n]['more']:+.2f}, less fall {O[v][n]['less']:+.1f}, per point {O[v][n]['gain']:+.3f}, moved {O[v][n]['turn']}x" for n in W), "| score", O[v]["score"])
    for n, (a, b) in P_B.items(): s = judge(gain[a:b], cash[a:b], a, b); print("S&P 500", n, s["growth"], "/", s["fall"], "above bills", s["above"])
    print("\nsince the curve is known (17 July 2006):"); W = {"2006-12": ("2006-07-17", "2012-12-31"), "2013-19": P_B["2013-19"]}; two = {}
    for v in ("B2", "B4", "B7"):
        k = share(D.sp, D.f, "B2" if v == "B7" else v); k = k.where(two_lines(D.time.values, None, D.index, .95, 1.) == 0, 1.) if v == "B7" else k; two[v] = {n: against(k, gain, cash, a, b) for n, (a, b) in W.items()}; two[v]["score"] = round(min(two[v][n]["gain"] for n in W), 3)
        print(v, "| " + " | ".join(f"{n}: {two[v][n]['steered']['growth']:+.1f} / {two[v][n]['steered']['fall']} vs constant {two[v][n]['share']}%: {two[v][n]['constant']['growth']:+.1f} / {two[v][n]['constant']['fall']}, more {two[v][n]['more']:+.2f}, less fall {two[v][n]['less']:+.1f}, per point {two[v][n]['gain']:+.3f}, moved {two[v][n]['turn']}x" for n in W), "| score", two[v]["score"])
    O["since2006"] = two
    best = max(O[v]["score"] for v in ORDER); O["pick"] = next(v for v in ORDER if O[v]["score"] >= (best - .1 * abs(best))); print("chosen among B2-B6:", O["pick"]); O["final"] = "B7" if two["B7"]["score"] > two[O["pick"]]["score"] else O["pick"]; print("final:", O["final"]); json.dump(O, open(f"{HERE}/steer138.json", "w"), indent=1)
