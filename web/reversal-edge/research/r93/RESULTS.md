# Round 93 results: more signals, less risk, high reward - not found (plan in PREREG.md, pushed before any run)
Scripts and outputs: `r93.py design` (r93_design.out, .json), `r93.py confirm` (r93_confirm.out, .json), `r93.py trunc`
(r93_trunc.out, .json). Idle money earning nothing, 0.4% round trip, growth per calendar year, unless a line says otherwise.

## Verdict: FAIL
No price-only swing gave all three against the paper swing. The plan's steps chose **the price-only swing at half size** (12
positions of 1.05%, 2.1% in deep weather). Against the paper swing it had more signals and a smaller drawdown, but half the growth:
| | paper swing (B) | chosen rule | more signals? | less risk? | more reward? |
|---|---|---|---|---|---|
| 2020-26 | +1.6% a year / 3.3% worst drawdown, 7.1 trades a year | +0.8% / 2.4%, 15.4 a year | yes | yes | **no** |
| 2023-26 | +1.0% / 2.6%, 5.8 a year | +0.3% / 2.2%, 14.7 a year | yes | yes | **no** |

## Why: the gates are what make the paper swing efficient
| 2013-19 | growth / drawdown | return per drawdown | trades a year | winners | average trade |
|---|---|---|---|---|---|
| B, the paper swing (ML rank, market model, profit check) | +3.0% / 5.3% | 0.56 | 7.4 | 85% | +11.5% |
| A, the same rule price-only | +3.1% / 7.5% | 0.41 | 14.9 | 72% | +6.2% |
Price-only doubles the signals, but the added trades are weaker. To fall no more than the paper swing, the price-only swing has
to be cut to half size, and then it earns about half. The gates cannot be tested before 2013, so they could not be part of a rule
designed on 2004-2019.

## Step 1: the 15 single changes (design years only)
rel = return per drawdown against A's (above 1 is better); trades against A's.
| change | 2004-12 | 2013-19 | rel 04-12 / 13-19 | trades x A | kept |
|---|---|---|---|---|---|
| A, no change | +2.6% / 21.2% (11.3 a year) | +3.1% / 7.5% (14.9 a year) | 1 / 1 | 1 / 1 | |
| 1a weekly crosses too | +2.4% / 22.2% (12.0) | +2.6% / 8.6% (15.2) | 0.89 / 0.75 | 1.06 / 1.02 | no |
| 1b liquidity bar SAR 1m | +2.6% / 21.2% (11.6) | +2.6% / 7.5% (16.7) | 1.00 / 0.84 | 1.02 / 1.12 | no |
| 1c storm line -2.25 | +2.1% / 20.9% (11.9) | +2.3% / 8.5% (15.0) | 0.82 / 0.66 | 1.05 / 1.01 | no |
| **1d calm-weather dips in an uptrend** | +2.7% / 21.2% (14.1) | +3.0% / 7.7% (18.3) | **1.06 / 0.97** | **1.25 / 1.23** | **yes (more signals)** |
| 2a 2 buys a day, 24 of half size | +2.1% / 20.3% (19.1) | +2.6% / 6.5% (23.6) | 0.85 / 0.99 | 1.69 / 1.59 | no |
| 2b 3 buys a day, 36 of a third | +1.4% / 19.2% (24.8) | +2.4% / 5.8% (30.0) | 0.60 / 1.00 | 2.19 / 2.02 | no |
| 3a deep buys only after the market turned | +2.3% / 21.2% (10.7) | +3.0% / 7.5% (14.6) | 0.90 / 0.97 | 0.94 / 0.98 | no |
| 3b every buy only after the market turned | +2.2% / 21.2% (10.2) | +2.7% / 7.5% (9.3) | 0.84 / 0.88 | 0.90 / 0.62 | no |
| 3c no buy after a 10% fall in 10 sessions | +1.8% / 8.8% (5.7) | +2.1% / 7.5% (11.4) | 1.70 / 0.69 | 0.50 / 0.77 | no |
| 3d no double size in deep weather | +1.4% / 11.9% (11.3) | +1.9% / 4.8% (14.9) | 0.94 / 0.98 | 1.00 / 1.00 | no |
| 4a sell after a close 25% below the buy | +2.6% / 22.0% (13.8) | +2.9% / 7.1% (15.7) | 0.97 / 0.99 | 1.22 / 1.06 | no |
| 4b equal risk (less in volatile stocks) | +2.0% / 18.4% (11.3) | +2.7% / 6.0% (14.9) | 0.88 / 1.11 | 1.00 / 1.00 | no |
| 5a stock-specific fall 1.5 or more | +1.5% / 19.2% (9.1) | +2.7% / 8.1% (12.4) | 0.65 / 0.82 | 0.80 / 0.84 | no |
| 6a sell at stretch Z -0.5 | +3.2% / 17.3% (12.1) | +2.1% / 7.5% (15.2) | 1.54 / 0.70 | 1.07 / 1.02 | no |
| 6b sell at stretch Z +0.5 | +3.1% / 20.7% (11.3) | +3.0% / 7.5% (13.7) | 1.22 / 0.99 | 1.00 / 0.92 | no |
What it shows:
- **Calm-weather dips in an uptrend** were the one change that held in both eras: a quarter more signals, about the same
  return per drawdown. In step 2 it lost to plain A by a hair (0.97 against 1.00 in 2013-19).
