"""Round 79 (PREREG.md): one account running the Saudi Z score plan with the US sell-off swing (stocks or SPY) and the SPY dip."""
import os, sys, glob, json, numpy as np, pandas as pd
H79 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H79); sys.path.insert(0, os.path.join(SP, "r78"))
from eng import *
US100 = os.path.join(SP, "snap", "edge26", "data", "us100"); IDX = os.path.join(SP, "snap", "edge26", "data", "idx")
IRX = ext("^IRX")["close"] / 100
def zc(X, clip):
    rr = np.log(X.where(X > 0)).diff().clip(-clip, clip); sd = rr.rolling(60, min_periods=40).std()
    z = [rr.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k)) for k in (10, 20, 60)]; return (z[0] + z[1] + z[2]) / 3
def us_market():
    Cd, Od = {}, {}
    for f in glob.glob(os.path.join(US100, "*.csv")):
        sy = os.path.basename(f)[:-4]
        if sy in ("SPY", "QQQ"): continue
        d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[d.close > 0]; Cd[sy] = d.adjclose; Od[sy] = d.open * d.adjclose / d.close
    C = pd.DataFrame(Cd).sort_index(); C = C[C.index >= "1999-01-01"]; O = pd.DataFrame(Od).reindex(index=C.index, columns=C.columns)
    el = C.notna() & (C.notna().cumsum() >= 250)
    r = np.log(C).diff().clip(-.25, .25); mr = r.where(el).mean(1); msd = mr.rolling(60, min_periods=40).std(); ms = (mr.rolling(60, min_periods=48).sum() / (msd.shift(60) * np.sqrt(60))).values
    zd = zc(C, .25); fd = ((zd <= -1.67) & ~(zd <= -1.67).shift(1, fill_value=False)).values
    D = C.index; key = D.to_period("W-FRI"); end = pd.Series(D, index=D).groupby(key).max(); Cw = C.groupby(key).last(); Cw.index = end.reindex(Cw.index).values
    zw = zc(Cw, .6); fwk = (zw <= -1.13) & ~(zw <= -1.13).shift(1, fill_value=False); ix = np.searchsorted(D.values, fwk.index.values)
    FW = np.zeros(C.shape, bool); FW[ix] = fwk.reindex(columns=C.columns).fillna(False).values
    vol = r.rolling(60, min_periods=40).std().values
    M = dict(D=D, cols=list(C.columns), Of=O.ffill().values.astype(float), Cf=C.ffill().values.astype(float), MS=ms, EL=el.values, GATE=np.ones(len(D), bool), VOL=vol, T=len(D),
             cash=np.zeros(len(D)))
    SIG = (fd | FW) & (ms <= -1.18)[:, None] & el.values
    return M, SIG
def spy():
    d = pd.read_csv(os.path.join(IDX, "SPY.csv"), index_col=0, parse_dates=True).dropna(subset=["close"]); c = d.adjclose; o = d.open * d.adjclose / d.close
    return c, o
def trades_from(M, PL, w, mkt):
    out = []
    for r in PL[PL.taken].itertuples():
        out.append(dict(mkt=mkt, d_in=M["D"][r.d1], p_in=M["Of"][r.d1, r.j], d_out=M["D"][r.xo], p_out=M["Of"][r.xo, r.j], w=w, key=(mkt, r.j)))
    return out
def spy_tranches(MU, SIGU, c, o, w=.05, slots=5, hold=40, a=None, b=None):
    D = MU["D"]; cs = c.reindex(D).ffill(); os_ = o.reindex(D); days = np.where(SIGU.any(1))[0]; open_ = []; out = []
    for i in days:
        if a is not None and D[i] < pd.Timestamp(a): continue
        if b is not None and D[i] > pd.Timestamp(b): continue
        d1 = i + 1; ex = d1 + hold
        if ex >= len(D) or not np.isfinite(os_.iloc[d1]) or not np.isfinite(os_.iloc[ex]): continue
        open_ = [x for x in open_ if x > d1]
        if len(open_) >= slots: continue
        open_.append(ex); out.append(dict(mkt="SPY", d_in=D[d1], p_in=float(os_.iloc[d1]), d_out=D[ex], p_out=float(os_.iloc[ex]), w=w, key=("SPY", 0)))
    return out
def rsi(cc, n=2):
    dd = cc.diff(); up = dd.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean(); return 100 - 100 / (1 + up / dn)
