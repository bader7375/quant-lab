# Round 93 plan: more signals, less risk, high reward - a swing for 2004-2026 (written 2026-12-14, before any test run)

## Why
The user: "now you have bigger data do a round to improve or find something. I want more signals + less risk high reward swing
trades." Round 92 showed the price part of the swing works in 2004-2012 but falls hard in crashes (21% in 2008) and leans on a few
big rebounds. The live gates (ML rank, market model, profit check) make the paper swing safer in 2013-26 but cut its signals in half,
and they cannot be tested before 2013. This round looks for a price-only swing that has more signals than the paper swing, falls
less, and earns more, using 16 design years with two crashes in them.

## Baselines
- **A, the price-only swing** (round 78 rule without its gates): first close at or below stretch Z -2.5 in storm or deep weather,
  one buy a day, most volatile first, 12 positions of 2.1% (4.2% in deep weather), sell at the open after the first close with
  stretch Z at 0 or above, or after 40 sessions.
- **B, the paper swing** (the same rule with the live gates; what the terminal runs on paper). It exists from 2013.

## Data and years
- Design years: **D1 = 2004-2012** (the Tadawul library, round 92's panel) and **D2 = 2013-2019** (the live Saudi panel, Yahoo; every
  account stops reading at 2019-12-31). A choice is made only from these.
- Confirm: **2020-2026**, opened once for the chosen rule, with a check on **2023-2026**.
- Not untouched, stated now: round 78 and round 92 ran A and B in 2020-26, and round 92 showed 2020-26 numbers for some single
  changes of A (line -2.25, sell at -0.5 / +0.5, 30 / 60 sessions, 2 buys a day, 8 / 16 slots). The selection below reads design
  years only.
- Every account: signals at the close, trades at the next open, 0.4% round trip, idle money earning nothing (shown with interest
  for 2013-26 as information), no borrowing (at most 100% invested), growth per calendar year.

## The changes tested (each on top of A; every one reported)
1. More signals: **1a** weekly crosses too (first weekly close at or below -2.08); **1b** liquidity bar SAR 1m instead of 3m;
   **1c** storm line -2.25 (deep stays -2.5); **1d** calm-weather dips in an uptrend (calm or clouds weather, the stock up over the
   year that ends 20 sessions back and the market above its 200-session average; half size, sell at -1.0 or after 20 sessions).
2. Spread the risk: **2a** 2 buys a day, 24 positions of half the size; **2b** 3 buys a day, 36 positions of a third.
3. Crash brakes: **3a** deep-weather buys only while the market has turned (round 47's window: the equal-weight market bounced 4%
   off its 20-session low within the last 20 sessions, after being 10% below its 1-year high); **3b** every buy only in that window;
   **3c** no buy after a 10-session market fall of 10% or more; **3d** no double size in deep weather.
4. Trade protection: **4a** sell at the next open after a close 25% or more below the buy; **4b** equal risk (size times the
   median volatility over the stock's volatility, between half and double).
5. Stock choice without the ML rank: **5a** buy only when the stock's own fall is at least 1.5 units more than the market's move
   explains (round 79's stock-specific stretch).
6. The sale: **6a** sell at stretch Z -0.5; **6b** sell at +0.5.

## How the rule is chosen (design years only)
- Return per drawdown = growth a year / worst drawdown. For each rule, rel = its return per drawdown / A's, in D1 and in D2.
- Step 1: run the 15 single changes. A change is kept if in both D1 and D2 its rel is at least 1 and its trades a year are at least
  90% of A's, or if in both it adds at least 20% more trades with rel at least 0.9.
- Step 2: every combination of 1 to 3 kept changes, at most one from each group, plus A itself. Eligible: trades a year at least A's
  in D1 and at least 1.5 times B's in D2. Chosen: the eligible rule with the highest smaller-of-the-two rel (A wins ties).
- Step 3, size: the chosen rule's sizes times k = 0.5, 0.75, 1, 1.25, 1.5, 1.75 or 2: the largest k whose worst drawdown is at
  most A's in D1 and at most B's in D2, and whose most-invested level stays at or under 100%.

## The confirm test (2020-2026, once)
**PASS** = against B (the paper swing), in 2020-26 AND in 2023-26: more trades a year, worst drawdown not higher, growth a year not
lower. Also reported against A and the two live-plan shapes (gated, from the terminal's books).
Then, for the chosen rule in every period: 0.8% costs; one session late; neighbouring settings (each of its settings one step
either way: lines 0.25, sale level 0.5, 30 / 60 sessions, buys a day 1 more and 1 less, slots a quarter more and less, k 0.25,
window bounce 3% / 5%, stop 20% / 30%, fall brake 8% / 12%, the stock-specific bar 1.0 / 2.0, liquidity bar 2m / 4m, whichever it
uses); random picks (same days, sizes and holding times, 200 draws). A truncation test at six cut dates in 2004-2012 and four in
2013-2026: everything known at the cut must equal the full run.

## The bias, stated now
- Many rules are tried; picking the best of them flatters it. Requiring both design eras and a separate confirm limits that, but the
  confirm years are not untouched (above).
- Survivorship in 2004-2012 (only companies listed in 2020).
- Price-only rules are judged against a gated rule (B) in the recent years: a fair question ("better than what I have?"), but B's
  gates cannot be tested before 2013.

## What follows
Nothing live changes. Every rule run here can go into the strategy book for the user to study. Only a PASS would be offered as a
better swing; anything else is reported as tested and not better.
