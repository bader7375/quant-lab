# Analyst 4: short-term regularities in Saudi shares

**Short answer.** I found no price pattern of 1 to 7 sessions that beats its 0.4% costs in all four practice parts. What is left are a few known *dates* on which somebody must trade, or trades carelessly. I offer four such ideas. My honest guess is one chance in three that any of them passes. "Nothing" is the likeliest answer.

**How to read this.** The practice parts are 2004-08, 2009-12, July 2013-2016 and 2017-19. "Over" means points above the average liquid share on the same days. A t above 2 is unlikely to be luck, but I looked at well over 150 variants, so some lucky ones are expected. Names like `c1` are my scripts in a temporary folder (not kept). I saw web sources only as search results, never in full.

## Ranking

| | Idea | Trades a year | Exam years | Odds |
|---|---|---|---|---|
| 1 | Sell to the index funds | 10-25 | 2020-26 closed, but I read a press average for 2024 | 18% |
| 2 | Buy what the index funds dumped | 20-40 | 2020-26 closed | 12% |
| 3 | The free-share crowd | about 20 | 2020-26 closed | 12% |
| 4 | New listing from day four | about 8 | 2020-26 closed | 5% |

An "index day" is the session at whose close MSCI or FTSE Russell changes are carried out. There are about eight a year, known long before.

**The same five lines for every card.** (1) The average trade is positive after 0.4%, with t of at least 2, counting each date once. (2) It beats the average share on the same days, with t of at least 2. (3) It is still positive in 2023-26. (4) It is still positive at 0.8% costs. (5) No single date brings more than a quarter of the profit.

### 1. Sell to the index funds

