# Decision log (2026-12-23, the user: "Build decision log")
Why: the plan book replayed the strategy from the data on every run, and data revisions (Yahoo prices, the ranker's and market model's
refits) flip a few past signals. Round 77 named it (6004, 4321 came and went). On 22 Dec it hit a real buy: 6010 was listed for the
Sun 20 Dec open (ML rank 51-52%, confirmed by the 06:42 list), held on 20-21 Dec, then dropped out of the held table because its 17 Dec
signal no longer qualified in the revised data (with today's data the 17 Dec close has no signal at all).

What changed (no rule, signal, size or exit change):
- `daily/planbook.py` (patch_planbook_log.py): `state_live` = `state_replay` (the old function) + `apply_log` at the last close.
  Held positions come from `daily/decisions.json`; the new close's signals are allocated against them (money limit slots x size,
  at most 2 new buys a day, a held stock is not bought again, most volatile first); that close's buys are written to the log, replacing
  earlier entries for the same close. Replays with `at=` (research, records) use the data only.
- `daily/top3.py` / `daily/top3_live.py` (patch_top3_log.py): one line under the plan book line; a check line after a machine reset.
- `daily/decisions.py`: show / add / remove entries to match the account.
- `daily/bootstrap.sh`: restores `top3_live.py` (the live list; before, a reset would have brought back the repo's Hold Edge copy) and
  runs with PB_BOOT=1, which re-derives buys after the log's last close from the data and flags them for a check.

Seed (2026-12-23): 4001 (signal 24 Nov, bought Wed 25 Nov at 5%, Bader strategy; in every list since 25 Nov, kept at 5% on 4 Dec) and
6010 (signal 17 Dec, bought Sun 20 Dec at 2.5%, Strategy A). The saved lists 25 Nov - 22 Dec show no other listed buy; 6004 and 4321
appeared only as replay positions.

Tests (2026-12-23, data to the 22 Dec close):
- live: held 4001 (20 sessions left) and 6010 (37 left), 3 of 10 slots, 7 free, no new signal; the replay alone holds only 4001.
- simulated closes: at 17 Dec today's data gives no signal (the flip); with the listed 6010 entry, 6010 is held on 20 and 22 Dec.
- a hand-overfilled log shows 0 free slots and blocks buys; the export (terminal) and the list agree; picks_log is unchanged.
