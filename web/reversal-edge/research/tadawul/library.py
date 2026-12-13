"""The cleaned 2001-2020 Tadawul library (research/tadawul/library, made by clean_library.py from the user's upload of 2026-12-13).

  prices()      the cleaned rows: symbol, date, open, high, low, close, volume, value (SAR traded), trades
  stocks()      one row per stock: name, trading name, sector, first and last date
  events()      known breaks: 'unadjusted' (a company event the file did not adjust for), 'hole' (more than 20 days without a row),
                'after_hole' (a move beyond 25% across a hole)
  series()      one table per stock (date index; open, high, low, close, volume, value). With split=True a stock is cut into separate
                pieces at each 'unadjusted' event, so no return, stretch reading or trade spans a jump that was not a real gain or
                loss; the pieces are named 4180, 4180~2, 4180~3 and each needs its own history before it can be bought
  panel()       date x stock tables for the Fable engine, built the round 27 way (the rules the live Saudi panel uses): no trade that
                day (no close, or no volume) blanks the stock's day; a close-to-close move beyond 25% blanks that day; a missing open
                is the close; eligible = 120+ sessions of history and a 60-session median value traded of SAR 3m or more. Calendar
                rows on which almost nothing traded are dropped with a backward-looking window (none exist in 2002-2019).
  write_eng_tad(folder)  per-stock CSVs in the old eng/tad format (Date index; Open, High, Low, Close, Volume) that rounds 27-40 read.

Survivorship: the file holds only companies still listed in 2020; companies that left the market earlier are missing.
Prices: adjusted for the 2006 market-wide split and, judging by the comparison with Yahoo after 2012, for bonus shares; the two
4180 events of 2005 are the exceptions found (CLEANING.md)."""
import os, numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, "library")


def prices():
    D = pd.read_csv(os.path.join(LIB, "prices.csv.gz"), dtype={"symbol": str}, parse_dates=["date"])
    return D


def stocks():
    return pd.read_csv(os.path.join(LIB, "stocks.csv"), dtype={"symbol": str})


def events():
    return pd.read_csv(os.path.join(LIB, "events.csv"), dtype={"symbol": str}, parse_dates=["date", "prev_date"])


def series(split=True, symbols=None, start=None, end=None):
    D = prices()
    if symbols is not None: D = D[D.symbol.isin(set(symbols))]
    cut = {}
    if split:
        E = events(); E = E[E.kind == "unadjusted"]
        for s, d in zip(E.symbol, E.date): cut.setdefault(s, []).append(d)
    out = {}
    for s, g in D.groupby("symbol", sort=True):
        g = g.set_index("date").sort_index()[["open", "high", "low", "close", "volume", "value"]]
        edges = sorted(cut.get(s, []))
        parts = [g] if not edges else [g.loc[(g.index >= a) & (g.index < b)] for a, b in zip([pd.Timestamp.min] + edges, edges + [pd.Timestamp.max])]
        for k, x in enumerate(parts):
            x = x.loc[start:end] if (start or end) else x
            if len(x): out[s if k == 0 else f"{s}~{k + 1}"] = x
    return out


def panel(start="2001-01-01", end="2012-12-31", minval=3e6, min_bars=120, split=True, symbols=None):
    """-> dict(C, O, H, L, V, VAL, elig) for [start, end]; nothing after `end` is read."""
    S = series(split=split, symbols=symbols, start=start, end=end)
    idx = sorted(set().union(*[x.index for x in S.values()]))
    f = lambda k: pd.DataFrame({s: x[k] for s, x in S.items()}).reindex(idx)
    O, H, L, C, V = f("open"), f("high"), f("low"), f("close"), f("volume")
    bad = (V <= 0) | V.isna() | C.isna() | (C <= 0)
    for X in (O, H, L, C): X[bad] = np.nan
    O = O.where(O > 0)
    cnt = (~bad).sum(1); med = cnt.rolling(21, min_periods=1).median().shift(1).fillna(cnt)      # backward-looking: no future rows used
    keep = ~((cnt < .3 * med) & (med >= 5))
    O, H, L, C, V, bad = (X.loc[keep] for X in (O, H, L, C, V, bad))
    VAL = (V * C).where(~bad)
    jump = np.log(C).diff().abs() > np.log(1.25)                                                   # round 27 rule: blank a day after a 25%+ move
    for X in (O, H, L, C): X[jump] = np.nan
    no_open = O.isna() & C.notna()                                                                 # traded, but the file has no open: the close stands in
    O = O.fillna(C)
    elig = C.notna() & (C.notna().cumsum() >= min_bars) & (VAL.rolling(60, min_periods=20).median() >= minval)
    return dict(C=C, O=O, H=H, L=L, V=V.where(~bad), VAL=VAL, elig=elig, no_open=no_open, traded=C.notna(), dropped_rows=int((~keep).sum()),
                blanked_jumps=int(jump.sum().sum()))


def write_eng_tad(folder, split=False):
    os.makedirs(folder, exist_ok=True); n = 0
    for s, x in series(split=split).items():
        y = x.rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume"})[["Open", "High", "Low", "Close", "Volume"]]
        y.index.name = "Date"; y.to_csv(os.path.join(folder, f"{s}.csv")); n += 1
    return n
