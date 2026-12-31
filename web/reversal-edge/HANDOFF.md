# Handoff: Reversal Edge, the Fable edition (written 2026-12-23, updated 2026-12-31 after rounds 151-154: walk-forward, VWAP, the habits of every Saudi share, 100 books)

For a new conversation. It holds what is needed to carry on the work, not the story of how we got here. Every fact comes from
the repo files or from the two 2026-12-23 sessions. Repo `bader7375/quant-lab`, branch **`claude/cool-franklin-k81mby`** (not merged
to main; it holds everything of the older `claude/bold-hamilton-txnvqu`), folder `web/reversal-edge/`.

To start: "Read web/reversal-edge/HANDOFF.md on branch claude/cool-franklin-k81mby of bader7375/quant-lab, then carry on from
section 4."

---

## 1. الهدف النهائي | The goal

Give the user a Saudi (Tadawul) stock plan with high reward and low risk. It must be proven by honest tests written down before
they run, and shown clearly every day in the Fable phone terminal. Nothing the user trades changes without their yes.

---

## 2. القرارات التي اتخذناها وسبب كل قرار | Decisions taken, and why

| # | Decision | When, and the user's words | Why |
|---|---|---|---|
| 1 | Build next to the live system, never inside it: research in `research/r71` onward, the product in `fable/`, a separate terminal | the brief (`FABLE_PROMPT.md`) | The user decides what goes live; the live list is the record of what is traded |
| 2 | The live plan is **Strategy A** since 2026-12-03 (before it: the Bader strategy from 2026-11-10; plan A on 2026-11-09 only) | changed in the live session | This branch has no record of why A was chosen; that is on the live branch `claude/nice-gates-8aa4yb` (its rounds 85-91) |
| 3 | The stock ranker is **ranker C** | 2026-11-06, "Yes let's switch to scanner C" | Round 58: better than the old M0 |
| 4 | When signals outnumber free slots, buy **the most volatile first** (60-day volatility) | 2026-11-09 (round 66) | Volatility alone beat an ML blend in every era; rounds 95-96: no learned pick score beat it |
| 5 | **Market returned** is its own section of the live list | 2026-11-08 | The user's request. It rests on 53 trades in 14 years and failed in the US |
| 6 | A separate Fable terminal (a new artifact), fed by **one** scheduled task at 16:55 Riyadh in this research session | 2026-12-04, "Yes refresh by themselves each day" (a first version was refused on 2026-11-13) | A new artifact cannot read the live one's database; the three live tasks stay untouched |
| 7 | The **Fable swing** and the **Fable ladder** stay on paper | 2026-12-14, "let us keep swing paper" | The swing passed the strict test against the live rule but not against the ladder, and trades only about 7 times a year |
| 8 | **Swing 3 a day** is kept for bigger swing trades, as research | 2026-12-16 | Twice the signals and a smaller fall, but 0.1-0.2 points a year less growth in 2020-26 (it failed the strict test) |
| 9 | The **strategy book**: every strategy, every buy signal since 2013, bought or skipped and why; the user picks one | 2026-12-14 | The user's request. "Work with this one" saves `prefs/choice`; it changes nothing live |
| 10 | **Defaults** for any risk work | 2026-12-16, "Defaults" | Worst fall no bigger than each strategy's own; positions of at least 1% of the account; at most 3 buys a day and 36 positions |
| 11 | The two 10-session **relief day** rules are watch-only from the 2026-12-17 close | "Yes add it as watch only + try to improve it" | They made money in both confirm periods, but that is known only from those periods. Review at 30 closed watch trades or on 2027-12-31, whichever is later |
| 12 | **Trend in profitable companies** (round 104) and its **+ stock ranker** version (round 105) are in the book as research, not traded | 2026-12-17 | Both passed every registered test; trading them needs the user's yes (decision 1 in section 4) |
| 13 | **Rebound Edge** and **Hold Edge** (and their 40-session versions) are descriptive indicators only, never filters or exits | rounds 80-83; "Add it as indicator only" (2026-11-14, a Rebound Edge column in the live list) | They tell good setups from bad ones, but no rule using them beat the plain rule, and selling on Hold Edge made the account worse |
| 14 | **No stop losses** | rounds 39, 63, 69, 82 | Every stop tested made results worse; trades down 10% or more after 5-10 sessions still made +6% to +16% from there |
| 15 | Buy at the **10:00 open** | round 74 | Buying at the close or with limit orders did not beat it |
| 16 | **Company figures**, a **decision card** for every Saudi stock, and the card's items **ranked by weight** | 2026-12-17 to 12-20; "But i have zero knowledge in financial." | Plain decision help. The weights come from tested evidence; figures that were never tested get weight 1, "For understanding only (never tested)" |
| 17 | **Yahoo only** for data | the brief | "The exchange's own site and MarketScreener block automated access. Don't try to get around that." |
| 18 | The old years **2004-12** come from the user's uploaded Tadawul file (`research/tadawul/library`) | 2026-12-13, "yes. yes" | A second era for design checks, never looked at before |
| 19 | Round numbers **92 and up** on this branch | 2026-12-13 | The live branch used 85-91, and it has its own, different `r71` and `r72` |
| 20 | **A new Fable terminal** at the same address: Today, Stocks, Chart, Strategies, Proof | 2026-12-23, "I mean Upgrade it. like everything inside. from the chart and visuals until the strategy by itself. I want it better 1000x" | The old page cut its tables off on a phone, used small print, and did not say in one sentence what to do tomorrow |
| 21 | **One engine for each weather** (round 106): Strategy A in storms, unchanged; **the Leaders** in calm weather, on paper only | the same request | All 7 registered tests held, but 2020-26 was not new for this family, and by the registered order the trend book with the ranker stays first |
| 22 | The **daily updates are silent**: they write to the terminal and say nothing in the chat | 2026-12-24, "Update the data daily on artifact only no need to write anything in the chat." | The page itself shows the date and any problem |
| 23 | **One night of open research** (rounds 113-130): 27 ideas, learned scores, signals, trades and money. Nothing traded changed; nothing was started | 2026-12-24, "Find something help the system to make money. Try to make ml to make score based on data that learn from. Try to make advanced indicators etc.." | Three came through (section 4, "What the night found"); the page Proof > Ideas shows where each of the others stopped |
| 24 | **The January rebound is frozen** as tested in round 123 (40 US income funds, or PCEF and XMPT half each; end of December to the first open of February) | 2026-12-25 | It passed all six lines, and three more in 16 older winters. It starts, on paper, only with the user's yes |
| 25 | **The US side of the map favours shares by the frozen rebound rule** (rounds 107-111, not changed by one number), and by nothing else. Five learned or hand-made US scores were tested and dropped | 2026-12-25, "Now I want to improve picking stocks like saudi for us market in the map. I want somthing to favor stock picks. Something very advanced but not overfitting" | No score for every US share passed its lines (rounds 131-135). The rule's zone passed all four on the map's own kind of list (round 135, part C). A favourite is on paper only |
| 26 | **A third class on Stocks: "US options"** beside Saudi and US 200, which stay as they are. The user picks a percentage and a date; the page says which US shares will most likely not fall (sell puts) or not rise (sell calls) further | 2026-12-25, "I want to add third in stocks called Usoption. This class I want to pick to predict two things stocks will not fall/rise more by percentage (I chose the percentage) Here i could sell puts and sell calls. Volatility is predictable thing. So make stratey that works based on this concept. Keep saudi and us200 as it is." | The size of the moves can be forecast, the direction cannot (round 136). The formula promised a little too much, so the page prints the lowest figure that came true. **Selling them at real prices did not pay** (round 137: +0.2% a year in 2020-26, worst fall 15.5%), so the class shows how far shares are likely to move; it is not a way to earn |
| 27 | **Nine ways to earn from the forecast of moves were tried, none is followed** (rounds 137-143). The class got a tab "What earns?": all nine on one map of growth against worst fall, what earned instead (Rebound 100, the shares themselves), and a tool that says how much of a share costs the same when it goes badly | 2026-12-25, "So you said it cannot generate money bu selling cal and put. How can make it generate money. Create strategies and find ways. As volatility is forcastable. With managing the tisk." | Every way had its lines written down before. Since 2023 a small piece of the S&P 500 with the same worst fall did better than all seven that have an account; the other two did no better than the plain way. The price of an option holds the forecast already |
| 28 | **A fourth class on Stocks, "Saudi short"** (rules that hold a share for days, only buying, on paper), and **a better US options class**: a forecast that also hears option prices, a hundred endings, a money map, the tab "My risk". The ideas came from **six AI analysts and a boss**, who judged 19 cards | 2026-12-26, "Still I want to improve the Us option, I want you to make advances predictions of volatility. That I can generate money. Advanced strategy. Advanced Risk management. Advanced visualization. For saudi Short strategy. Work more in this one. Add this the stock classification. I want your idea generated by studying the market well. Read, analysis, assign agent for you to study the market and generate ideas, and there is a boss for them." | One thing passed: the forecast (round 144). No idea that earns passed. Nothing traded changed, and nothing was started on paper beside the relief rule that has run since 17 December |

---

## 3. ما جرّبناه ولم ينجح | Tried and did not work (do not repeat without a new angle)

