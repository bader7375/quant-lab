# Round 106 results: a second engine for calm weather, "the Leaders" (plan in PREREG.md, written and pushed before the exam)

**The answer in short.** Growth a year / worst fall, whole account, after 0.4% a round trip, idle money earning nothing:

| | 2013-19 | **2020-26** | **2023-26** |
|---|---|---|---|
| Strategy A alone (what you trade) | +2.6% / 5.9% | +1.1% / 3.8% | +0.9% / 3.4% |
| **A + the Leaders, 75%** (the exam) | +11.2% / 12.9% | **+11.4% / 9.3%** | **+5.1% / 9.3%** |
| A + the trend book with the ranker, 75% (round 105) | +9.8% / 12.8% | +12.5% / 18.1% | +8.9% / 12.5% |

1. **The exam was passed: all 7 tests held.** The rule, its settings and the tests were pushed before 2020-26 was opened, and it was opened once.
2. **It is not proof.** A book of the same stock model's favourites had already been seen on 2020-26 (Core v2, rounds 27 and 45). These years could
   fail the idea; they could not prove it. The judge is the paper record that starts on 24 December 2026.
3. **The Leaders are not the first choice.** The plan said they go first only if they earn more for each point of worst fall in both periods.
   They do in 2020-26 (1.23 against 0.69), not in 2023-26 (0.55 against 0.71). So round 105's trend book with the ranker stays first in line.
4. **The weekday of the decision matters a lot**, which means luck is in these numbers. The average of the five weekdays is the fair guess: 2020-26
   +11.2% a year with a 12.8% fall, 2023-26 only +4.4%. The two worst weekdays made about +1.5% a year in 2023-26 with falls of 16% and 19%.
5. **It did not clearly carry over to other countries.** The line was 17 of 24 markets better than random; it was 16. And the gain over chance has been
   shrinking, here and abroad.
6. **Nothing you trade has changed.** Whether a calm engine is used at all, which one, and with which share is your decision (PENDING.md, 27).

Plain words: *growth a year* = what the whole account gained in an average year. *Worst fall* = the deepest drop from an earlier high. *Weather* = the
market's own strength: calm, clouds, storm, deep storm. *The ranker* = the trained stock model that already sits in your live gates.

## The rule (fable/leaders.py, unchanged since commit 5e0b868)
1. It works only in calm weather: market momentum above -0.59, and the last 20 sessions not worse than -1.5 units of the market's normal swing.
2. Once a week, at the close of the week's fifth session: sell a holding whose rank is below 50%; fill the free places with the highest-ranked
   liquid stocks at 90% or more. Ten places of 7.5%. Orders for the next open.
3. After any close with the weather out: sell everything at the next open.

Strategy A runs beside it unchanged (10 places of 2.5%) and is served first. In 13 years no buy was missed for lack of cash.

## The seven tests
| # | Test (needed) | Result | Held |
|---|---|---|---|
| 1 | 2020-26: at least 5 points a year above A alone, fall at most 20% | 10.3 points above, fall 9.3% | yes |
| 2 | 2023-26: at least 3 points above A alone, fall at most 20% | 4.2 points above, fall 9.3% | yes |
| 3 | Costs of 0.8%, and every trade a day late: 3 points above A in 2020-26, above 0 in 2023-26 | +9.7% and +11.0%; +3.5% and +4.8% | yes |
| 4 | All 18 neighbours 3 points above A in 2020-26; at least 14 with a fall of at most 22% | the weakest +7.7%; 18 of 18, the deepest fall 19.7% | yes |
| 5 | Beats 90% of 200 random-pick books in 2020-26, 75% in 2023-26 | 98% and 90% | yes |
| 6 | Truncation on 2021-06-30 and 2025-06-30: every trade identical | 510 and 722 trades, 0 different | yes |
| 7 | Settings chosen again every January beat A alone in 2020-26 | +9.2% a year (fall 15.7%) against +1.1% | yes |

