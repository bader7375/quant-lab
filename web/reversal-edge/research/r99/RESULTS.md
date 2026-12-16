# Round 99 results: patient capital - nothing found (plan in PREREG.md, pushed before any run)

**Verdict: no variant for any of the three strategies. By the plan the round ends at the design step; the confirm years
(2020-26) were not opened.** Nothing changes.

Script and outputs: `r99.py snap` (the frozen data, 2026-12-16), `r99.py repro` (code check), `r99.py design`
(r99_design.out, r99_design.json). Growth a year / worst fall (growth per fall), idle money earning nothing, 0.4% round trip.

## Code check (before the plan)
The round's engine reproduced the strategy book trade for trade, with an account-curve gap of 0.0:
- 2013-26: Strategy A 124 trades, Bader 72, Swing 3 a day 211.
- 2004-12 (price-only versions): A 107, Bader 58.

## The bases (design eras)
| | 2004-12 (price only) | 2013-19 (with the gates) |
|---|---|---|
| Strategy A | +2.1% / 14.4% (0.15), 11.9 trades a year | +2.4% / 6.0% (0.40), 8.4 a year, 76% won, +11.8% a trade |
| Bader strategy | +3.2% / 19.4% (0.17), 6.4 a year | +2.4% / 6.1% (0.39), 4.7 a year, 70% won, +10.4% |
| Swing 3 a day | +1.4% / 20.0% (0.07), 24.8 a year | +2.5% / 4.2% (0.59), 16.0 a year, 86% won, +11.4% |

## Step 1: single changes
rel = growth per fall against the base (2004-12, then 2013-19). trades x = trades a year against the base.

**Strategy A**
| change | 2004-12 | 2013-19 | rel | trades x | kept |
|---|---|---|---|---|---|
| D15 wait until the market is 15% down | +2.1% / 14.4% (0.15), 11.4/yr | +2.5% / 5.9% (0.42), 7.9/yr | 1.01, 1.05 | 0.96, 0.93 | yes (risk) |
| D20 wait until the market is 20% down | +1.8% / 14.4% (0.12), 10.6 | +2.7% / 5.2% (0.52), 7.0 | 0.85, 1.31 | 0.89, 0.83 | no |
| G budget grows with the market's fall | +1.8% / 14.4% (0.12), 10.9 | +2.5% / 5.3% (0.48), 7.9 | 0.85, 1.19 | 0.92, 0.93 | no |
| R second chance | +2.8% / 16.1% (0.17), 12.4 | +2.7% / 5.9% (0.45), 8.9 | 1.20, 1.13 | 1.05, 1.05 | no |
| X sell when the stretch is gone | +0.5% / 13.9% (0.04), 12.8 | +1.4% / 6.0% (0.23), 9.4 | 0.27, 0.59 | 1.07, 1.12 | no |
| M 36 positions of 1%, 3 a day | +1.0% / 16.0% (0.06), 23.0 | +2.5% / 3.9% (0.65), 17.6 | 0.42, 1.62 | 1.93, 2.08 | no |

**Bader strategy**
| change | 2004-12 | 2013-19 | rel | trades x | kept |
|---|---|---|---|---|---|
| D15 | +3.5% / 17.7% (0.20), 6.3/yr | +2.1% / 6.1% (0.34), 4.4/yr | 1.17, 0.87 | 0.98, 0.94 | no |
| D20 | +2.6% / 17.7% (0.15), 5.7 | +1.9% / 6.8% (0.28), 4.1 | 0.88, 0.72 | 0.88, 0.88 | no |
| G | +2.7% / 17.7% (0.15), 5.8 | +2.4% / 6.1% (0.39), 4.4 | 0.90, 0.99 | 0.90, 0.94 | no |
| R | +2.9% / 18.1% (0.16), 6.6 | +2.9% / 5.0% (0.58), 5.1 | 0.97, 1.49 | 1.02, 1.09 | no |
| X | +2.9% / 11.8% (0.25), 7.2 | +1.9% / 5.0% (0.38), 5.4 | 1.48, 0.97 | 1.12, 1.15 | no |
| M | -0.4% / 18.3% (-0.02), 18.9 | +2.8% / 4.4% (0.65), 15.3 | -0.14, 1.66 | 2.93, 3.24 | no |

**Swing 3 a day** (only the patience changes apply)
| change | 2004-12 | 2013-19 | rel | trades x | kept |
|---|---|---|---|---|---|
| D15 | +1.3% / 20.0% (0.07), 24.0/yr | +2.5% / 4.2% (0.60), 15.6/yr | 0.96, 1.00 | 0.97, 0.97 | no |
| D20 | +1.1% / 20.0% (0.06), 22.1 | +2.4% / 4.2% (0.57), 14.7 | 0.81, 0.96 | 0.89, 0.92 | no |
| G | +1.4% / 20.0% (0.07), 24.8 | +2.5% / 4.2% (0.59), 16.0 | 1.00, 1.00 | 1.00, 1.00 | no |

For Swing 3 a day, G changed nothing. In 2013-19 it never held more than the growing budget allowed. In 2004-12 it did so only
through positions bought earlier at deeper falls, and the budget limits only new buys. For Strategy A the caps did bind.

## Step 2
- Strategy A: the one kept change (D15) is not eligible, because it cuts trades (x0.93 in 2013-19; at least x1.2 was needed).
- Bader and Swing 3 a day: nothing was kept.
- So no strategy has a variant, and steps 3 and the confirm years do not run.

## What it shows (information; it cannot change the verdict)
1. **"Later is better" is real in the signal records, but the market's fall is not a reliable clock for it.**
   - Waiting for depth helped A in 2013-19: with D20, growth per fall 0.52 against 0.40, worst fall 5.2% against 6.0%.
   - It hurt in 2004-12 (0.12 against 0.15). In the 2006 and 2008 crashes the market was already 20% down and kept falling a long
     way after that.
2. **More, smaller positions is the lever for both of the user's goals, but only with the gates.**
   - With the gates (2013-19): A had 17.6 trades a year against 8.4, a worst fall of 3.9% against 6.0%, and +2.5% against +2.4%
     a year. Bader had 15.3 against 4.7, a worst fall of 4.4% against 6.1%, and +2.8% against +2.4%.
   - Without the gates (2004-12): A made +1.0% against +2.1% a year; Bader -0.4% against +3.2%.
   - The gates (ML rank, market model, loss check) exist only from 2013, so the old years cannot test the gated version. Rounds
     93-94 found the same split for the swing; Swing 3 a day is this change applied to the swing.
3. **Second chance** improved A's growth per fall in both eras (1.20, 1.13) and Bader's in 2013-19 (1.49). It added few trades
   (x1.05), and A's 2004-12 worst fall grew (16.1% against 14.4%).
4. **Selling when the stretch is gone** hurt A in both eras (0.27, 0.59). A's 40-session hold suits its looser line.
5. **For Swing 3 a day** the patience rules added nothing. Its own limits already stop it from filling up early. Waiting for
   depth only removed trades.

## What follows
Nothing live changes, and the strategy book is unchanged.

A possible next step, which needs the user's yes: one narrow round testing A and Bader with 36 positions of 1% (gates on),
designed on 2013-19 and judged once on 2020-26 and 2023-26. Its weaknesses, stated in advance:
- it failed without the gates in 2004-12;
- the same idea on the swing narrowly failed in round 94;
- 2020-26 has already served several earlier confirm tests.
