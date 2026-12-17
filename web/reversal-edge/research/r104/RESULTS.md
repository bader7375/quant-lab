# Round 104 results: trend in profitable companies (plan in PREREG.md; r104.py, info104.py)

**Verdict: PASS. All six registered tests hold.** Two things did not repeat as well as in the design years, and you should
know them before any decision: the storm handoff did not lower the worst fall in 2020-26, and the book is in its worst fall
right now (21.6% below its high of 8 May 2024). Nothing you trade has changed.

## The rule ("Trend in profitable companies")
- **Profitable company**: paid a cash dividend in the last 400 days (Yahoo's dividend record) and not loss-making in its latest
  usable annual accounts (the live list's own check; Yahoo has accounts only from FY2022).
- **Buy** at the next open after the stock closes at its highest close of the last 120 sessions (about six months) while above its
  200-session average. At most 3 buys a day, lowest volatility first, 20 positions of 5%.
- **Sell** at the next open after a close below the 100-session average.
- **Handoff**: after a close in storm or deep weather (market momentum -1.18 or lower), sell everything at the next open and buy
  nothing until the weather clears. That is the weather in which your swing strategies buy.
- Costs 0.4% round trip; idle money earns nothing (with interest shown as information).

## 1. Design: the pick (2013-19 with the live panel cut at 2019-12-31; 2004-12 price only, all stocks)
| candidate | 2013-19 growth / worst fall / ratio | 2013-16 | 2017-19 | 2004-08 (all stocks) | 2009-12 (all stocks) | persists |
|---|---|---|---|---|---|---|
| **120-session high, sell below 100-session average** | **+9.3% / 14.1% / 0.66** | +12.6% | +4.9% | +33.2% | +1.7% | **yes: the pick** |
| 250-session high, same sale | +8.1% / 15.8% / 0.51 | +10.8% | +4.4% | +35.1% | -1.4% | no |
| 55-session high, sell 5 ATR below the top | +9.6% / 19.3% / 0.50 | +10.0% | +9.0% | +31.6% | +3.3% | yes |
| 250-session high, sell 5 ATR below the top | +8.2% / 20.3% / 0.40 | +8.5% | +7.8% | +43.0% | +0.9% | yes |

(ratio = growth a year / worst fall. The exploration had already pointed to the same pick; PREREG.md says so.)

## 2. Confirm: 2020-26 opened once (every candidate)
| | 2013-19 | **2020-26** | **2023-26** | 2013-26 | 2020-22 |
|---|---|---|---|---|---|
| **the pick** | +9.3% / 14.1% / 0.66 | **+10.4% / 22.4% / 0.46** | **+7.4% / 22.4% / 0.33** | +9.9% / 22.4% / 0.44 | +14.6% / 20.7% / 0.70 |
| trades a year, winners, average trade, sessions held | 48, 44%, +3.6%, 62 | 53, 40%, +5.5%, 51 | 60, 35%, +3.1%, 45 | 50, 42%, +4.6%, 56 | 43, 48%, +10.1%, 62 |
| the pick on all stocks (no profitable filter) | +7.2% / 24.3% / 0.30 | +12.6% / 31.3% / 0.40 | +9.0% / 31.3% / 0.29 | +9.9% / 31.3% / 0.32 | +17.5% / 22.3% / 0.79 |
| the pick, idle money at the T-bill rate | +9.7% / 13.6% | +11.7% / 20.7% | +9.2% / 19.6% | +10.7% / 20.7% | +15.2% / 20.7% |
| 250-session high, same sale | +8.1% / 15.8% / 0.51 | +12.1% / 20.1% / 0.60 | +7.5% / 18.1% / 0.41 | +10.1% / 20.1% / 0.50 | +18.5% / 20.1% / 0.92 |
| 55-session high, 5 ATR | +9.6% / 19.3% / 0.50 | +4.7% / 37.3% / 0.13 | -0.6% / 37.3% / -0.02 | +7.2% / 37.3% / 0.19 | +12.3% / 18.1% / 0.68 |
| 250-session high, 5 ATR | +8.2% / 20.3% / 0.40 | +9.4% / 24.0% / 0.39 | +3.2% / 24.0% / 0.13 | +8.8% / 24.0% / 0.37 | +18.1% / 12.9% / 1.41 |

Per-trade figures count the trades bought in the period, with their full result.

## 3. The registered tests
| test | result | |
|---|---|---|
| T1 works on its own | 2020-26 ratio 0.46 against Strategy A's 0.31; 2023-26 growth +7.4% | pass |
| T2 the profitable filter matters | 2020-26 ratio 0.46 against 0.40 on all stocks (smaller fall: 22.4% vs 31.3%; growth 10.4% vs 12.6%) | pass |
| T3 the entry matters | beats 99 of 100 random-entry draws on 2020-26 growth (median draw +6.9%); 98 of 100 in 2023-26 (+3.4%) | pass |
| T4 one account is better | the ratio of A + trend and of Swing 3 a day + trend beats the strategy alone in 2020-26 and 2023-26 (section 4) | pass |
| T5 stress | 0.8% costs +9.2% a year (fall 24.6%); a day late +11.0% (21.6%); 9 of 9 neighbours positive | pass |
| T6 no look-ahead | cut at 2016-06-30, 2021-06-30, 2025-06-30: 104 / 363 / 602 sold trades and 19 / 17 / 3 open positions identical | pass |

## 4. One account, next to your swing strategies (the trend book takes the money the swing strategy leaves idle)
| | 2013-19 | 2020-26 | 2023-26 | 2013-26 |
|---|---|---|---|---|
| Strategy A alone | +2.4% / 6.0% / 0.40 | +1.2% / 3.9% / 0.31 | +1.1% / 3.3% / 0.34 | +1.8% / 6.0% / 0.30 |
| A + trend 10% | +3.4% / 6.9% / 0.49 | +2.3% / 4.4% / 0.53 | +1.9% / 3.3% / 0.58 | +2.8% / 6.9% / 0.41 |
| A + trend 25% | +4.8% / 8.2% / 0.59 | +3.9% / 7.6% / 0.51 | +3.1% / 4.5% / 0.68 | +4.4% / 8.2% / 0.53 |
| A + trend 50% | +7.2% / 10.3% / 0.70 | +6.6% / 12.8% / 0.51 | +5.0% / 10.2% / 0.49 | +6.9% / 12.8% / 0.54 |
| **A + trend 75% (registered)** | +9.6% / 12.5% / 0.77 | **+9.2% / 17.7% / 0.52** | **+6.8% / 15.6% / 0.44** | +9.4% / 17.7% / 0.53 |
| Bader strategy alone | +2.4% / 6.1% / 0.39 | +1.5% / 4.9% / 0.30 | +1.1% / 3.1% / 0.36 | +1.9% / 6.1% / 0.32 |
| Bader + trend 75% | +9.6% / 12.2% / 0.79 | +9.4% / 18.3% / 0.51 | +6.8% / 15.1% / 0.45 | +9.5% / 18.3% / 0.52 |
| Swing 3 a day alone | +2.5% / 4.2% / 0.59 | +1.2% / 3.1% / 0.40 | +0.7% / 1.7% / 0.41 | +1.9% / 4.2% / 0.44 |
| Swing 3 a day + trend 10% | +3.5% / 4.8% / 0.72 | +2.3% / 4.2% / 0.54 | +1.5% / 1.7% / 0.87 | +2.9% / 4.8% / 0.60 |
| **Swing 3 a day + trend 50% (registered)** | +7.3% / 8.3% / 0.88 | **+6.5% / 12.6% / 0.52** | **+4.5% / 9.8% / 0.46** | +6.9% / 12.6% / 0.55 |

The trend book's daily results are unrelated to Strategy A's (correlation +0.04 in 2020-26). Any trend share makes the worst
fall bigger than the strategy's own, but growth rises faster: at the pair's fall (17.7%), a bigger Strategy A would have grown
about +5.6% a year in 2020-26 against the pair's +9.2% (2023-26: +5.4% against +6.8%). At a 10% share the fall barely moves
(2023-26: 3.3% both) and growth roughly doubles. (The account's daily return is the sum of the two books; at most 100% invested.)

## 5. Year by year (growth of the account)
| year | trend book | trend, all stocks | Strategy A | A + trend 75% | Swing 3 a day | Swing 3 + trend 50% | equal-weight market |
|---|---|---|---|---|---|---|---|
| 2013 | +28.8% | +26.1% | 0.0% | +21.1% | 0.0% | +13.7% | +15.5% |
| 2014 | +22.5% | +10.5% | -2.9% | +13.2% | +0.4% | +11.3% | -2.5% |
| 2015 | -0.6% | -4.6% | +3.3% | +2.9% | +5.9% | +5.7% | -19.3% |
| 2016 | +2.5% | +0.2% | +13.2% | +15.4% | +8.1% | +9.5% | -4.9% |
| 2017 | -6.7% | +4.8% | +0.3% | -4.7% | +0.3% | -3.0% | -4.4% |
| 2018 | +12.0% | +12.1% | +2.9% | +12.1% | +2.6% | +8.7% | -4.7% |
| 2019 | +11.2% | +4.1% | +0.7% | +9.2% | +0.4% | +6.0% | +6.8% |
| 2020 | +6.7% | +21.5% | +3.6% | +9.0% | +2.9% | +6.6% | +35.2% |
| 2021 | +43.2% | +39.2% | +0.2% | +31.4% | -0.1% | +19.7% | +13.0% |
| 2022 | -1.4% | -3.9% | +0.2% | -0.7% | +2.9% | +2.3% | -24.8% |
| 2023 | +39.5% | +46.7% | +0.5% | +29.2% | +0.2% | +18.6% | +0.8% |
| 2024 | +6.1% | +12.9% | +0.4% | +5.1% | +0.5% | +3.7% | +5.9% |
| 2025 | -3.3% | -7.4% | +1.7% | -0.8% | +1.5% | -0.1% | -24.8% |
| 2026 (to 16 Dec) | -7.3% | -8.2% | +2.0% | -3.6% | +0.7% | -3.0% | -20.3% |

## 6. Stress and neighbours (the pick alone)
| | 2020-26 | 2023-26 |
|---|---|---|
| the pick | +10.4% / 22.4% | +7.4% / 22.4% |
| 0.8% costs | +9.2% / 24.6% | +6.1% / 24.6% |
| a day late | +11.0% / 21.6% | +7.6% / 21.6% |
| 55-session high | +8.7% / 30.9% | +4.1% / 30.9% |
| 250-session high | +12.1% / 20.1% | +7.5% / 18.1% |
| sell below the 50-session average | +10.1% / 25.5% | +5.3% / 25.5% |
| sell below the 200-session average | +8.8% / 29.4% | +5.9% / 29.4% |
| 15 x 6.67% | +12.2% / 23.7% | +9.1% / 23.7% |
| 30 x 3.33% | +9.4% / 22.2% | +5.2% / 22.2% |
| payers two years running | +9.2% / 20.4% | +7.0% / 20.4% |
| handoff only in deep weather | +10.1% / 20.9% | +8.1% / 18.6% |
| no handoff | +10.0% / 20.3% | +7.0% / 20.3% |

## 7. What did not repeat, and what to keep in mind
- **The storm handoff**: it lowered the worst fall in 2013-19 (20.0% without, 14.1% with) and, by less, in 2004-12; in 2020-26 it
  did not (20.3% without, 22.4% with). Growth was about the same with and without it in every period (from 0.2 points a year less
  to 0.4 points more with it). It stays in the rule (it was registered and the rule passed with it, and it frees the money when your swing
  strategies need it), but its protection is not proven.
- **The worst fall is now**: 22.4%, from 8 May 2024 to 15 March 2026, and the book is still 21.6% below that high. Earlier
  falls: 20.7% in the 2020 crash (January to June 2020, back by January 2021), 15.1% in 2022, 14.1% in 2014-18. The equal-weight
  market fell 24.8% in 2025 and 20.3% so far in 2026; the trend book lost 3.3% and 7.3%.
- **Losing years**: 2015, 2017, 2022, 2025, 2026. It makes its money in a few strong years (2013, 2014, 2021, 2023).
- **Most trades lose**: 40% winners in 2020-26; the average trade is positive because the winners run (average +5.5% a trade).
- **The 250-session-high neighbour did better in 2020-26** (+12.1% / 20.1%) but failed the 2009-12 check in design; the pick stays.
- The panel holds today's listed stocks (companies that left earlier are missing). The loss check removed 54 of 3,213 payer
  signals in 2023-26: dividend payers rarely post losses, which supports the dividend record as the profitable-company test.
- 2020-26 was fresh for this rule, not for trend ideas in general: rounds 27, 29, 45 and 67 looked at trend breakouts there.

## 8. Today (16 Dec close)
The weather is deep (market momentum -3.44): the trend book holds nothing and buys nothing until it clears. Your swing
strategies are the ones buying now; the handoff means the two books do not compete for the same money this week.
