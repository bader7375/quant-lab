# Analyst 5, data explorer: short trades in Saudi shares, practice years only

I used the two practice files (to 31 December 2019) and no later prices. I did read the project's own 2020-26 results of rounds 74, 100, 101, 104 and the gap study. Outside sources with later years are marked.

## The answer
- **Choosing single shares for 1 to 7 sessions: nothing beats both luck and costs.** 665 tries. The best had t 3.6. Pure luck gives a best of 3.8 or more in 5 of 100 cases. One pattern (first new 250-day high) earned money in all four periods at 0.4%, but not at 0.8%.
- **The strong, steady patterns are warnings.** 98 of the 665 did worse than luck's worst. Example: shares that jumped on very high volume lose against the average share the next session, in all four periods. And after a mildly weak market day (-0.7 to -1.5%), the next two sessions were weak too.
- **The state of the whole market matters more than the share.** One evening signal stood out, with gains in all four periods: prices up while far more money trades than usual ("busy up day").
- I would test one new rule (card 1) and one buying habit (card 2, better odds but a small gain). Card 3 is a wider form of card 1.

## Accounts: growth a year / worst fall
At most 100% invested, idle money earns nothing. Costs 0.4% unless stated.

| | 2004-08 | 2009-12 | 2013-16* | 2017-19 |
|---|---|---|---|---|
| Always owning the average share (no costs) | +13.0 / 82.8 | +19.5 / 33.7 | -2.2 / 55.1 | +1.7 / 21.7 |
| **Card 1: Money is back** | **+33.9 / 27.1** | **+13.6 / 9.6** | **+13.8 / 15.8** | **+10.8 / 7.0** |
| at 0.8% | +27.0 / 31.5 | +11.3 / 11.8 | +10.6 / 16.5 | +8.2 / 7.9 |
| one day late | +31.0 / 35.2 | +19.4 / 7.7 | +16.5 / 17.4 | +7.2 / 8.8 |
| half size | +16.7 / 14.1 | +6.7 / 4.9 | +6.9 / 8.2 | +5.3 / 3.5 |
| no choice of shares: the average share | +16.8 / 24.4 | +7.6 / 6.1 | +7.5 / 12.2 | +5.1 / 4.5 |
| money 1.3x instead of 1.4x | +29.2 / 37.0 | +16.9 / 17.2 | +14.3 / 18.8 | +7.8 / 9.6 |
| money 1.5x | +16.5 / 41.8 | +9.1 / 7.3 | +11.1 / 15.8 | +5.7 / 9.9 |
| sold after 2 sessions | -1.6 / 40.1 | +6.4 / 10.0 | +5.5 / 12.2 | +9.9 / 3.0 |
| sold after 3 sessions | +14.3 / 42.7 | +11.1 / 8.8 | +11.0 / 13.2 | +5.9 / 6.4 |
| sold after 7 sessions | +32.4 / 53.3 | +14.2 / 14.4 | +15.1 / 20.2 | +12.2 / 7.1 |
| **Card 2:** trend book copy, all bought at the next open | +33.8 / 50.6 | +1.8 / 30.4 | +7.0 / 24.2 | +3.6 / 14.1 |
| the same, hot shares one session later | +34.1 / 52.2 | +5.5 / 25.7 | +8.2 / 20.3 | +5.6 / 13.5 |
| at 0.8%, next open | +32.7 / 51.1 | +0.6 / 32.5 | +6.0 / 25.9 | +1.9 / 14.7 |
| at 0.8%, hot shares later | +33.0 / 52.6 | +4.2 / 27.9 | +7.1 / 22.1 | +3.9 / 14.1 |
| **Card 3:** wide version of card 1 | +31.3 / 56.2 | +46.0 / 20.8 | +27.9 / 22.5 | +20.3 / 6.6 |
| at 0.8% | +23.9 / 60.3 | +39.5 / 24.2 | +23.3 / 23.1 | +16.8 / 6.8 |
| one day late | +22.3 / 65.9 | +37.1 / 23.2 | +17.6 / 35.4 | +13.9 / 7.1 |
| Rejected: first new 250-day high, 5 sessions | +25.2 / 16.2 | +4.8 / 17.9 | +5.3 / 15.4 | +4.0 / 8.9 |
| at 0.8% (growth only) | +19.0 | -0.9 | -0.9 | -1.7 |

*from 13 August 2013, see data faults. All 22 settings of card 1 are in `strict.out`: 88 results, one below zero (2 sessions, 2004-08).

