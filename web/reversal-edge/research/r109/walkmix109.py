"""Round 109, honesty check on the slider: every January the mix is chosen again from the past only (2004 to the year before), then followed for that year.
Same choice as the terminal: among 99 mixes, the one that grew the most while its own worst fall so far, and what October 1987 took from the US part (unluckiest list), stay inside the limit.
python3 walkmix109.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__))
import crash109 as C, risk109 as RK, data107 as D, numpy as np, pandas as pd, pickle, json
import together108 as T
import sim106 as S
SA = C.saudi(); R = pickle.load(open(RK.F, "rb")); us = {k: R[(v, .002, 0)][0].loc["2003-12-31":] for k, v in C.US.items()}; hard = json.load(open(os.path.join(H, "..", "r" + RK.TAG, f"crash{RK.TAG}.json"))); fund = pickle.load(open(os.path.join(D.ROOT, "fund109.pkl"), "rb"))
TOL = .001 if RK.TAG == "109" else .005          # round 111: a fall is compared in whole percents, as it is shown
M = {}
for s in SA:
    for k in us:
        for h in range(11):
            if (h == 0 and k != "1") or (h == 10 and s != "A"): continue
            M[(s, k, h)] = SA[s] if h == 0 else us[k] if h == 10 else T.mix([(1 - h / 10, SA[s]), (h / 10, us[k])])
P = [("2009-12", "2009-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-23"), ("2023-26", "2023-01-01", "2026-12-23"), ("2009-26", "2009-01-01", "2026-12-23")]
def walk(lim, lead, score):
    out, picks = [], []
    for y in range(2009, 2027):
        a, b = "2004-01-01", f"{y-1}-12-31"; L = []
        for q, e in M.items():
            if not lead and q[0] != "A": continue
            p = S.perf(e, a, b); need = max(p["dd"], q[2] / 10 * hard["us"][q[1]])
            if need <= lim + TOL: L.append((p["g"] if score == "growth" else p["g"] / max(p["dd"], .01), q))
        q = max(L)[1] if L else min(M, key=lambda z: max(S.perf(M[z], a, b)["dd"], z[2] / 10 * hard["us"][z[1]]) + (0 if lead or z[0] == "A" else 9)); picks.append(f"{y%100:02d}:{q[0]}/{q[1]}x/{q[2]}0"); out.append(M[q].loc[f"{y-1}-12-15":f"{y}-12-31"].pct_change().loc[f"{y}-01-01":])
    r = pd.concat(out); return (1 + r).cumprod(), picks
f = lambda e: " ".join(f"{100*S.perf(e, a, b)['g']:+5.1f}/{100*S.perf(e, a, b)['dd']:4.1f}" for _, a, b in P)
if __name__ == "__main__":
    print(f"{'growth a year / worst fall':58s}" + " ".join(f"{p[0]:>10s}" for p in P))
    for lim in (.12, .15, .20, .25, .30):
        for lead in (True, False):
            for score in ("growth",):
                e, k = walk(lim, lead, score); print(f"limit {100*lim:.0f}%, {'with' if lead else 'without'} the Leaders, chosen again each January" + " " * (2 if lead else 0) + " " * 2 + f(e)); print("      picks (Saudi pot/US size/US share): " + " ".join(k))
    for nm, q in (("L50 half, US 1.5x half (the slider at 15%)", ("L50", "1.5", 5)), ("L75 half, US 2x half (the slider at 20%)", ("L75", "2", 5)), ("A half, US 1.5x half (15%, no Leaders)", ("A", "1.5", 5)), ("Strategy A alone", ("A", "1", 0))): print(f"{nm:58s}" + f(M[q]))
    print(f"{'S&P 500 fund':58s}" + f(fund.loc["2003-12-31":]))
    # slider positions where every one of the 18 January choices was the mix the terminal shows today (growth 2013-26, need as in the terminal)
    def today(lim, lead):
        L = []
        for q, e in M.items():
            v = hard["mix"]["|".join(map(str, q))]
            if lead or q[0] == "A": L.append((S.perf(e, "2013-01-01", "2026-12-23")["g"], -max(v[9], q[2] / 10 * hard["us"][q[1]]), q))
        x = [z for z in L if -z[1] <= lim + TOL]; return max(x)[2] if x else max(L, key=lambda z: z[1])[2]
    same = {}
    for lead in (True, False):
        same["1" if lead else "0"] = [n for n in range(10, 41) if len(set(z[3:] for z in walk(n / 100, lead, "growth")[1])) == 1 and walk(n / 100, lead, "growth")[1][0][3:] == "{}/{}x/{}0".format(*today(n / 100, lead))]
    print("slider positions with the same choice every January since 2009 as today:", same); json.dump(same, open(os.path.join(H, "..", "r" + RK.TAG, f"walkmix{RK.TAG}.json"), "w"))
