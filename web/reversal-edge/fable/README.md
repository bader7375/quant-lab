# Reversal Edge, the Fable edition

Built next to the live system. Nothing here changes what is traded: `daily/settings.json`, the live terminal and the three
scheduled tasks are untouched.

## What is here
| file | what it does |
|---|---|
| `VISION.md` | the one-page vision and the ranked bets |
| `REPORT.md` | the short report: before/after by period, what is ready, the open question |
| `engine.py` | the sell-off book as a pure function of a price panel, for any market (an exact copy of `research/daily/planbook.py` on Saudi data; `research/r71/repro71.py` checks that) |
| `saudi.py` | loads the Saudi panel from the live work folder |
| `swing.py`, `swingbook.py` | the swing account, day by day, for any market: crosses into the buy zone, one buy a day, sale when the stretch is gone. Optional switches (round 79) are off by default |
| `swingrule.py` | **the Fable swing rule** with its tested values, in one place for the export, the brief, the terminal and the tests |
| `rebound.py`, `rebound_model.json` | **Rebound Edge**, the indicator (round 80): for a stretched stock, the expected result of a buy at the next open, with the share of wins, the dip, the sessions and a cone. The formula was fitted on other markets only |
| `rebound40_model.json`, `holdedge40_model.json` | both indicators rebuilt for the live plan's own sale, a fixed 40-session hold (round 83): the live daily list's Rebound Edge and Hold Edge columns, and the Hold Edge on the Live and Ladder positions |
| `holdedge.py`, `holdedge_model.json` | **Hold Edge**, the second indicator (round 82): for an open trade, what the rest of the trade is worth from today's close, with how many in 100 were sold higher, the further dip and the sessions to the sale |
| `make_daily_model.py` | writes the small table the live daily list uses for its Rebound Edge column |
| `book.py` | the ladder rule (and the live rule) replayed to any close |
| `export.py` | the daily export: weather, orders, the three books, the scanner, chart documents, the edge map, ranges, the scorecard |
| `brief.py` | the daily brief in plain sentences, written from that export |
| `strategies.py` | **the strategy book** (2026-12-14): every strategy you can follow (Strategy A, Bader strategy, Market returned, the ladder, the swing, the round 92-94 research rules), every buy signal it gave since 2013 (2004 for price-only ones), bought or skipped and why, what each signal did under the strategy's own sale rule, its account and its book at the last close |
| `strategies_us.py` | **the US strategy book** (2026-12-15): the four US rules of round 98 (the US swing, Bollinger reversion, the 2-day RSI dip, the swing plus calm dips), every buy signal since 2001, bought or skipped and why, what each did under the rule's own sale, its account and its book at the last close. It checks that it reproduces round 98 and the US view |
| `strategies_short.py` | **the Saudi short book** (2026-12-16): the short reversal rules, held days not weeks, with their signals since 2013 (2004-12 from the library), results and book. Rounds 100-101's two rules failed their tests (research); two 10-session relief-day rules are watch-only from 17 Dec 2026 (rounds 102-103), with a watch period that counts trades so far. It checks that it reproduces the rounds |
| `trendbook.py` | **Trend in profitable companies** (round 104, 2026-12-17) for the strategy book: the tested rule (`research/r104`) replayed on the live panel with the tested engine and the live dividend record; every buy since 2013 and the first day of each run of new highs it skipped; it checks that it reproduces round 104's trades. With `ml=0.5` it is round 105's version, buying only signals the stock ranker puts at 50%+ ("Trend in profitable companies + stock ranker", doc `fable/s_trendR`, checked against round 105's trades) |
| `leaders.py` | **the Leaders** (round 106, 2026-12-23): the calm-weather engine, exactly as frozen in `research/r106/PREREG.md`, and the account that runs several engines side by side |
| `leadersbook.py` | the Leaders as a book you can follow: the orders for the next open, the test's trades and the terminal's `lab/leaders` document. `python3 leadersbook.py check` proves that following the daily orders gives exactly the tested trades |
| `rebound100.py`, `us100_symbols.json` | **Rebound 100** (rounds 109 and 111, 2026-12-24), US reversals on paper: `fetch` (asks Yahoo's public lists for newly heavily traded shares, then prices of about 1,080 US-listed shares, half a minute), `list` (tonight's weather, the 100 most traded shares, the orders for the next New York open, the paper account at three sizes; carried forward from the stored document, so what was said stays said), `show` (the same in plain words) and `replay` (from scratch, to check). Run evening by evening it gives exactly the tested trades (`research/r111/checkpaper111.py`) |
| `reboundbook.py` | the Rebound screen's picture book, made once from the tested accounts: 55 years, 99 mixes with the Saudi plan, crash numbers, the last 60 trades with their price paths (`lab/rebound`) |
| `short_page.py` | **Saudi short on the Stocks page** (2026-12-27): where past trades of a short rule stood on each evening, and the outcomes of rounds 146-150, written into `terminal/src/js/495-ssnumbers.js` |
| `usopt.py` | **US options** (rounds 136-137, 2026-12-25): makes `lab/usopt`, the standing part of the third class on Stocks: the frozen forecast of how far a US share will move, and the days on which each company reported |
| `usiv.py` | **The evening option prices** for the better US options forecast (`lab/usiv`, 2026-12-27). Ready and checked against the research code, but no task calls it: it waits for the user's yes (PENDING 34). Its test: `test_usiv.py` (nine checks with made-up prices, no download) |
| `january.py`, `january_proof.json`, `test_january.py` | **the January rebound** (rounds 123 and 125, 2026-12-25), not started: `fetch` (prices and worths of 572 US closed-end funds), `list` (the 40 funds for this winter and `lab/january`), `show`; the proof numbers come from `research/r123/doc123.py`. `python3 test_january.py` (27 checks), `test_january.py replay` (every past winter rebuilt day by day) |
| `discount.py`, `test_discount.py` | **the discount rebound** (round 114), not started: the nightly list of the learned score, and the document `lab/discount` |
| `footprints.py` | **the volumes behind the VWAP picture and the footprints of big money** (round 151, 2026-12-31): `fetch`, `make` (writes `lab/vol`), `check` (the same numbers as the research code). No task calls it: it waits for the user's yes (PENDING 35) |
| `books.py` | the document `lab/books`: 100 books, one lesson each, and what our own tests say. It writes nothing when one of our numbers does not stand in the results of its round |
| `terminal/tests/` | **every browser test of the page in one command**: `sh terminal/tests/run.sh <store>`; `crop.cjs` takes pictures of any screen |
| `ideas.py` | the document `lab/ideas` for Proof > Ideas: every idea since 24 December 2026, where each one stopped, the 19 cards of the research team and the boss's verdict, the learned scores, the yearly payout climb. It writes nothing when a number in its text does not stand in the results of its round |
| `morning.py`, `schedule_prompt_morning.txt` | **the morning update** (2026-12-24; Monday to Saturday 07:20 Riyadh, silent): Rebound 100's paper list, the copy of your positions, and the status the page shows |
| `daily_end.py`, `schedule_prompt.txt`, `schedule_prompt_old.txt` | the 16:55 refresh: its last step (positions, check against the live list, status), its new silent text, and the text that is stored until you have it changed |
| `updatelog.py`, `test_daily.py` | the small status document each run leaves for the page, and the checks of both daily updates (`python3 test_daily.py`) |
| `plan_now.py` | builds `plan/now` (your real positions on Today) from a saved copy of the live list, read only, and compares the orders; used by both daily updates |
| `fundamentals.py` | **company figures** (2026-12-17): Yahoo's accounts for every Saudi stock (last 4 years, last 5 quarters, last 12 months), with prices and dividends; builds `fin_table.json` (the terminal's `fable/fin`: Scanner, Company figures, and the company card on the Chart) and `financials.xlsx` (inputs in blue, ratios as formulas). Accounts are fetched again when older than 6 days |
| `bookparts.py` | the parts both strategy books share: numbers by period, the flat signal list, the pick evidence, the weekly curve, the calendar years |
| `run.sh` | export + brief + strategy book, after the live pipeline has refreshed the data |
| `run_us.sh` | the US 200: Yahoo prices, the US documents and the US strategy book |
| `pick.py` | research only (rounds 95-97): the learned pick score's events, the features known at the close (with Bollinger and range measures from round 97), swing-trade and reversal outcomes, yearly walk-forward models. Nothing beat "most volatile first" or volatility alone, so nothing daily uses it |
| `upload_plan.py`, `check_live.py`, `daily_note.py` | the daily refresh: which documents to write (and which to skip), the check against your live list, the reply's table |
| `store_from_list.py` | the daily refresh (2026-12-23): turns a saved `db_list` / `db_query` file into the store folder `upload_plan.py` reads |
| `terminal/reversal-edge-fable.html` | the phone terminal (a Claude artifact): https://claude.ai/artifact/ToMGcTrUag47xRoF1jEZv7 . Built from `terminal/src/`; do not edit it by hand |
| `../pine/fable_swing.pine`, `../pine/fable_ladder.pine` | TradingView: market weather behind the price, the buys and sales of each rule, the buy-line and sell-level prices |
| `../pine/rebound_edge.pine` | TradingView: the Rebound Edge pane, its table and its cone. Written by `pine/make_rebound_edge.py` from the model file |
| `../pine/hold_edge.pine` | TradingView: the Hold Edge line and table for a trade whose buy date you give. Written by `pine/make_hold_edge.py` |

