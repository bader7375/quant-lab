# v34 (2026-12-04): named Z score strategies - "Bader strategy" saved, Strategy A live

The user: "Let's name the current strategy (bader strategy) and we can go back to whenever we want. Now let's move to A. Keep the stock that
we hold with their %" (round 88's option A).

- daily/settings.json: "strategies" (bader: 5 x 5%, lines -2.62 / -2.08; A: 10 x 2.5%, at most 2 new buys a day, lines -2.22 / -1.87),
  "strategy" (the live one) and "periods" ([strategy, first signal close it governs]: bader from 2026-11-10, A from 2026-12-03).
- daily/opt7.py settings(): reads them (defaults in STRATEGIES); z_size = the live strategy's size.
- daily/planbook.py: touches() and signals(zline, wline); plan(per_day); live_book() / state_live(): each period replays its own rule;
  positions keep the size they were bought with until their own sale; a new buy needs room under the live strategy's money limit
  (slots x size: a 5% position counts as two 2.5% slots) and its daily cap; record_s() = a strategy's own record from 2013.
  Checked: with only the Bader period, state_live() equals the old state() at every one of the last 60 closes (0 mismatches).
- daily/top3.py (patch_top3_A.py): the list names the live strategy, its size, slots, daily cap and lines, shows each held position's size
  (4001: 5%, Bader strategy) and the saved strategies.
- r27/final27.py (patch_final27_A.py): the export's lines, fresh touches, Z bands and plan book follow the live strategy.
- Terminal v34 (patch_v34.py, applied to the live v33 page): the chart bands, colours, scanner, plan text and research notes use the live
  strategy's lines, size and slots from the export. Published 2026-12-04.
- daily/switch.py: `python3 switch.py bader` (or A) switches the live strategy from the last close on.
- v34/top3_live.py: the exact list code the scheduled runs use (Strategy A, without the Hold Edge column of commit 0ecef1b, which waits
  for the user's yes in this session). After a machine reset, rebuild with daily/bootstrap.sh and copy this file over daily/top3.py.
