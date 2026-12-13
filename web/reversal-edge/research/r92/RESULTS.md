# Round 92 results: the old years, 2004-2012 (plan in PREREG.md, pushed before any run)
Scripts and outputs: `r92.py main` (r92.out, r92.json), `r92.py trunc` (r92_trunc.out, r92_trunc.json), `extremes.py`
(r92_extremes.out), `yearly.py` (r92_yearly.out). Data: the Tadawul library (`../tadawul/library`, CLEANING.md) for 2004-2012; the
live Saudi panel (Yahoo, to the 2026-12-13 close) for 2013-2026. Price parts only, 0.4% round trip, idle money earning nothing,
growth per calendar year (before 2006 Tadawul traded 6 days a week).

## Verdicts (pass rules fixed in the plan)
| rule | verdict | its one weakness |
|---|---|---|
| Bader strategy's shape (5 x 5%, lines -2.62 / -2.08) | **HOLDS WITH A WEAKNESS** | its picks beat 82% of random picks; the bar was 90% |
| Strategy A's shape (10 x 2.5%, 2 a day, lines -2.22 / -1.87) | **HOLDS WITH A WEAKNESS** | its picks beat 46% of random picks: no better than chance |
| Fable swing | **HOLDS WITH A WEAKNESS** | return per drawdown 0.12, under half its 0.31 in 2013-26 |

All three made money in 2004-12, in at least 2 of the 3 parts, with 0.8% costs, one session late, and in 7 of 8 (plans) or 9 of
9 (swing) neighbouring settings.

## Growth a year / worst drawdown
| | 2004-12 | 2004-06 | 2007-09 | 2010-12 | 2013-19 | 2020-26 | 2023-26 | 2013-26 |
|---|---|---|---|---|---|---|---|---|
| owning the market (equal-weight basket) | +15.8% / 82.8% | +46.3% / 67.6% | -5.3% / 65.0% | +10.6% / 31.2% | +1.0% / 58.2% | +0.5% / 49.4% | -5.7% / 43.2% | +0.8% / 58.2% |
| Bader shape | **+3.2% / 19.4%** | +5.5% / 12.4% | +2.6% / 17.7% | +1.1% / 5.0% | -0.2% / 12.8% | +1.5% / 5.5% | +1.4% / 5.5% | +0.6% / 12.8% |
| Strategy A shape | **+2.1% / 14.4%** | -0.1% / 13.0% | +2.4% / 14.4% | +3.5% / 3.5% | +0.9% / 6.4% | +0.6% / 6.2% | +0.8% / 6.2% | +0.8% / 6.4% |
| Fable swing | **+2.6% / 21.2%** | +5.6% / 16.4% | -2.5% / 21.2% | +4.2% / 2.8% | +3.1% / 7.5% | +1.6% / 4.8% | +0.5% / 4.5% | +2.4% / 7.5% |

| trades | 2004-12: count (a year), winners, average, worst | 2013-26: the same |
|---|---|---|
| Bader shape | 58 (6.4), 50%, +11.8%, -45.9% | 107 (7.7), 50%, +1.7%, -37.7% |
| Strategy A shape | 107 (11.9), 55%, +8.4%, -64.4% | 207 (14.8), 55%, +2.2%, -56.5% |
| Fable swing | 102 (11.3), 61%, +6.2%, -56.0% (held 28 sessions) | 203 (14.6), 71%, +5.0%, -39.0% (held 26) |

Year by year, 2004-2012 (account change):
| | 2004 | 2005 | 2006 | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 |
|---|---|---|---|---|---|---|---|---|---|
| Bader shape | 0.0% | +7.9% | +8.7% | +23.7% | -11.3% | +0.2% | -2.7% | +6.2% | -0.1% |
| Strategy A shape | 0.0% | +1.8% | -2.0% | +14.3% | -8.0% | +3.6% | -1.5% | +7.2% | +5.0% |
| Fable swing | 0.0% | +1.1% | +16.6% | +7.2% | -14.3% | +2.7% | +0.7% | +8.8% | +3.3% |
| basket | +103.9% | +203.7% | -49.7% | +35.4% | -56.4% | +50.2% | -7.0% | +21.1% | +20.2% |
No rule traded in 2004 (only 4 storm sessions, in July, with no signal). The worst falls began in August 2008: Strategy A's shape
and the swing hit bottom in November 2008, the Bader shape only in March 2011, after a weak 2010.

## What the old years say
1. **The price parts are not broken in other years.** They made money through the 2005 bubble, the 2006 crash and 2008, and
   passed the stress tests.
2. **But the falls were 2 to 3 times deeper** than in 2013-26: 19%, 14% and 21% of the account, starting in August 2008. The worst
   single trades lost 46%, 64% and 56% in 40 sessions (there is no stop).
3. **The profit rests on a few huge rebounds.** Taking out only the 5 best trades leaves each rule near break-even in 2004-12:
   Bader -0.4%, A +0.2%, swing +0.8% a year (the 10 best: -1.6%, -0.8%, -0.1%). These were real moves: small stocks that doubled or
   tripled within two months in the rebounds of May 2006 and early 2007, every day within the 10% limit (r92_extremes.out). In 2013-26 the swing
   does not lean on its best trades this way (+2.4% a year, +1.9% without its 5 best).
4. **Only the swing's stock choice beat chance.** It beat all 200 random-pick draws in 2004-12. The Bader shape's picks beat 82%,
   Strategy A's 46%. For the two plans, buying during sell-offs earned the money in 2004-12, not which stocks they chose.
5. **The order of the three flipped.** Return per drawdown in 2004-12: Bader 0.17, A 0.15, swing 0.12. In 2013-26: swing 0.31,
   A 0.12, Bader 0.05. The swing did not keep its smaller drawdown: in 2004-12 it had the largest (21.2%).
