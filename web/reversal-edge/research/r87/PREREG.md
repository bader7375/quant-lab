# Round 87 plan (written 2026-12-04 before any result): fragility, part 2 - the liquidity bar and the hold length
Part of the improvement loop (the user, 2026-12-04). Round 77 checked the ML, market-model and momentum bars. Two other fixed numbers
were not checked: the liquidity bar (60-day median traded value of SAR 3m or more) and the hold (40 sessions). Round 78 saw that 2004-12
gives +5.6% a year at 40 sessions but +0.7% at 50 and +0.5% at 60; this round shows the whole curve, so we know whether 40 is a
plateau or a lucky point.

## Settings
- Liquidity bar, full live rule: SAR 3m (live), 5m, 7.5m, 10m. Lower bars cannot be run on the full rule: the ML ranker scores only
  stocks above SAR 3m. Simplified rule (2013-26 link and 2004-12): SAR 1m, 2m, 3m, 5m, 7.5m, 10m; trades in stocks below SAR 3m pay
  0.40% per side instead of 0.20% (thin trading), for information only.
- Hold, full and simplified rules: 30, 35, 40 (live), 45, 50 sessions.
- Everything else live: 5 x 5%, most volatile first, costs, T-bill on idle money.

## Decision (fixed now; round 77's rule)
A setting changes only if a neighbouring value has higher growth and no deeper worst drawdown in BOTH 2013-19 and 2020-26 (full rule),
the values on both sides of that neighbour are also at least as good as live in growth in both periods (a plateau), and in 2004-12
(simplified rule) its growth is not lower and its drawdown not deeper than live's. Otherwise the live numbers stay. Nothing live
changes in this round; a change that passes is offered to the user.
