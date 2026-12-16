# Round 100 plan: Saudi short, a short-term reversal trade (written 2026-12-16, before any judged run)

## Why
The user (2026-12-16): "let's keep swing 3 trader for bigger swings trade. Let make (Saudi/swing/short) beside saudi and Us
classifications. This one we create a short reversal trade based on this philosophy. I will give all tokens to find me one."

How it is read:
- "Short" means a short holding period (days, not weeks).
- It buys only. There is no short selling, which Saudi retail accounts generally cannot do.
- The philosophy is the same as the swing's: buy an overreaction and sell the bounce.
- The user's defaults stand: positions of at least 1%, at most 3 buys a day, at most 36 positions.

## How the rule was found (design eras only; the confirm years were not looked at)
Three explorations on 2004-12 (the Tadawul library, price only) and 2013-19 (the live panel frozen on 2026-12-16 and cut at
2019-12-31, so no 2020-26 price was read): explore100.py, explore2_100.py, explore3_100.py, with their .out files.

About 470 variants were looked at:
- 24 signal families x 7 exits x weather and trend splits;
- 75 market-shock variants;
- 144 calm-shock variants.

What they showed:
1. **Single-stock oversold signals mostly lose** at 0.4% costs once each day counts once. This held for the 5- and 10-session
   stretch, the 2-day RSI, down streaks, the lower Bollinger band, weekly losers, volume capitulation, gap-down recoveries and
   intraday reversals. Their pooled averages were carried by a few crash days.
2. **The short-term edge is in market-wide overreaction.** On a day the whole market drops, the stocks that fell hardest bounce
   the next session, but only in calm or clouds weather. In storms the same trade lost in both eras: the start of a falling
   knife, as round 99 found.
3. **The most consistent version** buys the 3 biggest fallers of a day when the market fell at least 1.5% in calm or clouds
   weather, and sells at the following open. Per shock day, after 0.4% costs:

   | | 2004-12 | 2013-19 |
   |---|---|---|
   | Average result | +1.13% | +1.08% |
   | Shock days that made money | 65% | 55% |
   | Years positive | 9 of 9 | 5 of 7 |
   | At 0.8% costs | +0.73% | +0.68% |
   | Random fallers on the same days | +0.28% | +0.17% |

   Of the variants with a t-value of at least 2 in both eras, it has the highest smaller-era average.

With this many looks the design numbers are flattered. The confirm years decide.

## The rule (Saudi short, the calm-day shock bounce)
- **Shock day:** the market (the equal-weight average of the day's returns of the liquid stocks, the market behind market
  momentum) fell at least 1.5% at the close. The weather at that close is calm or clouds: market momentum above -1.18,
  momentum including that day.
- **Buy:** at the next open, the 3 liquid stocks (the swing's liquidity bar) with the biggest one-day fall at that close.
  Equal size w each; at most 3 positions at a time.
- **Sell:** at the following open (1 session held). No other exit.
- **Engine and data:** the strategy book's account engine (fable/swingbook.simulate). Signals at the close, trades at the next
  open, 0.4% round trip, idle money earning nothing. Data: the frozen live panel (2013-26) and the library (2004-12).

## Size (design eras only)
w is the largest of 2.5%, 5%, 7.5% and 10% of the account that meets all of these:
- the worst fall is no bigger than Swing 3 a day's in each design era (2013-19 with its gates; 2004-12 price only);
- at most 100% is invested when combined with Swing 3 a day.

10% is the cap: a single stock that has just fallen hard can gap again.

**Design requirements** (else no strategy): at the chosen w, in both design eras,
- growth above 0 at 0.4% and at 0.8% costs;
- at least 20 trades a year.

## PASS (confirm years, run once)
1. Growth above 0 in 2020-26 and in 2023-26, at 0.4% costs.
2. Growth above 0 in 2020-26 and in 2023-26, at 0.8% costs.
3. In 2020-26, the rule's growth beats at least 80% of 200 random draws. Each draw keeps the same shock days, the same number of
   buys and the same 1-session hold, with stocks picked at random among the liquid stocks that closed down that day.
4. Run beside Swing 3 a day, growth per fall (growth a year / worst fall) is at least Swing 3 a day's alone, in 2020-26 and in
   2023-26. Both books are sized on one account: daily results added, idle money earning nothing.
5. The truncation test passes: prices are cut at four dates, and every buy, sale, next-morning order and the account up to
   each cut must match the full history.

**Reported, not judged:**
- one session late;
- neighbouring settings: a market fall of 1.0% / 2.0%, a 2-session hold, 2 / 4 stocks, most volatile instead of biggest fall,
  storms included;
- calendar years, trades a year, winners, worst trade and worst day;
- idle money at interest.

## Weaknesses, stated now
- **Hundreds of variants** were looked at on the design eras.
- **Few shock days:** about 10 a year in 2013-19.
- **One-session trades** are cost-sensitive. The real cost of buying at the open after a shock day (auction prices, gaps) may
  exceed 0.4%; 0.8% is tested for that reason.
- **The buys are stocks that just fell hardest,** often at the daily limit. News behind a fall can make it continue.

## What follows
Nothing live changes. A PASS becomes the paper strategy of a new "Saudi short" section in the terminal, beside Saudi and US 200,
with its daily orders, book and record. Anything else is shown there as research with its verdict. The user decides.
