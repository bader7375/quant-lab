# Gradient

A private morning learning system, published as a claude.ai artifact:
https://claude.ai/artifact/AJgU5GzxXpamNw99NsJMuh

## How it works

Open the page with your coffee. It shows a short path, about 12 minutes (four of them your adhkar), one step open at a time; after each step it moves you to the next:

| Step | Time | What you get |
|---|---|---|
| Breathe | 1 min | Guided breathing (cyclic sighing by default) |
| الروح | 4 min | A verified ayah with tafsir (التفسير الميسر, marked بتصرف when paraphrased), and your chosen morning adhkar with counters |
| Lesson | 3 min | One pharmacy section (two days in three) or one quant concept: key points and a one-paragraph summary, the full text optional |
| Presence drill | 2 min | Eye-contact trainer or a two-minute version of the body-language drill, alternating; the full drill and the day's technique are in Extras |
| Three questions | 2 min | Two on the lesson and one question you missed before that is due again |

On Fridays the last three steps become the weekly exam (10 questions). Everything else lives in
**Extras**, closed until you open them: the full section and its exam, the paper, the other
lesson, brain games and untimed pharmacy calculations, a clinical case, a puzzle, the full
adhkar and tasbih (★ pins a dhikr into your daily set), and longer breathing.

Each question has "Teach me how to answer". Missed questions become Recall cards and come back
on a spaced schedule (tomorrow, then 3 days, then a week, then longer). "♥ More like this" and "Less" record what you enjoy; Update reads them.

## Where each morning comes from

The page prepares the morning when you open it; nothing runs on a schedule.

1. **Your saved research first.** Between 11 October and 17 November a daily research run wrote
   web-verified mornings you never opened: 32 chapter sections in syllabus order and 28 quant
   lessons, with papers, cases and puzzles. `me/progress.queue` lists them; the page takes the next
   one each day and records it in `me/progress.used`. This lasts about seven weeks for pharmacy
   and twelve for quant, with no Claude calls.
2. **Then Claude.** When a queue runs out, the page asks Claude (on your own account) for the next
   syllabus section or quant concept. These have no web research, so they teach established,
   guideline-consistent knowledge.

The drills and presence techniques advance only when you finish one, so a skipped day never skips
content.

**Refreshed 22 December 2026.** The October-November backlog was replaced by 14 freshly researched
mornings in `research/` (copies in `data/fresh/`): nine pharmacy sections from Ramadan fasting
through hypertension, each with a paper from September-December 2026 and current guideline editions
(including the ADA Standards of Care 2027), and five quant lessons. Each was written by one agent
and checked by an independent reviewer; `test/validate_fresh.py` checks the format.

The old scheduled routine ("Gradient morning brief", `daily-agent.md`) is switched off: it stopped
on 18 November when a run needed usage credits. Its instructions are kept for reference.

## Files

- `gradient.html`: the page. It uses the artifact `db` capability (private store, owner-only
  rules) and `sample` (calls Claude on your own account).
- `games.js`: the five brain games, loaded by the page.
- `data/`: copies of the curricula and verified Arabic content kept in the store.
- `test/`: `build.py` builds a test copy with an in-memory store; `core.js` and `regress.js` are
  Playwright suites (`python3 test/build.py && NODE_PATH=$(npm root -g) node test/core.js`).
- `daily-agent.md`: instructions for the retired research routine.

To change anything, ask Claude Code to edit the file and republish to the same URL. Your data
lives in the store, not in the files, so republishing never erases it.
