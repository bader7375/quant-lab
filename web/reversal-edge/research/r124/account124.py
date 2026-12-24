"""Round 124, information only (nothing is chosen or judged here): the whole account, part by part, for the terminal's account page.
Every part is a tested account; this file only puts them side by side in one account and switches them on and off.
  plan     Strategy A as it is (always on)
  S safe   the waiting riyals of the Saudi part earn the short US government rate less 0.25% a year (the riyal is fixed to the dollar)
  J jan    in the five weeks of the January rebound half of these waiting riyals go into its 40 funds (round 123)
  L leaders the Leaders beside Strategy A in the Saudi part, 10 places of 5% (round 106)
  R rebound its own US pot: Rebound 100 at 1.5 times its size, waiting dollars in bills (rounds 109-111)
  D discount its own US pot: the discount rebound, 2.5% places, rest in bills (round 114, one failed line)
The US pots together get a share of the account (10 to 70%), half each when both are on; shares are set back every January.
  R114_OPEN=1 python3 account124.py          -> account124.out (table), <RE_WORK>/fable/lab_whole.json (for the page)"""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, x)) for x in ("../../fable", "../r106", "../r107", "../r108", "../r109", "../r120", "../r115", "../r123")]
import turn123 as T, exam123 as E123, lib114 as L, explore114c as C3, explore114d as D4, promise120 as PR, whole115 as W5, r106 as R6, leaders as LE
P = [("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-23"), ("2023-26", "2023-01-01", "2026-12-23"), ("2005-26", "2005-01-01", "2026-12-23")]; ST, EN = "2004-12-30", "2026-12-23"; HS = [10, 20, 30, 40, 50, 60, 70]


def perf(e, a, b): q = PR.perf(e.values, e.index, a, b); return q


