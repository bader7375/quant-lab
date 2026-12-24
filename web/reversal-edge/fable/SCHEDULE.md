# The Fable terminal's daily updates (two scheduled tasks)

**Now (since 2026-12-24, the user: "Update the data daily on artifact only no need to write anything in the chat").**

| | Morning update | Afternoon refresh |
|---|---|---|
| Name | Fable terminal morning update (silent) | Fable terminal daily refresh |
| Task id | `trig_014Vp39wChydD5qAw5uoRxDw` | `trig_0185ZmQTugceaDDzcWC8kdoH` |
| When (Riyadh) | Monday to Saturday, 07:20 | every day, 16:55 |
| Where it runs | a new background session each time (nothing to keep) | the older Fable session, with its work folder |
| Text | `schedule_prompt_morning.txt` (stored word for word) | stored now: `schedule_prompt_old.txt`; ready to replace it: `schedule_prompt.txt` |
| Script | `morning.py` | `run.sh`, `run_us.sh`, `upload_plan.py`, and `daily_end.py` with the new text |
| Writes | `lab/rebpaper` (Rebound 100's paper list, when New York has closed since the last one), `plan/now` (your positions, copied from the live list, when they changed), `lab/st_rebound` (when it ran and what went wrong) | the Saudi and US documents; with the new text also `lab/leaders`, `plan/now` and `lab/st_refresh` |
| In the chat | the one word "Done." | the old text still writes a short report there; the new text writes "Done." |
| Time it takes | under 2 minutes | 10-15 minutes |

- **How a problem shows, now that nobody writes in a chat:** each run leaves one small status document (`updatelog.py`), and the page (`terminal/src/js/85-update.js`)
  reads it: "The daily update" at the bottom of Today says when each part ran and what went wrong; a yellow card above the positions appears when something
  needs the user's eye (an update that did not come, orders that differ from the live list, a position that could not be read). The page notices a missing run
  by the clock, so a run that never started shows too. Until the 16:55 task has its new text it leaves no status; the page then reads the time from the data
  and warns only when no newer Saudi price has come for more than 4 days.
- **What is never written:** a Rebound list from incomplete prices (under 90% of the shares, or one of the 100 missing), a list that would change what an earlier
  evening said, a first account in place of a list that could not be read, a position with a missing price or date.
- **The live system:** the morning update reads `ml/latest` of the live terminal at view level. It never writes there, and no live task was changed.
- **Tests:** `python3 test_daily.py` (36 checks), `node terminal/src/test_update.cjs` (13 checks). Two proof runs on 2026-12-24 (19:12 and 19:18 UTC): 92 and 25 seconds, all
  1,078 US shares, whole reply "Done."
- **Changing the 16:55 task's text:** it can only be done in the older session's own chat, or by the user in the Claude app (it was refused from the session that wrote this,
  2026-12-24). The user pastes there: "Change the text of my daily 16:55 scheduled task "Fable terminal daily refresh" to the text in
  web/reversal-edge/fable/schedule_prompt.txt on the branch claude/cool-franklin-k81mby. Keep the same time. From now on, write nothing in this chat."
  Do not make a second 16:55 task: both would write the same documents. A full rehearsal of the new text on 2026-12-24 ended without an error (nothing was sent).
- **Going back:** the 16:55 task: `schedule_prompt_old.txt`. The morning update: turn it off; the page then says that it did not come.

The rest of this file is the history, oldest first. It describes the 16:55 task as it was stored on each date.

---

## The 16:55 task (2026-12-04)

Created 2026-12-04 after the user's yes ("Yes refresh by themselves each day"). An earlier proposal (Sunday to Thursday, inside the
live session, Saudi only) was declined on 2026-11-13 and was never created.

- Name: Fable terminal daily refresh (`trig_0185ZmQTugceaDDzcWC8kdoH`)
- When: `CRON_TZ=Asia/Riyadh 55 16 * * *` (every day, 16:55 Riyadh). Sunday to Thursday bring a new Saudi close; Friday and
  Saturday bring the Thursday and Friday New York closes. Each run uploads only a market whose close moved.