| | |
|---|---|
| Rule | MSCI and FTSE publish which Saudi shares they add. Buy those shares at the open five sessions before the index day. Sell in the closing auction of the index day. |
| Why it should pay | Index funds must buy at that closing price, whatever it is. They are judged on matching the index, not on the price. It is partly traded away: hedge funds do the same. |
| Evidence | 56 markets, 2006-23, over 3,500 changes: added shares rise from the day after the notice and peak on the last session before the change counts, more so in emerging markets ([NTU](https://www.ntu.edu.sg/business/research/nbs-knowledge-lab/nbs-research-blog/index-tracking-rigidity-and-arbitrage-opportunities-in-msci-index-reconstitutions)). Saudi 2024, 26 added shares: +2.2% in the five sessions before, +0.8% on the day, -0.5% in the five after, costs not mentioned ([Al-Eqtisadiah](https://aleqt.com/2024/12/28/article_2754802.html)). Mine (`d1`, eight index days of 2019): 86 shares that jumped on 3x their normal value had gained 1.2 points over in the five sessions before (t 3.7), 3.0 on the day, and lost 1.4 in the week after (t -1.5). I picked them by the jump itself, so this is a picture, not a test. |
| Different from | I found no earlier round that used index dates. |
| Data | Prices: have. Lists of added shares 2019-26: missing, to be collected by hand from MSCI and FTSE notices (about 60 dates). |
| Costs, capacity | 0.4%. These auctions trade billions, so size is no problem. |
| Trades, holding | 26 in 2024, fewer in late 2026. Six sessions. |
| Worst case | All trades share the same week. A market slide hits them together, 5% to 10% down (my estimate). |
| Test plan | Fix the rule as written. Open 2020-26 once. Show 2024 apart: it must also hold without 2024. |
| Odds | 18% |

### 2. Buy what the index funds dumped

| | |
|---|---|
| Rule | On the evening of an index day, take the liquid shares that traded 3x their normal value and closed at least 1.5 points weaker than the average share. Buy at the next open, sell at the open five sessions later. |
| Why it should pay | The seller is a fund that must sell at the close, without bad news. On ordinary days heavy selling usually is news. |
| Evidence | Mine (`c2`): 2019, 40 trades on 7 days: +1.23% after costs (t 1.1), +0.59 over (t 0.5). The same rule on all other days (`d1`): -0.55, -0.83, -0.52, -0.19% after costs in the four parts. The direction fits, the proof is missing. Published: shares removed from MSCI's emerging index dipped, then climbed back, 2016-20 ([Cape Town thesis](https://open.uct.ac.za/items/b6627141-e4e2-4ac6-b9b6-82ad43d68aeb)). |
| Different from | r100-103 bought losers of market shocks. Here the date is known and the seller is forced. |
| Data | Prices: have. Dates: can get. No name list needed. |
| Costs, capacity | 0.4%, small shares nearer 0.8%. |
| Trades, holding | 20-40, five sessions. |
| Worst case | The share is removed because the company is sick, and keeps falling. Worst date in 2019: 5.0 points behind the average share (19 September, `c1`). |
| Test plan | 2019 is only a first look. Keep the thresholds. Open 2020-26 once, together with card 1. |
| Odds | 12% |

### 3. The free-share crowd

| | |
|---|---|
| Rule | A company calls the shareholder meeting that will approve bonus ("free") shares. Buy at the open five sessions before the meeting. Sell at the open of the meeting day, before the right is gone. |
| Why it should pay | Small buyers love free shares and come late, although the price is cut by the same ratio next day. Hardly anyone can sell short against them. |
| Evidence | China: after suspicious splits prices rise briefly, then fall below the old level. Small buyers hold the loss ([Titman, Wei, Zhao 2022](https://econpapers.repec.org/RePEc:eee:jfinec:v:145:y:2022:i:3:p:762-787)). India: no profit left to take ([2022 study](https://ideas.repec.org/a/ids/ijicbm/v27y2022i1p1-17.html)). Saudi: no study found. I tried to read the dates out of our old price file (`b1`, `b2`). It gave 11 dates, 8 of them doubtful, so it says nothing. |
| Different from | r128-129 bought before cash payouts. Here no money is paid, only crowd behaviour counts. |
| Data | Can get: Yahoo's split list, 274 Saudi events from 2015 on (`web/reversal-edge/research/r59/splits59.py`). Drop share cuts and check each date against the raw price. |
| Costs, capacity | 0.4%, small shares nearer 0.8%. |
| Trades, holding | About 20, five sessions. |
| Worst case | The crowd already bought at the first announcement. A limit-down day costs 10%. |
| Test plan | Practice 2015-19. Go on only if at least 3 of the 5 years are positive after costs. Then 2020-26 once. |
| Odds | 12% |

### 4. New listing from day four

| | |
|---|---|
| Rule | Ignore a new share for three days. Buy at the open of day four, sell at the open of day nine. |
| Why it should pay | People who got shares in the offering sell within days at any price. |
| Evidence | Mine (`p4`): 72 listings 2009-19: mean +2.8%, median +0.5% before costs, +2.0 over (t 1.1). 2004-08: -0.3 over. A few big winners carry the mean. |
| Different from | Our filter needs 120 sessions of history, so no round has looked at young shares. |
| Data | Prices to 2019: have. Later listing dates: can get from Yahoo. |
| Costs, capacity | Wide gaps between bid and ask, count 0.8%. |
| Trades, holding | About 8, five sessions. |
| Worst case | Several limit-down days in a row, 20% or more down (my estimate). |
| Test plan | The limits for new shares changed in November 2020, so practice years hardly speak for today. I would not spend an exam on it. |
| Odds | 5% |

## Three findings for the rules you already have

- After a market fall of 1.5% or more, the day's three biggest losers opened another 0.6% to 2.1% lower next morning, in all four parts (t -1.9 to -8.7, `c1`). Buying at the next open is right. Never buy them at the evening's close.
- A share that falls 5% or more, and 5 points more than the market, keeps lagging: 0.3 to 1.1 points over three sessions, in all four parts (t beyond 2 in two of them, `p6`).
- After a market rise of 1.5% or more, the three weakest shares opened 0.3% higher next morning since mid-2013 (t 1.7 and 2.4, `c1`). The ten minutes of trading at the closing price would catch that. It is only a note for the paper watch of the relief day, because those exam years are used up.

## Facts a short-term trader must know

| Fact | Date | Source |
|---|---|---|
| Trading week Sunday to Thursday | since 29 June 2013 | [study](https://vuir.vu.edu.au/46257/1/IMFI_2022_04_Alsayari.pdf) |
| Opening auction 9:30-10:00, trading to 15:00, closing auction to 15:10, then ten minutes at the closing price | now | [exchange](https://www.saudiexchange.sa/wps/portal/saudiexchange/rules-guidance/capital-market-overview/trading-cycle-and-times?locale=en) |
| The closing price comes from an auction. Before, it was an average, so nobody could trade at it | since 27 May 2018 | [Argaam](https://www.argaam.com/en/article/articledetail/id/550018) |
| Daily limit 10%. New listings 30% on their first three days | since 8 Nov 2020 | [Argaam](https://www.argaam.com/en/article/articledetail/id/1416480) |
| Settlement after two days. Covered short selling allowed | since 23 April 2017 | [notice](https://prnewswire.com/news-releases/saudi-stock-exchange-officially-transitions-to-t2-settlement-cycle-620440813.html) |
| Smaller price steps: SAR 0.01 below 25, 0.02 below 50, 0.05 below 100 | since 29 June 2025 | [Argaam](https://www.argaam.com/en/article/articledetail/id/1823880) |
| Usual broker fee 0.155% a side. With the gap between bid and ask, 0.4% a round trip is fair | now | [broker](https://alinmacapital.com/tadawul-fees) |
| Open to all foreign investors | since 1 Feb 2026 | [regulator](https://cma.gov.sa/en/MediaCenter/NEWS/Pages/CMA_N_3974.aspx) |
| Individuals made 81% of buys in late 2015. Foreign institutions made 39% in July 2026. The careless crowd is shrinking | 2015, 2026 | [2015](https://www.slideshare.net/AdelAlGhamdiCFA/retail-domination-of-saudi-stock-market-trading-activity-continues-to-provoke-volatility), [2026](https://www.okaz.com.sa/economy/na/2259641) |
| Index days are giant: one closing auction lifted the day's value from SAR 4.4bn to 10.2bn | 29 May 2025 | [Argaam](https://www.argaam.com/en/article/articledetail/id/1817842) |
| Quarterly reports are due within 30 sessions, 15 before | since 2017 | [regulator](https://cma.gov.sa/en/MediaCenter/NEWS/pages/cma_n_2065.aspx) |
| A shareholder meeting is called at least 21 days ahead. Free shares go to owners on the meeting day | now | [regulator](https://thameen.cma.gov.sa/shareholders-rights/?lang=en) for the 21 days, company filings for the rest |
| Market makers, first for a few big shares | since Dec 2022 | [notice](https://www.zawya.com/en/press-release/companies-news/saudi-exchange-launches-market-making-framework-for-equity-and-derivatives-markets-b7onn0h8) |

## Looked at and rejected

My results are after costs unless marked "over" or "before costs". Four numbers are the four practice parts. Published effects are before costs, as far as I could see.

| Idea | Published | Practice years | Script |
|---|---|---|---|
| Falls of 6% to 9.5%, bought at the second open after, held five | [Egypt: turn after two to three days](https://research.birmingham.ac.uk/files/18361678/Farag_Influence_price_limits_Quarterly_Review_Economics_Finance_2015.pdf) | The nearest miss: +0.5, +0.5, 0.0, +1.2%, t at most 1.8. Same family as r100-103, so its exam years are used up | `p6` |
| Limit-down, bought two sessions later, held five | same | -1.2, -1.1, -1.7, -1.6% | `p6` |
| Following limit-up shares, same timing | [China: big accounts buy that day, sell the next](https://www.nber.org/papers/w24014.pdf) | +0.9, +1.1, -1.3, +1.2% | `p6` |
| Weekly losers and volume shocks, 30 variants | [Saudi, 2009](https://ideas.repec.org/a/eee/ememar/v10y2009i3p207-225.html) | none positive in all four parts | `p3` |
| Heavy falls in the results season, bought five sessions later | [Saudi: five days of overreaction, then up](https://core.ac.uk/download/pdf/337507.pdf) | -1.8, +1.3, +0.6, -0.3% | `c1` |
| Relief after the last reporting day | none found | +1.8, +1.8, +0.5, -1.3% before costs | `c2` |
| Laggards of a rising sector | [Saudi 2004-15: groups continue from day to day](https://econpapers.repec.org/RePEc:eme:rafpps:raf-12-2014-0146) | over 0.0, 0.0, +0.3, -0.3 | `c1` |
| New York's news at the start of the week | [US leads other markets](https://arxiv.org/pdf/2504.07855) | +1.0% next day after a US rise of 2% in 2009-12 (before costs), gone since 2013 | `p2` |
| Oil moves and material shares | [Saudi, 2024](https://ideas.repec.org/a/eee/eneeco/v132y2024ics0140988324001245.html) | the opening price already has it | `c2` |
| The quarter's losers at the quarter's end | none found | over +0.1, +0.9, -2.2, 0.0 | `c2` |
| Same-sector shares after a new listing | [+1.3 points in 16 days, 2006-22](https://cma.gov.sa/en/AboutCMA/ResearchAndReports/Documents/Industry_Spillover_Effects_of_IPOs_in_The_Saudi_Stock_Market.pdf) | over -0.6, 0.0, then -0.4 for 2013-19 | `p7` |
| Six months after a listing, when founders may sell (date is my assumption) | none found | over -0.5 in 2004-08, +0.1 in 2009-19 | `p5` |
| Weekdays | [Saturday gains in the old week](https://ideas.repec.org/a/taf/applec/v47y2015i58p6317-6330.html) | gone with the old week in 2013 | `p1` |
| Ramadan, Eid, turn of the month | [gains before holidays, 2009-20](https://doaj.org/article/3b22c835f3194425859888ded9ec85d8) | failed in r27 and r45, few trades | |
| Rights issues, daily foreign holdings, Google searches | [rights news, 2013-23: falls when the money pays debt](https://ideas.repec.org/a/spt/apfiba/v15y2025i3f15_3_1.html) | data missing | |

## What I would do

Collect the MSCI and FTSE notices of 2019-26 and test cards 1 and 2 together. They share the dates and the work. Card 3 comes next, because its list is one script away. Skip card 4.

## Openness

I computed nothing after 31 December 2019. I read these results that include later years: our r100-103 and r128-129, the NTU study (to 2023), Al-Eqtisadiah (2024), papers on new listings and rights issues (to 2023), and news about index days (2025-26). Our files hold only companies that still existed later, which flatters every rule that buys falling shares. Unfinished: the bonus dates and the index name lists.
