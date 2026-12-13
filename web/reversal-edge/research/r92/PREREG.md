# Round 92 plan: the live plan's price part and the Fable swing on 2004-2012 (written 2026-12-13, before any test run)

Numbered 92 because the live research session already used 85-91 on its own branch.

## Why
The user uploaded the 2001-2020 Tadawul file ("I have sourse of old data") and said yes to: test the price part of the live plan and
the Fable swing on 2004-2012, with the usual stress tests, every variant reported, nothing live changes. Every rule here was built on
2013-19 and checked on 2020-26. 2004-2012 holds the 2006 crash (the index lost more than half) and 2008: a hard test for rules
that buy falling stocks.

## The data
- 2004-2012: the cleaned library (`tadawul/library`, CLEANING.md), built by `tadawul/library.py` `panel(start 2001-01-01, end
  2012-12-31)` with the round 27 rules the live panel uses (eligible = 120+ sessions and a 60-session median value traded of SAR 3m+),
  all 199 stocks, 4180 cut at its two unadjusted 2005 events. Nothing after 2012-12-31 is read. 2002-2003 is warm-up only (no buys
  before 2004-01-01). Weekly bars end on the last session of each Friday-Thursday week (right for the 6-day weeks until 2006 and the
  5-day weeks after).
- 2013-2026, for comparison: the live Saudi panel (Yahoo prices, the work folder the daily pipeline builds), the same three rules,
  the same way, to the last close in that folder.

## The three rules (price parts only)
ML rank, market model and the profit check need data that starts in 2013, so they are off in every period, the recent years
included. Signals at the close, trades at the next open, 0.4% round trip, idle money earning nothing (the strictest case is the
main case here), each buy sized on the account value at the previous close.
1. **Bader strategy's shape** (the live plan until 2 Dec; round 72's A0): first close with stretch Z at or below -2.62, or first
   weekly close with weekly Z at or below -2.08, market momentum at or below -1.18; 5 slots of 5%, most volatile first; sell at the
   open 40 sessions after the buy; no stop.
2. **Strategy A's shape** (live since 3 Dec): lines -2.22 and -1.87; 10 slots of 2.5%; at most 2 new buys a day; the rest as 1.
3. **Fable swing** (round 78 rule): first close at or below -2.5 in storm or deep weather (market momentum at or below -1.18; deep at
   or below -2.53); one buy a day, most volatile first; up to 12 positions of 2.1%, 4.2% in deep weather; sell at the open after the
   first close with stretch Z at 0 or above, or after 40 sessions.

## What is reported (every number, failures included)
Periods: **2004-12** (the test), its parts 2004-06, 2007-09, 2010-12; and 2013-19, 2020-26, 2023-26, 2013-26 for comparison.
For each rule and period: growth a year, worst drawdown, return per drawdown, worst year; trades (a year, winners, average, worst,
sessions held).
- Benchmarks: (a) the equal-weight basket of the liquid stocks, held throughout (owning the market); (b) random picks: each rule's
  own buy days, sizes and holding times, but a random liquid stock not already held instead of the signalled one, 200 draws,
  fixed seed.
- Stress, every rule and period: 0.8% round trip; one session late on every buy and sale; neighbouring settings:
  Bader shape: daily line -2.37 / -2.87; weekly line -1.83 / -2.33; market gate -0.93 / -1.43; hold 30 / 50.
  Strategy A shape: daily line -1.97 / -2.47; weekly line -1.62 / -2.12; market gate -0.93 / -1.43; hold 30 / 50.
  Swing: line -2.25 / -2.75; sell at -0.5 / +0.5; at most 30 / 60 sessions; 2 buys a day; 8 slots of 3.1% / 16 slots of 1.6%
  (same total, doubled in deep weather).
- Every sell-off in 2004-12 (the market-momentum episodes): each rule's account result.
- Trades whose buy or sale used the close because the file has no open that day.

## Pass rules for each rule on 2004-12 (fixed now)
1. Makes money: growth a year above 0.
2. Picks beat chance: growth above at least 90% of the 200 random-pick draws.
3. Holds in the parts: growth above 0 in at least 2 of 2004-06, 2007-09, 2010-12.
4. Survives stress: growth above 0 with 0.8% costs, and one session late, and in at least three quarters of its neighbouring settings.
5. Not far worse than recent years: return per drawdown at least half of the same rule's 2013-26 figure (if that figure is 0 or
   below, 2004-12 only needs to be above it).
**HOLDS** = all five. **HOLDS WITH A WEAKNESS** = 1 and 4 pass and exactly one of 2, 3, 5 fails. **DOES NOT HOLD** = anything else.
Also reported, without a verdict: the order of the three on return per drawdown in 2004-12 against 2013-26; whether Strategy A's
shape beats Bader's shape in 2004-12 on growth and on return per drawdown; whether the swing keeps the smaller drawdown.

## No look-ahead: the truncation test
Six cut dates, each the last session of its week, at or before 2005-06-30, 2006-03-31, 2008-06-30, 2008-11-30, 2011-08-31,
2012-06-30. For each, the panel is rebuilt from the file with data up to the cut only and the three rules run again. Pass = every
signal up to the cut, every buy and sale up to the cut, and the orders for the open after the cut are identical to the full run's.
(An order that the full data shows could not be filled, because the stock did not trade that morning, is listed, not counted as a
failure.) This is also the replay check: following the rules' output day by day gives the tested trades.

## The bias, stated now
- **Survivorship**: the file holds only companies still listed in 2020. Companies that collapsed and left are missing, and their
  falls would have triggered buys. This flatters every rule here and the random picks too; the basket as well.
- **Price parts only**: the live plan's three other gates cannot be tested before 2013. A pass says the price part works in other
  years; it does not test the gates.
- **Not fully unseen**: rounds 27-40 used these years for single-trade checks (for example, stretch Z alone earned +3.7% per 20-day
  trade here, price-only). The account rules (slots, sizes, the swing's exit, Strategy A's lines) were never run on them.
- A different market: a 10% daily limit, 6-day weeks until 2006, far fewer liquid stocks (a median of 58 a day in 2004, 127 in
  2012).

## What follows
Nothing live changes. The verdicts say how far the price part of each rule can be trusted outside the years it was built on.
