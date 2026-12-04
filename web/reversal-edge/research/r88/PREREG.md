# Round 88 plan (written 2026-12-04 before any result): less risk, more reward, more signals - all three at once
The user (2026-12-04, after the loop summary): "I want to risk less, more reward, more signals."
Rounds 77-87 found that each change that added signals or reward also added risk. Round 84 showed the plan's unused supply: the
shadow book had 442 signals in 2013-26 (79% winners, +14.8% each), the 5 slots took 69 (+9.0% each), mostly from the first day of a
sell-off. This round asks whether more, smaller positions - spread over the days of a sell-off - can meet all three goals at one size.

## The goal as a test (fixed now)
Live reference (5 x 5%): 2013-19 +3.10% a year, worst drawdown 6.6%, 33 trades; 2020-26 +5.22%, 4.9%, 39; 2004-12 (simplified rule,
terminal library) +5.62%, 19.1%, 58.
Each candidate gets ONE position size, set on 2013-19 alone so that its 2013-19 worst drawdown is 6.0% (less than live's 6.6%), found
by search between 0.5% and 15%. At that size it must, in 2013-19, 2020-26 AND 2004-12:
  (a) risk less: a lower worst drawdown than live, (b) more reward: higher yearly growth than live, (c) more signals: more trades.

## Candidates (everything else live: the Z score signal and gates, most volatile first, hold 40, costs, T-bill on idle money)
- G1: 10 slots.                                  Neighbours: 8 and 15 slots.
- G2: 10 slots, at most 2 new buys a day.        Neighbours: 1 and 3 buys a day (10 slots).
- G3: G2 plus slightly wider stretch-Z lines: the 3% quantile of liquid stock-days (daily) and stock-weeks (weekly) in 2013-19,
      instead of the live 2% lines (-2.62 / -2.08), for more signals. Neighbours: the 2.5% and 4% quantiles.
  The lines are computed in the script. Check first: the 2% quantiles must come out within 0.05 of -2.62 and -2.08; if not, each line
  is the live line plus (its quantile minus the 2% quantile). The same numeric lines are used on 2004-12.
- A day's signals beyond its buy cap are skipped (the paper book still blocks that stock for 40 sessions, as live).

## Decision (fixed now). A candidate meets the goal only if all hold:
1. (a), (b) and (c) in 2013-19, 2020-26 and 2004-12, at its one size.
2. Both neighbours, each at its own size set the same way, meet (a), (b) and (c) in 2013-19 and 2020-26.
3. Noise: in 100 paired replays with round 77's revision noise, (a) and (b) hold against that replay's live in at least 70% of
   replays, in each of 2013-19 and 2020-26.
Also reported for every candidate: its size, the share of the account in stocks (average and highest), winners and average trade,
worst calendar year, and the drawdown in 2006, 2008, 2015, 2020 and 2022.
A candidate that meets the goal is offered to the user. If none does, the report shows which of the three goals each one misses,
and where. Nothing live changes in this round.
