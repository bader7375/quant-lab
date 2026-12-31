"""Round 151, part B: what the volume lines and the footprints say about a share at one close, as numbers a machine can rank. Everything uses sessions up to t only.
volume facts (need the money traded):
  d_m d_q d_y d_c d_l d_h d_b d_k   distance of the close to the eight volume lines, in standard deviations
  late20 late60 late250             volume line over plain average of the same days: above 0 = most shares changed hands at the high prices of the window (late, trapped buyers)
  slope_q                           rise of the 60-session line over 20 sessions, in usual daily ranges
  tight                             width of the 20-session band against the usual daily range (small = a squeeze)
  flow20 flow60                     money of up days minus money of down days, as part of all money
  clv20                             where the close sat in the day's range, weighted by money
  busy5 busy20                      money of the last 5 (20) sessions against the last 250
  effort20                          price moved per riyal, last 20 against last 250 sessions (small = much effort, little result)
  bigday                            result of the biggest-money day of the last 60 sessions, in usual daily ranges
  shake60 trap60                    how often in 60 sessions the price broke the low (high) of the 20 sessions before and closed back inside, weighted by money
plain facts (price only): r1 r5 r20 r60 r250 vol20 vol60 night60 (night moves minus day moves) wick20 (lower minus upper shadow) rng (place in the one-year range) and the plain-average twins of the eight lines (p_m ... p_k)"""
import numpy as np, pandas as pd, lines151 as L
VOL = "d_m d_q d_y d_c d_l d_h d_b d_k late20 late60 late250 slope_q tight flow20 flow60 clv20 busy5 busy20 effort20 bigday shake60 trap60".split()
PLAIN = "r1 r5 r20 r60 r250 vol20 vol60 night60 wick20 rng".split(); TWIN = ["p_" + k for k in L.LINES]


def roll(X, n, how="sum", least=None):
    r = pd.DataFrame(X).rolling(n, min_periods=least or int(.6 * n)); return getattr(r, how)().values


def back(X, n): return np.vstack([np.full((n, X.shape[1]), np.nan), X[:-n]])


def facts(W, plain_lines=None):
    """W: World of family151 (volume lines inside). plain_lines: the same lines with every day counting the same"""
    C, F, V, A = W.C, W.F, np.where(W.V > 0, W.V, np.nan), W.A; O = np.where(np.isfinite(W.O), W.O, C); H = np.fmax(np.where(np.isfinite(W.H), W.H, C), np.fmax(O, C)); Lo = np.fmin(np.where(np.isfinite(W.L), W.L, C), np.fmin(O, C)); X = {}
    with np.errstate(all="ignore"):
        lr = np.where(np.isfinite(C), np.log(F / back(F, 1)), np.nan); lr = np.where(np.abs(lr) <= .25, lr, np.nan); at = A / F
        for k in L.LINES: X["d_" + k] = W.D[k, "s"]
        for k, n in (("20", 20), ("60", 60), ("250", 250)): X["late" + k] = W.R[{"20": "m", "60": "q", "250": "y"}[k]][0] / L.rmean(W.P, n, int(.8 * n)) - 1
        q = W.R["q"][0]; X["slope_q"] = (q - back(q, 20)) / A; X["tight"] = np.log(W.R["m"][1] / A); s20, s60 = roll(V, 20), roll(V, 60); X["flow20"], X["flow60"] = roll(V * np.sign(lr), 20) / s20, roll(V * np.sign(lr), 60) / s60
        clv = np.where(H > Lo, (2 * C - H - Lo) / np.where(H > Lo, H - Lo, 1), 0.); X["clv20"] = roll(clv * V, 20) / s20; m250 = roll(V, 250, "mean", 120); X["busy5"], X["busy20"] = np.log(roll(V, 5, "mean", 3) / m250), np.log(s20 / 20 / m250)
        il = np.abs(lr) / V; X["effort20"] = np.log(roll(il, 20, "mean") / roll(il, 250, "mean", 120)); j = L.extreme(V, 60, low=False); X["bigday"] = np.take_along_axis(np.where(np.isfinite(lr), lr, 0) / at, j, 0)
        lo20, hi20 = back(roll(Lo, 20, "min"), 1), back(roll(H, 20, "max"), 1); w = V / roll(V, 60, "mean"); X["shake60"] = roll(np.where((Lo < lo20) & (C > lo20), w, 0.), 60); X["trap60"] = roll(np.where((H > hi20) & (C < hi20), w, 0.), 60)
        for n in (1, 5, 20, 60, 250): X[f"r{n}"] = np.log(F / back(F, n))
        X["vol20"], X["vol60"] = roll(lr, 20, "std"), roll(lr, 60, "std"); night, day = np.log(O / back(F, 1)), np.log(C / O); night = np.where(np.abs(night) <= .25, night, np.nan); X["night60"] = roll(night, 60) - roll(day, 60); X["wick20"] = roll(((np.fmin(O, C) - Lo) - (H - np.fmax(O, C))) / A, 20, "mean")
        hi, lo = roll(H, 250, "max", 120), roll(Lo, 250, "min", 120); X["rng"] = (C - lo) / (hi - lo)
        if plain_lines is not None:
            for k, (c, sd) in plain_lines.items(): X["p_" + k] = (C - c) / sd
    return {k: np.where(np.isfinite(v), v, np.nan).astype("float32") for k, v in X.items()}


def ranks(X, el, t):
    """every fact as a place between -0.5 and +0.5 among the easily traded shares of one evening; unknown = 0 (the middle)"""
    e = np.flatnonzero(el[t]); n = len(e); M = np.zeros((n, len(X)), "float32")
    for i, v in enumerate(X.values()):
        x = v[t][e]; g = np.isfinite(x); k = g.sum()
        if k >= 10: M[g, i] = (pd.Series(x[g]).rank().values - .5) / k - .5
    return e, M
