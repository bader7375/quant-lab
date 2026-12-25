"""Round 126: the bounce after the end of the tax year, in three more countries, prices only (the copy of round 125, unchanged but for dates and costs).
python3 tax126.py count            how many funds, repaired prices (no result)
python3 tax126.py design           turns to 2019, all three countries (step 1)
R126_OPEN=1 python3 tax126.py exam <country>    turns 2020-2026, once, only for a country whose step 1 holds"""
import os, sys, json, glob, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r125")); import old125 as O
BASE = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r126"); OPEN = os.environ.get("R126_OPEN") == "1"; O.RATIO = np.log([2, 3, 4, 5, 6, 8, 10, 20, 100])      # 100: pounds and pence
C = {"au": dict(name="Australia", tax=(6, 30), side=.004, floor=.5), "uk": dict(name="Britain", tax=(4, 5), side=.006, floor=0.), "ca": dict(name="Canada", tax=(12, 31), side=.004, floor=1.)}
FIRST, NEED = 2000, 15
NOT = dict(au="APL BST BHD CTN PAF PVE 8IH AEG ASN BSN CUP CYC HFR MMA NAB SGI SOL TAL TCF TCG USF VAN VTS WEB XRF RCT PL3 IFT TLG", ca="BRE WCM-A FIG FSL HHL HTA MNS MNT CEF CEF-A CEF-U PHYS PSLV PHS SVR-C SVR-UN CIF DIV ETG ETP LIF",
    uk="GROW CLIG CIC GAMA GPE ICON TPT UTG XPP LSC PCA AT1 FTF HHV NTV NTN")      # read off the names behind the tickers, before any result: companies, exchange-traded funds, bullion, tax-free venture trusts


def load(c, told=None):
    P, A, V = {}, {}, {}; end = None if OPEN else "2020-02-10"                       # nothing after the last design turn is read
    for f in sorted(glob.glob(os.path.join(BASE, c, "*.csv"))):
        s = os.path.basename(f)[:-4]
        if s.rsplit(".", 1)[0] in NOT[c].split(): continue
        d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); d = d[d.close > 0].loc["1998-06-01":end]
        if len(d) < 260: continue
        raw = d.close; d = O.mend(d, s, told); F = d.close / raw.reindex(d.index); d["k"] = np.minimum(F, 1 / F)            # Yahoo often had British prices in other units for a year or two only: the payout share is touched only on those days
        rp = d.close.pct_change(); pay = (d.adjclose.pct_change() - rp).fillna(0) * d.k; pay[(pay < 2e-4) | (pay > .10)] = 0
        if len(d) < 260: continue
        P[s] = d.close; A[s] = (1 + rp.fillna(0) + pay).cumprod(); V[s] = d.volume
    P, A, V = [pd.DataFrame(x) for x in (P, A, V)]; k = P.notna().sum(1); days = P.index[k >= .5 * k.rolling(60, min_periods=1).median()]; return P.reindex(days), A.reindex(days), V.reindex(days)


class Data:
    def __init__(s, c, told=None):
        P, A, V = load(c, told); s.c = c; s.d = P.index; s.names = np.array(P.columns); m = P.rolling(250, min_periods=240).mean(); sd = P.rolling(250, min_periods=240).std(); s.z = ((P - m) / sd.clip(lower=1e-6)).values
        s.el = (P.notna() & (P.rolling(250, min_periods=1).count() >= 240) & (P >= C[c]["floor"]) & ((V.fillna(0) > 0).rolling(60, min_periods=40).mean() >= .8)).values & np.isfinite(s.z); s.P = P.ffill(limit=5).values; s.A = A.ffill(limit=10).values
    def last(s, day): return int(s.d.searchsorted(pd.Timestamp(day), side="right")) - 1                                                                                   # last session on or before that day


def dates(D, y, m):
    """tax date of month m in year y -> evening of the signal, the same date a year before, first session after one more month"""
    mo, da = C[D.c]["tax"]; day = lambda yy, mm: pd.Timestamp(yy, mm, min(da, pd.Timestamp(yy, mm, 1).days_in_month)); nxt = day(y + (m == 12), m % 12 + 1); return D.last(day(y, m)) - 4, D.last(day(y - 1, m)), D.last(nxt) + 1


def event(D, y, m, late=0, side=None, everyone=False, rng=None, n=None):
    side = C[D.c]["side"] if side is None else side; t, p0, b = dates(D, y, m); a = t + 1 + late; b += late
    if p0 < 0 or t < 250 or b >= len(D.d): return None
    al = np.flatnonzero(D.el[t] & np.isfinite(D.P[p0])); c = al if everyone or rng is not None else al[D.P[t, al] < D.P[p0, al]]
    if len(al) < NEED: return None
    k = len(al) if everyone else int(np.clip(round(.3 * len(al)), 8, 40)); q = rng.choice(al, min(n, len(al)), replace=False) if rng is not None else c[np.argsort(D.z[t, c], kind="stable")][:k]; r = lambda q: pd.DataFrame(D.A[a:b + 1, q] / D.A[a, q]).ffill().values.mean(1) * (1 - side) / (1 + side)
    o = dict(t=D.d[t], a=D.d[a], b=D.d[b], year=y, n=len(q), can=len(al), net=0., low=0., pick=[str(x) for x in D.names[q]], all=float(r(al)[-1] - 1))
    if len(q): w = r(q); o.update(net=float(w[-1] - 1), low=float(min(0, w.min() - 1)))
    return o


