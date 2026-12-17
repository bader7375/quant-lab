# Round 102 results: the relief day, watch-only, and improvements - W1 watched, no W2 by the plan

Plan: PREREG.md (pushed before any run). Script: `r102.py design` (r102_design.out, .json).

Design years only:
- 2004-12: the Tadawul library, price only;
- 2013-19: the live panel frozen on 2026-12-16 and cut at 2019-12-31.

0.4% costs, idle money earning nothing. Growth a year / worst fall (growth per fall).

## W1, the watch-only rule (as reported in round 101)
| | 2004-12 | 2013-19 |
|---|---|---|
| Growth / worst fall | +1.9% / 3.8% (0.49) | +2.8% / 12.1% (0.23) |
| Trades a year | 8.7 | 15.4 |
| Most invested | | 90% |

Result per relief day by part: 2004-08 +1.0%, 2009-12 +6.8%, 2013-16 +4.2%, 2017-19 +5.4%.

W1 goes into the Saudi short book as watch-only. Its record counts from signals at the 2026-12-17 close on.

## Single changes (rel = growth per fall against W1, 2004-12 then 2013-19)
| change | 2004-12 | 2013-19 | rel | kept |
|---|---|---|---|---|
| X15 hold 15 sessions | +2.5% / 6.1% (0.40) | +5.0% / 12.3% (0.41) | 0.82, 1.76 | no |
| **X20 hold 20 sessions** | +3.3% / 5.8% (0.57) | +5.0% / 12.8% (0.39) | **1.16, 1.67** | **yes** |
| Z0 sell when the stretch is gone (20 at most) | +1.9% / 5.1% (0.38) | +3.3% / 11.5% (0.29) | 0.77, 1.23 | no |
| P1 most volatile of the stretched | +0.8% / 3.4% (0.25) | +0.8% / 10.3% (0.08) | 0.50, 0.34 | no |
| P2 only stocks up on the relief day | +1.8% / 3.5% (0.52) | +3.0% / 12.4% (0.24) | 1.06, 1.04 | no |
| K2 2 stocks a day | +1.2% / 2.7% (0.43) | +1.9% / 8.9% (0.21) | 0.87, 0.90 | no |
| K4 4 stocks a day | +2.3% / 5.4% (0.43) | +3.3% / 14.1% (0.24) | 0.88, 1.01 | no |
| B9 at most 9 positions | +1.5% / 3.8% (0.40) | +2.0% / 8.4% (0.24) | 0.81, 1.01 | no |
| **D25 market less than 25% down** | +1.6% / 1.8% (0.86) | +1.8% / 6.7% (0.28) | **1.75, 1.19** | **yes** |
| S0 storm still on that day | +1.9% / 3.2% (0.59) | +2.5% / 12.1% (0.20) | 1.20, 0.88 | no |

## Combinations
| | 2004-12 | 2013-19 | rel | at 0.8% | most invested | eligible |
|---|---|---|---|---|---|---|
| X20 | +3.3% / 5.8% | +5.0% / 12.8% | 1.16, 1.67 | +3.1%, +4.7% | 90% | no (over 50%) |
| D25 | +1.6% / 1.8% | +1.8% / 6.7% | 1.75, 1.19 | +1.4%, +1.6% | 90% | no (over 50%) |
| X20 + D25 | +2.5% / 2.9% | +2.5% / 6.9% | 1.75, 1.57 | +2.4%, +2.3% | 90% | no (over 50%) |

**No W2 by the plan.** Every combination needs up to 90% of the account. The plan required at most 50% (beside Swing 3 a
day's 50%), and its only way to shrink the book was fewer positions (B9), which drops later relief days and was not kept.

## What it shows
- **Two changes helped on both design eras:**
  - waiting for a shallower market fall (less than 25% below its high);
  - holding longer (20 sessions).
- **Holding longer turns the short trade into a 4-week swing,** close to Swing 3 a day's own holding time. The reversal edge
  keeps showing up at the longer holds, as in rounds 100-101.
- **The plan's flaw:** it offered fewer positions as the only way to fit the account. Smaller positions keep the same trades, so
  round 103 adds position size as the lever.
