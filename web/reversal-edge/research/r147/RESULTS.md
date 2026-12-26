# Round 147: "Money is back" failed its one exam

Plan: `PREREG.md` (pushed before). Program: `exam147.py`, numbers: `exam147.json`, second calculation: `second147.json`, cut-data test: `trunc147.json`.

| | practice 2013-19 | 2020-26 | since 2023 |
|---|---|---|---|
| Growth a year, 0.4% costs | +5.0% | **-0.1%** | +1.1% |
| Growth a year, 0.8% costs | +4.0% | -0.8% | +0.5% |
| Worst fall | 6.7% | 11.7% | 3.9% |
| Evenings with a purchase | 30 | 24 | 12 |
| Average trade after 0.4% | +2.13% | +0.01% | +0.73% |

| Line | |
|---|---|
| 0 at least 20 evenings | holds (24) |
| 1 growth above 0 at both costs, both windows | **fails** (-0.1 and -0.8 in 2020-26) |
| 2 better than 97.5 of 100 sets of random evenings, and than 80 since 2023 | **fails** (74 of 100; since 2023: 92) |
| 3 better than the middle random ten | **fails**: ten shares drawn by chance from the same 60 made more (+0.76% against +0.41% a trade; since 2023 +1.80% against +1.14%) |
| 4 worst fall at most 12% | holds (11.7) |
| 5 a session late above 0 | **fails** (since 2023: -0.2) |
| 6 above 0 without the three best evenings | **fails** (-9.6% in all) |

**In plain words.** The evenings themselves were still a little better than usual: the average share made +0.57% over the next five sessions, against +0.08% over any five sessions. But the way to choose the ten shares, which carried the practice result, turned against the rule, and costs ate the rest. The first trade of all, on 10 March 2020, lost 15.7%.

**Reported, not judged** (growth / worst fall in 2020-26 | since 2023): money 1.3x -0.9 / 11.6 | -0.3 / 9.5; 1.5x +0.3 / 9.0 | +0.2 / 3.6; rise 0.3% +0.2 / 11.7 | +1.3 / 4.3; 0.8% -0.6 / 11.7 | 0.0 / 4.8; held 3 sessions -0.3 / 10.9 | +1.3 / 2.6; 4: -0.6 / 12.8 | +1.1 / 3.2; 7: +0.9 / 11.8 | +2.7 / 3.1; 10: +1.3 / 9.7 | +3.7 / 2.6; five shares -0.1 / 11.7 | +0.5 / 4.5; twenty +0.1 / 11.1 | +1.8 / 2.9; the ten most traded +0.7 / 9.7 | +1.9 / 2.5; blocked days let in +2.9 / 11.3 | +2.7 / 5.5; without days up 1.5% or more +1.7 / 6.3 | +1.5 / 2.6; the setting chosen anew every January +0.3 / 9.1 | +0.2 / 3.6. By year: -1.7, +0.4, -3.6, +0.5, -1.9, +3.5, +2.4. After the ten's bigger swing (1.21 times the average share) -0.28% a trade is left (t -1.0).

Some of these neighbours look better than the rule. That is what looking at eighteen versions after the exam does. None of them may be picked up: **no second version on 2020-26.**

**Checks.** Nothing after the cut changes an evening or a list at four cut dates. The analyst's own tables and account find the same 24 evenings and +0.3% a year (0.8% costs: -0.4%), so it fails there too.

**What follows.** The page says "tested, failed". The current rules stay as they are.
