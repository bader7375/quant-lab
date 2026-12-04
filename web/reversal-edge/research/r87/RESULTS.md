# Round 87 results: fragility, part 2 - the liquidity bar and the hold length

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r87.py (log r87.out, numbers in r87_results.json), on round
78's engine (the live settings reproduce the live account exactly). Nothing live changed in this round.

## Verdict
- **Both numbers stay: SAR 3m and 40 sessions.** No other value is better in both 2013-19 and 2020-26.
- Liquidity: a higher bar (SAR 5m to 10m) gives less growth in both periods (fewer, less volatile candidates). A lower bar (SAR 1-2m,
  simplified rule only, thin stocks paying double costs) is worse in both modern periods.
- Hold: longer holds (45-50) help 2013-19 and hurt 2020-26; shorter holds (30) do the opposite. 40 sits in the middle in 2013-26 and is
  the best value in 2004-12 (+5.62% a year, against +5.27% at 35 and +2.86% at 45).
- Honest note: in 2004-12 the curve around 40 is steep (35 / 40 / 45 sessions: +5.3% / +5.6% / +2.9%), so part of the crash-era
  result is luck in the timing of the exits. Expect the live plan to behave more like the average of nearby holds than like the 40-session
  peak in a 2006-type crash.

## Liquidity bar (60-day median traded value), yearly growth / worst drawdown, trades
| bar | 2013-19 (full rule) | 2020-26 (full rule) | 2004-12 (simplified rule) |
|---|---|---|---|
| SAR 1m | (ranker does not score) | (ranker does not score) | +5.81% / 18.8%, 58 |
| SAR 2m | | | +5.58% / 19.4%, 58 |
| **SAR 3m (live)** | **+3.10% / 6.6%, 33** | **+5.22% / 4.9%, 39** | **+5.62% / 19.1%, 58** |
| SAR 5m | +2.84% / 7.4%, 29 | +4.57% / 4.9%, 33 | +5.69% / 18.7%, 57 |
| SAR 7.5m | +2.30% / 7.8%, 25 | +4.35% / 3.9%, 28 | +5.70% / 18.1%, 56 |
| SAR 10m | +2.56% / 5.8%, 23 | +4.33% / 4.2%, 25 | +6.15% / 15.3%, 54 |
Simplified rule on 2013-26 (link): SAR 1m -0.97% / 13.6% and +3.63% / 5.0%; SAR 2m -0.05% / 12.1% and +4.16% / 5.0%; SAR 3m +0.47% /
12.6% and +4.28% / 4.9%. Trades in stocks below SAR 3m pay 0.40% per side here.

## Hold length, yearly growth / worst drawdown, trades
| hold | 2013-19 (full rule) | 2020-26 (full rule) | 2004-12 (simplified rule) |
|---|---|---|---|
| 30 sessions | +2.76% / 5.0%, 37 | +5.67% / 4.9%, 46 | +3.31% / 18.1%, 62 |
| 35 | +2.93% / 5.0%, 34 | +5.16% / 4.9%, 40 | +5.27% / 18.5%, 59 |
| **40 (live)** | **+3.10% / 6.6%, 33** | **+5.22% / 4.9%, 39** | **+5.62% / 19.1%, 58** |
| 45 | +3.79% / 5.0%, 30 | +4.57% / 5.8%, 34 | +2.86% / 20.4%, 56 |
| 50 | +4.47% / 5.1%, 29 | +5.06% / 4.9%, 32 | +0.73% / 19.8%, 49 |

## The check (round 77's rule: better in both modern periods, a plateau, and 2004-12 not worse)
| value | better in both periods | plateau | 2004-12 | passes |
|---|---|---|---|---|
| SAR 5m / 7.5m / 10m | no | no | yes | no |
| hold 30 / 35 / 45 / 50 | no | no | no | no |