## Card 1 (rank 1): Money is back

| field | |
|---|---|
| Rule | Evening: the average share rose 0.5% or more, and the money traded was at least 1.4 times its usual day (middle of the 20 sessions before). Next open: buy 10 shares, 10% each. Sell at the open exactly 5 sessions later. Ignore new signals while holding. |
| Which 10 | From the 60 most traded, the best sum of three ranks: moves most with the market (120 sessions), furthest below its one-year high, furthest behind its own sector over 5 sessions. |
| Why it should pay | Small investors arrive over several days, not at once. We buy from those who take a quick profit and sell to the late ones. Individuals started over 95% of trades, and they follow each other more in rising, busy markets ([Rahman 2015](https://ideas.repec.org/a/eee/quaeco/v57y2015icp46-60.html)). Saudi market moves tend to go on, more so after big moves ([Chowdhury 2017](https://econpapers.repec.org/RePEc:eme:rafpps:raf-12-2014-0146), 2004-15). |
| Evidence against | Volume alone did not predict Saudi returns, 2010 to mid-2021 ([Alhussayen 2022](https://journals.vu.lt/omee/article/view/24662); contains exam years). |
| Own evidence | 129 buying evenings: +2.36% each after 0.4% (t 4.3), 69% up, middle +1.84%. 14 of 16 years up. (`strict.py`, `wide.py`) |
| Different from | Round 101 (relief day) needs a storm in the last 5 sessions. Only 3, 14, 29 and 20% of busy up days were relief days. Without them the average share still made +1.6, +1.8, +0.9 and +1.0% in 5 sessions (`overlap.py`). Round 47's bottom signals were held 20 sessions. |
| Data | Have. |
| Costs, capacity | The shares bought trade SAR 10m to 63m a day (middle), so small orders fit. |
| Trades | 50 to 133 a year, on 5 to 13 evenings. Held 5 sessions. Invested 10 to 25% of the time. |
| Worst case | The rally dies: -21.9% (October 2008), -12.6% (June 2005), -12.4% (December 2014). |
| Test plan | 2020-26 once, and 2023-26. Must hold: (1) growth above 0 at 0.4% and 0.8% in both; (2) beats 90 of 100 runs on random dates; (3) beats the middle of 200 random tens from the same 60 shares; (4) worst fall at most 20%; (5) still above 0 one day late. |
| Closed? | Yes for this rule. But its cousin, round 101, was opened there and lost in 2023-26. |
| My odds | **25%** (all five lines together) |

## Card 2 (rank 2): Do not chase

| field | |
|---|---|
| Rule | A share on tonight's buying list is "hot" if today it rose 3%+ on 4 times its usual volume, or closed at its upper limit, or opened 2%+ higher. Buy hot shares one session later, at the open. Buy the others as now. |
| Why it should pay | Everybody sees the same news in the evening and buys at the open, so that price is too high. Known in the US, 1996-2008 ([Berkman 2012](https://ideas.repec.org/a/cup/jfinqa/v47y2012i04p715-741_00.html)). |
| Own evidence | After +3% on 4x volume, the open one session later was cheaper by 0.32, 0.36, 0.41 and 0.32% (t 5.1, `moment.py`). In the trend copy, waiting won on 62, 82, 75 and 95% of 40 random share lists, by +0.3, +0.9, +0.5 and +0.6% a year (`trend_wait2.py`). **Expect about half a point a year**; the bigger gaps in the table are partly luck. |
| Different from | Round 74 asked this for falling shares (swing) and found nothing. This is for rising shares. |
| Data | Have. My copy lacks round 104's dividend filter. |
| Costs, trades | No extra trades. 13 to 28% of the candidates were hot. |
| Worst case | The share runs away. In 2004-08 waiting cost 0.4% for each hot purchase. |
| Test plan | Round 104's exact book, 2020-26 and 2023-26. Must hold: (1) better on 65% of 40 random lists in both; (2) price saved above 0, t 1.5 or more; (3) worst fall at most 1 point deeper. |
| Closed? | For this question yes. A hint exists: round 104 with every purchase a day late made +11.0 against +10.4% a year in 2020-26. |
| My odds | **45%** |

## Card 3 (rank 3): Money is back, wide

| field | |
|---|---|
| Rule | The same ten shares, also after two other signs: the average share up 4%+ in 5 sessions, or the S&P 500 up 3%+ in 5 sessions. Sell 5 sessions after the last sign. |
| Why it should pay | The same crowd; a strong US week also brings courage. |
| Evidence | See the table. 12 of 16 years up. |
| Different from | As card 1. |
| Data, costs | Have; as card 1. |
| Trades | 73 to 145 a year, held 7 to 11 sessions, so longer than you asked. |
| Worst case | Worst fall 56% in 2004-08; one evening's purchases lost 23%. |
| Test plan | Show it beside card 1. Do not judge it alone: I joined the three signs after seeing their results. |
| My odds | **15%** |

## All families
Excess over the average share in % (for market signals: difference from all days), by period; t over all days. "After" = average trade after 0.4%. "Best rising" = positive in all four periods where such a pattern exists, else the best t. Every line is in `ALL.csv`.

| Family | Tries | Best rising pattern | After | Signal days a year | Strongest falling pattern |
|---|---|---|---|---|---|
| a) night and day | 80 | worst day parts of 5 sessions, 7 s.: +0.30/+0.08/+0.01/+0.17 (t 1.9) | +0.08 | 253 | day part down 3%+, 1 s.: -0.34/-0.39/-0.29/-0.09 (t -6.3) |
| b) limit days, place of the close | 80 | second upper limit, 7 s.: +1.79/+4.24/-3.31/+8.07 (t 2.1) | sign changes | 11-49 | long upper tail, 1 s.: -0.27/-0.34/-0.38/-0.26 (t -8.8) |
| c) volume | 65 | up 3%+ on low volume, 1 s.: +0.21/+0.02/+0.05/-0.08 (t 1.2) | -0.31 | 95-156 | up 3%+ on 4x volume, 1 s.: -0.44/-0.46/-0.37/-0.31 (t -7.0) |
| d) against the sector | 135 | worst on low volume, 7 s.: +0.12/+0.31/+0.13/+0.10 (t 1.6) | +0.02 | 231-252 | 3%+ behind in a day, 1 s.: -0.12/-0.35/-0.39/-0.06 (t -5.8) |
| e) late followers here | 60 | petrochemicals after their strong day, 3 s.: +0.28/+0.31/+0.14/+0.10 (t 1.8) | +0.16 | 17-50 | market up 1.5%+, shares that fell, 3 s.: -0.59/-1.12/-0.93/-0.88 (t -5.2) |
| e) US, oil, Tokyo | 120 + 144 by group | US up 3%+ in 5 s., 3 s.: +0.26/+0.39/+0.95/+0.56 (t 2.1) | +0.27 | 7-33 | oil night -2%, 1 s.: -1.22/-0.19/-0.03/-0.11 (t -2.7) |
| f) calendar, Ramadan | 165 | April, 7 s.: +0.11/+1.05/+3.25/+0.11 (t 1.2) | +1.08 | 21 | 5 sessions before Ramadan, 3 s.: -0.12/-1.56/-0.29/-1.59 (t -2.8) |
| g) highs and lows | 55 | first new 250-day high, 5 s.: +0.62/+0.12/+0.14/+0.63 (t 2.1) | +0.52 | 78-92 | new 20-day low, 5 s.: -0.55/-0.75/-0.47/-0.41 (t -6.6) |
| h) opening gaps, bought a day later | 45 | gap up 2%+, rose further, 7 s.: +0.46/+0.65/-1.14/+0.27 (t 0.6) | sign changes | 66-135 | gap up never filled, 1 s.: -0.30/-0.65/-0.39/-0.46 (t -5.5) |
| i) volume without movement | 40 | narrowest day of 7, 1 s.: +0.02/+0.08/+0.09/+0.14 (t 2.4) | -0.31 | 230-244 | busy 20 days, flat price, 3 s.: -0.42/-0.28/-0.29/+0.02 (t -3.8) |
| j) model, unseen years 2010-12/2013-16/2017-19 | 54 books | trees, rank link 5 s.: .054/.044/.033; top minus bottom third +0.53/+0.36/+0.29 | best 5: +0.09/-0.13/-0.04 | daily | |
| own: streaks, winners, size | 105 | none in all four periods | | | biggest volume jump, 1 s.: -0.26/-0.25/-0.20/-0.13 (t -10.3) |
| own: the market's own days | 85 | **busy up day, 5 s.: +1.12/+1.46/+1.84/+1.30 (t 3.4)** | **+1.27** | 9-26 | market down 0.7-1.5%, 2 s.: -0.61/-0.34/-0.98/-0.63 (t -3.9) |
| own: choice of shares inside 8 market states | 768 | busy up day, moves most with the market, 5 s.: +0.91/+1.23/+1.12/+0.49 (t 3.3) | | 9-26 | |

