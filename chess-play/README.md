# العب مع المحرك (best-move board)

A plain chess board, separate from the coach (`../chess-coach`), published as its own claude.ai artifact.

- **No opponent engine.** You move the pieces for both sides: your move and your opponent's (for example from a game you are playing elsewhere). "أنا ألعب بـ" sets your colour, which also orients the board.
- **Suggestion.** After every move, Stockfish 17.1 (WASM in the browser, asm.js fallback) searches the new position (MultiPV 3, depth 20 / 1.8 s).
  - On your turn it shows your best move as a green arrow, with the evaluation, your winning chances, the expected line and two alternatives (tap one for an amber arrow). The best move is also shown in the status line above the board.
  - On the opponent's turn it waits for you to enter their move. An option, or a one-off button, shows the opponent's best move as an amber arrow.
  - A switch hides your suggestion, with a one-off "show me now".
- **Grade of your moves.** The loss in winning chances (0-100, from centipawns) against Stockfish's best move in the same search: best, excellent ≤2, good ≤5, inaccuracy ≤10, mistake ≤20, blunder >20. Mistakes and blunders also show the opponent's strongest reply. Grades appear as coloured dots in the move list and as a tally at the end.
- **Also.** Take back one move at a time, flip the board, promotion chooser, end detection (mate, stalemate, repetition, insufficient material, 50 moves), a two-step "new board", and the position saved in the browser (localStorage plus a `claude.hot` snapshot).
- **Files.** `index.html`, `app.js`, `pieces.js` (piece SVGs from the coach). `chess.js` and `engines/` are symlinks to `../chess-coach`; on publish, the Stockfish files are copied from the coach artifact.
- **Tested headless.**
  - Your best move graded "best".
  - The opponent's turn waits for their move, then your suggestion follows it.
  - A weak move is graded.
  - The opponent suggestion option works, and so do undo one ply, suggestion off/peek and the board flipped for Black.
  - Fool's mate entered by hand: Qh4# suggested, result card, undo from mate.
  - Black promotion to a knight via the chooser offers black pieces.
  - 390 px and 720 px with no sideways scroll; no page errors.

## Offline copy

- `node chess-play/build_offline.mjs` writes `chess-play/offline/chess-offline.html` (about 9.4 MB, not committed). It is one file with everything inside: the page, chess.js, the pieces, app.js, and Stockfish 17.1 WASM as base64. Google Fonts are left out, so it uses system fonts.
- **The engine.** The worker is built from a Blob: a prelude decodes the base64 wasm into `self.SF_WASM_BIN`, then Stockfish's loader runs with `wasmBinary` set (one hook patched at build time). Nothing is fetched, so it works from a local file. The first attempt, passing a Blob URL to the loader via `#hash`, failed under `file://` because the loader's fetch was refused.
- **Download page.** `chess-play/download/index.html` is a separate artifact. It has a button that saves the file with the `downloads` capability, steps for computer, Android and iPhone, and a link back to the original online page, which stays unchanged.
- **Tested headless.** Opened from `file://` with the network switched off: the engine was ready in 0.8 s, the suggestion reached depth 20, your move was graded, the game survived a reload, nothing fit off-screen at 390 px, there were no network requests and no errors.
