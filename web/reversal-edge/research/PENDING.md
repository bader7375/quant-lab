# Open decisions (saved 2026-10-30 at the user's request: "save this, I will come back to it")
LIVE SINCE 2026-11-10 (the user: "Let's go back to previous strategy stretch with ML"): plan Z = the Z score rule (stretch Z touch, ML rank 50%+,
market model positive, market momentum -1.18 or lower, profitable), 5 positions of 5%, most volatile first, hold 40 sessions, no stop; reported
through the plan book (daily/planbook.py kind "Z"). Plan A (below) was live on 2026-11-09 only and made no trade.
33. DONE 2026-12-25, nothing to decide (the user: "So you said it cannot generate money bu selling cal and put. How can make it generate money. Create strategies and find ways. As volatility is forcastable. With managing the tisk."): rounds 138-143.
   Eight more ways after the sold puts and calls, each with its plan written first: the fear fund and the steered market (138), puts on the whole market with a light (139), options at the rebound's moments (140), sizes by the forecast (141), cheap against dear options and the market
   against single shares (142), option prices as signs (143). **None passed.** The nearest miss is 139 (2020-26 +2.6% a year above bills, worst fall 4.4; but nothing in 2013-19, and since 2023 a small piece of the S&P 500 did better). What earned was owning the share after a sharp fall (Rebound 100).
   The page shows it: Stocks > US options > What earns?. No forward record is started for any of the nine.
