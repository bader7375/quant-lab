"""Round 136, step 3: the choice between the versions and the gate, on 2013-2019 only.
python3 judge136.py [L LR A AM M AV SH]        -> judge136.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import learn136 as N
ROOT = N.ROOT; CELLS = N.CELLS; GROUPS = [(.5, .7), (.7, .8), (.8, .9), (.9, .95), (.95, .98), (.98, 1.0001)]; DOWN = np.array([c[2] == "d" for c in CELLS])


def loss(p, y): return np.where(np.isfinite(y) & np.isfinite(p), -(y * np.log(p) + (1 - y) * np.log(1 - p)), np.nan)


def nw(x, lag=9):
    x = np.asarray(x, "float64"); x = x[np.isfinite(x)]; n = len(x); e = x - x.mean(); v = e @ e / n
    for k in range(1, lag + 1): v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return float(x.mean() / np.sqrt(max(v, 1e-18) / n))


def scores(D, g, P, Y, Z):
    """mean over the questions of log-loss / log-loss of the long-term average: all, floors, ceilings."""
    a, b = np.nanmean(loss(P[g], Y[g]), 0), np.nanmean(loss(Z[g], Y[g]), 0); q = a / b; return float(q.mean()), float(q[DOWN].mean()), float(q[~DOWN].mean())


def better(D, g, P, Q, Y, Z, side=None):
    """evening by evening: how much smaller the loss of P is than that of Q (each question divided by the loss of the average). -> mean, t"""
    c = np.ones(len(CELLS), bool) if side is None else (DOWN if side == "d" else ~DOWN); b = np.nanmean(loss(Z[g], Y[g]), 0)[c]; d = np.nanmean((loss(Q[g][:, c], Y[g][:, c]) - loss(P[g][:, c], Y[g][:, c])) / b, 1); e = pd.Series(d).groupby(D.ti[g]).mean().values; return float(np.nanmean(e)), nw(e)


def honest(P, Y, g, c=None, groups=GROUPS):
    """promised chance to hold against what came true, by groups of promises; c = which questions."""
    p, y = 1 - P[g], 1 - Y[g]
    if c is not None: p, y = p[:, c], y[:, c]
    p, y = p.ravel(), y.ravel(); k = np.isfinite(p) & np.isfinite(y); p, y = p[k], y[k]; O = []
    for a, b in groups:
        q = (p >= a) & (p < b); O.append((a, b, int(q.sum()), round(100 * float(p[q].mean()), 1) if q.any() else None, round(100 * float(y[q].mean()), 1) if q.any() else None))
    return O


def say(O): return "  ".join(f"{a*100:.0f}+: {q}->{t} ({(n/1000):.0f}k)" for a, b, n, q, t in O if n)


def main(V):
    t0 = time.time(); D = N.Data(); yrs = range(2013, 2020); (B, H, Z), Y = N.yardsticks(D, yrs, CELLS); W = {"2013-16": (2013, 2016), "2017-19": (2017, 2019), "2013-19": (2013, 2019)}; sel = {k: D.busy & (D.year >= a) & (D.year <= b) for k, (a, b) in W.items()}; J = {}; PR = {"B": B, "H": H}
    for v in V: PR[v] = N.chances(D, np.load(f"{ROOT}/sig_{v}.npz")["s"], yrs, CELLS)
    print(f"{sel['2013-19'].sum()} cases (evening x share) on the busy list, {time.time()-t0:.0f} s\nmark = loss / loss of the long-term average, lower is better: all | floors | ceilings")
    for v, P in PR.items():
        J[v] = dict(marks={k: [round(x, 4) for x in scores(D, g, P, Y, Z)] for k, g in sel.items()}); print(f"  {v:3s} " + "   ".join(f"{k}: {a:.4f} | {b:.4f} | {c:.4f}" for k, (a, b, c) in J[v]["marks"].items()))
    for v in V:
        J[v]["gate"] = {}
        for y in "BH":
            for s in "du":
                r = {k: better(D, sel[k], PR[v], PR[y], Y, Z, s) for k in sel}; J[v]["gate"][y + s] = {k: [round(a, 4), round(t, 1)] for k, (a, t) in r.items()}
        print(f"  {v:3s} better than B and H (floors, ceilings), t over 2013-19: " + ", ".join(f"{k} {x['2013-19'][0]:+.3f} (t {x['2013-19'][1]})" for k, x in J[v]["gate"].items()) + ("" if all(x[k][0] > 0 for x in J[v]["gate"].values() for k in x) else "   NOT in every window"))
        J[v]["honest"] = {s: honest(PR[v], Y, sel["2013-19"], DOWN if s == "d" else ~DOWN) for s in "du"}; [print(f"      {'floors  ' if s == 'd' else 'ceilings'} promised -> came true: " + say(J[v]["honest"][s])) for s in "du"]
    f = os.path.join(HERE, "judge136.json"); old = json.load(open(f)) if os.path.exists(f) else {}; old.update(J); json.dump(old, open(f, "w"), indent=1); print(f"{time.time()-t0:.0f} s")


if __name__ == "__main__": main(sys.argv[1:] or ["L", "LR", "A"])