def spy_dip(c, o, w=.25, a=None, b=None):
    r2 = rsi(c); s200 = c.rolling(200, min_periods=180).mean(); s5 = c.rolling(5).mean(); sig = ((r2 < 10) & (c > s200)).values; A = c.values; S5 = s5.values; n = len(A); out = []; i = 0
    while i < n:
        if sig[i]:
            e = i + 1
            if e >= n: break
            k = e
            while k < n and not (A[k] > S5[k]) and k - e < 10: k += 1
            if k + 1 >= n: break
            if (a is None or c.index[i] >= pd.Timestamp(a)) and (b is None or c.index[i] <= pd.Timestamp(b)):
                out.append(dict(mkt="SPY", d_in=c.index[e], p_in=float(o.iloc[e]), d_out=c.index[k + 1], p_out=float(o.iloc[k + 1]), w=w, key=("SPYdip", 0)))
            i = k + 1
        else: i += 1
    return out
MARKS = {}
def account_u(trades, start, end, side=.002):
    """one account on the joint calendar; each trade dict: d_in, p_in, d_out, p_out, w, key -> mark series in MARKS."""
    if not trades: return None
    days = set()
    for k, s in MARKS.items(): days |= set(s.loc[start:end].index)
    U = pd.DatetimeIndex(sorted(days)); rate = IRX.reindex(U, method="ffill").fillna(0).values; gap = np.r_[0, np.diff(U.values).astype("timedelta64[D]").astype(int)]
    mk = {}
    for t in trades:
        if t["key"] not in mk: mk[t["key"]] = MARKS[t["key"]].reindex(U, method="ffill").values
    ent, exo = {}, {}
    pos = {d: k for k, d in enumerate(U)}
    for n, t in enumerate(trades):
        if t["d_in"] in pos and t["d_in"] >= U[0]: ent.setdefault(pos[t["d_in"]], []).append(n)
        if t["d_out"] in pos: exo.setdefault(pos[t["d_out"]], []).append(n)
    eq = np.ones(len(U)); cash = 1.0; sh = {}
    for i in range(1, len(U)):
        cash *= 1 + rate[i] * gap[i] / 365; prev = eq[i - 1]
        for n in exo.get(i, []):
            if n in sh: cash += sh[n] * trades[n]["p_out"] * (1 - side); del sh[n]
        for n in ent.get(i, []):
            t = trades[n]; alloc = t["w"] * prev; sh[n] = alloc / (t["p_in"] * (1 + side)); cash -= alloc
        eq[i] = cash + sum(s * mk[trades[n]["key"]][i] for n, s in sh.items())
    return pd.Series(eq, index=U)
def perf_u(eq, a, b):
    x = eq.loc[a:b]; yrs = (x.index[-1] - x.index[0]).days / 365.25; cagr = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    yr = x.groupby(x.index.year).last() / x.groupby(x.index.year).first().shift(0) - 1
    ye = x.resample("YE").last(); yr = ye.pct_change(); yr.iloc[0] = ye.iloc[0] / x.iloc[0] - 1
    return dict(cagr=float(cagr), dd=dd, ratio=float(cagr / dd) if dd > 0 else np.nan, worst_year=float(yr.min()), losing_years=int((yr < 0).sum()))
def year_dd(eq, y):
    x = eq.loc[f"{y}-01-01":f"{y}-12-31"]
    return float(-(x / x.cummax() - 1).min()) if len(x) else np.nan
