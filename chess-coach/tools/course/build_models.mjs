// Builds data/course/models.json from tools/course/models.mjs (the notes) and data/masters.json (the moves).
// Checks: one note per move; for the side you play, the note's job is confirmed by js/plan.js unless marked nc;
// Stockfish 17.1 judges every move (win-chance loss for the side that moved): a move losing >= 15% must be called a
// mistake in its note ("خطأ"), and a note may not call a move a mistake when it loses < 6%.
// node tools/course/build_models.mjs
import fs from 'fs'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs'; import { MODELS } from './models.mjs';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js'); const Plan = require('../../js/plan.js');
const R = new URL('../../', import.meta.url).pathname; const GAMES = JSON.parse(fs.readFileSync(R + 'data/masters.json', 'utf8'));
const wp = (cp) => 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * cp)) - 1);
const cpOf = (l) => (l.mate != null ? (l.mate > 0 ? 10000 - l.mate * 10 : -10000 - l.mate * 10) : l.cp); // side-to-move view
const pool = new Pool(4); const errors = [], warns = []; const out = [];
for (const M of MODELS) {
  const G = GAMES.find((g) => g.id === M.id); if (!G) { errors.push(`${M.id}: no such game`); continue; }
  if (M.notes.length !== G.sans.length) { errors.push(`${M.id}: ${M.notes.length} notes for ${G.sans.length} moves`); continue; }
  const g = new Chess(); const fens = [g.fen()];
  for (const san of G.sans) { if (!g.move(san, { sloppy: true })) { errors.push(`${M.id}: illegal ${san}`); break; } fens.push(g.fen()); }
  // Stockfish on every position (side-to-move view), then the loss of each move for the side that played it
  const ev = await Promise.all(fens.map(async (f) => { const c = new Chess(f); if (c.in_checkmate()) return -10000; if (c.in_draw()) return 0; const a = await pool.analyse(f, { depth: 22 }); /* depth 16 misjudged combinations (Opera Game, move 15) */ return a.lines[0] ? cpOf(a.lines[0]) : 0; }));
  const plies = [];
  for (let i = 0; i < G.sans.length; i++) {
    const n = M.notes[i]; const fen = fens[i]; const uci = G.ucis[i]; const mover = fen.split(' ')[1];
    const loss = Math.max(0, Math.round(wp(ev[i]) - wp(-ev[i + 1])));
    if (!Plan.JOB[n.j]) errors.push(`${M.id} ${i + 1}: unknown job ${n.j}`);
    if (mover === M.side && !n.nc) { const r = Plan.checkJob(fen, uci, n.j); if (r.ok !== true) errors.push(`${M.id} ply ${i + 1} ${G.sans[i]}: job ${n.j} not confirmed (${r.why})`); }
    const says = /خطأ/.test(n.w);
    if (loss >= 15 && !says) errors.push(`${M.id} ply ${i + 1} ${G.sans[i]}: loses ${loss}% but the note does not say so`);
    if (says && loss < 6) warns.push(`${M.id} ply ${i + 1} ${G.sans[i]}: called a mistake but loses only ${loss}%`);
    plies.push({ san: G.sans[i], uci, j: n.j, w: n.w, loss, mine: mover === M.side });
  }
  out.push({ id: M.id, white: G.white, black: G.black, event: G.event, side: M.side, title: M.title, lesson: M.lesson, intro: G.intro, plies });
  console.log(M.id, G.sans.length, 'moves; losses >= 15%:', plies.filter((p) => p.loss >= 15).map((p, k) => p.san).join(' ') || 'none');
}
pool.close();
for (const w of warns) console.log('warning:', w);
if (errors.length) { console.log('ERRORS\n' + errors.join('\n')); process.exit(1); }
fs.writeFileSync(R + 'data/course/models.json', JSON.stringify({ about: 'Model games move by move (tools/course/models.mjs, checked by build_models.mjs).', games: out }));
console.log('no errors; wrote data/course/models.json');
