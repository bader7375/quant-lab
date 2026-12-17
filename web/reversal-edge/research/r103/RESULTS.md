# Round 103 results: W2, the relief day with a shallower-market limit - added watch-only (plan in PREREG.md)

Scripts and outputs: `r103.py design`, `trunc` and `info`, with their .out and .json files. 0.4% costs, idle money earning
nothing; growth a year / worst fall (growth per fall).

## Size (design years)
| Position size | 2004-12 | 2013-19 | Most invested | Fits (50% or less) |
|---|---|---|---|---|
| **2.5%** | +0.8% / 0.9% (0.87) | +0.9% / 3.4% (0.28) | 45% | **yes (chosen)** |
| 3% | +1.0% / 1.1% (0.87) | +1.1% / 4.0% (0.28) | 54% | no |
| 4% | +1.3% / 1.5% (0.86) | +1.5% / 5.4% (0.28) | 72% | no |
| 5% | +1.6% / 1.8% (0.86) | +1.8% / 6.7% (0.28) | 90% | no |

W1, for comparison: 2004-12 +1.9% / 3.8% (0.49); 2013-19 +2.8% / 12.1% (0.23), up to 90% invested.

## Checks (all met)
1. **Growth per fall against W1:** 1.76 in 2004-12 and 1.19 in 2013-19. At least 1.05 was needed.
2. **Every part positive** per relief day: 2004-08 +3.5%, 2009-12 +6.0%, 2013-16 +2.9%, 2017-19 +5.4%.
3. **At 0.8% costs:** +0.7% / 1.0% (2004-12) and +0.8% / 3.5% (2013-19).
4. **At most 45% invested.**
5. **Truncation test PASS** for W1 and W2 at 2014-12-25, 2016-06-30, 2020-03-26 and 2026-06-25: same buys, sales and
   next-morning orders, curve gap 0.0.

**W2** is the relief day (market up 1.5%+ within 5 sessions of a storm close) taken only while the market is less than 25% below
its 1-year high:
- buy the 3 most stretched stocks at 2.5% each, at most 18 positions;
- sell at the open 10 sessions later.

## Already seen for this family: information, not evidence
| | 2020-26 | 2023-26 | At 0.8% (2020-26) | Beside Swing 3 a day (2020-26 / 2023-26) |
|---|---|---|---|---|
| W1 | +2.4% / 3.7% (0.63) | +1.0% / 2.7% (0.37) | +2.0% | 0.60 / 0.40 (Swing 3 a day alone 0.40 / 0.41) |
| W2 | +0.5% / 1.6% (0.32) | +0.4% / 1.2% (0.33) | +0.4% | 0.49 / 0.42 |

- On the design years W2 was the more efficient; on these already-seen years W1 was.
- W1 needs up to 90% of the account, W2 at most 45%.
- Neither number can choose between them. The watch period from the 2026-12-17 close decides, with round 102's review: at 30
  closed trades or on 2027-12-31.
