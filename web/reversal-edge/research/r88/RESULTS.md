# Round 88 results: less risk, more reward, more signals - all three at once?

The plan (PREREG.md) was written on 2026-12-04 before any result, after the user asked: "I want to risk less, more reward, more signals."
Scripts: r88.py (log r88.out, numbers in r88_results.json); r88_extra.py (addendum, description only, written after the planned
result; r88_extra.out, r88_extra.json). Checks: the rebuilt first touches equal the plan book's and round 78's library (0 cells differ);
the 2013-19 2% quantiles come out at -2.622 / -2.078 (live -2.62 / -2.08), so no shift was needed. Nothing live changed.

## Verdict
- **No version gives all three in every period.** Each candidate got one size (set on 2013-19 to a 6.0% worst drawdown). All three
  candidates trade much more and lose less in 2020-26, but none earns as much as live there; in 2004-12 none earns as much either.
- The reason is the kind of sell-off. In 2013-19 the sell-offs were slow, and spreading buys over more days and more stocks paid
  (G2: +5.38% a year vs +3.10%). In 2020-26 the rebounds were fast, and the live plan's first-day buys were the best ones.
- What can be had is two of the three:
  - **less risk + more signals** (G3: lower drawdown in all three periods, about 1.8 times the trades) costs about 0.65 points a
    year of growth in 2020-26 and 1.3 points in 2004-12;
  - **more reward + more signals** (round 85's calm-stock sleeve next to the plan) costs risk: the worst drawdown roughly doubles in
    2013-19 and 2020-26.

## Results (yearly growth / worst drawdown / trades; each candidate at its own size)
| version | size | 2013-19 | 2020-26 | 2004-12 (simplified rule) |
|---|---|---|---|---|
| **live: 5 slots** | **5.00%** | **+3.10% / 6.6% / 33** | **+5.22% / 4.9% / 39** | **+5.62% / 19.1% / 58** |
| G1: 10 slots | 2.18% | +2.28% / 6.0% / 58 | +4.22% / 3.6% / 61 | +4.28% / 11.4% / 104 |
| G2: 10 slots, at most 2 new buys a day | 3.44% | +5.38% / 6.0% / 52 | +4.72% / 5.2% / 49 | +2.76% / 18.7% / 87 |
| G3: G2 + Z lines -2.22 / -1.87 (3% quantile) | 2.48% | +3.11% / 6.0% / 58 | +4.57% / 3.7% / 59 | +4.31% / 14.2% / 106 |
| neighbours: G1 8 slots | 3.02% | +2.59% / 6.0% / 48 | +4.54% / 4.2% / 53 | |
| G1 15 slots | 1.85% | +2.91% / 6.0% / 83 | +4.03% / 4.9% / 76 | |
| G2 1 buy a day | 3.60% | +5.20% / 6.0% / 46 | +4.59% / 4.5% / 39 | |
| G2 3 buys a day | 2.89% | +4.51% / 6.0% / 55 | +4.60% / 4.0% / 55 | |
| G3 2.5% lines (-2.40 / -1.96) | 2.62% | +4.33% / 6.0% / 57 | +4.62% / 3.8% / 52 | |
| G3 4% lines (-1.96 / -1.73) | 2.94% | +3.82% / 6.0% / 59 | +4.89% / 4.8% / 70 | |

Winners and average trade: live 67% / +9.9% and 77% / +8.4%; G2 83% / +17.9% and 78% / +7.6%; G3 74% / +11.3% and 71% / +8.0%.
Highest share of the account in stocks: live 30% / 29%; G1 26% / 25%; G2 42% / 37%; G3 29% / 27%.

## The checks
| candidate | goal 2013-19 | goal 2020-26 | goal 2004-12 | neighbours | noise (less risk and more growth, 70% needed) | meets the goal |
|---|---|---|---|---|---|---|
| G1 | no (growth) | no (growth) | no (growth) | no | 0% / 0% | no |
| G2 | yes | no (growth, drawdown) | no | no | 86% / 0% | no |
| G3 | yes | no (growth) | no (growth) | no | 67% / 0% | no |

## Drawdown inside crisis years
| version | 2006 | 2008 | 2015 | 2020 | 2022 |
|---|---|---|---|---|---|
| live | 12.4% | 17.6% | 4.4% | 4.9% | 4.1% |
| G1 | 9.6% | 11.4% | 3.7% | 3.6% | 3.1% |
| G2 | 18.7% | 16.9% | 3.2% | 4.2% | 3.7% |
| G3 | 12.4% | 14.2% | 2.4% | 3.0% | 3.7% |
2006 and 2008 use the simplified rule (era 1); 2015-2022 the full rule.

## Addendum (description only, written after the result)
1. Round 87 found live's 2004-12 growth sits on a steep peak at 40 sessions. Averaged over holds of 35, 40 and 45 sessions:
| version | 2013-19 | 2020-26 | 2004-12 |
|---|---|---|---|
| live | +3.27% / 5.6% / 32 | +4.98% / 5.2% / 38 | +4.59% / 19.3% / 58 |
| G3 | +3.19% / 6.0% / 58 | +4.46% / 3.9% / 58 | +3.51% / 13.9% / 104 |
   G3's growth gap is smaller this way (0.5 and 1.1 points in 2020-26 and 2004-12) but it stays.
2. Weekly touches only (5 slots, sized the same way, 4.80%): +3.18% / 6.0% / 22, +4.30% / 2.6% / 20, +3.79% / 9.2% / 23 - less
   risk everywhere, but fewer signals and less growth in 2020-26 and 2004-12.
