# Round 97 results: Reversal Odds - NO INDICATOR (plan in PREREG.md, pushed before any run)
Scripts and outputs: `r97.py build` (events, 38 features, reversal outcomes, yearly models for both markets; nothing judged),
`r97.py design` (r97_design.out, r97_design.json). Features and outcomes: `fable/pick.py` (round 97 part).

## Verdict: no indicator; the confirm years were not opened
The plan let the forecast reach 2020-26 only if, in every design era of both markets, it sorted reversals better than a
volatility-only forecast (stretch Z and volatility alone) and its odds were within 5 points of what happened. Its odds failed in
every era (12 to 30 points off). Its sorting failed in two of the three: in Saudi 2006-12 it edged the volatility-only forecast
(0.473 against 0.462), but both sorted worse than a coin there. (Corrected 2026-12-15: this paragraph first said it failed both
tests in every era.)

| design era | events | back to normal within 40 sessions | AUC, the model | AUC, volatility only | calibration error |
|---|---|---|---|---|---|
| Saudi 2006-12 | 2,323 | 60% | 0.473 | 0.462 | 29.5 points |
| Saudi 2013-19 | 1,952 | 73% | 0.473 | 0.574 | 19.0 points |
| US 200 2006-19 | 2,725 | 71% | 0.540 | 0.563 | 11.7 points |
AUC: 0.5 = a coin, 1 = perfect sorting. Calibration error: the average gap between the stated odds and what happened, over ten bands
of odds. Example (Saudi 2013-19): stocks given 90% odds got back to normal 64% of the time; stocks given 30% got back 77% of the
time. The 10 and 20-session odds were no better (AUC 0.44 to 0.58). The likely-dip forecast was off by 10 to 15 points.

## What it shows
- With these inputs, whether and when a stretched stock gets back to normal was not predictable beyond its base rate: about 7 in
  10 did within 40 sessions in both markets (60% in Saudi 2006-12).
- The learned model did worse than the two-input volatility forecast in Saudi 2013-19 and the US (0.473 against 0.574, 0.540
  against 0.563); in Saudi 2006-12 both were below a coin (0.473 and 0.462). More inputs did not help, the same lesson as rounds 95-96.
- What volatility does decide is how far normal is: the room to normal (the price where the stretch is gone) is a measurement,
  not a forecast, and it is larger for volatile stocks. That is the likely reason "most volatile first" earns more (rounds 95-96).

## What follows
Nothing live changes. The terminal shows what can be measured instead of odds that failed: room to normal for every stretched
stock, Bollinger Bands and %B on every chart, and the past base rate (how many stretched stocks got back to normal within 40
sessions), labelled as history, not a forecast.
