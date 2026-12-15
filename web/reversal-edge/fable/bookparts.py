"""Parts of the strategy book shared by the Saudi book (strategies.py) and the US book (strategies_us.py): the account numbers by
period, the flat signal list, the pick evidence, the weekly curve and the calendar years. Pure functions of a Book and its rows.
A signal row: (i signal close, j stock, act, d1 buy open, entry, xo sale open or None, sale price, net result, why, size)."""
import numpy as np, pandas as pd
import swingbook as SBk
R = lambda x, n=4: None if x is None or not np.isfinite(x) else round(float(x), n)


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return None
    yrs = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    return dict(g=R(g, 4), dd=R(dd, 4), ratio=R(g / dd, 2) if dd > 0 else None)


def pack(B, rows, kind, Z=None):
    """rows -> the flat signal list (FIELDS), oldest first. Z: the measure shown for each signal (default: the stretch Z)."""
    d = B.dates; wx = SBk.prep(B)["wx"]; Z = SBk.prep(B)["Z"] if Z is None else Z; T = B.T; out = []; ymd = lambda k: int(d[k].strftime("%Y%m%d")) if k is not None and k < T else 0
    prev_i, k = None, 0
    for i, j, act, d1, e, xo, xp, net, why, w in sorted(rows, key=lambda r: (r[0], -np.nan_to_num(B.VOL[r[0], r[1]], nan=-9))):
        k = k + 1 if i == prev_i else 1; prev_i = i
        out += [ymd(i), str(B.cols[j]), R(Z[i, j], 2), int(wx[i]), int(kind(i, j)), int(act), ymd(d1), R(e, 3), ymd(xo), R(xp, 3), R(net, 4),
                int(min(xo if xo is not None else T, T) - d1) if d1 < T else 0, int(why), R(w, 4), int(k)]
    return out


def pick_evidence(B, rows, pers):
    """on days with two or more signals: what the most volatile signal and the second did under the strategy's own sale (bought or
    not), against a random signal of the same day (the day's average) - the evidence behind "most volatile first"."""
    d = B.dates; by = {}
    for r in rows: by.setdefault(r[0], []).append(r)
    out = {}
    for p, (a, b) in pers.items():
        ia, ib = np.datetime64(a), np.datetime64(b); g1, g2, av, aw = [], [], [], []
        for i, rs in by.items():
            if len(rs) < 2 or not (ia <= d[i].to_datetime64() <= ib) or any(r[5] is None or r[7] is None for r in rs): continue
            rs = sorted(rs, key=lambda r: -np.nan_to_num(B.VOL[r[0], r[1]], nan=-9)); g1.append(rs[0][7]); g2.append(rs[1][7])
            av.append(float(np.mean([r[7] for r in rs]))); aw.append(float(np.mean([r[7] > 0 for r in rs])))
        f = lambda v: dict(avg=R(np.mean(v), 4), win=R(np.mean([x > 0 for x in v]), 3)) if v else None
        out[p] = dict(days=len(g1), first=f(g1), second=f(g2), random=dict(avg=R(np.mean(av), 4), win=R(np.mean(aw), 3)) if av else None,
                      gain=R(np.mean(g1) - np.mean(av), 4) if av else None, better=R(np.mean([x > y for x, y in zip(g1, av)]), 3) if av else None)
    return out


def stats(B, rows, eq0, eqi, pers):
    d = B.dates; out = {}
    for p, (a, b) in pers.items():
        ia, ib = np.datetime64(a), np.datetime64(b); bt = [r for r in rows if r[2] == 1 and r[3] < B.T and ia <= d[r[3]].to_datetime64() <= ib]
        done = [r[7] for r in bt if r[5] is not None and r[7] is not None]; yrs = (min(pd.Timestamp(b), d[-1]) - pd.Timestamp(a)).days / 365.25
        sig = [r for r in rows if ia <= d[r[0]].to_datetime64() <= ib]
        o = dict(signals=len(sig), signals_py=R(len(sig) / yrs, 1), trades=len(bt), py=R(len(bt) / yrs, 1), win=R(np.mean([x > 0 for x in done]), 3) if done else None,
                 avg=R(np.mean(done), 4) if done else None, worst=R(min(done), 4) if done else None, held=R(np.mean([r[5] - r[3] for r in bt if r[5] is not None]), 0) if done else None)
        skipped = [r[7] for r in sig if r[2] != 1 and r[7] is not None and r[5] is not None]
        o.update(skip_avg=R(np.mean(skipped), 4) if skipped else None, skip_win=R(np.mean([x > 0 for x in skipped]), 3) if skipped else None)
        pf = perf(eq0, a, b); pi = perf(eqi, a, b) if eqi is not None else None
        if pf: o.update(g=pf["g"], dd=pf["dd"], ratio=pf["ratio"])
        if pi: o.update(gi=pi["g"], ddi=pi["dd"])
        out[p] = o
    return out


def curve(eq, start, week="W-THU"):
    x = eq.loc[start:]; w = x.groupby(x.index.to_period(week)).last(); w = w / x.iloc[0]
    return dict(d=[int(p.end_time.strftime("%Y%m%d")) for p in w.index], v=[R(v, 4) for v in w.values])


def years(B, rows, eq0, start):
    x = eq0.loc[start:]; y = x.groupby(x.index.year).last(); prev = pd.concat([pd.Series([x.iloc[0]], index=[y.index[0] - 1]), y]).shift(1).dropna()
    ch = (y / prev.reindex(y.index) - 1); d = B.dates
    n = pd.Series([d[r[3]].year for r in rows if r[2] == 1 and r[3] < B.T]).value_counts() if any(r[2] == 1 and r[3] < B.T for r in rows) else pd.Series(dtype=int)
    return {int(k): [int(n.get(k, 0)), R(v, 4)] for k, v in ch.items()}
