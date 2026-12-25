# Round 138 results: can a forecast of the size of moves earn money? (25 December 2026)

**In one line:** the two main strategies did not pass. Selling insurance through the fear futures earned a little (+1.8% a year above waiting money), but owning a small piece of the S&P 500 with the same worst fall earned nearly twice that. Letting the forecast steer how much of the market you own made falls smaller in 20 of 23 countries and growth smaller too. One row, shown for information only, stands out: puts sold on the **whole market** (not on single shares) while fear is dear and easing. It was found in years already seen, so it needs its own test: round 139.

Words: *fear index (VIX)* = the swing buyers of insurance on the S&P 500 pay for, in % a year. *Fear futures* = bets on where the VIX will stand soon. *The fund* = SVXY, it earns half of what the fear futures lose each day and loses half of what they gain. *Waiting money* = short US government bills. *Time dial* = VIX divided by the three-month VIX; below 1 the curve is calm. *Middle of the VIX* = the middle of all evenings since 1990, about 18. *t* = how far from luck, 2 or more is good. "+x / y" = growth a year / worst fall in %.

## Strategy A: the insurance seller (fund with 20% of the account, only while fear is dear and easing)
In the fund when the time dial falls below 0.95 and the VIX is above its middle; out when the time dial passes 1 or the VIX falls below 0.85 times its middle. Real prices of the real fund, orders at the next opening price, 0.4% for in and out.

| line | asked | 2020-26 | 2023-26 | |
|---|---|---|---|---|
| 1 it earns, above waiting money | above 0, t 2 | +1.83 (t 1.0) | +1.22 | **fails** (not proven) |
| 2 smaller fall than always holding | smaller | 9.5 against 14.7 | 5.7 against 9.1 | holds |
| 2 more growth for each point of fall | more | 0.19 against 0.16 | 0.21 against 0.41 | **fails** |
| 2 better than the same light at other times | 90 of 100 | 77 of 100 | | **fails** |
| 3 better than the S&P 500 with the same worst fall | more growth | +4.6 against +6.1 | +5.5 against +9.3 | **fails** |
| 4 the risk stays in its cage | fall 12.5, evening -10 | 9.5, -3.6 | | holds |
| 5 late; 0.8% costs; idle money earns 0; all three | above 0 | +1.0; +1.4; +2.0; +0.9 | +1.7; +0.7; +1.5; +1.4 | holds |
| 6 neighbours above 0 | 5 of 6 | 5 of 6 (middle-term futures -0.3) | | holds |

Years above waiting money: 2020 +4.9, 2021 +8.0, 2022 -4.8, 2023 +8.9, 2024 -0.5, 2025 +1.7, 2026 -4.8. In the fund on 61 of 100 evenings, 5 round trips a year.

**Why it does not pay more** (`after138.py`): over the very same hours the S&P 500 also rose, and that explains all of it. What is left for the insurance itself is -0.8% a year (t -0.6), since 2023 -2.4% (t -2.0). In the practice years 2006-12 it was clearly positive. The premium that fear futures once paid was gone in 2020-26.

### Every version (practice: whole account in the fund, growth / worst fall; score = growth above bills for each point of fall, the worse of the two windows. Exam years: 20% of the account, growth above bills (t) / worst fall)
| version | 2006-12 | 2013-19 | score | 2020-26 | 2023-26 |
|---|---|---|---|---|---|
| A0 always in | +12.4 / 68.5 | +15.5 / 58.2 | 0.17 | +2.40 (1.0) / 14.7 | +3.74 (1.2) / 9.1 |
| A1 time dial below 1 | +21.0 / 44.0 | +4.4 / 66.4 | 0.06 | +2.28 (1.1) / 9.2 | +2.16 (0.8) / 7.6 |
| A2 VIX above my forecast | +14.4 / 68.5 | +6.0 / 57.7 | 0.09 | +1.97 (0.8) / 14.7 | +1.83 (0.7) / 7.8 |
| A3 both | +23.3 / 42.9 | -3.1 / 67.2 | -0.05 | +1.69 (0.8) / 8.2 | +0.15 (0.1) / 7.8 |
| A4 both, smaller in rough weather | +16.0 / 36.2 | -3.9 / 65.9 | -0.07 | +0.29 (0.2) / 7.8 | -0.60 (-0.2) / 7.8 |
| A5 both, larger with the overprice | +11.2 / 43.2 | -12.9 / 69.1 | -0.20 | +0.50 (0.3) / 7.5 | -0.54 (-0.2) / 7.5 |
| A6 both, else the opposite | +23.3 / 42.9 | -4.0 / 69.2 | -0.07 | not run | not run |
| A7 time dial below 1, VIX above its middle | +12.9 / 33.7 | +1.9 / 21.0 | 0.06 | +3.09 (1.7) / 7.9 | +2.16 (1.0) / 5.4 |
| A8 A1, half the share while the VIX is low | +17.2 / 35.2 | +3.9 / 44.2 | 0.07 | +2.65 (1.4) / 7.9 | +2.03 (0.9) / 6.6 |
| A9 two lines for the time dial | +23.8 / 38.0 | +1.9 / 68.3 | 0.02 | +0.59 (0.3) / 12.5 | -0.02 (0.1) / 12.5 |
| **A10 two lines, and only when dear** | +19.2 / 26.9 | +6.8 / 18.3 | **0.34** | +1.83 (1.0) / 9.5 | +1.22 (0.6) / 5.7 |

