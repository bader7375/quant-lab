# Round 141 results: the forecast as a scale, how much to buy of each rebound share (25 December 2026)

**In one line:** no. Buying less of the wild shares and more of the sleepy ones did not make the rebound rule reliably better. The gate asked for five of six older US windows and two of three foreign ones. The best version got three and none. By the plan it ends here; 2020-26 was not opened for this question, and the rule keeps its simple sizes.

Words: "+x / y" = growth a year / worst fall in %. **A** = growth for each point of worst fall. **B** = reward for risk (average monthly gain / swing of the monthly gains, a year). Waiting money earns nothing, costs 0.4% a round trip.

## Practice, every version
| | S0 the rule as it is | S1 same swing in every place | S2 S0, scaled | S3 only between shares | S4 only over time |
|---|---|---|---|---|---|
| US 1972-79 | +3.1/8.1 A 0.39 B 0.75 | +3.8/5.5 **0.70 0.96** | +2.6/5.1 **0.51 0.86** | +2.7/5.1 **0.53 0.81** | +3.2/8.2 **0.40 0.81** |
| US 1980-89 | +4.9/14.5 A 0.34 B 1.05 | +5.2/10.8 **0.48 1.38** | +4.1/10.4 **0.40 1.06** | +4.2/12.2 **0.35 1.11** | +4.8/12.4 **0.38** 0.99 |
| US 1990-99 | +7.9/10.6 A 0.74 B 1.29 | +6.0/12.2 0.49 **1.42** | +5.3/8.3 0.63 **1.46** | +5.8/7.9 0.73 **1.47** | +7.2/11.3 0.63 1.29 |
| US 2000-03 | +9.1/8.5 A 1.07 B 1.24 | +6.1/10.4 0.59 0.98 | +4.7/6.0 0.78 1.13 | +5.8/5.2 **1.13 1.29** | +6.8/7.4 0.93 1.06 |
| US 2004-12 | +4.1/12.1 A 0.34 B 0.92 | +4.3/10.6 **0.41 1.11** | +3.1/8.0 **0.39** 0.91 | +3.1/9.4 0.33 **0.96** | +3.6/9.9 **0.36** 0.69 |
| US 2013-19 | +4.9/6.9 A 0.71 B 1.20 | +3.8/8.4 0.46 1.16 | +3.5/5.2 0.67 1.18 | +3.2/6.2 0.52 1.14 | +5.5/6.7 **0.83 1.23** |
| 11 countries 1997-2000 | +18.3/7.6 A 2.40 B 2.38 | +13.8/10.3 1.33 1.87 | +11.7/6.9 1.70 2.20 | +14.0/8.1 1.72 2.18 | +15.2/6.3 2.40 **2.41** |
| 21 countries 2004-12 | +16.2/26.8 A 0.60 B 1.68 | +14.9/25.4 0.58 1.65 | +11.9/17.4 **0.69 1.73** | +11.2/24.7 0.45 1.43 | +16.8/18.5 **0.91 1.95** |
| 21 countries 2013-19 | +18.1/11.5 A 1.57 B 2.38 | +14.4/13.2 1.09 2.10 | +12.1/10.1 1.20 2.29 | +12.1/10.5 1.16 2.23 | +18.3/10.8 **1.69 2.44** |

(Bold = better than S0. The growth in the other countries is before the real cost of trading there and is not a promise.)

| | average gain over S0, six US windows | US windows better in A / in B | foreign windows better in A / in B |
|---|---|---|---|
| **S1** (highest, so chosen) | +7.9% | 3 / 4 of 6 | **0 / 0 of 3** |
| S2 | +2.8% | 3 / 3 | 1 / 1 |
| S3 | +3.8% | 3 / 5 | 0 / 0 |
| S4 | -1.9% | 4 / 2 | 2 / 3 |

**Gate: not passed.** S4 (smaller buys when the whole market is wild) was better abroad, but not at home, and it was not the version chosen. Nothing of this may be picked afterwards.

## What it corrects
Round 140 showed as a side result that sizes by the swing helped in all three of its windows (0.83 to 0.88, 0.30 to 0.33, 0.55 to 0.61). That was measured on a side path: closes instead of opens, other windows, no limits on the number of places. **With the rule's own engine it does not hold.** The side result is withdrawn.

## Why, in plain words
A wild share swings more, but after a sharp dip it also bounces more. The reward for each unit of swing is about the same for sleepy and for wild shares. So shrinking the wild ones takes away gain and risk together. The forecast is right about the swing, and the swing is already paid for in the bounce.

## Checks (`second141.py`, separate plain code)
- Forecast of 1,000 shares on 40 evenings straight from the closes: the same (largest difference 0.000%).
- Planned size against the size in the account for 3,963 and 3,959 trades: the same. The growth of the account equals the sum of size x result (S0 236 against 230 in logarithms, S1 205 against 200; the rest is compounding).
- *My guess* was six in ten for the gate. Wrong.
