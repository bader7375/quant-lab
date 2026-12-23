"""Exploration I (design years): on which session of the week to decide. "First session of a week" is known at its own close (the session before
belongs to an earlier week); "last session" is not (a holiday can cut the week). Weeks: Saturday-Wednesday before 29 June 2013, Sunday-Thursday after."""
import numpy as np, pandas as pd, explore106c as C, explore106e as E, explore106h as H
P, d = C.P, C.d; A, L, show = E.A, E.L, E.show; OUT = H.OUT
wk = np.where(d < pd.Timestamp("2013-06-29"), pd.PeriodIndex(d, freq="W-WED").astype(str), pd.PeriodIndex(d, freq="W-THU").astype(str))
pos = pd.Series(1, index=range(len(d))).groupby(wk).cumcount().values                    # 0 = first session of its week
if __name__ == "__main__":
    for n, w in ((10, "10 x 7.5%"), (15, "15 x 5%")):
        for k, nm in enumerate(("first", "second", "third", "fourth", "fifth")): show(f"{w}: decide at the {nm} close of the week", [A(), L(.75, n=n, out=OUT, when=pos == k)])
        show(f"{w}: decide at the last close of the week", [A(), L(.75, n=n, out=OUT)])
        show(f"{w}: decide every day", [A(), L(.75, n=n, out=OUT, when=np.ones(len(d), bool))])
    print("-- every second week, first session"); two = (pos == 0) & (pd.factorize(wk)[0] % 2 == 0); show("10 x 7.5%, every 2 weeks (even)", [A(), L(.75, n=10, out=OUT, when=two)]); two = (pos == 0) & (pd.factorize(wk)[0] % 2 == 1); show("10 x 7.5%, every 2 weeks (odd)", [A(), L(.75, n=10, out=OUT, when=two)])
