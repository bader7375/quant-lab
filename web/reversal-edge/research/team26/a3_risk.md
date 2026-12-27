# Analyst 3, risk manager: report (26 December 2026)

**Short answer.** No risk rule turns selling without an edge into profit. One rule made the worst fall much smaller in the practice years: buy a sold put back when its line breaks. It is insurance, not income. The most useful thing I hand over is the tool "My promises in a crash". Its formulas are written and checked (`tools.js`, `tools_test.js`: 400 prices equal a second program).

Words: *line* = strike. *Promise* = one sold put or call. "+x / y" = growth a year / worst fall in %. *Per point* = growth divided by worst fall. *By formula* = estimated price, no real quote.

**What I have seen.** My own numbers end on 31 December 2019. I also read rounds 136 to 143, which contain 2020-26. I mark those numbers with *. I know how markets moved in 2020; that flatters my odds for idea 1.

## 1. Ideas, ranked

**Idea 1. Buy it back when the line breaks**

| | |
|---|---|
| Rule | Sell a put as usual. After the first evening close below its line, buy it back the next day. Wait for the next regular round before selling again. |
| Why it should pay | It saves, it does not earn. A sold put is a small bet that grows while it loses. When risk jumps, the extra pay for carrying it falls or stays flat ([Cheng 2019](https://ideas.repec.org/a/oup/rfinst/v32y2019i1p180-227..html)). My count, S&P 500: extra pay was 21% of the VIX on all evenings, 9% when a line had just broken, 14% without 2008 (`breakstudy.py`). |
| Evidence | S&P 500, 5% below, 4 weeks, by formula, above bills. 2002-19: kept +3.6 / 21.9, bought back +3.7 / 6.0. 2013-19: +3.2 / 6.1 against +2.4 / 4.1. Buy-back 10% dearer: +3.3 / 7.2; 25% dearer: +2.7 / 9.0. Seven markets with a stand-in fear index: smaller fall in all 27 market periods, better per point in 22 (`indexputs.py`, `othermarkets.py`). |
| Against it | A broken promise cost 0.07 per 100 more than keeping it, 0.30 without 2008. 45 of 100 recovered anyway. 2008 carries most of the proof. Best of about 50 settings I tried. A slice of the S&P 500 with the same fall (prices only) made +0.6, but +2.3 in 2013-19: no real difference there (`slice.py`). |
| Different from what was tried | Stops on *shares* failed (rounds 39, 63, 69, 82, 107, 108). A share stays one share; a sold put grows from about a fifth of a share to a whole one. Rounds 137 and 139 always kept to the end. |
| Data | Have: prices and fear indices. Missing: real quotes before 2019. |
| Costs, capacity | Index funds: small gap. Single shares: 6 to 12% of a straddle*, so worse there. A private account moves nothing. |
| Trades, holding | About 53 sales a year for each market, 7 bought back. Up to 4 weeks. |
| Worst case | The market opens 20% lower, as in [October 1987](https://www.federalreserve.gov/pubs/feds/2007/200713). Then the rule comes too late. |
| Test plan | More practice: S&P 500 with real VIX, 1990-2001. Exam once, 2020-26 by formula, on markets not listed as opened for selling puts: Nasdaq (VXN), gold (GVZ), oil (OVX), long US bonds (VXTLT), India. Lines: (1) worst fall a third smaller in 4 of 5; (2) better per point in 4 of 5; (3) growth at most 0.5 a year lower on average; (4) lines 1 and 2 hold with buy-backs 10% dearer; (5) better per point than selling half as many. Show 2023-26 apart. |
| Odds | 50% for the lines. 15% that it also beats the same-fall S&P slice since 2023. |

**Idea 2. Sell the wobble, not the crash**

| | |
|---|---|
| Rule | Each round, divide the pay of each of the 198 puts by its loss if the market falls 20% at once (tool 1). Sell a little of the 20 best. |
| Why it should pay | Part of the pay is for a company's own surprises. Over 20 companies these average out. The crash part does not. Dealers cannot hedge own surprises well, so they charge more. |
| Evidence | For: options on shares with much own movement are dearer ([Cao, Han 2013](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:1:p:231-249), abstract read only). Pay per crash loss as a yardstick, S&P 500 1996-2015: [Israelov, Tummala](https://www.aqr.com/insights/research/working-paper/which-index-options-should-you-sell). Against: on the index the sort did not help: +4.0 / 26.3 against +3.6 / 21.9 (`indexputs.py`). No own numbers on single US shares: I had none. |
| Different from what was tried | Round 137 sorted by pay against forecast. Its best-paid puts lost most in February 2020*. |
| Data | Have: quotes since 2019. Missing: quotes before. |
| Costs, capacity | Thin: buyers paid 0.68 per 100 a round, the real cost was 0.59*. |
| Trades, holding | About 375 a year, as in round 137*, 30 days each. |
| Worst case | 7 of 10 break together, as in September 2008. |
| Test plan | By formula: practice 1990-2003 and 2013-19, exam 2004-12. That tests only the shape of the fall, not the overpay. Real pay: paper record from January 2027. Lines: (1) worst round a quarter smaller than round 137's choice at equal pay; (2) better per point in both halves; (3) above bills after costs; (4) better than 95 of 100 random lists. |
| Odds | 20% |

**Idea 3. Leave the lone wall alone (Saudi)**

| | |
|---|---|
| Rule | Do not buy a share the morning after it closed at its lower 10% limit almost alone (at most two shares there that day). |
| Why it should pay | The limit stops the price before the news is in it ([Kim, Rhee 1997](https://ideas.repec.org/a/bla/jfinan/v52y1997i2p885-99.html), Tokyo). Morning buyers take the stop for the floor. Small investors cannot sell short, so nobody corrects it. |
| Evidence | 247 first cases, 2003-19: next open 2.4 to 2.8% lower again; then 1.9% worse than the average share in 5 sessions (t 2.4 by month), 3.7% in 20 (t 3.2). In 2013-19 only 1.1% in 5 (t 0.8) (`limit2.py`). |
| Different from what was tried | Rounds 43 and 79 skipped *all* limit closes in the storm rule: no gain. New: alone or in a crowd, short holding. |
| Data | Have. |
| Costs, capacity | None: it only removes a trade. |
| Trades, holding | About 15 cases a year. |
| Worst case | We miss a bounce. |
| Test plan | 2020-26 for this one question (please confirm it was never opened). Lines: (1) 1% or more worse than the average share in 5 sessions; (2) t of 2 by month; (3) below 0 in 2023-26; (4) worse than shares that fell 6 to 9.4%. |
| Odds | 35%. The effect on an account is small either way. |

## 2. Tools

**Tool 1. My promises in a crash**

| Input | From |
|---|---|
| share, put or call, line K, last day, contracts n, pay per share; for a call: "I own the shares" | user, once per promise |
| money in the account, pay included | user, once |
| today's asking price (optional, better) | user |
| price S = `p.c`; day swing = `uoSwing(p,h).day`; returns `q.rc`; average share `F.av` | page |

| Step (m = market move, for example −0.10) | Formula |
|---|---|
| 1 pull b | slope of `q.rc` on `F.av`, last 250 sessions, kept between 0.6 and 2.5 |
| 2 share after | S' = S × exp(b × ln(1 + m)) |
| 3 swing a year | v = 1.1 × day swing × √252, or solved from the asking price |
| 4 dearer insurance | v' = v × 1 / 1.23 / 1.61 / 2.62 / 3.81 at 0 / −5 / −10 / −20 / −30%, straight lines between; × 1 when the market rises |
| 5 price after | w = v' × √(days/365); a = ln(S'/K)/w + w/2; put = K·Φ(w−a) − S'·Φ(−a); call = put + S' − K |
| 6 loss | 100 × n × (price after − pay). Call on owned shares: never above 0 |
| 7 broker's minimum | 100 × n × [price after + the larger of (20% of S' − distance still to the line) and (10% of K; for calls 10% of S')] ([Cboe](https://www.cboe.com/us/options/strategy_based_margin); brokers may ask more). Full money: 100 × n × K |
| 8 forced closing | smallest fall at which the sum of step 7 passes the money (halve 0 to 60% forty times) |
| 9 hurts most | largest loss, shown beside its part of the pay |

Worked example: made-up shares, 28 days left, $20,000 in the account. Minus = gain.

| Promise | S, K, n | Day swing, b | Paid | −5% | −10% | −20% | −30% | +10% |
|---|---|---|---|---|---|---|---|---|
| CALM put | 100, 94, 2 | 1.2%, 0.7 | $82 | 248 | 731 | 2,055 | 3,552 | −77 |
| BANK put | 60, 55, 3 | 1.7%, 1.1 | $105 | 345 | 1,009 | 2,753 | 4,621 | −100 |
| WILD put | 180, 155, 1 | 3.2%, 1.8 | $229 | 579 | 1,602 | 4,117 | 6,585 | −210 |
| TECH call, not owned | 220, 245, 1 | 2.0%, 1.3 | $150 | −65 | −66 | −24 | 25 | 1,017 |
| **All** | | | **$566** | **1,107** | **3,275** | **8,901** | **14,783** | **631** |
| Broker's minimum (today 9,217) | | | | 12,355 | 15,659 | 19,760 | 24,176 | 11,257 |

WILD at −10% by hand: share 180 × 0.9^1.8 = 148.9. Swing 55.9% × 1.61 = 90%. Price 18.31. Loss 100 × (18.31 − 2.29) = $1,602.

What the phone says:

> **If the market falls 10% tomorrow**
> Your 4 promises would cost about **$3,300**. You were paid $566 for them.
> **Hurts most:** WILD. Almost half of the loss.
> **Your money:** you have $20,000. The broker would want about $15,700. Enough.
> **Careful:** from a fall of about 20% the broker may close everything without asking you.
> Buttons: 5%, 10%, 20%, 30%, up 10%.
> *This is a sum, not a forecast.*

How honest is it? For S&P 500 puts by formula, 936 weeks of 2002-19, the real worst loss passed the −10% number in 10 weeks and the −20% number in one, 2008 (`toolcheck.py`). February 2020 was worse: 27 to 31 per 100*. So the 30% button must stay. The pull missed a share's crash fall by 8.5 points on average, on Saudi crashes (`crashbeta.py`). It is **not tested on US shares**.

Never claim: a largest possible loss, a chance, a date, or that someone will trade at this price.

**Tools 2 to 6**

| Tool | Inputs | Formula | Example | On the phone | Never claim |
|---|---|---|---|---|---|
| 2 How many break together? | User: number of promises N. Page: `ON.months.d` | Sort the months; middle, 95th of 100, worst; × N / 100 | N = 10, months to 2019: none in 51 of 100 months; 2 in a bad month; 7 in September 2008 (7 in February 2020*) | "In half of all months none broke. In the worst, 7 of 10 broke together." | That a formula sees it: the usual one said 5 at most (`together.py`) |
| 3 How many may I sell? | User: money, crash budget (start: one year of bill interest), free money. Page: tool 1 | c = loss of one contract at −20%; B = budget × money; the smallest of (B − open loss)/c, (B/5 − loss in this share)/c, (B/2 − loss on this date)/c, free money/(100K); round down | $50,000, 4%: B = $2,000, $400 a share; BANK costs $918: 0. At 10%: 1 | "None. One contract could cost $918 in a crash. You allow $400 for one company." | That the budget is the most you can lose. A fifth and a half are my judgement |
| 4 What if the report goes badly? | User: promise. Page: `q.rep`, `q.rc`, chance of a report `uoSwing(p,h).P` | Per past report the larger move of its day and the next; J = larger of 1.5 × the biggest and 5 × day swing; S' = S·e^−J (call e^+J); loss as step 6 with v | Moves 3, 5, 9, 4%: J 13.5%; share 120 to 104.8; put 108 paid $90: loss $445 | "A bad report could cost about $450. You get $90 for that risk." | A direction. Only about six reports are known |
| 5 Keep, buy back, roll? | User: asking price, next dividend. Page: `uoFair`, `ON.over` | Left = 100n × ask; usual = 100n × S × uoFair × over; buy back if left ≤ usual + fee. Early call-in: put, ask − (K − S) < K × rate × days/365; call, dividend > ask − (S − K); only if past the line. A roll = today's loss plus a new promise, shown apart | CALM at 104, 7 days, ask $0.04: left $8, usual $7 + $1.30; −10% costs $146 | "You can still earn $8. A 10% market fall would cost $146." | That rolling repairs a loss, or that early profit adds growth |
| 6 Saudi: how much, if I cannot get out? | User: money, sessions, risk (start 1%). Page: price, day swing (60 sessions), riyals traded a day (to be added) | bad = 3.5 × swing × √sessions; the smallest of risk × money/bad, 2 × risk × money/27.1% (three limit days), 1% of a day's value, 20% of money | SAR 100,000, 2%, 5 sessions, 8 m a day: bad 15.7%, SAR 6,390 | "Buy for at most SAR 6,390. One trade in a hundred may lose SAR 1,000. Three limit days: 1,730." | That it stops there: past the line the loss averaged 1.3 times, at worst 4.5 times (`saudi_book.py`) |

## 3. Seller's safety rules

| Rule | Evidence |
|---|---|
| 1 Look at the crash number before the pay. | LJM told clients about 20% for a bad day, says the SEC; it lost over 80% in two days of February 2018 ([SEC](https://www.sec.gov/file/sec-complaint-2095); settled, nothing admitted). |
| 2 Keep the full money ready. Never borrow. | The broker may sell without calling ([FINRA](https://www.finra.org/investors/insights/margin-calls)). Reward per risk of sold S&P options: 1.83, after costs and margin calls 0.16 ([summary](https://www.cxoadvisory.com/equity-options/good-deals-in-broad-market-index-options/)). OptionSellers, 2018: about 300 accounts closed, more money demanded ([report](https://www.bloombergquint.com/markets/broker-seeks-millions-from-customers-of-wiped-out-fund-manager)). |
| 3 Sell calls only on shares you own. | The loss has no end. Even calls on owned shares lost a little in round 137*. |
| 4 The broker's test is no safety test. | It tries ±15% on single shares ([FINRA](https://www.finra.org/rules-guidance/notices/07-11)). In September 2008, 88 of 100 shares fell over 10% in 30 days (`together.py`). |
| 5 Ten promises are one bet in a crash. | Shares moved together at 0.8 of 1 on 16 March 2020, a record ([S&P](https://www.indexologyblog.com/2020/03/25/coronaviral-correlations/)). |
| 6 No company above a fifth of the crash money. | Archegos, few names: Credit Suisse lost about $5.5bn ([report](https://sec.gov/Archives/edgar/data/1159510/000137036821000064/a210729-ex992.htm)). |
| 7 Spread the last days, but do not rely on it. | Four start weeks: worst fall 16 to 28. Spread: 22 (`stopstudy.py`). It removes luck, not the crash. |
| 8 A report's high pay is no gift. | Buyers of straddles before reports earned 3.3% ([study](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/anticipating-uncertainty-straddles-around-earnings-announcements/7B34877AD5E06304BA3C55FBA3219FDD)). Round 137 saw no such sign*. |
| 9 The buyer may come early. | Calls: before a dividend ([Fidelity](https://www.fidelity.com/learning-center/investment-products/options/dividends-options-assignment-risk)). Puts: deep past the line ([Merrill](https://www.merrilledge.com/investment-products/options/how-when-exercise-options)). |
| 10 In a panic, name your price. | 5 August 2024: the VIX rose 180% before the open, mostly because dealers widened quotes ([BIS](https://www.bis.org/publ/bisbull95.htm)). |
| 11 After a loss, do not sell more. | Professionals with morning losses were 16% more likely to take high risk after noon ([digest](https://rpc.cfainstitute.org/research/cfa-digest/2005/11/do-behavioral-biases-affect-prices-digest-summary)). |
| 12 Not selling is allowed. | 93% of private Indian traders lost over three years, to March 2024 ([SEBI](https://www.sebi.gov.in/media-and-notifications/press-releases/sep-2024/updated-sebi-study-reveals-93-of-individual-traders-incurred-losses-in-equity-fando-between-fy22-and-fy24-aggregate-losses-exceed-1-8-lakh-crores-over-three-years_86906.html)). |
| 13 Saudi: plan for no exit. | In the worst weeks 94 of 100 shares fell. Past five shares the swing hardly shrinks: 3.9% a week with 5, 3.6% with 20 (2013-19). Weekend gaps are 1.7 times as wide as other nights, with no clear reward (`saudi_book.py`, `saudi_risk.py`). |

## 4. Looked at and rejected

Growth per point in 2002-19, by formula, against 0.16 for simply keeping (`indexputs.py`, `stopstudy.py`).

| What | Why not |
|---|---|
| Buy back at 2 or 3 times the pay | 0.30 and 0.18, idea 1 has 0.61. With prices 25% dearer, 0.14 and 0.09 |
| Rolling down and out | 0.12; worst fall 33.5. I found only broker pages, no serious study |
| Early profit at 50, 75, 90% | 0.14, 0.13, 0.16 |
| Bought wings, 5 or 10 points lower | 0.12, 0.16; real quotes +0.5 / 2.9 against +2.6 / 4.4* |
| Selling only when pay per crash loss is high | 0.02 to 0.09 |
| Size by crash loss, as a way to grow | 0.14 to 0.16. Useful as a limit (tool 3) |
| Kelly | Says 2% or 400% of the account when a crash month goes from 1 in 120 to never |
| "Average of the worst days" from the page's 380 sessions | Too few bad days inside; that was LJM's mistake |
| Volatility targeting | Rounds 138 and 141 failed*; no real-time gain over 103 strategies ([Cederburg 2020](https://experts.arizona.edu/en/publications/on-the-performance-of-volatility-managed-portfolios/)) |
| Pause after a losing month | The brake failed in round 118 |
| Saudi: size by own swing | Worst fall unchanged (`saudi_book.py`) |

## 5. Not finished, not sure

- Tool 1's pull and step 4 need a test on US shares, 2000-2019, before the page shows them. Falls of 20 to 30% in one day stretch the price formula far beyond what it was fitted on.
- All my option results are by formula. That formula was fitted on 2019-26 quotes: prices, not results.
- One early-profit version (sell a new put at once) was built wrongly. I did not use it.
- SPAN and TIMS grids: tool 1 follows their idea, one table of moves, but wider.
- Good to know if puts turn into shares: above $60,000 of US assets, heirs must file with the US tax office ([IRS](https://www.irs.gov/node/10433)).

**My advice:** build tools 1 and 2 first, test idea 1 once, put idea 3 as a filter into any new Saudi plan before its exam.

Files: a temporary folder, not kept
