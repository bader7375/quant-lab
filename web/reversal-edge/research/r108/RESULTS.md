# Round 108 results: the rebound rule on the 100 most traded US shares (closed years opened once, 2026-12-24)

**Short answer: the effect is real and old, but the plan did not pass.** In 1980-2003 it made +7.2% a year, in every period, and beat all 400 random accounts. But October 1987 cost it 25.7%. My limit was 15%.

## The pass lines, US 1980 to May 2003
| | Asked | Got | |
|---|---|---|---|
| 1 | +3% a year; above 0 in 1980-89, 1990-99, 2000-03 | **+7.2%**; +4.1, +9.3, +10.0 | yes |
| 2 | Worst fall 15% or less, October 1987 included | **25.7%** | **NO** |
| 3 | More growth for each 1% of fall than an S&P 500 fund and than the list itself | 0.28 against 0.25 (fund) and **0.36 (list)** | **NO** |
| 4 | 50 trades a year, 55% won | 108 a year, 69% won | yes |
| 5 | Better than 95% of random accounts of both kinds; better than 80% of random strong shares in each period | better than all 400; 100%, 100%, 99.5% | yes |
| 6 | Above 0 at 0.8% costs, and one more day late | +5.1%, +4.5% | yes |
| 7 | 80% of 54 neighbours above 0; lists of 75, 150, 200 and all shares above 0 | 100%; +6.0, +9.7, +11.7, +15.3 | yes |
| 8 | Evening-by-evening form and cut files | done on the capped rule, round 109 | - |

Line 3, the list itself: it holds only companies that still exist today, so holding it looks far too good (+16.6% a year against +11.7% for a real S&P 500 fund).

Second set, 33 other countries, 2001 to May 2003 (a falling market, the average share +1.2% a year): **+18.8% a year, worst fall 17.4%**, 476 trades a year, 61% won, better than all 400 random accounts, mean trade above 0 in 24 of 32 countries. Confirms the effect.

## Growth a year / worst fall
| US, 100 most traded | 1980-89 | 1990-99 | 2000-03 | 1980-2003 |
|---|---|---|---|---|
| **The rule** | +4.1 / 25.7 | +9.3 / 10.7 | +10.0 / 8.9 | +7.2 / 25.7 |
| calm half alone | +2.6 / 24.7 | +8.1 / 9.4 | +6.7 / 8.9 | +5.6 / 24.7 |
| bad-weather half alone | +1.5 / 3.7 | +1.1 / 6.1 | +3.1 / 5.0 | +1.6 / 6.1 |
| costs 0.8% | +2.2 / 25.8 | +7.0 / 11.5 | +8.2 / 9.0 | +5.1 / 25.8 |
| costs 1.5% (nearer to the real costs of those years) | -1.0 / 26.2 | +3.1 / 12.9 | +5.1 / 9.5 | +1.6 / 26.3 |
| one more day late | +1.6 / 27.6 | +7.0 / 10.3 | +5.7 / 9.3 | +4.5 / 27.6 |
| 10 places of 10% and 10 of 5% | +9.3 / 32.8 | +17.0 / 21.4 | +20.7 / 17.2 | +14.3 / 32.8 |
| the 200 most traded | +5.1 / 37.4 | +16.4 / 11.9 | +18.1 / 10.5 | +11.7 / 37.4 |
| every allowed share | +4.9 / 37.4 | +20.8 / 13.7 | +31.8 / 19.0 | +15.3 / 37.4 |
| S&P 500 fund, always held | +14.0 / 33.1 | +17.9 / 19.2 | -10.2 / 47.5 | +11.7 / 47.5 |

All other variants are in `exam108_usold.out` and `exam108_wold.out`.

## What went wrong in October 1987 (`oct87.out`)
From 7 to 16 October the market slid a little each day. To the rule these were ordinary dips in calm weather, so it bought 16 shares in 8 days. On Friday 16 October 67% of the money was in use. On Monday the average share fell 19.7% in one day. The bad-weather half then bought every day of the panic and those trades won (+4% to +25%), but it took until 1991 to get back to the old top.

It is the same weakness as March 2020 in round 107: **the first days of a crash look like ordinary dips.**

## What I learned after the exam (all data open now: US 1980-2026; design, not proof)
1. **"The short list is better for the risk" did not hold up.** Over 47 years lists of 100, 150, 200 and 300 shares have the same reward for risk (Sharpe 1.17, 1.15, 1.16, 1.11). A short list is simply a way to have less money at risk.
2. **A cap on calm-weather money works by arithmetic.** With at most 8 calm places (40% of the money) instead of 20, October 1987 costs 14.5% instead of 25.7%. The price is half a percent of growth a year (+6.8% instead of +7.3% in 1980-2026).
3. A brake on the market's 5-day fall also helps in the US (worst fall 12.6%), but not in the other countries (`levers108.out`). I don't trust it.
4. 180 plans (`final108_table.out`: 4 lists, 5 caps, 9 sizes of the bad-weather half): **every one is above 0 in each of the five periods.** Chosen again every January from the past only (`final108_walk.out`), the plan makes +6.2% to +9.5% a year in 1985-2026; its reward for risk is 1.08-1.22 against 1.26 for the fixed choice "100 shares, 8 places". So little of it is hindsight.
5. More trades for the same risk? (`places108.out`) Longer lists give more trades (138 a year with 200 shares) but deeper falls (23%).

**Next: round 109 tests the capped rule on years that are still closed.**