Before it, on 2013-19 only: the data check held (+11.2% / 12.9%; needed at least 5% and at most 25%). Leaving loss-making companies out changed nothing
there (Yahoo's accounts start in 2022), so by the plan they stay in.

Test 7 deserves a second look: re-tuning every January made *less* than the fixed rule (2023-26: +2.5% a year, fall 15.7%). Do not tune this rule.

**The exam (live panel), every variant**

| growth a year / worst fall | 2013-19 | 2020-22 | 2020-26 | 2023-26 | buys a year | won | average |
|---|---|---|---|---|---|---|---|
| A alone | +2.6% / 5.9% | +1.3% / 3.8% | +1.1% / 3.8% | +0.9% / 3.4% |  |  |  |
| Leaders alone | +8.4% / 11.9% | +18.8% / 6.6% | +10.2% / 11.1% | +4.2% / 11.1% | 50 | 50% | +2.6% |
| RULE | +11.2% / 12.9% | +20.4% / 6.9% | +11.4% / 9.3% | +5.1% / 9.3% | 50 | 50% | +2.6% |
| A + Leaders 25% | +5.5% / 7.9% | +7.6% / 4.5% | +4.6% / 4.5% | +2.4% / 3.7% | 50 | 50% | +2.6% |
| A + Leaders 50% | +8.4% / 9.9% | +14.0% / 5.8% | +8.1% / 6.2% | +3.8% / 6.2% | 50 | 50% | +2.6% |
| daily | +14.7% / 12.1% | +21.4% / 9.6% | +11.2% / 9.8% | +4.0% / 9.8% | 87 | 48% | +1.7% |
| 8 places | +12.2% / 13.8% | +18.4% / 7.3% | +10.1% / 13.7% | +4.2% / 13.7% | 39 | 48% | +2.6% |
| 12 places | +10.8% / 13.6% | +20.4% / 7.0% | +10.9% / 11.0% | +4.3% / 11.0% | 60 | 48% | +2.5% |
| 15 places | +9.8% / 13.9% | +19.2% / 7.8% | +11.0% / 10.4% | +5.2% / 10.4% | 75 | 48% | +2.3% |
| buy line 85% | +11.2% / 12.9% | +19.8% / 6.9% | +11.2% / 9.3% | +5.1% / 9.3% | 50 | 49% | +2.5% |
| buy line 95% | +10.7% / 13.8% | +19.4% / 7.6% | +10.9% / 11.5% | +4.9% / 11.5% | 46 | 49% | +2.7% |
| sell line 40% | +12.2% / 13.3% | +20.3% / 7.1% | +10.6% / 13.5% | +3.8% / 13.5% | 47 | 50% | +2.8% |
| sell line 60% | +11.5% / 13.4% | +20.2% / 6.6% | +10.2% / 13.0% | +3.2% / 13.0% | 55 | 50% | +2.2% |
| sell line 30% | +10.9% / 13.0% | +20.7% / 7.1% | +10.5% / 12.4% | +3.4% / 12.4% | 43 | 50% | +2.8% |
| calm line -0.3 | +10.4% / 12.6% | +18.9% / 6.9% | +9.9% / 14.1% | +3.5% / 14.1% | 46 | 48% | +2.5% |
| calm line -0.9 | +11.2% / 14.9% | +19.9% / 11.8% | +12.1% / 13.3% | +6.6% / 13.3% | 49 | 50% | +2.8% |
| storm line -1.18 | +9.6% / 16.1% | +19.0% / 12.2% | +12.3% / 13.3% | +7.5% / 13.3% | 55 | 47% | +2.4% |
| brake -1.25 | +11.0% / 12.9% | +19.6% / 6.9% | +10.8% / 11.5% | +4.5% / 11.5% | 50 | 49% | +2.5% |
| brake -2.0 | +12.0% / 13.7% | +19.3% / 9.8% | +10.7% / 9.9% | +4.6% / 9.9% | 48 | 50% | +2.7% |
| no brake | +11.5% / 15.4% | +21.6% / 19.7% | +10.9% / 19.7% | +3.4% / 12.3% | 47 | 49% | +2.7% |
| decide at the week's 1st close | +13.1% / 11.4% | +24.3% / 6.8% | +14.2% / 11.0% | +7.1% / 11.0% | 56 | 53% | +2.9% |
| decide at the week's 2nd close | +12.9% / 12.3% | +21.1% / 7.2% | +12.8% / 9.0% | +6.8% / 9.0% | 59 | 50% | +2.5% |
| decide at the week's 3rd close | +12.9% / 11.2% | +22.5% / 9.5% | +10.1% / 15.9% | +1.6% / 15.9% | 58 | 48% | +2.3% |
| decide at the week's 4th close | +12.6% / 11.5% | +16.6% / 9.5% | +7.7% / 19.0% | +1.4% / 19.0% | 60 | 45% | +1.9% |
| costs 0.8% | +9.4% / 13.5% | +18.4% / 7.1% | +9.7% / 11.6% | +3.5% / 11.6% | 50 | 46% | +2.2% |
| a day late | +9.3% / 10.9% | +19.8% / 8.7% | +11.0% / 12.0% | +4.8% / 12.0% | 50 | 50% | +2.2% |

Random books (the same rule, stocks picked blindly), the Leaders alone:

|  | 2013-19 | 2020-22 | 2020-26 | 2023-26 |
|---|---|---|---|---|
| random books beaten | 100% | 98% | 98% | 90% |
| the middle random book's growth | +1.8% | +11.6% | +5.3% | +0.5% |

Settings chosen again every January: 2020-26 +9.2% / 15.7%, 2020-22 +18.8% / 13.0%, 2023-26 +2.5% / 15.7%

## The share of the account
**Strategy A with a second engine, idle money earning nothing**

| share for the second engine | Leaders 2013-19 | Leaders 2020-26 | Leaders 2023-26 | trend + model 2013-19 | trend + model 2020-26 | trend + model 2023-26 | half of each 2013-19 | half of each 2020-26 | half of each 2023-26 |
|---|---|---|---|---|---|---|---|---|---|
| 0% | +2.6% / 5.9% | +1.1% / 3.8% | +0.9% / 3.4% | +2.6% / 5.9% | +1.1% / 3.8% | +0.9% / 3.4% | +2.6% / 5.9% | +1.1% / 3.8% | +0.9% / 3.4% |
| 10% | +3.8% / 6.7% | +2.5% / 3.8% | +1.5% / 3.4% | +3.6% / 7.0% | +2.8% / 4.5% | +2.1% / 3.4% | +3.7% / 6.8% | +2.7% / 3.9% | +1.8% / 3.4% |
| 25% | +5.5% / 7.9% | +4.6% / 4.5% | +2.4% / 3.7% | +5.1% / 8.4% | +5.2% / 7.8% | +3.8% / 3.7% | +5.3% / 8.2% | +5.0% / 5.8% | +3.1% / 3.4% |
| 50% | +8.4% / 9.9% | +8.1% / 6.2% | +3.8% / 6.2% | +7.5% / 10.7% | +9.0% / 13.1% | +6.4% / 8.1% | +8.0% / 10.2% | +8.6% / 9.3% | +5.1% / 6.4% |
| 75% | +11.2% / 12.9% | +11.4% / 9.3% | +5.1% / 9.3% | +9.8% / 12.8% | +12.5% / 18.1% | +8.9% / 12.5% | +10.7% / 12.2% | +12.1% / 12.6% | +7.1% / 9.5% |

**Strategy A with a second engine, idle money earning the US T-bill rate**

| share for the second engine | Leaders 2013-19 | Leaders 2020-26 | Leaders 2023-26 | trend + model 2013-19 | trend + model 2020-26 | trend + model 2023-26 | half of each 2013-19 | half of each 2020-26 | half of each 2023-26 |
|---|---|---|---|---|---|---|---|---|---|
| 0% | +3.3% / 5.9% | +3.8% / 3.7% | +5.1% / 3.1% | +3.3% / 5.9% | +3.8% / 3.7% | +5.1% / 3.1% | +3.3% / 5.9% | +3.8% / 3.7% | +5.1% / 3.1% |
| 10% | +4.5% / 6.7% | +5.1% / 3.7% | +5.5% / 3.1% | +4.3% / 7.0% | +5.4% / 4.3% | +6.1% / 3.1% | +4.4% / 6.8% | +5.3% / 3.8% | +5.8% / 3.1% |
| 25% | +6.2% / 7.9% | +7.1% / 4.3% | +6.1% / 3.1% | +5.7% / 8.4% | +7.6% / 7.6% | +7.4% / 3.1% | +6.0% / 8.2% | +7.4% / 5.7% | +6.8% / 3.1% |
| 50% | +8.9% / 9.9% | +10.2% / 5.6% | +7.0% / 5.1% | +8.1% / 10.7% | +11.1% / 13.0% | +9.4% / 5.6% | +8.6% / 10.2% | +10.7% / 9.2% | +8.3% / 4.9% |
| 75% | +11.6% / 12.9% | +13.3% / 8.1% | +7.8% / 8.1% | +10.3% / 12.8% | +14.1% / 18.1% | +11.3% / 8.9% | +11.1% / 12.2% | +13.8% / 12.5% | +9.6% / 8.3% |

**The quiet finding: idle money.** All the money at the short government rate and no trades at all made +2.8% a year in 2020-26 and +4.4% in 2023-26: more
than Strategy A alone with idle cash. The plan's trades are good, but about 96% of the account waits. If that money had earned the short government rate, A alone would have made
+3.8% a year instead of +1.1% in 2020-26, and +5.1% instead of +0.9% in 2023-26, with a slightly *smaller* worst fall. That is about what
a calm engine with a 25% share adds (+3.5 and +1.5 points with the Leaders), without a deeper fall, and the two can be combined. (The rate is the US one; the riyal is tied to the dollar, so Saudi rates have been close to it. A real fund charges a fee.)

**Half of each** (addendum 2, looked at only after the exam): 0.96 and 0.74 of growth for each point of fall at 75%: between the two engines in
2020-26, a touch better than both in 2023-26. Their weekly results move together with a link of 0.65 in 2020-26 (1 = the same), so they soften each other only partly. It is a lead for
the paper record, not evidence: both halves had been seen when the idea came up. No other split was tried.

**Year by year**

| year | Strategy A alone | A + Leaders 75% | A + trend book with ranker 75% | A + half of each 75% |
|---|---|---|---|---|
| 2013 | +0.0% | +0.9% | +23.8% | +12.2% |
| 2014 | -2.8% | +21.4% | +14.7% | +18.1% |
| 2015 | +3.4% | +5.1% | +2.0% | +3.6% |
| 2016 | +14.6% | +24.8% | +17.1% | +20.9% |
| 2017 | +0.4% | -4.5% | -4.5% | -4.5% |
| 2018 | +2.7% | +16.4% | +11.6% | +14.0% |
| 2019 | +0.7% | +17.8% | +6.8% | +12.4% |
| 2020 | +3.6% | +27.3% | +10.5% | +18.9% |
| 2021 | +0.2% | +24.6% | +45.6% | +34.9% |
| 2022 | +0.3% | +10.0% | +0.7% | +5.3% |
| 2023 | +0.3% | +12.8% | +33.2% | +22.9% |
| 2024 | +0.4% | +6.2% | +7.1% | +6.7% |
| 2025 | +1.8% | +4.7% | +0.1% | +2.4% |
| 2026 | +1.2% | -2.6% | -1.8% | -2.2% |
| losing years since 2013 | 1 | 2 | 2 | 2 |
| longest wait below an old high, months | 21 | 18 | 33 | 32 |
| below its high on 2026-12-23 | 3.1% | 7.5% | 10.5% | 8.1% |
| money at work, 2013-19 | 4% | 46% | 47% | 47% |
| money at work, 2020-26 | 4% | 44% | 50% | 47% |
| money at work, 2023-26 | 4% | 41% | 48% | 45% |

Share of days on which the Leaders' weather was IN: 2013-19 67%, 2020-26 58%, 2023-26 55%

2026 so far is a losing year for every calm engine, and all of them are below their highs today. The last calm close was 10 September 2026 and the storm
began on 27 September, so they hold nothing now and cannot buy until the weather clears.

**Why the trend book reads +12.5% / 18.1% here and +11.5% / 17.8% in round 105** (75%, 2020-26): round 105 scaled the result of a full-size book. A full-size
book often runs out of cash and skips signals. Here both engines trade in one real account; at 75% the cash never runs out, so it takes every signal.

## Does it work in other countries? (information only, addendum 1 of PREREG.md)
**By the line written before the run: no. It missed by one market.** The recipe was trained on 24 other markets with no Saudi stock in it.

|  | 2007-12 | 2013-19 | 2020-26 |
|---|---|---|---|
| markets with data | 22 | 23 | 24 |
| rank link above 0 (18 needed in 2020-26) | 22 | 23 | 21 |
| the Leaders beat the middle random book (17 needed in 2020-26) | 19 | 23 | 16 |
| average rank link | +0.057 | +0.063 | +0.033 |
| average gain over the middle random book, points a year | +8.4 | +9.1 | +3.8 |

- The scores still pointed the right way in 21 of 24 markets in 2020-26 (18 were needed), but the book beat the middle random book in only 16 (17 were needed).
- **The gain over random picks more than halved after 2020**: from about 9 points a year to about 4. Tadawul shows the same slope: 6.6 points above the middle
  random book in 2013-19, 4.9 in 2020-26, 3.7 in 2023-26. Expect the last four years, not the exam's average.
- In Japan and Switzerland the recipe did harm in 2020-26: it beat only 2 and 1 of 100 random books.
- The lists hold only today's large companies, so the growth numbers are flattered; only the comparison inside a market means something.

<details><summary>Every market</summary>

| market | stocks | places | 2007-12: link / Leaders / middle random / beats | 2013-19: link / Leaders / middle random / beats | 2020-26: link / Leaders / middle random / beats |
|---|---|---|---|---|---|
| dubai | 17 | 3 | no data | no data | +0.102 / -0.3% / +1.6% / 18% |
| egypt | 17 | 3 | +0.033 / -1.1% / -1.7% / 70% | +0.051 / +13.1% / +6.8% / 90% | +0.059 / +30.9% / +21.7% / 88% |
| kuwait | 15 | 3 | no data | +0.150 / +2.3% / +1.9% / 60% | +0.059 / +9.4% / +2.5% / 99% |
| china | 48 | 5 | +0.049 / +22.4% / +12.4% / 100% | +0.051 / +13.5% / +9.9% / 82% | +0.056 / +3.9% / -3.6% / 97% |
| malaysia | 36 | 4 | +0.046 / +14.5% / +9.2% / 88% | +0.085 / +13.8% / +2.0% / 100% | +0.048 / -1.8% / +0.1% / 38% |
| turkey | 44 | 4 | +0.061 / +24.5% / +11.7% / 99% | +0.039 / +16.4% / +3.9% / 100% | +0.044 / +51.0% / +30.8% / 100% |
| indonesia | 47 | 5 | +0.053 / +35.0% / +22.0% / 97% | +0.058 / +16.3% / +4.5% / 96% | +0.044 / +8.8% / -0.2% / 97% |
| hongkong | 51 | 5 | +0.072 / +35.9% / +11.9% / 100% | +0.031 / +17.5% / +1.1% / 100% | +0.044 / -0.0% / -6.9% / 96% |
| canada | 47 | 5 | +0.047 / +9.0% / +4.5% / 89% | +0.048 / +14.7% / +6.9% / 98% | +0.043 / +15.2% / +7.8% / 96% |
| thailand | 38 | 4 | +0.070 / +25.2% / +24.1% / 58% | +0.066 / +14.1% / +3.1% / 99% | +0.039 / +10.0% / -0.7% / 96% |
| mexico | 27 | 3 | +0.067 / +24.8% / +13.8% / 98% | +0.096 / +9.7% / +0.4% / 100% | +0.035 / +5.3% / +5.7% / 43% |
| qatar | 23 | 3 | +0.047 / -1.2% / -1.1% / 48% | +0.097 / +18.3% / +7.6% / 98% | +0.035 / +2.7% / -1.1% / 86% |
| us | 114 | 11 | +0.047 / +6.7% / +0.9% / 96% | +0.043 / +21.6% / +11.8% / 100% | +0.033 / +15.6% / +7.2% / 99% |
| korea | 47 | 5 | +0.067 / +26.7% / +11.7% / 95% | +0.041 / +8.0% / -1.1% / 100% | +0.032 / +8.5% / +7.4% / 53% |
| india | 73 | 7 | +0.068 / +27.2% / +13.1% / 100% | +0.084 / +20.9% / +6.2% / 100% | +0.031 / +22.5% / +9.7% / 100% |
| france | 43 | 4 | +0.033 / -2.5% / -6.7% / 88% | +0.035 / +8.4% / +1.5% / 100% | +0.023 / +4.8% / +0.6% / 88% |
| southafrica | 37 | 4 | +0.082 / +18.7% / +3.7% / 100% | +0.069 / +6.4% / -2.1% / 99% | +0.022 / +3.4% / -1.1% / 82% |
| germany | 49 | 5 | +0.089 / +16.7% / +3.5% / 100% | +0.061 / +6.9% / +1.6% / 98% | +0.019 / +3.6% / +0.3% / 78% |
| taiwan | 50 | 5 | +0.016 / +1.7% / +8.3% / 6% | +0.042 / +8.8% / +5.5% / 83% | +0.018 / +9.9% / +11.6% / 40% |
| uk | 60 | 6 | +0.059 / -5.7% / -4.8% / 35% | +0.100 / +10.0% / -1.1% / 100% | +0.018 / -3.9% / -3.7% / 47% |
| brazil | 36 | 4 | +0.063 / +26.6% / +14.4% / 100% | +0.026 / +21.9% / +12.2% / 97% | +0.016 / -2.9% / -1.4% / 34% |
| japan | 60 | 6 | +0.054 / +4.5% / -0.9% / 94% | +0.063 / +15.1% / +7.2% / 100% | -0.005 / -0.7% / +8.7% / 2% |
| switzerland | 30 | 3 | +0.050 / +14.3% / -0.1% / 100% | +0.051 / +10.9% / +4.2% / 98% | -0.008 / -7.0% / +2.5% / 1% |
| australia | 48 | 5 | +0.076 / +13.4% / +2.9% / 99% | +0.065 / +23.6% / +8.7% / 100% | -0.010 / +4.2% / +2.7% / 72% |

</details>

## The design years: everything that was looked at (2004-19 only)
About 200 variants, on the cleaned Tadawul library (prices without dividends). The full lists are in explore_a.out to explore_i.out and r106_design.out.

| Question | File | What was found |
|---|---|---|
| Can the trend book be improved without the ranker? | explore_a (41 variants) | **No.** No entry, exit, stop, size or market filter beat round 104's rule in all four periods |
| A book of the ranker's favourites: which lines, how many stocks? | explore_b, explore_c (about 80 runs) | Wide lines (buy 90%+, sell under 50%) trade half as often as narrow ones and earned more. A faster score with daily decisions needs 240 trades a year and loses most of the gain at 0.8% costs |
| Where does its return come from? | explore_d (10) | Calm weather paid in all four periods. In a storm that is not yet deep the favourites fell with the market in three of the four, and swung one and a half to three times as wildly |
| Two engines in one account, and brakes | explore_e, explore_f (62) | Selling at the end of calm weather, plus one fast brake (the market's last 20 sessions), made the falls smaller in all four periods. The other brakes helped in the bubble years and cost growth later |
| Is it the choice of stocks, or only the calm weather? | explore_g (27) | Both. Random picks in calm weather make money too, but the Leaders beat 90-100% of random books in every period |
| The practical shape, weekly or monthly, re-choosing the settings | explore_h (12) | Monthly and two-weekly decisions were worse. Re-choosing every year was worse than a fixed rule (2013-19: +5.9% / 25.2%) |
| Which day of the week? | explore_i (16) | No day is reliably best, and the day alone moves growth by 2 to 10 points a year |
| A ranker trained on the long history (since 2002) | ic.out | Slightly better readings in 2013-19 (0.123 against 0.113), nearly all from 2013. The live ranker stays |

**Design years (Tadawul library), every variant**

| growth a year / worst fall | 2004-08 | 2009-12 | 2013-16 | 2017-19 | buys a year | won | average |
|---|---|---|---|---|---|---|---|
| A alone | +2.0% / 14.0% | +3.3% / 4.2% | +0.4% / 7.3% | +1.9% / 3.2% |  |  |  |
| Leaders alone | +30.1% / 28.7% | +18.5% / 12.4% | +9.7% / 11.2% | +4.8% / 8.6% | 71 | 52% | +3.4% |
| RULE | +32.5% / 30.2% | +22.3% / 12.6% | +10.1% / 16.0% | +8.3% / 6.7% | 71 | 52% | +3.4% |
| A + Leaders 25% | +12.5% / 17.6% | +9.9% / 7.4% | +3.6% / 10.1% | +3.6% / 4.3% | 71 | 52% | +3.4% |
| A + Leaders 50% | +22.7% / 23.1% | +16.2% / 10.6% | +6.9% / 13.2% | +5.2% / 5.5% | 71 | 52% | +3.4% |
| daily | +36.7% / 30.4% | +23.9% / 12.4% | +13.0% / 15.9% | +6.8% / 10.9% | 123 | 52% | +2.2% |
| 8 places | +32.9% / 30.7% | +20.2% / 13.2% | +11.0% / 16.8% | +8.2% / 7.0% | 57 | 52% | +3.4% |
| 12 places | +29.0% / 29.0% | +22.1% / 12.4% | +10.2% / 16.8% | +7.1% / 7.4% | 86 | 52% | +3.2% |
| 15 places | +26.4% / 28.1% | +18.9% / 12.8% | +11.2% / 16.1% | +7.0% / 6.3% | 104 | 51% | +3.0% |
| buy line 85% | +32.1% / 29.2% | +22.3% / 12.6% | +10.1% / 16.0% | +8.3% / 6.7% | 73 | 52% | +3.4% |
| buy line 95% | +27.6% / 30.2% | +20.4% / 11.4% | +10.6% / 15.5% | +7.1% / 6.9% | 63 | 51% | +3.5% |
| sell line 40% | +32.5% / 28.6% | +22.1% / 12.9% | +9.2% / 17.6% | +8.0% / 6.9% | 62 | 51% | +3.8% |
| sell line 60% | +32.9% / 29.3% | +23.9% / 12.8% | +10.8% / 17.1% | +9.3% / 6.5% | 84 | 52% | +3.0% |
| sell line 30% | +34.0% / 29.9% | +24.2% / 12.4% | +9.1% / 18.2% | +7.3% / 8.7% | 56 | 50% | +4.6% |
| calm line -0.3 | +29.9% / 30.2% | +18.6% / 14.3% | +7.0% / 14.6% | +7.3% / 8.4% | 66 | 52% | +3.2% |
| calm line -0.9 | +38.1% / 29.1% | +25.4% / 11.3% | +7.7% / 25.6% | +7.5% / 7.7% | 72 | 52% | +3.6% |
| storm line -1.18 | +37.2% / 29.1% | +28.0% / 11.5% | +7.7% / 24.5% | +6.2% / 9.0% | 75 | 51% | +3.6% |
| brake -1.25 | +32.9% / 27.0% | +18.8% / 12.6% | +9.1% / 16.0% | +8.3% / 6.7% | 71 | 52% | +3.2% |
| brake -2.0 | +32.8% / 36.4% | +21.1% / 12.6% | +9.2% / 16.0% | +7.2% / 9.7% | 70 | 53% | +3.4% |
| no brake | +28.7% / 36.0% | +19.5% / 12.6% | +8.5% / 18.6% | +9.5% / 9.7% | 66 | 54% | +3.4% |
| decide at the week's 1st close | +35.3% / 31.8% | +21.4% / 13.8% | +8.6% / 18.8% | +6.9% / 9.8% | 72 | 51% | +3.4% |
| decide at the week's 2nd close | +25.8% / 34.9% | +14.6% / 16.1% | +10.5% / 14.5% | +3.8% / 14.1% | 74 | 49% | +2.6% |
| decide at the week's 3rd close | +32.2% / 36.1% | +14.4% / 16.2% | +9.3% / 18.1% | +5.1% / 9.3% | 73 | 49% | +2.9% |
| decide at the week's 4th close | +28.8% / 34.7% | +14.6% / 14.8% | +9.8% / 13.7% | +6.6% / 11.3% | 74 | 49% | +2.8% |
| costs 0.8% | +29.1% / 30.6% | +19.4% / 12.8% | +8.1% / 17.4% | +6.2% / 7.7% | 71 | 50% | +3.0% |
| a day late | +30.6% / 37.5% | +20.0% / 11.4% | +11.2% / 15.5% | +5.4% / 11.2% | 71 | 52% | +3.2% |

Random books beaten by the Leaders alone: 2004-08 92%, 2009-12 100%, 2013-16 90%, 2017-19 100%

2004-08 holds the bubble of 2005 and the crash of 2006. Those gains will not come back; a 30% fall can.

## Data, and what repeats
- **Everything was rebuilt from zero** for this round (prices, features, all 224 ranker models, the market model), because the old work folder was gone. The new
  frozen panel runs from 2010-02-22 to 2026-12-23 (273 stocks).
- **Known results came back.** Price-only rules and the plain trend book: identical. Round 104's trades: 28 of 704 differ, the same 28 the handoff
  expected. Round 105's trades: 163 of 598 differ, because every ranker model was trained again, yet the result is the same (2020-26 +13.5% / 20.9%;
  2013-19 +9.2% / 13.2% against +9.8% / 12.7%; 2023-26 +10.2% / 17.2% against +9.6% / 18.3%).
- **So a retrain alone moves a yearly number by up to 0.7 points.** Differences smaller than that between two rules mean nothing. The terminal's Strategies
  screen uses the daily retrain and can differ from this page by a few tenths.
- **Replay by hand:** following the Leaders' daily orders one day at a time since 2013 gives 695 trades, the same 695 as the test, 0 different
  (`fable/leadersbook.py check`).
- **Truncation:** identical on the library (cuts 2008, 2012, 2017, models included) and on the live panel (cuts 2021, 2025).

## What could go wrong
- About 50 buys and 50 sales a year. Your plan alone has about nine buys. Every one is a chance to be late or to skip.
- The gain comes in a few strong years (2014, 2016, 2020, 2021). A year or two of nothing, or a loss, is normal: 2017 -4.5%, 2026 -2.6%.
- The last four years were much weaker than the ones before: +5.1% a year, when money at the short government rate made +4.4% with no fall. In those years only
  37 of 100 of the Leaders' trades made money.
- The stocks it holds are liquid by the rule (SAR 3m a day), but on a day the weather turns, ten positions are sold at one open.
- Only stocks that are listed today are in the live panel, which flatters every rule on it a little.

## Files
`r106.py` (design, d2, confirm), `mix106.py` (shares), `both106.py` (half of each), `years106.py`, `world106.py` (other markets), `tables106.py` (prints every
table above from the result files), `labtext106.py` (the terminal's Leaders screen), `r106_*.json/.out/.csv`.
