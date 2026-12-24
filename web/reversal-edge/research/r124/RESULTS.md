# Round 124: the whole account, part by part (information only)

**This is arithmetic, not an exam.** Every part was tested and judged in its own round. Here they are only put into
one account, on and off, in all 176 combinations. Nothing was chosen, nothing was tuned, nothing changed for real.

Growth a year / worst fall, %. After 0.4% costs a round trip. Shares are set back every January.

| account | 2013-19 | 2020-26 | 2023-26 | 2005-26 | losing years of 22 |
|---|---|---|---|---|---|
| the live plan (Strategy A) alone | +2.6 / 5.9 | +1.1 / 3.8 | +0.9 / 3.4 | +2.3 / 14.0 | 3 (worst -5.3) |
| + waiting riyals in a safe fund | +3.2 / 5.9 | +3.7 / 3.7 | +5.1 / 3.1 | +3.9 / 13.9 | 3 (-4.3) |
| + the January rebound (r123) with half of the waiting riyals | +4.3 / 7.3 | +4.7 / 4.7 | +6.8 / 3.1 | +5.3 / 13.9 | 1 (-1.4) |
| + Rebound 100 (r107-r111, size x1.5) with half of the account | +6.2 / 6.9 | +10.2 / 7.8 | +12.4 / 5.4 | +7.8 / 13.1 | 0 |
| + the Leaders in calm weather (r106) with half of the Saudi part | +8.8 / 7.9 | **+13.5 / 8.6** | +13.4 / 6.1 | +12.7 / 13.2 | 0 |
| the same with the discount rebound (r114, one line failed) beside Rebound 100 | +9.1 / 5.6 | +12.3 / 8.9 | +11.6 / 3.6 | +12.7 / 12.1 | 0 |
| S&P 500 fund | +14.6 / 19.4 | +14.1 / 33.7 | +19.3 / 18.8 | +10.5 / 55.2 | 3 (-36.8) |

Under harder conditions, "everything that passed" (safe fund, January, Leaders, Rebound 100):

| | 2013-19 | 2020-26 | 2023-26 | 2005-26 |
|---|---|---|---|---|
| as tested | +8.8 / 7.9 | +13.5 / 8.6 | +13.4 / 6.1 | +12.7 / 13.2 |
| double costs, 0.8% | +6.7 / 9.6 | +11.3 / 8.8 | +11.2 / 6.5 | +10.5 / 13.4 |
| every order a day late | +7.8 / 8.3 | +11.5 / 8.4 | +10.2 / 6.8 | +11.2 / 16.0 |
| waiting money earns nothing | +8.3 / 7.9 | +11.3 / 8.6 | +10.0 / 6.3 | +11.5 / 13.3 |

## How to read it honestly
- The parts were found in more than 120 rounds of tests, so part of the extra growth is luck. Expect less.
- 2013-19 are practice years. The Leaders' exam years had been used for a similar idea before (r96, r99). The discount
  rebound failed one of its seven lines.
- The safe rate is the short US government rate (^IRX) less 0.25% a year. The riyal is fixed to the dollar; a riyal
  money-market fund can pay a little more or less.
- Before 2013 the Saudi prices come without dividends and from a smaller list.
- In October 1987 Rebound 100 at size x1.5 would have lost up to 30.5% (r111), about 15% of an account that holds half
  in it.
- Checks: the rebuilt accounts equal the stored ones of rounds 106, 111, 115 and 123; the safe-rate version equals the
  engine's own interest (3.82% and 5.14% a year).

`account124.py` builds it (`R114_OPEN=1`, `RE_WORK`), `account124.out` is its print, `<RE_WORK>/fable/lab_whole.json` is
the document behind the "Build your account" page of the Fable terminal (levels in percent and index points only, no
prices).
