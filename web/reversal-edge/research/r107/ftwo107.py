"""Round 107, step 9 (design years only): the two-weather dip book on US-listed funds. Calm: a dip in a leading fund. Afraid: a stretched fall / a dip in a lagging fund. With and without equal-risk sizes."""
import fbooks107 as FB, lib107 as M, numpy as np, pandas as pd, sys
from concurrent.futures import ProcessPoolExecutor
ER = FB.ER


def setup(u):
    x = FB.F(groups=M.EQ if u == "equity" else None); C = x.C; el = x.el; x.mom12 = (C.shift(20) / C.shift(250) - 1).where(x.liq).rank(axis=1, pct=True); x.mom6 = (C / C.shift(120) - 1).where(x.liq).rank(axis=1, pct=True)
    x.risk = lambda w, tgt: np.nan_to_num(w * np.clip(tgt / np.where(x.vol.values > 0, x.vol.values, np.nan), .1, 1.5), nan=0.); ms = np.nan_to_num(x.MS.values, nan=0.); x.calm = ms > -.59; x.fear = ~x.calm; x.r5 = (x.Z[5]).where(x.liq).rank(axis=1, pct=True); return x


def job(a):
    u, part = a; x = setup(u); Z = x.Z; out = []; lead12, lead6, lag = x.mom12 >= .8, x.mom6 >= .8, x.mom12 <= .2; every = x.mom12.notna()
    if part == 0:
        for pn, p in (("top fifth 12m", lead12), ("top fifth 6m", lead6), ("top two fifths 12m", x.mom12 >= .6)):
            for dn, d, rk in (("z5<-1.5", Z[5] <= -1.5, -Z[5]), ("z10<-1.5", Z[10] <= -1.5, -Z[10]), ("z10<-1", Z[10] <= -1, -Z[10])):
                for h in (10, 20): out.append(FB.row(f"calm {pn} {dn} hold {h}", x.go(p & d, rk, h, regime=x.calm)))
    if part == 1:
        for pn, p in (("everything", every), ("bottom fifth 12m", lag), ("bottom two fifths 12m", x.mom12 <= .4)):
            for dn, d, rk in (("z5<-1.5", Z[5] <= -1.5, -Z[5]), ("z5<-2", Z[5] <= -2, -Z[5]), ("z10<-2", Z[10] <= -2, -Z[10]), ("S<-2.22", x.S <= -2.22, -x.S)):
                for h in (10, 20): out.append(FB.row(f"fear {pn} {dn} hold {h}", x.go(p & d, rk, h, regime=x.fear)))
    if part == 2:
        for nm, c, rk, h, g in (("calm top fifth 12m z10<-1.5 h20", lead12 & (Z[10] <= -1.5), -Z[10], 20, x.calm), ("calm top fifth 12m z10<-1.5 h10", lead12 & (Z[10] <= -1.5), -Z[10], 10, x.calm), ("fear everything z5<-2 h10", every & (Z[5] <= -2), -Z[5], 10, x.fear), ("fear bottom fifth z5<-1.5 h10", lag & (Z[5] <= -1.5), -Z[5], 10, x.fear), ("fear bottom 2 fifths z5<-1.5 h20", (x.mom12 <= .4) & (Z[5] <= -1.5), -Z[5], 20, x.fear), ("any weather S<-2.62 h10", x.S <= -2.62, -x.S, 10, None)):
            for t in (.006, .01): out.append(FB.row(f"{nm}, equal risk {100*t:.1f}%", x.go(c, rk, h, regime=g, size=x.risk(.10, t))))
    return u, part, out


if __name__ == "__main__":
    jobs = [(u, p) for u in ("equity", "all") for p in (0, 1, 2)]
    with ProcessPoolExecutor(4) as ex: R = {(a, b): c for a, b, c in ex.map(job, jobs)}
    print("growth a year / worst fall; 0.4% a round trip; idle money earning nothing; 10 places of 10%\n" + " " * 52 + " ".join(f"{e[0]:>10s}" for e in ER))
    for u in ("equity", "all"):
        print("--", u, "funds")
        for p in (0, 1, 2): print("\n".join(R[(u, p)]))
