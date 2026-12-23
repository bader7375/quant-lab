"""Round 106: how good is the ranker, year by year? IC = daily rank correlation of the score with the next 20 sessions' return (from the next open)
among liquid stocks (SAR 3m+); top10% = 20-session return of the best tenth minus the average liquid stock. long = trained since 2002, short = since 2011."""
import os, sys, numpy as np, pandas as pd, prep106 as PR
OUT = PR.OUT; P = PR.library_prep(); d = P["dates"]; Of = P["Of"]; T, N = Of.shape
def fwd(h):
    x = np.full((T, N), np.nan); x[:T - h - 1] = Of[1 + h:] / Of[1:T - h] - 1; return np.where(np.isfinite(P["Cl"]), np.clip(x, -.6, 1.5), np.nan)
def stats(pct, h=20):
    R = fwd(h); ok = P["elig"] & np.isfinite(pct) & np.isfinite(R); a = pd.DataFrame(np.where(ok, pct, np.nan), index=d).rank(axis=1); b = pd.DataFrame(np.where(ok, R, np.nan), index=d).rank(axis=1)
    a = a.sub(a.mean(axis=1), axis=0); b = b.sub(b.mean(axis=1), axis=0); ic = (a * b).sum(axis=1) / np.sqrt((a ** 2).sum(axis=1) * (b ** 2).sum(axis=1)); n = ok.sum(1); ic = ic.where(n >= 20)
    Rm = np.where(ok, R, np.nan); m = np.nanmean(Rm, axis=1); q = pd.DataFrame(np.where(ok, pct, np.nan), index=d).rank(axis=1, pct=True).values
    dec = {k: pd.Series(np.nanmean(np.where((q > k / 10) & (q <= (k + 1) / 10), Rm, np.nan), axis=1) - m, index=d).where(n >= 20) for k in range(10)}
    return ic, dec
ER = [("2004-08", "2004-01-01", "2008-12-31"), ("2009-12", "2009-01-01", "2012-12-31"), ("2013-16", "2013-01-01", "2016-12-31"), ("2017-19", "2017-01-01", "2019-12-31"), ("2013-19", "2013-01-01", "2019-12-31")]
if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore"); out = {}
    for nm in sys.argv[1:] or ["long", "short"]:
        pct = PR.add_rank(P, pd.read_parquet(f"{OUT}/rank_{nm}.parquet")); ic, dec = stats(pct); out[nm] = ic
        print(f"== {nm}")
        for lab, a, b in ER:
            x = ic.loc[a:b].dropna()
            if len(x) < 100: continue
            m = x.groupby(x.index.to_period("M")).mean(); print(f"  {lab}: IC {x.mean():+.4f} (monthly t {m.mean() / m.std() * np.sqrt(len(m)):.1f}) | 20-session excess by tenth, worst to best: " + " ".join(f"{dec[k].loc[a:b].mean()*100:+.2f}" for k in range(10)))
        print("  by year:", {int(y): round(float(v), 3) for y, v in ic.dropna().groupby(ic.dropna().index.year).mean().items()})
    if len(out) == 2:
        a, b = list(out); x = (out[a] - out[b]).dropna(); m = x.iloc[::20]; print(f"{a} minus {b}: {x.mean():+.4f}, over separate 20-day blocks t {m.mean() / m.std() * np.sqrt(len(m)):.1f}")
