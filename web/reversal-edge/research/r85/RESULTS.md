# Round 85 results: a calm-near-the-high sleeve for the idle money

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r85.py (log r85.out, numbers in r85_results.json). It uses
rounds 78 and 84's engine; the plan alone reproduces the live account exactly. Nothing live changed in this round.

## Verdict
- **The sleeve does not pass.** In 2020-26, simply buying bigger Z score positions beats it at the same drawdown (+7.48% vs +6.99%),
  and it does so in every one of the 100 noise replays. Three of the eight neighbours also lose to bigger positions.
- It is a real diversifier: its monthly returns are unrelated to the plan's (correlation -0.03, -0.15 and 0.01 in the three periods),
  and it passed the crash period: in 2004-12 the plan plus the sleeve made +9.56% a year at a 19.6% drawdown, against +5.62% at 19.1%
  for the plan alone (bigger plan positions at that drawdown: +5.72%).
- Plain meaning: the sleeve adds about 2 points a year, but it doubles the worst drawdown in 2013-19 and 2020-26. In 2020-26 the plan
  itself is the cheaper way to buy that extra growth. In 2013-19 and 2004-12 the sleeve was the cheaper way.

## Results (yearly growth / worst drawdown; "bigger live" = the plan alone with bigger positions, at the same worst drawdown)
| account | 2013-19 | bigger live | 2020-26 | bigger live | 2004-12 (simplified plan) | bigger live |
|---|---|---|---|---|---|---|
| **plan alone (live)** | **+3.10% / 6.6%** | | **+5.22% / 4.9%** | | **+5.62% / 19.1%** | |
| plan + sleeve (10 stocks, calmest 60%, every 20 sessions) | +5.33% / 12.3% | +5.06% | +6.99% / 9.5% | +7.48% | +9.56% / 19.6% | +5.72% |
| sleeve alone (with cash) | +2.97% / 8.7% | | +4.62% / 6.7% | | +5.27% / 13.7% | |
| neighbour: 5 stocks | +5.69% / 12.9% | +5.28% | +7.81% / 9.9% | +7.71% | +8.95% / 20.0% | +5.79% |
| neighbour: 20 stocks | +4.84% / 15.2% | +6.08% | +6.38% / 9.4% | +7.44% | +9.92% / 18.0% | +5.41% |
| neighbour: calmest 40% | +4.77% / 14.5% | +5.85% | +7.09% / 8.4% | +6.95% | +9.36% / 19.1% | +5.63% |
| neighbour: calmest 80% | +5.46% / 11.6% | +4.84% | +8.38% / 9.5% | +7.50% | +10.19% / 23.4% | +6.41% |
| neighbour: every 10 sessions | +5.85% / 14.0% | +5.69% | +7.97% / 8.5% | +7.02% | +10.24% / 21.2% | +6.00% |
| neighbour: every 40 sessions | +5.73% / 10.9% | +4.58% | +7.90% / 10.2% | +7.84% | +9.87% / 20.0% | +5.80% |
| neighbour: out at momentum -0.5 | +5.64% / 10.1% | +4.29% | +7.65% / 9.5% | +7.48% | +8.99% / 21.7% | +6.11% |
| neighbour: out at momentum -2.0 | +5.93% / 13.4% | +5.47% | +6.93% / 9.8% | +7.64% | +8.79% / 25.5% | +6.81% |

The sleeve holds stocks about 17-20% of the time on average (share of the account), at most 25%; with the plan, at most 55-64%.

## The four checks
| check | result |
|---|---|
| 1. beats live and bigger live in 2013-19 and 2020-26 | no (2020-26: +6.99% vs +7.48%) |
| 2. every neighbour beats bigger live in both periods | no (20 stocks, calmest 40%, out at -2.0 fail) |
| 3. noise: beats bigger live in 70% of replays | no (2013-19 87%, 2020-26 0%) |
| 4. 2004-12 beats the bigger simplified plan | yes (+9.56% vs +5.72%) |

## Drawdown inside crisis years
| account | 2006 | 2008 | 2015 | 2020 | 2022 |
|---|---|---|---|---|---|
| plan alone | 12.4% | 17.6% | 4.4% | 4.9% | 4.1% |
| plan + sleeve | 16.7% | 17.7% | 4.4% | 9.5% | 6.2% |
| sleeve alone | 12.2% | 4.8% | 0.0% | 6.7% | 4.4% |
2006 and 2008 use the simplified plan (era 1); 2015-2022 the full rule. In 2006 the crash began in late February and the sell-off
window opened only on 13 March, so the sleeve (28% in stocks) fell 8.8% before it sold. In 2008 the window had already opened in
January, and the sleeve was out for most of the big falls.
