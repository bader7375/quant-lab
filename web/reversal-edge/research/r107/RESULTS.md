# Round 107 results: the Rebound rule (exam opened once, 2026-12-24)

**Short answer: the effect is real, but the plan did not pass.** It made money in every period and beat every random account, on shares and countries it had never seen. But the account fell 27.3% at the worst moment (March 2020). My limit was 20%. By the plan written before the exam this means: **paper only, not a plan for real money as it is.**

The rule: buy a short dip in one of the market's strongest shares while the market is calm; buy deep falls when the market is not calm; sell when the share has bounced (about 10 sessions). Signals at the close, trades at the next open, 0.4% costs a round trip, idle money earns nothing.

## The pass lines
| | Asked | Got | |
|---|---|---|---|
| 1 | US 2020-26: +5% a year or more | **+19.9%** | yes |
| 2 | US 2020-26: worst fall 20% or less | **27.3%** | **NO** |
| 3 | More growth for each 1% of fall than an S&P 500 fund and than the list itself | 0.73 against 0.42 and 0.36 (2020-26); 0.49 against 0.19 and 0.24 (2004-26) | yes |
| 4 | 100 trades a year, 55% won | 350 a year, 63% won | yes |
| 5 | Better than 95% of 200 random accounts, both kinds | better than all 400 | yes |
| 6 | Above 0 at 0.8% costs, and a day late | +12.5%, +14.2% | yes |
| 7 | 2023-26 above 0 | +22.1% | yes |
| 8 | 2004-12 and 2013-19 above 0, worst fall of all years 25% or less | +9.2%, +12.2%, **27.3%** | **NO** |
| 9 | 80% of the 54 neighbour settings above 0 | 100% (+6.7 to +25.1) | yes |
| 10 | Settings re-chosen every January above 0 | +21.3% (fall 36.6%) | yes |
| 11 | No look-ahead; followed evening by evening it makes the same trades | 34,415 readings identical; 2,435 of 2,435 trades identical | yes |
| 12 | 18 new countries: above 0 and better than 95% of random strong shares, three periods | +13.7%, +17.3%, +10.6%; better than all 200 | yes |
| 13 | 21 old countries 2020-26: the same | +9.6%; better than all 200 | yes |
| 14 | Two thirds of 39 countries with a mean trade above 0 in 2020-26 | 32 of 39 (82%) | yes |

## Growth a year / worst fall, by period
| | 2004-12 | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|---|
| **US, the rule** | +9.2 / 20.5 | +12.2 / 17.3 | +19.9 / 27.3 | +22.1 / 23.3 |
| US, calm half alone | +6.1 / 21.2 | +11.7 / 13.4 | +13.5 / 22.1 | +19.0 / 21.5 |
| US, bad-weather half alone | +3.0 / 20.5 | +0.5 / 9.5 | +6.2 / 17.5 | +2.9 / 4.0 |
| US, half the size (all places halved) | +4.7 / 10.3 | +6.1 / 8.8 | +10.1 / 14.1 | +11.0 / 12.2 |
| US, costs 0.8% | +4.4 / 21.0 | +5.9 / 22.4 | +12.5 / 27.7 | +14.0 / 24.1 |
| US, a day late | +6.1 / 21.1 | +12.1 / 15.7 | +14.2 / 27.7 | +17.3 / 25.2 |
| S&P 500 fund, always held | +4.9 / 55.2 | +14.2 / 19.3 | +14.0 / 33.7 | +19.5 / 18.8 |
| The US list itself, always held | +10.7 / 55.2 | +14.9 / 20.6 | +14.8 / 40.8 | +16.8 / 19.4 |
| **18 new countries, the rule** | +13.7 / 27.0 | +17.3 / 13.8 | +10.6 / 33.1 | +11.7 / 13.9 |
| **21 old countries, the rule** | (design) | (design) | +9.6 / 27.8 | +7.6 / 17.0 |
| Old countries, costs 0.8% | | | +1.6 / 28.8 | -0.8 / 25.6 |

Information only: Dubai and Kuwait +1.4 / 3.3 (few trades), funds +3.1 / 12.6, Saudi (design years) -2.5 / 54.2: **the rule does not work on Saudi shares.**

## Where the worst falls came from
- 19 Feb to 18 Mar 2020: -27.3%, back after 47 sessions. The account was 40% in use when the fall began. The first days of a crash look like ordinary dips, so it bought more: 95% in use a week later.
- 6 Feb to 8 Apr 2025: -23.3%. June 2021 to January 2022: -22.2% (strong shares fell while the index still rose). Autumn 2008: -20.5%.

## What I guessed and what happened
I guessed +3% to +8% a year with a fall of 10-18% in the US, and 4 in 10 for a full pass. Growth was much better than my guess, the fall was worse.

## Cautions
- The US list was written from memory in 2026. It is flattered: in 2004-26 it grew +13.3% a year against +10.1% for an equal-weight S&P 500 fund. The comparison with random strong shares from the same list on the same days is the fair one, and there the rule won every time.
- Companies that died are missing. This matters most for the bad-weather half, which buys the deepest falls.
- Costs matter. At 0.8% the US still pays, the old countries stop paying after 2020.

## Files
`PREREG.md` (plan, committed before the exam), `exam107.py` and `exam107_*.out` (all numbers), `after107.py/.out` (pass lines, countries, worst falls), `replay107.py` (no look-ahead, evening by evening), `replay107.out`. Every design variant is in the other `.out` files.
