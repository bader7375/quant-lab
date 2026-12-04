# Round 79 results: put the idle money to work with the other tested timing edges

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r79.py (log r79.out, numbers in r79_results.json). It uses
round 78's engine for the Saudi plan and the daily list's own US rules. Nothing live changed in this round.

## Verdict
- **No combination passes.**
- Adding the US sell-off swing (A1) or SPY tranches (A2) to the Saudi plan earns more than simply buying bigger Saudi positions at
  the same drawdown, in both modern periods.
- But both fail two checks fixed in advance: the growth-to-drawdown ratio is lower than the Saudi plan's in 2020-26, and in 2008 the
  combined account fell much further (27.0% and 21.9% vs 17.6%). The US sell-offs come at the same time as the Saudi ones in a
  world crisis, so the "spare" money is not spare when it matters.
- The SPY dip (A3) is almost independent of the Saudi plan (monthly correlation -0.01) but adds very little: about +0.15 points a year
  in 2020-26 and -0.24 points in 2013-19.

## Accounts (yearly growth / worst drawdown; one account, 0.20% per side, idle money at the T-bill rate)
| account | 2013-19 | ratio | 2020-26 | ratio | 2004-12 (simplified Saudi rule) | ratio |
|---|---|---|---|---|---|---|
| **A0 Saudi plan (5 x 5%)** | **+3.00% / 6.6%** | **0.45** | **+5.16% / 4.9%** | **1.06** | **+5.99% / 19.1%** | **0.31** |
| Saudi 5 x 7.5% | +4.08% / 9.9% | 0.41 | +6.28% / 7.2% | 0.87 | +7.66% / 27.6% | 0.28 |
| Saudi 5 x 10% | +5.14% / 13.0% | 0.40 | +7.38% / 9.6% | 0.77 | +9.06% / 35.4% | 0.26 |
| A1 Saudi + US sell-off swing | +4.83% / 6.1% | 0.80 | +8.27% / 9.3% | 0.88 | +5.12% / 28.4% | 0.18 |
| A2 Saudi + SPY tranches | +3.66% / 5.9% | 0.63 | +7.07% / 7.0% | 1.00 | +6.01% / 22.2% | 0.27 |
| A3 Saudi + SPY dip | +2.76% / 6.6% | 0.42 | +5.31% / 4.9% | 1.09 | +5.89% / 17.6% | 0.33 |
| A4 Saudi + US swing + SPY dip | +4.59% / 6.8% | 0.67 | +8.42% / 9.3% | 0.90 | +5.01% / 27.0% | 0.19 |

Same-drawdown comparison (check 2): the Saudi plan scaled to A1's drawdown would earn +2.81% (2013-19) and +7.28% (2020-26) vs A1's
+4.83% and +8.27%; for A2, +2.74% and +6.19% vs +3.66% and +7.07%.

## The three checks
| account | 1. ratio above A0 in both periods | 2. beats bigger Saudi positions | 3. 2004-12 ratio not lower | passes |
|---|---|---|---|---|
| A1 | no (2020-26 0.88 vs 1.06) | yes | no (0.18 vs 0.31) | no |
| A2 | no (2020-26 1.00 vs 1.06) | yes | no (0.27 vs 0.31) | no |
| A3 | no (2013-19 0.42 vs 0.45) | no | yes (0.33) | no |
| A4 | no | yes | no | no |

## Drawdown inside crisis years
| account | 2006 | 2008 | 2015 | 2020 | 2022 |
|---|---|---|---|---|---|
| A0 Saudi plan | 12.4% | 17.6% | 4.4% | 4.9% | 4.0% |
| A1 + US swing | 12.4% | 27.0% | 4.2% | 9.3% | 6.1% |
| A2 + SPY tranches | 12.4% | 21.9% | 4.2% | 7.0% | 5.9% |
| A3 + SPY dip | 12.2% | 17.6% | 4.7% | 4.9% | 4.0% |
| Saudi 5 x 10% | 24.1% | 32.9% | 8.6% | 9.6% | 8.2% |

Monthly correlation with the Saudi plan, 2013-26: US swing 0.21, SPY tranches 0.26, SPY dip -0.01.
Each sleeve alone (2013-19 / 2020-26 / 2004-12): US swing +2.55% / +6.03% / +0.94%; SPY tranches +1.40% / +4.82% / +1.75%;
SPY dip +0.53% / +3.05% / +1.58%.

Note: the Saudi plan's numbers differ slightly from rounds 77-78 (+3.00% vs +3.10% in 2013-19) because this account runs on the
joint Saudi + US calendar and earns the T-bill per calendar day.
