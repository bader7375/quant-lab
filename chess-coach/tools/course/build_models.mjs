// Builds data/course/models.json: master games, every move of both sides explained in rows.
// Per move: what it does (js/why.js, from the board), why (the note in tools/course/models.mjs), "if instead" (the move a
// club player would most likely play there, Maia-1500, when Stockfish shows it is clearly worse: his answer and the
// result), and the course lesson the move shows (the note's l, or found from the move's facts).
// Checks: one note per move; for the side you play, the note's job is confirmed by js/plan.js unless marked nc;
// Stockfish 17.1 judges every move (win-chance loss for the side that moved): a move losing >= 15% must be called a
// mistake in its note ("خطأ"), and a note may not call a move a mistake when it loses < 6%; an "if instead" move must lose
// at least 8% more than the move played, by a search of its own.
// node tools/course/build_models.mjs [id ...]   (ids: rebuild only these games, keep the others from models.json)
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs'; import { MODELS } from './models.mjs';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js'); const Plan = require('../../js/plan.js'); const W = require('../../js/why.js');
const R = new URL('../../', import.meta.url).pathname; const GAMES = JSON.parse(fs.readFileSync(R + 'data/masters.json', 'utf8'));
const MaiaNet = require(R + 'engines/maia/maia.js'); const man = JSON.parse(fs.readFileSync(R + 'engines/maia/manifest.json', 'utf8'));
const net = MaiaNet.load(fs.readFileSync(path.join(R, 'engines/maia', man.files[1500].file)), man);
const L1 = JSON.parse(fs.readFileSync(R + 'data/course/L1.json', 'utf8')), L2 = JSON.parse(fs.readFileSync(R + 'data/course/L2.json', 'utf8'));
const LESSONS = {}; for (const d of [L1, L2]) d.lessons.forEach((L, i) => { LESSONS[L.id] = { id: L.id, n: i + 1, lv: d.level, title: L.title, rule: L.rule }; });
const wp = (cp) => 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * cp)) - 1);
const cpOf = (l) => (l.mate != null ? (l.mate > 0 ? 10000 - l.mate * 10 : -10000 - l.mate * 10) : l.cp); // side-to-move view
const ONLY = process.argv.slice(2); const old = fs.existsSync(R + 'data/course/models.json') ? JSON.parse(fs.readFileSync(R + 'data/course/models.json', 'utf8')).games : [];
const pool = new Pool(4); const errors = [], warns = []; const out = [];
/* engine results cached between runs (SFCACHE=<file>): the same position and options give the same search */
const CF = process.env.SFCACHE; const CACHE = CF && fs.existsSync(CF) ? JSON.parse(fs.readFileSync(CF, 'utf8')) : {};
async function an(fen, o) { const k = fen + '|' + JSON.stringify(o); if (CACHE[k]) return CACHE[k]; const a = await pool.analyse(fen, o); CACHE[k] = { best: a.best, lines: a.lines.map((l) => ({ pv: l.pv.slice(0, 10), cp: l.cp, mate: l.mate, cpWhite: l.cpWhite })) }; return CACHE[k]; }

/* the course lesson a move shows, from its facts (a note's l wins) */
function lessonOf(fen, uci, ply, fx) {
  const has = (k) => fx.F.some((f) => f.k === k); const c = fx.F.find((f) => f.k === 'capture');
  if (has('mate')) return 'L1-07';
  if (has('fork')) return 'L1-03';
  if (has('pin') || has('hitpinned') || has('pinsafe')) return 'L1-04';
  if (has('skewer')) return 'L1-05';
  if (has('disc') || has('double')) return 'L1-06';
  if (c && c.free && c.victim.type !== 'p') return 'L1-01';
  if (ply < 24 && (has('castle') || has('develop') || has('centre'))) return 'L1-10';
  if (has('break')) return 'L2-11';
  if (Plan.checkJob(fen, uci, 'weak').ok) return 'L2-12';
  if (has('file') || has('outpost') || has('active')) return 'L1-11';
  if (has('escape') || has('defend')) return 'L1-02';
  return null;
}

