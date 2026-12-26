# Round 144: the joined volatility forecast passed

Plan: `PREREG.md` with the dated change (pushed before the exam). Program `exam144.py`, numbers `exam144.json`, second calculation `second144.py` / `second144.json`, cut-data test `trunc144.json`.

**The idea.** Formula A (round 136) looks back. Option prices look forward. Joined = half and half, after taking out what buyers usually pay too much. The quote is always from the evening before.

52,551 cases on 351 evenings, 2020 to December 2026.

| | 2020-26 | since 2023 |
|---|---|---|
| Smaller penalty for wrong chances than formula A | **+0.67%** (t 5.2) | **+0.70%** (t 7.6) |
| floors / ceilings | +0.72 (2.6) / +0.62 (2.3) | +0.74 (4.1) / +0.66 (4.5) |
| Error of the size, 5 sessions | .295 to **.285** | .292 to **.281** |
| 10 sessions | .280 to **.263** | .265 to **.248** |
| 21 sessions | .283 to **.268** | .239 to **.225** |
| 42 sessions | .298 to **.289** | .224 to **.215** |
| Years with a smaller error | 7 of 7 | |
| The 20 safest floors 10% below, 21 sessions: broken (formula A / all shares) | 3.5 (3.6 / 12.2) of 100 | 2.5 (2.5 / 11.9) |
| the same on the worst tenth of the evenings | 18.3 (18.7 / 41.8) | |

| Line | |
|---|---|
| 1 better chances | holds (the head of research's harder t of 4 as well) |
| 2 smaller error of the size, each time, both windows | holds |
| 3 the 20 safest floors not worse, all evenings and the worst tenth | holds, by a hair |
| 4 honest promises | **floors hold; ceilings fail**: said 85.3, came 83.2; said 92.7, came 90.6. Formula A fails the same way. The page keeps showing the figure that came true |
| 5 the traps | holds |
| 6 other shares (ranked 201 to 1,000) | holds (+0.38% t 1.2; since 2023 +0.82% t 3.8) |

**The traps are the most useful finding.** Where option prices charge half as much again as the formula expects (448 cases on 182 evenings), a floor 10% below broke **24** of 100 times. Formula A had said 10, the joined forecast 14. The market knew of something. The page may warn.

**Stress** (gain 2020-26 | since 2023): quotes of the same evening +0.69 | +0.69; quotes six sessions old **-0.22** | +0.34 (so old quotes must not be used); share of the option price 25% +0.43 | +0.44, 40% +0.60 | +0.62, 60% +0.71 | +0.75, 75% +0.70 | +0.75, all of it +0.53 | +0.59; weights taught every quarter +0.51 | +0.69; option swings handed to the wrong shares -4.0 | -5.1 (as it must be).

**Second calculation:** error of the size equal to four digits; the gain worked out another way +0.68 (t 5.2) | +0.72 (t 8.0).

**What it is not.** It earns nothing by itself. Half of it is the options' own price, so nothing on the page may call an option cheap or dear because of it. Rounds 137 to 143 stand: ten ways of earning with it did not beat the plain market.

**What follows.** The page uses the joined forecast where the option price is fresh, formula A elsewhere. New quotes every evening would change the daily task: that needs a yes. No further forecast is judged on 2020-26; the clean judge is the page's own record since 25 December 2026.
