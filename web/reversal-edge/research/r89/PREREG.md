# Round 89 plan (written 2026-12-04 before any result): how fragile is Strategy A?
The user (2026-12-04, after Strategy A went live): "Do another loop to improve the strategy." Round 89 opens loop 2 with the same audit
round 77 and round 87 gave the Bader strategy: are A's numbers a plateau or a lucky point?

Strategy A (live): stretch-Z first touch at -2.22 daily / -1.87 weekly (3% quantiles of 2013-19), ML rank 50%+, market model above 0,
market momentum -1.18 or lower, profitable, liquid; 10 slots x 2.5%, at most 2 new buys a day, most volatile first, hold 40, no stop.

## Surfaces (one setting at a time, the rest as A; 2.5% per position throughout)
- slots 6 / 8 / 10 / 12 / 15;  daily cap 1 / 2 / 3 / 4 / none;  lines at the 2.5% / 2.75% / 3% / 3.5% / 4% quantiles;
- hold 30 / 35 / 40 / 45 / 50;  ML bar 40 / 45 / 50 / 55 / 60%;  market-model bar -0.25% / 0 / +0.25%;  momentum gate -0.8 / -1.0 /
  -1.18 / -1.4 / -1.6.
Growth, worst drawdown and trades in 2013-19 and 2020-26; for the parts the simplified rule has (slots, cap, lines, hold, momentum),
also Saudi 2004-12 (terminal library).
## Noise band: 100 replays with round 77's revision noise (ML rank sd 3 points, market model sd 0.15 points); the 5-95% range of growth.
## Knife-edge census: A's trades within 3 points of the ML bar or 0.25 points of the market-model bar, and how they did.

## Decision (fixed now; round 77's rule)
A setting changes only if a neighbouring value has higher growth and no deeper worst drawdown in BOTH 2013-19 and 2020-26, the value
on its other side is also at least as good as A in growth in both periods (a plateau), and, where 2004-12 can be run, its growth there
is not lower and its drawdown not deeper. Otherwise A stays. Nothing live changes in this round.