for (const M of MODELS) {
  if (ONLY.length && !ONLY.includes(M.id)) { const o = old.find((g) => g.id === M.id); if (o) out.push(o); continue; }
  const G = M.moves ? null : GAMES.find((g) => g.id === M.id); if (!M.moves && !G) { errors.push(`${M.id}: no such game`); continue; }
  const sans0 = M.moves ? M.moves.split(/\s+/) : G.sans;
  if (M.notes.length !== sans0.length) { errors.push(`${M.id}: ${M.notes.length} notes for ${sans0.length} moves`); continue; }
  const g = new Chess(); const fens = [g.fen()], ucis = [], sans = [];
  for (const s of sans0) { const m = g.move(s, { sloppy: true }); if (!m) { errors.push(`${M.id}: illegal ${s}`); break; } ucis.push(m.from + m.to + (m.promotion || '')); sans.push(m.san); fens.push(g.fen()); }
  if (sans.length !== sans0.length) continue;
  // Stockfish on every position (side-to-move view): depth 22 (depth 16 misjudged the Opera Game's move 15)
  const ev = await Promise.all(fens.map(async (f) => { const c = new Chess(f); if (c.in_checkmate()) return -10000; if (c.in_draw()) return 0; const a = await an(f, { depth: 22 }); return a.lines[0] ? cpOf(a.lines[0]) : 0; }));
  const plies = await Promise.all(sans.map(async (san, i) => {
    const n = M.notes[i]; const fen = fens[i]; const uci = ucis[i]; const mover = fen.split(' ')[1];
    const evPlayed = -ev[i + 1]; const loss = Math.max(0, Math.round(wp(ev[i]) - wp(evPlayed)));
    if (!Plan.JOB[n.j]) errors.push(`${M.id} ${i + 1}: unknown job ${n.j}`);
    if (mover === M.side && !n.nc) { const r = Plan.checkJob(fen, uci, n.j); if (r.ok !== true) errors.push(`${M.id} ply ${i + 1} ${san}: job ${n.j} not confirmed (${r.why})`); }
    const says = /خطأ/.test(n.w);
    if (loss >= 15 && !says) errors.push(`${M.id} ply ${i + 1} ${san}: loses ${loss}% but the note does not say so`);
    if (says && loss < 6) warns.push(`${M.id} ply ${i + 1} ${san}: called a mistake but loses only ${loss}%`);
    if (n.l && !LESSONS[n.l]) errors.push(`${M.id} ply ${i + 1}: unknown lesson ${n.l}`);
    // "Stockfish يفضّل X": X must be Stockfish's move here, or within 15 cp of it
    for (const mm of n.w.matchAll(/Stockfish (?:يفضّل|يرى) ([KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](?:=[QRBN])?[+#]?|O-O(?:-O)?)/g)) {
      const said = mm[1]; const g2 = new Chess(fen); const mv2 = g2.move(said, { sloppy: true });
      if (!mv2) { errors.push(`${M.id} ply ${i + 1} ${san}: note names ${said}, not a legal move here`); continue; }
      const u2 = mv2.from + mv2.to + (mv2.promotion || ''); const top = await an(fen, { depth: 22 });
      if (top.best !== u2) { const c2 = await an(fen, { depth: 20, searchmoves: [u2] }); const d = cpOf(top.lines[0]) - (c2.lines[0] ? cpOf(c2.lines[0]) : -99999); if (d > 15) errors.push(`${M.id} ply ${i + 1} ${san}: note says Stockfish prefers ${said}, but its move is ${new Chess(fen).move({ from: top.best.slice(0, 2), to: top.best.slice(2, 4), promotion: top.best[4] || 'q' }).san} (${said} is ${d} cp worse)`); }
    }
    const fx = W.facts(fen, uci); const who = mover === 'w' ? 'W' : 'B';
    // what it does: a good move's "loose piece" is a sacrifice; a mistake keeps its warnings
    const does = W.say(fx, who, { sac: loss < 6, neg: loss >= 6, max: 3 });
    // if instead: the club player's likely move, when it is clearly worse than the move played
    let alt = null;
    {
      const pol = net.evaluate(MaiaNet.STARTPOS, ucis.slice(0, i)).policy;
      for (const c of pol.filter((c) => c.uci !== uci && c.p >= 0.05).slice(0, 3)) {
        const b = await an(fen, { depth: 18, searchmoves: [c.uci] }); const l = b.lines[0]; if (!l) continue;
        const ea = cpOf(l); if (wp(evPlayed) - wp(ea) < 8) continue;
        const rows = W.lineRows(fen, l.pv, mover, { narrate: true, max: 5 });
        const res = W.lineResult(fen, l.pv, mover, { max: 5 }); // the plies shown, finishing an exchange
        // a worse move can still win material in its line: then say why the game move was better, not "he wins"
        const side = mover === 'w' ? 'الأبيض' : 'الأسود';
        let rt = W.resultText(res, mover); const evM = mover === 'w' ? l.cpWhite : -l.cpWhite; // the alternative for the side that moves
        if (!res.mate && res.net > 0) rt = rt.replace(/\.$/, '') + '، لكن نقلة المباراة أقوى.';
        else if (!res.mate && res.net === 0) rt = `لا يخسر ${side} مادة في هذا الخط، لكن موقفه أسوأ مما بعد نقلة المباراة.`;
        else if (!res.mate && res.net < 0 && evM > -150) rt = `المادة تتغير في هذا الخط، وStockfish يراه أضعف بوضوح من نقلة المباراة.`; // a loss the evaluation does not confirm is not claimed
        alt = { san: c.san, uci: c.uci, p: Math.round(100 * c.p), rows: rows.map((r) => ({ num: r.num, san: r.san, uci: r.uci, side: r.side, text: r.text })),
          result: rt, ev: W.evalWords(l.cpWhite, mover, mover), loss: Math.round(wp(evPlayed) - wp(ea)) };
        break;
      }
    }
    const lid = n.l || (n.l === null ? null : lessonOf(fen, uci, i, fx));
    return { san, uci, j: n.j, w: n.w, p: n.p || null, loss, mine: mover === M.side, does, alt, lesson: lid ? LESSONS[lid] : null };
  }));
  const meta = G ? { white: G.white, black: G.black, event: G.event, intro: G.intro } : { white: M.white, black: M.black, event: M.event, intro: M.intro };
  out.push({ id: M.id, ...meta, side: M.side, title: M.title, lesson: M.lesson, src: M.src || 'masters', plies });
  console.log(M.id, sans.length, 'moves; losses >= 15%:', plies.filter((p) => p.loss >= 15).map((p) => p.san).join(' ') || 'none', '| if-instead rows:', plies.filter((p) => p.alt).length, '| lesson rows:', plies.filter((p) => p.lesson).length);
}
pool.close(); if (CF) fs.writeFileSync(CF, JSON.stringify(CACHE));
for (const w of warns) console.log('warning:', w);
if (errors.length) { console.log('ERRORS\n' + errors.join('\n')); process.exit(1); }
fs.writeFileSync(R + 'data/course/models.json', JSON.stringify({ about: 'Master games, every move explained in rows (tools/course/models.mjs, built and checked by build_models.mjs).', games: out }));
console.log('no errors; wrote data/course/models.json', fs.statSync(R + 'data/course/models.json').size, 'bytes');
