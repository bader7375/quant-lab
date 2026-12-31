"""Round 151, after part A (for information; 2013-26 is known for this rule): what if nobody chooses? The same money spread evenly over every setting of the menu, against today's setting and the walk.
Also: the settings that did best and worst in each half, and what each single choice was worth (the average account with it against the average account of the menu).
RE_WORK=... python3 spread151.py run | old"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ.setdefault("R151_OPEN", "1")
import exam151 as E, live151 as LV
from concurrent.futures import ProcessPoolExecutor

if __name__ == "__main__":
    mode = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: P = list(ex.map(E.acc, [(p, mode) for p in range(3)]))
    M = {}; [M.update(p[0]) for p in P]; d = pd.DatetimeIndex(P[0][1]); S_ = LV.settings() if mode != "old" else [s for s in LV.settings() if s["order"] != "ranker"]; R = np.array([M[i] for i in range(len(S_))]); L = S_.index(LV.LIVE)
    W_ = {"2013-19": ("2013-01-01", "2019-12-31"), "2016-26": ("2016-01-01", "2026-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")} if mode != "old" else {"2004-12": ("2004-01-01", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31"), "2004-19": ("2004-01-01", "2019-12-31")}
    every = R.mean(0); vol = R[[i for i, s in enumerate(S_) if s["order"] == "vol"]].mean(0); f = lambda r: {k: [round(100 * float(x), 2) if i < 2 else round(float(x), 2) for i, x in enumerate(LV.perf(r, d, a, b))] for k, (a, b) in W_.items()}
    O = dict(mode=mode, settings=len(S_), today=f(R[L]), every_setting=f(every), every_setting_most_volatile_first=f(vol), share_of_settings_that_made_money={k: round(100 * float((LV.perf(R, d, a, b)[0] > 0).mean())) for k, (a, b) in W_.items()}); one = {}
    for k in LV.KEYS:
        for v in LV.MENU[k]:
            i = [z for z, s in enumerate(S_) if s[k] == v]
            if i: one[f"{LV.WORDS[k]}: {v}"] = {w: round(100 * float(np.mean(LV.perf(R[i], d, a, b)[0]) - np.mean(LV.perf(R, d, a, b)[0])), 2) for w, (a, b) in W_.items()}
    O["what_each_choice_was_worth"] = one; a0 = "2016-01-01" if mode != "old" else "2004-01-01"; m = d >= pd.Timestamp(a0); O["path"] = dict(dates=[str(x.date()) for x in d[m][::5]], every=[round(float(x), 4) for x in np.cumprod(1 + every[m])[::5]])
    pick = lambda **k: [z for z, q in enumerate(S_) if all(q[n] in (v if isinstance(v, list) else [v]) for n, v in k.items())]; M_ = LV.MENU; now = {k: LV.LIVE[k] for k in LV.KEYS}       # spread along one choice only, everything else as today
    O["today_but_spread"] = {nm: f(R[pick(**dict(now, **v))].mean(0)) for nm, v in {"sold after 20, 30, 40 and 60 sessions, a quarter each": dict(hold=M_["hold"]), "sold after 20, 40 and 60": dict(hold=[20, 40, 60]), "four depths of the fall": dict(lines=M_["lines"]), "four states of the market": dict(gate=M_["gate"]), "5, 10 and 20 places": dict(places=M_["places"]), "all of these together": dict(hold=M_["hold"], lines=M_["lines"], gate=M_["gate"], places=M_["places"])}.items()}; O["today_with_one_other_hold"] = {str(h): f(R[pick(**dict(now, hold=h))[0]]) for h in M_["hold"]}
    [print(f"  {k:60} {v}") for g in ("today_but_spread", "today_with_one_other_hold") for k, v in O[g].items()]
    json.dump(O, open(os.path.join(HERE, f"spread151_{mode}.json"), "w"), indent=1); [print(k, json.dumps(O[k])) for k in ("today", "every_setting", "every_setting_most_volatile_first", "share_of_settings_that_made_money")]; [print(f"  {k:48} {v}") for k, v in one.items()]