if __name__ == "__main__":
    X = PR.engines(); D = T.Data(); Y = T.years(D); zero = np.zeros(len(D.d)); basket, busy = E123.account(D, Y, zero); rate = pd.read_csv(os.path.join(L.BASE, "r107", "bench", "IRX.csv"), parse_dates=["date"], index_col="date").close
    SA = pickle.load(open(os.path.join(L.BASE, "r107", "saudi_long109.pkl"), "rb")); idle, orders, chk = {}, {}, {}
    LV = json.load(open(f"{R6.OUT}/r106_d2.json"))["leave_out_losses"]; BK = dict(old=(R6.library_book(), False), new=(R6.live_book()[0], True))
    for era, (B, gated) in BK.items():
        A = LE.strategy_a(B, gated=gated); loss = (B.LOSS if LV else None) if gated else None; kw = {} if gated else dict(start="2004-01-01", end="2012-12-31")
        for k, eng in (("A", [A]), ("L50", [A, LE.engine(B, loss=loss, w=.05)])):
            e, inv, tr, _ = LE.run(B, eng, **kw); inv = inv.sum(axis=1).loc[e.dropna().index]; idle.setdefault(k, []).append((1 - inv).clip(0, 1)); x = SA[k].loc[e.dropna().index[0]:e.dropna().index[-1]]; z = (e.dropna() / e.dropna().iloc[0]) / (x / x.iloc[0]).reindex(e.dropna().index).ffill(); chk[f"{k} {era}: rebuilt against stored, largest gap in level"] = round(100 * float((z - 1).abs().max()), 2)
            if gated:
                d = B.dates[tr.d1.values]; n = ((d >= pd.Timestamp("2020-01-01")) & (d <= pd.Timestamp(EN))); orders[k] = round(2 * float(n.sum()) / 6.98, 1); c, *_ = LE.run(B, eng, cash=True, **kw); chk[k + " with the engine's own interest, 2020-26 and 2023-26"] = [round(100 * perf(c.dropna(), *q[1:])[0], 2) for q in P[1:3]]
    ix = X.index; idle = {k: pd.concat(v).pipe(lambda s: s[~s.index.duplicated(keep="last")]).reindex(ix, method="ffill").fillna(1.) for k, v in idle.items()}
    gap = pd.Series(ix, ix).diff().dt.days.fillna(0); q = (rate.reindex(ix, method="ffill") - .25).clip(lower=0) / 100 * gap / 365.25; jr = basket.reindex(ix, method="ffill").ffill().bfill().pct_change().fillna(0); inj = (busy.reindex(ix, method="ffill").fillna(0) > 0)
    pots = {}
    for k in ("A", "L50"):
        r = X[k].pct_change().fillna(0); w = idle[k].shift(1).fillna(1.)          # the money that waited at the last close
        for s in (0, 1):
            for j in (0, 1): on = .5 * j * w * jr.ne(0); pots[f"{k}{s}{j}"] = (1 + r + on * jr + s * q * (w - on)).cumprod()
    pots["R"], pots["D"] = X["R1.5"], X["D2.5"]; spy = pd.read_csv(os.path.join(L.BASE, "r113", "funds", "etf", "SPY.csv"), index_col=0, parse_dates=True).adjclose.reindex(ix, method="ffill").bfill(); pots["SP"] = spy / spy.iloc[0]
    F = pd.DataFrame(pots); F = F / F.iloc[0]; yr = ix.year.values; b = [np.flatnonzero(yr == y) for y in range(2005, 2027)]; path = {k: [F[k].values[i] / F[k].values[i[0] - 1] for i in b] for k in F}; day = ix[np.concatenate(b)]; d0 = ix[b[0][0] - 1]

    def mix(sh):
        v, o = 1., []
        for y in range(len(b)): z = sum(w * path[k][y] for k, w in sh.items()); o.append(v * z); v *= z[-1]
        return pd.Series(np.r_[1., np.concatenate(o)], [d0] + list(day))
    tab, years = {}, {}
    for l in (0, 1):
        for s in (0, 1):
            for j in (0, 1):
                k = f"{'L50' if l else 'A'}{s}{j}"
                for us in ("", "R", "D", "RD"):
                    for h in (HS if us else [0]):
                        sh = {k: 1 - h / 100}; sh.update({u: h / 100 / len(us) for u in us}); e = mix(sh); nm = f"{l}{s}{j}|{us}|{h}"; tab[nm] = [[round(float(v), 4) for v in perf(e, a, z)] for _, a, z in P]; g = e.groupby(e.index.year).last(); years[nm] = [int(round(1000 * v)) for v in (g / g.shift(1) - 1).dropna()]
    # hard conditions for two accounts: every part at double costs; every order one day late; no interest on any waiting money
    po = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); lab = "8 x 7.5% + 20 x 3.75%"; bill = pickle.load(open(os.path.join(L.BASE, "r114", "rule_open.pkl"), "rb"))["bill"]; hard = {}
    for nm, (side, late, pay) in {"as tested": (.002, 0, 1), "double costs, 0.8%": (.004, 0, 1), "every order a day late": (.002, 1, 1), "waiting money earns nothing": (.002, 0, 0)}.items():
        z = {}; bk = E123.account(D, T.years(D, side=side, late=late), zero, side=side)[0].reindex(ix, method="ffill").ffill().bfill().pct_change().fillna(0)
        for k in ("A", "L50"):
            v = []
            for era, (B, gated) in BK.items():
                A = LE.strategy_a(B, gated=gated); loss = (B.LOSS if LV else None) if gated else None; kw = {} if gated else dict(start="2004-01-01", end="2012-12-31"); run = lambda **q_: LE.run(B, [A] if k == "A" else [A, LE.engine(B, loss=loss, w=.05)], **kw, **q_)[0].dropna()
                e, e0 = run(side=side, late=late), run(); s_ = SA[k].reindex(e.index, method="ffill"); v.append((e / e0 * s_ / s_.iloc[0]).pct_change())          # the tested account, moved by what the harder condition costs
            r = pd.concat(v); r = r[~r.index.duplicated(keep="last")].reindex(ix).fillna(0); w = idle[k].shift(1).fillna(1.); on = .5 * w * bk.ne(0); z[k] = (1 + r + on * bk + pay * q * (w - on)).cumprod()
        z["R"] = D4.pot(*po[(lab, side, late)][:2], bl=bill * pay).reindex(ix, method="ffill").bfill(); Z = pd.DataFrame(z); Z = Z / Z.iloc[0]; pz = {k: [Z[k].values[i] / Z[k].values[i[0] - 1] for i in b] for k in Z}
        def mz(sh):
            v, o = 1., []
            for y in range(len(b)): x_ = sum(w * pz[k][y] for k, w in sh.items()); o.append(v * x_); v *= x_[-1]
            return pd.Series(np.r_[1., np.concatenate(o)], [d0] + list(day))
        hard[nm] = {k: [[round(float(v), 4) for v in perf(mz(sh), a, z_)] for _, a, z_ in P] for k, sh in (("011||0", {"A": 1.}), ("111|R|50", {"L50": .5, "R": .5}))}
    sp = [[round(float(v), 4) for v in perf(mix({"SP": 1.}), a, z)] for _, a, z in P]; g = mix({"SP": 1.}).groupby(lambda t: t.year).last(); spy_y = [int(round(1000 * v)) for v in (g / g.shift(1) - 1).dropna()]
    wk = F.loc[d0:].resample("W-FRI").last().ffill(); wk = wk / wk.iloc[0]; prom = json.load(open(os.path.join(HERE, "../r120/promise120.json")))
    doc = dict(v=1, asof=EN, first=str(wk.index[0].date()), pers=[p[0] for p in P], hs=HS, tab=tab, years=years, y0=2005, sp=sp, spy=spy_y, path={k: [int(round(1000 * v)) for v in np.log(wk[k])] for k in wk}, hard=hard, crash=round(json.load(open(os.path.join(HERE, "../r111/crash111.json")))["us"]["1.5"], 4), orders={"A": orders["A"], "L": round(orders["L50"] - orders["A"], 1)}, idle={k: round(float(v.loc["2020":].mean()), 3) for k, v in idle.items()})
    f = os.path.join(os.environ["RE_WORK"], "fable", "lab_whole.json"); json.dump(doc, open(f, "w"), separators=(",", ":"), allow_nan=False)
    print("checks:", json.dumps(chk)); print(len(tab), "accounts;", os.path.getsize(f), "bytes; waiting share of the Saudi part 2020-26:", doc["idle"], "| orders a year 2020-26:", doc["orders"]); print("the known accounts again: A", tab["000||0"], "| careful of round 115 (L50, R, half)", tab["100|R|50"], "| half A, half discount", tab["000|D|50"], "| S&P", sp)
    print(f"\n{'growth a year / worst fall, %':86s}" + "".join(f"{p[0]:>14s}" for p in P)); S = [("your plan now", "000||0"), ("+ waiting money in a safe fund", "010||0"), ("+ the January rebound", "011||0"), ("+ Rebound 100 with half of the money", "011|R|50"), ("+ the Leaders in calm weather", "111|R|50"), ("the discount rebound beside Rebound 100 (one failed line)", "111|RD|50")]
    for n, k in S: print(f"{n:86s}" + "".join(f"{100*g_:+8.1f}/{100*d_:4.1f} " for g_, d_ in tab[k]) + f"  losing years {sum(v < 0 for v in years[k])} of 22, worst {min(years[k])/10:+.1f}%")
    for n in hard:
        for k, w in (("011||0", "plan, safe fund, January"), ("111|R|50", "everything that passed")): print(f"{n + ': ' + w:86s}" + "".join(f"{100*g_:+8.1f}/{100*d_:4.1f} " for g_, d_ in hard[n][k]))
    print(f"{'S&P 500 fund':86s}" + "".join(f"{100*g_:+8.1f}/{100*d_:4.1f} " for g_, d_ in sp) + f"  losing years {sum(v < 0 for v in spy_y)} of 22, worst {min(spy_y)/10:+.1f}%")
