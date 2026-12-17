# Round 105 results: can a trained model help decide? (plan in PREREG.md; explore105*.py, r105.py, info105.py)

**Answer in two parts.**
- **A model of the market: no.** The market model in your live gates barely predicts the market's next 20 sessions (rank
  correlation +0.016 in 2013-19, where 0 means no link). Using it to decide when the trend book holds money cut growth by half or
  more on the design years, so it was stopped there (2020-26 not opened for it). A volatility dial without a model did not help either.
- **A model of the stocks: yes, as a filter.** The stock ranker (ranker C, also in your live gates) tells weaker trend signals from
  stronger ones. The trend book buying only signals the ranker puts at 50% or higher passed its registered test on 2020-26.

## H1: the market model deciding how much money the trend book uses (design years only)
| 2013-19 | growth a year / worst fall / ratio |
|---|---|
| round 104 rule (weather decides) | +9.3% / 14.1% / 0.66 |
| buy only when the market model is positive | +4.7% / 13.6% / 0.34 |
| out whenever the market model is negative | -1.8% / 12.4% / -0.14 |
| weather, and out when the model is in its lowest fifth | +4.1% / 13.1% / 0.31 |
| volatility dial (no model), target 20% a year | +9.2% / 15.2% / 0.61 |

## H2: the trend book with the stock ranker filter (registered test, 2020-26 opened once)
| ranker line | 2013-19 (design) | **2020-26** | **2023-26** | 2013-26 |
|---|---|---|---|---|
| none (round 104) | +9.3% / 14.1% / 0.66 | +10.4% / 22.4% / 0.46 | +7.4% / 22.4% / 0.33 | +9.9% / 22.4% / 0.44 |
| 30%+ | +8.8% / 14.5% / 0.61 | +11.8% / 21.1% / 0.56 | +8.5% / 19.9% / 0.43 | +10.3% / 21.1% / 0.49 |
| 40%+ | +9.0% / 13.4% / 0.67 | +12.7% / 20.8% / 0.61 | +8.5% / 19.6% / 0.44 | +10.9% / 20.8% / 0.52 |
| 45%+ | +9.5% / 13.5% / 0.71 | +12.9% / 20.8% / 0.62 | +8.9% / 18.4% / 0.48 | +11.2% / 20.8% / 0.54 |
| **50%+ (the live gate's own line)** | +9.8% / 12.7% / 0.77 | **+13.5% / 20.9% / 0.65** | **+9.6% / 18.3% / 0.52** | +11.6% / 20.9% / 0.56 |
| 55%+ | +9.6% / 11.7% / 0.82 | +13.8% / 20.1% / 0.69 | +10.0% / 17.7% / 0.57 | +11.7% / 20.1% / 0.58 |
| 60%+ | +8.5% / 14.7% / 0.58 | +13.8% / 19.7% / 0.70 | +10.0% / 18.2% / 0.55 | +11.2% / 19.7% / 0.57 |
| 70%+ | +8.3% / 12.8% / 0.65 | +14.2% / 18.0% / 0.79 | +10.2% / 16.0% / 0.64 | +11.2% / 18.0% / 0.62 |

| registered check | result | |
|---|---|---|
| 1. better ratio than round 104 in 2020-26 and 2023-26, growth not more than 1 point lower | 0.65 vs 0.46; 0.52 vs 0.33; growth higher | pass |
| 2. the 45% and 55% lines also better in 2020-26 | 0.62 and 0.69 vs 0.46 | pass |
| 3. growth above 0 with 0.8% costs and a day late (2020-26) | +12.4% / 21.1%; +13.1% / 18.6% | pass |
| 4. truncation (2016-06-30, 2021-06-30, 2025-06-30) | 91 / 307 / 508 sold trades and 12 / 17 / 1 open positions identical | pass |

**Verdict: PASS.** In 2020-26 every line from 30% to 70% beat no filter; on the design years the 30%, 60% and 70% lines did not, so
the gain held in the test years but was not smooth across settings in the design years.

## Information (not judged)
Per trade, 2020-26: 321 trades, 43% won, average +7.6%, held 55 sessions (no filter: 369, 40%, +5.5%, 51).

One account (growth a year / worst fall / ratio):
| | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| Strategy A alone | +2.4% / 6.0% / 0.40 | +1.2% / 3.9% / 0.31 | +1.1% / 3.3% / 0.34 |
| A + trend book 25% | +4.8% / 8.2% / 0.59 | +3.9% / 7.6% / 0.51 | +3.1% / 4.5% / 0.68 |
| A + trend book with ranker 25% | +4.9% / 8.1% / 0.60 | +4.6% / 7.6% / 0.61 | +3.6% / 3.6% / 1.00 |
| A + trend book 75% | +9.6% / 12.5% / 0.77 | +9.2% / 17.7% / 0.52 | +6.8% / 15.6% / 0.44 |
| A + trend book with ranker 75% | +9.9% / 12.2% / 0.81 | +11.5% / 17.8% / 0.65 | +8.4% / 12.1% / 0.70 |
| Swing 3 a day + trend book with ranker 50% | +7.5% / 8.2% / 0.92 | +8.0% / 12.7% / 0.63 | +5.6% / 7.6% / 0.73 |

Worst falls of the ranker version: 20.9% (January to June 2020), 18.3% (March 2024 to September 2026, and it is still 18.3% below
that high), 12.8% (2022), 12.7% (2014-17). Losing years: 2015 (-1.4%), 2017 (-4.7%), 2025 (-1.7%), 2026 (-5.7%); 2022 turned from
-1.4% to +3.3%.

## Costs of the ranker version, as registered
- On the design years the 30%, 60% and 70% lines were worse than no filter.
- The ranker's past readings move a little each day when the live pipeline refits it (about 2 in 100), so a daily replay can drift
  from the tested trades; the strategy book checks this every day ("reproduces round 105").
- It is an option next to the plain trend book in the strategy book. Nothing you trade has changed.

## Why the market model fails here
The Saudi market's direction over the next month is close to unpredictable from prices and world markets: rounds 27 (two richer
market models were worse), 45 (market timing failed in 2013-19) and this round agree. What works is reacting to the market
(the weather) and ranking stocks against each other, which is where both trained models that help you sit.
