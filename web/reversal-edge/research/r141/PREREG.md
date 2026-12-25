# Round 141 plan: the forecast as a scale: how much to buy of each rebound share (written and pushed on 25 December 2026, before any of the runs below)

**Why.** Rounds 137 to 140 asked whether selling options turns a good forecast of swings into money. It does not. One side result of round 140 was better: when the *size* of each buy of the rebound rule followed the share's own swing, the reward for each point of worst fall rose in all three practice windows (0.83 to 0.88, 0.30 to 0.33, 0.55 to 0.61). That was measured on evenings' closes and on a side path. This round tests it properly, with the rule's own engine and prices.

**The idea in plain words.** Rebound 100 (rounds 109, 111) buys 5% of the account of every share in calm weather and 2.5% in bad weather, whether the share is sleepy or wild. A wild share then decides the result of the whole account. How far a share is likely to swing can be forecast well (round 136). So: buy less of a wild share and more of a sleepy one, so that every place carries the same expected swing. *The forecast does not choose the share and does not say when. It only says how much.*

**What I already know.** The rule's account in all years to 2026 with equal sizes (round 111). In round 107 "equal risk" sizes looked better on 21 other countries in 2004-19 (reward for risk 1.40 against 1.25), and about the same in a longer list. For the US nobody looked, except the side result above. 2020-26 is opened for the rule, not for its sizes: a good result there supports, it does not prove. The judge is the paper record.

## The forecast used
The average (in logarithms) of the share's swing over the last 21, 63 and 250 sessions, known on the evening of the signal. No setting is learned. *Usual swing* = the middle forecast of the 100 shares, averaged over the last 750 sessions. Every multiplier is kept between 0.33 and 1.5.

## Versions
| | size of a buy |
|---|---|
| S0 | the rule as it is: 5% calm, 2.5% bad weather |
| S1 | 5% x usual swing / the share's forecast, in both weathers (one principle for all) |
| S2 | S0 x usual swing / the share's forecast |
| S3 | S0 x tonight's middle forecast of the 100 / the share's forecast (only between shares) |
| S4 | S0 x usual swing / tonight's middle forecast (only over time) |

Places, signals, sales and costs (0.4%, next open; next close before June 2003 as before) stay. Waiting money earns nothing, as in round 111.

## Practice
US 1972-79, 1980-89, 1990-99, 2000 to May 2003, 2004-12, 2013-19; and as a second market the 21 other countries of round 107 in one account, 2004-12 and 2013-19, and the 11 countries of round 109, 1997-2000.
Two measures against S0 in the same window: **A** growth for each point of worst fall; **B** reward for risk (average monthly gain / swing of the monthly gains).
Choice: the version with the highest average gain in A and B over the six US windows. **Gate:** better than S0 in A and in B in at least five of the six US windows, and in at least two of the three foreign ones. Otherwise it ends here.

## 2020-26 and 2023-26, once, for the chosen version
| line | asked |
|---|---|
| 1 | A better than S0 in both windows |
| 2 | B better than S0 in both windows |
| 3 | at 0.8% costs and one more day late: A and B still better than S0 under the same stress in 2020-26 |
| 4 | six neighbours (forecast from 21, 63 or 250 sessions alone, from the ladder of round 136; limits 0.5 to 1.25 and 0.2 to 2): five of six better in A and B in 2020-26 |
| 5 | not luck: the same multipliers dealt out at random among the buys, 200 times: better than 90 of 100 in B, 1980-2026 |

All five: offered to the user as a second paper account beside the present one. Fewer: shown as information only.
Second calculation and a replay evening by evening (`rebound109.py` form) before any verdict.

**My guess:** gate six in ten; all five lines three in ten. The gain, if it is there, is small: a tenth more growth for the same fall, not a new source of money.
