"""Round 144, step 2: formula A of round 136 and the swing that option prices charge, joined half and half.
python3 learn144.py practice                 2019 only (windows that end by 31 December 2019): is the program right, are the numbers sensible?
R131_OPEN=1 python3 learn144.py rehearse     the exam's code with invented option swings (formula A + noise): the new forecast must then NOT win
(exam144.py opens 2020-26)
first: chainiv144.py; r136's rows.npz (facts136.py)"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136")]
import second136 as S2, learn136 as N, judge136 as J, facts136 as F
HZ = N.HZ; OUT = os.path.join(F.P.TOP, "r144"); WEEK = 5; SHARE = .5; FEW = 10          # a quote may be up to a week old; half of each; at least ten evenings to learn the level


def charged(dates, cols, years):
    """ln of the swing of ONE day that option prices charge until h sessions ahead: evenings with quotes x shares x times. Between two end dates: straight line in total variance; outside: the swing of the nearest end date."""
    pos = {c.replace("-", "."): j for j, c in enumerate(cols)}; day, X, G = [], [], []
    for y in years:
        f = f"{OUT}/chain_{y}.pkl"
        if not os.path.exists(f): continue
        c = pd.read_pickle(f); c["j"] = c["sym"].astype(str).map(pos); c = c[c.j.notna() & c["at"].between(.05, 5)].copy(); c["j"] = c.j.astype(int); c["s"] = np.searchsorted(dates.values, c.day.values, side="right") - 1; c = c[c.s >= 0].sort_values(["s", "j", "days"]); ses = np.unique(c.s.values)
        A = np.full((len(ses), len(cols), len(F.TIMES)), np.nan, "float32"); g = np.full((len(ses), len(cols)), np.nan, "float32"); si, j, T, V = np.searchsorted(ses, c.s.values), c.j.values, c.days.values.astype(float), c["at"].values.astype(float) ** 2 * c.days.values / 365
        k = np.argsort(np.abs(T - 30), kind="stable")[::-1]; g[si[k], j[k]] = c.gap.values[k]                                              # the gap of the end date nearest 30 days (written last)
        for q, h in enumerate(F.TIMES):
            H = round(h * 7 / 5); lo, hi = T <= H, T >= H; a = np.full((2, len(ses), len(cols)), np.nan); b = np.full_like(a, np.nan)
            a[0][si[lo], j[lo]] = T[lo]; a[1][si[lo], j[lo]] = V[lo]; r = np.flatnonzero(hi)[::-1]; b[0][si[r], j[r]] = T[r]; b[1][si[r], j[r]] = V[r]        # last end date before, first one after
            both = np.isfinite(a[0]) & np.isfinite(b[0]); same = both & (b[0] <= a[0]); w = np.where(both & ~same, (H - a[0]) / np.where(both & ~same, b[0] - a[0], 1), 0.)
            tv = np.where(both, a[1] * (1 - w) + b[1] * w, np.where(np.isfinite(a[0]), a[1] * H / a[0], b[1] * H / b[0])); A[:, :, q] = .5 * np.log(np.maximum(tv, 1e-9) / H * 365 / 252)
        day.append(ses); X.append(A); G.append(g)
    return np.concatenate(day), np.concatenate(X), np.concatenate(G)


def formula(D, years):
    """the book of formula A alone (round 136), made once and kept in the work folder."""
    f = f"{OUT}/bookA_{F.P.TAG}_{years[0]}_{years[-1]}.pkl"
    if os.path.exists(f): B = S2.Book.__new__(S2.Book); B.__dict__ = dict(pickle.load(open(f, "rb")), D=D, H={}); assert len(B.sig[21]) == len(D.ti); return B
    B = S2.Book(D, years); pickle.dump({k: v for k, v in B.__dict__.items() if k not in ("D", "H")}, open(f, "wb")); return B


class Joined(S2.Book):
    """the book of formula A; where a share has option quotes not older than a week, its expected swing becomes half of each, moved by one number per time (how much buyers usually pay too much), taught every quarter on what was known."""
    def __init__(s, D, base, opt, share=SHARE, wrong=None, level="gap"):
        s.__dict__ = dict(base.__dict__); s.H = {}; s.sig = {h: base.sig[h].copy() for h in F.TIMES}; ses, X, G = opt; k = np.searchsorted(ses, D.ti, side="right") - 1; use = (k >= 0) & (D.ti - ses[np.maximum(k, 0)] <= WEEK); si = D.z["si"]; k = np.maximum(k, 0)
        s.A = {h: s.sig[h].copy() for h in F.TIMES}; s.x = {}; s.level = {}; per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; rq = per[D.ti]; s.has = np.zeros(len(D.ti), bool); s.gap = np.where(use, G[k, si], np.nan)
        for q, h in enumerate(F.TIMES):
            x = np.where(use, X[k, si, q], np.nan).astype("float64")
            if wrong is not None: x = wrong(s.A[h], x)
            s.x[h] = x; ok = np.isfinite(x) & np.isfinite(s.A[h]); s.has |= ok; mix = np.where(ok, (1 - share) * s.A[h] + share * x, np.nan); y = D.z[f"y{h}"].astype("float64") if f"y{h}" in D.z else None; s.level[h] = {}
            for Q in np.unique(np.asarray(rq[ok])):
                g = np.flatnonzero(ok & np.asarray(rq == Q)); tr = ok & (D.ti <= first[Q] - N.GAP) & np.isfinite(y)
                if len(np.unique(D.ti[tr])) < FEW: continue                                                                      # too early: formula A stays
                if level == "taught": b = N.line(np.column_stack([s.A[h], x, np.ones(len(x))])[tr], y[tr]); s.level[h][str(Q)] = [round(float(v), 3) for v in b]; s.sig[h][g] = b[0] * s.A[h][g] + b[1] * x[g] + b[2]; continue        # for the stress table only
                c = float(np.mean((y - mix)[tr])) if level == "came" else -share * float(np.mean((x - s.A[h])[tr])); s.level[h][str(Q)] = c; s.sig[h][g] = mix[g] + c
        s.new = np.isfinite(s.x[21]) & (s.sig[21] != s.A[21])


def swing_error(B, g):
    """how far the forecast of the size was from the size that came (root of the mean square, in logarithms), formula A and joined, and how many evenings."""
    O = {}
    for h in HZ:
        y = B.D.z[f"y{h}"].astype("float64"); k = g & np.isfinite(y) & np.isfinite(B.sig[h]) & np.isfinite(B.x[h]); a, b, c = ((y - s)[k] for s in (B.A[h], B.sig[h], B.x[h])); O[h] = [round(float(np.sqrt(np.mean(v ** 2))), 4) for v in (a, b, c - c.mean())] + [int(k.sum())]
    return O


def practice():
    t0 = time.time(); D = N.Data(); assert D.dates[-1] <= pd.Timestamp("2019-12-31"); cols = [str(c) for c in D.z["cols"]]; opt = charged(D.dates, cols, [2019]); print(f"option swings: {len(opt[0])} evenings, {np.isfinite(opt[1][:, :, 4]).sum(1).mean():.0f} shares an evening | {time.time()-t0:.0f} s", flush=True)
    global FEW; FEW = 5; base = formula(D, range(2007, 2020)); print(f"formula A ready | {time.time()-t0:.0f} s", flush=True)
    for level in ("came", "gap", "taught"):
        B = Joined(D, base, opt, level=level); g = B.new & D.busy; print(f"\nlevel from {dict(came='what came', gap='the usual gap to formula A', taught='weights taught on what came')[level]}: cases {B.new.sum()}, on the busy list {g.sum()}; level by quarter, 5 | 21 sessions: " + ", ".join(f"{q} {B.level[5].get(q, np.nan)} | {v}" for q, v in B.level[21].items())); print("   error of the size (A | joined | option price alone, its level taken out | cases):", swing_error(B, g))
        rows = np.flatnonzero(g & (D.year == 2019)); C, Q, Y = S2.promises(B, rows, HZ, F.XS, 99, "busy"); A = S2.Book.__new__(S2.Book); A.__dict__ = dict(B.__dict__); A.sig = B.A; A.H = {}; _, QA, _ = S2.promises(A, rows, HZ, F.XS, 99, "busy")
        print("   log-loss, joined - A in % of A's (below 0 is better):", round(100 * (float(np.nanmean(J.loss(Q, Y))) / float(np.nanmean(J.loss(QA, Y))) - 1), 2), f"| {time.time()-t0:.0f} s", flush=True)


if __name__ == "__main__": dict(practice=practice)[sys.argv[1]]()
