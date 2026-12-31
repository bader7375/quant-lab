"""Round 152: the document behind the page's class "Habits" (lab/habits). Nothing new is tested: the habits, the own dip record and the list of official market makers of the round, share by share.
RE_WORK=... R151_OPEN=1 python3 page152.py <chart documents> <out folder>   -> habits.json"""
import os, sys, json, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r151", "../r147", "../tadawul", "../../fable")]
import exam152 as X, habits152 as H, own152 as OW, makers152 as M, family151 as F
KEEP = "calm beta alone limit lumps night fill push wick spread illiq".split()                 # the eleven habits that lasted in both steps
EXAM = json.load(open(os.path.join(HERE, "exam152_A.json"))); DIP = json.load(open(os.path.join(HERE, "exam152_B_sa.json"))); WORLD = json.load(open(os.path.join(HERE, "exam152_B_world.json")))
# changes after the study's list, from Argaam's reports (search extracts, 31 December 2026): articles 1935020, 1956236, 1880968, 1913123, 1964036
LATER = [("2026-09-09", "ML", "8230 2050 4322 7030 4013 8010 4321"), ("2026-11-25", "MS", "8313 1030 2250 2270 2330 4004 4090 4100 4164 4190 4250 5110")]
ENDED = [("2026-02-17", "MS", "2290 4001 4190 5110"), ("2026-06-17", "MS", "4061")]
ALSO = {"2222": ["SN", "RI"], "1120": ["SN", "RI"], "2010": ["SN", "RI"], "4321": ["RA"], "1080": ["SN"]}


def makers():
    """{share: [[firm, first day, last day or 0], ...]}; a firm without a known first day has 0"""
    d8 = lambda s: int(s.replace("-", "")); ev = sorted([(d, w, 1, c) for (d, w), s in M.MAKERS.items() for c in s.split()] + [(d, w, 1, c) for d, w, s in LATER for c in s.split()] + [(d, w, 0, c) for d, w, s in ENDED for c in s.split()], key=lambda e: (e[0], e[2])); o = {}
    for d, w, on, c in ev:
        q = o.setdefault(c, []); live = [x for x in q if x[0] == w and x[2] == 0]
        if on and not live: q.append([w, d8(d), 0])
        if not on and live: live[0][2] = d8(d)
    for c, ws in ALSO.items(): o.setdefault(c, []).extend([w, 0, 0] for w in ws)
    return o


link = lambda u, v: round(float(u.corr(v, method="spearman")), 2)                                # the order of the shares, period to period


def calm_ill(A, W, w):
    """the habits of a period; "illiq" as the MIDDLE day instead of the average day: on 31 evenings of spring 2023 the source gives almost no volume, and those few evenings decide the average (RESULTS.md, "Correction")"""
    h = H.year(A, w, least=(300, 200)); h["illiq"] = np.where(h["illiq"].notna(), np.nanmedian(np.where(W.V[w] > 0, A["ill"][w], np.nan), 0), np.nan); return h


def main(charts, out):
    W, D = X.saudi(); A = H.daily(W.O, W.H, W.L, W.C, W.V, W.el, W.up); y = W.year; w0, w1, w2 = (calm_ill(A, W, (y >= a) & (y <= b)) for a, b in X.STEP); place = lambda s: (100 * (s.rank() - .5) / s.notna().sum()).round(); p, q = (pd.DataFrame({k: place(w[k]) for k in KEEP}) for w in (w2, w1)); cols = [str(c) for c in D.cols]
    T = OW.trades(W, {"dip": OW.signals(W)["dip"]}); R = X.record(T, 2027); G = pd.qcut(R.rank(method="first"), 3, labels=False); T = T[(T.y >= 2022)]; mk = makers(); info = {}
    for f in sorted(glob.glob(os.path.join(charts, "c[0-9]*.json"))): info.update({k: (v["name"], v["sec"]) for k, v in json.load(open(f))["stocks"].items()})
    n = lambda x: None if not np.isfinite(x) else int(x); sig = lambda x: None if not np.isfinite(x) else float(f"{x:.3g}"); S = {}; med = pd.DataFrame(np.where(W.V > 0, W.V, np.nan)).iloc[-60:].median().values
    for s in sorted(info):
        if s not in cols: continue
        j = cols.index(s); o = dict(n=info[s][0], c=info[s][1], t=sig(med[j] / 1e6)); g = T[T.j == j].sort_values("i")
        if np.isfinite(p.calm[j]): o["p"] = [n(p[k][j]) for k in KEEP]; o["r"] = [sig(w2[k][j]) for k in KEEP]
        if np.isfinite(q.calm[j]): o["q"] = [n(q[k][j]) for k in KEEP]
        if j in R.index: o["d"] = [round(100 * float(R[j]), 2), int(G[j])]
        o["dips"] = [[int(W.dates[i - 1].strftime("%Y%m%d")), round(1000 * float(a)), round(1000 * float(b)), int(k - i)] for i, k, a, b in zip(g.i, g.k, g.net, g.on)]
        if s in mk: o["m"] = mk[s]
        S[s] = o
    z = T[T.ys < 2027]; dip = dict(all=[len(z), round(100 * float(z.net.mean()), 2), round(100 * float(z.on.mean()), 2), round(100 * float((z.net > 0).mean()))], thirds=[[DIP["2020-2026"]["thirds"][k][0] for k in ("worst", "middle", "best")], [DIP["2023-2026"]["thirds"][k][0] for k in ("worst", "middle", "best")]], gain=[DIP["2020-2026"]["best_minus_worst"], DIP["2023-2026"]["best_minus_worst"]], years=[[int(k), v] for k, v in DIP["by_year"].items()], world=[WORLD["2020-2026"]["difference"], WORLD["2020-2026"]["t"], WORLD["2020-2026"]["above"], WORLD["countries"]])
    O = dict(v=1, asof=str(W.dates[-1].date()), win=["2020-22", "2023-26"], keys=KEEP, last=[[k, *((link(w0[k], w1[k]), link(w1[k], w2[k])) if k == "illiq" else (h["first"], h["second"])), int(h["lasts"])] for k, h in EXAM["habits"].items()], measured=[int(q.calm.notna().sum()), int(p.calm.notna().sum())], middle=[sig(float(w2[k].median())) for k in KEEP], dip=dip, maker=dict(known=len(mk), range=-3.8, gap=-.03, after={"5": -.1, "20": -.6, "60": 1.6, "120": .9}, studied=129, main=142, asof="2026-12-28"), stocks=S)
    s = json.dumps(O, separators=(",", ":"), ensure_ascii=False); open(os.path.join(out, "habits.json"), "w").write(s); print(f"habits.json {len(s.encode()):,} bytes | {len(S)} chart shares, {sum('p' in v for v in S.values())} with habits, {sum('q' in v for v in S.values())} in both windows, {sum('d' in v for v in S.values())} with a dip record, {sum('m' in v for v in S.values())} with an official maker"); print("measured", O["measured"], "middle", dict(zip(KEEP, O["middle"]))); print("dips since 2022:", dip["all"]); return O


if __name__ == "__main__":
    O = main(*sys.argv[1:3]); x = O["stocks"]["2222"]; print({k: (v if k != "dips" else v[-3:]) for k, v in x.items()})
