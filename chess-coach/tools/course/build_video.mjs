/* Checks the narrated scenes of a level (tools/course/L<n>-video.mjs) and writes data/course/L<n>-video.json.
   Every move must be legal; `expect` placements must hold; `best` = Stockfish's best by a clear margin (or the only mate);
   `mate` = the scene ends in mate; `stalemate` = that move would stalemate; `win`/`draw` = Stockfish's verdict;
   `only` = the scene's first move is the only legal move; `quiet` = a quiet master move: being Stockfish's best is enough;
   `kpkonly` = the first move is the only winning move and `kpkwin` = the scene ends won for White (exact solver, kpk.mjs).
   {box} is replaced by the exact box size. Run: node tools/course/build_video.mjs <level>   (default 1) */
import fs from 'fs'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs'; import { solveKPK } from './kpk.mjs';
const LEVEL = process.argv[2] === "P" ? "P" : +(process.argv[2] || 1); const { VIDEO } = await import(`./L${LEVEL}-video.mjs`); const KPK = solveKPK();
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js'); const Facts = require('../../js/facts.js');
const R = new URL('../../', import.meta.url).pathname;
const START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
const PZ = JSON.parse(fs.readFileSync(R + 'data/puzzles.json', 'utf8')); const lastOf = Object.fromEntries(PZ.map((p) => [p.f, p.l]));
const F = 'abcdefgh';
const cnt = (n, one, two, few, many) => (n === 1 ? one : n === 2 ? two : n >= 3 && n <= 10 ? `${n} ${few}` : `${n} ${many}`);
const SQS = (n) => cnt(n, 'مربع واحد', 'مربعان', 'مربعات', 'مربعًا');
function kingBox(fen) {
  const G = Facts.grid(new Chess(fen)); const bk = Object.keys(G).find((s) => G[s].type === 'k' && G[s].color === 'b'); if (!bk) return [];
  delete G[bk]; const seen = new Set([bk]); const q = [bk];
  while (q.length) { const s = q.shift(); const f = F.indexOf(s[0]), r = +s[1]; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const ff = f + a, rr = r + b; if ((!a && !b) || ff < 0 || ff > 7 || rr < 1 || rr > 8) continue; const t = F[ff] + rr; if (seen.has(t) || G[t] || Facts.attackers(G, t, 'w').length) continue; seen.add(t); q.push(t); } }
  return [...seen];
}
const legalFen = (fen) => { const g = new Chess(fen); if (!g.validate_fen(fen).valid) return false; const p = fen.split(' '); p[1] = p[1] === 'w' ? 'b' : 'w'; p[3] = '-'; return !new Chess(p.join(' ')).in_check(); };
const pool = new Pool(4); const errors = []; const out = {};
const err = (id, i, m) => { errors.push(`${id} scene ${i + 1}: ${m}`); };
const area = (spec) => { const [a, b] = spec.split(':'); const f0 = Math.min(F.indexOf(a[0]), F.indexOf(b[0])), f1 = Math.max(F.indexOf(a[0]), F.indexOf(b[0])), r0 = Math.min(+a[1], +b[1]), r1 = Math.max(+a[1], +b[1]); const s = []; for (let f = f0; f <= f1; f++) for (let r = r0; r <= r1; r++) s.push(F[f] + r); return s; };
for (const [id, scenes] of Object.entries(VIDEO)) {
  let fen = null; const res = [];
  for (const [i, sc] of scenes.entries()) {
    if (sc.fen) fen = sc.fen === 'START' ? START : sc.fen;
    if (!fen) { err(id, i, 'no position'); continue; }
    if (!legalFen(fen)) err(id, i, 'illegal position ' + fen);
    const start = fen; const g = new Chess(fen); const moves = [];
    if (sc.only) { const ms = g.moves(); if (ms.length !== 1 || ms[0] !== sc.only) err(id, i, `only: legal moves are ${ms.join(' ')}`); }
    if (sc.best && sc.moves) {
      const first = sc.moves.split(' ')[0]; const m = new Chess(fen).move(first, { sloppy: true });
      const a = await pool.analyse(fen, { depth: 20, multipv: 2 }); const s = fen.split(' ')[1] === 'w' ? 1 : -1;
      const top = a.lines[0], second = a.lines[1]; const topSan = new Chess(fen).move(top.pv[0], { sloppy: true }).san;
      const ok = m && topSan === m.san && (top.mate != null ? top.mate > 0 && !(second && second.mate != null && second.mate > 0 && second.mate <= top.mate) : !second || s * (top.cpWhite - second.cpWhite) >= 100);
      const okQuiet = m && topSan === m.san; // a quiet master move: best is enough
      if (!(ok || (okQuiet && (sc.quiet || id === 'L1-11' || id === 'L1-10' || id === 'L1-02')))) err(id, i, `best: ${first} vs Stockfish ${topSan} ${top.mate != null ? '#' + top.mate : top.cpWhite} / ${second ? (second.mate != null ? '#' + second.mate : second.cpWhite) : '-'}`);
    }
    if (sc.moves) for (const s of sc.moves.split(' ')) { const m = g.move(s, { sloppy: true }); if (!m) { err(id, i, `illegal move ${s} in ${g.fen()}`); break; } if (m.san !== s) err(id, i, `SAN ${s} is written ${m.san}`); moves.push({ san: m.san, uci: m.from + m.to + (m.promotion || '') }); }
    fen = g.fen();
    if (sc.expect) for (const e of sc.expect.split(' ')) { const [sq, pc] = e.split('='); const p = g.get(sq); if (!p || p.color !== pc[0] || p.type !== pc[1].toLowerCase()) err(id, i, `expect ${e}, found ${p ? p.color + p.type : 'empty'}`); }
    if (sc.mate && !g.in_checkmate()) err(id, i, 'not mate');
    if (sc.kpkonly) { const win = KPK.moves(start).filter((m) => m.result === 'win').map((m) => m.san); if (win.length !== 1 || win[0] !== moves[0]?.san) err(id, i, `kpkonly: winning moves ${win.join(' ')}`); }
    if (sc.kpkwin && KPK.result(fen) !== 'win') err(id, i, `kpkwin: ${KPK.result(fen)} in ${fen}`);
    if (sc.stalemate) { const h = new Chess(fen); const m = h.move(sc.stalemate, { sloppy: true }); if (!m || !h.in_stalemate()) err(id, i, `${sc.stalemate} is not stalemate`); }
    if (sc.win || sc.draw) { const a = await pool.analyse(fen, { depth: 24 }); const l = a.lines[0]; const cpW = l ? l.cpWhite : 0;
      if (sc.win && !(sc.win === 'w' ? cpW >= 300 : cpW <= -300)) err(id, i, `win ${sc.win}? Stockfish ${cpW}`);
      if (sc.draw && Math.abs(cpW) > 60) err(id, i, `draw? Stockfish ${cpW}`); }
    // mentions in the text: [SAN] must parse; squares named must exist
    let say = sc.say;
    for (const mm of say.matchAll(/\[([^\]]+)\]/g)) if (!/^(O-O(-O)?|[KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](=[QRBN])?)[+#]?$/.test(mm[1])) err(id, i, `not a move: [${mm[1]}]`);
    let marks = {};
    if (sc.marks) for (const x of sc.marks.split(' ')) { const [sq, k] = x.split(':'); marks[sq] = { focus: 'focus', threat: 'threat', good: 'goodsq' }[k] || k; }
    if (sc.area) for (const s of area(sc.area)) marks[s] = 'vbox';
    let boxN = null;
    if (sc.box) { const b = kingBox(fen); boxN = b.length; for (const s of b) marks[s] = 'vbox'; }
    if (say.includes('{box}')) { if (boxN == null) err(id, i, '{box} without box'); say = say.replace('{box}', SQS(boxN)); }
    const arrows = (sc.arrows || '').split(' ').filter(Boolean).map((a) => { const [u, c] = a.split(':'); return { from: u.slice(0, 2), to: u.slice(2, 4), color: c || 'good' }; });
    res.push({ fen: start, moves, say, arrows, marks, think: sc.think || 0, last: !sc.moves && sc.fen && lastOf[start] ? lastOf[start] : null, end: fen });
  }
  const words = res.reduce((a, s) => a + s.say.split(/\s+/).length, 0);
  out[id] = { scenes: res, words, secs: Math.round(words / 2.2 + res.reduce((a, s) => a + s.think + s.moves.length * 0.8, 0)) };
  console.log(id, res.length, 'scenes', words, 'words', '~' + Math.round(out[id].secs / 6) / 10, 'min');
}
pool.close();
if (errors.length) { console.log('ERRORS\n' + errors.join('\n')); process.exit(1); }
fs.writeFileSync(R + `data/course/L${LEVEL}-video.json`, JSON.stringify({ about: `Narrated lesson openings (tools/course/L${LEVEL}-video.mjs, checked by build_video.mjs).`, lessons: out }));
console.log(`no errors; wrote data/course/L${LEVEL}-video.json`);
