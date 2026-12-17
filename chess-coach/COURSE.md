# The Grandmaster Path (الطريق إلى أستاذ كبير): course design

This replaces the chapter journey, daily session and line trainer as the way the app teaches. It keeps the base:
- Stockfish 17.1 (WASM);
- Maia opponents;
- the masters tree;
- the board, the solver and storage.

Everything the student sees is new: the structure, the lesson format, the material and the progression.

## What the design rests on

1. **Serious study alone is the strongest predictor of chess skill.** Total hours of serious solo study predicted current and peak rating better than formal instruction or tournament play (Charness, Tuffiash, Krampe, Reingold, Vasyukova 2005, re-analysed by Burgoyne et al. 2019). The course is therefore study-first: every lesson is mostly solving, not reading. Games are the place to apply, not the main teacher.
2. **A spiral curriculum by level, each step tested before the next.** This is how the two best-known systematic schools are built:
   - Artur Yusupov's nine books form three levels (Fundamentals, Beyond the Basics, Mastery), with tactics, strategy, endgames and openings in every book. Each chapter is a lesson followed by test puzzles, and each book ends with a final test.
   - The Dutch Steps Method (Brunia and van Wijgerden, 1987) uses small building blocks and workbooks of exercises sorted by subject.
3. **Volume and repetition make patterns automatic.** The Woodpecker Method (Smith and Tikkanen) solves the same fixed set of puzzles in cycles, each cycle faster. Its evidence is anecdotal; part of its value is plainly that it keeps people solving. The course uses it as one track, not as the whole method.
4. **Endgames by rating class.** Silman's Complete Endgame Course teaches only what each class needs, plus one class ahead: opposition and basic pawn endings first; Lucena and Philidor around 1400-1600; opposite-coloured bishops later.
5. **Calculation and candidate moves.** Dvoretsky trained calculation with exercises that force you to list candidate moves and to look for the opponent's ideas as well as your own (prophylaxis).

The course states this honestly to the student: no app makes a grandmaster by itself. It takes years of daily serious study and tournament games. The course supplies the structure, the material and the checking.

## Structure

- **7 levels** by rating, from the foundation (to about 1200) to grandmaster level (2200+). A level is about 12 lessons, a Woodpecker set and a final exam.
- **Tracks inside every level** (the spiral): tactics (T), calculation and thinking (C), strategy (S), endgames (E), openings (O).
- **A lesson always has the same three steps:**
  1. **افهم (Understand).** It opens with **شاهد (Watch)**, a narrated lesson of about 1-2 minutes: the board plays itself with arrows and highlights while captions (and an Arabic voice where the device has one) explain the idea on 1-2 demonstration positions that appear nowhere else in the level, with a pause to think before each answer. Then come why it matters, the idea, 3-4 guided positions, the rule in one sentence, how to spot it, and common mistakes. In each guided position you try first; then the explanation and the line are played on the board with arrows.
  2. **تدرّب (Workbook).** About 16 real positions on the theme (Lichess puzzles, CC0, already verified by Lichess with Stockfish, or positions from real games judged by our Stockfish), from easy to harder. They use the solver's hint ladder. Positions missed on the first try become review cards (SM-2).
  3. **أثبت (Test).** Always 8 new positions without hints: 5 on the lesson's theme and 3 from earlier lessons (interleaving; lesson 1 has 8 on its theme). The lesson is passed at 6/8 overall with at least 4 on the theme (3 of 4 when the theme set is smaller, as for the queen and rook mates). A retry starts with the test positions you have not seen yet. After a pass, the result offers a practice game to apply the idea.
- **Test-out.** Any lesson can be tested directly ("I already know this"). Starting from the beginning wastes no time on what you know.
- **Review.** Missed positions come back on SM-2 intervals. Reviews come first in "the next step" when 10 or more are due.
- **Woodpecker cycles per level.** A fixed set of the level's positions (120 at level 1), solved in cycles. Each cycle is timed and scored, and the goal is the same accuracy in less time.
- **Practice games (apply).** These are full games against Maia at a rating you choose, with no hints. Stockfish reviews every move afterwards. Each mistake is explained from the engine's lines and linked to the lesson that teaches it, and it becomes a review position. The home page counts game mistakes by lesson, so your games point you to what to study.
- **Level exam.** 30 fixed positions never shown elsewhere, covering the whole level (2-3 per lesson). 80% passes, and passing opens the next level. Progress is saved: stopping part-way and coming back continues the same exam.

## The levels (syllabus)

