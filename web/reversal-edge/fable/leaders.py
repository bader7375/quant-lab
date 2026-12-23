"""The Leaders book (round 106, research/r106): the calm-weather engine that works while Strategy A waits for storms.

The rule, all of it known at the close of day t:
  weather   IN only when the market is calm: market momentum above -0.59 (the terminal's own "calm" line) and the market's last 20
            sessions not worse than -1.5 units of its normal swing (the fast brake, for a crash that starts from calm weather).
  once a week, at the close of the week's fifth session (a normal Thursday), when IN:
            sell a holding the stock ranker now puts below 50%; fill the free places with the highest-ranked liquid stocks at 90% or more.
  any day   after a close with the weather OUT: everything is sold at the next open; nothing is bought until a weekly close finds it IN.
10 places of 7.5% of the account (75%), next to Strategy A's 10 places of 2.5%. Trades at the next open, 0.2% a side, idle money earns nothing.

The account engine is research/r106/multi106.py (proved against r104/trendsim.py); several engines share one account's cash."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "research", "r106")): sys.path.insert(0, _p)
import multi106 as MU

RULE = dict(slots=10, w=.075, buy=.90, sell=.50, calm=-.59, fast=-1.5, day=4, side=.002)
WEEKEND_MOVED = pd.Timestamp("2013-06-29")          # Saudi weeks: Saturday-Wednesday before this date, Sunday-Thursday from it


def week_pos(dates):
    """0 for the first session of a trading week, 1 for the second ... Known at that session's own close (it counts back, never ahead)."""
    wk = np.where(dates < WEEKEND_MOVED, pd.PeriodIndex(dates, freq="W-WED").astype(str), pd.PeriodIndex(dates, freq="W-THU").astype(str))
    return pd.Series(1, index=range(len(dates))).groupby(wk).cumcount().values


def fast(B, k=20):
    """the market's last k sessions in units of its own normal swing (market momentum uses 60)."""
    m = B.mret; sd = m.rolling(60, min_periods=40).std()
    return (m.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k))).values


def out_days(B, calm=RULE["calm"], brake=RULE["fast"]):
    """True on closes after which the book must be in cash. An unknown reading counts as out."""
    o = ~(np.nan_to_num(B.MS, nan=-9.) > calm)
    return o if brake is None else o | (np.nan_to_num(fast(B), nan=-9.) <= brake)


def among_liquid(B, score):
    """the ranker's score as a percentile among the day's liquid stocks (1 = the best of them)."""
    return pd.DataFrame(np.where(B.EL, score, np.nan)).rank(axis=1, pct=True).values


def engine(B, score=None, loss=None, when=None, out=None, **over):
    """the book as one engine for multi106.account. score: the ranker's score (default B.PCT), read as a percentile among the day's
    liquid stocks; loss: optional table of loss-making companies to leave out; when: decision days (default: the week's fifth close)."""
    r = {**RULE, **over}; q = np.nan_to_num(among_liquid(B, B.PCT if score is None else score), nan=-1.); fin = np.isfinite(B.Cl)
    when = week_pos(B.dates) == r["day"] if when is None else when; out = out_days(B, r["calm"], r["fast"]) if out is None else out
    c = B.EL & (q >= r["buy"]) & when[:, None]; x = ((q < r["sell"]) & fin & when[:, None]) | out[:, None]
    if loss is not None: c = c & ~loss; x = x | (loss & fin & when[:, None])
    return dict(cand=c, rank=q, exit=x, regime=~out, slots=r["slots"], w=r["w"], per_day=r["slots"])


def strategy_a(B, gated=True, size=.025, slots=10, zl=-2.22, wl=-1.87):
    """Strategy A exactly as the strategy book replays it (research/r99: plan_signals + the 40-session paper-trade rule), as an engine."""
    sys.path.insert(0, os.path.join(HERE, "..", "research", "r99")); av = sys.argv; sys.argv = ["r99.py"]      # r99.py runs its modes from argv: import it without any
    try: import r99
    finally: sys.argv = av
    rule = r99.rule_of("A", gated=gated, zl=zl, wl=wl); S = r99.plan_signals(B, rule)
    if not gated and B.PCT is not None: S = S & (np.nan_to_num(B.PCT, nan=-1.) >= .5)      # the library has the ranker but no market model or company accounts
    return dict(cand=r99.shadow_table(B, S), rank=np.nan_to_num(B.VOL, nan=-9e9), cap=40, slots=slots, w=size, per_day=2)


def panel(B): return dict(dates=B.dates, Of=B.Of, Cl=B.Cl, Cf=B.Cf)


def run(B, engines, start="2013-01-01", end=None, side=RULE["side"], late=0, cash=False):
    return MU.account(panel(B), engines, start=start, end=end, side=side, late=late, rate=B.rate if cash else None)
