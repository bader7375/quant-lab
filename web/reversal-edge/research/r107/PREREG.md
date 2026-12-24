# Round 107 plan: a reversal rule with many trades (written before any exam data was tested)

Your request (2026-12-24): "Just I want to reach to the best strategy. That has low risk, high reward, and a lot of trading opportunities. I like reversals."

## What I looked for, and the short answer from the old years
I tried about 1,500 versions of reversal rules on the **design years only (up to 31 Dec 2019)**: Saudi shares, 21 other stock markets, 380 US-listed funds.
- Buying any fallen share does not pay. Most shares that fall for their own reasons keep falling.
- One kind pays almost everywhere: **a short dip in a share that has been one of the market's strongest for six months, while the market is calm.** It bounces within days.
- It pays best when it is **sold as soon as it has bounced**, not after a fixed time.
- **In Saudi Arabia this does not work** (it lost money in the design years). The Saudi rule for storms (Strategy A) stays what it is.

## The rule ("Rebound"), fixed now
Everything is known at the close. Orders are for the next open. Costs 0.4% for a round trip. Idle money earns nothing.
"Normal swing" = how much the share usually moves, measured over 60 sessions before the move.

| Part | Exact rule |
|---|---|
| Weather | Market calm = the market's last 60 sessions are above -0.59 of its normal swing (the same line the terminal uses). World calm = the same reading for the average US-listed share fund, read one day late. |
| Buy, calm half | Market and world calm. Share in the top fifth of its market by its last 120 sessions. Its last 3 sessions fell 1.5 normal swings or more. Strongest share first, at most 3 a day, 20 places of 5% of the account. |
| Buy, bad-weather half | Market not calm. The share's stretch (average of its 10, 20 and 60-session moves) is -2.22 or lower. Deepest first, at most 2 a day, 20 places of 2.5%. |
| Sell | At the first close where the last 3 sessions rose more than 1 normal swing, or after 20 sessions. No stop-loss. |

Every number is the middle of a range that worked, not the best one found. Code: `final107.py` (book), `rebound107.py` (the same rule one evening at a time).

## What the old years said (2004-19, after costs, strict price files)
Growth a year / worst fall, one account:

| | 2004-08 | 2009-12 | 2013-16 | 2017-19 | trades a year | won |
|---|---|---|---|---|---|---|
| 21 markets together (965 shares) | +30.0 / 17.9 | +30.1 / 11.4 | +27.9 / 10.3 | +21.6 / 8.6 | 424 | 67% |
| 8 developed markets (398 shares) | +14.0 / 15.2 | +14.0 / 14.0 | +16.9 / 8.6 | +12.9 / 8.1 | 272 | 68% |
| Costs 0.8% (21 / 8 markets) | +21.3 / +8.8 | +21.3 / +9.1 | +18.3 / +11.1 | +12.1 / +7.0 | | |
| A day late (21 / 8 markets) | +26.4 / +10.0 | +24.0 / +12.3 | +20.7 / +13.4 | +14.1 / +7.7 | | |

- It beat all 100 random accounts of three kinds, in every period (`luck107.py`). Settings re-chosen every January did as well as the fixed rule (`walk107.py`).
- **These numbers are too good, and I know why.** The lists hold companies that are large *today*. Shares that did well are on them because they did well. On average the lists beat their own index by 2-3% a year.
- Tried and not better: machine learning to pick the dips (`learn107.py`), stop-losses (`tails107.py`), waiting for a lower price (`limit107.py`), sizes by risk, brakes, other orders (`polish107.py`), funds instead of shares (`fbooks107.py`), Saudi shares with the ranker (`saudi107.py`). Every version's numbers are in the `.out` files here.

## Price files
- Found before the exam: some of Yahoo's dividend corrections are wrong and create gains that never happened (`odd107.out`). Repaired by one rule for all files (`clean107.py`).
- The loader of round 72 threw away a share's history before a one-day move above 60%. That hides real crashes. The new one (`strict107.py`) keeps every crash as a loss and gives no gain for doubtful jumps. The design numbers above already use it.
- US list: 955 shares, written from memory before any price was looked at, with many fallen companies in on purpose. Companies that no longer trade cannot be had from Yahoo, so it is still flattered. A historical member list of the S&P 500 was not available to me.
- Wrong US prices found by looking at one-day moves only: JCI is used from 2007-07-02, ABEV from 2005-06-09.

## The exam: data this rule has never seen
| Set | What | Years |
|---|---|---|
| **US** (the main exam: the one foreign market a Saudi investor can most easily reach) | 955 US-listed shares, at least $20m traded a day | 2004-26 |
| **New** | 18 countries never used in this project | 2004-26 |
| **Old** | the 21 design countries | 2020-26 |
| For information only | Dubai and Kuwait, the Saudi library, the funds | all |

Run once: `R107_OPEN=1 python3 exam107.py us | new | old`, then `replay107.py`.

### Pass lines, main exam (US). All must hold.
1. 2020-26: at least **+5% a year** after 0.4% costs.
2. 2020-26: worst fall no more than **20%**.
3. Reward for risk (growth divided by worst fall) higher than an S&P 500 fund held all the time, and higher than the list's own average held all the time, in 2020-26 and in 2004-26.
4. 2020-26: at least **100 trades a year**, at least 55% of them won.
5. 2020-26: better than at least 95% of 200 random accounts of both kinds (any share; any strong share), same days, same holding times.
6. 2020-26: still above 0 with costs of 0.8%, and with every trade a day late.
7. 2023-26: above 0.
8. 2004-12 and 2013-19: each above 0. Worst fall of all years no more than 25%.
9. 2020-26: at least 80% of the 54 neighbour settings above 0.
10. 2020-26: settings re-chosen every January above 0.
11. No look-ahead: readings recomputed from files cut at random evenings are identical. Followed one evening at a time, the rule makes the same trades.

### Pass lines, is it real elsewhere?
12. New: above 0 and better than 95% of the random strong-share accounts, in 2004-12, 2013-19 and 2020-26.
13. Old: the same in 2020-26.
14. At least two thirds of the 39 countries: mean trade above 0 after costs in 2020-26.

### What each result means
- **1-11 hold: passed.** The rule goes on paper as a daily list. Real money stays your decision.
- **12-14 hold but one of 1-10 fails: a real effect, but not a good enough plan.** Paper only, and I say so.
- **Otherwise: failed.**
- No setting is changed after the exam and tried again on the same data. If one half works and the other does not, that is reported, not repaired.

## What I expect (written down so I cannot pretend later)
US shares are the hardest market in the world to beat. I expect +3% to +8% a year in 2020-26 with a worst fall of 10-18%: weaker than the design years. My guess of passing all 11 lines: about 4 in 10.
The new countries should be stronger (+6% to +12%). March 2020 is the real danger: the account can be full when a crash starts.