**Before the Fable edition (rounds 27-70; the list in `FABLE_PROMPT.md`):**
- Stop losses of every kind (39, 63, 69).
- Entering on a bounce or a first green candle (42, 63).
- Split exits, or selling when Z is back at 0 inside the 5-slot plan (41, 43, 70).
- A higher ML bar (70) and financial quality (59).
- Meta-labeling (62), and Z curve, rebound memory or capitulation volume (61).
- A Z touch-momentum filter (60) and 14 classic TASI bottom signals (47).
- GP rule search, a CNN chart reader and an online meta-allocator (46).
- Calendar effects (45), more but smaller positions (69), and a US direction model for options (44).
- Second engines for the idle money, such as trend breakouts or ML leaders (67): they brought 17-25% falls and losing years.
  (Round 106's version works only in calm weather, once a week, with a brake: worst fall 9.3% in 2020-26 at 75% of the account.)
- The market-turn window, which failed in the US.

**Fable rounds (71-106):**

| Tried | Round | What happened |
|---|---|---|
| Buys spaced 3 sessions apart | 73 | Failed abroad: it only invests less |
| A swing shape chosen on other markets | 77 | Stopped at the Saudi design gate |
| 36 changes to the swing: zone by weather, later sales, candidate order, size from volatility or depth, 2 buys a day, calm-weather dips in an uptrend, liquidity bar, daily limit, sector cap, 10-session swing, no quick re-buy, exposure ceiling, rotation | 79 | None passed. One lead only: rotating into a deeper stock when the book is full won abroad (17 of 22 market-eras) but never acted on Saudi 2013-19 |
| Swing line -2.25, or two buys a day | 78 | Failed the stress test (falls of 8-9%). Do not move the line up to get more trades |
| Rebound Edge as a filter, or alone; a chance-of-win indicator; 19 extra stock and market readings | 80, 81 | No rule using them beats the swing. The chance of a win barely moves (65-77%) |
| An exit read from an indicator; the trade's path so far as an input; selling early on Hold Edge 40 | 82, 83 | Made the account worse |
| The swing on the 200 US option favourites | 84 | Description only: lost money in 2001-09; worst trade -72% |
| The price-only shapes of A and Bader in 2004-12 | 92 | Made money, but their picks were no better than random picks |
| More signals, less risk and more growth, all at once | 93, 94 | Failed: two of the three at best |
| Five learned pick scores (6,698 signals since 2002) | 95, 96 | None beat "most volatile first" |
| Reversal Odds from volatility, Bollinger and range measures | 97 | Odds 12-30 points off: no indicator |
| US Bollinger reversion in an uptrend; the 2-day RSI dip | 98 | Bollinger: 2020-26 -1.7% a year, worst fall 50%. RSI: loses at 0.8% costs |
| Patient capital for A, Bader and Swing 3 a day: waiting for market depth, a budget that grows with the fall, a second chance for repeats, selling at Z 0, 36 positions of 1% | 99 | Nothing held in both design eras (2013-19 and 2004-12) |
| Saudi short: the calm-day shock bounce, and the relief day held 5 sessions | 100, 101 | Both lost money in 2023-26 |
| Single-stock oversold signals: 2-day RSI, Bollinger, down streaks, 5-day losers | 100 | They lose once each day counts once |
| The relief day held 20 sessions | 102 | Left out: that is a 4-week swing, not a short trade |
| Trend variants other than the pick, e.g. a 55-session high with a 5 ATR exit | 104 | 2020-26 +4.7% a year with a 37.3% fall |
| The storm exit in the trend book | 104 | It lowered the fall in 2013-19, but not in 2020-26 |
| The market model steering how much money the trend book uses | 105 | Rank link +0.016 with the next 20 sessions; growth halved on the design years. A volatility dial without a model did not help either |
| Other ranker lines (30%, 60%, 70%) on the trend book | 105 | Worse than no filter on the design years: do not tune the line |
| The trend book without the ranker: 41 entries, exits, stops, sizes and market filters | 106 | None beat round 104's rule in all four design periods (2004-08, 2009-12, 2013-16, 2017-19) |
| A ranker trained on the long history (since 2002) | 106 | Rank link 0.123 against 0.113 in 2013-19, nearly all of it from 2013. The live ranker stays |
| Choosing the Leaders' settings again every January | 106 | Worse than the fixed rule each time (2013-19 +5.9% / 25.2%; 2023-26 +2.5% / 15.7%). Do not tune it |
| The Leaders with monthly or two-weekly decisions, or a faster score every day | 106 | Worse; the fast one needs 240 trades a year and loses most of its gain at 0.8% costs |
| The Leaders before the trend book with the ranker | 106 | More growth for each point of fall in 2020-26 (1.23 against 0.69), less in 2023-26 (0.55 against 0.71): not first |

**The night of 24 December 2026 (rounds 113-130; every one has a PREREG.md and a RESULTS.md):**

| Tried | Round | What happened |
|---|---|---|
| Waiting money in a wide trend book, in the five strongest sectors, or in the S&P 500 only in calm weather | 113 | All worse than plain US bills in 2020-26 (falls of 13%, 55% and 49%) |
| A stock score taught by 24 other countries | 113 | Rank link on Saudi stocks 0.015 against 0.118 |
| **The discount rebound** (a learned score on US closed-end funds) | 114 | Six of seven lines held (2020-26 +11.0% / 14.8%); beside Rebound 100 the pot fell 23.2% instead of at most 16.9%. Not started |
| Crash protection; a learned storm-over score; a learned score for sudden big moves | 116 | All three stopped on the years up to 2019 |
| The twins (preferred shares and small bonds of one company), learned score | 117 | Rank link 0.21, but a fall of 22.7% in 2020-26 (limit 20%), and it falls together with the discount book |
| A brake for the income books | 118 | Past years pick a weak brake with bigger places; it fell 19.2% in 2020-26 |
| Neural nets, a straight line and blends in the stock score | 119 | Not better on Saudi stocks. After rounds 106, 112, 119 and 121: only new kinds of data could help this score |
| Three pots in one account (Saudi, Rebound 100, discount) with a promised worst fall | 120 | Asked 15%, got 20.0%. With the first two pots the promise held at every limit |
| A stock score and a Leaders book for Kuwait, Qatar and Dubai | 121 | The order was right in unseen years, the book no better than random books |
| The Saudi score also taught by Gulf shares | 121 | A better order in every window (link 0.133 against 0.128 in 2020-26), but two of three lines failed: the best third beat the worst by no more than before, and it was worse for fallen stocks. A lead, not a result: the Leaders with it made +10.9% / 12.6% in 2020-26 against +10.1% / 14.9% with the live recipe |
| Strategy A in Kuwait, Qatar and Dubai | 122 | Better than random shares in all four windows, but a small loss in 2006-12: stopped, 2020-26 not opened |
| The January rebound in preferred shares; in Australia, Britain and Canada; in single US shares (plain and learned) | 123, 126, 130 | Too few winters; too uneven; Canada failed its exam (4 of 7 up); single shares are a lottery since 2004 |
| The fear gauge: buy all income funds when they are unusually cheap | 127 | Fell 40.4% in 2008: it says how frightened savers are, not when they stop |
| Payouts decided by the board; a learned payout score; yearly payouts with a loose definition | 128 | -0.03% a trade; no gain; 3 of 11 dates were not public in time |
| **A US stock score from prices**: 48 facts, 1.79 million share-evenings from 1971 on, lines, trees, neural nets, votes that follow what paid lately (21 versions) | 131 | Favourites +1.34 points in 1994-2003, +0.24 in 2004-12, -0.04 in 2013-19. The whole of 1994-2019 had t 4.4 and would have fooled us. 2020-26 not opened |
| **A US stock score from company accounts**: 6.8 million official figures, 16 facts | 132 | +0.75 points in 2011-15, -0.09 in 2016-19. 2020-26 not opened |
| **Was there a company report behind the move?** (moves without one come back, moves with one go on) | 133 | True in 2005-19 (t 3.7); in 2020-26 gone: 0 of 6 lines |
| **A machine that looks for the bounce**: trees taught by 4.2 million cases from 42 countries | 134 | The plain rule did better (+0.26 against +0.17 points in two weeks), and the best picks are worth less than the 0.40 a trade costs |
| **A mark for every US share** (the plain rule as a number; also joined with the reports) | 135 | 5 of 7 and 4 of 7 lines. Above 0 everywhere, but t 2.1 where 2.5 was asked, and strength alone did as well since 2020 |
| Choosing among the rebound rule's own buys with that mark | 135 | Helped on the 1,000 most traded, not on the 200. Stopped before 2020-26 |
| **Selling puts and calls on the shares with the best price against my forecast** (real end-of-day prices, 2,611 puts and 1,833 calls) | 137 | All five lines for puts failed: 2020-26 +0.2% a year / 15.5%, since 2023 +1.6% / 6.0%; the same shares owned +5.4% / 23.5%. Calls lost a little in every version |
| Finding options that cost too much with the forecast of the size of moves | 137 | Buyers do pay for more movement than comes (32.8 against 30.0% a year in 2020-26, t 5.7), but the forecast does not find the overpriced ones (t 1.4; 2 was asked) |
| **Selling fear through a fund** (SVXY, 20% of the account, only while the VIX is above its middle and easing) | 138 | +1.8% a year above bills in 2020-26 (t 1.0), worst fall 9.5; the S&P 500 of the same fall +3.4. Since 2023 +1.2 against +5.0 |
| **Owning less of the market when the forecast says wild** | 138 | Smaller fall in 20 of 23 countries, less growth in 22 of 23 than simply always owning a little less: after a storm it comes back too late |
| **Puts on the whole market, only while fear is dear and easing** (the nearest miss) | 139 | 2020-26 +2.6% a year above bills / 4.4, better than the S&P 500 of the same fall (+1.7); 2006-12 +3.7; but 2013-19 -0.1, and since 2023 +1.7 against +3.8. 1 of 5 lines |
| Options instead of the share when the rebound rule buys (put sold, put spread, call bought) | 140 | A trade: put +0.43%, call +0.50%, share +1.82%. The share was better in every group of years: a few big bounces make the money, and an option gives them away |
| The forecast as the size of each rebound place | 141 | Better in 3 of 6 groups of US years and in 0 of 3 abroad; 5 and 2 were asked. 2020-26 not opened |
| **Cheap options against dear ones** (straddles, no direction) | 142 | Before costs +3.6 for each 100 of expected move (t 1.4); after them -8.9 (t -2.6), since 2023 -9.4 (t -3.7). The gap between bid and ask is 6% to 12% of the price |
| The whole market's moves sold against single shares' moves bought | 142 | +1.9 (t 0.5), since 2023 +5.3 (t 1.2); one evening late it lost. Can be luck |
| **Reading option prices to choose shares** (five published signs) | 143 | The favourites did -0.01 points against the average share in two weeks (t -0.2), since 2023 -0.10 (t -1.5). 1 of 6 lines |

**Walk-forward, VWAP and the books (rounds 151-154, 31 December 2026):**

| Tried | Round | What happened |
|---|---|---|
| **Trading around the VWAP**: 576 rules (8 lines, standard deviation or ATR bands, 5 behaviours), each January the best of the last five years | 151 | Best rule 2020-26 +0.61 points a trade over the average share (t 1.2); it had promised +2.3 and paid -1.3 on average over 18 Januaries. Buying under the VWAP lost in every year 2020-26. Plain averages did as well as volume in 6 of 7 years. The breakouts of 2021-23 are the trend effect of 104-106 |
| **VWAP lines inside Strategy A**: eleven ways to choose, delay or end its trades | 154 | None passed 2004-19; 2020-26 not opened for it. Points a trade, Saudi price only / 40 other countries: waiting for the first close above the 5-session VWAP -2.50 / -1.65, a stop -1.46 / -1.70, selling at the 60-session VWAP -4.90 / -0.34, letting winners run -3.85 / +1.86 (less than simply holding 80 sessions). Volume added nothing |
| **Choosing Strategy A's settings again every January** (1,536 versions) | 151 | +0.8% a year in 2016-26 against +2.4% for today's setting and +2.0% for the middle version. Too few trades to learn from. Nobody should tune it |
| **A share's own dip record as a reason to buy** | 152 | The record is real (best third minus worst third +0.52 points, t 2.2; 28 of 41 countries) but even the best third stayed 0.33 points behind the average share after costs, and it chose worse than "most volatile first" among Strategy A's signals |
| **The five tricks of the "market maker"** (shake-outs, false breakouts up, falls won back, jumps kept, holding up on bad days) as habits of a share | 152 | None stays with a share: last year's tricks say nothing about next year's |
| **An official market maker as good news for the price** | 152 | Day's range smaller, gap a little smaller, price unchanged (within luck). He makes a share cheaper to trade, he does not lift or defend it |
| **Ten rules from famous books** (nr7, oops, stopping volume, no supply, stage 2, bases, flags, five-year losers, the calmest fifth, dual momentum) | 153 | None passed on 2004-19; 2020-26 not opened. Dual momentum paid abroad (+0.31 points a month, 32 of 39 countries), not here |
| **The ladder of 1901** (a robot "grid": one more lot after every fall of 1%) | 153 | 86 of 100 won, the others took back 82 of every 100 won; the whole did worse than holding |

**The research team of 26 December 2026 (rounds 145-150; the reports and the boss's verdict stand in `research/team26/`; round 144 passed, see section 4):**

| Tried | Round | What happened |
|---|---|---|
| **One number for the bad month** of a whole list of sold promises | 145 | Learned up to 2007 and lived through 2008-09: the loss for 5 of 100 evenings came on 11.4 (the 20 safest shares) and 11.1 (ten drawn puts). Stopped; 2020-26 not opened for it. The page has crash buttons (a sum, not a forecast) |
| **How far a Saudi share moves, as chances** | 146 | Sorts calm from wild, but since 2023 floors that said 84.3 of 100 came to 81.7 (2 points were allowed), and t 2.1 where 2.5 was asked. The page gives no chances for Saudi shares |
| **"Money is back"**: ten Saudi shares after an evening when the market rose on far more money than usual, held five sessions | 147 | +2.13% a trade in 2013-19, +0.01% in 2020-26, +0.73% since 2023; growth -0.1% a year. Ten shares drawn by chance did better |
| **"Hot, wait one session"**: a share that jumped on heavy trading is cheaper a day later | 148 | True for nineteen years (0.38 to 0.47 points), 0.23 in 2020-26, 0.00 since 2023 |
| **The free-share crowd**: buy five sessions before the meeting, sell on its morning | 149 | +1.74% a trade in 2013-19, +0.23% in 2020-26, -0.52% since 2023. What stayed: in the week after the shares are cut, 71 of 100 fell |
| Stopped by the boss without an exam: a gauge for stormy evenings; the night before results; a bought option instead of the share; buying a promise back when its line breaks; selling "the wobble, not the crash"; the Saudi share that falls to its limit alone; new listings from day four; "money is back" with more signs | - | Reasons card by card in `research/team26/boss.md` and on the page (Proof > Ideas > Six analysts, one boss) |
| **Before the index funds must buy**: a share that joins an MSCI or FTSE index, bought five sessions before the day the funds must buy, sold to them at that close | 150 | The push is real: +2.40 points over the average share (t 3.0), since 2023 +2.52 (t 2.3). But the market itself fell around 18 of the 31 index days: +1.05% after costs with t 1.2 (2.5 was asked), and one day made 33% of it. A share is better not bought right after it joined: 62 of 100 fell in the next five sessions |
| **Buying what the index funds had just dumped**, held five sessions | 150 | -0.98% a trade in 2020-26, -0.65% since 2023; worst fall 21.5 |
| Waiting for data: gold, silver, oil and bond options (no real quotes here); the jump on results day (needs new years) | - | see `research/team26/README.md` |

**Running mistakes not to repeat:**
- **Yahoo can drop a stock's past.** A refresh overwrote PSNL's history on 2026-12-03, and there was no other copy. `fetch_us.py`
  now refuses to shrink a stored history.
- **Yahoo can leave the last bar's close empty for hours.** On 2026-12-23 the 22 Dec New York bar had a volume but no close.
  Never fill it in; the export marks the picture as old.
- **The terminal page must only read.** Its first version tried to write read-only data, and the chart did not load.
- **`strategies.py` deletes every `strat_*.json`, the short book's too.** When running by hand, run `strategies_short.py` after
  it (`run.sh` does this).
- **Keep heavy work away from the live tasks' times** (15:48, 16:41 and 06:42 Riyadh). On 2026-11-11 a heavy research run hit
  the usage limit, the live 16:41 task stopped, and the live terminal stayed at the previous close that evening.
- **When the chart count shrinks, delete the extra chart part only after `fable/latest` is written.** The terminal must never
  point at a part that is gone.
- **The `ArtifactData` tool no longer exists** (gone 2026-12-23). Use the claude-artifacts database tools (section 4).
- **Retraining the ranker moves a rule's yearly number by up to 0.7 points** (163 of round 105's 598 trades changed after a full
  retrain; the result did not). A difference smaller than that between two rules means nothing.
- **Do not scale a full-size book to guess a mix.** Round 105 did: +11.5% / 17.8% for Strategy A + trend with ranker at 75% in
  2020-26. In one real account it is +12.5% / 18.1%, because the full-size book runs out of cash and skips signals. Use
  `research/r106/mix106.py`.
- **A rule that decides once a week carries luck from its weekday.** Always report all five weekdays and their average.
- **Rebound (rounds 107-108, before round 109 passed).** The same dip rule on about 700 US shares and in 39 countries makes money on average (32 of 39
  countries) but falls too deep: 27% in the US, 33% abroad. On the 100 most traded US shares with 20 calm places it fell 26% in October 1987. On Saudi
  shares it lost 2.5% a year. A small world pot next to the Saudi and the US pot made the plan worse (r110). Stops of any kind made it worse; shorting and index hedges did not help (r107, r108: `tails107`, `short108`, `hedge108`).
- **A backtest's worst fall depends on the list of companies far more than its growth does.** With a third of the companies removed at random, growth
  stayed close, but October 1987 at twice the size cost 27% to 39% instead of 28%. Use the deep end when you tell the user what to be ready for.
- **A stock map fools the eye.** Cut any past into 42 patches and about 10 will agree in three periods by pure luck; 22 did (round 112). Count what luck gives before painting anything:
  the US on normal days had 3 of 7, no better than luck, so the page paints nothing there.
- **When a stock does not trade on a day, carry its last close, not its last opening price.** Round 112's code did the second; it changed no answer (`r112/halts112.out`), but it was wrong.
- **A list of companies written from memory has holes.** Mine missed 14 of the 100 most traded US shares of 2026 (round 111 repaired it; growth since 2004
  went from +6.3% to +5.8% a year). Compare a list with a public one before testing on it.
- **Yahoo's "dividends included" prices are wrong for the Gulf.** Kuwait holds each payout 1000 times too small, Dubai puts some one row away from their date, Widam's (Qatar) are 3.6 times
  too large. Always build prices from the plain closes and the payout list, each payout exactly once: `research/r121/payouts121.py` (`once`). My first repair counted 22 Dubai payouts twice.
- **Count every good result again from the raw file by another road** (`r129/rawcheck129.py`). That is how the double payouts were found.
- **A payout date in a list is not a date somebody knew.** Look up when it was announced before calling a payout rule tradable (r128: 3 of 11 were announced after the purchase).
- **Yahoo rewrites old price levels after later splits.** Never use "price above 3 dollars" or the price level as a fact about the past.
- **Dubai has four sessions a week in Yahoo since 2022** (Fridays are missing): never decide on "the fifth session of the week".
- **Know which list you are testing.** The map's "US 200" are the shares with the busiest options, not the most traded: only 50 of them are among the 100 most traded. Rounds 134 and 135 A used the most traded; part C checked the rule again on the right kind of list.
- **Fifteen good years are not a proof.** Round 133 held all its lines on 2005-19 with t 3.7 and was worth nothing after 2019. No mark goes on a page before years nobody has looked at.
- **Compare with the average share over the same days.** After a crash every share jumps: the favourites' +4.3% in bad weather since 2023 is less than the +4.7% of the average share.
- **A right forecast is not yet money.** The forecast of the size of moves is good (92 of 100 floors promised, 91 held), but the price of an option holds it already. A dear option is a warning, not a gift: on 21 February 2020 buyers paid 4.6 times my fair price, and they were right.
- **Judge a seller of insurance by the worst month, not by the wins.** 92 of 100 sold puts earned a little; one evening in February 2020 took what six years brought.
- **Check that an option quote belongs to the close of its day.** A call minus a put at the same strike gives the share price. In DoltHub's table 84 evenings of late 2025 and 2026 were taken during the day (`daytime()` in `r137/partb137.py`).
- **Always put a piece of the S&P 500 with the same worst fall beside a new strategy.** Most of what looked like skill in rounds 138, 139 and 142 was simply owning some of the market.
- **Count the tries.** Nine ways were tried on the same idea. The best of nine looks good even when none has any skill, so the nearest miss (round 139) is not a find.
- **The gap between bid and ask decides.** It takes 6% to 12% of an option's price; the forecast's best sorting brought 3.6 for each 100 of expected move (round 142).
- **Saudi money jumps by itself** after long holidays and on the days on which index funds trade (up to 11 times the usual money). A sign built on traded money must leave these evenings out.
- **Habits of a crowd fade.** Hot shares (r148) and free shares (r149) paid for years and stopped around 2022. Old practice years say little about them; ask for the years since 2023 every time.
- **Beating the average share is not yet money.** The shares that join an index beat the average share by 2.4 points in a week (r150), but a buyer also carries the market, and that fell around 18 of 31 index days. Nothing here can be sold short, so ask for both: money after costs, and the average share.
- **The Saudi price file has holes.** Prices for fewer than 60 of 100 shares on 27 February 2020, 30 November and 1 December 2022, 17 September 2023, 30 May 2024 and 28 January 2025; partly missing on 4 March 2020, 2 December 2021, 21 August 2022, 29 March and 8 June 2023, 29 January and 23 April 2025; whole sessions missing, for example 6, 7, 9, 12, 13 and 19 March 2023, 2 June 2024 and 20 March 2025.
  Yahoo's monthly record repeats the day before on such days, so it cannot fill them. A rule about one named day must say before its exam what it does with a hole.
- **The older loader smooths wild openings.** `r72/wpanel.py` (the US export, the US rules of rounds 84 and 98) and `r107/clean107.py` (foreign files) take an opening price more than 25% away from the close for a mistake and write the close there. True jumps are caught too: 689 of 1,122,710 US bars, 14 of the 75,240 on the page.
  Checked on 27 December 2026 with the true openings: none of the 221 trades of the US favourites on the page touches such a day; the average trade of the four older US rules changes by -0.05 to +0.10 points, no verdict changes. Rebound 100's US loader (`r107/data107.py`) and rounds 131-144 keep jumps up to 60%, so they are not touched.
- **Yahoo's Saudi volumes have holes.** On 31 evenings of March to May 2023 they are about 1/150 of the usual, for every share (prices are right). `research/r151` filled them (`holes151.py`) and ran both volume tests again: no verdict changed. Anything that divides by money traded should use the middle day, not the mean. On four more days (17 July and 25 September 2025, 4 May and 16 August 2026) there is no volume at all.
- **The best of many rules keeps little of its promise.** Best of 576: promised +2.3, paid -1.3. Quote the middle of a family of rules as what to expect, never the best: for Strategy A about +1.2% a year on the whole account, not the +2.4% of 2016-26.
- **A list of events needs a proof that it is complete.** For round 150 a review counts only when the number of new names in the list equals a number stated by a second source: 28 of 28 MSCI reviews, 16 of 28 FTSE reviews. The proof was made before any price was opened.
- **Practice results that come from the shares of a file made today are too good.** The old Saudi files hold only companies that stayed listed.
- **Bad outcomes come together.** Ten floors that hold 90 of 100 times each are not ten bets. Never show one success rate without the one for a hard fall of the market.
- **One wrong price can make a year:** DHY +903% in a day (ten shares put together). Every new price file needs a jump check before the numbers are read.

---

## 4. الوضع الحالي بالضبط والخطوة التالية | Exactly where things stand, and the next step

### The live system (the user's own; read only for us)
- **Live terminal:** https://claude.ai/artifact/HQMRJpu3hpLyj7ahSxSQDn (slug `84d4e8b3-12ab-45a9-a9b3-ef5972011099`).
  - Its document `ml/latest` was at version 109 for the 23 Dec close.
  - Read it only, at view level. Never write to it.
- **Live plan:** Strategy A. At the Wed 23 Dec close it holds:
  - **4001**: bought 2026-11-25 at 3.56, 5% of the account (from the Bader period), 19 sessions left.
  - **6010**: signal 2026-12-17, bought 2026-12-20 at 11.44, 2.5%, 36 sessions left.
  - 3 of its 10 slots are used (a 5% position takes two). No buy and no sale for Thu 24 Dec.
- **Live tasks:** the data update at 15:48, the list at 16:41 and the morning list at 06:42 Riyadh. They run in the live
  session, on branch `claude/nice-gates-8aa4yb`.

### The Fable product (this branch)
- **Code and records:**
  - `fable/README.md` lists every file.
  - Rounds `research/r71` to `r154` each have a PREREG.md and a RESULTS.md (r115 holds only calculations; r145 stopped in practice and has only a RESULTS.md).
  - The open decisions are in `research/PENDING.md` (items 22-35 are the newest).
  - The report is `fable/REPORT.md`; the newest results are `research/r106/RESULTS.md` (the Leaders), `research/r109/RESULTS.md` (Rebound 100, its exam) and
    `research/r111/RESULTS.md` (Rebound 100 on the complete list: the numbers to quote), and `research/r112/RESULTS.md` (weighing a stock: nothing beat the
    stock model alone; what the map's colours rest on). The night of 24 December: `research/r123/RESULTS.md` (the January rebound), `r124` (the whole account part by
    part), `r114` (the discount rebound), `r129` (the yearly payout climb). The US side of the map: `research/r135/RESULTS.md` (what may be shown and why), `r131` to `r134` (what failed). US options: `research/r136/RESULTS.md` (the forecast), `research/r137/RESULTS.md` (why selling does not pay), `r138` to `r143` (the other eight ways; `r139` is the nearest miss), `r144` (**the joined forecast, passed**), `r145` to `r150` (the team's ideas), `research/team26/` (the team's reports and the boss's verdict).
- **Fable terminal:** https://claude.ai/artifact/ToMGcTrUag47xRoF1jEZv7 (slug `d9064f55-4724-483e-98d4-ee4f318271b0`), private.
  - Its page is version `1798717574-f811` (31 Dec 2026: the VWAP picture, Habits, Walk-forward with the eleven changes of the rule, 100 books), built from `fable/terminal/src/` by `python3 build.py` (never edit
    `fable/terminal/reversal-edge-fable.html` by hand). Update it with the claude-artifacts publish tools and that version as the base.
  - Screens: **Today**, **Stocks** (Saudi and US 200: Map | Blocks | List | Companies; Saudi short: Tomorrow | Trades | Proof | Ideas, link `#stocks-short`; Habits: one Saudi share at a time, link `#stocks-habits`; US options: Find (Picture, List) | My risk | Proof (before and after, "Does selling pay?", "What earns?") | How, link `#stocks-options`), **Chart**, **Strategies** (Saudi | Saudi short | US 200, a page for each
    rule, the mixer), **Proof** (Tests | Walk-forward | 100 books | Ideas | Storms | Leaders | Choices | Record), and four pages opened from Strategies: **Build your account** (`#account`), **The January rebound** (`#january`),
    **Rebound 100** (`#rebound`), **The discount rebound** (`#discount`). The page before the rebuild is in git at commit `5e0b868`.
- **Its database:** Saudi to the Thu 24 Dec close; US 200 to the Wed 23 Dec New York close (written only by the 16:55 task). The documents outside that task:
  - `lab/rebound` (version 5): the picture book of Rebound 100 (55 years, 99 mixes, crash numbers, the last 60 trades), made by `fable/reboundbook.py`.
    It changes only when the research changes.
  - `lab/rebpaper` (version 4, the 24 Dec close: buy nothing, sell nothing at the Mon 28 Dec open): its paper list for the next New York open. The morning update renews it.
  - `plan/now` (version 2, the live list of 24 Dec): the user's real positions, copied from the live list (read only). The morning update renews it.
  - `lab/st_rebound` (version 3; the task ran by itself for the first time on 25 Dec, 07:20 Riyadh, without a problem): when the morning update ran and what went wrong. `lab/st_refresh` is the same for the 16:55 task; it exists only once that task
    has its new text.
  - `lab/accounts` (version 1): four yearly accounts and eight plain checks for 270 Saudi companies, for the map's "The company behind it". Made by
    `research/r112/fetch112.py`, `accounts112.py` and `accounts_doc.py`. Nothing renews it; make it again when the 2026 accounts are out (about April 2027).
  - `lab/leaders` (version 2): the Leaders' paper book, the mixer's numbers and the words of the exam screen.
  - `lab/january` (version 3, final for this winter): 21 winters, the exam, and the list of 40 funds for Mon 28 Dec. Made by `fable/january.py fetch | list` (proof numbers: `january_proof.json`, from
    `research/r123/doc123.py`). Its field `paper` is empty: nothing is started (`START = None` in `january.py`).
  - `lab/discount` (version 1): the discount rebound's exam and trades (`fable/discount.py`, `FIRST = None`: not started). `lab/whole` (version 1): 176 accounts for "Build your account"
    (`research/r124/account124.py`). `lab/ideas` (version 8): the 59 ideas since 24 December, the team's 19 cards and the payout climb (`fable/ideas.py`; it refuses to write a number that does not stand in its round's results).
  - `lab/usiv` (version 1, evening of 24 Dec 2026): what option prices expect for 115 of the 198 US shares, for the joined forecast. Made by `research/r144/page144.py iv` from DoltHub. **Nothing renews it yet:** after five sessions (about 5 January 2027) the page goes back to formula A by itself
    and says so. The cure is decision f below.
  - `lab/vol` (volumes to 30 December 2026): shares traded of 143 Saudi shares, 380 sessions, and the footprints of the last evening. `lab/habits`: eleven habits, the own dip record and the official market maker of each. `lab/walk`: the walk-forward test and the eleven changes of round 154 (`r151/page151.py`, then `r154/page154.py`). `lab/books`: 100 books. **Nothing renews `lab/vol`** (decision f); `lab/habits`
    may be made again once a year; the other two change only with the research.
  - Always re-read the versions from a listing before writing. `prefs/*` are the user's own bookmarks: leave them.
- **The 24 Dec close** (read from `fable/latest`): deep storm, market momentum -2.59, the 63rd session. **The market model turned negative** (-0.016), so the plan
  waits even if a stock reaches its buy price. No signal. Nearest to the line: 1030 (stretch -2.20).
- **The 23 Dec close:**
  - Weather: deep storm (market momentum -2.75), the 62nd session after it began on 27 September; the last calm close was 10 September.
    The market model is positive, and the market is 24.6% below its high.
  - No buy or sale in any book.
  - Paper holdings:
    - Fable swing: 4001.
    - Ladder: 4001, 6004, 4031.
    - The Fable view's copy of the live plan: 4001, 6004, 4031. It still runs the Bader settings (decision 4 below).
    - US 200 swing: NVDA, VALE, UNH, IREN, BIDU, ASST, USAR, IBRX.
    - The trend books and the Leaders hold nothing (storm).
- **The checks at the 23 Dec close** (the first session's daily run): US round 84 reproduces; the trend book differs from round 104 in 28 of
  704 trades (all June 2019, one extra storm day); trend + ranker differs from round 105 in 11 of 598; the live list check says DIFFERENT
  (live 4001, 6010; Fable view 4001, 4031, 6004).

### The US side of the map (rounds 131-135, 25 December 2026; paper only)
- **What it shows:** the frozen rebound rule of rounds 107-111 on the 198 shares of the US list. Calm weather: the strongest fifth of six months after a 3-day fall of 1.5 usual moves; other weather: a stretch of -2.22 or lower.
  A share inside is a "favourite". Also: the close that would make a share one, the running ones with the close that sells them, any evening of the last year with what came next, a report card of every favourite of the last year, and the five dropped scores.
- **The proof** (stand-in list: each evening 200 of the 1,000 most traded, by money traded x square root of the daily swing; after 0.4% costs; the average share is before costs):
  | | buys a year | won | favourite | average share, same days |
  |---|---|---|---|---|
  | 2005-12 | 310 | 66% | +2.17% | +1.54% |
  | 2013-19 | 261 | 68% | +1.43% | +1.01% |
  | 2020-26 | 324 | 65% | +1.73% | +1.06% |
  | 2023-26 | 243 | 68% | +2.26% | +1.75% |
- **Weak spots, said on the page:** in bad weather since 2023 picking did not help (+4.3% against +4.7%); with 0.8% costs little is left of the edge (+1.40% against +1.23%); 1 in 3 loses; dead companies are missing.
- **"Close to one"** means at most two of the share's normal days away (`UR.near`; a word on the page, not part of the rule). In the last year 168 of 1,510 such shares were a favourite one evening later in calm weather, 48 of 294 in bad weather; about 8 of 10 new favourites came from there.
  Blue dots are the running favourites of this rule; the shares of the older US paper book stand on the chart page and in the card.
- **It is worked out in the page itself** from `uschart` (380 sessions): `47-usfacts.js` (the engine), `48-usmap.js` (the screen), `46-usnumbers.js` (written by `research/r135/page135.py`, never by hand). `python3 fable/terminal/src/test_usmap.py [store]`
  compares every number with the same rule in Python. No document and no scheduled task was added. **Seal: 25 December 2026** (`UR.seal`): evenings from then on were never seen; the rule's numbers may not change after it without moving the seal.
- **Time:** the favourites of an evening appear with the 16:55 refresh, about half an hour before New York opens (17:30 Riyadh). **From 14 March 2027 New York opens at 16:30 Riyadh, before that refresh.** The cure is decision e below.
- **`data.sec.gov`** (company accounts and report dates) answers a plain client; `www.sec.gov` refuses it with 403, so purchases by bosses were never tested. Do not go around it.

### The Saudi short class (rounds 100-103 and 146-150, 27 December 2026; paper only)
- **What it shows** (`#stocks-short`): "Do nothing with real money" as long as no rule has passed; what the relief rule does on paper (its three shares, evening by evening against past trades); what close tomorrow would wake it; every trade since 2004; the proof by years; the tested ideas, each with
  practice against exam years, the week after free shares, and what shares do around the day they join an index. One visual code: dashed = on paper, green = proven, struck through = stopped.
- **The one rule on trial:** Relief day, 10 sessions (`relief10`, round 102, watched since 17 December 2026; `relief10s` at half size). The average trade after 0.4%: +3.8% in 2013-19, +2.6% in 2020-26, +1.3% since 2023, but those years are not evidence, they were used to choose it. Review at 30 closed trades or on 31 December 2027.
  On paper now: 6017, 3008 and 4270, bought at the open of 21 December 2026, sold at the open of 4 January 2027.
- **The code:** `495-ssnumbers.js` (written by `fable/short_page.py`, never by hand; `short_page.py tests` renews only the outcomes of the rounds), `496-ssview.js` (the screen). It reads the documents `fable/s_short_*`, `chart/*` and `fable/latest`, which the 16:55 refresh writes: no new document, no new task.
  Check: `python3 fable/terminal/src/test_short.py <store>` (three separate calculations of the evenings, the picks, the sales).

### The VWAP picture, Habits, Walk-forward and the 100 books (rounds 151-154, 31 December 2026; nothing to trade)
- **What passed:** the footprints of big money (r151 part C, all six lines). Three equal votes, nothing learned: where the month's shares changed hands (20-session VWAP over the plain average: low is good), who is winning since the busiest day (close against the VWAP since that day, in standard deviations: high is good),
  false breaks of the low (few is good). Best fifth +0.51 points over the average share in 20 sessions in 2020-26, worst fifth -0.54; 33 of 41 countries. One trade costs 0.4. So it stands only beside the VWAP picture of a share, with that size in plain words: in no list, no map and no ranker.
- **What is a description only:** the eleven habits of 138 shares (they keep their order for years), the own dip record, the official market makers.
- **On the page:** Chart > VWAP (Saudi shares only; start: 1 month, 3 months, 1 year, January, the low, the busiest day, or a tapped day; band: standard deviation, ATR or none; who holds at what price; money traded), Stocks > Habits, Proof > Walk-forward, Proof > 100 books.
  Code: `51-vwap.js`, `4995-habits.js`, `71-walk.js`, `72-books.js`. The lines on the page are checked against the research code by `terminal/src/test_vwap.py <store>`.
- **To renew the volumes by hand:** `python3 fable/footprints.py fetch <NEW folder with symbols.json>` (after 17:15 Riyadh), then `make <that folder> <store>/chart <out>`, then write `vol.json` as `lab/vol`. Never fetch into the folder of an old study: it would change the numbers of finished rounds.
- **The books:** I know them from training; seven old ones without copyright were opened in the original (public PG-19 library, `storage.googleapis.com/deepmind-gutenberg`; `www.gutenberg.org` is not allowed here). The page says so.
- **All tests of the page in one command:** `sh fable/terminal/tests/run.sh <store>` (15 runs, about 80 seconds).

### The US options class (rounds 136-145, 25 to 27 December 2026; paper only)
- **New on 27 December: the joined forecast (round 144, PASSED its one exam).** Half formula A (round 136), half the swing that buyers of options pay for, after taking out what they usually pay too much; quotes at most five sessions old, always from the evening before. 52,551 cases on 351 evenings:

  | | 2020-26 | since 2023 |
  |---|---|---|
  | smaller penalty for wrong chances than formula A | +0.67% (t 5.2) | +0.70% (t 7.6) |
  | error of the size, 21 sessions | 28.2 -> 26.8% | 23.9 -> 22.5% |
  | the 20 safest floors that broke, of 100 (all shares with option prices 12.2 and 11.9) | 3.6 -> 3.5 | 2.5 -> 2.5 |

  Better in 7 of 7 years, but the safest floors did not get safer. What it does bring: a warning. Where option prices ask half as much again as the formula, 24 of 100 floors broke, not the 10 the formula had said (448 cases). **It finds no money:** half of it is the option's own price.
- **"My risk"** (round 145): put your promises in a list, press a fall of the whole market (5 to 30%), and see what all of them cost together, the broker's minimum, and a drawn bad month. Sums, not forecasts. How far a share follows a crash was checked on US shares 2000-19 (in falls over 10%: said 9.7, came 9.3).
- **Every card has two numbers** ("99 of 100 such floors held", "81 of 100 when the whole market fell hard"), a hundred endings as dots, what stopping earlier costs, and what the gap between buying and selling price takes.
- **More code:** `497-usornumbers.js` (written by `research/r144/page144.py numbers`), `498-usorisk.js` (My risk), `499-usoland.js` (the endings, the money map, the months). Checks: `test_usorisk.py [store]`, `test_usopt.py [store]`, `research/r144/page144.py check <store> <empty folder>`.
- **What it shows:** for a percentage (3 to 30), a last day (the Fridays 1 to 8 weeks ahead) and a sureness (90, 95 or 98 of 100): how many of the 198 US shares hold, all of them in one picture with a line to pull, the best ones, and a card per share
  (the fan to the last day, round prices with their figure and their fair pay, a box for the broker's bid, the result in dollars). Tabs: Find, List, Does it work?, What earns?, How.
- **The forecast (round 136, frozen, seal 25 December 2026):** a straight line in logarithms from the share's own swings of a week, month, quarter, half year and year, the market's swing, money traded and the chance that the next report falls inside; then a table of how often
  shares ended that many expected swings away. It failed four of six lines on 2020-26 by little; one repair, a fresh exam on 1994-2004: it sorts well and beats two simple ways, but promised 2 to 3 of 100 too much for floors. **So the page never prints the promise, only the
  lowest figure that came true in any group of years, with the worst single year beside it, and as "fair pay" the forecast cost times 1.23 (floors) or 1.37 (ceilings), the dearest group of years.**
- **The code:** `49-usopt.js` (the engine, worked out in the page from `uschart`), `491-usonumbers.js` (written by `research/r136/page136.py`, `research/r137/page137.py` and `research/r143/page143.py`, never by hand), `492-usoview.js` (the screen), `493-usomoney.js` ("Does selling pay?"), `494-usoearn.js` ("What earns?"). `python3 fable/terminal/src/test_usopt.py [store]` compares
  every number with the research code and the result files. Its one document is `lab/usopt` (version 1; made by `fable/usopt.py` from the frozen forecast and the report days of `data.sec.gov`). **Nothing renews it yet:** the page adds a year to the last known report by itself, so it stays usable, and says how old the list is. The cure is decision f below.
- **Round 137, does selling pay?** Part A (five big shares, the volatility indices of Cboe): buyers paid for more movement than came (32.8% against 30.0% a year in 2020-26, t 5.7), but the forecast did not find the overpriced ones (t 1.4, needed 2). Selling puts on the S&P 500 every month
  earned less than owning it (2020-26: 9.2% against 14.3% a year; worst fall -30% against -34%).
- **Part B, the exam on real option prices, opened once on 25 December 2026: no.** 180 rounds, one every second week, up to 20 puts 10% below the price for about 30 days, those that paid most against the forecast, sold at the bid of the next evening, held to the end:

  | growth a year / worst fall | 2020-26 | 2023-26 |
  |---|---|---|
  | sold puts | +0.2% / 15.5% | +1.6% / 6.0% |
  | the same shares, owned | +5.4% / 23.5% | +9.6% / 13.7% |
  | the S&P 500, owned | +13.9% / 33.8% | +19.4% / 18.7% |

  All five lines for puts failed, sold calls lost a little. By the plan the class stays a tool, no forward record of a strategy is started, and **there is no second version on 2020-26**. The page says all this under "Does it work?".
- **Rounds 138-143, nine ways in all (the user: "How can make it generate money. Create strategies and find ways").** Growth a year above waiting money / worst fall, and in brackets the piece of the S&P 500 with the same fall:

  | way | 2020-26 | since 2023 | round |
  |---|---|---|---|
  | 1 sold puts on single shares | +0.2 / 15.5 (+5.6) | +1.6 / 6.0 (+5.3) | 137 |
  | 2 the fear fund, held only while fear is dear and easing | +1.8 / 9.5 (+3.4) | +1.2 / 5.7 (+5.0) | 138 |
  | 3 the market, less of it when the forecast says wild | +7.3 / 19.5 (+7.2) | +10.4 / 15.3 (+12.1) | 138 |
  | **4 puts on the whole market, only while fear is dear and easing** | **+2.6 / 4.4 (+1.7)** | +1.7 / 4.4 (+3.8) | 139 |
  | 5 puts instead of shares at the rebound's moments | +1.2 / 3.4 (+1.3) | +1.7 / 3.4 (+3.0) | 140 |
  | 6 cheap options against dear ones | -6.1 / 29.8 (+10.5) | -6.4 / 9.3 (+6.7) | 142 |
  | 7 the whole market's moves against single shares' | +0.8 / 13.3 (+4.9) | +3.1 / 8.2 (+6.3) | 142 |
  | 8 rebound places sized by the forecast | not opened | | 141 |
  | 9 option prices as signs for shares | -0.01 points in two weeks | -0.10 | 143 |
  | *beside them: the rebound rule, owning the shares (r140's account, bought in the evening)* | *+7.8 / 9.9 (+3.5)* | *+8.0 / 7.5 (+6.3)* | 109, 140 |

  None passed its lines, none is followed, not even on paper. The tab "What earns?" shows this, and a tool for the one thing the forecast is good for: how much of a share costs the same when it goes badly.
- **The option prices:** DoltHub `post-no-preference/options` (free, CC BY-SA 4.0: name the source). `research/r137/chain137.py` fetches them; the whole table comes in one stream of about an hour (`https://www.dolthub.com/csv/post-no-preference/options/master/option_chain`, 126 million rows),
  single questions take 25 to 50 seconds each. The host is on the environment's allowed list since 25 December 2026. The prices are not in this repository and were lost with the container: fetch them again if needed. Without a new idea there is no reason to.

### What the night found (rounds 113-130, 24-25 December 2026; paper only, nothing started)
1. **The January rebound (r123, checked on 16 older winters in r125): all lines hold.** American savers sell their losers in December to pay less tax; it pushes closed-end funds below what they own. Buy on the
   evening rule of the fifth-last New York session, at the next open, the 40 income funds (bonds, municipal bonds, preferred shares) that cost less than at New Year and stand furthest below their own usual gap,
   2.5% each; sell at the first open of February. 21 winters +3.68% each after costs (17 above 0), the seven never seen +2.30% (6 of 7), 37 winters with a price-only copy: 3 lost, the worst -3.4%.
   Two orders do nearly the same (PCEF and XMPT, half each). **This winter: buy Mon 28 Dec 2026 at the New York open (17:30 Riyadh), sell Mon 1 Feb 2027.**
2. **The waiting money.** About 96% of Strategy A's money waits. In a safe fund at the central bank's rate the plan makes +3.7% a year in 2020-26 instead of +1.1%, +5.1% instead of +0.9% since 2023. No forecast needed.
3. **The yearly payout climb (r129): all lines hold, small.** Companies that pay once a year, 2% or more: buy seven sessions before the dividend date, sell at the open of that day. Strict count +1.18% a trade in Kuwait,
   Dubai and Qatar, +0.17% in Saudi Arabia since 2020. Most of it stands in one opening price. Needs a Gulf broker and dates looked up by hand; next season February to June 2027.
4. **The discount rebound (r114): the best learned score so far** (rank link 0.21 in unseen years), 6 of 7 lines. Only alone or beside the Saudi plan, not beside Rebound 100.

The whole account, growth a year / worst fall (r124; information only, partly luck):
| | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| Strategy A alone (live) | +2.6 / 5.9 | +1.1 / 3.8 | +0.9 / 3.4 |
| + waiting money in a safe fund | +3.2 / 5.9 | +3.7 / 3.7 | +5.1 / 3.1 |
| + the January rebound with half of the waiting money | +4.3 / 7.3 | +4.7 / 4.7 | +6.8 / 3.1 |
| + Rebound 100 with half of the account | +6.2 / 6.9 | +10.2 / 7.8 | +12.4 / 5.4 |
| + the Leaders in calm weather | +8.8 / 7.9 | +13.5 / 8.6 | +13.4 / 6.1 |

### The daily updates (silent since 2026-12-24: "Update the data daily on artifact only no need to write anything in the chat")
- **The morning update:** "Fable terminal morning update (silent)", `trig_014Vp39wChydD5qAw5uoRxDw`, `CRON_TZ=Asia/Riyadh 20 7 * * 1-6`, enabled, made on
  2026-12-24. A new background session each time; it takes its code from this branch of the public repo, needs no connector, and its whole reply is "Done."
  - It writes `lab/rebpaper`, `plan/now` and `lab/st_rebound`, and reads the live terminal's `ml/latest` at view level.
  - Text `fable/schedule_prompt_morning.txt` (stored word for word), script `fable/morning.py`. Two proof runs on 2026-12-24 worked.
  - **It runs the code of this branch.** Test (`python3 fable/test_daily.py`) before every push that touches `morning.py`, `plan_now.py`, `rebound100.py`, `updatelog.py` or
    `store_from_list.py`, and change the stored text when a file it names is renamed.
- **The afternoon refresh:** "Fable terminal daily refresh", `trig_0185ZmQTugceaDDzcWC8kdoH`, `CRON_TZ=Asia/Riyadh 55 16 * * *`, enabled.
  - It fires into **the older Fable session** (`session_011MmfTempytdeRhvZDjssPo`) and still has its **old text** (`fable/schedule_prompt_old.txt`): it writes a
    short report in that chat, does not refresh the Leaders' paper book, and names a dead folder and a tool that is gone (its session works around both).
  - The new silent text is ready and rehearsed: `fable/schedule_prompt.txt`. It can be put in place only in that older chat, or by the user in the Claude app
    (refused from here on 2026-12-24). The sentence for the user to paste is in `fable/SCHEDULE.md`. Do not make a second 16:55 task, and do not delete this one.
- **How a problem shows:** on the page. "The daily update" at the bottom of Today, and a yellow card above the positions when something needs the user's eye.
- **How a run works with the new tools** (as done on 2026-12-23; `$S` is the scratch folder):
  1. Get the code: a `git archive` of the branch into `$S/code`.
  2. Run `sh $S/work/daily/run.sh`, then `sh fable/run.sh $S/work`, then `sh fable/run_us.sh $S/work`.
  3. Save the terminal's documents.
     - Use `db_list` for fable, chart, us and uschart (follow `nextCursor`), and `db_query` for days.
     - Each call takes `as_file: true` and `limit: 1000`.
     - Then run `python3 fable/store_from_list.py <saved file> $S/store <collection>` once for each saved file.
  4. Run `python3 fable/upload_plan.py $S/work $S/store` with the versions from step 3, for example:
     `fable=27 'fable/s_*=11' fable/s_index=13 fable/s_trend=7 fable/s_trendR=6 'fable/s_short_*=8' fable/fin=6 chart=19
     chart/market=18 us=15 'us/s_*=5' uschart=14 uschart/market=14`
  5. Send each BATCH line, in order, as one `db_write_files` call.
     - Each entry: `path` is collection/doc_id, `file_path` stays as given, and `ifVersion` is the `if_version`.
     - Leave out `ifVersion` for a new document.
     - Send a "delete" entry as a `db_write` delete, after the batch that writes `fable/latest`.
  6. Run `db_get` for `ml/latest` on the live terminal with `asLevel: view` and `as_file: true`.
     Then run `store_from_list.py` into `$S/livedb` (collection `ml`), then `check_live.py`.
  7. Run `daily_note.py` for the reply's table.
- **The reply:** "Fable terminal refreshed." + what was uploaded or skipped + the `daily_note.py` table unchanged + the live list
  check line unchanged + each problem in one sentence. During a run: no commits, no research, no change to the live system or any
  scheduled task.
- **Do not run a second refresh from a new session while the task still fires in the older one.** Both would write the same documents.
  Moving the task (its session, folder and tool text) needs the user's yes.

### Data and the work folder
- **A work folder (`$S/work`, about 1.7 GB) exists only in the scratch folder of the session that built it.** The second session rebuilt
  everything from zero on 2026-12-23 (prices, accounts, all 224 ranker models, the market model).
  - A new session rebuilds it with `sh web/reversal-edge/research/daily/bootstrap.sh <scratch folder>/work` (about 35 minutes; it needs a
    network setting that allows Yahoo's hosts, as this repo's own environment does).
  - Then, in `research/r100`: `RE_WORK=<work> python3 -c "import r100data; r100data.snapshot()"` makes the frozen research panel
    (`<work>/r100_snapshot.pkl`). Reproduce the numbers before changing anything.
- **Yardsticks in the repo:** `research/r104/r104_trades.json` (704 trades), `research/r105/r105_trades.json` (598),
  `research/r106/r106_trades.json` (the Leaders with Strategy A) and `research/r106/r106_equity.csv`.
- **Round 106's scripts, in order:** `prep106.py`, `rank106.py` (library, design years), `r106.py design | d2 | confirm`, `mix106.py`,
  `both106.py`, `years106.py`, `world106.py data | fit | report`, `tables106.py`, `labtext106.py`, then `fable/leadersbook.py`.
- **Rounds 107-109's data** is not in the repo (Yahoo prices; the repo is public). `r107/stocks107.py` holds the list of US shares and downloads them,
  `r107/funds107.py` the funds; the foreign lists are round 72's. Every script reads and writes `<work>/../r107`, and needs `RE_WORK` plus
  `R107_OPEN=1 R108_OPEN=1 R109_OPEN=1` (guards that kept the exam years closed). In order: `r107/exam107.py`, `r108/exam108.py`, `r108/final108.py`,
  `r109/exam109.py`, `r109/replay109.py`, `r109/risk109.py make`, `r109/together109.py`, `r109/third109.py old | new [100 | 67 | sizes]`,
  `r109/crash109.py`, `r109/walkmix109.py`, `r109/idle109.py`, `r109/idlemix109.py`, then `fable/rebound100.py fetch | list` and `fable/reboundbook.py`.
  Round 111 (the complete list): `r111/list111.py`, `r111/fetch111.py pick | fetch`, `r111/check111.py`, `r111/twins111.py`, `r111/world111.py keep`,
  `r111/exam111.py`, `r111/risk111.py`, `r111/sectors111.py`, `r111/replay111.py`, `r111/checkpaper111.py`, `r111/human111.py`
  (missed evenings and buys), `r111/audit111.py` (every trade from the raw files); with `REB=111` in front, round 109's `third109.py`,
  `crash109.py`, `walkmix109.py`, `idle109.py` and `idlemix109.py` run on the complete list and write into `r111/`. `fable/reboundbook.py` uses the complete list.
  The daily paper list needs none of this: `fable/rebound100.py` fetches its own prices.
- **Rounds 113-130's data** is not in the repo either (Yahoo prices of funds, foreign shares and payouts, in `<work>/../r113` ... `r130`). Each round's folder has its own `fetch*.py` where it needs one. Guards again keep
  the exam years closed: `R114_OPEN=1` (rounds 114, 115, 118, 120, 123, 124), `R117_OPEN`, `R121_OPEN` with `R121_FIX=1` for the repaired payouts, `R126_OPEN`, `R128_OPEN` (rounds 128 and 129), and `R130_OPEN`, never to be set:
  round 130 stopped before its exam.
- **Rounds 131-135's data** is not in the repo (about 10 GB in `<work>/../r131` ... `r134`): Yahoo prices of the US list of round 111 and of 41 other countries, and the company accounts and report dates of `data.sec.gov` (`r132/filings132.py`, `r133/filings133.py`;
  a plain client, at most 7 requests a second). `R131_OPEN=1` opens 2020-26 (set only for the exams of rounds 133 and 135; rounds 131, 132 and 134 never opened them). `R131_END=<day>` cuts every file at a day: that is how the no-look-ahead checks
  (`r131/cut131.py`, `r133/cut133.py`, `r135/cut135.py`) are run. Run the open steps one at a time (memory).

### Open decisions (each needs the user's yes; nothing changes without it)
**New (PENDING 30, 2026-12-25), the first one has a date:**
The user answered on 2026-12-25: **"Keep these pending ask me later."** So none of the four starts. Ask again with the next report. If the answer to a comes after Monday 28 December, the paper record of this winter starts late: the list on the page is fixed and dated, but say so.
- **a. Start the January rebound on paper** on Mon 28 December 2026 before the New York open (17:30 Riyadh): the 40 funds and, beside them, the two-order version. With a yes: set `START = 2026` in `fable/january.py`, run
  `fetch` and `list`, write `lab/january`, and add its daily line to the morning update (that changes a scheduled task: part of the yes). After Monday's open this winter can no longer be a clean paper test.
- **b. The discount rebound on paper** (a daily list for US funds), knowing that one line failed.
- **c. The payout climb on paper** in Kuwait, Dubai and Qatar from February 2027 (each date looked up by hand).
- **d. A phone message** from the morning update on days when Strategy A has something to buy or sell.
- **e. (PENDING 31, asked for the first time on 2026-12-25) The US prices with the 07:20 morning update too**, so that the favourites are ready at breakfast and not only at 16:55. It changes a scheduled task. With a yes: run `fable/run_us.sh` inside the morning update, let `upload_plan.py`
  choose the documents (`us`, `uschart`), change the stored text (`fable/schedule_prompt_morning.txt`), rehearse it once without writing. The 16:55 task then finds the same close stored and skips the US part (`upload_plan.py` does that already). Needed before 14 March 2027 in any case.

- **f. (PENDING 32, asked for the first time on 2026-12-25) The report days of the US options page with the 07:20 morning update.** Today the page guesses each next report from last year's. With a yes: a small program (not written yet) asks `data.sec.gov` for the newest report days of the 165 companies that have some, and changes only
  those days in `lab/usopt`; the formula stays frozen. Check first that the morning task's environment may reach `data.sec.gov`. It goes well together with e (the same change of the same task).
  **Since 27 December also the evening option prices** (`lab/usiv`, PENDING 34): without them the better forecast sleeps from about 5 January 2027. The program is ready but **no task calls it**: `fable/usiv.py` asks DoltHub for the evening quotes of the 198 shares (the evening of day t is there at 06:33 UTC of day t+1, so the 07:20 Riyadh
  run takes the evening before) and keeps the frozen level and chance table of `page144.py`. On ten evenings of 2026 it gave the same figures as the research code. With a yes: call it from `morning.py` and add `us/latest` to what the task's prompt reads. Check that the morning task's environment may reach `www.dolthub.com`. e and f are one change of one task.
  **Since 31 December also the traded volumes of the Saudi shares** (`lab/vol`, PENDING 35): `fable/footprints.py fetch` and `make`, about a minute. Without them the VWAP lines and the footprints stop at the last evening that was written, and the page says which one.

**Older:**
0. **Rebound 100** (PENDING 28, 2026-12-24; the user is "not deciding yet"): its daily paper list
   (done on 2026-12-24, the morning update above); whether their broker trades US shares and at what fee;
   and, later, careful / bold / neither for real money. The advice: paper first, until about 50 trades are finished.
1. **A calm-weather engine next to Strategy A** (PENDING 25-27): none, the trend book with the ranker, the Leaders, or half of each; and which
   share of the account (0, 25, 50 or 75%). No calm engine can buy before the storm ends, so there is time.
2. **The 16:55 task's new text** (`fable/schedule_prompt.txt`): the user wants the updates silent, so only the paste in the older chat is left (`fable/SCHEDULE.md`).
   It brings the new branch and tools, the Leaders' paper book and the status document. Same time, same session.
3. **The ledger:** show a past signal that appears late in the replay as a note, not as a holding. This removes the extra 6004
   and 4031 from the Fable view's copy.
4. **The Fable view's copy of the live plan:** switch it from the Bader settings to Strategy A. The work folder's
   `daily/settings.json` is a copy set to plan Z at 5%; it is not the live file.
5. **Freeze past gate readings in the replays,** so the daily refit cannot change past signals.
6. **Older, still open:**
   - a narrow round on A and Bader with 36 positions of 1%, judged on 2020-26 (PENDING 22);
   - spacing buys 3 sessions apart (the advice is to close it with a no);
   - options 1, 7 and 8, saved on 2026-11-07.

### The next step
**For the user:** decision a has a date (Mon 28 December 2026, 17:30 Riyadh). The rest can wait: b, c, d, e and f (before 14 March 2027), then 0, 1, 2 and 3-5, with a plain yes or no.

**For a new session, in this order:**
1. **Read** this file, then `FABLE_PROMPT.md` (the brief), `fable/README.md`, `research/PENDING.md`, `research/r106/RESULTS.md`,
   `research/r109/RESULTS.md`, `research/r111/RESULTS.md`, `research/r112/RESULTS.md`, `research/r123/RESULTS.md`, `research/r124/RESULTS.md`, `research/r129/RESULTS.md`, `research/r135/RESULTS.md`, `research/r136/RESULTS.md`, `research/r137/RESULTS.md`, `research/r138/RESULTS.md` to `research/r154/RESULTS.md`, and `research/team26/boss.md`.
2. **Work on branch `claude/cool-franklin-k81mby`.** The daily task still takes its code from `claude/bold-hamilton-txnvqu` until decision 2.
   New research goes in `research/r155` onward.
3. **Rebuild a work folder and reproduce first:** `planbook.py`'s live numbers, round 104's 704 trades (expect the June 2019 difference),
   and `fable/leadersbook.py check` (following the daily orders must give exactly the tested trades).
4. **Write PREREG.md before any new rule.**
   - The rebound family (dips and deep falls in US shares and 39 countries) has no closed data left: US 1972-2026 and 1997-2026 abroad are all
     opened. Changes to it can be judged only by its paper record (`lab/rebpaper`, `research/r111/paper.json`) from 24 December 2026 on.
     One small box is still closed: US shares 1962-70 on Yahoo (a few dozen companies). Keep it for the day someone wants to change the rule.
   - Weighing a stock (round 112): 2020-26 is opened for all 17 ideas and for the stock model with nine more facts, and both attempts are used. Do not mix the
     same facts again on the same years. The judge is the report card on the map: recipe sealed on 24 December 2026 (`SEAL` in `42-ground.js`), first mark at the
     end of February 2027. Never change the painted numbers (`41-weights.js`) or the sizes after that date without moving the seal.
   - After the night of 24 December also opened: closed-end funds 2020-26 (114, 118, 123) and the income funds' winters since 1989 (125), Canadian funds 2019-26 (126), preferred shares and small bonds 2020-26 (117),
     the Gulf score and book 2020-26 (121), yearly payouts in Saudi Arabia, the Gulf and 20 other countries to December 2026 (128, 129), wide trend and sector books (113).
     **Still closed for their own question (2020-26):** crash protection, the storm-over score and the big-move score (116), other learners (119), Strategy A in the Gulf (122), Australia and Britain after the tax
     year (126), the fear gauge (127), the January rebound in single US shares (130), the US scores from prices (131) and from accounts (132), the bounce machine alone (134).
   - Rounds 133 and 135 opened 2020-26 for US shares ranked 1 to 2,000: company reports, the rebound rule as a mark, strength, dips. Nothing of that kind can be judged on those years again. The judge of the favourites is the page's report card from 25 December 2026 on.
   - Rounds 136 and 137 opened 2020-26 (and 1994-2004) for the size of US moves, and 2020-26 for selling puts and calls at real prices (2019 was the test year of the program). No third forecast and no second way of selling on those years. The judge of the forecast is the page's own record of floors and ceilings since 25 December 2026.
   - Rounds 138 to 143 opened 2020-26 for the fear fund and the steered market (138), puts on the whole market with the light (139, also 2006-19), options at the rebound's moments (140, for information after a failed gate), straddles cheap against dear and market against shares (142), and five signs from option prices (143).
     No second version of any of these on those years. **Still closed:** the forecast as the size of the rebound places (141) for 2020-26.
   - Rounds 144 to 150 opened 2020-26 for: the joined forecast (144, the third and last forecast on those years; its judge is the page's own record since 25 December 2026), the size of Saudi moves (146), "money is back" (147), hot shares (148), free-share meetings (149), index days (150). No second version of any of these on those years.
     **Still closed:** one number for the bad month of a whole list (145; the idea is dead).
   - Rounds 151 and 152 opened 2020-26 for: every VWAP rule and its yearly re-choice, the yearly re-choice of Strategy A, the footprints, the habits, the own dip record, the days around an official market maker. No second version of any of these on those years. **Still closed:** the eleven book rules of round 153 and the eleven helpers of round 154 (they failed before).
   - 2020-26 has been opened for the trend family (104-105), the stock-model leaders (27, 45, 106), the short and relief-day family (100-103),
     and the swing's exit. New versions of those can be judged only on 2004-19 and on the forward record: the `days/` documents and the paper books.
5. **Leads in the records** (notes, not orders):
   - the Saudi stock score needs new *kinds* of facts (who owns, who sells, what is announced), not another learner: four rounds in a row could not improve it with prices and yearly accounts;
   - a payout is worth most in the last night before its date (r129, `path129.out`, seen after the exam): a one-night version was not tested;
   - interest on idle money: in 2020-26 all the money at the T-bill rate with no trades made +2.8% a year, Strategy A alone +1.1%, and Strategy A
     with its waiting money at that rate +3.8%, with no bigger fall (2023-26: +4.4%, +0.9%, +5.1%);
   - half trend book, half Leaders (round 106, seen only after the exam): follow it on paper;
   - rotate into a deeper stock when the book is full (round 79's one lead);
   - A and Bader with 36 positions of 1% (decision 6).

---

## 5. ما يجب أن يبقى حرفيًا | Keep exactly as written

### The user's rules (verbatim)
- "The one thing you may not bend is the honesty of the evidence. I would rather hear "nothing beat the current rule" than see a beautiful backtest that fails with real money."
- "I decide what goes live. Nothing I trade changes without my yes."
- "Talk to me in short, plain sentences, with tables and before/after numbers by period. End with clear yes/no decisions."
- "Write PREREG.md before running anything you will judge."
- "DESIGN 2013–19, CONFIRM 2020–26, plus a check on 2023–26."
- "Report every variant, failures included."
- "Stress tests: 0.8% costs, a day late, neighbouring settings, idle money earning nothing."
- "A yearly walk-forward re-choice as the honesty check, and a second market where possible."
- "Signals at the close, trades at the next open, 0.4% round-trip costs."
- "No look-ahead; prove it with truncation tests."
- "Replayable: following your daily output day by day must reproduce your tested trades, as planbook.py does."
- "Never invent prices, picks or results. If data is missing, say so."
- "Don't touch the live system without my yes. That means: daily/settings.json; the live terminal and its ml/latest; the three scheduled tasks (lists at 06:42 and 16:41 Riyadh, data update at 15:48)."
- "Build alongside it: research rounds as research/r71 onward; your product under web/reversal-edge/fable/; your terminal as a new artifact. ... ask me before changing any scheduled task."
- "Plain words. Any technical term gets a one-line meaning."
- "The exchange's own site and MarketScreener block automated access. Don't try to get around that."
- "But i have zero knowledge in financial."

### Names (spell them exactly like this)
- **Strategies (terminal name = key):**
  - Strategy A = `A`
  - Bader strategy = `bader`
  - Market returned = `MR`
  - Fable ladder = `ladder`
  - Fable swing = `swing`
  - Swing 3 a day = `swing3`
  - Trend in profitable companies = `trend`
  - Trend in profitable companies + stock ranker = `trendR`
  - Swing, price only = `swingP`
  - Swing, price only, half size = `swingPh`
  - Swing, price only + calm dips = `swingPc`
  - Bader strategy, price only = `baderP`
  - Strategy A, price only = `AP`
  - The Leaders = `leaders` (round 106; its document is `lab/leaders`, never `fable/s_leaders`)
- **Saudi short book:** Calm-day shock bounce (`calm`), Relief day (`relief`), Relief day, 10 sessions (`relief10`), Relief day,
  10 sessions, shallow market (`relief10s`).
- **US rules (round 98):** the US swing (`us/s_swing`), Bollinger reversion (`us/s_bb`), the 2-day RSI dip (`us/s_rsi`), the swing
  plus calm dips (`us/s_calm`).
- **Terms:**
  - stretch Z;
  - market momentum;
  - weather: calm, clouds, storm, deep storm;
  - the stock ranker (ranker C, the "ML rank");
  - the market model;
  - Rebound Edge, Hold Edge;
  - the plan book;
  - the strategy book;
  - the decision card.
- **Terminal documents:**
  - Saudi: `fable/latest`, `fable/s_index`, `fable/s_<key>`, `fable/s_<key>_old`, `fable/s_short_*`, `fable/fin`, `chart/c<n>`,
    `chart/market`, `days/<close date>`.
  - US: `us/latest`, `us/s_*`, `uschart/c<n>`, `uschart/market`.
  - Choices: `prefs/choice`, `prefs/choice_us`, `prefs/choice_short`.
  - New on 2026-12-23: `plan/now` (the real positions), `lab/leaders` (the Leaders).

### Numbers and formulas
- **Stretch Z** = the average of z10, z20 and z60, where z_k = the sum of the stock's last k daily log returns ÷ (its 60-day
  volatility measured before those k days × √k).
- **Market momentum** = the equal-weight liquid market's 60-day move in units of its own volatility.
  - Weather: calm above -0.59; clouds between; storm at or below -1.18; deep at or below -2.53.
- **The live gates:**
  - ML rank 50%+ (ranker C);
  - market model above 0;
  - market momentum -1.18 or lower;
  - liquid (at least SAR 3m traded a day);
  - latest annual accounts not a loss (Yahoo FY2022 onward, usable 91 days after the year end).
- **Strategy A:**
  - Buy: the first close at stretch Z -2.22 or lower, or the first weekly close at -1.87 or lower (weeks end Thursday), with the
    gates.
  - Size: 10 positions of 2.5%, at most 2 new buys a day, most volatile first.
  - Sell at the open 40 sessions after the buy. No stop.
- **Bader strategy:** lines -2.62 / -2.08; 5 positions of 5%; most volatile first; 40 sessions.
- **Market returned:** the Bader strategy's signals, bought only while the turn window is open.
  - The turn window: the equal-weight market closed 4% above its 20-session low after a 10% fall, within the last 20 sessions.
  - Size: 5 positions of 10%; sell after 40 sessions.
- **Fable swing:**
  - Buy: the first close at stretch Z -2.5 or lower (daily only) in storm or deep weather, with the gates.
  - Size: one new buy a day; 12 positions of 2.1% (4.2% when market momentum is -2.53 or lower).
  - Sell at the open after the first close with stretch Z at 0 or higher, or after 40 sessions. It can buy the stock again on a
    new cross.
- **Fable ladder:** the Bader strategy's signals, one a day, 12 positions of 2.1% (4.2% in deep weather), 40 sessions.
- **Swing 3 a day:** the swing with up to 3 buys a day and 36 positions of 1.4%, with no double size.
- **Trend in profitable companies:**
  - Universe: liquid, 250+ sessions of prices, a cash dividend in the last 400 days, not loss-making.
  - Buy: at the next open after a close at the highest close of the last 120 sessions while above the 200-session average.
    At most 3 a day, lowest volatility first; 20 positions of 5%.
  - Sell: at the next open after a close below the 100-session average.
  - After a close in storm or deep weather (market momentum -1.18 or lower), sell everything at the next open and buy nothing
    until the weather clears.
  - **+ stock ranker:** only signals with an ML rank of 50% or higher at the signal close.
- **The Leaders (round 106, on paper):**
  - In only when market momentum is above -0.59 and the market's last 20 sessions are not worse than -1.5 units of its normal swing.
  - At the close of the week's fifth session: sell a holding ranked below 50%; fill free places with the highest-ranked liquid stocks at
    90% or more. 10 places of 7.5% (or a smaller share). Orders for the next open.
  - After any close with the weather out: sell everything at the next open.
- **Rebound Edge (Saudi):** edge % = -4.96 - 1.21 x Z - 2.14 x M - 0.075 x Z x M, + 3.21 when the stock passes the gates
  (Z = stretch Z, M = market momentum). Weak below +0.2%, strong from +4.7%.
- **Hold Edge (Saudi):** hold edge % = -4.23 - 0.59 x Z - 1.22 x M + 0.109 x Z x M + 1.67 x L - 0.55 x Z x L, + 2.58 when the
  stock passes the gates (L = sessions left / 40).
- **Decision card weights (stars out of 5) and their evidence:**

  | Item | Weight | Evidence |
  |---|---|---|
  | Weather | 5 | Z swing in a storm +19.9% a trade vs -9.3% when the market gate was not met (round 31, 2013-19) |
  | Making money | 4 | profitable +5.3% (72% won) vs loss-making -0.1% (50% won) (round 33, 2023-26) |
  | Stock model rating (50+ needed) | 4 | trend signals in the ranker's top quarter +8.4% vs the bottom quarter +2.1% (round 105, 2013-19) |
  | Pays dividends | 4 | trend trades in payers +5.3% vs non-payers +0.5% (2013-19) |
  | Price at the buy point | 4 | swing entry at the line +6.10% vs random entries +1.16% (round 27). In a storm: stretch Z -2.22 or lower; otherwise the 6-month high above the 200-day average |
  | Debt against its sector | 2 | high debt/equity -2.1% vs low +2.7% (round 33, one period) |
  | P/E, growth and strength against the sector | 1 | "For understanding only (never tested)" |

- **Costs and periods:**
  - 0.4% round trip (0.8% in the stress test).
  - DESIGN 2013–19, CONFIRM 2020–26, a check on 2023–26; the old years 2004–12.
  - Signals at the close, buys at the next 10:00 open.
- **Results (growth a year / worst fall, idle money earning nothing):**

  | | 2013-19 | 2020-26 | 2023-26 |
  |---|---|---|---|
  | Strategy A alone | +2.4% / 6.0% | +1.2% / 3.9% | +1.1% / 3.3% |
  | Trend in profitable companies | +9.3% / 14.1% | +10.4% / 22.4% | +7.4% / 22.4% |
  | + stock ranker 50%+ | +9.8% / 12.7% | +13.5% / 20.9% | +9.6% / 18.3% |
  | Strategy A + trend, 10% of the account | +3.4% / 6.9% | +2.3% / 4.4% | +1.9% / 3.3% |
  | Strategy A + trend, 25% | +4.8% / 8.2% | +3.9% / 7.6% | +3.1% / 4.5% |
  | Strategy A + trend with ranker, 25% | +4.9% / 8.1% | +4.6% / 7.6% | +3.6% / 3.6% |
  | Strategy A + trend, 75% | +9.6% / 12.5% | +9.2% / 17.7% | +6.8% / 15.6% |

  Round 106, one real account, after a full retrain of the ranker (so A alone reads a little different from the table above):

  | | 2013-19 | 2020-26 | 2023-26 |
  |---|---|---|---|
  | Strategy A alone | +2.6% / 5.9% | +1.1% / 3.8% | +0.9% / 3.4% |
  | + the Leaders, 25% | +5.5% / 7.9% | +4.6% / 4.5% | +2.4% / 3.7% |
  | + the Leaders, 75% (the exam) | +11.2% / 12.9% | +11.4% / 9.3% | +5.1% / 9.3% |
  | + trend with ranker, 25% | +5.1% / 8.4% | +5.2% / 7.8% | +3.8% / 3.7% |
  | + trend with ranker, 75% | +9.8% / 12.8% | +12.5% / 18.1% | +8.9% / 12.5% |
  | + half of each, 75% (seen after the exam) | +10.7% / 12.2% | +12.1% / 12.6% | +7.1% / 9.5% |

- **The trend book's weak spots:**
  - only 4 trades in 10 win;
  - losing years 2015, 2017, 2022, 2025 and 2026;
  - its worst fall ran from May 2024 to March 2026, and it was 21.6% below its high at round 104.
- **The Bader-era live numbers from the brief** (idle money at the T-bill rate):
  - 2013–19: +3.2% a year, worst drawdown 6.1%.
  - 2020–26: +4.9% a year, worst drawdown 4.9%.
  - 69 trades in 14 years: 71% winners, +9.0% per trade, worst −21.6%.
- **IDs:**
  - Fable terminal slug `d9064f55-4724-483e-98d4-ee4f318271b0`.
  - Live terminal slug `84d4e8b3-12ab-45a9-a9b3-ef5972011099`.
  - Task `trig_0185ZmQTugceaDDzcWC8kdoH`.
  - Fable session `session_011MmfTempytdeRhvZDjssPo` (the daily task fires there); round 106 and the new terminal were made in
    `session_011MmfTfNoAtZ9W3gk6fNgaw`.
