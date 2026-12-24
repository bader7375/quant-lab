"""Round 114, design years only: how large may the places be?  The worst weeks of these funds, and the US pot (Rebound 100 at 1.5 size first, this book in the money it leaves free).  python3 explore114d.py"""
import books114 as B, lib114 as L, explore114c as C3, numpy as np, pandas as pd, pickle, os
row = B.row


def pot(e, i, book=None, inv=None, bl=None, start="2004-12-31", side=.002):
    """as in round 113: Rebound first, the free money in the book or in bills; money moved in or out of the book costs 0.2%."""
    e = e.loc[start:]; i = i.reindex(e.index); free = (1 - i).clip(0, 1); r = e.pct_change().fillna(0); b = bl.reindex(e.index).ffill().fillna(0); q = book.reindex(e.index).ffill().pct_change().fillna(0) if book is not None else b
    c = side * free.diff().abs().fillna(0) * (inv.reindex(e.index).ffill().fillna(0) if inv is not None else 0); return (1 + r + free.shift(1).fillna(1) * q - c).cumprod()


if __name__ == "__main__":
    assert not L.OPEN; W = B.World(); g = C3.kinds(W); bl = g("bond", "muni", "preferred"); rt = C3.bill(W.dates); vb = C3.swing(W)
    r = np.log(W.C.ffill()).diff().where(W.el.shift(1).fillna(False) & bl); k = np.log1p((np.exp(r) - 1).mean(axis=1).fillna(0)); print("usable bond-like funds a day:", {y: int((W.el & bl).loc[str(y)].sum(1).median()) for y in range(2003, 2020, 2)})
    for n in (5, 10, 20, 25, 60): q = np.expm1(k.rolling(n).sum()); w = []; z = q.copy(); [w.append((str(z.idxmin().date()), round(100 * z.min(), 1))) or z.loc[z.idxmin() - pd.Timedelta(days=90):z.idxmin() + pd.Timedelta(days=90)].__setitem__(slice(None), np.nan) for _ in range(6)]; print(f"average bond-like fund, worst {n} sessions:", w)
    R = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); lab = {1: "8 x 5% + 20 x 2.5%", 1.5: "8 x 7.5% + 20 x 3.75%", 2: "8 x 10% + 20 x 5%"}
    for sz in (1.5, 2):
        e, i, _ = R[(lab[sz], .002, 0)]; e = e.loc[:L.CUT]; i = i.loc[:L.CUT]; print(f"\nUS pot, Rebound x{sz}: rest in bills          " + B.f(pot(e, i, bl=rt)))
        for nm, kw in (("bond-like 20 x 5%", dict(w=.05)), ("bond-like 20 x 4%", dict(w=.04)), ("bond-like 20 x 3%", dict(w=.03)), ("bond-like 20 x 2.5%", dict(w=.025)), ("bond-like top tenth 30 x 3%", dict(w=.03, slots=30, buy=.9)), ("bond-like top tenth 30 x 2%", dict(w=.02, slots=30, buy=.9)), ("bond-like by swing, 30 places", dict(size=vb, slots=30))):
            s = kw.pop("size", None); x = W.engine("both", mask=bl, **kw); x.update(dict(size=s) if s is not None else {}); b, inv, t = W.go([x], rate=rt.values); print(f"  + {nm:34s} alone " + B.f(b) + "   in the pot " + B.f(pot(e, i, b, inv.iloc[:, 0], rt)) + f"   {len(t)/15:.0f} trades a year, invested {100*inv.iloc[:, 0].loc['2013':].mean():.0f}% in 13-19")
