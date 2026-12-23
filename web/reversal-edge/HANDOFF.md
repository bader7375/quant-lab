# Handoff: Reversal Edge, the Fable edition (written 2026-12-23)

For a new conversation. It holds what is needed to carry on the work, not the story of how we got here. Every fact comes from
the repo files or from the 2026-12-23 run. Repo `bader7375/quant-lab`, branch `claude/bold-hamilton-txnvqu` (not merged to
main), folder `web/reversal-edge/`.

To start: "Read web/reversal-edge/HANDOFF.md on branch claude/bold-hamilton-txnvqu of bader7375/quant-lab, then carry on from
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
| 12 | **Trend in profitable companies** (round 104) and its **+ stock ranker** version (round 105) are in the book as research, not traded | 2026-12-17 | Both passed every registered test; trading them needs the user's yes (decision 5 in section 4) |
| 13 | **Rebound Edge** and **Hold Edge** (and their 40-session versions) are descriptive indicators only, never filters or exits | rounds 80-83; "Add it as indicator only" (2026-11-14, a Rebound Edge column in the live list) | They tell good setups from bad ones, but no rule using them beat the plain rule, and selling on Hold Edge made the account worse |
| 14 | **No stop losses** | rounds 39, 63, 69, 82 | Every stop tested made results worse; trades down 10% or more after 5-10 sessions still made +6% to +16% from there |
| 15 | Buy at the **10:00 open** | round 74 | Buying at the close or with limit orders did not beat it |
| 16 | **Company figures**, a **decision card** for every Saudi stock, and the card's items **ranked by weight** | 2026-12-17 to 12-20; "But i have zero knowledge in financial." | Plain decision help. The weights come from tested evidence; figures that were never tested get weight 1, "For understanding only (never tested)" |
| 17 | **Yahoo only** for data | the brief | "The exchange's own site and MarketScreener block automated access. Don't try to get around that." |
| 18 | The old years **2004-12** come from the user's uploaded Tadawul file (`research/tadawul/library`) | 2026-12-13, "yes. yes" | A second era for design checks, never looked at before |
| 19 | Round numbers **92 and up** on this branch | 2026-12-13 | The live branch used 85-91, and it has its own, different `r71` and `r72` |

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
- The market-turn window, which failed in the US.

**Fable rounds (71-105):**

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
  - Rounds `research/r71` to `r105` each have a PREREG.md and a RESULTS.md.
  - The open decisions are in `research/PENDING.md` (items 22-26 are the newest).
  - The report is `fable/REPORT.md`.
- **Fable terminal:** https://claude.ai/artifact/ToMGcTrUag47xRoF1jEZv7 (slug `d9064f55-4724-483e-98d4-ee4f318271b0`).
  - Its page is version `1797880293-f4e5`, published from `fable/terminal/reversal-edge-fable.html` as of commit 21a096a
    (2026-12-21). Republish it with the claude-artifacts publish tools and that version as the base.
  - Views: Today; Scanner (Signals | Company figures); Chart (decision card, ranker and strength panes, trend lines, company card);
    Books; Strategies (Saudi | US 200 | Saudi short); Research.
- **Its database, refreshed 2026-12-23:**
  - Saudi to the Wed 23 Dec close; US 200 to the Mon 21 Dec New York close.
  - Saudi versions after that upload:
    - `fable/latest` 27, `fable/s_<strategy>` 11, `fable/s_index` 13, `fable/s_trend` 7, `fable/s_trendR` 6;
    - `fable/s_short_*` 8, `fable/fin` 6;
    - `chart/c0`-`c11` 19 (the charts fit in 12 parts now, and `c12` was deleted), `chart/market` 18;
    - `days/2026-12-23` 1.
  - US versions: `us/latest` 15, `us/s_*` 5, `uschart/c0`-`c19` 14, `uschart/market` 14.
  - Always re-read the versions from a listing before writing.
- **The 23 Dec close:**
  - Weather: deep storm (market momentum -2.75). The market model is positive (+0.57%), and the market is 24.6% below its high.
  - No buy or sale in any book.
  - Paper holdings:
    - Fable swing: 4001.
    - Ladder: 4001, 6004, 4031.
    - The Fable view's copy of the live plan: 4001, 6004, 4031. It still runs the Bader settings (decision 2 below).
    - US 200 swing: NVDA, VALE, UNH, IREN, BIDU, ASST, USAR, IBRX.
    - The trend books hold nothing (storm).
- **The checks at the 23 Dec close:**
  - **Round 84 (US):** reproduces: yes.
  - **Trend book against round 104:** NO, 28 of 704 trades differ.
    - All of them are in June 2019: today's replay finds one extra storm day, at the 16 June 2019 close.
    - 2020-26 is untouched; 2013-26 reads +10.0% a year against +9.9%, worst fall 22.4%.
  - **Trend + ranker against round 105:** NO, 11 of 598 trades differ (the same June 2019 change, plus April 2013 and July 2014,
    which come from the ranker being retrained every day).
  - **Short book, calm rule, 2013-19:** +2.38% a year / 3.47% worst fall now, against +2.46% / 3.47% when tested.
  - **Live list check:** DIFFERENT (live list 4001, 6010; Fable view 4001, 4031, 6004).

