# Round 94 plan: more signals inside the paper swing's own gates (written 2026-12-14, before any test run)

## Why
Round 93: without the live gates, more signals come with weaker trades; the gates (ML rank 50%+, market model positive, not
loss-making) are what make the paper swing efficient. So this round looks for more signals while keeping the gates. The paper
swing buys at most one stock a day and holds at most 12, so on busy days it passes over gated candidates. It also tests ideas round
79 did not: weekly crosses, a looser ML bar, a price-only calm-dip layer (round 93's one keeper) and crash brakes, on the gated rule.

## Baseline
B, the paper swing (round 78 rule with the live gates; the terminal runs it on paper).

## Years
Design: **2013-2019 only** (the gates start in 2013; every account stops reading at 2019-12-31). Confirm: **2020-2026** once, with
a check on **2023-2026**. Stated now: this is a weaker design than round 93's (one era of 7 years, used for the swing in rounds
76-79 and 93), and B's 2020-26 numbers are already known (rounds 78, 92, 93). Idle money earning nothing, 0.4% round trip, at most
100% invested, growth per calendar year.

## The changes (each on top of B; every one reported)
- More signals: **g3** weekly crosses too (first weekly close at or below -2.08, gated); **g4** ML rank bar 40% instead of 50%;
  **g5** a price-only calm-dip layer (round 93's 1d: calm or clouds weather, the stock and the market in an uptrend; half size, sell
  at -1.0 or after 20 sessions; these buys skip the gates, storm and deep buys keep them); **g6** storm line -2.25.
- Spread: **g1** 2 buys a day, 24 positions of half size; **g2** 3 buys a day, 36 positions of a third.
- Brakes: **g7** no double size in deep weather; **g8** no buy after a 10-session market fall of 10% or more.

## How the rule is chosen (2013-2019 only)
rel = return per drawdown (growth a year / worst drawdown) over B's.
- Step 1: keep a change if its rel is at least 1 with trades a year at least 90% of B's, or if it adds at least 20% more trades
  with rel at least 0.9.
- Step 2: every combination of 1 to 3 kept changes, at most one from each group. Eligible: trades a year at least 1.3 times B's.
  Chosen: the eligible combination with the highest rel. If none is eligible, the round ends: nothing found.
- Step 3, size: the chosen rule's sizes times k = 0.5, 0.75, 1, 1.25, 1.5, 1.75 or 2: the largest k whose 2013-19 worst drawdown is
  at most B's, with at most 100% invested.

## The confirm test (2020-2026, once)
**PASS** = against B, in 2020-26 AND in 2023-26: more trades a year, worst drawdown not higher, growth a year not lower. Then, as
in round 93: 0.8% costs, one session late, neighbouring settings, random picks, and a truncation test at four cut dates in
2013-2026 (the ML rank and market model are the pipeline's walk-forward values and are taken as given at each cut).

## What follows
Nothing live changes. The chosen rule goes into the strategy book with its verdict, pass or fail. A PASS would be offered as a
better swing on paper first.