Research: `research/r151` (VWAP rules and the yearly re-choice, walk-forward; the footprints), `r152` (the habits of every Saudi share, official market makers), `r153` (eleven rules from books), `r154` (VWAP lines inside Strategy A: waiting, a stop, taking the gain early), all 2026-12-31; `research/r71` (reproduce, no look-ahead, ranges, gate test), `r72` (24 other markets), `r73` (the ladder on Saudi), `r74`
(entry timing), `r75` (the idle-money assumption), `r76` (anatomy of a buy-zone cross), `r77` (the swing chosen abroad: stopped at
the Saudi design gate), `r78` (the Fable swing: confirmed against the live rule), `r79` (36 changes to the swing: none adopted), `r80` (Rebound Edge: tested, verdict descriptive), `r81` (the swing with and without Rebound Edge: no rule that uses it is better), `r82` (Hold Edge: descriptive, not an exit rule; the stop question), `r83` (both indicators for the live plan's 40-session hold: descriptive; in the live list), `r84` (the 200 US stocks with the most options activity: the swing, the live plan's shape and both indicators, description only), `r92` to `r96` (old years, more signals, the pick score), `r97` (Reversal Odds from volatility: no indicator), `r98` (a US strategy: the Bollinger rule failed; the US swing stays), `r99` (patient capital for A, Bader, Swing 3 a day: nothing found), `r100`-`r101` (Saudi short: the calm-day shock bounce and the relief day, both failed in 2023-26), `r102`-`r103` (the 10-session relief day, watch-only, and a version for shallower markets chosen on 2004-19), `r104` (trend in profitable companies: passed), `r105` (the same with the stock ranker: passed; the market model cannot steer the money), `r106` (one engine for each weather: the Leaders in calm weather next to Strategy A in storms; all seven tests passed, on paper only, and the trend book with the ranker stays the first candidate), `r107` (rebound on 700 US shares and 39 countries: the trades make money, the falls are too deep; not passed), `r108` (the 100 most traded US shares, back to 1980: not passed, October 1987), `r109` (**Rebound 100**: the same with at most 8 places in calm weather; passed on US 1972-79 and eleven countries 1997-2000; on paper from 24 December 2026), `r110` (a third pot in other countries: not passed, the plan stays at two pots), `r111` (Rebound 100 on the complete list of US shares: all eight lines hold, a little less growth). Each has PREREG.md written before its run and RESULTS.md.

