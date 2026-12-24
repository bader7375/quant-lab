"""Round 107, step 2 (design years only): the own-reasons fall. A stock or fund that fell far more than its market explains, while the market itself is calm.
Markets: US-listed funds, Tadawul library, 24 foreign stock markets (today's large companies). Each day counts once; 0.4% a round trip."""
import lib107 as M, numpy as np, pandas as pd, sys, os, glob, pickle
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(M.HERE, "../r72")); W = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "world")
HZ = (5, 10, 20, 40); PER = [("04-08", "2004-01-01", "2008-12-31"), ("09-13", "2009-01-01", "2013-12-31"), ("14-19", "2014-01-01", "2019-12-31")]


def load(mk):
    if mk == "funds": P = M.panel(M.EQ); return P["C"], P["O"], P["elig"]
    if mk == "saudi": PN = pickle.load(open(os.path.join(os.environ["RE_WORK"], "r106/panel.pkl"), "rb")); C = PN["C"].loc[:M.CUT]; al = lambda x: x.reindex(index=C.index, columns=C.columns); return C, al(PN["O"]), al(PN["elig"]).fillna(False).astype(bool)
    import wpanel; f = [d for d in glob.glob(f"{W}/*/{mk}") + glob.glob(f"{W}/{mk}") if os.path.isdir(d)]; P = wpanel.panel(f[0]); C = P["C"].loc[:M.CUT]; return C, P["O"].reindex(C.index), P["elig"].reindex(C.index)


def readings(C, el):
    r = np.log(C.where(C > 0)).diff().clip(-.25, .25); m = r.where(el).mean(1); sd = m.rolling(60, min_periods=40).std(); MS = m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60))
    v = m.rolling(120, min_periods=80).var(); b = r.rolling(120, min_periods=80).cov(m).div(v, axis=0).shift(1).clip(-1, 3); e = r - b.mul(m, axis=0); es = e.rolling(60, min_periods=40).std()
    return r, m, MS, {k: e.rolling(k, min_periods=int(.8 * k)).sum() / (es.shift(k) * np.sqrt(k)) for k in (5, 10, 20, 60)}


def one(mk):
    C, O, el = load(mk); el = el & (C.index >= "2004-01-01")[:, None]; r, m, MS, Z = readings(C, el); O = O.where(O > 0, C); up = C > C.rolling(200, min_periods=150).mean(); F = {h: M.fwd(O, h) for h in HZ}; base = {h: F[h].where(el).mean(1) for h in HZ}
    cal = (MS > -.59).values[:, None]; sigs = {f"r{k}<{x}": Z[k] <= x for k in (5, 10, 20, 60) for x in (-2, -3)}; sigs["r20<-2.5"] = Z[20] <= -2.5; out = []
    for sn, sm in (("calm", cal), ("calm+up", cal & up.values), ("calm+down", cal & ~up.values), ("not calm", ~cal)):
        for k, s in sigs.items():
            mk_ = s & el & sm; n = mk_.values.sum(); row = dict(market=mk, state=sn, sig=k, n=n)
            for h in HZ:
                d = M.daily(mk_, F[h]); x = d - base[h].reindex(d.index); row[f"a{h}"] = d.mean(); row[f"x{h}"] = x.mean(); q = x.groupby(x.index.to_period("M")); w = q.size(); row[f"t{h}"] = x.mean() / (np.sqrt((w ** 2 * (q.mean() - x.mean()) ** 2).sum()) / w.sum()) if len(x) > 30 else np.nan
                for pn, a, b in PER: row[f"x{h}_{pn}"] = x.loc[a:b].mean() if len(x.loc[a:b]) > 8 else np.nan
            row["days"] = len(d) / 16; out.append(row)
    return out


if __name__ == "__main__":
    mks = sys.argv[1:] or ["funds", "saudi"]
    with ProcessPoolExecutor(4) as ex: R = pd.DataFrame([x for y in ex.map(one, mks) for x in y])
    R.to_pickle(os.path.join(os.path.dirname(M.DATA), "resid_" + ("_".join(mks) if len(mks) < 4 else "world") + ".pkl"))
    if len(mks) < 4:
        for mk in mks:
            print("==", mk, "| after costs, then above the market's average the same days (t), by holding time | above the market at 20 sessions by era")
            for _, x in R[R.market == mk].iterrows(): print(f"{x.state:10s} {x.sig:9s} " + " ".join(f"{100*x[f'a{h}']:+5.2f}/{100*x[f'x{h}']:+5.2f}({x[f't{h}']:+4.1f})" for h in HZ) + f" | {x.days:4.0f} days/y {x.n/16:5.0f} sig/y | " + " ".join(f"{100*x[f'x20_{p[0]}']:+5.2f}" for p in PER))
