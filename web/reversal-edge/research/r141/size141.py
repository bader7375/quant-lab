"""Round 141: how much to buy of each rebound share, set by the forecast of its swing. Plan: PREREG.md.
python3 size141.py practice us | world | w90      practice years, every version              -> practice141_<set>.json
python3 size141.py choose                         the choice and the gate                     -> choice141.json
R141_OPEN=1 python3 size141.py exam <version>     2020-26 and 2023-26, lines 1 to 5           -> exam141.json"""
import os, sys, json, pickle, time; HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../edge26", "../r106", "../r107", "../r108", "../r109", "../r111")]
import world111 as W1, lab108 as L, pool107 as P, sim106 as S, numpy as np, pandas as pd, multiprocessing as mp, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); FK = mp.get_context("fork"); OPEN = os.environ.get("R141_OPEN") == "1"; LIM = (.33, 1.5); VER = ("S0", "S1", "S2", "S3", "S4")
US = [("1972-79", "1972-01-01", "1979-12-31"), ("1980-89", "1980-01-01", "1989-12-31"), ("1990-99", "1990-01-01", "1999-12-31"), ("2000-03", "2000-01-01", "2003-05-31"), ("2004-12", "2004-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31")]; NEW = [("2020-26", "2020-01-01", W1.END), ("2023-26", "2023-01-01", W1.END)]; ALL = [("1980-2026", "1980-01-01", W1.END)]


def swings(W, how="mean"):
    """forecast of a share's swing: average of the logs of its swings over 21, 63 and 250 sessions; its middle in tonight's list; the usual one (750 sessions)."""
    c = np.log(pd.DataFrame(W["C"]).ffill(limit=5)); r2 = c.diff().clip(-.4, .4) ** 2; r2 = r2.where(np.isfinite(W["C"])); q = {n: .5 * np.log(np.maximum(r2.rolling(n, min_periods=int(.7 * n)).mean().values, 1e-7)) for n in ((21, 63, 250) if how in ("mean", "ladder") else (int(how),))}
    if how == "ladder": q5 = {n: .5 * np.log(np.maximum(r2.rolling(n, min_periods=int(.6 * n)).mean().values, 1e-7)) for n in (5, 10)}; f = np.exp(.10 * q5[5] + .10 * q5[10] + .15 * q[21] + .30 * q[63] + .35 * q[250])
    else: f = np.exp(sum(q.values()) / len(q))
    with np.errstate(all="ignore"): med = np.nanmedian(np.where(W["el"], f, np.nan), 1)
    med = pd.Series(med).ffill().values; return f, med, pd.Series(med).rolling(750, min_periods=60).mean().values


def scale(W, ver, how="mean", lim=LIM):
    """the multipliers for calm and for bad weather, on the rule's own 5% and 2.5%."""
    f, med, use = swings(W, how); f, m, u = f, med[:, None], use[:, None]; k = lambda x: np.where(np.isfinite(x), np.clip(x, *lim), 1.); one = np.ones_like(f)
    if ver == "S0": return one, one
    if ver == "S1": x = k(u / f); return x, 2 * x
    x = k(u / f) if ver == "S2" else k(m / f) if ver == "S3" else k(u / m) * one; return x, x


def run(W, a, b, ver="S0", how="mean", lim=LIM, side=.002, late=0, deal=None):
    x, y = scale(W, ver, how, lim) if deal is None else deal; return W.go(L.book(W, W1.pearl(len(W.dates)), slots=8, size=lambda W: x, size2=lambda W: y), side=side, late=late, start=a, end=b)


def two(eq, a, b):
    """A = growth for each point of worst fall, B = average monthly gain / swing of the monthly gains (a year)."""
    q = S.perf(eq, a, b); e = eq[a:b].dropna(); m = np.log(e).resample("ME").last().diff().dropna(); return dict(g=round(100 * float(q["g"]), 2), fall=round(100 * float(q["dd"]), 1), A=round(float(q["g"] / q["dd"]), 3), B=round(float(m.mean() / m.std() * 12 ** .5), 2))


def job(a): k, w, s, e, ver, kw = a; return k, run(WS[w], s, e, ver, **kw)


def lay(R, W, wins, nm): o = {n: two(R[0], a, b) for n, a, b in wins}; t = R[2]; print(f"{nm:34s}" + " | ".join(f"{n} {q['g']:+5.1f}/{q['fall']:4.1f} A {q['A']:.2f} B {q['B']:.2f}" for n, q in o.items()) + f" | {len(t)} trades, average size {100 * t.w.mean():.1f}%"); return o


def practice(s):
    global WS
    if s == "us": W, W7 = W1.long("all"); WS = dict(new=W, old=W7); J = [((v, k), k, *(("1972-01-01", "1979-12-31") if k == "old" else ("1980-01-01", "2019-12-31")), v, {}) for v in VER for k in WS]
    elif s == "world": WS = dict(w=P.World(P.OLD)); J = [((v, "w"), "w", "2004-01-01", "2019-12-31", v, {}) for v in VER]
    else: import exam109 as X9; WS = dict(w=X9.world("w90")); J = [((v, "w"), "w", "1997-01-01", "2000-12-31", v, {}) for v in VER]
    with ProcessPoolExecutor(4, mp_context=FK) as ex: R = dict(ex.map(job, J))
    O = {}
    for v in VER:
        if s == "us": O[v] = lay(R[v, "old"], WS["old"], US[:1], v) | lay(R[v, "new"], WS["new"], US[1:], v)
        else: O[v] = lay(R[v, "w"], WS["w"], [("world 2004-12", "2004-01-01", "2012-12-31"), ("world 2013-19", "2013-01-01", "2019-12-31")] if s == "world" else [("world 1997-00", "1997-01-01", "2000-12-31")], v)
    json.dump(O, open(f"{HERE}/practice141_{s}.json", "w"), indent=0)


def choose():
    O = {}; [[O.setdefault(v, {}).update(q) for v, q in json.load(open(f"{HERE}/practice141_{s}.json")).items()] for s in ("us", "world", "w90")]; u = [w[0] for w in US]; f = [w for w in O["S0"] if w.startswith("world")]; Z = {}
    for v in VER[1:]: g = {k: [O[v][w][k] / O["S0"][w][k] - 1 for w in u] for k in "AB"}; Z[v] = dict(gain=round(100 * float(np.mean(g["A"] + g["B"])), 1), A=round(100 * float(np.mean(g["A"])), 1), B=round(100 * float(np.mean(g["B"])), 1), us=sum(O[v][w]["A"] > O["S0"][w]["A"] and O[v][w]["B"] > O["S0"][w]["B"] for w in u), us_A=sum(O[v][w]["A"] > O["S0"][w]["A"] for w in u), us_B=sum(O[v][w]["B"] > O["S0"][w]["B"] for w in u), world_A=sum(O[v][w]["A"] > O["S0"][w]["A"] for w in f), world_B=sum(O[v][w]["B"] > O["S0"][w]["B"] for w in f)); print(v, Z[v])
    b = max(Z, key=lambda v: Z[v]["gain"]); z = Z[b]; ok = z["us_A"] >= 5 and z["us_B"] >= 5 and z["world_A"] >= 2 and z["world_B"] >= 2; print("best:", b, "| gate", "passed" if ok else "NOT passed"); json.dump(dict(table=O, gains=Z, best=b, gate=bool(ok)), open(f"{HERE}/choice141.json", "w"), indent=0)


if __name__ == "__main__": t0 = time.time(); dict(practice=practice, choose=choose)[sys.argv[1]](*sys.argv[2:]); print(f"{time.time()-t0:.0f} s")