32. DONE 2026-12-25, one decision left (the user: "I want to add third in stocks called Usoption. This class I want to pick to predict two things stocks will not fall/rise more by percentage (I chose the percentage) Here i could sell puts and sell calls. Volatility is
   predictable thing. So make stratey that works based on this concept. Keep saudi and us200 as it is."): rounds 136-137. The third class is on Stocks (`#stocks-options`); Saudi and US 200 are unchanged, dot for dot.
   The forecast works: in 2020-26 the 20 safest shares broke a floor of 10% in 3.5 of 100 cases, all shares in 16.0 (r136). **Earning with it does not** (r137, real option prices, one exam, all five lines for puts failed):
   | growth a year / worst fall | 2020-26 | 2023-26 |
   |---|---|---|
   | sold puts | +0.2% / 15.5% | +1.6% / 6.0% |
   | the same shares, owned | +5.4% / 23.5% | +9.6% / 13.7% |
   DECISION: let the 07:20 morning update also refresh the companies' report days for this page (`lab/usopt`)? Together with the decision of item 31 it is one change of one scheduled task.
31. DONE 2026-12-25, one decision left (the user: "Now I want to improve picking stocks like saudi for us market in the map. I want somthing to favor stock picks. Something very advanced but not overfitting"): rounds 131-135.
   Five US scores failed (prices, company accounts, company reports, a bounce machine, the rule as a mark for every share). The frozen rebound rule held on the map's own kind of list, all four lines (r135/RESULTS.md, part C), so the US side of the map now shows its favourites.
   | after 0.4% costs | 2005-12 | 2013-19 | 2020-26 | 2023-26 |
   |---|---|---|---|---|
   | a favourite | +2.17% | +1.43% | +1.73% | +2.26% |
   | the average share, same days | +1.54% | +1.01% | +1.06% | +1.75% |
   DECISION: bring the US prices with the 07:20 morning update too (now only at 16:55, half an hour before New York opens)? From 14 March 2027 New York opens at 16:30 Riyadh, before the 16:55 refresh, so without this the favourites would come too late.
   For the four decisions of item 30 they wrote in the same message: "Keep these pending ask me later." Nothing of them starts; ask again with the next report.
30. OPEN since 2026-12-25 (the user: "Find something help the system to make money. Try to make ml to make score based on data that learn from. Try to make advanced
   indicators etc.."): rounds 113-130, one night, 27 ideas (terminal: Proof > Ideas). Nothing traded changed and nothing was started.
   **a. THE JANUARY REBOUND, with a date: Mon 28 December 2026, 17:30 Riyadh** (r123, r125). US income funds that savers sell in December for tax, bought at the end of December, sold at the
   first open of February. All six lines held; on 16 older winters all three lines held.
   | average winter after costs | 14 winters 2005/06-2018/19 | 7 winters never seen, 2019/20-2025/26 | all 37 since 1989 (price-only copy) |
   |---|---|---|---|
   | 40 funds | +4.4%, 11 above 0 | +2.3%, 6 above 0, the worst -3.9% | +4.0%, 3 lost, the worst -3.4% |
   | two orders (PCEF and XMPT) | +2.2% over 15 winters, 13 above 0 | +1.5%, 6 above 0 | - |
   DECISION: start it on paper on Monday (both ways side by side, its value on the page every morning)? For real money: a US broker account before Monday, an order fee near $1, a loss of 4 to 8%
   on the way must be bearable, and the funds earn interest.
   b. The discount rebound (r114): a learned score on US closed-end funds, 2020-26 +11.0% a year / 14.8% worst fall, six of seven lines. DECISION: a daily paper list, yes or no? It must not stand beside Rebound 100.
   c. The yearly payout climb (r129): +1.18% a trade in Kuwait, Dubai and Qatar in the strictest count, +0.17% in Saudi Arabia since 2020. DECISION: on paper from February 2027, yes or no?
      Each date must be looked up by hand, and it needs a cheap Gulf broker.
   d. The waiting money (r113, r124; already in item 27): Strategy A with a safe riyal fund +3.7% instead of +1.1% a year in 2020-26. It needs no paper test, only a fund the user trusts.
   e. A phone message from the morning update on days with something to buy or sell. DECISION: yes or no?
   Failed or stopped (27 ideas, 24 did not come through): see the table in HANDOFF.md, section 3.
29. CLOSED 2026-12-24, no decision needed (the user: "I like the map idea. Let us improve it and things to weight the stock. Try things to weight it better
   without overfitting"): round 112 (r112/RESULTS.md). Seventeen ideas for weighing a stock (dividends, sector, look-alikes, season, new shares, yearly accounts).
   Six held in old and new years outside storms; in storms only the stock model did. **Neither attempt passed:** the hand-made weight was as good as the stock model
   alone, not better (2020-26 +2.56 against +2.70 points between the heavy and the light third), and the stock model with nine more facts was better in 2020-26 in both
   markets but not before 2020 (2 of 5 lines). As an order or a gate inside Strategy A, the Leaders, the trend book and Rebound 100 it did not make more money. Nothing traded
   changed. New on the map: the ground (22 of 42 patches agree in 2004-12, 2013-19 and 2020-26; luck gives about 10), the way back in time, look-alikes, the scale,
   the company check-up, and a report card that marks the map by itself from the end of February 2027.
   Young, to look at again when more accounts exist: healthy accounts (+0.6 points, t 1.9) and a low price for its profit (+0.9, t 3.1) in Saudi since April 2023; not in the US.
28. OPEN since 2026-12-24 (the user: "I am not deciding yet. Just I want to reach to the best strategy. That has low risk, high reward, and a lot
   of trading opportunities. I like reversals"): rounds 107-111. **"Rebound 100" (r109/RESULTS.md) PASSED all seven registered tests on two sets of
   closed years** (US 1972-79, eleven other countries 1997-2000): the 100 most traded US shares, bought after a sharp 3-day dip when they are strong
   and the US weather is calm, or after a very deep fall when it is not; sold at the bounce or after 20 sessions. Two rounds before it failed on
   their worst falls and are kept in the records (107: about 700 US shares and 39 countries; 108: the same 100 shares with 20 places in calm weather).
   Round 111 ran the frozen rule again on the complete list of US shares (the list from memory missed 14 of the 100 in 2026): all eight lines held,
   growth +5.8% instead of +6.3% a year since 2004. The numbers below are the complete list's (r111/RESULTS.md).
   Nothing traded changed. The rule is frozen, and its paper record starts with the list of 2026-12-23 (no orders; r111/paper.json).
   One account in two pots, half Saudi and half US, set back to halves each January; 0.4% costs, waiting money earns nothing:
   | Growth a year / worst fall | 2004-08 | 2009-12 | 2013-19 | 2020-26 | 2023-26 | Be ready for | Trades a year |
   |---|---|---|---|---|---|---|---|
   | Strategy A alone (live) | +2.0 / 14.0 | +3.3 / 4.2 | +2.6 / 5.9 | +1.1 / 3.8 | +0.9 / 3.4 | 14% | 9 |
   | REVERSALS ONLY: half A, half Rebound at 1.5 times | +4.6 / 13.2 | +4.5 / 4.8 | +5.1 / 5.4 | +7.3 / 7.8 | +7.6 / 5.6 | 15% | about 110 |
   | CAREFUL: half A with the Leaders (50%), half Rebound at 1.5 times | +15.9 / 13.3 | +11.0 / 7.2 | +8.1 / 6.4 | +10.9 / 8.6 | +9.2 / 6.4 | 15% | about 160 |
   | BOLD: half A with the Leaders (75%), half Rebound at twice the size | +23.0 / 18.3 | +14.7 / 10.2 | +10.9 / 8.4 | +14.8 / 11.2 | +12.5 / 8.7 | 20% | about 160 |
   | S&P 500 fund | -2.2 / 50.7 | +13.6 / 27.2 | +14.2 / 19.4 | +13.9 / 33.8 | +19.4 / 18.8 | 55% | - |
   "Be ready for" is the deeper of the plan's own worst fall since 2004 and the deepest US fall since 1980 with the unluckiest of 40 lists of companies.
   Both crashes at the same moment: 27% (careful), 35% (bold). Choosing the mix again every January since 2009 from the past only gave the bold
   mix every time; at the 15% limit it gave a sister of the careful mix (2009-26 +9.8 / 7.7 against +9.8 / 8.6). The 2004-08 row holds the Saudi bubble of 2005, whose gains will not come back.
   Round 110 asked whether a third pot in 13 other countries helps: no (2004-26 +10.6 / 18.7 instead of +11.6 / 13.3). The plan stays at two pots.
   DECISIONS for the user, when they want to decide: (a) DONE 2026-12-24 (the user: "Update the data daily on artifact only no need to write anything in
   the chat"): the task "Fable terminal morning update (silent)" writes the Rebound 100 paper list and the copy of the positions, Monday to Saturday 07:20 Riyadh
   (fable/morning.py, fable/SCHEDULE.md); (b) can their broker trade US shares, and at what fee; (c) careful, bold or neither,
   which includes the calm engine of item 27. The advice: paper first, at least until about 50 trades are finished (roughly half a year).
27. OPEN since 2026-12-23 (the user: "I have system I want to upgrde it ... like everything inside. from the chart and visuals until the
   strategy by itself"): round 106 (r106/RESULTS.md). A second engine for calm weather next to Strategy A. The Leaders (the ten stocks the
   ranker likes most, checked once a week, sold when the weather turns) PASSED all seven registered tests, but by the registered order the
   trend book with the ranker (round 105, item 26) stays the first candidate. Nothing traded changed; the Leaders are on paper from the
   2026-12-24 session (fable/leadersbook.py, terminal document lab/leaders).
   DECISION for the user: which calm engine (trend book with ranker, the Leaders, half of each, or none), and with which share of the account.
   One account, growth a year / worst fall, idle money earning nothing (this session's retrain of the ranker):
   | share | 2020-26: trend + ranker | the Leaders | half of each | 2023-26: trend + ranker | the Leaders | half of each |
   |---|---|---|---|---|---|---|
   | 0% (A alone) | +1.1% / 3.8% | +1.1% / 3.8% | +1.1% / 3.8% | +0.9% / 3.4% | +0.9% / 3.4% | +0.9% / 3.4% |
   | 25% | +5.2% / 7.8% | +4.6% / 4.5% | +5.0% / 5.8% | +3.8% / 3.7% | +2.4% / 3.7% | +3.1% / 3.4% |
   | 50% | +9.0% / 13.1% | +8.1% / 6.2% | +8.6% / 9.3% | +6.4% / 8.1% | +3.8% / 6.2% | +5.1% / 6.4% |
   | 75% | +12.5% / 18.1% | +11.4% / 9.3% | +12.1% / 12.6% | +8.9% / 12.5% | +5.1% / 9.3% | +7.1% / 9.5% |
   Facts to weigh: no calm engine can buy anything until the storm is over, so waiting costs nothing now. "Half of each" was looked at only
   after the exam (a lead, not proof). The weekday of the Leaders' decision moves their yearly number by several points (luck). 2017 and 2026
   lost money. About 50 buys and 50 sales a year with either engine at any share.
   Also for the user: idle money. If the waiting cash had earned the short government rate, Strategy A alone made +3.8% a year in 2020-26 and
   +5.1% in 2023-26 (against +1.1% and +0.9%), with no bigger fall.
26. OPEN since 2026-12-17 (the user: "what if we train model to understand the market and help with taking decision"): round 105
   (r105/RESULTS.md). The market model cannot steer the money (rank correlation +0.02 with the next 20 sessions, 2013-19; stopped
   on the design years). The stock ranker as a filter on the trend book (50%+) PASSED its registered test: 2020-26 +13.5% / 20.9%
   (plain trend book +10.4% / 22.4%). In the strategy book as "Trend in profitable companies + stock ranker" (doc fable/s_trendR).
   Joins decision 25: if the user trades the trend book, with or without the ranker filter.
25. OPEN since 2026-12-17 (the user: "I am not satisfied. Find something better like trading in trend or the one is profitable
   company. Think smarter"): round 104 (r104/RESULTS.md). "Trend in profitable companies" PASSED all six registered tests and is in
   the Fable strategy book as research (fable/trendbook.py, doc fable/s_trend). Nothing traded changed.
   DECISION for the user: trade it next to Strategy A, and with which share of the account (2020-26 growth / worst fall: A alone
   +1.2% / 3.9%; + trend 10% +2.3% / 4.4%; 25% +3.9% / 7.6%; 75% +9.2% / 17.7%), or keep watching it on paper. Facts to weigh: the
   book is 21.6% below its May 2024 high now; 4 trades in 10 win; the storm exit's protection did not repeat in 2020-26.
24. WATCHING since 2026-12-17 at the user's request ("Yes add it as watch only + try to improve it"): rounds 102-103
   (r102/RESULTS.md, r103/RESULTS.md). Two watch-only rules in the Saudi short book:
   - the relief day held 10 sessions (5% a position, up to 90% invested);
   - the same in shallow markets (less than 25% below the high; 2.5% a position, up to 45%), chosen on 2004-19 only.
   REVIEW at 30 closed watch-period trades or on 2027-12-31, whichever is later. A rule becomes a paper candidate only with growth
   above 0 at 0.8% costs, beating 80% of random draws, and a fall no bigger than Swing 3 a day's over the same days. Live only with
   the user's yes.
23. DONE 2026-12-16 at the user's request ("let's keep swing 3 trader for bigger swings trade. Let make (Saudi/swing/short) beside
   saudi and Us classifications ... a short reversal trade ... I will give all tokens to find me one"): rounds 100 and 101
   (r100/RESULTS.md, r101/RESULTS.md). Explorations on 2004-19 (about 600 variants): single-stock oversold signals lose once each
   day counts once; the short edge was market-wide overreaction. Round 100, calm-day shock bounce: FAIL (2020-26 +0.8%, 2023-26
   -0.4% a year). Round 101, relief day after a storm: FAIL (+0.9%, -0.2%). Both beat random picks in 2020-26 and lost in 2023-26.
   Truncation tests passed. The terminal's Strategies view has a Saudi short option with both rules as research to watch
   (fable/strategies_short.py, refreshed daily). Swing 3 a day stays the strategy for bigger swings. Not chosen, for the record:
   the relief day held 10 sessions made money in both confirm periods, but that is known only from them: watch-only if wanted.
22. DONE 2026-12-16 at the user's request ("Now let's focus on Saudi Stock theses three strategies. My focus in two decreasing the risk
   + have more trades ... bring something brilliant"; then "Defaults"): round 99 (r99/RESULTS.md), patient capital for Strategy A, Bader
   and Swing 3 a day: wait for market depth, a budget that grows with the market's fall, second chance for repeat signals, sell when
   the stretch is gone, 36 positions of 1%. NOTHING FOUND: no change held in both design eras, so the confirm years stayed closed.
   Learned: later signals in a sell-off are better, but the market's fall is not a reliable clock for it (helped 2013-19, hurt
   2004-12); 36 small positions gave both goals with the gates in 2013-19 (A 17.6 vs 8.4 trades a year, worst fall 3.9% vs 6.0%) but
   failed without them in 2004-12. OPEN (the user's yes): a narrow round on A and Bader with 36 positions of 1%, judged on 2020-26.
21. DONE 2026-12-15 at the user's request ("So let's build indicator that predicts reversals based on volatility. Smart one. Also add
   bollinger band. Create strategy for us market."): round 97 (r97/RESULTS.md), Reversal Odds from volatility, Bollinger and range
   measures, Saudi and US: NO INDICATOR (odds 12-30 points off everywhere; sorted worse than volatility alone in 2 of 3 eras, below a coin in the third;
   confirm years not opened). Round 98
   (r98/RESULTS.md), four US rules: design 2001-19 chose Bollinger reversion in an uptrend; confirm 2020-26 FAIL (-1.7% a year,
   worst fall 50%, beat 30% of random picks); the US swing stays. Truncation test passed. The terminal draws Bollinger Bands (20, 2)
   with %B on every chart, and the strategy book has a Saudi | US 200 switch with the four US rules (fable/strategies_us.py, refreshed
   with the US prices). Not adopted, for the record: the 2-day RSI rule (+11.1% a year in 2020-26 with a 38% fall, loses at 0.8%
   costs; it was not chosen from 2001-19). Nothing live changes.
20. DONE 2026-12-15 at the user's request ("there is better way to select best trade. i can't just buy the one who crossed. create
   indicator by your intelligent help this strategy"): rounds 95 and 96 (r95/RESULTS.md, r96/RESULTS.md) trained five learned pick
   scores on 6,698 stretched-stock signals since 2002 (fable/pick.py, walk-forward); none beat "most volatile first" on the design
   years, so the confirm years stayed closed and the swing keeps its order. The strategy book now shows, for every strategy, what the
   most volatile, the second and a random signal of the same day did (the most volatile one beat a random pick everywhere, +0.3 to
   +5.2 points a trade), and each signal's place in its day's order. Nothing live changes.
19. DONE 2026-12-14 at the user's request ("let us keep swing paper. and put all signals buy in the book ... every strategy put it in the
   book and i choose which one ... do a round to improve or find something. I want more signals + less risk high reward swing trades"):
   the swing stays on paper. Round 93 (r93/RESULTS.md, price-only, designed on 2004-2019) and round 94 (r94/RESULTS.md, inside the live
   gates) both FAIL: nothing gave more signals, less risk and more growth than the paper swing together. Closest: round 94's swing
   with up to 3 buys a day (2020-26: 14.2 trades a year against 7.1, drawdown 3.1% against 3.3%, growth +1.4% against +1.6%).
   The terminal's new Strategies view (fable/strategies.py) shows 11 strategies with every signal and its outcome; the user's pick
   is saved as prefs/choice in the terminal's database. Nothing live changes. Still open from 2026-12-13: the record note for late
   signals (6004), the Fable view's copy of the live plan, the scheduled task's folder text.
18. DONE 2026-12-13 at the user's request (the 2001-2020 Tadawul file the user uploaded; "yes. yes"): the cleaned file is in the repo
   (tadawul/library, CLEANING.md; the same data the old rounds used: market momentum 2003-2012 identical on all 2,661 days), and
   round 92 (r92/RESULTS.md) tested the price parts of the live plan (Bader strategy's shape, Strategy A's shape) and the Fable swing
   on 2004-2012. All three HOLD WITH A WEAKNESS: they made money (+3.2%, +2.1%, +2.6% a year, idle money earning nothing) and passed
   the stress tests, but fell 19%, 14% and 21% in 2008, leaned on a few big 2006-07 rebounds (near break-even without their 5 best
   trades), and only the swing's stock choice beat random picks. Truncation test passed. Description; nothing live changes.
   Numbered 92 because the live research session used 85-91 on its branch.
17. BUILT 2026-11-24 at the user's request ("let us add 200 USA stocks. that high in options trade like nvda and aapl and tsla"): round 84
   (r84/RESULTS.md). The list: Yahoo's option screeners, top 200 US-listed stocks by open interest and contract volume. Description only:
   the swing on them (no history cut, the honest version) -0.7% / +1.4% / +5.8% a year in 2001-09 / 2010-19 / 2020-26, worst trade -72%;
   both indicators descriptive at best. The Fable terminal has a Saudi | US 200 switch (scanner, charts, paper book), data to the
   2026-11-23 close. DONE 2026-12-04: the user said yes to a daily refresh ("Yes refresh by themselves each day"); one new
   scheduled task refreshes both views at 16:55 Riyadh every day (fable/SCHEDULE.md); the live tasks are unchanged. Nothing US is traded. Refreshed by hand on 2026-12-03 (US close of 2 Dec): Yahoo
   now has one day for PSNL, its stored history was overwritten before this was caught, so PSNL is out (182 tested stocks); the replay
   still matches round 84 exactly; fetch_us.py now refuses to shrink a stored history.
16. BUILT 2026-11-23 at the user's request ("Yes add it" to Hold Edge in the live list; "refresh it and update it"): round 83 rebuilt Rebound
   Edge and Hold Edge for the live plan's own sale (a fixed 40-session hold; r83/RESULTS.md). Both DESCRIPTIVE; weaker than the swing
   versions (abroad rank link 0.13 vs 0.22); in Saudi 2023-26 alone neither separates. Selling early on Hold Edge 40: 2013-19 +2.6% vs +3.1%
   a year; not adopted. LIVE LIST: commit 0ecef1b on claude/nice-gates-8aa4yb: a Hold Edge column in the Held table; both columns show the
   40-session group averages. The live session was asked to copy the three files and to confirm with the user first (as on 2026-11-14,
   when the user told it "Add it as indicator only"). The Fable terminal (data to the 2026-11-23 close) shows Hold Edge 40 on Live and
   Ladder positions and the round 83 tables under Research -> Hold Edge.
15. BUILT 2026-11-14 at the user's request ("Let's create another indicator"): Hold Edge (round 82, r82/RESULTS.md; fable/holdedge.py;
   pine/hold_edge.pine; the Fable terminal's Books, chart card and Research tab). For an open trade: the average result of the rest of
   the trade from today's close to the sale, from the stretch Z now, market momentum now and the sessions left. Verdict: DESCRIPTIVE,
   and NOT an exit rule: selling when it turned negative made the account worse (Saudi 2013-19 +3.0% / 5.4% against +3.9% / 5.4%;
   abroad lost 48 market-eras to 15). The stop question, settled in both periods: trades down 10% or more after 5 or 10 sessions went on
   to make +6% to +16% from there; on other markets the result so far adds nothing once the stretch now and the market now are known.
   Do not repeat: an exit read from an indicator; the path so far as an input.
   LIVE LIST (the user's yes, 2026-11-14): a Rebound Edge column in the plan's BUY table. Commit 51e79e0 on claude/nice-gates-8aa4yb
   (daily/top3.py, rebound_edge.py, rebound_edge.json, README). The live session was asked to copy the three files into its work
   folder and is asking the user to confirm there; until then the column appears only after the next rebuild of that folder.
   NOTE: the live branch has its own research/r71 and r72 folders (other rounds, same numbers as this branch's r71 and r72). A merge of
   the two branches will need one side renamed.
14. BUILT 2026-11-13 at the user's request ("build a very advanced indicator to help with taking the trade"): Rebound Edge (round 80,
   r80/RESULTS.md; fable/rebound.py; pine/rebound_edge.pine; the Fable terminal's chart, scanner and Research tab). For a stock with
   stretch Z -1.5 or lower: the expected net result of a buy at the next open (sold at stretch Z 0 or after 40 sessions), with the share
   of wins, the dip, the sessions and a cone. Formula fitted on 23 other markets (214,081 cases), adjusted on Saudi. Verdict by the
   pre-registered marks: DESCRIPTIVE. It separates (Saudi 2013-19 top third +7.7% / bottom third -3.7%; 2020-26, opened once, +8.9% /
   -2.4%) but ranks results no better than market momentum alone (rank correlation 0.437 against 0.437 in 2020-26). NOT a filter for the
   swing's signals. Dead ends added: a chance-of-win indicator (the chance barely moves: 65-77%; trees worse than no-skill); 19 extra
   stock and market readings (volatility, zone age, overnight share, residual, speed, range, close position, crash days, breadth,
   market stretches, co-movement, sell-off age): none adds across markets. The 16:55 scheduled task: the user said NO on 2026-11-13.
   Round 81 (r81/RESULTS.md, 2026-11-14, at the user's request): the swing with and without Rebound Edge, and Rebound Edge alone. No
   rule that uses it beats the swing. Filter (strong edge only): 77 trades against 95, +4.2% / 5.7% against +4.4% / 5.4%; abroad lost
   34 to 28. Rebound Edge alone (terminal version): 12 trades a year, 2020-26 +7.1% / 4.0% against +4.8% / 2.6%, but 2013-19 +3.2% /
   8.5% against +3.9% / 5.4%; abroad 34 to 30 (coin flip). Chart formula alone (no gates): 63% winners, +2.0% a trade. Do not repeat.
13. OFFERED 2026-11-12 (the Fable edition, rounds 76-78; r78/RESULTS.md): the Fable swing - the same gates as the Z score plan; buy at
   the open after the first close at stretch Z -2.5 or lower (daily only) in a sell-off; ONE new position a day (the most volatile), up
   to 12 positions of 2.1% of the account, 4.2% when market momentum is -2.53 or lower; SELL at the open after the first close with
   stretch Z at 0 or higher, or after 40 sessions; a sold stock can be bought again on a new cross. Rule fixed before Saudi 2020-26 was
   opened. CONFIRMED against live by the strict rule: 2013-19 +3.9% a year / drawdown 5.4% against +3.1% / 6.1%; 2020-26 +4.9% / 2.6%
   against +4.6% / 4.9%; 2023-26 +6.0% / 1.7% against +6.3% / 2.7%. 92 trades (about 7 a year, almost only in sell-off years), 83% winners,
   +10.1%, 24 sessions held. NOT better than the ladder (item 12) in both periods; the yearly walk-forward picks the ladder; the plan's
   "sound" mark missed on one count (13 trades against 14 in 2023-26). Stress: passes costs, a day late, idle money at zero; FAILS with
   line -2.25 or two buys a day (drawdown 8-9%). Abroad it beats the live shape in 80% of 64 market-eras. Not blind on 2020-26 for the
   exit (rounds 41, 43, 70 had looked at selling at Z 0 inside the 5-slot plan and did not adopt it; the swing differs by one buy a
   day, small positions and re-entry, and its gain is lower drawdown). Runs on paper in the Fable terminal since the 2026-11-11 close. Waiting for the user.
   The 16:55 scheduled task that would feed the Fable terminal daily (fable/SCHEDULE.md): the user said no on 2026-11-13; not created.
   Round 79 (r79/RESULTS.md, 2026-11-12): 13 ideas / 36 variants to improve the swing (zone by weather, later sales, order of candidates,
   size from volatility or depth, 2 buys a day in a named state, calm-weather dips in an uptrend, liquidity bar, the daily limit, sector
   cap, 10-session swing, no quick re-buy, exposure ceiling, rotation). Tested abroad first, then Saudi 2013-19; 2020-26 NOT opened.
   None passed both. The swing stays as it is. Do not repeat these without a new angle. One lead only: rotation into a deeper stock when
   the book is full won where it acted abroad (17 of 22 market-eras) and never acted on Saudi 2013-19.
12. OFFERED 2026-11-11 (the Fable edition, rounds 71-74; r73/RESULTS.md): the Fable ladder - the same Z score signals, at most ONE new
   position a day (the most volatile signal), up to 12 positions of 2.1% of the account, 4.2% when market momentum is -2.53 or lower;
   hold 40 sessions, no stop; the account can hold up to 50%. Chosen on 23 foreign markets plus the US (it beats the live shape in 75% of 64
   market-eras, in every era, also with 0.8% costs and a day late); pacing 3 sessions apart (item 11) FAILED there (55%: it only invests
   less). On Saudi at equal risk: 2013-19 +5.4% a year / drawdown 6.1% against live +3.1% / 6.1%; 2020-26 +4.5% / 4.5% against +4.7% / 4.9%;
   2023-26 +4.7% / 1.0% against +6.4% / 2.7%. By the strict rule it is NOT confirmed (less growth in 2020-26); the yearly walk-forward
   does not favour it; stress tests 10 of 10. It made money in the three sell-offs where the live rule lost (2014, 2015, 2022) and less
   in the short ones (5 of 15 sell-offs better). Runs on paper in the Fable terminal (fable/README.md). Waiting for the user.
   Also from these rounds: the live numbers move by about 0.2 point a year when the models are refit from scratch (round 71); every
   gate earns its place except the loss filter, which changes 2 trades in 14 years (kept as a guard); buying at the 10:00 open is right
   (round 74: the close and limit orders do not beat it).
11. OFFERED 2026-11-10 (round 70, r70/RESULTS.md): pacing for the Z score plan - at least 3 sessions between two new positions (one buy a
   day, the most volatile signal). Same growth over 2013-26 at 5% (+4.2% vs +4.1% a year) with a 3.8% worst drawdown instead of 6.1%; less
   growth than live in 2020-26 at the same size (+4.2% vs +4.9%), so it did not pass the advance rule; the yearly re-choice supports it.
   At 8% positions (exploratory): +5.6% a year over 2013-26 at the live rule's 6.1% drawdown. Waiting for the user (pacing yes/no, 5% or 8%).
   Round 70 also retired options 1 (ML bar 70%: now worse) and 4 (split exit: no gain in the verified engine).
WAS LIVE 2026-11-09 to 2026-11-10 (round 67, r67/RESULTS.md, the user's choice "Let put A"): plan A - buy only Market returned signals (option 7),
10% of the account each, at most 5, most volatile first, hold 40 sessions, no stop; Z score signals off (they run as the shadow book);
ML leaders / breakouts shown for reference only; idle money in a SAR money-market fund. Switches: daily/settings.json.
Audit 2026-11-10 (round 68, r68/RESULTS.md): numbers confirmed by an independent rebuild; the list now follows daily/planbook.py (the tested
rule replayed: plan book, free slots, repeat signals ignored). Plan A rests on 53 trades in 14 years.
Stop loss for plan A (round 69, r69/RESULTS.md, the user asked for one): 36 stops tested, none improves it (the plan buys the retest of the
market low, so dips after the entry are normal; stops lock them in). More, smaller positions (8 to 20 slots at the same 50%) are not better
either. Plan A stays 5 x 10%, hold 40 sessions, no stop.
Nothing below is switched on. Live rule today: Z swing (daily -2.62 / weekly -2.08, ML >= 50%, market model > 0, market momentum
<= -1.18, profitable company), buy next open, 5% per stock, at most 5, hold 40 sessions, no stop.
Switched on 2026-11-06 at the user's request ("Yes let's switch to scanner C"): the ML score now comes from ranker C (round 58,
r58/RESULTS.md) instead of M0. The rule itself (ML >= 50% and the rest) is unchanged.

1. ML bar 50% -> 70% (round 38, r38/RESULTS.md). Passed the pre-registered rule. Per trade 2020-26: 74% win, +8.7% vs 72%, +7.6%;
   2023-26 +6.4% vs +4.6%. In the 5-position account: about the same return per year, fewer trades (29 vs 43 in 2020-26), higher win rate.
2. 12% stop order (round 39, r39/RESULTS.md). Rule answer: no stop (missed by 0.1 pt on the worst-5% trade). With it: account return
   +2.2% vs +1.7% a year and drawdown 5.2% vs 5.6% in 2020-26, but win rate 65% vs 72%, average trade +5.5% vs +7.6%.
3. Sell when stretch Z is back at 0 (round 41, r41/RESULTS.md). Not adopted (regime-dependent). 2020-26: 86% win vs 72%, worst-5%
   trade -6.0% vs -12.3%, account drawdown 4.4% vs 5.6%; 2013-19: average +12.1% vs +19.5% (sells long rebounds early).
   Suggested: show it in the scanner / signal card as an optional "low-risk exit" and track both exits live.
Related findings: further falls after the buy are not predictable from volume / candles / volatility (round 40); scale-in halves
drawdowns but lowers returns (round 41); recently (2023-26) the edge is mostly timing (buying in sell-offs), not stock choice.
Also tested afterwards (round 42, r42/RESULTS.md): buying on the first green candle (big volume / strong close) with the stop under it -
not adopted; the stop is hit in about half the trades and the wait for the candle lowers returns in 2020-26.
4. Split exit (round 43 context, r43/RESULTS.md): half of each position held 40 sessions, half sold when stretch Z is back at 0.
   Return about +2.3% of the account a year in 2013-19, 2020-26 and 2023-26 alike; ratio return / drawdown 0.45 / 0.51 / 0.85 vs
   0.55 / 0.31 / 0.26 for the live rule. The robust choice (best worst period); a mix of two tested exits, not a new discovery.
Round 43 (book rules: Connors close entry, RSI(2) entry and exits, 200-day filter; Turtle Soup; Bulkowski dead-cat; Nagel volatility;
George-Hwang 52-week low): nothing beats the live rule in both periods.
5. Position size (round 45, r45/RESULTS.md): Kelly says 5% per Z-swing position is too small. 10% positions (still at most 5):
   about double the Z swing's contribution (+5.9% / +3.6% a year in 2013-19 / 2020-26) with a worst drawdown of about -10%.
6. Idle money (round 45): the Z swing is invested only ~5% of the time. Core v2 (ML ranking + trend breakouts, in the terminal's
   Core panel) made +11% / +20% a year (2013-19 / 2020-26, Sharpe 0.91 / 1.39, worst drawdown -23% / -19%); with the Z swing on top
   +12.5% / +20.2%. A bigger decision (much more market exposure), so not switched on.
7. Buy only after TASI turns (round 47, r47/RESULTS.md): take a Z-swing signal only if the TASI proxy (equal-weight liquid stocks) has
   bounced at least 4% off its 20-day low in the last 20 sessions (after being 10%+ below its 1-year high). Passed the pre-registered
   rule and its robustness checks. Per trade 2020-26: 86% win, +11.8%, worst-5% -5.6% vs 72%, +7.7%, -11.9%; account ratio
   0.55 vs 0.25 (2013-19: 0.39 vs 0.23). Caveats: designed after seeing the first test; only 3 of 5 sell-offs with both kinds of
   trades favour it; failed in the 2005-09 US bear market (4% bounces were bear rallies). On 2026-11-02 it is ON (bounce on 10-26).
Round 47 also found: none of 14 classic TASI bottom signals (Lowry, Zweig, Desmond, Connors RSI(2), Williams VIX Fix, breadth
washouts, VIX, oil) beats simply being in the live sell-off window as a market timer.
   Note (round 49): option 7 works only as a "shadow book" - run the live rule on paper and actually buy only its trades that start
   after the turn (a stock the paper book bought before the turn stays blocked for its 40 sessions). Gating the signals instead
   (letting pre-turn signalers be bought on a later signal) is much weaker (2020-26 ratio 0.37 vs 0.34, 2023-26 worse).
   Switch added 2026-11-08 at the user's request ("put this in setting to be on and off"); then the user chose two signal sets, both ON
   ("let us keep the off setting called z score and has own signals. and the option 7 is called market returned signals ... both are on"):
   the daily list shows "Z score" (the live rule) and its own "Market returned" section (option 7). daily/settings.json.
   The daily list prints the turn window every day; the terminal's Settings has its own view switch (as the list / on / off).
8. Z swing v2 (rounds 48-50, overnight 2026-11-03): option 7 (shadow turn gate) + option 1 (ML bar 0.7) + option 4 (split exit:
   half held 40 sessions, half sold when stretch Z is back at 0), 5 slots. Passed the combination test and 10 of 12 stress variants
   (costs, slippage, a day late, nearby settings). Same size as live: 2013-19 +2.4% vs +1.8% a year, max drawdown 5.4% vs 6.4%;
   2020-26 +1.5% vs +1.5%, drawdown 3.0% vs 4.4%, 89% vs 63% winners; 2023-26 ratio 0.70 vs 0.33. The gain is mostly lower risk
   (worst sell-off -0.07% vs -2.87% of the account in 2020-26), not more return. Saudi-only: the turn gate failed the US 2018-26 check.
   Round 48: 5 x 10% (instead of 5 x 5%) is the largest size with drawdown <= 15% in both periods; more, smaller slots did not help.
9. Z touch momentum filter for Z swing (round 60, r60/RESULTS.md): take a Z-swing signal only if the stock's 120-session net
   stretch-Z touches are <= -9 (more down-touches than up). Met the pre-registered rule (2020-26 +8.7% vs +6.5% per trade; sleeve
   ratio 0.24 -> 0.34 / 0.23 -> 0.26) but failed half the stress tests and the US check. NOT recommended; listed because it passed.
Saved 2026-11-07 at the user's request ("Let's back to them later. Save them."): options 1, 7 and 8 wait for the user.
   Before deciding on option 8, re-run it with ranker C (its numbers used M0). Option 1 was re-checked with ranker C in round 62:
   sleeve ratio 0.31 / 0.25 / 0.39 vs live 0.24 / 0.23 / 0.22 (2013-19 / 2020-26 / 2023-26).
10. DONE 2026-11-09 (round 66, r66/RESULTS.md, the user's choice): Z score signals most volatile first (60-day volatility) when there are
   more signals than free slots; ML rank 50%+ stays a filter. Volatility + ML blended was tested and lost to volatility alone in every
   era. Market returned keeps the ML order. Switch: daily/settings.json "zscore_order": "volatility" or "ml".
Overnight conclusion (rounds 48-53): the split exit (option 4) is the one Z-swing change that holds across markets (better in 7 of
10 market-eras: Saudi, US, India, GCC). v2's turn gate is strong in Saudi (both periods, stress-tested) but helps in only 5 of 10
market-eras elsewhere, so treat it as a Saudi-specific choice for lower risk. Size: 5 x 10% keeps drawdown under 15%.
