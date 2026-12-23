"""Exploration D: where the leaders' return and falls come from. A plain basket (all stocks with rank >= .9, equal weights, rebuilt each day,
bought at the next open, 5-day average holding) by weather and by market trend; design years only."""
import numpy as np, pandas as pd, explore106c as C
P, d, el, wx = C.P, C.d, C.el, C.wx; Of = P["Of"]; T = len(d)
R1 = np.full(Of.shape, np.nan); R1[:-2] = Of[2:] / Of[1:-1] - 1                        # open(t+1) -> open(t+2): what a signal at close t earns first
R1 = np.where(np.isfinite(P["Cl"]), np.clip(R1, -.3, .3), np.nan)
def basket(q, lo, hold=5):
    m = (el & (q >= lo)).astype(float); w = pd.DataFrame(m).rolling(hold, min_periods=1).mean().values; w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); w[m.sum(1) == 0] = 0
    return pd.Series(np.nansum(w * np.nan_to_num(R1), axis=1), index=d)
A = basket(C.Q["pred"], .9); M = basket(np.where(el, 1., -1), .5, 1); ix = P["idx"].values; up = ix > pd.Series(ix).rolling(200, min_periods=160).mean().values
era = [("04-08", "2004", "2008"), ("09-12", "2009", "2012"), ("13-16", "2013", "2016"), ("17-19", "2017", "2019")]
print("yearly return if every day were like this (before costs) / yearly volatility / share of days")
for lab, mask in [("calm", wx == 0), ("clouds", wx == 1), ("storm", wx == 2), ("deep", wx == 3), ("calm, index above 200", (wx == 0) & up), ("calm, index below 200", (wx == 0) & ~up), ("clouds, above", (wx == 1) & up), ("clouds, below", (wx == 1) & ~up), ("storm+, above", (wx >= 2) & up), ("storm+, below", (wx >= 2) & ~up)]:
    o = f"{lab:24s}"
    for e, a, b in era:
        m = mask & (d >= a) & (d <= b + "-12-31"); x = A[m]; y = M[m]; o += f" | {e} lead {x.mean()*25000:+6.0f}% v{x.std()*1581:3.0f} mkt {y.mean()*25000:+6.0f}% {m.sum()/max(1,((d>=a)&(d<=b+'-12-31')).sum())*100:3.0f}%"
    print(o)