| Level | Rating | Lessons |
|---|---|---|
| 1. الأساس (Foundation) | to 1200 | hanging pieces and counting; the safety routine (checks, captures, threats); fork; pin; skewer and x-ray; discovered attack and double check; mate in one and the back rank; mating with queen and rook; king and pawn (square, opposition); opening principles and early traps; piece activity and a simple plan; mate in two |
| 2. لاعب نادٍ (Club player) | 1200-1400 | deflection and the overloaded piece; attraction (decoy); removing the defender; interference and clearance; in-between move; trapped pieces; mating patterns (smothered, Anastasia, hook); forcing lines (calculate 3 moves); key squares, opposition and the breakthrough; punishing opening mistakes; pawn breaks; weak pawns (isolated, doubled) |
| 3. نادٍ متقدم (Advanced club) | 1400-1600 | combining motifs; attacking the castled king (Greek gift, opening the h-file); defence and counter-attack; visualisation (calculate without moving); Lucena and Philidor; minor-piece endings; imbalances (Silman); pawn structures (IQP, Carlsbad, chains); your repertoire with White and Black (ideas before moves); prophylaxis; open files and the seventh rank; good and bad bishop, and exchanges: what to trade |
| 4. لاعب قوي (Strong player) | 1600-1800 | candidate moves and the tree (Kotov, Dvoretsky); quiet moves in combinations; positional sacrifices; space; opposite-coloured bishops; active rook in rook endings (Vancura); queen against pawn; the initiative; the two bishops; transformation of advantages; model games of the classics; analysing your own games |
| 5. خبير (Expert) | 1800-2000 | dynamic balance; defensive technique; triangulation and corresponding squares; rook endings in depth; knight against bishop; attack with opposite castling; typical middlegames of your openings; decision-making in time trouble; exchange sacrifices; complex calculation; prophylactic thinking; deep repertoire |
| 6. مرشح أستاذ (Candidate master) | 2000-2200 | Dvoretsky-style calculation exercises; strategic planning in closed positions; the core of endgame theory; preparation against an opponent; converting won positions; positional judgement against the engine |
| 7. أستاذ (Master to grandmaster) | 2200+ | deep calculation; complex balanced positions; modern opening theory with the engine; psychology and practical decisions; tournament preparation; studying your own play at scale |

Levels 1 and 2 are built in full. A level opens when the previous level's exam is passed; that exam can be taken at any time, so a stronger player can test out. Level 2 was built from the 2,303 puzzles shipped in `data/puzzles.json` (none reused from Level 1), master-game pools and exact endgame analysis; its syllabus changed where the data was thin: "overloading" is taught with deflection (Lichess has no separate tag), interference and clearance took its place, and two topics moved to Level 3 (the White repertoire, now with the Black one, and good and bad bishops, now with exchanges) because no clean, verifiable examples were found for this level. Levels 3 and up need many more rated positions; the plan is the full Lichess puzzle database (CC0, millions of rated, themed puzzles).

## Data and verification

- `data/course/syllabus.json` holds the 7 levels and their lesson titles. `data/course/L1.json` holds level 1's lessons, their workbook, test, Woodpecker and exam sets.
- `tools/course/build_L1.mjs` builds `L1.json`:
  - it checks every guided position with Stockfish 17.1: the position is legal, the accepted first move is Stockfish's best or within 30 cp of it (mates: the mate is kept), and the shown line is legal;
  - it draws the sets from the puzzles and pools by theme and rating, with no position used twice across workbook, test, Woodpecker and exam.
- Workbook and test positions come from Lichess puzzles (solutions checked by Lichess with Stockfish) or from real game positions judged by our Stockfish at solve time. Every position is checked for legality at build time (one broken king-and-pawn position was found and dropped). Level 1 sets use puzzles with at most 3 moves of your own (4 in pawn endings), lowest ratings first.
- **Queen and rook mates** start from positions with an exact distance to mate, computed by retrograde analysis (`tools/course/kxk.mjs` → `data/course/basic.json`; longest mates 10 and 16 moves, as in theory; checked against chess.js on 12,000 positions). Stockfish without endgame tables often reports a longer mate than the shortest, so its number is not used. The limit is the shortest mate + 8 moves (queen) or + 16 (rook), inside the 50-move rule. In the workbook the board shades the lone king's "box" and counts its squares after every move; tests and the exam hide it.
- **Level 2**: `tools/course/L2-lessons.mjs` → `tools/course/build_L2.mjs` → `data/course/L2.json`, with the same checks, plus: a puzzle's guided position must equal the Lichess position; nothing from Level 1 (sets, guided positions, videos) or from Level 2's own videos is drawn into the sets. `tools/course/l2_pools.mjs` computes three pools into `data/positions/`: pawn breaks from master games that are Stockfish's best by at least 0.6 (`l2-breaks.json`), quiet master moves that add an attacker on an isolated or doubled pawn (`l2-weak.json`), and king-and-pawn drills with exactly one correct move (`l2-kpk.json`).
- **King and pawn, exactly**: `tools/course/kpk.mjs` solves king + pawn vs king by retrograde analysis (163,328 positions with White to move, 75% won). The drills and the two guided king-and-pawn steps use only moves it proves; the app judges these by the proved answer, not by a short engine search. (Stockfish 17.1 without endgame tables got one "only drawing move" wrong in testing: it missed a second drawing move.)
- **Narrated lessons**: `tools/course/L<n>-video.mjs` (the scenes) → `tools/course/build_video.mjs <n>` → `data/course/L<n>-video.json`. The build checks every move, every piece the text names (`c3=wN`), that each demonstrated move is Stockfish's best by at least 1 pawn or the only mate, forced replies, mates, the stalemate trap, and Stockfish's win/draw verdicts. The box sizes in the text are computed. Voice: the browser's speech synthesis with an Arabic voice, with moves and squares read as Arabic words; without one, captions only.
