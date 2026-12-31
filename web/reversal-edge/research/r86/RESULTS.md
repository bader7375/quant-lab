# Round 86 results: what does each part of the rule add?

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r86.py (log r86.out, numbers in r86_results.json), on round
78's engine (the live version reproduces the live account exactly). Nothing live changed in this round.

## Verdict
- **Every model-based or signal part earns its place; nothing is removed.** Each one either protects 2013-19 or adds growth in 2020-26.
- The market model is the most important single part: without it, 2013-19 drops from +3.10% to +1.39% a year and the worst drawdown
  rises from 6.6% to 9.7%. (It changes nothing in 2020-26.) So the flip-flops it causes are worth living with; the fix is the
  decision log, not removing the model.
- The ML rank adds 0.69 points a year in 2020-26 (it cost 0.32 points in 2013-19).
- Daily and weekly touches both add growth in 2020-26 (each alone loses 0.9 to 1.2 points).
- The market momentum gate keeps the 2013-19 drawdown at 6.6% instead of 10.4%.
- The loss filter (the user's own rule) changes nothing in 2013-19 and costs 0.29 points a year in 2020-26 (3 trades more without it,
  79% winners). Information only; it stays as the user decided.

## Results (5 x 5%; yearly growth / worst drawdown, trades, winners, average trade; change in growth and drawdown vs live)
| version | 2013-19 | change | 2020-26 | change |
|---|---|---|---|---|
| **live** | **+3.10% / 6.6%, 33 trades, 67%, +9.9%** | | **+5.22% / 4.9%, 39, 77%, +8.4%** | |
| no market model | +1.39% / 9.7%, 41, 59%, +2.3% | -1.71 / +3.0 | +5.22% / 4.9%, 49, 65%, +6.8% | 0.00 / 0.0 |
| no ML rank | +3.42% / 6.6%, 38, 71%, +9.7% | +0.32 / 0.0 | +4.53% / 5.1%, 45, 67%, +5.3% | -0.69 / +0.2 |
| no loss filter | +3.10% / 6.6%, 33, 67%, +9.9% | 0.00 / 0.0 | +5.51% / 4.9%, 42, 79%, +8.7% | +0.29 / 0.0 |
| daily touches only | +3.13% / 7.1%, 31, 68%, +10.6% | +0.03 / +0.4 | +4.07% / 5.9%, 31, 74%, +5.6% | -1.15 / +1.0 |
| weekly touches only | +3.27% / 6.2%, 22, 77%, +15.8% | +0.18 / -0.4 | +4.35% / 2.7%, 20, 80%, +10.0% | -0.86 / -2.1 |
| no momentum gate | +2.99% / 10.4%, 43, 65%, +7.3% | -0.10 / +3.7 | +5.37% / 5.7%, 48, 69%, +7.3% | +0.15 / +0.8 |

Era 1 (Saudi 2004-12, simplified rule; only the parts it has):
| version | 2004-12 | change |
|---|---|---|
| live (simplified) | +5.62% / 19.1%, 58 trades, 50%, +15.8% | |
| daily touches only | +5.82% / 16.3%, 53, 51%, +17.7% | +0.20 / -2.7 |
| weekly touches only | +3.89% / 9.6%, 23, 48%, +25.9% | -1.73 / -9.5 |
| no momentum gate | +5.39% / 16.3%, 98, 51%, +8.4% | -0.23 / -2.7 |

## The checks (a part could go only if, without it, growth is at most 0.25 points lower and drawdown at most 0.5 points deeper)
| part removed | both periods within the margins | noise replays (70% needed) | 2004-12 | removable |
|---|---|---|---|---|
| market model | no | 0% / 77% | not testable | no |
| ML rank | no | 68% / 1% | not testable | no |
| loss filter | yes | 100% / 100% | not testable | not offered (the user's rule) |
| weekly touches (daily only) | no | 69% / 0% | yes | no |
| daily touches (weekly only) | no | 100% / 0% | no | no |
| market momentum gate | no | 0% / 13% | yes | no |

Note (description only, not a test): weekly touches alone had a better growth-to-drawdown ratio than live in all three periods
(0.53 vs 0.47, 1.61 vs 1.07, 0.41 vs 0.29) with less growth at the same size in 2020-26 and 2004-12 - the same trade-off as pacing:
fewer trades, lower risk, not more profit at the same size.
