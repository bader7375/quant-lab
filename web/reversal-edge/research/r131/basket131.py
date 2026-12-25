"""Round 131: what a basket of favourites would have made, day by day. The n highest marks of a list, bought at the next open, looked at again after `hold` sessions; the money is split over four starting weeks, so no single day decides.
Beside it: every share of the same list in equal parts, same days, without costs (the yardstick is not charged)."""
import numpy as np, pandas as pd


def prices(M):
    c = np.asarray(M["c"], "float64"); C = pd.DataFrame(c).ffill(limit=60).values; o = np.asarray(M["o"], "float64"); O = np.where(np.isfinite(o), o, C); return O, C


def run(O, C, ti, si, rk, mark, top=200, n=20, hold=40, cost=.004, late=0, first=0, last=None, starts=4, keep=None, want=False):
    """growth of 1 for the basket and for the list. mark: one number a row; rows (ti, si, rk) as in facts.npz. keep: a held share stays while its place is above this (0-1), None = always the n highest."""
    T = len(C) if last is None else last; wk = np.unique(ti); wk = wk[(wk >= first) & (wk + 1 + late < T)]; g = (rk <= top) & np.isfinite(mark); order = np.argsort(ti[g], kind="stable"); t_, s_, m_ = ti[g][order], si[g][order], mark[g][order]; lo = np.searchsorted(t_, wk); hi = np.searchsorted(t_, wk, side="right"); step = hold // 5; B = np.zeros((starts, T)); A = np.zeros((starts, T)); turn = []; picks = []
    for k in range(starts):
        eq = ea = 1.; held = {}; off = k * step // starts; ev = [e for e in range(off, len(wk), step)]; pos = first
        for a, e in enumerate(ev):
            S = s_[lo[e]:hi[e]]; q = m_[lo[e]:hi[e]]
            if len(S) < 2 * n: continue
            o = np.argsort(-q, kind="stable"); L = list(S[o][:n])
            if keep is not None: r = {s: 1 - i / len(o) for i, s in enumerate(S[o])}; stay = [s for s in held if r.get(s, 0) >= keep]; L = (stay + [s for s in L if s not in stay])[:n]
            b = wk[e] + 1 + late; z = min(T - 1, (wk[ev[a + 1]] + 1 + late) if a + 1 < len(ev) else T - 1); B[k, pos:b] = eq; A[k, pos:b] = ea
            new = [s for s in L if s not in held]; out = [s for s in held if s not in L]; fee = (len(new) + len(out)) / n * cost / 2; turn.append(len(new) / n); picks.append((wk[e], L))
            eq *= 1 - fee; pb = O[b, L]; pa = O[b, S]; path = np.nanmean(C[b:z, L] / pb, 1); pal = np.nanmean(C[b:z, S] / pa, 1); B[k, b:z] = eq * path; A[k, b:z] = ea * pal; eq *= np.nanmean(O[z, L] / pb); ea *= np.nanmean(O[z, S] / pa); held = dict.fromkeys(L); pos = z
        B[k, pos:] = eq; A[k, pos:] = ea
    r = (B.mean(0), A.mean(0), float(np.mean(turn)) if turn else np.nan); return r + (picks,) if want else r


def yearly(eq, dates, a, b):
    """growth a year and worst fall inside a window, in percent."""
    g = (dates >= a) & (dates <= b) & (eq > 0); x = eq[g]; y = (dates[g][-1] - dates[g][0]).days / 365.25; return 100 * ((x[-1] / x[0]) ** (1 / y) - 1), 100 * (1 - (x / np.maximum.accumulate(x)).min())
