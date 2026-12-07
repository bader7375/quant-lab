# العب مع المحرك (play vs the engine)

A plain chess game, separate from the coach (`../chess-coach`), published as its own claude.ai artifact.

- **Opponent**: Maia-1 human-like networks (1100-1900, a move sampled from what players of that rating play, never under 1%), or full-strength Stockfish. If Maia cannot load, Stockfish with a reduced Skill Level stands in.
- **Suggestion**: after every opponent move, Stockfish 17.1 (WASM in the browser, asm.js fallback) searches your position (MultiPV 3, depth 20 / 1.8 s). It shows the best move as a green arrow, the evaluation, your winning chances, the expected line and two alternatives (tap one for an amber arrow). The best move is also shown in the status line above the board. A switch hides the suggestion, with a one-off "show me now".
- **Grade of your move**: the loss in winning chances (0-100, from centipawns) against Stockfish's best move in the same search: best, excellent ≤2, good ≤5, inaccuracy ≤10, mistake ≤20, blunder >20. Mistakes and blunders also show the opponent's strongest reply. Grades appear as coloured dots in the move list and as a tally at the end.
- **Also**: take back your last move, flip the board, two-step resign, promotion chooser, end detection (mate, stalemate, repetition, insufficient material, 50 moves), and the game saved in the browser (localStorage plus `claude.hot` snapshot).
- **Files**: `index.html`, `app.js`, `pieces.js` (piece SVGs from the coach). `chess.js` and `engines/` are symlinks to `../chess-coach`. On publish they are copied from the coach artifact.
- **Tested headless**:
  - three best moves graded "best";
  - a weak move graded with its reply line;
  - undo;
  - suggestion off/peek, the alternative arrow;
  - promotion to a knight via the chooser, resumed from storage;
  - Black vs full Stockfish with the board flipped;
  - resign;
  - 390 px and 720 px with no sideways scroll;
  - no page errors.