## The three rules side by side
| | live (plan Z, what you trade) | **the Fable swing (on paper)** | the ladder (on paper) |
|---|---|---|---|
| entry | first close at stretch Z -2.62 or lower, or a first weekly close at -2.08 | **first close at stretch Z -2.5 or lower (the cross into the buy zone)**, daily only | as live |
| gates | ML rank 50%+, market model positive, market momentum -1.18 or lower, liquid, not loss-making | the same | the same |
| buys on one day | up to 5 | **one** (the most volatile) | one |
| positions | 5 of 5% | **12 of 2.1%**, 4.2% when market momentum is -2.53 or lower | as the swing |
| most the account holds | 25% | 50% | 50% |
| exit | 40 sessions, no stop | **the open after the first close with stretch Z at 0 or higher**, or 40 sessions; no stop | 40 sessions, no stop |
| the same stock again | after its 40 sessions | on a new cross after the sale | after its 40 sessions |
| trades since 2013, winners, average, held | 66, 70%, +8.6%, 40 sessions | **92, 83%, +10.1%, 24 sessions** | 86, 78%, +13.8%, 40 sessions |

## Rebound Edge, the indicator
| | |
|---|---|
| what it reads | a liquid stock whose stretch Z closed at -1.5 or lower |
| what it says | the average net result of buying at the next open and selling when the stretch Z is back at 0 (or after 40 sessions), in past cases with the same market momentum and stretch |
| formula for Saudi | edge % = -4.96 - 1.21 x Z - 2.14 x M - 0.075 x Z x M, + 3.21 when the stock passes the gates (Z = stretch Z, M = market momentum) |
| with it | profit in 100, typical sessions, the typical dip and the 1-in-10 dip (from the stock's own volatility), a cone |
| zones | weak below +0.2%, strong from +4.7% |
| tested | 23 other markets out-of-market; Saudi 2013-19 with no Saudi data in the formula; Saudi 2020-26 opened once |
| verdict | **descriptive**: it separates good setups from bad ones in every test (Saudi 2020-26: top third +8.9% a trade, bottom third -2.4%) and ranks them no better than market momentum alone |
| not | a filter for the swing's signals, or a new source of edge |

## Hold Edge, the second indicator
| | |
|---|---|
| what it reads | a trade you already hold (bought after a close at stretch Z -1.5 or lower), at any close before its sale |
| what it says | the average result of the rest of the trade, from this close to the sale, in past trades with the same stretch Z now, market momentum now and sessions left |
| formula for Saudi | hold edge % = -4.23 - 0.59 x Z - 1.22 x M + 0.109 x Z x M + 1.67 x L - 0.55 x Z x L, + 2.58 when the stock passes the gates (L = sessions left / 40) |
| with it | how many in 100 were sold above today's close, the typical further dip, the sessions to the sale, and whether the path so far is normal |
| verdict | **descriptive, and not an exit rule**: it separates in every test (Saudi 2020-26: top third +7.3% for the rest of the trade, bottom third -0.9%); selling when it turned negative made the account worse |
| what it settles | the stop question: trades that were down 10% or more after 5 or 10 sessions went on to make +6% to +16% from there, in both periods |

## The terminal
Rebuilt on 2026-12-23 (your request: "upgrade it, like everything inside, from the chart and visuals until the strategy").
One page, five screens, made for the phone, light and dark. The source is in `terminal/src/` (one style sheet, one script part per screen);
`python3 terminal/src/build.py` writes the page that is published, `terminal/reversal-edge-fable.html`. The page of before is in git
(commit `5e0b868`).
- **Today**: one sentence for tomorrow's open from your live plan (Strategy A), over a picture of the market's last 380 sessions as
  a dune under its weather. Then your real positions (from `plan/now`, see below) with the day of 40 each one is on, how they
  compare with 483 past storm buys, the prices that would make a stock a buy at the next close, which engine works in this weather,
  this storm so far, the US in three lines, and your account size (kept on the device only).
- **Stocks**: a map of every stock (stretch against the stock model's score, your plan's buy corner marked), blocks by size, a list, and the
  companies with one figure at a time as a strip per sector. Saudi or US 200. The map was rebuilt on 2026-12-24 (round 112):
  - **the ground**: the colour under a stock is what stocks in the same place did next, against the average stock, over 8 weeks. Painted only where 2004-12, 2013-19 and
    2020-26 agree, and only in a weather that beats luck. A question mark means it has not worked since 2023;
  - **the way back**: a slider to any day of the last year, with what came next (a replay until 24 December 2026, a real test after it);
  - under the stock you tap: the ground it stands on, its ten look-alikes, a scale with the six facts that held, and a check-up of the company's last four yearly accounts;
  - **the report card** marks the colours and the scale week by week. Grey bars are weeks that helped to make the recipe; blue bars, from the end of February 2027, are the real test;
  - everything that was tested and what fell off. Source: `41-weights.js` (written by `research/r112/page112.py`, never by hand), `42-ground.js`, `43-scale.js`, `44-blocks.js`, `45-card.js`.
  - **the US side** (2026-12-25, rounds 131-135) shows which shares the frozen rebound rule favours tonight: the marked area, the price that would make a share a favourite, what to do with the running ones, any evening of the last year and what came
    next, the proof by years, and the five scores that were dropped. Worked out in the page from the daily prices. Source: `46-usnumbers.js` (written by `research/r135/page135.py`, never by hand), `47-usfacts.js`, `48-usmap.js`; test: `terminal/src/test_usmap.py`.
- **Stocks > Saudi short** (`#stocks-short`, 2026-12-27, rounds 100-103 and 146-150): rules that hold a Saudi share for days. What to do tomorrow (nothing with real money: no short rule has passed), what the rule on trial does on paper, which close would wake it, every trade since 2004, the proof by years, and the tested ideas with practice against exam
  years, the week after free shares, and what shares do around the day they join an index. Source: `495-ssnumbers.js` (written by `fable/short_page.py`, never by hand), `496-ssview.js`; check: `python3 terminal/src/test_short.py <store>`.
- **New in US options on 2026-12-27** (rounds 144-145): the joined forecast (half formula, half option prices, document `lab/usiv`), two numbers on every card (usual, and when the whole market fell hard), a hundred endings as dots, what stopping earlier costs, the money map, the gap line, the months in which many promises broke
  together, and the tab "My risk" for a whole list of promises. Source: `497-usornumbers.js` (written by `research/r144/page144.py numbers`), `498-usorisk.js`, `499-usoland.js`; checks: `python3 terminal/src/test_usorisk.py [store]`, `research/r144/page144.py check <store> <empty folder>`.
- **Stocks > US options** (`#stocks-options`, 2026-12-25, rounds 136-143): you choose a percentage and a last day; the page shows which US shares will most likely not fall (sell puts) or not rise (sell calls) further, how sure that is
  (the lowest figure that ever came true, and the worst year), what the promise should pay at least, and what you end up with in dollars. "Does it work?" answers two questions: can the size of the moves be forecast (yes, month by month since 1994) and does selling pay (no, 2020-26 at real option prices). Source: `49-usopt.js`, `491-usonumbers.js`
  (written by `research/r136/page136.py`, `r137/page137.py` and `r143/page143.py`, never by hand), `492-usoview.js`, `493-usomoney.js`; check: `python3 terminal/src/test_usopt.py`.
  "What earns?" (`494-usoearn.js`) puts the nine ways of rounds 137 to 143 on one map (growth against worst fall, with the line of the S&P 500), says why each was not kept, shows what earned instead, and turns the forecast into an amount: how much of a share you could hold so that a bad month costs you no more than you chose.
- **Chart**: candles on a canvas: drag, pinch, tap a day. Four ready views (Simple, Storm plan, Trend, All) and 16 layers you can
  switch by hand. A slider tries a close for tomorrow and says what your plan would do. Below: the verdict, what matters most in
  order, the rest of the trade, the company, and what each rule did in this stock. Full screen, also sideways.
- **Strategies**: every rule on one map (growth against its worst fall), one line each in the list, and per rule a **film** of its
  account and trades since 2013 that you can play, scrub or start at any storm. "Give the calm weather a job" mixes Strategy A with
  a second engine at any share from 0 to 75%. "Work with this one" saves a bookmark (`prefs/choice`, `prefs/choice_us`,
  `prefs/choice_short`); it changes nothing in your live list.
- **Proof**: the evidence as questions with an answer and a picture: Strategy A storm by storm, practice years against exam years,
  why it buys only in storms, other countries, what is not proven; this storm against the 17 before it; the stop question, position
  size, the 36 changes that were tested; and the record of every evening. Old links (`#scanner`, `#books`, `#research`) still work.

- **Rebound 100** (`#rebound`, opened from the card on Strategies; 2026-12-24): US reversals. Three sizes, 55 years against the S&P 500, a slider that
  turns "how deep a fall could you sit through?" into a tested mix of your Saudi plan and Rebound 100, the bad times to be ready for, its paper list
  for the next New York open, its last 60 trades one by one, every year, its exam and the two rounds that failed before it, and a fee check for
  your own broker. Source: `terminal/src/js/80-rebound.js`.
- **The January rebound** (`#january`, 2026-12-25): the year as a clock, 21 winters one by one, what it adds to your plan at any share, the list for the next window with a fee check for 40 funds or two orders, its exam and what can go
  wrong. A card on Today shows it when the window is near. Source: `83-january.js`.
- **The discount rebound** (`#discount`): how a fund and its worth drift apart, the learned score, its trades and its failed line. Source: `82-discount.js`.
- **Build your account** (`#account`): your plan and five tested parts, each on or off, with growth, worst fall, year by year and what you would have to do. 176 accounts, all computed in `research/r124`. Source: `84-account.js`.
- **Proof > Ideas** (`#proof-ideas`): every idea since the night of 24 December 2026 as drops that fall through three sieves, the 19 cards of the research team and its boss on five piles, what the learned scores could do, the yearly payout climb, lessons and mistakes. Source: `75-ideas.js`.

These documents are extra in the terminal's database. All are optional; the page says so when one is missing:
- `lab/january` (`january.py list`), `lab/discount` (`discount.py`), `lab/whole` (`research/r124/account124.py`) and `lab/ideas` (`ideas.py`): written by hand after the night of 24 December 2026; nothing renews them by itself.
- `lab/usiv` (`research/r144/page144.py iv`, 2026-12-27): what option prices expect for 115 US shares. Written by hand; five sessions later the page goes back to the formula alone.
- `lab/rebound` (made by `reboundbook.py`, changes only with the research) and `lab/rebpaper` (made by `rebound100.py`, nothing renews it by itself yet).
- `lab/accounts` (made by `research/r112/accounts_doc.py`): four yearly accounts and eight checks per company for the map. It changes once a year, when new yearly accounts are out.
- `plan/now`: your real positions and the day they were checked, copied by hand from your decision log. Today shows them, and says
  how old the copy is. The daily refresh does not write it yet (a decision for you).
- `lab/leaders`: the Leaders' paper book and round 106's results, for the Strategies screen (its film, its signals, the mixer) and the
  Proof screen (the seven tests). Written by `leadersbook.py`; the words of the Proof screen come from `research/r106/labtext106.py`. The
  daily refresh does not write it yet either (the same decision). The Leaders hold nothing in a storm, so nothing is lost meanwhile.

**US 200** (round 84, on paper, for watching): a Saudi | US 200 switch on Stocks, the Chart and Strategies shows the 200 US-listed stocks with
the most options activity (Yahoo's option screeners, 2026-11-24: NVDA, INTC, AAPL, TSLA ...). Same swing rule, price-only (the US has
no ML rank, market model or company-accounts check), the US weather from the equal-weight average of the 183 stocks with 3+ years of
prices; stocks with less history are shown and marked new, never bought. Today has three lines on the US.
Nothing in the US view is traded. Rebound Edge and Hold Edge there use formulas fitted on 23 markets outside the US (`fable/us_model.json`).

## How the terminal gets its data
The terminal reads from its own database: `fable/latest` (the export), `chart/market` and `chart/c0` ... `chart/c13` (380 sessions
of candles, lines and trades for 12 stocks each), and `days/<close date>` (a small record of what the list said that day, never rewritten). The strategy book is `fable/s_index`
and `fable/s_<strategy>` (`fable/s_<strategy>_old` for 2004-2012), written as one set with the Saudi upload; your choice is `prefs/choice`.
The US view reads `us/latest`, `uschart/market` and `uschart/c0` ... `uschart/c19` (10 stocks each); the US strategy book is
`us/s_index`, `us/s_<rule>` and `us/s_<rule>_old`, written as one set with the US upload (`strategies_us.py`).
- **Morning update** (since 2026-12-24, your words: "on artifact only no need to write anything in the chat"): one scheduled task, Monday to
  Saturday at 07:20 Riyadh, before the Saudi open. It writes `lab/rebpaper`, `plan/now` and `lab/st_rebound`, and says nothing in the chat.
- **Daily refresh** (since 2026-12-04, your yes: "Yes refresh by themselves each day"): one scheduled task, every day at 16:55
  Riyadh, in the Fable research session with its own work folder (not the live session). It takes this folder from the branch,
  runs its own copy of the live pipeline, `run.sh` and `run_us.sh`, uploads only a market whose close moved (`upload_plan.py`),
  checks this view's copy of your live plan against your live list (`check_live.py`, read only), and replies with a short table
  (`daily_note.py`). The three live tasks are unchanged. The task text, timing and cost are in `SCHEDULE.md`.
- From mid-March to early November (US summer time) the New York open is 16:30 Riyadh, so the US list arrives after the open
  and says so. The US book is a replay on paper; its trades do not depend on when the list is read.

## Running it by hand
```
sh web/reversal-edge/research/daily/bootstrap.sh <work folder>     # once, about 35 minutes
sh <work folder>/daily/run.sh                                        # the live pipeline's refresh (about 6-10 minutes)
sh web/reversal-edge/fable/run.sh <work folder>                      # export + brief + strategy book
sh web/reversal-edge/fable/run_us.sh <work folder>                   # the US 200: Yahoo prices + the US documents + the US strategy book (about 2 minutes)
```
Research scripts take the work folder from `RE_WORK`, e.g. `RE_WORK=<work folder> python3 research/r73/r73.py`.

## Checks you can rerun
```
RE_WORK=<work folder> python3 research/r78/r78.py confirm        # the swing against the live rule and the ladder, ranges, stress, cut-data check
RE_WORK=<work folder> python3 research/r78/replay78.py           # following the daily orders reproduces the tested trades (3,351 days: exact)
RE_WORK=<work folder> python3 pine/check_fable_swing.py          # the TradingView script's logic against the tested book
RE_WORK=<work folder> python3 research/r80/trunc80.py            # Rebound Edge uses no future data (30 past closes)
RE_WORK=<work folder> python3 pine/check_rebound_edge.py         # the TradingView script's arithmetic against the product
RE_WORK=<work folder> python3 research/r82/trunc82.py            # Hold Edge uses no future data (30 past closes)
RE_WORK=<work folder> python3 research/r83/trunc83.py            # the 40-session versions use no future data
RE_WORK=<work folder> python3 pine/check_hold_edge.py            # the Hold Edge script's arithmetic against the product
RE_WORK=<work folder> python3 research/r84/r84_nocut.py          # the US 200 tests the US view replays (export_us.py checks it reproduces them)
RE_WORK=<work folder> python3 fable/rebound100.py fetch && RE_WORK=<work folder> python3 fable/rebound100.py list      # Rebound 100's list for the next New York open
RE_WORK=<work folder> python3 fable/january.py fetch && RE_WORK=<work folder> python3 fable/january.py list      # the January rebound's list (final once the worths of the signal evening are out)
python3 fable/test_january.py; python3 fable/test_discount.py; python3 fable/ideas.py                       # the checks of the night's three tools
RE_WORK=<work folder> R112_OPEN=1 python3 research/r112/trunc112.py sa 2022-06-30      # the map's facts use no future data (any cut date; also: us, sa_old)
RE_WORK=<work folder> R112_OPEN=1 python3 research/r112/luck112.py          # how many painted patches luck alone would give
RE_WORK=<work folder> python3 research/r98/r98.py after           # the four US rules: calendar years, stress, and the cut-data check (no future data)
```

## Known limits
- The swing trades about 7 times a year, and almost only in sell-off years (2023: none). The edge is in sell-offs; crosses in calm
  weather have none in Saudi (round 76).
- The buy line -2.5 sits at the shallow edge of what works: -2.25 failed the stress test (drawdown 8.0%). Two buys a day failed too.
- 2020-26 was not a blind test for the swing's exit: earlier rounds had already reported that selling at stretch Z 0 held up there.
- The price panel holds only stocks listed today (survivorship bias).
- US 200: the list is today's options favourites, so every US number is flattered by the choice; the swing there lost money in 2001-09
  and one US stock can lose 40-70% in a few sessions (worst US swing trade -72%). Yahoo sometimes leaves a day empty (SNDK has had
  no bars since 19 Nov 2026): such a stock drops out of the scanner until Yahoo fills it.
- Yahoo can also drop a stock's past. On 3 Dec 2026 it returned one day for PSNL (2 Dec, no volume) and the refresh overwrote the
  stored history before this was caught; there was no other copy. PSNL is out of the US view (182 tested stocks, not 183) until
  Yahoo serves its history again. The replay still gives exactly round 84's trades (same count, win rate, average and worst trade in
  every period). fetch_us.py now keeps the stored file whenever Yahoo's history is much shorter or starts later, and says so.
- A fresh refit of the ML ranker and the market model moves the yearly figures by about 0.2 point and can change a few past
  signals (round 71). The `days/` record exists so that what you were told on a day stays what it was.
- The market model is refit every day, so a past signal that sat on its line can flip between two daily runs (round 71,
  addendum). `export.py` keeps `ledger.json` in the work folder: a buy it listed stays in the book until its sale, with a note in
  the brief if the replay stops showing it.
- Yahoo sometimes serves the last session's daily bar empty for some hours. The export marks the picture as old when the newest
  close is not the last session.
- `pine/hold_edge.pine`, `pine/rebound_edge.pine`, `pine/fable_swing.pine` and `pine/fable_ladder.pine` were written from the scanner's formulas and the existing scripts; they have
  not been compiled on TradingView from this session. Their logic is checked in Python, their syntax is not.
