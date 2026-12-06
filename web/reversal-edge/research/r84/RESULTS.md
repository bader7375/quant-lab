# Round 84 results: extra slots for the plan's best signals

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r84.py (log r84.out, numbers in r84_results.json). It uses
round 78's engine; with no extra slots it reproduces round 78's live account exactly (difference 0). Nothing live changed.

## Verdict
- **Neither candidate passes.**
- L (3 extra slots for signals from session 6 of a sell-off) is the strongest result of this loop in 2013-26: better than live and
  better than bigger live positions in both periods, in 100% of the noise replays. Its extra trades won 81% (2013-19, +23.3% each)
  and 88% (2020-26, +15.7% each).
- But it fails two checks fixed in advance. In 2004-12 the late signals were falling knives: the extra trades won 40% and lost 6.2%
  each, and the drawdown rose to 23.2% (live 19.1%; 2006: 20.4% vs 12.4%; 2008: 22.7% vs 17.6%). And one neighbour (extra slots from
  session 3) fell just short in 2020-26 (+5.69% vs +5.74% for bigger live positions).
- T (3 extra slots for signals after the market turn) barely beats bigger live positions in 2013-19 (+4.32% vs +4.27%), fails the noise
  check (57% and 68% of replays) and fails 2004-12.
- Plain meaning: in the 2013-26 sell-offs, buying more on the later days paid well. In the 2006 and 2008 crashes the later days were
  the middle of the fall. A rule that adds money late in a sell-off needs a way to tell those apart, and this round has none.

## Results (yearly growth / worst drawdown; "bigger live" = the live plan with bigger positions, at the same worst drawdown)
| account | 2013-19 | bigger live | 2020-26 | bigger live | 2004-12 (simplified rule) | bigger live |
|---|---|---|---|---|---|---|
| **live (5 x 5%)** | **+3.10% / 6.6%** | | **+5.22% / 4.9%** | | **+5.62% / 19.1%** | |
| L: 3 extra slots, from session 6 | +5.76% / 8.1% | +3.60% | +5.96% / 5.7% | +5.64% | +4.94% / 23.2% | +6.38% |
| L, 2 extra slots | +4.79% / 7.7% | +3.45% | +5.60% / 5.1% | +5.35% | +5.13% / 22.0% | +6.15% |
| L, 4 extra slots | +6.22% / 8.9% | +3.88% | +6.05% / 6.3% | +5.89% | +5.13% / 23.2% | +6.38% |
| L, from session 3 | +5.40% / 9.3% | +4.01% | +5.69% / 5.9% | +5.74% | +5.56% / 23.2% | +6.39% |
| L, from session 10 | +5.55% / 8.1% | +3.60% | +5.73% / 5.2% | +5.38% | +5.35% / 23.6% | +6.46% |
| T: 3 extra slots after the turn | +4.32% / 10.0% | +4.27% | +5.98% / 5.9% | +5.74% | +6.05% / 23.6% | +6.47% |
| T, 2 extra slots | +4.01% / 8.2% | +3.64% | +5.57% / 5.9% | +5.73% | +5.70% / 21.8% | +6.12% |
| T, 4 extra slots | +4.83% / 11.5% | +4.79% | +6.08% / 6.3% | +5.92% | +6.58% / 23.2% | +6.38% |

The trades the extra slots added:
| candidate | 2013-19 | 2020-26 | 2004-12 (simplified rule) |
|---|---|---|---|
| L | 16 trades, 81% winners, +23.3% each | 8, 88%, +15.7% | 25, 40%, -6.2% |
| T | 16, 69%, +18.3% | 17, 82%, +11.8% | 31, 48%, +21.1% |

Share of the account in stocks (average / highest): live 4.0% / 30% and 4.9% / 29%; L 5.9% / 47% and 5.6% / 45%.

## The four checks
| candidate | 1. beats live and bigger live, both periods | 2. every neighbour beats bigger live | 3. noise (70% of replays) | 4. 2004-12 | passes |
|---|---|---|---|---|---|
| L | yes | no (from session 3: 2020-26) | yes (100% / 100%) | no | no |
| T | yes | no (2 slots: 2020-26) | no (57% / 68%) | no | no |

## Drawdown inside crisis years
| account | 2006 | 2008 | 2015 | 2020 | 2022 |
|---|---|---|---|---|---|
| live | 12.4% | 17.6% | 4.4% | 4.9% | 4.1% |
| L | 20.4% | 22.7% | 6.1% | 5.7% | 5.2% |
| T | 18.2% | 22.7% | 5.1% | 5.9% | 5.2% |
2006 and 2008 use the simplified rule (era 1); 2015-2022 the full rule.

## Link between the eras (simplified rule on 2013-26)
L: 2013-19 +1.50% / 13.5% vs bigger live +0.44%; 2020-26 +5.05% / 8.1% vs +5.19%. Without the ML parts, the late-slot gain is
already weaker in 2020-26. Round 70's US check of the same idea was mixed: late signals did a little better in 2005-09 and 2010-17
and worse in 2018-26.
