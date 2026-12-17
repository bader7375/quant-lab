/* Level 2 exercise pools that need computing (written to data/positions/):
   - l2-breaks.json: master moves (loss 0) that are a pawn break (tag "break", no capture, no check) and Stockfish's best
     by >= 60 cp, with |eval| <= 200 (a plan, not a won position);
   - l2-weak.json: master moves (loss 0, quiet) that add an attacker on an isolated pawn or the front pawn of doubled pawns;
   - l2-kpk.json: king-and-pawn drills from the exact solver (kpk.mjs): White to move with exactly one winning move,
     Black to move with exactly one drawing move. Pawn on files b-g, ranks 2-4; kings near the pawn.
   Positions used in Level 1 (sets, guided steps, videos) are left out. Run: node tools/course/l2_pools.mjs */
import fs from 'fs'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs'; import { solveKPK } from './kpk.mjs';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js'); const Facts = require('../../js/facts.js');
const R = new URL('../../', import.meta.url).pathname; const rd = (f) => JSON.parse(fs.readFileSync(R + f, 'utf8'));
const L1 = rd('data/course/L1.json'); const V1 = rd('data/course/L1-video.json');
const usedF = new Set(); for (const L of L1.lessons) { for (const x of [...L.work, ...L.test]) usedF.add(x.f); for (const s of L.steps) usedF.add(s.fen); } for (const x of [...L1.exam, ...L1.woodpecker]) usedF.add(x.f);
for (const V of Object.values(V1.lessons)) for (const s of V.scenes) usedF.add(s.fen);
const pool = new Pool(4);
const items = (name) => rd(`data/positions/${name}.json`).items.filter((x) => !usedF.has(x.fen) && x.loss === 0 && x.mv === x.b);
const moveOf = (x) => new Chess(x.fen).move({ from: x.mv.slice(0, 2), to: x.mv.slice(2, 4), promotion: x.mv[4] || 'q' });
const keepFields = (x, extra) => ({ fen: x.fen, b: x.b, san: x.san, w: x.w, bl: x.bl, y: x.y, r: x.r, ply: x.ply, ...extra });
// ---- pawn breaks
const breaks = [];
for (const name of ['ch07-structures', 'ch06-plans']) for (const x of items(name)) { if (!(x.mt || []).includes('break')) continue; const m = moveOf(x); if (m && m.piece === 'p' && !m.captured && !m.san.includes('+')) breaks.push(x); }
const bk = [];
await Promise.all(breaks.map(async (x) => { const a = await pool.analyse(x.fen, { depth: 18, multipv: 2 }); const s = x.fen.split(' ')[1] === 'w' ? 1 : -1; const t = a.lines[0], u = a.lines[1]; if (!u) return;
  if (new Chess(x.fen).move(t.pv[0], { sloppy: true }).san === moveOf(x).san && s * (t.cpWhite - u.cpWhite) >= 60 && Math.abs(t.cpWhite) <= 200) bk.push(keepFields(x, { margin: s * (t.cpWhite - u.cpWhite) })); }));
// ---- weak pawns
const wk = [];
for (const name of ['ch06-plans', 'ch07-structures']) for (const x of items(name)) {
  const g = new Chess(x.fen); const me = g.turn(), opp = me === 'w' ? 'b' : 'w'; const G = Facts.grid(g); const m = moveOf(x); if (!m || m.captured || m.san.includes('+')) continue;
  const h = new Chess(x.fen); h.move(m); const H = Facts.grid(h); const ps = Facts.pawnStructure(G, opp); const weak = [...ps.isolated];
  for (const f of ps.doubled) { const sqs = Object.keys(G).filter((s) => s[0] === f && G[s].type === 'p' && G[s].color === opp); weak.push(sqs.sort((a, b) => (opp === 'w' ? b[1] - a[1] : a[1] - b[1]))[0]); }
  for (const t of weak) { const before = Facts.attackers(G, t, me).filter((a) => a.type !== 'k').length, after = Facts.attackers(H, t, me).filter((a) => a.type !== 'k').length;
    if (after > before) { wk.push(keepFields(x, { target: t, kind: ps.isolated.includes(t) ? 'isolated' : 'doubled' })); break; } }
}
pool.close();
// ---- KPK drills (exact)
const S = solveKPK(); const F = 'abcdefgh'; const kpk = { w: [], b: [] };
const dist = (a, b) => Math.max(Math.abs(F.indexOf(a[0]) - F.indexOf(b[0])), Math.abs(+a[1] - +b[1]));
for (let pf = 1; pf <= 6; pf++) for (let pr = 2; pr <= 4; pr++) for (let w = 0; w < 64; w++) for (let k = 0; k < 64; k++) {
  const P = F[pf] + pr, WK = F[w & 7] + ((w >> 3) + 1), BK = F[k & 7] + ((k >> 3) + 1);
  if (new Set([P, WK, BK]).size < 3 || dist(WK, BK) <= 1 || dist(WK, P) > 2 || dist(BK, P) > 4 || +BK[1] <= pr) continue;
  for (const stm of ['w', 'b']) {
    const g = new Chess(); g.clear(); g.put({ type: 'k', color: 'w' }, WK); g.put({ type: 'p', color: 'w' }, P); g.put({ type: 'k', color: 'b' }, BK);
    const fen = g.fen().replace(/ [wb] .*$/, ` ${stm} - - 0 1`); const t = new Chess(fen); if (!t.validate_fen(fen).valid || !t.moves().length) continue;
    const q = fen.split(' '); q[1] = stm === 'w' ? 'b' : 'w'; if (new Chess(q.join(' ')).in_check()) continue;
    const res = S.result(fen); const ms = S.moves(fen);
    if (stm === 'w' && res === 'win') { const win = ms.filter((m) => m.result === 'win'); if (win.length === 1 && win[0].san[0] === 'K') kpk.w.push({ fen, ok: [win[0].san], result: 'win' }); }
    if (stm === 'b' && res === 'draw') { const dr = ms.filter((m) => m.result === 'draw'); if (dr.length === 1) kpk.b.push({ fen, ok: [dr[0].san], result: 'draw' }); }
  }
}
fs.writeFileSync(R + 'data/positions/l2-breaks.json', JSON.stringify({ id: 'l2-breaks', source: 'master games (ch06/ch07 pools), pawn breaks that are Stockfish 17.1 best by >= 60 cp', n: bk.length, items: bk }));
fs.writeFileSync(R + 'data/positions/l2-weak.json', JSON.stringify({ id: 'l2-weak', source: 'master games (ch06/ch07 pools), quiet master moves adding an attacker on an isolated or doubled pawn', n: wk.length, items: wk }));
fs.writeFileSync(R + 'data/positions/l2-kpk.json', JSON.stringify({ id: 'l2-kpk', source: 'exact king-and-pawn retrograde analysis (tools/course/kpk.mjs)', w: kpk.w.length, b: kpk.b.length, items: [...kpk.w, ...kpk.b] }));
console.log('breaks', bk.length, 'of', breaks.length, '| weak-pawn moves', wk.length, '| KPK drills: white wins with one move', kpk.w.length, ', black draws with one move', kpk.b.length);
