# Round 94 results: more signals inside the gates - close, but FAIL (plan in PREREG.md, pushed before any run)
Scripts and outputs: `r94.py design` (r94_design.out, .json), `r94.py confirm` (r94_confirm.out, .json), `r94.py trunc`
(r94_trunc.out, .json). Idle money earning nothing, 0.4% round trip, growth per calendar year, unless a line says otherwise.

## Verdict: FAIL, by 0.1 to 0.2 points of growth a year
The plan's steps chose **the paper swing with up to 3 buys a day, 36 positions of a third of the size, and no double size in deep
weather**, at twice that size (k = 2, the largest the plan allowed): each position 1.4% of the account, in every weather.
| against the paper swing (B) | trades a year | worst drawdown | growth a year | winners, average trade |
|---|---|---|---|---|
| 2020-26: B | 7.1 | 3.3% | +1.6% | 79%, +7.6% |
| 2020-26: chosen | **14.2** (yes) | **3.1%** (yes) | +1.4% (**no**) | 82%, +8.1% |
| 2023-26: B | 5.8 | 2.6% | +1.0% | 88%, +7.7% |
| 2023-26: chosen | **10.9** (yes) | **1.5%** (yes) | +0.9% (**no**) | 88%, +9.0% |
Two of three: twice the signals, of the same quality, with a smaller drawdown, but slightly less growth. With idle money at
interest (information): chosen +4.1% / 2.7% in 2020-26 and +5.3% / 1.4% in 2023-26, against the paper swing's +4.4% / 2.9% and
+5.3% / 2.5%.

## What it shows
- **The gated candidates the paper swing passes over are as good as the ones it buys.** Taking up to 3 a day: 16 trades a year in
  2013-19 instead of 7.4, with 86% winners and +11.4% a trade (the paper swing: 85%, +11.5%).
- **More, smaller positions spread the risk**: the drawdown falls (2013-19 4.2% against 5.3% at k = 2), and growth falls a little
  with it (+2.5% against +3.0%). At every size tried, its return per drawdown in 2013-19 was 0.59 against the paper swing's 0.56.
- In 2020-26 that edge did not hold (0.44 against 0.50); in 2023-26 it was better (0.62 against 0.37).
- Untestable here: the gates exist from 2013, so this rule has no 2004-12 record. Price-only, 3 buys a day did poorly in 2004-12
  (round 93, change 2b).

## Step 1: the 8 single changes (2013-19 only; rel = return per drawdown against the paper swing's)
| change | 2013-19 growth / drawdown | trades a year | winners, average | rel | trades x B | kept |
|---|---|---|---|---|---|---|
| B, the paper swing | +3.0% / 5.3% | 7.4 | 85%, +11.5% | 1 | 1 | |
| g1 2 buys a day, 24 of half size | +2.4% / 4.5% | 12.3 | 85%, +10.7% | 0.93 | 1.65 | yes |
| g2 3 buys a day, 36 of a third | +2.2% / 3.9% | 16.0 | 86%, +11.4% | 0.99 | 2.15 | yes |
| g3 weekly crosses too | +3.3% / 6.2% | 8.9 | 81%, +11.3% | 0.95 | 1.19 | no |
| g4 ML rank bar 40% | +3.0% / 5.8% | 8.1 | 82%, +10.8% | 0.93 | 1.10 | no |
| g5 price-only calm-dip layer | +2.9% / 5.9% | 11.0 | 74%, +6.9% | 0.88 | 1.48 | no |
| g6 storm line -2.25 | +2.5% / 6.2% | 7.3 | 82%, +9.5% | 0.72 | 0.98 | no |
| g7 no double size in deep weather | +1.8% / 2.8% | 7.4 | 85%, +11.5% | 1.13 | 1.00 | yes |
| g8 no buy after a 10% fall in 10 sessions | +1.6% / 5.2% | 4.1 | 79%, +10.4% | 0.54 | 0.56 | no |
Step 2: g2 + g7 had the highest rel among the eligible (1.05; g1 + g7 1.00; g2 0.99; g1 0.93). Step 3: every size from 0.5 to 2
kept the drawdown under the paper swing's, so k = 2 (the plan's largest).

## Checks on the chosen rule (2013-19 | 2020-26 | 2023-26)
- 0.8% costs +2.4% / 4.2% | +1.3% / 3.2% | +0.9% / 1.5%. One session late +2.6% / 4.0% | +1.3% / 2.9% | +0.6% / 1.6%.
- Neighbouring settings (12): every one made money in every period. The best for 2020-26 were a 60-session limit (+1.6% / 2.5%) and
  one more buy a day (+1.6% / 3.4%); none of them beat the paper swing on all three in both confirm periods.
- Random picks: beat 100% of draws in 2013-19 and 2020-26, 89% in 2023-26.
- **Truncation test: PASS** at four cut dates (2014-12-25, 2016-06-30, 2020-03-26, 2026-06-25).

## What follows
Nothing live changes. By the plan nothing beat the paper swing. The chosen rule is the closest found to "more signals, less risk,
high reward": twice the signals of the same quality, a smaller drawdown, about 0.1-0.2 points a year less growth. It goes into the
strategy book as "Swing 3 a day (research)" with this verdict, so it can be followed on paper next to the paper swing.
