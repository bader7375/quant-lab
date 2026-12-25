# PROGRESS.md

Handoff notes so any later session can continue without re-deriving context.

## Refactor to a guided journey (started 2026-10-12)

The approved plan is `REFACTOR_PLAN.md`. User decisions: 17-chapter curriculum as proposed; default repertoire (Italian, 1...e5, QGD); the user knows the rules and can win games but has no plan, so the opponent starts near 1100; commentary on every move; the main odds bar shows the human-level estimate, with engine WDL as a secondary line.

| Step | State |
|---|---|
| 1. Journey map + chapter structure + Stockfish 17.1 | **done** |
| 2. Watch mode | **done** |
| 3. Play mode + Review | **done** |
| 4. Probability engine + Maia + masters | **done** |
| 5. Chapter 1 end to end | **done** |

### Step 1 (done)
- `data/curriculum/chapters.json`: 4 parts, 17 chapters (goal, topics, Watch/Play descriptions, completion rule). A chapter's `content` field lists ready material; stages without content show "قيد الإعداد".
- `js/journey.js`: map (winding path, nodes done/current/locked, A-B-C-D pips), chapter page (topics, prerequisite, completion rule with data-driven progress, stage cards), journey progress view with settings. State in db doc `journey/state`; coached games in collection `games`.
- `js/app.js`: new shell. Top nav: الرحلة / التقدم / التمرين. Hash routes `#journey`, `#ch-N`, `#progress`, `#practice`.
- Practice: the old modes moved to `js/practice/modes.js` and `js/practice/practice.js` (sub-nav, ids `#pv-*`). Practice cards are the `cards` docs without `kind` (journey warm-ups will use `kind: "warm"`).
- Engine: Stockfish 17.1. `engines/sf17-lite.{js,wasm}` (single-threaded WASM) is tried first; if the worker fails or stays silent for 20 s, `engines/sf17-asm.js` (pure asm.js) takes over. `UCI_ShowWDL` is on; `Engine.analyse` returns `wdl` and per-line `wdlWhite` (per mille, White's view). Foreground requests interrupt background (`low: true`) jobs. Headless Chromium: WASM depth 21 in 2 s; asm.js depth 13 in 2 s.
- Old Stockfish 10 moved to `tools/legacy/stockfish10.js` for the old data tools only.

### Step 2 (done): Watch mode
- Content pipeline (offline, Node): `tools/sfpool.mjs` (4 Stockfish 17.1 WASM processes, ~845k nodes/s each) → `tools/analyse_game.mjs` (per ply: multipv-3 lines with WDL, the opponent's threat by null-move search, the played move's own score, facts before/after) → narration written by Claude in a build session (`tools/demos/*.narr.json`) → `tools/build_demo.mjs` merges and **rejects** the game unless every bracketed move group `[SAN ...]` is a prefix of an engine line, a threat line, the actual game continuation (this ply to +6), or an extra line it evaluates itself (`verify`); it also rejects engine numbers in the text and over-long fields.
- First narrated game: the Opera Game (Morphy 1858) for Chapter 1, `data/curriculum/ch01/demo-opera.json`, depth 20. Narration: what the move does, Morphy's thinking, rejected candidates with their odds, the plan (with plan-change markers), a thinking habit, and the opponent's intent and a verdict for each Black move.
- `js/facts.js`: engine-free facts (SEE hanging pieces, development, king shelter, centre, pawn structure, checks, Chapter-1 opening checklist). Shared by browser and Node.
- `js/prob.js`: odds bar + expected score + move classes (excellent ≤2, good ≤5, inaccuracy ≤10, mistake ≤20, blunder >20 points of expected score; softened when the result is already decided). The human-level model is **provisional** (Lichess curve + small draw rate) until Step 4 fits it.
- `js/chat.js`: Claude chat with a per-position fact sheet; page tools `engine_lines`, `play_line`, `position_facts` when the viewer supports tools; post-check underlines any move in the answer that is not legal here and not in the verified data.
- `js/watch.js`: player (play/pause, step, speed, keyboard), move list, narrated cards, tappable move chips that show the line on the board, "what if" (tap an alternative; Stockfish continues; odds comparison; Claude explanation grounded in both lines), chat with pause-on-focus. Reaching the last move marks the Watch stage done.
- Tested headless: card rendering, chips, branch and return, what-if (8.Qxb7 instead of 8.Nc3 → Stockfish shows Qb4+ trading queens), chat fallback without Claude, stage completion, phone width, dark mode. Claude answers could not be exercised headless.

### Step 3 (done): Play with the coach, and Review
- `js/play.js`, stage C. A full game from the start against `OPP`: for now Stockfish weakened with Skill Level and a shallow search, mapped to a rating **by guess** (labelled "تقريبًا"); Step 4 replaces it with Maia. It starts at 1100 and moves +100 after a win and -100 after a loss (800 to 2000).
- Before your move: "بماذا أفكر الآن؟" lists the phase, the opponent's current threat, how many of your pieces can be won (not which), whether a winning capture exists, the number of checks, undeveloped pieces, and the king. It never names a move; Claude's addition has every SAN token stripped before it is shown.
- After your move: a background multipv-3 search (started when your turn began) plus a search after the move. The class comes from the drop in expected score. When the played move is among the 3 lines, its own score from that search is used, which compares like with like. Each card shows:
  - the class, with your chances before and after;
  - grounded notes: the piece you left en prise and the capture that takes it (only when Stockfish's reply really captures there), an ignored threat, a piece you could have won, an opponent's mistake you did not use;
  - what the move does: captures, checks, a new attack on a piece that is not defended enough, a piece taken out of danger;
  - chapter-1 opening notes, with exceptions marked when the engine agrees with a principle-breaking move;
  - the better move with its line on the board, and one habit.
  Claude (quick tier) explains next to the card, grounded in both Stockfish lines; moves it names are post-checked.
- Mistakes and blunders (drop > 10) stop the game: "تراجع وجرّب مرة أخرى" or "استمر". Inaccuracies are commented on without stopping. **A takeback does not erase the mistake**: metrics count every attempt.
- After the opponent's move:
  - what it captured or whether it gives check, plus chapter-1 notes (queen out early, a piece moved twice);
  - "the opponent erred, look for it" when their move gave you 10+ points, without saying where;
  - the threat from a null-move search (8+ points), shown in the card and as a red arrow;
  - Claude on top.
- Live opening checklist under the board (chapter 1). It uses the same function as the completion metric (`Facts.openingChecklist(..., {partial: true})`), so the live marks and the final judgement cannot disagree.
- Offers: when your chances have been at least 99% for 3 moves, "record the win or play on to mate"; when they have been at most 1% for 3 moves, "resign or play on".
- Saving and resuming:
  - The game is saved after every move (db `games/<id>`). Leaving keeps it open and "أكمل المباراة" resumes it.
  - Starting a new game marks an open one as unfinished.
  - "أنهِ وراجع" ends a game as unfinished. It counts for the chapter only with 20 or more of your moves.
- Metrics per game (`G.metrics`):
  - moves, attempts, takebacks, hints, threats;
  - class counts and okShare (over every attempt);
  - openingScore and openingItems, and openingBlunder (a blunder in your first 10 moves, taken back or not);
  - hanging, missedThreats, gifts and punished.
  `ruleProgress` reads them, and the chapter completes itself when its rule is met.
- `js/review.js`, stage D:
  - KPIs and a chances curve, with moments numbered and taken-back moves drawn hollow.
  - The opening checklist, saying whether the game qualifies and why.
  - Key moments (up to 5):
    - the biggest drops;
    - a missed chance;
    - "only good move" finds (recaptures excluded, they are not found but forced);
    - with fewer than 3, small slips labelled as such.
    Each moment has a mini board with "what you played" and "the better line", step controls, the notes, and "اشرح لي" (Claude).
  - What went well and what to work on, from the metrics only.
  - One lesson, chosen by rule: blunder check first, then the most important missed opening item, then missed chances.
  - Claude's written summary (JSON) with move post-check, cached on the game.
- Every mistake (a drop of 10 or more, taken back or not) becomes a warm-up card `cards/warm-*` (`kind: "warm"`), due from the next day. The warm-up runner itself is Step 5.
- Other changes:
  - The odds bar now follows the setting: the human estimate, or the engine with perfect play, with the other view as a secondary line.
  - `Board.update` keeps a half-made move when only arrows change.
  - `.panel` and `.chat` grids have a `minmax(0, 1fr)` column. **This fixed a Step 2 bug**: on phones, the chat's send button and the coach's bubbles stuck out past the left edge. The earlier check did not see it, because overflow to the left in RTL does not create horizontal scroll. The layout test now checks every element's box.
- Tested headless (`/tmp/claude-0/test/step3.mjs`, `layout.mjs`, `black.mjs`, `mockclaude.mjs`):
  - a 22-move game as White, where the test player uses its own Stockfish, with a deliberate blunder, the line viewer during the takeback choice, and the takeback;
  - the review, saving and resume;
  - playing as Black (board flipped);
  - the engine-failure message;
  - every Claude path, with a stand-in sampler (prompts grounded, unverified moves flagged, the hint stripped of moves);
  - every view at 390 px with no element outside the screen.
  Real Claude answers could not be exercised headless.

### Step 4 (done): odds fitted on human games, Maia, masters
- **Odds** (`data/models/odds.json`, `tools/odds/`, report `tools/odds/ODDS_REPORT.md`):
  - An ordered logit per rating band and game phase, in Stockfish 17.1 centipawns. Lichess evals were mapped with sf17 = 3.7 + 0.61·lichess, R² 0.92, from 1,584 positions re-evaluated at depth 14.
  - Fitted on 30,568 rated rapid and classical Lichess games, using only positions after each game's puzzle blunder (the dataset's selection bias makes earlier positions unusable).
  - Held-out log loss is 0.500 (CI 0.484–0.516), against 0.584 for the provisional curve.
  - **Bands under 1500, including the student's 1100, are extrapolated**: the puzzle generator skips games with a player rated 1500 or below. The odds bar says "مستقرأ".
  - `js/prob.js` takes the phase from the FEN and the student's band from `Prob.band` (= the opponent rating, which follows results). A forced mate counts as ±8 pawns (humans miss mates); only checkmate is certain.
  - Move classes are slightly milder (+0.3 → −0.8 is an inaccuracy, was a mistake). `tools/odds/check_prob.mjs`: PASS (442 checks).
- **Maia-1** (`engines/maia/`, `js/human.js`, report `tools/maia/MAIA_REPORT.md`):
  - The nine networks (1100–1900) run in a Web Worker: 1.7 MB each, about 9 ms per move.
  - The JS port matches the numpy reference to 3e-6, with the same top move on all 377 test positions.
  - Move-matching on held-out games: 53.0% [51.8–54.2], in line with the Maia-1 paper. Castling and queen-promotion encodings are confirmed by controls.
  - Not validated at 1000–1499 (no such players in the data).
- **Opponent = Maia**: a move is sampled from Maia's probabilities (T = 1; T = 1.3 below 1100, as fitted for sub-1000 players; never a move under 1%). Weakened Stockfish takes over only if Maia fails, and each such fallback is counted in the game.
- **Players at your level**:
  - Every move card in Play shows how many players at the student's level play the move and their most common choice. It flags a common choice that Stockfish rates as weak ("a position many at your level get wrong") and a common mistake.
  - Watch shows, for each move, what a ~1100 player would have played in that seat. Review key moments show the same line.
  - The data also goes to Claude's explanation.
- **Masters** (`data/masters/`, `js/masters.js`, `tools/masters_tree/`):
  - KingBase 2017: 1,796,809 master games, 1990–2017. The first 24 plies, positions reached in 75+ games: 39,021 positions in 5 shards of about 1.15 MB each, loaded on first use.
  - Opening names come from lichess chess-openings (CC0): 3,865 positions.
  - Play shows the masters' share and score for each move while the game is in the tree, the opening's name above the board, and when the game leaves known positions. Watch shows the same per move; Review shows the opening and how long the student stayed in theory.
- Tested headless: Play as White with Maia (no fallbacks, no errors), Watch cards with both lines, and the odds check.

### Step 5 (done): Chapter 1 end to end
- **Learn** (`data/curriculum/ch01/learn.json`, `js/learn.js`): six slides on the board (centre, development, "what is attacked?" before castling, castling, the early queen, Scholar's mate), each with a task. The lesson ends with the chapter checklist, which is saved to the chapter page.
  - Every accepted move and every explanation was checked by `tools/verify_lesson.mjs` with Stockfish 17.1 at depth 20: each accepted move is within 60 cp of best, and every concrete claim holds (legal, check, mate). Result: PASS.
  - The verifier corrected four draft claims: 5.O-O there loses e4 to Nxe4; 2...Nf6 against Qh5 is not a mistake; 3...Qf6 and 2.Bb5 were removed from the accepted moves.
  - A move outside the lists is judged live by Stockfish, and the answer is shown after two tries.
- **Watch**: two new narrated coach-vs-Maia-1100 games, generated by `tools/gen_demo.mjs` and chosen because Black breaks opening principles and gets punished:
  - "عقاب الوزير المبكر" (2...Qf6, pawn moves, White develops and wins material);
  - "الملك المكشوف بعد f6" (2...f6, Nxe5 sacrifice, Qh5+ wins the rook).
  - Analysed at depth 20; every bracketed move passes `build_demo.mjs`. Before building, the narration was checked by hand against the lines, which caught two overstatements.
  - The outros say honestly that the coach never castled, because both games were won first.
- **Warm-ups** (`js/warmup.js`): mistake cards from coached games (drop ≥ 10) appear on the journey page when due, up to 5 per session. They are solved with the tap solver (move-type hint ladder, refutation) and scheduled by SM-2.
- **Completion rule**: a game that ends before the student's 10th move cannot be judged on the checklist, so it now neither counts nor takes a slot in the "last 3" window. (The run-through exposed this: a 7-move mating win had been counted as non-qualifying.)
- **Full run-through** (headless, fresh profile), all with no page errors:
  - the lesson was solved and all three demos were watched to the end;
  - three games against Maia, a mate in 7 and two 20-move games each scoring 5/5 on the checklist, and the reviews rendered;
  - all four stages show done;
  - the rule logic was checked separately: an unjudgeable game is skipped, a 3/5 game breaks the run, and three qualifying games complete Chapter 1 and unlock Chapter 2;
  - every view at 390 px with nothing off-screen.
- Not testable headless: Claude's live answers (the stand-in test in Step 3 covers the code paths).
- Next: chapters 2–17, one at a time. Each needs its lesson, demos, play configuration and the rule metric its completion depends on.

### Chapter 2 (done): الأمان أولًا (safety first)
- **Learn** (`data/curriculum/ch02/learn.json`): six slides. Four positions come from real Lichess games between players rated about 1600, found by scanning the puzzle-game dataset for early pieces that were left hanging and then won. The slides cover:
  - taking a bishop left hanging (London, 5...Bf5?? Qxf5);
  - the Ng5 threat against f7 in the Two Knights (4...d5);
  - two threats at once (Qg6 saves the queen and defends Bh3 indirectly);
  - counting attackers and defenders on f6 (Be7; 6...Nd4 is the hope-chess move from the real game);
  - "who takes after me?" before Nxe5 in the Italian;
  - a blunder check, replaying slide 1's position from Black's side before the mistake.
  - `verify_lesson.mjs` now reads each slide's claims from the lesson JSON (Chapter 1's claims were moved there). An accepted move now fails only when it is more than 60 cp from best or clearly losing (below −150), because the blunder-check slide starts at about −0.7. Both lessons PASS at depth 20.
- **Watch**: two new games from `gen_demo.mjs`, which now takes the coach's colour and logs "safety events":
  - "الملك يحمي قطعتين" (coach as White): Nxe5 removes the knight attacking c4; then the king is the only defender of both d8 and f7, so Bxf7+ Kxf7 Qxd8; then Qd5+ forks a knight left hanging. At the end the coach does not take a8, because the h8 rook defends it (`verify` line Qxa8 Rxa8).
  - "الوزير أمام الملك" (coach as Black with 1...e5): White opens the e-file in front of Qe2/Ke1, and Re8 wins the queen.
  - Both games pass `build_demo.mjs`. Every candidate's "why" was compared with its Stockfish score, and three texts were softened.
- **Play** (only in the safety chapter):
  - The opponent's threats are not announced. After every opponent move the coach asks the safety questions instead. "بماذا أفكر الآن؟" reveals the threat with an arrow and counts as a hint.
  - Claude's comment on the opponent's move is told not to name threats or attacked pieces.
  - A tap-only blunder check runs before each move: the move is shown but not played, with three questions and the buttons "play it" / "change it". It can be switched off in the panel, and changed moves are counted.
  - A live safety counter shows the pieces left hanging and the threats missed against the limit of one each, plus the chapter streak.
- **Review**: a safety panel lists every hanging piece and missed threat with the coach's note (taken-back attempts still count) and gives this game's verdict. Hanging pieces and missed threats are always key moments.
- **Rule**:
  - A game is judged after 15 of your moves; a shorter game counts only if it already broke a limit.
  - A game you end early never counts for you, but if it broke a limit it still resets the streak, so abandoning a bad game cannot hide it.
  - 3 judged games in a row are needed.
- **Tests** (headless, no page errors):
  - rule logic on synthetic games;
  - the lesson solved, including a wrong Bf5 showing its explanation;
  - both demos watched to the end;
  - one game with the check step and a "change it", hidden threats (no "يهدد:" in the feed; the hint shows it), and a deliberate hanging move taken back that still counted as 1;
  - three 22-move games by a Stockfish-depth-11 student (0 hanging, 0 missed, 2 and 4 threats handled) that complete Chapter 2 and unlock Chapter 3;
  - learn, play and review at 390 px with nothing off-screen.
- **Hint button (all chapters, 2026-10-20, by request)**: "تلميح: أفضل نقلة" now shows Stockfish's best move with a green arrow, your chances after it, why it is good, the line Stockfish expects and any moves close in strength. The explanation is built in the page from the move and the position (capture, check, the threat it answers, development, castling, centre, "the only good move"), so it makes no Claude call and costs no usage. The questions that help you find the move yourself sit under it, folded. Each hint is still counted.
- Limitation: a piece is counted as "hanging" or a threat as "missed" only when the move costs 10+ points and Stockfish's reply actually wins that material, so a hang the opponent cannot exploit is not counted.

### Chapter 3 (done) and a new stage for every chapter: C. مواقف (positions), 2026-10-21
The user asked for training beyond whole games and puzzles: endless positions on each chapter's theme, taken from real players' games, and played "like an engine", with every move thought through. Whole games stay as they were.
- **Stage C, مواقف** (`js/drill.js`); the stages are now A Learn, B Watch, C Positions, D Play, E Review. Each position is played several moves deep against Stockfish's best defence. Every move goes through an engine's routine:
  - tap up to 3 candidate moves on the board; nothing is played, they are drawn as arrows;
  - choose one of them;
  - Stockfish scores each candidate (with `searchmoves`, a new `Engine.analyse` option) next to its own top 3. The card says whether the best move was among your candidates and gives the reasons from `bestMoveWhy`.
  - Mate positions are judged by mate distance: the shortest mate, a slower mate, a lost mate, or stalemate.
  - A "fast" switch skips the candidate step.
  - A position you get wrong comes back 10 minutes later at the earliest.
  - Everything is computed in the page; there are no Claude calls (chat is still there if you ask).
  - The stage counts as done after 10 positions.
- **Position pools** (`tools/positions/build_pools.py`, from 51,200 Lichess games with server analysis): `data/positions/`
  - ch01-opening: 3000 balanced positions at plies 8–16, players rated 1000–1800;
  - ch02-safety: 2500 positions just before a real move that lost 250+ cp while a safe move existed; the card later shows the move actually played;
  - ch02-punish: 2500 positions just after such a move;
  - ch03-mates: 3000 forced mates in 1–4, from ply 20 on.
  - Spot check against Stockfish 17.1 on 40 per pool: opening between −128 and +165 cp; safety at −50 or better for the mover; punish +99 to +598; mates found in 39/40.
- **Chapter 3 (الكش مات الأساسي)**:
  - Learn: six FEN slides: back-rank mate, ladder mate, the KQK box (Qc6, a knight's move away), stalemate (Qc7 stalemates, Qb7#), KRK cutting off (Ra7) and the final opposition mate. `verify_lesson.mjs` now takes `fen` slides, a `stalemate` claim and mate-distance acceptance (at most one move slower). PASS at depth 26; depth-dependent mate counts were removed from the texts.
  - Watch: KQK and KRK, Stockfish against the longest defence, narrated; built with `verify` Qb3 = stalemate.
  - Positions: random KQK and KRK (generated in the page, Stockfish mate distance 3–8 and 3–15), plus the real-game mates.
  - Rule `mates`: KQK in 10 moves or fewer and KRK in 20 or fewer, twice each, no stalemate, from the Positions stage.
- **Opening a chapter early**: a locked chapter has a "افتح هذا الفصل الآن" button (`chState(n).unlocked`); the previous chapter stays incomplete in the data.
- **Tests** (headless, no page errors):
  - the opening drill with candidates (4/4 moves, best among candidates 4/4);
  - the safety drill in fast mode, showing the real game's move;
  - two KQK and two KRK solved; the rule went 1/4 to 4/4 and opened Chapter 4;
  - a real-game mate;
  - the Chapter 3 lesson and both demos;
  - all at 390 px with nothing off-screen.

### Techniques per level, the move explorer, the plan box (2026-10-23)
The user asked to be trained, not only to play. They wanted techniques to master at each level (where to put a piece and why, which square not to leave and why, where not to put the king), situations to practise each one, every available move explained with advice, board vision ("see where the queen goes"), and always a plan. They specifically liked the "queen a knight's jump away" advice. Everything is computed in the page (Stockfish and position facts); there are no Claude calls.
- **Techniques** (`data/curriculum/techniques.json`, `js/coach.js`): a panel on each chapter page. Each technique has a rule, why, what not to do and how to see it on the board, plus endless positions and a mastery score (mastered at 8 correct out of the last 10).
  - Chapter 1: knights to f3/c3, a centre pawn, the bishop on an open diagonal, castling and not leaving the king in the centre, and vision: what your queen attacks.
  - Chapter 2: save an attacked piece or take the attacker; protect without moving (and don't move a defender); take what is loose; checks first; vision: your undefended pieces, and what the opponent attacks.
  - Chapter 3: the queen a knight's jump away, the rook cuts while the king walks, back-rank mate, mate in one, and vision: the lone king's squares.
- **Technique tags** (`js/techniques.js`, shared by the browser and Node): `tools/positions/tag_pools.mjs` stores Stockfish's best move at depth 13 and its tags on every pool item. For example, opening knight 405, centre 446, bishop 339, castle 147; safety save 309, cover 67; punish take 492, check 580; mates backrank 617, mate-in-1 266.
  - A technique drill draws only positions whose best move is that technique.
  - An answer counts as correct when it uses the technique and loses at most 5 points, or is as good as the best move (within 1).
  - Basic mates (random KQK/KRK) are judged by mate distance.
- **Move explorer**:
  - After each technique answer, tap any of your pieces to see what it attacks and protects (marked on the board) and every move it can make, each scored by Stockfish (`searchmoves`) and coloured on the board (green, yellow, red).
  - Each move lists what it does (reasons and technique tags) and what it risks: pieces it leaves loose (including "the moving piece was their defender"), the opponent's best reply, stalemate, and the chapter's "don't" rules (knight on the rim, early queen, king walk, f-pawn, rim pawns).
  - "اشرح كل النقلات المتاحة" lists Stockfish's top 6 moves explained, plus yours.
  - In Play, the explorer is a toggle that counts as a hint; in Positions it is a "help" checkbox.
- **Plan box** ("خطتك الآن") in Play, Positions and technique drills, computed from the position: check, loose pieces on either side (hidden in the safety chapter), checks available, the KQK/KRK method, opening development/centre/castling, the worst piece (fewest moves), the enemy king's open files, isolated pawns, and in endings the king and passed pawns.
- Tests (headless, no page errors):
  - the technique panel;
  - a knight drill (a correct and a wrong answer with reasons and risks), the explorer and all-moves list;
  - vision tasks (queen and king box);
  - the KQK knight-jump technique;
  - Play with the plan and explorer;
  - 390 px with nothing off-screen.

### Advice to get better, with every training (2026-10-23)
The user asked for advice with every training: the best way to do it and the fastest way (for example, how to count unprotected pieces).
- Every technique and every Positions pool now has **أفضل طريقة** (a numbered method, step by step) and **أسرع طريقة** (the shortcut). Examples: for unprotected pieces, start with your advanced pieces and knights; for what the opponent attacks, start with their knights; for queen reach, start with the diagonals; for KQK, move the queen in the same direction the king moved.
- After every answer there is a **نصيحة لتتحسن** box (`visionAdvice`, `moveAdvice`, `drillAdvice` in `js/coach.js` and `js/drill.js`). It explains what you personally missed and why:
  - a diagonal versus a straight line;
  - the defender you overlooked and how it defends (a pawn diagonally forward, a knight's jump);
  - the attacker of each piece you missed;
  - free squares versus attacked squares around the king;
  - a correct move that is not the technique;
  - a loose piece left behind;
  - how often the best move was among your candidates.
- It also gives your time against your own average: per technique the last 10 answers; per pool a running average per move. When you are slower, it gives the shortcut.
- Tests: headless runs of the technique, vision and Positions drills show the method panels and advice, with no page errors and nothing off-screen at 390 px.

### Chapter 4 (done): التكتيك كأفكار, 2026-10-23
- **Motif tags** (`js/techniques.js`): fork (and knight fork), pin (setting one up, or attacking a pinned piece), skewer, discovered attack and removing the defender, computed statically for a move. Stockfish's choice of that move is what makes it a working tactic. Pins and skewers ignore a pawn in front, and a skewer needs a winnable piece behind.
- **Pool** `data/positions/ch04-tactics.json` (`tools/positions/build_tactics.py`, then `tag_pools.mjs`):
  - 7000 positions right after a real opponent's mistake or blunder (the mover gains 250+ cp), tagged at depth 13;
  - 2472 kept whose best move carries a motif: fork 1446 (knight fork 445), discovered 517, pin 465, removal 307, skewer 130;
  - every other pool was re-tagged with the motifs too.
- **Learn**: six FEN slides, verified (PASS at depth 20, which caught a missing recapture pawn and an unbalanced position):
  - the knight fork Nc7+;
  - the queen double attack Qd3+;
  - attacking a pinned knight with a pawn (d5, not Rxe6+);
  - the skewer Bg2+;
  - the discovered attack Nd4+;
  - removing the defender Bxc6.
- **Watch**: two coach-vs-Maia games, found by scanning earlier generated games for coach moves that carry motifs:
  - Bg4's pin backfires (Bxf7+, then Ng5+ uncovers the queen on g4), then Ne6 and dxe5 forks;
  - as Black: Bb4 pins c3, Qa5 adds a second attacker, then Bxc3+ and the Qxc3+ fork, and finally the e5 pawn fork.
- **Techniques**: fork, pin, skewer, discovered attack, removing the defender, plus vision of the opponent's unprotected pieces, each with best and fastest ways. **Positions**: the tactics pool, 3 moves each.
- **Rule `tactics`**: chances are the opponent's errors that gave you 10+ points in Chapter 4 games, and a chance is used when you kept it. The rule needs 5 or more chances, 60% or more used, and the last game within the safety limits.
- Tests (headless, no page errors):
  - rule logic on synthetic games: under 5 chances; 4 of 6 met; unsafe last game not met;
  - lesson, both demos, the Positions drill, three technique drills and the vision task;
  - 390 px with nothing off-screen.

### Chapter 6 (done): من الافتتاح إلى وسط اللعب: صنع خطة, 2026-10-26
The user skipped Chapter 5 ("I have all basics"); it can still be opened with the button.
- **Plan tags** (`js/techniques.js`):
  - `openfile`: a rook moves to a file without your pawns;
  - `worst`: your least mobile minor piece or rook gains 3 or more moves;
  - `break`: a pawn move that touches or takes an enemy pawn;
  - `outpost`: a knight or bishop in the enemy half, guarded by a pawn and safe from enemy pawns.
- **Pool** `data/positions/ch06-plans.json`:
  - built by `tools/positions/build_plans.py` and `tag_plans.mjs`;
  - 21,600 positions from moves 11–25 of 5,400 KingBase games between players rated 2300+, in six opening groups;
  - 3,732 where the master's move is a plan move, and 3,298 kept where Stockfish (depth 13) puts that move within 40 cp of best in a balanced position: break 1867, openfile 1071, worst 286, outpost 190.
  - Technique drills filter on the master's own move tags (`mt`) and show "the master played …" after each answer.
- **Learn**: five slides (PASS at depth 20; texts aligned with the scores):
  - end of the opening, in the Giuoco Pianissimo;
  - worst piece: Nf1 in the same position, on its way to g3;
  - open file: Rfd1 from Ehlvest–Huebner 2016;
  - outpost: Nd5 from Adams–Van der Sterren 1996;
  - the QGD Tartakower break c5.
- **Watch**: Lu Shanglei–Ganguly 2016 (Italian), narrated move by move: Re1 frees f1, then Nbd2-f1-g3, Bxe6 to leave a weak e6, the d4 break, e5 for space, then f4-f5-f6 where the pawns point. The plan line changes when the centre closes.
- **Techniques**: worst piece, open file, pawn break, outpost, each with best and fastest ways. **Positions**: the master plans pool.
- **Plan box**, for every chapter in the middlegame: open or half-open files without your rook, available pawn breaks, and outposts your knight can reach.
- **Play (Chapter 6)**: on moves 11–30, if Stockfish's move is a plan move and yours is not, the card says "خطة Stockfish هنا: …".
- **Rule `middlegame_quality`**: `computeMetrics` adds `mgN`/`mgDrop` (moves 11–30). The rule needs the last 3 games with 10+ such moves each at an average drop of 3 or less, and within the safety limits.
- Tests (headless, no page errors):
  - rule cases;
  - lesson, demo, Positions with the master source shown;
  - all four technique drills;
  - Play with the plan box;
  - 390 px with nothing off-screen.

### Chapter 7 (done): بنى البيادق وخططها, 2026-10-30
- **Structure detector** `Tech.structure(fen)`, from the pawns only: IQP, hanging pawns, Carlsbad (in both colours), chain (French e5/d4 or King's Indian d5/e4) and open centre. `Tech.structPlan(fen, uci)` says whether a move follows the classic plan for the side that plays it:
  - IQP, its owner: push, e5/c5, or a piece toward the king; the other side: blockade the square in front, trade equal pieces, or add pressure;
  - hanging pawns: their owner pushes one; the other side adds pressure;
  - Carlsbad: the minority attack (a- or b-pawn, rook to the b- or c-file); the other side plays on the kingside;
  - chain: a pawn break;
  - open centre: piece activity.
- **Pool** `data/positions/ch07-structures.json`:
  - built by `tools/positions/build_structures.py` and `tag_structures.mjs`;
  - 122,295 KingBase positions (moves 12–30, players 2300+, 10,500 games in seven opening groups), classified into structures;
  - up to 900 per structure checked with Stockfish (master move within 40 cp, balanced);
  - 700 kept per structure, 3,500 in all.
- **Learn**: five master positions (PASS):
  - IQP d5 (Blauert–Holmsten 2001);
  - blockade Nd5 against the IQP (Babula–Klenburg 2001);
  - minority attack b5 (Riazantsev–Magalashvili 2005);
  - French chain h5, playing where the pawns point (Rodriguez–Almeida 2004);
  - hanging pawns d5 (Brunner–Bailet 2016).
- **Watch**: Volkov–Blagojevic 2005, QGD Exchange (which the user meets as Black). The plan follows Rab1, b4, b5; then the plan changes when d5 becomes isolated: Nd4 blockade, the c-file, Rc7.
- **Techniques**: IQP (own), IQP (against), Carlsbad minority, chain, hanging pawns, filtered by structure and by whose structure it is. "Used the technique" means `structPlan` recognises the move.
- **Play**: besides a full game, a button per structure starts the game from a random master position in that structure, with you on the side to move, against the usual opponent. Games accept a start FEN (`start`, `startNote`).
- **Plan box**: its first line names the structure and the plan for your side, in every chapter.
- **Rule `structure_quality`**: `computeMetrics` adds `stN`/`stDrop` (your moves played in a recognised structure). The rule needs 30 or more such moves across the chapter's games with an average drop of 3 or less.
- Caught in testing: a global `STRUCT_AR` collided with one in `practice/modes.js` and would have stopped `play.js` from loading. It was renamed `STRUCTS` before publishing. The Chapter 1 regression run (Play, explorer, plan box) passes.
- Tests (headless, no page errors):
  - rule cases;
  - lesson and demo;
  - Positions with the master source shown;
  - five technique drills;
  - Play from a Carlsbad master position (`stN` counted);
  - 390 px with nothing off-screen.

### Chapter 8 (done): ذخيرتي الافتتاحية, 2026-11-04
- **Repertoire tree** `data/curriculum/ch08/repertoire.json` (`tools/repertoire/build_rep.mjs`):
  - built from the masters tree (KingBase, positions with 75+ games) and checked with Stockfish 17.1 at depth 14;
  - for "my" moves: the first move of a preference list that masters play (5%+) and that Stockfish puts within 35 cp of best; otherwise the most-played master move within 35 cp; otherwise Stockfish's best (80 such fallbacks);
  - opponent replies with 8%+ of master games are followed (up to 4), up to my 8th move;
  - the Italian move list applies only after 1.e4 e5; against other defences, classical moves;
  - 504 positions: White 211; Black 129 against 1.e4, 82 against 1.d4 (QGD), 82 against 1.c4 and 1.Nf3. Each stores its group, the path that reaches it, master share and score, and the alternatives.
  - Main lines: Italian 3...Bc5 4.c3 Nf6 5.d3 d6 6.O-O; Black 3.Bc4 Bc5 4.c3 Nf6 5.d3 d6; QGD 3.Nc3 Nf6 4.cxd5 exd5, or Bg5 Be7.
- **Trainer** (`js/repertoire.js`, technique kind `rep`): asks for your repertoire move in random positions from the tree, shallower ones a little more often, with misses coming back after 10 minutes. The feedback shows:
  - master share and score for your move and for the repertoire move;
  - the idea, from `bestMoveWhy` and the move's tags;
  - the usual continuation (the masters' reply, then your next repertoire move) and the other master moves;
  - whether your move was "good but not your repertoire" or weaker, and your time.
- **Learn**: six slides (PASS): 4.c3 in the Italian; 4.d3 against the Two Knights; 3...Bc5 as Black; 2...e6 in the QGD; 4...Be7 against Bg5; principles when the opponent leaves the book (2.Qh5 Nc6).
- **Watch**: Karpov–Gelfand 2009 (QGD; Black takes on c4 after the bishop has moved, frees with c5, wins after Ba6+), plus the Chapter 6 Italian master game.
- **Positions**: real Lichess openings: play your repertoire, or the principles once out of book.
- **Play**: each of your moves gets "inside your repertoire" or "you left your repertoire: the repertoire move here is …", and a card appears when the opponent leaves the book. `computeMetrics` adds `repOwn`, `repLeftMe` (you left the book before your 6th move) and `openLoss` (average drop over your first 10 moves).
- **Rule `repertoire`**: 4 of the last 5 games of 10+ moves in which you did not leave the book before your 6th move and your opening loss was 2 or less.
- Tests (headless, no page errors):
  - rule cases;
  - lesson, both demos;
  - the trainer for White (right), against 1.e4 (wrong, with feedback) and against 1.d4/others (right);
  - Play with repertoire notes and metrics;
  - 390 px with nothing off-screen.
  - New globals were checked against all scripts for name clashes.

### "What the engine thinks", numbered arrows 1-5 (2026-11-06, by request)
- `js/think.js` `ThinkPanel(el, board, fen, uci)`: Stockfish's line after a move (the move plus 4 best replies, depth 15):
  - numbered arrows 1–5 on the board, green for your moves and red for the opponent's (Board arrows take `n`, drawn as a numbered disc mid-shaft);
  - a numbered list saying what each move does: `bestMoveWhy` and technique tags for your moves; captures, checks, rescues and ideas for the opponent's;
  - a verdict: where the line ends (material won or given, mate) and your chances now and at the end.
  - "التالية / السابقة" plays the line on the board step by step (each step shows the next numbered arrow); "كل الأسهم" shows all five; "عودة إلى موقفي" restores the board exactly as it was (position, arrows, whether it takes moves).
- Where it appears:
  - Play: the hint ("ماذا يفكر المحرك بعدها؟"), and the move card's "الأفضل كان …" and "ماذا يحدث بعد نقلتي؟", which now use the panel. It opens only on your turn, so the opponent's move cannot redraw the board under it.
  - Positions: every rated move, for Stockfish's best, not while the opponent is replying.
  - Technique drills: after an answer, and on every move of the "all moves" and piece-explorer lists.
  - Repertoire trainer: after the repertoire move.
- Tests (headless, no page errors):
  - in Play the hint opens the panel with arrows 1–5; stepping, then back, restores the game position and the game continues;
  - the technique drill and the explained lists open the panel;
  - at 390 px nothing is off-screen; this caught SVG labels whose font came from the page, now fixed with an explicit size.

### تدريب العين: board vision (2026-11-06, by request)
- **The gym** (`js/vision.js`, a panel on the journey page): seven strategies (a fixed scan order, lines not squares, knights first, loose pieces drop off, what changed, easy to hard, the lens as training wheels) and nine tap-only drills on real-game positions:
  - **مدى القطعة**: every square one framed piece reaches;
  - **ماذا أحمي؟**: your defended pieces;
  - **ماذا أهاجم؟**: enemy pieces you attack;
  - **ماذا يهاجمني؟**: your pieces under attack;
  - **القطع غير المحمية**: your loose pieces;
  - **من يحمي هذه القطعة؟**: the defenders of one framed piece;
  - **عُدّ**: number chips for attackers and defenders, with whether the piece is in danger;
  - **ماذا تغيّر؟**: a master's real move (from the Chapter 6 pool); tap what it newly attacks, discovered attacks included;
  - **ومضة**: look 8/6/4 seconds, the pieces vanish, tap from memory (unlocks at level 2).
  - Attacks are lines of sight (`Facts.attackers`); pins are ignored.
- **Levels**:
  - level 1 uses positions with at most 16 pieces, level 2 at most 24, level 3 any, and pawns count at level 3;
  - you move up at 9 of the last 10 correct with an average time of 25 seconds or less (20 at level 2), and drop a level at 1 or fewer of the last 5.
- **Each question** has a live clock, the method and shortcut, and marks: hit green, missed yellow, extra red. Advice per square names the piece and how it reaches (knight's jump, pawn diagonally forward, on the file, rank or diagonal), discovered attacks included. You also get your time against your average.
- **Daily set**: 10 questions weighted toward your weakest drills; sessions are logged with right answers and average time.
- **Vision lens in Play** ("عدسة الرؤية"):
  - your pieces: under threat and winnable (red), attacked but defended (orange), loose (yellow dot), defended (green dot);
  - enemy pieces: you attack them (blue), you can win them (green).
  - In the safety chapter the threat layers are off. Moves played with the lens on are counted and mentioned in the review.
- Tests (headless, no page errors): every drill answered right and wrong (with advice); level-up 1→2 unlocks the flash drill; a daily 10 (6/10 logged); the lens in Play (after 1.e4 d5, e4 is shown threatened and d5 attacked); 390 px with nothing off-screen.

### New way of teaching: جلسة اليوم (2026-11-10, by request: "still I didn't make any progress")

Diagnosis from the user's data (83 games, read with ArtifactData):
- 52 of 78 finished games were left unfinished, 33 of them right after a mistake.
- Hints: 0.33 per move in the last 25 games. With hints the blunder rate looked low (3.3 per 100 moves). Without hints it stayed high (11.0 → 8.5 per 100) against stronger opponents.
- Of 189 bad moves, 67 were missed threats and 51 were pieces left hanging (62%). Most came in the first 20 moves.
- Technique drills were thin (t2-save 1/6, t4-pin 4/10), with one vision session.

User choices:
- a daily guided session;
- a hint that teaches instead of giving the best move;
- the opponent kept at 1900-2000;
- every game finished.

What changed:
- **Home = جلسة اليوم** (`js/today.js`, `renderDaily`). The chapter map is still below it as «المكتبة». The session has five steps. Any step can be started; the next one is highlighted.
  1. **إحماء العين**: 5 vision questions, weakest drills first. When the last game had 2 or more safety errors, the first two are «ماذا تغيّر؟».
  2. **Skill of the day**: the first unmastered skill of a 31-skill ladder in 6 levels (safety, opportunities, opening, finishing, plans, structures; `SKILLS`). A skill is 10 positions and is mastered at 8/10 answered without help (the explain-moves button marks that answer as helped). A mastered skill comes back as a 5-position review after 7 and 21 days. Under 4/5 un-masters it.
  3. **أخطاؤك أنت**: up to 5 warm cards from your own games. When none are due, the cards due soonest.
  4. **One full game**: colours alternate; the chapter is the skill's chapter, so its flags apply (level 1 = the safety chapter: threats not announced, check questions on). An open game is resumed.
  5. **The review of that game.**
  The session also shows a streak, the skill ladder and «مستواك الحقيقي»:
  - blunders, safety errors (hung + missed) and average drop per 100 own moves played without help, the last 100 against the 100 before, abandoned games included;
  - old games count only if the whole game had ≤1 hint.
  On the user's data: last 100 = 7 blunders, 10 safety errors, drop 4.7; the 100 before = 6, 7, 3.6. These are the numbers that must fall.
- **Teaching hint** (`play.js showHint`): three steps, each counted on the move as `rec.hint` (1-3).
  1. «أين أنظر؟» marks the square that matters with a question. The order is: the check, the opponent's threatening piece, your loose pieces, the target of a winning capture, the enemy king, the pieces a tactic hits, else the key square.
  2. «ما الفكرة؟» names the idea (from `Tech.tagsOf`: save, take, fork, castle…; out of check, how the check is met; "the only legal move") and marks the piece that moves.
  3. «اختر من ثلاث»: the best move among two decoys (Maia ~1500 moves, then Stockfish's next lines, never a move within 3 points of the best). A wrong pick is explained (chances, risks, the reply) and the other two stay open. You play the move yourself.
  The best move is shown only after your move. The move explorer counts as level 3 and the lens as level 1 (`rec.hint`); metrics add `hintMoves`/`freeMoves`.
- **Every game is finished**:
  - the «أنهِ وراجع» button is gone; resigning asks once (with a reason to play on) and counts as a loss;
  - no new game starts while any game is open (resume only, from any chapter); `abandonGame` is no longer called on a new start.
  - Once (`dailyMigrate`), the open games left by the old flow are closed, except the most recent, which is kept to finish.
- **Opponent**: `OPP_FLOOR = 1900`; wins move it up to 2000 and losses no lower than 1900.
- **Session hooks**:
  - `TechniqueSession`/`RepSession(root, n, T, {count, onBack, onDone})`, `vgRun(root, only, {count, prefer, onBack, onDone})`, `startWarmup({max, any, onBack, onDone})`, `PlayGame({…, onBack})` (returns `G`), `openReview(n, G, {onBack})`;
  - `todaySync(G, reviewed)` marks the game and review steps, also for a game finished from the library.
- New technique `t2-safe` (tag `any`: every ch02-safety position where a real player blundered; correct = within 5 points).
- Tests (`daily.mjs` headless, on a copy of the user's data, no page errors):
  - migration left 1 open game, opponent 1900;
  - warm-up 4/5;
  - the vision skill mastered at 8/10, then the technique set 9/10 with one helped answer not counted;
  - 5 own-mistake cards solved;
  - the library play page shows only «أكمل المباراة»;
  - the resumed game: hint steps 1-3 (in check: king and attacker marked), the pick, `rec.hint` 3 then 0;
  - resign asks first;
  - the game and review steps are marked; the next game is Black after White at 1900;
  - 390 px with nothing off-screen; the Practice view still works.
  A clash (`renderToday` already existed in practice.js) was caught and renamed `renderDaily`.

### خطوطي: lines in memory, a plan at the end of each, and «where do I attack?» (2026-11-10, by request)

The user's request: "I don't know how to start, or to have a plan, or where to attack. I want to be like a machine with a brain: save the moves in my head, then upgrade them, with guidance."

- **Data** (`tools/repertoire/build_lines.mjs` → `data/curriculum/ch08/lines.json`, 103 KB): every leaf of the chapter-8 repertoire tree, 241 lines (95 White, 64 vs 1.e4, 45 vs 1.d4, 37 vs 1.c4/1.Nf3). Each line has:
  - `w`, how often you meet it: 0.5 × the product of master reply shares (× White's first-move share for Black lines), so both colours sort together;
  - `sh`, the master share of each move;
  - the opening name and family;
  - `cont`: masters' most played continuation (50+ games), up to 4 more own moves, each within 50 cp of Stockfish 17.1 at depth 14 (2 continuations were cut);
  - `end`: Stockfish at depth 16 at the end of the line (cp and an 8-ply best line).
- **`Tech.compass(fen, side)`** (techniques.js, engine-free, Node-testable) answers «أين أهاجم؟»: queenside, centre or kingside, with weighted reasons and the pawn levers on that wing. The reasons:
  - the enemy king: opposite castling means a pawn storm; same-side castling means attack with pieces; an uncastled king counts only if a d/e file is free of your pawns or it can no longer castle;
  - space; the direction of a blocked pawn chain (a blocked base preferred, so e4-d5 in the King's Indian);
  - half-open files, isolated enemy pawns, hooks (opposite castling only), where your pieces aim;
  - the structure's classic plan (Carlsbad minority attack, IQP, hanging pawns).
  
  Checked on classic positions: King's Indian (White queenside with c5, Black kingside), French chain (kingside), Carlsbad (White queenside), opposite-castled Sicilian (kingside, g4/f4), IQP (kingside), QGD as Black (queenside, c5/b5).
  
  `Tech.wingOfMoves(fen, sans, side)` gives the wing a sequence of moves plays on, used to compare with what masters and Stockfish played.
- **`js/lines.js`**:
  - **Move ideas** (`moveIdeas`), computed from the position and the rest of the line, never free text: develops, castles, centre pawn, a new threat, aims at a point only the king defends, pressure, defends, saves, steps away before a pawn can chase it, prevents (squares the pawn now covers where enemy pieces could go), prepares a 4th-rank centre push or a push the line plays later, luft, vacates a square for a later move (only if it stays empty: castling first puts a rook there), the first step of a manoeuvre (captures end it), and a rook to a half-open/open file. Each move also gets a short label to remember it by (e.g. "تمنع Nd4 + تحضير d4" for c3).
  - Over all 4938 own moves at all levels: no errors, and 127 fall back to "quiet improvement".
  - **Learn**: step through the line with the ideas, the master shares and arrows. The move strip labels your moves.
  - **Recall**: play your moves from memory; the replies come by themselves. A wrong move gets:
    - the line's move with its idea;
    - Stockfish's comparison ("not a mistake but not your line", or worse by N pawns);
    - you must play the line's move to go on.
    Then SM-2 on the line, and a retry button after mistakes.
  - **Levels**: 1 = first 5 own moves, 2 = the whole line, 3 = plus masters' continuation. A line goes up after 2 recalls without a mistake on different days. 13 lines have only level 1, 139 go to 2, 89 to 3.
  - **Plan card** at the end of what was recalled:
    - the structure, the compass and its levers (arrows on the board);
    - masters' next moves, your moves in them with labels, and their wing;
    - Stockfish's evaluation and line (from the file at the full line's end, live otherwise) with its wing;
    - the three compared honestly ("not fully agreed … what masters played here is more precise").
    From level 2, a quiz «أين تلعب من هنا؟» comes first; the truth is masters' wing, else the compass.
  - `LinesSession` runs due reviews (≤8), then new lines (≤2). `LinesHome` (library «خطوطي») lists families by frequency, with the level and due date of each line, and shows coverage per colour. The memory method is in `MEMORY_TIPS`.
- **Daily session**: a new step 2 «خطوطي: افتتاحي وخطتي» (~8 min), so the session is about 45 min.
- **Daily games** (`PlayGame({rep: true})`, remembered as `G.rep`) get the repertoire notes ("ضمن ذخيرتك" / "خرجت عن ذخيرتك"):
  - inside your line the hint ladder trains the line: step 1 "what's your next move in the line?", step 2 the line move's idea and the piece, step 3 the line move among two decoys;
  - where your line ends, the feed says the plan now leads, not memory, and gives the compass with its levers;
  - the middlegame plan box starts with «أين أهاجم؟».
- Tests (`lines.mjs` headless, no page errors):
  - the library page;
  - two new lines: learn, then recall with one deliberate mistake (Stockfish: 0.8 pawn worse), then the plan card;
  - an upgrade 1→2 (10 → 16 plies) and the level-2 quiz;
  - the daily step (2 lines, summary, step marked);
  - a daily game: in-line hint steps 1-3, the line move picked, the repertoire followed until "انتهى خطك المحفوظ" with the compass card, 7 in-line notes;
  - 390 px with nothing off-screen.
  Caught before publishing: `GROUP_AR` already existed in practice/modes.js (renamed `LINE_GROUP_AR`), and a comment that hid a declaration.

## Earlier state (exam-style version, kept as Practice)

All training modes are built. The user asked for two changes, both done:
1. **No typing anywhere.** Every answer is a tap on the board or on a choice.
2. **No analysis of their own games for now** ("we will come to this when I learn"). The game-diagnosis engine from the first commit (`33e8e7f`, old `index.html`: PGN import, per-ply Stockfish, cause classification, weakness profile) is out of the UI. Mode 6 is marked "later". Bring both back when the user asks.

Published Artifact: https://claude.ai/artifact/TadVmUrWnp6NqKukFfP6Fb

## Files

| Path | What |
|---|---|
| `index.html` | markup, design tokens, CSS, piece SVGs (cburnett, data URIs); loads the scripts below |
| `js/core.js` | helpers, `Store` (Artifact db / localStorage), `Engine` (Stockfish worker queue), Claude wrapper (`sample`), data loading, `Board`, `judgeMove`, SM-2, Elo, `Solver` (tap-only puzzle solver with the Socratic ladder) |
| `js/modes.js` | curated `LIB`, `CHUNKS` catalogue (34 patterns), modes: `ThinkMode`, `CalcMode`, `VizMode`/`Blindfold`, `GuessMode`, `PlayoutMode`, `StructQuestion`, `PatternTestItem` |
| `js/app.js` | state `S`, `record()` (attempts, ratings, cards), task runner, daily session builder, hubs, pattern catalogue, dashboard, plan page, boot |
| `data/puzzles.json` | 2,303 Lichess puzzles (CC0) rated 450-1650, 40 per theme where available. Fields: `i` id, `f` FEN (solver to move), `l`/`ls` opponent's last move, `s` solution UCI, `r` rating, `t` themes |
| `data/playout.json` | 45 winning positions: 5 basic mates/endings + 40 puzzle end positions Stockfish rates +3.5 to +25 for the solver |
| `data/structures.json` | 53 positions from real games: IQP (white/black), Carlsbad, and "none" controls, all with abs(eval) < 2.5 |
| `data/opposition.json` | 13 K+P vs K positions where exactly one king move keeps the result (generated and verified by Stockfish) |
| `data/masters.json` | 7 master games, replayed with chess.js (any illegal move aborts the build) |
| `tools/build_data.mjs` | rebuilds the data files from the flattened Lichess puzzle dump |
| `tools/masters.mjs` | builds `masters.json` |
| `tools/verify.mjs` | Stockfish multipv check for any JSON list of `{id, fen, expect}` |

Data source for puzzles: `github.com/mcognetta/lichess-combined-puzzle-game-db` (first 50k Lichess puzzles + games). lichess.org itself is blocked in this container.

## Modes (all tap-only)

| # | Mode | How it works |
|---|---|---|
| 1 | Thought process | 5 steps: opponent's threat (choice; truth from a null-move search), candidates (tap 2-4 on a static board), choose, blunder check (tap the opponent's best reply on the post-move board, may change move), evaluation (5 choices) + confidence. Scored 0-2 per step, then Claude critiques the process |
| 2 | Calculation | Enter up to 3 lines by tapping on a board that does not move (no legal-move dots). Pick main line, evaluate its end, confidence. Engine walks the main line ply by ply: where it broke (own move loses ≥8 points, or assumed reply ≥10 points worse than best), depth, missed candidates. Peeks are counted |
| 3 | Visualization | 10 levels: square colour, find square (white/black side), knight distance, mental lines of 2/4/6/8 plies from master games, blindfold KQK mate, blindfold 10 moves vs weak engine. ≥80% moves up, <50% moves down |
| 4 | Guess the move | Tap prediction + reason chip. 2 pts for the master's move, 1 if Stockfish rates it within 4 points. Claude explains misses |
| 5 | Play-out | vs Stockfish at chosen Skill Level. Success = mate. Fails if eval drops below +1.5, draw, or move limit. Claude reviews the 3 biggest drops |
| 6 | Self-analysis | **later**, by the user's request |
| 7 | Calibration | Confidence 1-5 before every result. Curve and over/under-confidence gap on the dashboard |
| 8 | Patterns | Learn a chunk with 5 labelled positions, then mixed unlabelled tests (identify the pattern, then solve). Structures: identify + choose the plan |
| 9 | Daily session | ~45 min: viz → review → think (weakest skill) → patterns → review → calc → think (2nd weakest) → 4 timed → review → guess 4 moves → play-out → review |
| 10 | Socratic | Fail 1: find the refutation yourself on the board. Fail 2: move-type hint + Claude question + "show solution" button. Fail 3: solution with a stepper |
| 11 | SRS | Any failure (q<4) becomes a card due in 10 minutes, then SM-2 |
| 12 | Timed | 30/45/60 s by rating, no ladder, separate Elo; dashboard compares timed vs untimed accuracy |

## Data model (Artifact db, owner-only rules)

- `coach/profile`: `ratings{tactics,timed}{r,n}`, `rhist[]`, `viz.level`, `chunks{k:{learned,tests,rec,sol}}`, `guess{gameId:{ply,pts,max}}`, `sessions[]`
- `attempts/<id>`: one per task. Common: `mode, itemId, skill, correct, solvedAt, confidence, seconds, review, session`. Mode-specific: `scores` (think), `depth/length/missed/peeks` (calc), `level/acc` (viz), `pts/max` (guess), `result/strength` (playout), `recognized/chunk/learning` (pattern)
- `cards/<id>`: `type` (solve/calc/playout/struct), `item`, SM-2 fields

## Testing
Headless Chromium runs (scripts were in the scratchpad, not committed) drove every mode end to end: think (incl. ladder), calc, viz, guess, play-out, timed, learning two chunks, mixed test, a failure creating a card, the card's review being rescheduled to 24 h, and state surviving reload. No page errors. Claude calls could not be exercised headless (no viewer); they degrade to Stockfish-only text when `sample` is unavailable.

Bugs found and fixed during testing: an engine-queue deadlock, inverted square colours in viz level 1, and a mixed test that returned one item per chunk.

## Next steps
1. Read the user's data (`ArtifactData` list on `attempts`, `cards`; get `coach/profile`) and tune session weights.
2. When the user asks: re-enable game import + diagnosis (from `33e8e7f`) and build mode 6 tap-only (tap the moves you think were mistakes, then compare).
3. More master games for guess-the-move, chosen per concept; more strategic positions (STS-style) for mode 1.
4. Republish: `index.html` with `files` for `chess.js`, `stockfish.js`, `js/*.js`, `data/*.json`, to the same URL.

## The Grandmaster Path (2026-12-17): the course replaces the journey

The user asked for the whole training style and material to be replaced, starting from the beginning, built like a $10,000 course to make a grandmaster, with each step studied. The design and its sources are in `COURSE.md`: serious solo study (Charness 2005, Burgoyne 2019), the spiral by levels with every lesson tested (Yusupov, Steps Method), Woodpecker cycles, endgames by class (Silman), and candidate moves (Dvoretsky).

- **Page.**
  - The new `index.html` loads only `chess.js`, the piece images, `js/core.js` (Store, Engine, Board, the Solver with its hint ladder, SM-2) and `js/course.js`. The old app stays in the repository as `v1.html`, with its `js/` files and its db documents (`journey/state`, `games`) untouched.
  - Course state is one db doc, `course/state`.
- **Structure.**
  - 7 levels (`data/course/syllabus.json`): the foundation (to 1200), club player, advanced club, strong player, expert, candidate master, master. Each level lists its lessons.
  - Level 1 is built: `data/course/L1.json`, made by `tools/course/build_L1.mjs` from `tools/course/L1-lessons.mjs`.
- **A lesson.**
  - **افهم:** why it matters and the concept, then guided positions you try first. Feedback comes on a wrong move: the opponent's reply from Stockfish and a hint, then «show the solution» after 2 misses. Then the explanation and the line, stepped on the board with arrows. The lesson ends with the rule, how to spot it, and common mistakes. «Test me directly» lets you test out.
  - **تدرّب:** the workbook (10-20 real positions) through the Solver with the hint ladder. Positions missed on the first try become review cards.
  - **أثبت:** 8 positions with no hints, 5 on the theme and 3 from earlier lessons. It passes at 6/8 with 4/5 on the theme; each retry draws new positions.
- **Level 1, 12 lessons:**
  1. hanging pieces and counting;
  2. the safety routine (checks, captures, threats);
  3. fork;
  4. pin;
  5. skewer and x-ray;
  6. discovered attack and double check;
  7. mate in one and the back rank;
  8. queen and rook mates (played against Stockfish's defence within the fastest mate plus 4/6 moves; stalemate or a lost piece fails);
  9. king and pawn (square, opposition);
  10. opening principles and traps;
  11. piece activity (master positions);
  12. mate in two.
- **Material.**
  - 42 guided positions: real Lichess puzzles (CC0), master and club games, and positions built for the lesson.
  - Every guided position is checked by the build with Stockfish 17.1 (depth 18, MultiPV 8): mates keep the fastest mate (basic mates within 2 of it, a mate in one or two exactly); draws must keep the draw; other positions accept moves within 30 cp of the best. The accepted moves are stored, and other moves are judged live with the same rule. `samePiece` steps accept only moves of the answer's piece.
  - Workbook and test sets are drawn by theme and rating without repeats; there is a 120-position Woodpecker set and a 30-position exam.
  - Each explanation was re-checked against its board. Errors I found and fixed: the f1 rook protecting Qxf7#, the black king inside the pawn's square but blocked, the recapture from h3, and a missing black king.
- **Also on the home page:**
  - the next step: reviews first when 10 or more are due, then the current lesson's step, then the exam;
  - a daily plan;
  - the 12 lesson cards;
  - Woodpecker cycles: a fixed 120 in sessions of 20, each cycle timed and scored, the goal the same accuracy in less time;
  - the level exam: 30 positions, 24 to pass, opened after the 12 lessons;
  - the 7-level map;
  - «why this method».
  
  «تقدمي» shows per-lesson workbook accuracy, best test, review cards and the Woodpecker table.
- **Tested headless** (`course.mjs` in the session scratchpad), no page errors:
  - lesson 1 end to end: 3 guided positions with one deliberate mistake, the workbook with a ladder case, a test passed 8/8 that opens lesson 2;
  - the queen mate against Stockfish;
  - review of a missed position, Woodpecker progress, the progress page, the exam;
  - 390 px for home and lesson with nothing off-screen.
  
  Fixed during the build: class collisions with the old stylesheet (`.part` absolute, `.hero` gradient), a comment hiding code, and Arabic count agreement.
- **Next.** Levels 2-7 need many more rated positions than the 2,303 puzzles shipped. The plan is the full Lichess puzzle database (`database.lichess.org`, CC0), which this environment blocks, so access was requested. Practice games inside the course (an "apply" step against Maia at the level's rating, with a post-game check) are not built yet.

### Practice games inside the course (2026-12-17, by request)

This is the "apply" loop that links what you learn in puzzles to your play in games. It is built in `js/course-game.js`.

- **Game.**
  - You play against Maia (1100-1900, a move sampled like a real player of that rating, never under 1%); a weakened Stockfish stands in if Maia fails.
  - Colour: alternating (the default), White or Black.
  - No hints and no take-backs. Resign is two-step. One game is open at a time and resumes where it stopped.
  - Your thinking time is recorded for each move.
  - The optional «توقّف قبل كل نقلة» shows your move and asks whether you checked the strongest reply, with play/change buttons.
  - While you think, Stockfish analyses every position in the background (depth 14, `low` jobs).
  - The game offers to stop once Stockfish has scored it ±10 pawns for three of your moves.
  - The opponent defaults to 1900, the user's earlier choice, and can be lowered on the setup screen.
- **Review.**
  - Any position not yet analysed is analysed in the foreground.
  - Each of your moves is graded by the drop in winning chances (`wp()`): 20 or more is a blunder, 10 or more a mistake, 5 or more an inaccuracy. The thresholds use the unrounded drop: a 9.6 rounded to 10 once listed a mistake with no explanation.
  - Each mistake is explained from the engine's lines and linked to a Level 1 lesson. The checks run in this order:
    1. a missed mate (L1-07/L1-12);
    2. a mate allowed;
    3. the opponent's threat (a null-move search) that your move ignored (L1-02);
    4. what the opponent's best reply does: fork, pin, skewer, discovered attack (L1-03..06) or a hung piece (L1-01);
    5. the tactic you missed, using the same tags on the best move;
    6. king-and-pawn (L1-09) or queen/rook against a bare king (L1-08);
    7. an opening rule in the first 10 moves (L1-10);
    8. otherwise the safety question, for a blunder (L1-02), or a quiet improvement (L1-11).
  - The screen shows the board with your move (red) and the best (green), stepping through your move and the reply or through the best line.
  - It names the lesson most of the game's mistakes point to.
  - It compares your thinking time on mistakes with your other moves (shown only when it differs by 3 seconds or more).
  - Every mistake becomes a review position (`CS.mine`) and can be practised at once.
- **Home page.**
  - The daily plan has a play/continue button.
  - «مبارياتك» shows the last games (blunders and mistakes) and bars of game mistakes by lesson over the last 10 games, which open the lesson.
  - Lesson cards show «في مبارياتك: N».
- **Storage.** Games are db docs `cgames/<id>`; summaries are kept in `CS.game.last`.
- **Tested headless** (`games.mjs`), no page errors:
  - a 12-move game with two deliberately weak moves, left and resumed;
  - resignation;
  - background analysis complete when the game ended (25 of 25 positions);
  - the review found both weak moves. In one run: «تركت الفيل على g4 بلا حماية كافية» → lesson 1, and «الخصم كان يهدد Bxd1 قبل نقلتك» → lesson 2;
  - practising the mistakes;
  - the home table, bars and badges;
  - the confirm option;
  - 390 px for game and review.

### Level 1 played through as a student; narrated lessons (2026-12-17, by request)

- **Full playthrough** (`fullrun.mjs` in the session scratchpad, Playwright + Stockfish): every guided position (with one wrong try each), all 184 workbook positions (one wrong + ladder per lesson), all 12 lesson tests, a Woodpecker block, the exam (stopped at 10, resumed at 11 of 30, finished), review and progress. 341 positions solved, **0 correct answers judged wrong**, no page errors.
- **Found and fixed:**
  - data: the exam was skewed (22/30 forks and mates in 2) → 2-3 per lesson; long puzzles (up to 5 own moves) → at most 3 (4 in pawn endings); lowest ratings first; one illegal king-and-pawn position (`opp-5`, black king in check on White's turn) → legality filter at build time;
  - queen/rook mates: the "fastest path according to Stockfish" was often wrong (Stockfish without tables reports longer mates) → exact distances by retrograde analysis; fairer limits; the king's box shaded with its size in the workbook; a message that no longer says "the shortest path was 13" after a mate in 12;
  - lesson 8's test had 7 positions while the result said /8 → tests are always 8 and show the real count; retries start with unseen positions;
  - phones: the question sat below the board, off-screen → question above the board, feedback below; the exercise scrolls into view;
  - labels for real-game positions by pool ("the opponent just blundered: punish it", "an opening from a real game: develop, take the centre or castle");
  - the exam keeps its progress; after a passed test, «طبّق في مباراة» opens a practice game.
- **Narrated lesson openings (شاهد)** for all 12 lessons (~1-2 min each, 131 scenes): `js/course-video.js` plays the scenes (play/pause, previous/next, voice on/off, skip to the guided positions; "watched" is saved). Demonstration positions are new (not in any Level 1 set): Lichess puzzles, two master games (Ftacnik-Sermek 1994, Bindrich-Sanal 2016), classic traps (Légal, Scholar's mate), solver lines for the mates, and built king-and-pawn positions for the square and the opposition. The voice is the browser's Arabic speech synthesis when the device has one (the platform offers no speech capability to pages), with captions always shown.


### Level 2 built; the app handles levels (2026-12-17)

- **Level 2 (لاعب نادٍ, 1200-1400)**, 12 lessons with the same three steps and a narrated opening each: deflection and the overloaded piece; attraction; removing the defender; interference and clearance; the in-between move; trapped pieces; mating patterns (smothered, Anastasia, hook); forcing lines (three moves); key squares, opposition and the breakthrough; punishing opening mistakes; pawn breaks; weak pawns. 36 guided positions (Lichess puzzles, master games, exact king-and-pawn positions), workbooks of 14-16, tests of 8-10, a Woodpecker set of 120 and a 30-position exam (2-3 per lesson). Nothing is reused from Level 1, and the videos' demonstration positions are kept out of the sets (the first build had 8 of them inside; now 0).
- **Syllabus changes, honestly stated**: Lichess has no "overloading" tag, so the overloaded piece is taught inside the deflection lesson and interference/clearance took the slot; the good/bad bishop and the White repertoire moved to Level 3 because the searches found no clean, verifiable examples at this level (two "bad bishop" moves were forced retreats).
- **Exact king-and-pawn analysis** (`tools/course/kpk.mjs`): 1,272 drills with exactly one correct move; the app judges them by the proved answer (`judgeMove(..., {only})` in core.js) instead of a short engine search.
- **Levels in the app**: home, lessons, tests, Woodpecker, exam, progress and videos follow the level; a level opens when the previous exam is passed; the exam is available any time as a test-out; the seven-level map has "open level N" buttons; review cards from every open level are loaded at start.
- **Tools**: `build_L2.mjs`, `l2_pools.mjs`, `L2-lessons.mjs`, `L2-video.mjs`; `build_L1_video.mjs` became `build_video.mjs <level>`.

### خطة لكل نقلة: a purpose for every move (2026-12-19, by request)

The student's point: "You just give techniques... what is the point if I don't have purpose for each move?" The course now has a planning part beside every level, on the home page under the next step.
- **The method**: five questions every move (what does he want, any tactic, read the position, name the job, blunder check) and nine jobs (`js/plan.js`), with a narrated video.
- **Plan trainer**: master positions with no tactic to find; read the position (or ask "what does the position say?": material, threats, kings, weak pawns, the worst piece, open files, strong squares, where to play), name the job, play the move. The app checks the move does that job, Stockfish judges it, and the master's move is shown with its jobs.
- **Model games move by move**: Opera game, Réti-Tartakower, Légal, Fischer-Spassky 6, every move of both sides with its job and reason; guess the master's move after naming its job; scored; resumes where you stopped. Building them caught my own errors: several Fischer-Spassky claims were corrected (the hanging pawns appear only after move 15; 5.Bg5 pins against the bishop, not the queen; 36.Bd3 does not yet see h7), 5...e5 in Réti-Tartakower is not a mistake by Stockfish (8...Nxe4 is), and depth 16 had misjudged the Opera game's 15.Bxd7+ (depth 22 is used).
- **In your games**: before each move you name its job (or "لا أعرف"); after the move the app says whether it did that job (facts only, no hint about quality). The review counts purposeful moves, what each kind of job cost you, and for each mistake the job you named beside the job of the better move.

### Why, row by row; every position checked against its lesson; master games explained move by move (2026-12-25, by request)

The student asked for three things: "when I take wrong decisions, tell me in rows what is better and why"; "try each training and make sure it belongs to the lesson"; "games from professional people, each move explained in rows: if he plays there the opponent will do this, that's why he plays like this, why he takes the centre (and the lesson centre is...), he does this to make doubled pawns...".
- **Rows for every wrong move** (`js/why.js`): your move and what it does, his reply and its follow-up, the result, the better move and its line move by move, the lesson's rule. In the workbook the first wrong move still asks you to find his reply first; the rows come after. Tests and the exam end with every mistake on its own board. Clicking a row shows that move on the board. Shown also in guided positions, the plan trainer (against the master's move), master-game guesses and the review of your own games.
- **The lesson check** found 80 of 653 positions whose answer did not show the lesson's idea by a first, strict reading; 38 of those were the checker's own gaps (x-rays through the enemy piece, pinned defenders, deflections that win a pawn, a forced block that cuts a line, the last move of a puzzle) and were fixed in the checker; 42 were real misfits and were replaced (Lesson 2, "the safety routine", had 28: pawn endings, forks and mates in two instead of threats to answer). Found on the way: three hand-built opening positions were labelled "from a real game (Lichess)" because their source name "built" has five letters like a puzzle id.
- **Master games**: six games added (60-80 moves each, all moves verified against the PgnMentor collections), and the four earlier games rebuilt in the same format. The build caught my own errors: one note called a move a mistake on the evidence of a depth-18 scan that depth 22 did not confirm (Alekhine's 23.Qe3 loses 4%, not 16%), one losing move was not called a mistake (Capablanca's 25...Re8), and several jobs were not confirmed by the checker.

