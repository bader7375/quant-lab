# Round 97 plan: Reversal Odds - a volatility-based indicator that forecasts reversals (written 2026-12-15, before any run)

## Why
The user: "So let's build indicator that predicts reversals based on volatility. Smart one. Also add bollinger band." Rounds 95-96
found that volatility is the best guide to which stretched stock rebounds most. This round builds an indicator around volatility
that forecasts, for a stretched stock, whether and how it returns to normal, and tests the forecasts out of sample.

## What it tells you, for every stretched stock at a close
- Room to normal: how far above today's close the price is where the stretch would be gone (stretch Z 0, the swing's sell level).
  Computed exactly from prices; no model.
- Reversal odds: the chance of a close back at normal (stretch Z 0 or above) within 10, 20 and 40 sessions after a buy at the next
  open. A learned model.
- Likely dip: the middle (median) of the worst fall below the buy price before that, or within 40 sessions. A learned model.

## Events and markets
Saudi: round 95's events (every liquid stock's first close at stretch Z -2.0 or -2.5, 2002-2026; library to 2012, live panel from
2013). US: the same events on the US 200 (Yahoo; round 84's panel and cleaning), 2001-2026, with US weather from the equal-weight
average of the 200. One set of models per market.

## What the models see (all known at the close)
Round 95's 32 features (fable/pick.py) plus 6 volatility and Bollinger readings: Bollinger %B (20 sessions, 2 standard deviations),
Bollinger width, 20-session volatility over 250-session volatility, downside over upside volatility (60 sessions), the day's range
over the close (14-session average), and room to normal.

## How they are trained
One model per year and market, walk-forward: the model for year Y learns only from events whose outcome was known before
1 January of Y. LightGBM, fixed settings (8 leaves, at least 50 events a leaf, 300 rounds at 0.03, 80% of features and rows per
tree, L2 penalty 1, fixed seed, deterministic): binary log-loss for the three odds, the 0.5 quantile for the dip. Saved per year, so
a day's reading never moves afterwards.

## Baseline (the "simple volatility" forecast it must beat)
A logistic regression on stretch Z and 60-session volatility alone (the same walk-forward years).

## Years
Design: 2006-2012 (Saudi library), 2013-2019 (Saudi live panel), 2006-2019 (US). Confirm: 2020-2026 once, with a check on 2023-2026.

## How it is judged (40-session odds; the 10 and 20-session odds and the dip are reported)
- Sorting power: the AUC (0.5 = a coin, 1 = perfect) of the odds against what happened.
- Honesty of the numbers: events in ten bands of forecast odds; the gap between the forecast and what happened, averaged over the
  bands (calibration error).
- Trading use: the swing keeps "most volatile first" but skips a candidate whose odds are below the 30th percentile of its model's
  odds on its own training events. Saudi: the paper swing and the price-only swing; US: the US 200 swing. Idle money earning
  nothing, 0.4% round trip.
Design step: the indicator goes on to the confirm years only if, in every design era of both markets, its AUC is above the
baseline's and its calibration error is 5 points or less. Otherwise the round ends: no indicator.
**PASS (confirm years, once):**
1. Forecast: in 2020-26, in both markets, AUC above the baseline's and calibration error of 5 points or less.
2. Trading: with the skip rule, the Saudi paper swing has growth not lower and drawdown not higher than without it, in 2020-26 and
   2023-26.
**TRADING USE** = 1 and 2. **FORECAST ONLY** = 1 but not 2. **NO** = 1 fails.
Also reported: the US swing and the price-only Saudi swing with the skip rule; 0.8% costs and one session late; a truncation
test (odds computed with the data cut at six dates equal the full run's).

## The bias, stated now
Survivorship in the Saudi library and much stronger selection in the US 200 (chosen in 2026 by options activity: stocks that went
up). The forecasts are judged against what happened to these same stocks, so the US numbers lean optimistic.

## What follows
Nothing live changes. The terminal shows room to normal, the odds and the likely dip for every stretched stock (Saudi and US), and
Bollinger Bands on every chart, with this round's verdict next to them.