## How many tries, and luck
- About **2,400 tradable variants**: 1,947 patterns, 54 model books, about 400 settings and accounts around the survivors. Another 510 lines cannot be traded.
- I ran 320 market signals as accounts (without weekday rules and rules that are nearly always on) and moved the returns to random dates 200 times. Only one run had a best signal as good as the busy up day.
- Judged by t it is less clear: 3.4, and luck's best passes 3.65 in 5 of 100 cases. Both tests are for the average share, not for the ten chosen ones.
- The busy up day was on my list before I saw any market-signal result. **The three share facts were chosen afterwards.** Chosen on 2004-12 alone, two of the three come out again, and the choice still beat the average share in 2013-19 (`nested.py`).
- Cutting the data at six dates changed no signal (`trunc.py`). A recount from the raw files found the same 97 buying evenings (and one more), with averages 0 to 0.3 points lower. That recount used the version that holds longer after a new signal.

## Data faults, and what changes without them

| Fault | What I did | Effect |
|---|---|---|
| Opens equal to the close although the day had a range (perhaps copied): 10.8, 8.5, 7.9 and 7.1% of share-days | Repeated the night results and card 1 without them | Average night 2004-08: -0.14 to -0.12%; other periods nearly unchanged. Two night signals were false in 2017-19: "night down 2%+" fell from -0.61 to -0.07%, "fell 3%+, closed high" from -2.19 to -0.01%. Card 1's evenings (version that holds longer): no worse, 0 to +0.13 points. |
| Second file: 2010 dated a day late until October; weekdays missing until mid-2013; about 20 sessions missing later | Used only from 13 August 2013 | 2013-16 is really 3.4 years |
| 29 price steps over 25% across blank days (share 2210: +409%) | Scaled out | Not measured |
| 5% daily limit, 25 February to 31 March 2006 | Built in; shares opening at the upper limit cannot be bought | |
| Closes before 27 May 2018 were [averages, not auction prices](https://www.prnewswire.co.uk/news-releases/tadawul-implements-changes-to-opening-and-closing-price-mechanism-683197601.html) | Card 2 waits for the next open, not the close | |
| First file holds only companies still listed in 2020 | Cannot repair | Results somewhat too kind, size unknown |

## Looked at and rejected
- **Night moves:** a close at the upper limit is followed by +2.2, +2.3, +2.1 and +3.4% overnight. Our orders come too late.
- **US and oil nights:** the opening price has nearly all of it. After a US rise of 1%+, +0.01% is left.
- **Return to the sector:** the worst tenth keeps falling on day one, then nothing.
- **Falls on low volume:** the sign changes. On high volume they go on falling.
- **Shares that open lowest after big US or oil nights:** +0.35 to +0.66% the same day, but only for buyers inside the opening auction. The project's earlier gap study found the same and opened 2020-26.
- **New 250-day high:** loses at 0.8% in three of four periods.
- **Market at a 20-session high, third rise:** gone in 2017-19, and close to the trend book.
- **Last ten days of Ramadan to 5 sessions after Eid:** up in 13 of 15 years, but -18% in 2006 and -30% in 2008. One trade a year. I typed the dates from general knowledge.
- **Weekdays, month ends, pay days, results season, long holidays:** nothing steady.
- **The model:** real skill, smaller than the costs.

## Why not higher odds
- About half of card 1's growth comes from the choice of shares, which I picked after seeing results.
- It leans on few evenings. Without its best three, 2017-19 grew +0.9% a year.
- Its shares move more than the market, so part of the gain is extra risk.
- The crowd may be leaving: 25% of Saudi investors' trading went abroad in 2025, 8% in 2024 ([Argaam](https://www.argaam.com/en/article/articledetail/id/1882771), later years).

## Not finished
- I read the papers and the news only as abstracts and search excerpts.
- No hourly prices, so I cannot say what a small order really pays at the open.
- Card 2 was not run on the real trend book with its dividend filter.
- Card 1's exact 5-session form was not recounted from the raw files.

Everything is in a temporary folder (not kept): `ALL.csv`, `core.py`, `families.py`, `scan.py`, `lead.py`, `late.py`, `states.py`, `model.py`, `luck.py`, `famluck.py`, `strict.py`, `wide.py`, `moment.py`, `trend_wait.py`, `nightday.py`, `audit*.py`, `rawcheck.py`.