if __name__ == "__main__":
    out = {}
    MU, SIGU = us_market(); c_spy, o_spy = spy(); log("US panel", MU["D"][0].date(), "->", MU["D"][-1].date(), len(MU["cols"]), "stocks; US signals", int(SIGU.sum()))
    MY = yahoo(); L = library()
    for j in range(len(MY["cols"])): MARKS[("SA", j)] = pd.Series(MY["Cf"][:, j], index=MY["D"])
    for j in range(len(L["cols"])): MARKS[("SL", j)] = pd.Series(L["Cf"][:, j], index=L["D"])
    for j in range(len(MU["cols"])): MARKS[("US", j)] = pd.Series(MU["Cf"][:, j], index=MU["D"])
    MARKS[("SPY", 0)] = c_spy; MARKS[("SPYdip", 0)] = c_spy
    iU13 = int(np.searchsorted(MU["D"].values, np.datetime64("2013-01-01"))); iU04 = int(np.searchsorted(MU["D"].values, np.datetime64("2004-01-01")))
    i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01")))
    PLs = plan(MY, shadow(MY, PB.signals(), i0=I13)); PLl = plan(L, shadow(L, sig_simple(L), i0=i04))
    SHu = shadow(MU, SIGU, i0=iU13); PLu = plan(MU, SHu); SHu4 = shadow(MU, SIGU, i0=iU04); PLu4 = plan(MU, SHu4[MU["D"][SHu4.i.values] <= "2012-12-31"])
    def sa(w, era1=False):
        return trades_from(L, PLl[L["D"][PLl.i.values] <= pd.Timestamp("2012-12-31")], w, "SL") if era1 else trades_from(MY, PLs, w, "SA")
    sets = {}
    for era1 in (False, True):
        tag = "e1" if era1 else "y"; us1 = trades_from(MU, PLu4 if era1 else PLu, .05, "US"); a, b = ("2004-01-01", "2012-12-31") if era1 else ("2013-01-01", "2026-12-31")
        us2 = spy_tranches(MU, SIGU, c_spy, o_spy, a=a, b=b); dip = spy_dip(c_spy, o_spy, a=a, b=b)
        sets[tag] = {"A0 Saudi 5x5%": sa(.05, era1), "Saudi 5x7.5%": sa(.075, era1), "Saudi 5x10%": sa(.10, era1),
                     "A1 Saudi+US1": sa(.05, era1) + us1, "A2 Saudi+US2(SPY)": sa(.05, era1) + us2, "A3 Saudi+DIP": sa(.05, era1) + dip, "A4 Saudi+US1+DIP": sa(.05, era1) + us1 + dip,
                     "US1 alone": us1, "US2 alone": us2, "DIP alone": dip}
    res = {}; curves = {}
    for tag, eras in (("y", (("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"))), ("e1", (("2004-12", "2004-01-01", "2012-12-31"),))):
        start, end = eras[0][1], eras[-1][2]
        for nm, tr in sets[tag].items():
            eq = account_u(tr, start, end); curves[(tag, nm)] = eq
            for e, a, b in eras:
                o = perf_u(eq, a, b); res.setdefault(nm, {})[e] = dict(**o, trades=int(sum(1 for t in tr if a <= str(t["d_in"].date()) <= b)))
        log(f"accounts ({'2004-12, simplified Saudi rule' if tag == 'e1' else '2013-26, full Saudi rule'}):")
        for nm in sets[tag]: log(f"   {nm:20s} " + " | ".join(f"{e} {100*res[nm][e]['cagr']:+.2f}%/{100*res[nm][e]['dd']:.1f}% r{res[nm][e]['ratio']:.2f} worst yr {100*res[nm][e]['worst_year']:+.1f}% n{res[nm][e]['trades']}" for e, *_ in eras))
    # crisis drawdowns
    cr = {}
    for nm in ("A0 Saudi 5x5%", "A1 Saudi+US1", "A2 Saudi+US2(SPY)", "A3 Saudi+DIP", "A4 Saudi+US1+DIP", "Saudi 5x10%"):
        cr[nm] = {str(y): year_dd(curves[("e1" if y <= 2012 else "y", nm)], y) for y in (2006, 2008, 2015, 2020, 2022)}
    log("drawdown inside crisis years:", json.dumps({k: {y: round(100 * v, 1) for y, v in d.items()} for k, d in cr.items()}))
    # decision
    def scaled_growth(e, dd):
        pts = sorted([(res[n][e]["dd"], res[n][e]["cagr"]) for n in ("A0 Saudi 5x5%", "Saudi 5x7.5%", "Saudi 5x10%")])
        (d1, g1), (d2, g2), (d3, g3) = pts
        if dd <= d2: return g1 + (g2 - g1) * (dd - d1) / (d2 - d1) if d2 != d1 else g1
        return g2 + (g3 - g2) * (dd - d2) / (d3 - d2) if d3 != d2 else g3
    dec = {}
    for nm in ("A1 Saudi+US1", "A2 Saudi+US2(SPY)", "A3 Saudi+DIP", "A4 Saudi+US1+DIP"):
        k1 = all(res[nm][e]["ratio"] > res["A0 Saudi 5x5%"][e]["ratio"] for e in ("2013-19", "2020-26"))
        k2 = all(res[nm][e]["cagr"] > scaled_growth(e, res[nm][e]["dd"]) for e in ("2013-19", "2020-26"))
        k3 = res[nm]["2004-12"]["ratio"] >= res["A0 Saudi 5x5%"]["2004-12"]["ratio"]
        dec[nm] = dict(ratio_both=k1, beats_scaling=k2, era1=k3, passes=bool(k1 and k2 and k3),
                       scaled_saudi_same_dd={e: scaled_growth(e, res[nm][e]["dd"]) for e in ("2013-19", "2020-26")})
    log("decision:", json.dumps(dec, default=float))
    # monthly correlation of the Saudi plan with the sleeves (2013-26)
    m = {nm: curves[("y", nm)].resample("ME").last().pct_change() for nm in ("A0 Saudi 5x5%", "US1 alone", "US2 alone", "DIP alone")}
    corr = pd.DataFrame(m).corr().round(2); log("monthly return correlation 2013-26:\n" + corr.to_string())
    out = dict(results=res, crisis=cr, decision=dec, corr=corr.to_dict())
    json.dump(out, open("r79_results.json", "w"), indent=1, default=float); log("done")
