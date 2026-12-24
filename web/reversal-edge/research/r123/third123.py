"""Round 123, addendum C.   R114_OPEN=1 R117_OPEN=1 python3 third123.py"""
import turn123 as T, lib114 as L, os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(L.HERE, "../r117")); import lib117 as L7


class Twins:                                                          # the same shape as turn123.Data, so that the same code buys and sells
    def __init__(s):
        Z = L7.panel(); s.Z = Z; s.d = Z["P"].index; s.names = np.array(Z["P"].columns); P = Z["P"]; s.el = L7.usable(Z).values; s.P = P.ffill().values; m = P.rolling(250, min_periods=200).mean(); sd = P.rolling(250, min_periods=200).std(); s.z = ((P - m) / sd.clip(lower=.01)).values; s.G = np.zeros(P.shape); s.Gf = s.G
        s.O = Z["O"].bfill(limit=5).ffill().values; s.A = Z["A"].ffill().values; q = s.d.to_period("M"); s.ends = np.flatnonzero(np.r_[q[1:] != q[:-1], False]); s.m = q


if __name__ == "__main__":
    assert L.OPEN and L7.OPEN; D = Twins(); Y = T.years(D); Y = Y[Y.can >= 40]; H = T.others(D); H = H[H.can >= 40]; f = lambda x: f"{100*x.mean():+.2f}% (above 0 in {(x > 0).sum()} of {len(x)}, worst {100*x.min():+.1f}%)"; x = Y.net.astype(float)
    print("C1 preferred shares and small bonds, after 0.4% costs\n" + "\n".join(f"  {y}/{str(y+1)[2:]}: {v.n} of {v.can} papers, {100*v.net:+.2f}%, all papers {100*v.allnet:+.2f}%" for y, v in Y.iterrows())); d, t = T.welch(x, H.net); last = x.loc[2019:]; print("  all turns", f(x), "| last 7", f(last), "| the other eleven months", f(H.net.astype(float)), f"| difference {100*d:+.2f} points (t {t:+.1f})"); print("C1", "HOLDS" if t >= 2 and d > 0 and last.mean() >= .01 else "FAILS")
    D = T.Data(); A = T.years(D); zz = D.z.copy(); D.z = np.vstack([zz[:1] * np.nan, zz[:-1]]); B = T.years(D); a, b = A.net.astype(float), B.net.astype(float); q = [(100 * (b - a).loc[:2018].mean()), (100 * (b - a).loc[2019:].mean())]; same = np.mean([len(set(A.pick[y]) & set(B.pick[y])) / max(1, len(A.pick[y])) for y in A.index])
    print(f"C2 gaps one session old: {100*b.loc[:2018].mean():+.2f}% and {100*b.loc[2019:].mean():+.2f}% (evening's own gaps {100*a.loc[:2018].mean():+.2f}% and {100*a.loc[2019:].mean():+.2f}%); {100*same:.0f}% of the funds the same | C2", "HOLDS" if max(map(abs, q)) < .3 else "FAILS")
    json.dump(dict(C1=dict(turns={str(k): [float(v.net), int(v.n), int(v.can)] for k, v in Y.iterrows()}, all=float(x.mean()), last=float(last.mean()), others=float(H.net.astype(float).mean()), t=float(t)), C2=dict(old=float(b.loc[:2018].mean()), new=float(b.loc[2019:].mean()), same=float(same))), open(os.path.join(L.HERE, "../r123/third123.json"), "w"), indent=0)
