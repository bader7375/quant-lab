"""Round 153: ten rules from the books (PREREG.md).
RE_WORK=... python3 books153.py sa | world       practice years only (nothing after 2019 is loaded)
R151_OPEN=1 ... python3 books153.py exam <rule>  once, only for a rule that passed the gate"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r151", "../r152", "../r147", "../tadawul", "../../fable")]
from concurrent.futures import ProcessPoolExecutor
import family151 as F, own152 as OW, lines151 as L
back, roll = OW.back, OW.roll; HOLD = dict(nr7=5, oops=5, stopvol=20, nosupply=10, stage2=60, vcp=20, flag=20); FIFTH = dict(losers=(60, 250), calm=(60, 60), dual=(20, 20)); T0 = time.time(); say = lambda *a: print(*a, flush=True)


def signals(W):
    C = W.C; g = np.isfinite(C); O = np.where(np.isfinite(W.O), W.O, C); H = np.fmax(np.where(np.isfinite(W.H), W.H, C), np.fmax(O, C)); Lo = np.fmin(np.where(np.isfinite(W.L), W.L, C), np.fmin(O, C)); F_ = W.F; V = np.where(W.V > 0, W.V, np.nan); S = {}; none = np.zeros(C.shape, bool); nn = np.nan_to_num
    with np.errstate(all="ignore"):
        usual = back(roll(V, 60, "median", 30)); busy = V / usual; rng = np.where(g, H - Lo, np.nan); n7 = roll(rng, 7, "min", 7); nr = g & (rng <= n7) & (rng > 0)
        s = none.copy(); open_ = none.copy(); age = np.full(C.shape[1], 99); hi = np.full(C.shape[1], np.nan)                  # the first close above the narrow day's high, within three sessions
        for t in range(len(C)):
            live = age <= 3; hit = live & g[t] & (C[t] > hi); s[t] = hit; age = np.where(hit, 99, age + 1); new = nr[t]; age = np.where(new, 1, age); hi = np.where(new, H[t], hi)
        S["nr7"] = s; S["oops"] = g & (O < back(Lo)) & (C > back(Lo)); lo20 = back(roll(Lo, 20, "min", 15)); S["stopvol"] = g & (Lo < lo20) & (busy >= 2.5) & (C - Lo >= .5 * (H - Lo)) & (H > Lo)
        m60, m150, m200 = (L.rmean(np.where(g, C, np.nan), n, int(.8 * n)) for n in (60, 150, 200)); dn = g & (C < back(F_)); lt = nn(busy, nan=9.) < 1; less = nn(V, nan=9e99) < nn(back(V), nan=-1.)
        S["nosupply"] = dn & back(dn.astype(float)).astype(bool) & (nn(back(dn.astype(float), 2)) > 0) & lt & (nn(back(lt.astype(float))) > 0) & (nn(back(lt.astype(float), 2)) > 0) & less & (nn(back(less.astype(float))) > 0) & (nn(back(less.astype(float), 2)) > 0) & (C > m60) & (m60 > back(m60, 10))
        un = np.where(np.isfinite(m150), C <= m150, False); S["stage2"] = g & (C > m150) & (OW.past(un, 60) >= 50) & (m150 >= .995 * back(m150, 20)) & (busy >= 2) & (nn(back((C > m150).astype(float))) == 0)
        h250 = roll(H, 250, "max", 200); r10 = np.log(roll(H, 10, "max", 8) / roll(Lo, 10, "min", 8)); r40 = np.log(roll(H, 40, "max", 30) / roll(Lo, 40, "min", 30)); hi10 = back(roll(H, 10, "max", 8)); S["vcp"] = g & (C > hi10) & (busy >= 1.5) & (back(r10) <= .5 * back(r40, 11)) & (C > m200) & (m200 > back(m200, 20)) & (C >= .85 * h250)
        fl = none.copy()
        for k in range(5, 16):                                                  # k = length of the pause; it ends the day before the signal
            top = back(F_, k + 1); up = top / back(F_, k + 21) - 1; ph, pl = back(roll(H, k, "max", k - 1)), back(roll(Lo, k, "min", k - 1)); fl |= g & (up >= .25) & (pl >= .9 * top) & (ph <= 1.03 * back(H, k + 1)) & (C > ph) & (C > back(H, k + 1))
        S["flag"] = fl & ~(nn(back(fl.astype(float))) > 0)
    return {k: (np.asarray(v, bool) & W.el & g, none, HOLD[k]) for k, v in S.items()}


def fifths(W, a, b, cost=.004):
    """the three fifths: every `step` sessions the chosen fifth against the average share, open to open, one purchase and one sale paid -> {name: rows of (day, over, fifth, all)}"""
    F_, el, O, T = W.F, W.el, W.O, len(W.dates); i0, i1 = np.searchsorted(W.dates, pd.Timestamp(a)), np.searchsorted(W.dates, pd.Timestamp(b), side="right"); o = {k: [] for k in FIFTH}
    with np.errstate(all="ignore"): lr = np.log(F_ / back(F_)); lr = np.where(np.isfinite(W.C) & (np.abs(lr) <= .25), lr, np.nan); vol = roll(lr, 250, "std", 180)
    for k, (step, h) in FIFTH.items():
        for t in range(max(i0, 760 if k == "losers" else 260), min(i1, T - h - 1), step):
            e = np.flatnonzero(el[t] & np.isfinite(O[t + 1])); x = {"losers": lambda: -(F_[t - 20, e] / F_[t - 750, e] - 1), "calm": lambda: -vol[t, e], "dual": lambda: F_[t - 20, e] / F_[t - 250, e] - 1}[k]() if len(e) else np.zeros(0); r = np.where(np.isfinite(O[t + 1 + h, e]), O[t + 1 + h, e], F_[t + 1 + h, e]) / O[t + 1, e] - 1; g = np.isfinite(x) & np.isfinite(r) & (np.abs(r) < 3); e, x, r = e[g], x[g], r[g]
            if len(e) < 15: continue
            q = np.argsort(-x)[:max(3, len(e) // 5)]; al = r.mean(); on = k != "dual" or np.nanmean(F_[t, e] / F_[t - 250, e] - 1) > 0; q = q[x[q] > 0] if k == "dual" else q
            if k == "dual" and (not on or not len(q)): continue
            o[k].append((W.dates[t], r[q].mean() - cost - al, r[q].mean() - cost, al))
    return {k: pd.DataFrame(v, columns=["day", "over", "fifth", "all"]) for k, v in o.items()}


def tgroup(D, k):
    step, h = FIFTH[k]; m = max(1, int(np.ceil(h / step))); x = D.over.values; n = len(x) // m
    if n < 3: return (100 * x.mean() if len(x) else np.nan), np.nan
    z = x[:n * m].reshape(n, m).mean(1); return 100 * x.mean(), z.mean() / z.std(ddof=1) * np.sqrt(n)


def judge(W, a, b):
    S = signals(W); T = OW.trades(W, S); y = pd.DatetimeIndex(W.dates)[T.i.values]; T = T[(y >= a) & (y <= b)]; o = {}
    for k in HOLD: q = T[T.way == k]; m, t = F.tmonth(q.on.values, q.mon.values) if len(q) > 5 else (np.nan, np.nan); o[k] = [round(100 * m, 2), round(t, 1), len(q), round(100 * float(q.net.mean()), 2) if len(q) else None]
    for k, D in fifths(W, a, b).items(): m, t = tgroup(D, k); o[k] = [round(m, 2), round(t, 1), len(D), round(100 * float(D.fifth.mean()), 2) if len(D) else None]
    return o


def country(mk):
    import world152 as W2
    try: W = W2.world(mk); return mk, judge(W, *WINDOW)
    except Exception as e: return mk, repr(e)


WINDOW = ("2004-01-01", "2019-12-31")
if __name__ == "__main__":
    if sys.argv[1] == "sa":
        import library as LB; D = LB.panel(start="2001-01-01", end="2019-12-31"); from back147 import lim
        W = F.World(D["O"].values, D["H"].values, D["L"].values, D["C"].values, D["VAL"].fillna(0).values, (D["elig"] & (D["VAL"].rolling(60, min_periods=20).median() >= 3e6)).values, D["C"].index, np.array([lim(d) for d in D["C"].index]), which=["m"]); say(W.C.shape, W.dates[-1].date())
        O = dict(practice=judge(W, *WINDOW), eras={f"{a}-{b}": judge(W, f"{a}-01-01", f"{b}-12-31") for a, b in ((2004, 2009), (2010, 2014), (2015, 2019))}); json.dump(O, open(os.path.join(HERE, "books153_sa.json"), "w"), indent=1); [say(f"{k:9} over {v[0]:+.2f} (t {v[1]:+.1f}) n {v[2]:5} net {v[3]:+.2f} | eras", *[O["eras"][e][k][0] for e in O["eras"]]) for k, v in O["practice"].items()]
        D9 = fifths(W, *WINDOW)["calm"]; g = lambda x: np.cumprod(1 + x.values); c, al = g(D9.fifth), g(D9["all"]); dd = lambda x: (1 - x / np.maximum.accumulate(np.r_[1, x])[1:]).max(); n = len(D9) * 60 / 250; say(f"calm fifth: {100*(c[-1]**(1/n)-1):+.1f}% a year, worst fall {100*dd(c):.0f} (every 60 sessions) | every share {100*(al[-1]**(1/n)-1):+.1f}%, {100*dd(al):.0f}")
    elif sys.argv[1] == "world":
        import world152 as W2
        with ProcessPoolExecutor(3) as ex: R = dict(ex.map(country, W2.FOLD))
        A = {k: v for k, v in R.items() if not isinstance(v, str)}; O = dict(countries=len(A), left_out={k: v for k, v in R.items() if isinstance(v, str)}, rules={})
        for k in list(HOLD) + list(FIFTH): x = np.array([v[k][0] for v in A.values() if v[k][2] >= (20 if k in HOLD else 10) and np.isfinite(v[k][0])]); O["rules"][k] = [round(float(x.mean()), 2), round(float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))), 1), int((x > 0).sum()), len(x), int(sum(v[k][2] for v in A.values()))]
        json.dump(O, open(os.path.join(HERE, "books153_world.json"), "w"), indent=1); say(O["countries"], O["left_out"]); [say(f"{k:9} over {v[0]:+.2f} (t {v[1]:+.1f}) above 0 in {v[2]} of {v[3]}, {v[4]} trades") for k, v in O["rules"].items()]
    say(round(time.time() - T0), "s")
