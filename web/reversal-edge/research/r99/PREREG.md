# Round 99 plan: patient capital for the three Saudi strategies (written 2026-12-16, before any judged run)

## Why
The user (2026-12-16): "Now let's focus on Saudi Stock theses three strategies. My focus in two decreasing the risk + have more
trades. Let's think out of the box and bring something brilliant!" Then, to the questions on limits: "Defaults", meaning:
- risk limit: a worst fall no bigger than each strategy's own;
- positions of at least 1% of the account;
- at most 3 buys a day and 36 positions.

What the design years showed before this plan (2013-19, and the old years 2004-12; the confirm years were not looked at):
- The signals the strategies skip did better than the ones they buy. Each signal is measured on its own 40-session hold:
  - Strategy A: bought +11.8% (76% won); skipped with slots full +18.8% (82%); repeat signals of the same stock +22.0% (88%).
  - Bader: bought +10.4% (70%); slots full +20.6% (84%); repeat signals +22.1% (85%).
- Inside each sell-off, the first third of the signals did worst. Each sell-off counted once:
  - A: +9.6% against +14.7% for the rest (5 of 7 sell-offs).
  - Bader: +12.9% against +19.5% (5 of 6).
  - Swing 3 a day: +9.6% against +14.8% (5 of 5).
  - A's rule on 2004-12 prices: -1.9% against +20.3% (6 of 7).
- By the market's fall from its 1-year high, A's signals averaged -4.5% (10-15% down), +4.2% (15-20%), +11.2% (20-25%) and
  +19.9% (25% or more).

The idea: spread the money through the sell-off instead of spending it on the first drop, and let the later, deeper signals in.

## Data
- **Saudi 2013-2026:** the live panel with its gates (market model, ML rank, loss check), frozen on 2026-12-16 into
  r99_snapshot.pkl. The live pipeline refits its models every day and a few past readings move; this round reads one fixed copy.
- **Old years 2004-2012:** the Tadawul library, price only, because the gates do not exist before 2013.
- **Trading:** signals at the close, trades at the next open, 0.4% round trip, idle money earning nothing (interest reported as
  information), the most volatile candidate first.
- **The market's fall:** the equal-weight index of liquid stocks (the Market returned rule's index) against its highest close of
  the past 250 sessions, from data up to each close.

## The three strategies (bases), exactly as the strategy book runs them
Code check before this plan: the round's engine reproduces the strategy book trade for trade (2013-26 and, price only, 2004-12).
- **A:** a first close at stretch Z -2.22 or lower, or a first weekly close at -1.87 or lower, in storm weather (market momentum
  -1.18 or lower), with the gates. 10 positions of 2.5%, at most 2 new buys a day, held 40 sessions. A stock's repeat signal is
  blocked while the 40-session paper trade of its earlier signal is open.
- **Bader:** lines -2.62 / -2.08. 5 positions of 5%, no day limit, held 40 sessions. The same block.
- **Swing 3 a day:** a first close at -2.5 or lower in storm or deep weather, with the gates. 36 positions of 1.39% (1/72), at
  most 3 new buys a day. Sell at the open after the first close with stretch Z at 0 or higher, or after 40 sessions.
- **For 2004-12:** the same rules without the gates.

## The changes
One group is one idea. A combination takes at most one change from a group.
- **Patience** (all three strategies):
  - D15: no new buy unless the market is at least 15% below its 1-year high.
  - D20: the same at 20%.
  - G, the budget grows with the market's fall. The account may hold at most this share of the strategy's full budget
    (positions x size): 25% while the market is less than 15% down, 50% from 15%, 75% from 20%, 100% from 25%. A buy that does
    not fit is trimmed to the room left, and skipped when less than half fits (the engine's rule).
- **Second chance** (A and Bader), R: a repeat signal can be bought; there is no 40-session block, only "already held".
- **Exit** (A and Bader), X: sell at the open after the first close with stretch Z at 0 or higher, or after 40 sessions.
- **Spread** (A and Bader), M: up to 36 positions of 1%, at most 3 new buys a day.

Swing 3 a day already has R, X and M, so only the patience changes apply to it.

Already tested and not repeated:
- sector caps, market-momentum exposure ceilings and depth-scaled sizes (round 79);
- limit orders and buying at the close (round 74);
- learned pick scores (rounds 95-97);
- stops (round 82).

## Years
- Design: 2013-19 (with the gates) and 2004-12 (price-only versions).
- Confirm: 2020-26 once, with a check on 2023-26.

## How a variant is chosen (design years only, separately for each strategy)
rel = growth per fall (growth a year divided by the worst fall) against the base's in the same era. trades x = trades a year
against the base's.
1. **Single changes.** A change is kept if either:
   - risk: rel is at least 1 in both eras and the worst fall is no bigger than the base's in both; or
   - signals: trades x is at least 1.2 in both eras and rel is at least 0.9 in both.
2. **Combinations** of kept changes (1 to 4, at most one per group). Eligible if:
   - trades x is at least 1.2 in 2013-19 and at least 1.0 in 2004-12; and
   - rel is at least 1 in both eras.

   Chosen: the eligible one whose smaller rel of the two eras is highest. If none is eligible, that strategy has no variant.
3. **Size.** The largest multiplier k of all positions (0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3) that meets all of:
   - the worst fall is no bigger than the base's in both eras;
   - at most 100% of the account is invested;
   - each position is at least 1% of the account.

   If none, that strategy has no variant.

## PASS (confirm years, once, for each strategy that has a variant)
In both 2020-26 and 2023-26, against the base:
1. more trades a year;
2. a smaller worst fall;
3. growth per fall at least the base's.

The truncation test must also pass: prices are cut at four dates, and every signal, trade, next-morning order and the account
up to each cut must match the full history.

Reported, not judged:
- 0.8% costs; one session late;
- neighbouring settings: depth +/- 2.5 points, budget steps +/- 2.5 points, one buy a day more or less, positions +/- 25%,
  the size one step either way, the sale at stretch Z +/- 0.5;
- idle money at interest;
- random picks with the same days, sizes and holding times;
- calendar years.

## Weaknesses, stated now
- **Few sell-offs:** 2013-19 has 5 to 7. The confirm years include 2020's fast crash and recovery, which punishes waiting.
- **Swing 3 a day** already sits at the defaults' ceiling (3 buys a day, 36 positions). The patience changes can lower its risk,
  but they are unlikely to add trades, so it can hardly pass point 1.
- **The gates' past readings move** a little from day to day in the live pipeline. This round uses one frozen copy.

## What follows
Nothing live changes. A variant that passes goes into the strategy book as research, with its record; the user decides.
