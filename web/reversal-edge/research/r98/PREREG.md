# Round 98 plan: a strategy for the US market (written 2026-12-15, before any run)

## Why
The user: "Create strategy for us market." The US 200 view runs the Saudi swing on paper; round 84 found it weak in the US
(-0.7% / +1.4% / +5.8% a year in 2001-09 / 2010-19 / 2020-26). US stocks are known for short dips inside uptrends, so this round
tests rules built for that, against the swing.

## Data
The US 200 (Yahoo; round 84's list and cleaning; stocks with 3+ years of prices; weekly bars end on Friday). A second list for a
check: the US 100 (S&P 100 names plus large Nasdaq names, 115 stocks; restore/us100_list.json). Signals at the close, trades at
the next open, 0.4% round trip, idle money earning nothing, at most 100% invested, the most volatile candidate first.

## The four rules (all price-only)
- U1, the swing as in the US view now (round 78 rule without the Saudi gates: first close at stretch Z -2.5 or lower in storm or
  deep weather; 12 positions of 2.1% / 4.2%; sell when the stretch is gone or after 40 sessions). The baseline.
- U2, Bollinger reversion in an uptrend: buy after a close below the lower Bollinger band (20 sessions, 2 standard deviations)
  while the stock closes above its 200-session average; sell at the open after the first close at or above the middle band (the
  20-session average), or after 10 sessions. 10 positions of 10%, at most 2 new buys a day.
- U3, a two-day oversold in an uptrend: buy after a close with the 2-session RSI at 5 or lower while the stock closes above its
  200-session average; sell at the open after the first close with the 2-session RSI at 70 or higher, or after 10 sessions.
  10 positions of 10%, at most 2 new buys a day.
- U4, the swing plus calm-weather dips in an uptrend (round 93's 1d layer: stretch Z -2.5 or lower in calm or clouds weather, the
  stock up over the past year and the market above its 200-session average; half size; sell at stretch Z -1.0 or after 20 sessions).

## Years
Design: 2001-2019 (parts 2001-09 and 2010-19). Confirm: 2020-2026 once, with a check on 2023-2026.

## How the rule is chosen (design years only)
Return per drawdown (growth a year over the worst fall). Eligible: growth above 0 in both 2001-09 and 2010-19 and at least 10
trades a year over 2001-19. Chosen: the eligible rule with the best return per drawdown over 2001-19. If none is eligible: no new
US strategy; the swing stays.

## PASS (confirm years, once)
1. Growth above 0 in 2020-26 and in 2023-26.
2. Return per drawdown at least the swing's (U1) in 2020-26.
3. Its picks beat random picks: growth above 80% of 200 draws with the same buy days, sizes and holding times, in 2020-26.
4. The US 100 check: growth above 0 in 2020-26 on the second list.
Also reported: 0.8% costs, one session late, neighbouring settings (the band at 1.5 / 2.5 deviations, the RSI line at 3 / 10, the
exit after 5 / 15 sessions, 8 / 12 positions), the equal-weight basket of the 200, and every rule in every period.

## The bias, stated now
The US 200 was picked in 2026 by options activity: stocks that went up a lot. Every number on it is flattered, the basket most of
all. The random-pick test (same stocks, same days) and the US 100 check are there because of that. Nothing US is traded; the view
is for watching.

## What follows
Nothing live changes. A PASS would become the US view's paper strategy next to the swing; anything else is shown in the strategy
book as research with its verdict.