### The daily refresh
- **The task:** "Fable terminal daily refresh", `trig_0185ZmQTugceaDDzcWC8kdoH`, `CRON_TZ=Asia/Riyadh 55 16 * * *`, enabled.
  - It fires into **this old session** (`session_011MmfTempytdeRhvZDjssPo`); the next run is 2026-12-24 13:55 UTC.
  - Its text is in `fable/schedule_prompt.txt` and `fable/SCHEDULE.md`.
- **Its stored text is out of date in two ways:**
  - It names a scratch folder that no longer exists (`/tmp/claude-0/-home-user-quant-lab/f0f8c79e-26db-59ba-95a3-dfe439cc86ad/scratchpad`).
    The runs use `/tmp/claude-0/s/196168043375/scratchpad` instead.
  - It names the `ArtifactData` tool, which is gone.
  - Changing the text needs the user's yes.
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
- **Do not run a second refresh from a new session while the task still fires here.** Both would write the same documents.
  Moving the task (its session, folder and tool text) needs the user's yes.

### Data and the work folder
- **The work folder (`$S/work`, 1.1 GB: daily/, edge26/, ml26/, tadawul/, r27/ ...) exists only in this session's scratch folder.**
  - A new session rebuilds it with `sh web/reversal-edge/research/daily/bootstrap.sh <scratch folder>/work`. That takes about
    35 minutes and downloads the Yahoo history.
  - Reproduce the numbers before changing anything.
- **The frozen research data exist only in that folder:**
  - `r100_snapshot.pkl`: 72 MB, the live panel at the 2026-12-16 close, sha256 starting `b1bb275521cf0a8b`.
  - `r104/r104_div.pkl`: the dividend record of 2026-12-17 (last ex-date 2026-12-10), sha256 starting `8ff6b32ccb5f8f95`.
  - `r99_snapshot.pkl`.
- **A new session cannot get those files.**
  - `research/r100/r100data.py` `snapshot()` makes a new frozen panel. It will differ a little, because Yahoo revises the past.
  - The committed trade lists stay the yardstick: `research/r104/r104_trades.json` (704 trades) and
    `research/r105/r105_trades.json` (598).
- **Terminal tests used Playwright harnesses** that fill the page's database with the work folder's JSON. They are scratch only,
  not in the repo.

### Open decisions (each needs the user's yes; nothing changes without it)
1. **The ledger:** show a past signal that appears late in the replay as a note, not as a holding. This removes the extra 6004
   and 4031 from the Fable view's copy.
2. **The Fable view's copy of the live plan:** switch it from the Bader settings to Strategy A. The work folder's
   `daily/settings.json` is a copy set to plan Z at 5%; it is not the live file.
3. **The scheduled task:** update its text (folder and tools), or move it to a new session.
4. **Freeze past gate readings in the replays,** so the daily refit cannot change past signals.
5. **The trend book** (PENDING 25-26): trade it next to Strategy A with 10% or 25% of the account, with or without the stock
   ranker, or keep it on paper.
6. **Older, still open:**
   - a narrow round on A and Bader with 36 positions of 1%, judged on 2020-26 (PENDING 22);
   - spacing buys 3 sessions apart (the advice is to close it with a no);
   - options 1, 7 and 8, saved on 2026-11-07.

### The next step
**For the user:** answer decision 5, then decisions 1-4, with a plain yes or no.

**For a new session, in this order:**
1. **Read** this file, then:
   - `FABLE_PROMPT.md` (the brief);
   - `fable/README.md`;
   - `research/PENDING.md`;
   - `fable/REPORT.md`;
   - `research/r104/RESULTS.md` and `research/r105/RESULTS.md`.
2. **Work on branch `claude/bold-hamilton-txnvqu`**, because the daily task takes its code from it. New research goes in
   `research/r106` onward.
3. **Rebuild a work folder and reproduce first:** `planbook.py`'s live numbers, and the trend book's 704 trades (expect the June
   2019 difference above). Do this before any new idea.
4. **Write PREREG.md before any new rule.**
   - The 2020-26 years have already been opened for the trend family (rounds 104-105), the short and relief-day family (rounds
     100-103), and the swing's exit.
   - So new versions of those can be judged only on 2004-19 and on the forward record: the `days/` documents since 2026-11-09.
5. **Leads in the records** (notes, not orders):
   - lower the trend book's 22% fall without the market model;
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
  - Fable session `session_011MmfTempytdeRhvZDjssPo`.