- Where: the Fable research session (the session that built this folder), with its own work folder. It does not run in the live
  session, does not use the live work folder and changes none of the three live tasks (15:48 data update, 16:41 after-close
  list, 06:42 morning list).
- Live list check: it reads the live terminal's `ml/latest` (read only, at view level) and says whether this view's copy of the
  live plan matches the live list for the same close. When they differ, the live list is the one that counts.
- New York timing: in winter the list arrives about 35 minutes before the 9:30 New York open (17:30 Riyadh). From mid-March to
  early November (US summer time) the open is 16:30 Riyadh, so the US list arrives after the open and says so. The US book is a
  replay on paper, so its trades do not depend on when the list is read.
- Cost: about 10-15 minutes a day (the Saudi pipeline about 6-9, the US 200 about 3, the uploads 1-2), on the account's usage
  allowance. After a machine reset the first run rebuilds the work folder (about 35 minutes more).
- Helpers: `upload_plan.py` (which documents, in which batches, with which versions; skips a market whose close did not move;
  never rewrites a day's record), `check_live.py` (the live list check), `daily_note.py` (the reply's table, read from the files).

Task id `trig_0185ZmQTugceaDDzcWC8kdoH`; it fires into the Fable research session (session_011MmfTempytdeRhvZDjssPo). First run:
Saturday 2026-12-05. A practice run of every step on 2026-12-04 (Friday) skipped the Saudi part (no new close) and uploaded the
US 200 to the Thursday 3 Dec New York close; the live list check matched.

The exact stored task text is in `schedule_prompt_old.txt` (until 2026-12-24 this file was called `schedule_prompt.txt`).

Once the branch is merged, replace `claude/bold-hamilton-txnvqu` in the task with the branch that holds `web/reversal-edge/fable`
(a change to the task: ask the user first).

## The strategy book in the daily refresh (2026-12-14)
`run.sh` now also runs `strategies.py` (about 5 seconds), and `upload_plan.py` uploads its documents with the Saudi part: the
charts first, then `fable/s_<strategy>` and `fable/s_index`, then the day record and `fable/latest`. They live in the `fable`
collection, which the task already lists, so the stored task text is unchanged. They share one version, which `upload_plan.py`
needs as `fable/s_*=<version>`; when it is missing the planner stops before writing anything and says so, and the task's "If it
prints STOP, do what it says" covers that. If the strategy book could not be built, the rest uploads as before and the book in
the terminal stays as it was.

## The US strategy book in the daily refresh (2026-12-15)
`run_us.sh` now also runs `strategies_us.py` (about 12 seconds), and `upload_plan.py` uploads its documents with the US part: the
US charts first, then `us/s_<rule>` and `us/s_index`, then `us/latest`. They live in the `us` collection, which the task already
lists, so the stored task text is unchanged. They share one version, which `upload_plan.py` needs as `us/s_*=<version>`; the task's
"adding collection/doc=<v> for any document whose version differs" and "If it prints STOP, do what it says" cover that. If the US
book could not be built, `run_us.sh` prints "FAILED at the US strategy book" and the rest of the US part uploads as before.
`--us-book` uploads the US book alone when the US close did not move (used once, for the first upload).

## The Saudi short book in the daily refresh (2026-12-16)
`run.sh` now also runs `strategies_short.py` after `strategies.py` (about 5 seconds). `upload_plan.py` uploads its documents
(`fable/s_short_<rule>`, `fable/s_short_<rule>_old`, `fable/s_short_index`) with the Saudi strategy book. They keep their own
version, which the planner needs as `fable/s_short_*=<version>`; without it, it stops before writing anything and says so. If the
short book could not be built, `run.sh` prints "FAILED at the Saudi short book" and the terminal keeps the short book it has.