6. **Strategy A's shape against Bader's in 2004-12:** less growth (+2.1% against +3.2%), smaller drawdown (14.4% against 19.4%),
   about the same return per drawdown (0.15 against 0.17). Neither is clearly better there. The switch to A on 3 Dec rested on
   2013-26 with all its gates.
7. **The gates do most of the work in recent years.** Price-only, the Bader shape made +0.6% a year in 2013-26; with its gates (ML
   rank, market model, profit check) round 78 had +3.8% a year with a 6.1% drawdown (idle money at interest). The gates cannot be
   tested before 2013, so this round cannot confirm the live plan as a whole. It says the price part alone is weak but works.

## Random picks (same buy days, sizes and holding times; a random liquid stock instead)
| | 2004-12 | 2004-06 | 2007-09 | 2010-12 | 2013-26 |
|---|---|---|---|---|---|
| Bader shape: rule / random median / share of draws beaten | +3.2% / +2.5% / 82% | +5.5% / +4.0% / 78% | +2.6% / +0.7% / 80% | +1.1% / +1.9% / 26% | +0.6% / +0.2% / 78% |
| Strategy A shape | +2.1% / +2.2% / 46% | -0.1% / +2.3% / 4% | +2.4% / +0.1% / 94% | +3.5% / +3.5% / 52% | +0.8% / +0.5% / 86% |
| Fable swing | +2.6% / -0.0% / 100% | +5.6% / +0.4% / 100% | -2.5% / -3.8% / 80% | +4.2% / +2.7% / 90% | +2.4% / +1.5% / 100% |

## Stress, 2004-12
| | as tested | 0.8% round trip | one session late | neighbouring settings above 0 |
|---|---|---|---|---|
| Bader shape | +3.2% / 19.4% | +3.1% / 19.7% | +2.1% / 19.8% | 7 of 8 (hold 50: -0.9% / 25.4%) |
| Strategy A shape | +2.1% / 14.4% | +2.0% / 14.5% | +2.2% / 14.0% | 7 of 8 (hold 50: -0.9% / 26.4%) |
| Fable swing | +2.6% / 21.2% | +2.4% / 21.4% | +2.8% / 20.8% | 9 of 9 (range +1.4% to +3.2%) |
Holding 50 sessions instead of 40 turns both plans negative in 2004-12 (it rode the 2006 and 2008 falls longer). Every setting is
in r92.out, for every period.

## Every sell-off in 2004-12 (account change from the sell-off's start to the next one's)
| sell-off | deepest market momentum | basket | Bader shape | Strategy A shape | Fable swing |
|---|---|---|---|---|---|
| 2004-07 | -1.28 | +15.4% | 0.0% (no buy) | 0.0% | 0.0% |
| 2005-02 | -2.10 | +208.6% | +7.9% (5 buys) | +1.8% (5) | +1.1% (2) |
| 2006-03 (the crash) | -10.72 | -33.7% | +11.3% (10) | +1.9% (18) | +12.0% (20) |
| 2006-11 | -3.27 | -12.8% | +20.8% (10) | +9.8% (20) | +11.6% (16) |
| 2007-06 | -1.85 | +12.0% | 0.0% | 0.0% | 0.0% |
| 2008-03 | -2.50 | -8.6% | +1.1% (1) | +0.8% (4) | +0.4% (1) |
| 2008-07 (the crisis) | -6.83 | -19.5% | **-12.0% (15)** | **-5.4% (24)** | **-12.3% (26)** |
| 2010-01 | -1.22 | -3.2% | 0.0% | 0.0% | 0.0% |
| 2010-05 | -5.88 | -9.1% | -2.7% (5) | -1.5% (11) | +0.7% (13) |
| 2011-02 | -5.45 | -0.0% | +5.4% (5) | +6.5% (10) | +7.7% (9) |
| 2011-08 | -1.85 | +44.1% | +0.8% (2) | +0.7% (5) | +1.0% (3) |
| 2012-05 | -4.75 | +6.0% | -0.1% (5) | +5.0% (10) | +3.3% (12) |
In the 2006 crash the first buys lost 40-64% (March 2006) and some buys in the May 2006 rebound more than doubled. In 2008 the fall
went on from August to November and most buys sat through it.

## Checks
- **Truncation test: PASS** at all six cut dates (2005-06-30, 2006-03-29, 2008-06-25, 2008-11-26, 2011-08-24, 2012-06-27) for all
  three rules. With the data cut there, the signals, every buy and sale, the orders for the next morning and the account curve are
  identical to the full run's. Following the rules day by day gives the tested trades.
- Each account curve was rebuilt from its own trade list with no gap.
- The best and worst five trades of each rule were checked against the raw closes (r92_extremes.out): no one-day move above 11.7%
  inside any of them, so none rides a data error.
- Stand-in prices: 1 swing buy used the close (no open in the file). No buy or sale fell on a day its stock did not trade.

## Limits
- **Survivorship**: only companies still listed in 2020 are in the file. It flatters every rule, the random picks and the basket.
- **Price parts only.** The live plan's gates exist from 2013.
- **Not fully unseen**: earlier rounds used these years for single-trade checks; the account rules were never run on them.
- The basket is equal-weight, rebalanced daily, prices without dividends, on survivors; its 2004-12 growth is flattered.
- Added after seeing the results, as description only: the five-best-trades check and the year-by-year table. Neither changes a
  verdict.

## What follows
Nothing live changes. The verdicts say: the price part of each rule works outside the years it was built on, but alone it is
weak. In 2004-12 its profit leaned on a few big rebounds, and the two plans' stock choice did no better than chance there.
