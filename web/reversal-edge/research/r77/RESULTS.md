# Round 77 results: how fragile is the live rule?

The plan (PREREG.md) was written on 2026-12-04 before any result. Scripts: lab.py (shared harness), r77.py (log r77.out, numbers in
r77_results.json, trades in r77_trades.csv, noise replays in r77_noise.csv). Data: a frozen copy of the live pipeline to the
Thu 03 Dec 2026 close. Nothing live changed in this round.

## Verdict
- **The live rule is not fragile. The bars stay.** No setting near the live bars is better in both periods with neighbours that
  are also better.
- **Few trades sit on a knife-edge:** 4 of 72 plan trades (2013-26) were within 3 points of the ML bar or 0.25 points of the market
  model bar. They did as well as the rest.
- **Data revisions barely move the record:** with the revision sizes seen live, 90% of replays fall within 0.2 points (2013-19) and
  0.6 points (2020-26) of yearly growth. That is under the 1-point line fixed in advance, so the published records do not need an
  "approximate" label.
- The flip-flops seen live since 24 Nov (6004, 4321) are a reporting problem, not a strategy problem: single decisions sit on a bar
  and small revisions flip them. A decision log (freeze each decision once it is sent) fixes that. It stays the user's open choice.

## A. Threshold surfaces (yearly growth / worst drawdown, 5 x 5%)
Live: ML 50%, market model above 0%, market momentum -1.18 or lower.

| ML bar | market model bar | 2013-19 | 2020-26 |
|---|---|---|---|
| 45% | 0% | +3.19% / 6.1% | +5.13% / 4.9% |
| **50%** | **0% (live)** | **+3.10% / 6.6%** | **+5.22% / 4.9%** |
| 55% | 0% | +3.04% / 6.5% | +5.02% / 4.9% |
| 50% | -0.25% | +3.10% / 6.6% | +5.63% / 4.9% |
| 50% | +0.25% | +3.10% / 6.6% | +5.13% / 4.9% |
| 55% | -0.25% | +3.12% / 6.1% | +5.43% / 4.9% |
| 60% | -0.25% | +3.32% / 5.2% | +4.94% / 4.9% |
| 40% | -0.50% | +2.89% / 8.1% | +5.70% / 4.9% |

| market momentum bar | 2013-19 | 2020-26 |
|---|---|---|
| -0.80 | +3.44% / 8.4% | +4.63% / 4.9% |
| -1.00 | +3.10% / 6.6% | +4.73% / 4.9% |
| **-1.18 (live)** | **+3.10% / 6.6%** | **+5.22% / 4.9%** |
| -1.40 | +2.68% / 9.2% | +5.48% / 4.1% |
| -1.60 | +3.67% / 5.7% | +5.48% / 4.1% |

All 25 ML x market-model settings and 5 momentum settings are in r77.out. Three settings beat live in both periods (ML 50% with
market model -0.25%, ML 55% with -0.25%, momentum -1.60), but each has a neighbour that is worse than live, so none is a plateau.
The surface is flat: growth moves by a few tenths of a point across the grid.

## B. Knife-edge census (72 plan trades, 2013-26)
| group | trades | average trade | winners |
|---|---|---|---|
| knife-edge trades (3 near the ML bar, 1 near the market-model bar) | 4 | +9.2% | 75% |
| the rest | 68 | +9.0% | 72% |

## C. Noise test (200 replays per size; ML rank moved by sd 3 points per stock-day, market model by sd 0.15 points per day)
| revision size | 2013-19 growth, 5-95% | live's place | 2020-26 growth, 5-95% | live's place |
|---|---|---|---|---|
| half | +3.01% to +3.13% | 34th percentile | +5.01% to +5.51% | 46th |
| as seen live | +3.01% to +3.23% | 46th | +4.90% to +5.52% | 55th |
| double | +2.78% to +3.28% | 52nd | +4.63% to +5.50% | 69th |
Worst drawdown at the live size: 6.1% to 6.7% (2013-19), 4.9% (2020-26).

## D. The two live cases on today's data
| stock, day | what the list said | today's data | signal today |
|---|---|---|---|
| 6004, Thu 19 Nov | ML 50%: in on 24 Nov, out on 25 Nov, in on 26 Nov | ML 49.6% | no |
| 4321, Thu 26 Nov | ML 53% and market model +0.16% on the evening of 26 Nov; ML 48% and -0.00% on 29 Nov | ML 47.4%, market model +0.0005% | no |
Both sat right on a bar; the revisions that flipped them are the normal size measured in C.
