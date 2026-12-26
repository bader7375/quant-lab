# Round 149 plan: the free-share crowd, one exam (written and pushed on 26 December 2026, before any price of 2020-26 was looked at for this question)

**The request.** "For Saudi short strategy. Work more in this one." This is card 3 of the Saudi analyst. The head of research had put it on the waiting list until the years 2015-19 showed a t of 2 over the average share. With an outside list of dates they show 3.6.

**The idea in plain words.** A company that hands out free shares (for example one new share for every four) must ask its owners in a meeting. The gift is worth nothing: the next morning the price is cut by the same part. Yet small buyers love free shares and buy in the last days before the meeting. The rule buys a little earlier than the crowd and sells to it on the morning of the meeting, before the gift and the cut.

## The rule, exactly (fixed by the analyst before the outside list was fetched; nothing was tuned)
| | |
|---|---|
| Meeting days | Yahoo's list of share splits for the 273 Saudi shares of our price file (`fetch149.py`, 344 entries since 2010). The listed day is the first session with the cut price, so the meeting day is the session before it. Free shares = 1.01 to 3 new shares for one old one. Larger ratios are cuts of the face value, smaller than 1 are cuts of capital: both left out |
| Buy | At the open five sessions before the meeting day. Not bought: a share that opens at its upper limit or does not trade |
| Sell | At the open of the meeting day. If it opens at its lower limit or does not trade: the first possible open |
| Size | A place of 10% of the account for each meeting, at most ten at once. Idle money earns nothing |
| Costs | 0.4% for buying and selling together, and 0.8% |
| Left out | Trades with a step of more than 25% inside (a company event or a fault in the prices) |

A company must call such a meeting at least 21 days ahead (10 days in 2016-18), so the day is known when the rule buys.

## Practice (nothing after 2019 was loaded; `practice149.json`, `rehearsal149.json`)
| | trades | after 0.4% | t | over the average share, before costs | t | won |
|---|---|---|---|---|---|---|
| 2015-19 | 62 | **+1.90%** | 3.6 | +1.51 | 3.6 | 66 of 100 |
| July 2013 to 2014, never looked at before | 24 | +1.26% | 1.2 | +1.43 | 1.5 | 62 |
| 2010-12, old price file, never looked at before | 25 | +2.71% | 3.9 | +0.52 | 0.8 | 72 |
| 2013-19 together | 86 | +1.74% | 3.7 | +1.49 | 3.8 | 65 |

- The analyst's home-made list had 43 dates in 2015-19. The outside list has all 43 on the same day, and 22 more.
- 2013-19 at 0.8% costs +1.49% (2015-19). Bought one session late +1.33%. Bought 3, 7 or 10 sessions before: +0.97, +2.29, +2.28%. Held over the meeting night +3.75%, but the free shares arrive only days later and in the five sessions after the cut the shares lost 2.8%. The rule stays as it was fixed.
- The same shares at 16 other times (5 to 60 sessions away): -0.9 to +0.7 points over the average share, t never beyond 1.8.
- The account of 2013-19 grew 2.1% a year and never fell more than 2.1%. Small, because there are only about 14 meetings a year.
- Rehearsal: the lines below hold on 2013-19 (second window 2017-19). With meeting days drawn by chance they held in 0 of 40 tries.

**What speaks against it, said before the exam.**
- The cousin before cash payouts (rounds 128 and 129) also looked good on old years and left +0.17% a trade in Saudi Arabia since 2020. The crowd of small buyers has shrunk.
- The effect was weaker in 2017-19 (+1.08%) than in 2015-16.
- Our files hold only companies that are still listed, and Yahoo lists only meetings that said yes. A meeting without enough owners is repeated later: the first try is missing here.
- It is the second money exam of this round. The head of research allowed one; the second is opened only because the condition he wrote down was met.

## The exam: 2020-26 once, and since 2023 apart (`R147_OPEN=1 R149_OPEN=1 python3 free149.py exam`)
102 meetings are in the list for 2020-26, 67 of them since 2023 (counted without looking at a price). One number a purchase day. All lines are needed:
0. At least 40 trades.
1. The average trade is above 0 after 0.4% in both windows, with a t of 2 or more in 2020-26, and above 0 at 0.8% in both.
2. It beats the average share over the same days: t of 2 or more in 2020-26, above 0 since 2023; after costs still above 0 in both.
3. It beats 97.5 of 100 sets of the same shares on other days of the same years (2,000 sets, 20 or more sessions from any meeting of that share), and 80 of 100 since 2023.
4. Bought one session late it is still above 0 in both windows.
5. Without its three best trades it is above 0 in 2020-26, and no single day brings more than a quarter of the profit.
6. The account grows in both windows and never falls more than 10%.
7. Looked up only if 0 to 6 hold: of ten meetings drawn by lot (seed 149) those whose invitation can be found were announced before the purchase, at least nine of ten.

**Reported in any case:** every year; 0.8%; a session late; 3, 7 and 10 sessions before; held over the night; the five sessions after; easily traded shares only; large and small gifts; when the market rose or fell; cuts of the face value; a cut-data test; a second calculation written apart.

**If it passes:** a dashed card "on paper" in the class Saudi short, after the user's yes. No real money before 30 more meetings. **If it fails:** the page says "tested, failed", and there is no second version on 2020-26.