## Trend in profitable companies in the daily refresh (2026-12-17)
`strategies.py` now also builds the trend book of round 104 (`trendbook.py`, about 1 second; it reads the live dividend record
in `<work>/edge26/data/div`) as one more strategy: `fable/s_trend`, listed in `fable/s_index`. Nothing else changes in the task.
Since 2026-12-17 some documents of the `fable` collection are out of step with the others (all are rewritten together every day,
so the gaps stay; read each from the listing): `fable/s_index` is two versions ahead of the other `fable/s_<strategy>` documents,
`fable/s_trend` four behind, `fable/s_trendR` (round 105, the trend book with the stock ranker) five behind, and `fable/fin` (the
company figures, below) has its own. Pass them as their own keys, for example `'fable/s_*=7' 'fable/s_index=9' 'fable/s_trend=3'
'fable/s_trendR=2' 'fable/fin=1'`; the task's "adding collection/doc=<v> for any document whose version differs" covers it. Without
them, the wildcard would give them the wrong version and the batch would be refused (nothing written).
The strategy book's log prints "... reproduces round 104: yes" and "... + stock ranker reproduces round 105: yes" while Yahoo has
not revised the past and the ranker's daily refit has not moved a past reading across the 50% line.

## Company figures in the daily refresh (2026-12-17)
`run.sh` now ends with `fundamentals.py --fetch`: it downloads Yahoo's company accounts again for every stock whose saved copy is
older than 6 days (about 3 minutes once a week, nothing on the other days), then builds `<work>/fable/fin_table.json` and
`<work>/fable/financials.xlsx`. `upload_plan.py` uploads the table as `fable/fin` with the Saudi part when it is for the same close.
If the step fails, `run.sh` prints "FAILED at the company figures" and goes on; the terminal keeps the figures it has.
The chart documents now also carry the stock ranker's reading each session (`ml`, 0-100), for the chart's ranker pane.

## The database tools changed (2026-12-23)
The `ArtifactData` tool that the stored task text names no longer exists. The 2026-12-23 run used the claude-artifacts tools
instead, with the same steps and the same checks:
- Save the documents: `db_list` (fable, chart, us, uschart; follow `nextCursor`) and `db_query` (days), each with `as_file: true`
  and `limit: 1000`, then `python3 store_from_list.py <saved file> <store> <collection>` once per saved file. It writes the
  `<store>/<collection>/<id>.json` layout `upload_plan.py` reads, and prints each document's version.
- Upload: each BATCH line becomes one `db_write_files` call (`path` = collection/doc_id, `file_path` as given, `ifVersion` =
  `if_version`; no `ifVersion` for a new document). `db_write_files` cannot delete: send a "delete" entry as a `db_write` delete
  after the batch that writes `fable/latest`, so the terminal never points at a chart part that is gone.
- Live list check: `db_get` `ml/latest` on the live terminal with `asLevel: view` and `as_file: true`, then `store_from_list.py`
  into `<livedb>` (collection `ml`) and `check_live.py` as before.
The stored task text still names the old tool and an old scratch folder; changing it is the user's decision.

## A new task text (2026-12-23, made silent on 2026-12-24)
The stored text (now `schedule_prompt_old.txt`) still works around three things that changed: it names a scratch folder that no longer exists, a
tool that is gone (`ArtifactData`), and the older branch. The replacement is `schedule_prompt.txt` (first written as `schedule_prompt_new.txt`). Same time
(16:55 Riyadh), same session, same rules, and no report in the chat. What it changes:
- the code comes from `claude/cool-franklin-k81mby`, which holds everything of `claude/bold-hamilton-txnvqu` plus round 106 and the new terminal;
- the folder is "the session's own scratchpad", so a machine reset cannot leave a dead path in the text;
- the database is read and written with the claude-artifacts tools, as the 2026-12-23 run did by hand;
- the Leaders' paper book (`lab/leaders`) is refreshed with the Saudi part (`leadersbook.py`, about 10 seconds);
- your real positions are copied from your live list, read only, into `plan/now` for the Today screen (`plan_now.py`).
Until it is in place the old text goes on as it is. The new terminal reads the same documents, so it stays correct; the Leaders' paper book keeps the date it was
made, and the terminal says so (it can hold nothing while the storm lasts). The copy of your positions no longer waits for it: the morning update makes it.
