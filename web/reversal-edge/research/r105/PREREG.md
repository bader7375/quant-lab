# Round 105 plan: can a trained model help decide? (written before any 2020-26 run of this round)

Your question (2026-12-17): "what if we train model to understand the market and help with taking decision"

## What already exists
Two trained models are part of your live gates since rounds 26-27, both retrained on past data only (walk-forward):
- the **market model**: 16 market measures (market returns over 1-60 sessions, breadth, volatility, dispersion, oil, the S&P 500,
  the KSA fund, VIX) -> the whole market's next 20 sessions;
- the **stock ranker** (ranker C): 42 measures per stock -> which stocks do better than the others over the next 20 sessions.
Models that tried to pick trades, exits or rebound odds (rounds 62, 95, 96, 97) did not beat simple rules. Round 27 found extra
market measures made the market model worse. What had not been tested: a model deciding **how much money an engine uses**.

## Exploration (design years only; explore105.py, explore105b.py; the live panel cut at 2019-12-31)
- The market model against the next 20 sessions of the equal-weight market, 2013-19: rank correlation +0.016 (2013-16 +0.047,
  2017-19 -0.074); next-20-session results by the model's fifth are not in order. It barely predicts the market.
- Steering the trend book (round 104) with it, 2013-19 (growth / worst fall / ratio): round 104 rule +9.3% / 14.1% / 0.66; buy only
  when the model is positive +4.7% / 13.6% / 0.34; out whenever it is negative -1.8% / 12.4%; weather + out in its lowest fifth
  +4.1% / 13.1% / 0.31. A volatility dial without a model: 0.47-0.61. **All worse: the market model is not taken further (H1 fails
  on the design years, so 2020-26 is not opened for it).**
- The stock ranker on the trend book's signals, 2013-19: every signal as a trade, lowest quarter of the ranker +2.1% a trade (40% won),
  highest +8.4% (54%); lowest and highest the same in both halves, the middle quarters out of order. The book with only signals the
  ranker puts at 50% or higher (the live gate's own line, not tuned): +9.7% / 12.7% / 0.77. Nearby lines: 30% 0.61, 40% 0.67,
  45% 0.71, 55% 0.82, 60% 0.58, 70% 0.65. **Not smooth: at 60% it is worse than no filter.**

## The one test (H2): the trend book with the ranker filter at 50%
Rule: round 104's trend book (frozen data and engine of research/r104), buying only signals the ranker puts at 50% or higher at
the signal close. Everything else unchanged. Data: `<work>/r100_snapshot.pkl` (ranker readings frozen on 2026-12-16) and the frozen
dividend record. 2020-26 is opened once.
**PASS only if all hold:**
1. 2020-26 and 2023-26: ratio (growth / worst fall) above round 104's (0.46 and 0.33), growth at most 1 point a year lower;
2. the 45% and 55% lines: 2020-26 ratio above 0.46 as well;
3. growth above 0 in 2020-26 with 0.8% costs and with every trade a day late;
4. truncation test (cuts 2016-06-30, 2021-06-30, 2025-06-30): every trade sold by the cut and every position open at the cut identical.
Every line (30% to 70%) is reported for 2020-26 and 2023-26.

**Even on a PASS it can only be an option shown next to the plain trend book, because of two known costs:** its 60% neighbour was
worse than no filter on the design years, and the ranker's past readings move slightly when the live pipeline refits it each
day (about 2 in 100 past readings), so a daily replay would drift from the tested trades. Nothing you trade changes.