No version reaches t 2 in the exam years. The versions that use my forecast of the swing (A2 to A5) are among the weakest: the fear index already knows what the forecast knows. A choice made anew each January (A10, later A8) gives the same +1.8% and +1.2%.

## Strategy B: own the market, the forecast decides how much
B2: share = middle of all earlier forecasts / forecast, at most 1. Against a constant share of the same average size:

| line | 2020-26 | 2023-26 | 1930-49 (US) | |
|---|---|---|---|---|
| 1 smaller worst fall | in 20 of 23 countries, by 4.8 points on average | 16 of 23, by 1.1 | 76.3 against 79.1 | holds |
| 2 growth not smaller, average of the countries | **-1.65% a year** (more in 1 of 23) | -1.42% (2 of 23) | -0.4% | **fails** |
| 3 late and with 0.8% costs | 20 of 23, -1.81% | 12 of 23, -1.76% | the same | **fails** |

S&P 500 beside it: +10.1 / 19.5 against +12.4 / 27.0 for the constant share (80%), and +14.4 / 33.8 for the whole. The forecast itself is good everywhere (link with the swing that came 0.30 to 0.71). But after a storm it stays high while the market is already back.

| version (more growth a year / points less fall than a constant share) | 1960-89 | 1990-2012 | 2013-19 | score |
|---|---|---|---|---|
| B1 last 20 sessions, no forecast | -0.32 / +9.4 | -0.02 / +9.6 | -2.57 / +5.7 | -0.01 |
| **B2 middle / forecast** | -0.38 / +4.7 | +0.12 / +12.7 | -1.77 / +4.0 | -0.01 |
| B3 the same squared | -0.89 / +6.1 | -0.61 / +14.2 | -3.76 / +5.8 | -0.04 |
| B4 less only in the roughest fifth | -0.21 / +3.0 | -0.14 / +10.3 | -0.39 / +1.5 | -0.01 |
| B5 up to double | -1.38 / +4.8 | -0.14 / +14.7 | -5.76 / +3.1 | -0.14 |
| B6 more when fear is dear | | -0.84 / +7.3 | -6.37 / -5.4 | -0.42 |
| B7 back in when the curve is calm (since 2006) | | +1.99 / +12.8 (2006-12) | -1.53 / +2.6 | 0.02 against 0.04 of B2 |

## Strategy C, for information: puts on the whole market at real prices
Every second week, 5% below the price, about 30 days, sold at the bid. "Light on" = the two lines of A10.

| | rounds | 2020-26 (t) | 2023-26 (t) | trades won | worst round |
|---|---|---|---|---|---|
| **C: with a bought put 5 points lower, light on**, for each 100 at risk | 107 | +1.95 (1.2) | +1.84 (0.9) | 91 of 100 | -89.5 |
| the same, light off | 72 | -1.30 (-0.4) | +0.49 (0.3) | 86 | -100 |
| the same, always | 179 | +0.64 (0.4) | +1.09 (0.7) | 89 | -100 |
| light on, one evening late | 107 | +1.71 (0.8) | +2.78 (1.2) | 88 | -80.3 |
| light on, double cost | 107 | +1.94 (1.2) | +1.74 (0.8) | 91 | -89.5 |
| **without the bought put, light on**, for each 100 set aside | 107 | **+0.37 (5.1)** | **+0.29 (2.9)** | 90 | -3.1 |
| without the bought put, always | 180 | +0.18 (0.8) | +0.23 (2.5) | 90 | -31.4 |
| 17 funds of single industries, light on, for each 100 at risk | 104 | -4.70 (-1.8) | -8.04 (-1.9) | 79 | -91.5 |
| 17 funds of single industries, always | 174 | -5.36 (-2.2) | -5.41 (-1.8) | 78 | -100 |

- The books are right about one thing: insurance on the **whole market** is paid too dearly, insurance on parts of it is not (round 137: single shares; here: industries).
- Puts sold on the whole market with the light on earned in every single year from 2020 to 2026. The light was off before the crash of February 2020 because fear was cheap then. That is one event, not a proof.
- A bought put below makes the loss small and known, but it eats most of the gain.

## Together, for information (2020-26; 2023-26)
| account | 2020-26 | 2023-26 |
|---|---|---|
| S&P 500 alone | +14.4 / 33.8 | +19.8 / 18.7 |
| 80% S&P 500, 20% bills | +12.3 / 27.7 | +16.7 / 15.1 |
| 80% S&P 500, 20% insurance seller A10 | +13.8 / 27.7 | +17.7 / 18.1 |
| 80% steered (B2), 20% insurance seller | +10.3 / 20.2 | +13.9 / 15.2 |

Not beside the user's own plan: nothing passed.

## Checks
- *No look-ahead:* dials made again from data that end on that evening: 90 evenings of 2006-19 and 59 of 2020-26, none different.
- *Second calculation of A* (`second138.py`, plain Python, nothing shared): +4.551% a year, worst fall 9.51, worst evening -3.58. The first: +4.55, 9.5, -3.6.
- *The fund's record* fits half of the opposite of the fear-futures fund VIXY (link -0.997, slope -0.50, largest gap 1.7% in a day).
- *My guess before the exam:* A one in four to three in ten: it failed. B line 1 yes, line 2 no: so it came. C "earns something, too few evenings for a t of 2": so it came.
- 2020-26 is now opened for: fear futures with every light above, the steered S&P 500 and the 23 countries, puts on the 20 market and industry funds. No second version of A, B or C on these years.