- **Crash brakes cut the old crashes but not without cost.** No buy after a 10% market fall in 10 sessions cut the 2004-12
  drawdown from 21% to 9%, but halved the signals and did worse in 2013-19. No double size in deep weather cut the drawdown about
  in half everywhere, with the growth: that is a smaller size, not an edge.
- **More, smaller buys** (2 or 3 a day) gave 1.6 to 2.2 times the trades with about the same efficiency in 2013-19, but worse in
  2004-12.
- **The sale level** flips between eras: an earlier sale (-0.5) helped 2004-12 and hurt 2013-19.

## Steps 2 and 3
Only A and A + calm dips were eligible; A had the higher smaller-of-the-two rel (1.00 against 0.97). Size: only k = 0.5 kept the
2013-19 drawdown at or under the paper swing's 5.3% (k = 0.75 gave 5.7%).

## The confirm years, every rule side by side (2013-26 continuous accounts)
| | 2013-19 | 2020-26 | 2023-26 | 2013-26 | trades a year (2013-26) |
|---|---|---|---|---|---|
| chosen: price-only swing, half size | +1.5% / 3.8% | +0.8% / 2.4% | +0.3% / 2.2% | +1.2% / 3.8% | 15.1 |
| B, the paper swing | +3.0% / 5.3% | +1.6% / 3.3% | +1.0% / 2.6% | +2.3% / 5.3% | 7.2 |
| A, the price-only swing | +3.1% / 7.5% | +1.6% / 4.8% | +0.5% / 4.5% | +2.4% / 7.5% | 15.1 |
| Bader strategy, gates on (5 x 5%) | +2.5% / 6.1% | +1.8% / 4.9% | +1.6% / 3.1% | +2.1% / 6.1% | 5.2 |
| Strategy A, gates on (10 x 2.5%, 2 a day) | +2.5% / 6.0% | +1.4% / 3.9% | +1.4% / 2.7% | +2.0% / 6.0% | 9.0 |
With idle money at interest (information): chosen +2.9% / 3.8% in 2013-26, the paper swing +4.1% / 5.3%.
(The two live-plan rows are this engine's replay of the rules, for comparison; the live list is the record of what was traded.)

## Checks on the chosen rule
- Stress: 0.8% costs +1.3% / 11.1% (2004-12), +0.7% / 2.4% (2020-26); one session late +1.5% / 10.7%, +0.7% / 3.1%. Neighbouring
  settings: all 11 made money in 2004-12, 2013-19 and 2020-26; in 2023-26 one lost (sell 0.5 higher, -0.1%), as did the
  one-session-late test (-0.1%).
- Random picks: beat 100% of draws in 2004-12, 98% in 2013-19, 88% in 2020-26, 36% in 2023-26 (the edge thins out lately).
- **Truncation test: PASS** at all ten cut dates (six in 2004-12, four in 2013-26): candidates, buys, sales, next-morning orders and
  the account curve identical to the full run's.

## What follows
Nothing live changes. Nothing found gives more signals, less risk and more reward together; it is two of three at best:
- more signals and less risk, with less reward: the price-only swing at half size;
- more signals at about the same efficiency as the price-only swing: the price-only swing plus calm-weather dips.
Both go into the strategy book next to the paper swing and the live plans, for the user to study.
