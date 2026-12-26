"""Round 148: the mark "Hot: wait one session" (a warning, not a rule). Plan: PREREG.md.
Hot tonight: a liquid share closed 3% or more above its last close (it traded in both sessions) on at least 4 times the middle volume of its 20 sessions before. Left out if it opens next day at its upper limit (nobody could buy it).
Measure: from the next open to the open one session later. One number an evening: the average of its hot shares, raw, and less the average share over the same hours. t with a memory of one session.
python3 hot148.py practice                 2004-19, nothing later is loaded -> practice148.json
python3 hot148.py rehearse                 the exam's lines on 2013-19, and the same number of shares drawn by chance
R147_OPEN=1 R148_OPEN=1 python3 hot148.py exam     2020-26 once -> exam148.json (the first switch lets the price table of round 147 read later years)"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r147", "../tadawul")]
from back147 import P, ERA, WORK
from exam147 import blocks
WIN = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}


def ready(kind, last=None):
    p = P(kind, last)
    if kind == "old": import library as LB; D = LB.panel(start="2001-01-01", end="2012-12-31"); V, idx, cols = D["V"] if "V" in D else D["VAL"] / D["C"], D["C"].index, D["C"].columns
    else: S = pickle.load(open(f"{WORK}/r100_snapshot.pkl", "rb")); V, idx, cols = S["V"], S["PC"].index, S["PC"].columns
    v = V.reindex(index=idx, columns=cols).iloc[:len(p.dates)].astype(float).where(np.isfinite(p.C)); p.jump = (v / v.rolling(20, min_periods=12).median().shift(1)).values
    lim = np.where((p.dates >= "2006-02-25") & (p.dates <= "2006-03-31"), .05, .10)[:, None]; pc = np.vstack([np.full((1, p.C.shape[1]), np.nan), p.C[:-1]]); pf = np.vstack([np.full((1, p.C.shape[1]), np.nan), p.F[:-1]]); hole = blocks(p.dates)[2]; r = p.C / pc - 1; r[hole] = np.nan; r[np.abs(r) > .2875] = np.nan; p.r1 = r; p.limit = r >= lim - .006; p.gapup = np.where(hole[:, None], np.nan, p.O / pc - 1)
    ok = np.isfinite(p.O) & (p.O < pf * (1 + .94 * lim)); s = np.where(np.isfinite(p.O) & (p.O > pf * (1 - .94 * lim)), p.O, np.nan); sell = pd.DataFrame(s).bfill(limit=10).values; sell = np.where(np.isfinite(sell), sell, p.F); buy = np.where(ok, p.O, np.nan); T, N = p.C.shape; p.go = {}; p.avg = {}
    for h in (1, 5): x = np.full((T, N), np.nan); x[:T - 1 - h] = sell[1 + h:] / buy[1:T - h] - 1; p.go[h] = x; p.avg[h] = np.nanmean(np.where(p.el, x, np.nan), 1)
    bad = (p.O == p.C) & (p.H > p.L); nx = np.zeros_like(bad); nx[:-1] |= bad[1:]; nx[:-2] |= bad[2:]; p.copied = nx; return p


def hot(p, up=.03, times=4.): return np.nan_to_num(p.r1 >= up - 1e-9, nan=False).astype(bool) & (np.nan_to_num(p.jump) >= times)


def nw1(x, on):
    """mean and t of the evenings `on`, allowing for a link between one session and the next."""
    n = int(on.sum()); m = x[on].mean(); e = np.where(on, np.where(on, x, 0) - m, 0.); s = (e * e).sum() + (e[1:] * e[:-1]).sum(); return float(m), float(m / np.sqrt(max(s, 1e-12) * n / (n - 1) / n ** 2)), n


def measure(p, mask, a, b, h=1):
    """raw and less the average share, in %, with t; evenings and cases a year."""
    x = p.go[h]; m = mask & p.el & np.isfinite(x); n = m.sum(1); v = np.where(n > 0, np.where(m, x, 0).sum(1) / np.maximum(n, 1), np.nan); on = (n > 0) & np.isfinite(p.avg[h]) & (p.dates >= a) & (p.dates <= b); yrs = ((p.dates >= a) & (p.dates <= b)).sum() / 250
    if on.sum() < 20: return None
    r, t, k = nw1(np.where(on, v, 0), on); e, te, _ = nw1(np.where(on, v - p.avg[h], 0), on); return dict(raw=round(100 * r, 2), t=round(t, 1), less=round(100 * e, 2), t_less=round(te, 1), evenings=k, a_year=round(k / yrs), cases=int(n[on].sum()))


def judge(p, win, tag, quiet=False, mask=None):
    H = hot(p) if mask is None else mask; big, late = list(win); O = {k: measure(p, H, *w) for k, w in win.items()}; O["clean opens"] = {k: measure(p, H & ~p.copied, *w) for k, w in win.items()}; y0, y1 = int(win[big][0][:4]), min(int(win[big][1][:4]), p.dates[-1].year); O["years"] = {y: (measure(p, H, f"{y}-01-01", f"{y}-12-31") or {}).get("less") for y in range(y0, y1 + 1)}; good = sum(v is not None and v < 0 for v in O["years"].values()); need = int(np.ceil(5 / 7 * len(O["years"]))); L = {}
    one = lambda q: q[big]["less"] <= -.15 and q[big]["t_less"] <= -2.5 and q[late]["less"] < 0
    L["1 less the average share: -0.15% or lower with t of -2.5 or beyond, and below 0 in the late window"] = one(O); L["2 raw: below 0 in both windows, t of -1.5 or beyond"] = O[big]["raw"] < 0 and O[late]["raw"] < 0 and O[big]["t"] <= -1.5; L[f"3 below the average share in {need} of {len(O['years'])} years"] = good >= need; L["4 line 1 also without opens that equal the same day's close"] = one(O["clean opens"]); O["lines"] = {k: bool(v) for k, v in L.items()}; O["pass"] = all(L.values())
    if not quiet: print(f"\n== {tag}"); [print(f"  {k}: {O[k]}\n     clean opens: {O['clean opens'][k]}") for k in win]; print("  years (less the average share):", O["years"]); [print(f"  {'HOLDS' if v else 'FAILS'} {k}") for k, v in O["lines"].items()]; print("  PASS" if O["pass"] else "  FAIL", flush=True)
    return O


def others(p, win):
    O = {}
    for nm, m, h in [("rise 2%", hot(p, .02), 1), ("rise 5%", hot(p, .05), 1), ("3 times the volume", hot(p, .03, 3), 1), ("6 times the volume", hot(p, .03, 6), 1), ("closed at its upper limit", np.nan_to_num(p.limit).astype(bool), 1), ("opened 2% or more higher", np.nan_to_num(p.gapup, nan=-1) >= .02, 1), ("the mark, held five sessions", hot(p), 5), ("up 3% without heavy trading (under 2 times)", np.nan_to_num(p.r1 >= .03).astype(bool) & (np.nan_to_num(p.jump, nan=9) < 2), 1)]: O[nm] = {k: measure(p, m, *w, h=h) for k, w in win.items()}; print(f"  {nm:44s} " + " | ".join(f"{k}: raw {v['raw']:+.2f} (t {v['t']:+.1f}), less the average {v['less']:+.2f} (t {v['t_less']:+.1f}), {v['a_year']} evenings a year" for k, v in O[nm].items() if v), flush=True)
    return O


def practice():
    T = {k: ready(k) for k in ("old", "live")}; O = {er: measure(T[k], hot(T[k]), a, b) for er, (k, a, b) in ERA.items()}; [print(k, v) for k, v in O.items()]; json.dump(O, open(os.path.join(HERE, "practice148.json"), "w"), indent=1)


def rehearse():
    p = ready("live"); win = {"2013-19": ("2013-08-13", "2019-12-31"), "2017-19": ("2017-01-01", "2019-12-31")}; judge(p, win, "the mark, practice years"); others(p, win); rng = np.random.default_rng(148); H = hot(p) & p.el; n = 0
    for _ in range(20):
        z = np.zeros_like(H)
        for t in np.flatnonzero(H.any(1)): e = np.flatnonzero(p.el[t]); z[t, rng.choice(e, min(int(H[t].sum()), len(e)), replace=False)] = True
        n += judge(p, win, "", quiet=True, mask=z)["pass"]
    print(f"shares drawn by chance on the same evenings: {n} of 20 passed")


def exam():
    assert os.environ.get("R148_OPEN") == "1", "opens only after the plan is pushed"; p = ready("live"); O = judge(p, WIN, "the mark, 2020-26"); print("\nreported, not judged"); O["others"] = others(p, WIN); json.dump(O, open(os.path.join(HERE, "exam148.json"), "w"), indent=1, default=str)


if __name__ == "__main__": dict(practice=practice, rehearse=rehearse, exam=exam)[sys.argv[1]]()
