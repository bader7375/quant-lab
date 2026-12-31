# Round 91 results: size Strategy A's positions by how broad the sell-off is

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r91.py (log r91.out, numbers in r91_results.json), on round 90's
engine (frozen snapshot to the Thu 03 Dec 2026 close). Nothing live changed.

## Verdict: B1 fails. Strategy A keeps one size (2.5%) for every position.
Breadth = the share of liquid stocks with a daily stretch Z at or below -2.22. A's signals come in broad sell-offs: the median breadth
of its 2013-19 candidate signals is 48% (35th / 65th percentile 33% / 59%), while on a normal day it is 0%.

## Which trades did better? It flips between eras, so there is no stable tilt
| A's trades | 2013-19 | 2020-26 | 2004-12 (simplified rule) |
|---|---|---|---|
| narrow days (breadth below 48%) | 42 trades, 69% winners, +9.4% | 56, 71%, +8.2% | 83, 57%, +16.0% |
| broad days (48% or more) | 16 trades, 88% winners, +18.5% | 4, 50%, +0.6% | 24, 50%, +1.6% |

## Results (growth a year / worst drawdown; "scaled A" = A with other position sizes at the same drawdown)
| version | 2013-19 | 2020-26 | 2004-12 (simplified rule) |
|---|---|---|---|
| **A (2.5% always)** | **+3.26% / 6.0%** | **+4.54% / 3.7%** | **+4.55% / 14.3%** |
| B1: 3.75% narrow, 1.25% broad | +3.41% / 9.0% (scaled A +4.46%) | +5.35% / 5.6% (+5.36%) | +5.95% / 18.3% (+5.23%) |
| neighbour: threshold 33% | +2.60% / 9.0% (+4.46%) | +5.28% / 5.6% (+5.36%) | +5.05% / 17.7% (+5.14%) |
| neighbour: threshold 59% | +3.61% / 9.0% (+4.46%) | +5.34% / 5.6% (+5.36%) | +5.92% / 19.8% (+5.47%) |
| milder 3.125% / 1.875% (information) | +3.34% / 7.5% (+3.87%) | +4.94% / 4.6% (+4.95%) | +5.26% / 16.2% (+4.89%) |

Checks: beats A and scaled A in both modern periods: no (2013-19 far below; 2020-26 equal, because almost every 2020-26 trade was on a
narrow day, so B1 is simply A at 3.75%). Neighbours: no. Noise: 0% / 0% of replays. 2004-12: yes. Passes: no.