def turns(D, a, b, **k): return pd.DataFrame([v for y in range(a, b + 1) for v in [event(D, y, C[D.c]["tax"][0], **k)] if v])
def others(D, a, b, **k): return pd.DataFrame([v for y in range(a, b + 1) for m in range(1, 13) if m != C[D.c]["tax"][0] for v in [event(D, y, m, **k)] if v and v["n"]])


if __name__ == "__main__":
    what = sys.argv[1]; J = os.path.join(HERE, "design126.json")
    if what == "count":
        for c in C:
            told = []; D = Data(c, told); mo = C[c]["tax"][0]; k = {}
            for y in range(FIRST, 2020):
                t, p0, b = dates(D, y, mo); k[y] = int((D.el[t] & np.isfinite(D.P[p0])).sum()) if t >= 250 and p0 >= 0 else 0
            print(C[c]["name"], len(D.names), "funds; usable on the tax evening:", k); print("   repaired:", len(told), told[:400])
        sys.exit()
    if what == "design":
        assert not OPEN; res = {}
        for c in C:
            D = Data(c); last = 2019 if c != "ca" else 2018; Y = turns(D, FIRST, last); H = others(D, FIRST, last); print(f"\n=== {C[c]['name']} (costs {200*C[c]['side']:.1f}% a round trip)"); print(f"{'turn':7s}{'bought':>12s}{'sold':>12s}{'funds':>7s}{'of':>5s}{'after costs':>13s}{'all funds':>11s}{'lowest':>9s}")
            for v in Y.itertuples(): print(f"{v.year:<7d}{str(v.a.date()):>12s}{str(v.b.date()):>12s}{v.n:7d}{v.can:5d}{100*v.net:+13.2f}{100*v.all:+11.2f}{100*v.low:+9.1f}")
            d, t = O.welch(Y.net, H.net); rel, rt = O.welch(Y.net - Y["all"], H.net - H["all"]); up = float((Y.net > 0).mean()); L1 = Y.net.mean() >= .01 and up >= .65; L2 = d > 0 and t >= 2
            print(f"after the tax year {O.say(Y)}, all usable funds {100*Y['all'].mean():+.2f}% | other eleven months {O.say(H)}, all {100*H['all'].mean():+.2f}% | difference {100*d:+.2f} points, t {t:+.1f}; of it the choice {100*rel:+.2f}, t {rt:+.1f}")
            for nm, k in {"one day later": dict(late=1), "costs 0.4%": dict(side=.002), "double costs": dict(side=2 * C[c]["side"])}.items(): print(f"   {nm:16s}" + O.say(turns(D, FIRST, last, **k)))
            print("line 1:", "HOLDS" if L1 else "FAILS", "| line 2:", "HOLDS" if L2 else "FAILS", "->", "2020-26 may be opened" if L1 and L2 else "the round ends for this country"); res[c] = dict(mean=float(Y.net.mean()), up=up, n=len(Y), worst=float(Y.net.min()), others=float(H.net.mean()), diff=[float(d), float(t)], choice=[float(rel), float(rt)], step1=bool(L1 and L2))
        json.dump(res, open(J, "w"), indent=0)
    if what == "exam":
        c = sys.argv[2]; assert OPEN and json.load(open(J))[c]["step1"], "closed"; D = Data(c); a, b = (2020, 2026) if c != "ca" else (2019, 2025); Y = turns(D, a, b); H = others(D, a, 2026); d, t = O.welch(Y.net, H.net); rng = np.random.default_rng(126); R = np.array([[event(D, v.year, C[c]["tax"][0], rng=rng, n=max(1, v.n))["net"] for v in Y.itertuples()] for _ in range(200)]).mean(1); beat = float((R < Y.net.mean()).mean())
        for v in Y.itertuples(): print(f"{v.year:<7d}{str(v.a.date()):>12s}{str(v.b.date()):>12s}{v.n:7d}{v.can:5d}{100*v.net:+13.2f}{100*v.all:+11.2f}{100*v.low:+9.1f}")
        late, dbl = turns(D, a, b, late=1), turns(D, a, b, late=1, side=2 * C[c]["side"]); L = [Y.net.mean() >= .01 and (Y.net > 0).sum() >= 5, d > 0, beat >= .9, dbl.net.mean() > 0]
        print(f"after the tax year {O.say(Y)} | other months {O.say(H)} | difference {100*d:+.2f}, t {t:+.1f} | beats {100*beat:.0f}% of 200 random choices (middle {100*np.median(R):+.2f}%) | one day later {O.say(late)} | double costs and a day late {O.say(dbl)}"); print("lines 3-6:", ["HOLDS" if x else "FAILS" for x in L])
        json.dump(dict(mean=float(Y.net.mean()), up=int((Y.net > 0).sum()), n=len(Y), worst=float(Y.net.min()), others=float(H.net.mean()), t=float(t), beat=beat, lines=[bool(x) for x in L]), open(os.path.join(HERE, f"exam126_{c}.json"), "w"), indent=0)
