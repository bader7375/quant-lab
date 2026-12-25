// Does every training position show its lesson's idea? For every lesson of Levels 1-2: the guided positions, the
// workbook, the test and the exam positions are checked by the lesson's detector, from the board alone (js/why.js facts
// on the solution line: the fork, the pin, the deflected defender, the mate pattern...). Lichess theme labels are not
// trusted: a label covers the whole line, so a "fork" puzzle can be won by something else.
//   node tools/course/audit_sets.mjs            report
//   node tools/course/audit_sets.mjs --fix      replace every workbook/test/exam puzzle that fails with an unused puzzle
//                                               that passes (nearest rating), tag each Woodpecker puzzle with the lesson
//                                               of its idea, and write data/course/L1.json, L2.json and audit.json
import fs from 'fs'; import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { Chess } = require('../../chess.js'); const FX = require('../../js/facts.js'); const PL = require('../../js/plan.js'); const W = require('../../js/why.js');
const R = new URL('../../', import.meta.url).pathname; const rd = (f) => JSON.parse(fs.readFileSync(R + f, 'utf8'));
const FIX = process.argv.includes('--fix');
const V = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 100 };
const other = (c) => (c === 'w' ? 'b' : 'w');
const umove = (g, u) => g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || 'q' });
const sanToUci = (fen, sans) => { const g = new Chess(fen); const o = []; for (const s of sans) { const m = g.move(s, { sloppy: true }); if (!m) break; o.push(m.from + m.to + (m.promotion || '')); } return o; };
const onlyKP = (fen) => /^[KkPp]+$/.test(fen.split(' ')[0].replace(/[\d/]/g, ''));
const plyOf = (fen) => { const p = fen.split(' '); return (+p[5] - 1) * 2 + (p[1] === 'b' ? 1 : 0); };
const kingSq = (G, c) => Object.keys(G).find((s) => G[s].type === 'k' && G[s].color === c);
const FILES = 'abcdefgh'; const xy = (sq) => [FILES.indexOf(sq[0]), +sq[1] - 1];
const between = (a, b, c) => { const [ax, ay] = xy(a), [bx, by] = xy(b), [cx, cy] = xy(c); const dx = Math.sign(bx - ax), dy = Math.sign(by - ay); if (!(ax === bx || ay === by || Math.abs(bx - ax) === Math.abs(by - ay))) return false; let x = ax + dx, y = ay + dy; while (x !== bx || y !== by) { if (x === cx && y === cy) return true; x += dx; y += dy; } return false; };
const RAYS = { b: [[1, 1], [1, -1], [-1, 1], [-1, -1]], r: [[1, 0], [-1, 0], [0, 1], [0, -1]] }; RAYS.q = RAYS.b.concat(RAYS.r);
const at = (f, r) => (f >= 0 && f < 8 && r >= 0 && r < 8 ? FILES[f] + (r + 1) : null);
function rayHits(G, sq) { const p = G[sq]; const out = []; if (!p || !RAYS[p.type]) return out; for (const [dx, dy] of RAYS[p.type]) { let [f, r] = xy(sq); const hit = []; for (;;) { f += dx; r += dy; const s = at(f, r); if (!s) break; if (G[s]) { hit.push(s); if (hit.length === 2) break; } } out.push(hit); } return out; }
const pinnedTo = (G, c) => { // pieces of colour c pinned to their king by an enemy slider
  const out = new Set(); for (const [s, p] of Object.entries(G)) { if (p.color === c || !RAYS[p.type]) continue; for (const [a, b] of rayHits(G, s)) if (a && b && G[a].color === c && G[b].color === c && G[b].type === 'k') out.add(a); } return out; };

/* the line of a position: [{fen, uci, fx, me, m}] for every ply */
function lineOf(fen, sol) {
  const g = new Chess(fen); const out = [];
  for (const u of sol) { const f0 = g.fen(); const fx = W.facts(f0, u, { deep: false }); const m = umove(g, u); if (!m || !fx) break; out.push({ fen: f0, after: g.fen(), uci: u, fx, m, me: fx.me }); }
  return out;
}
const has = (p, k) => p.fx.F.some((f) => f.k === k); const get = (p, k) => p.fx.F.find((f) => f.k === k);
const res = (fen, sol, me) => W.lineResult(fen, sol, me, { max: 12 });
const endsMate = (L) => L.length && new Chess(L[L.length - 1].after).in_checkmate();

/* ---------- the detectors: each returns a short reason when the idea is there, or null ---------- */
const D = {};
D.hanging = (x, L, me) => { const p = L[0]; const c = get(p, 'capture'); if (c && (c.free || c.net > 0) && res(x.f, x.sol, me).net >= 1) return `takes the loose ${c.victim.type} on ${c.victim.sq}`; if ((has(p, 'escape') || has(p, 'defend')) && res(x.f, x.sol, me).net >= 0 && !x.puzzle) return 'saves the threatened piece'; return null; };
/* safety (L1-02): there is a threat to see before moving (a piece he can win, or a mate in one), and the answer removes
   it without being another lesson's tactic (no mate, fork, pin, skewer or discovered attack as the point) */
const flipT = (fen) => { const p = fen.split(' '); p[1] = p[1] === 'w' ? 'b' : 'w'; p[3] = '-'; return p.join(' '); };
const legalCaps = (fen) => { try { return new Set(new Chess(fen).moves({ verbose: true }).filter((m) => m.captured).map((m) => m.to)); } catch (e) { return new Set(); } };
const threats = (fen, me) => { const hits = legalCaps(fen.split(' ')[1] === me ? flipT(fen) : fen); return FX.hanging(FX.grid(new Chess(fen)), me).filter((h) => hits.has(h.sq)); };
D.safety = (x, L, me) => {
  const p = L[0]; if (!p) return null;
  const inCheck = new Chess(x.f).in_check(); const loose0 = threats(x.f, me); const mt0 = inCheck ? [] : W.matesInOne(flipT(x.f)); if (!loose0.length && !mt0.length && !inCheck) return null;
  if (['mate', 'fork', 'pin', 'skewer', 'disc', 'double'].some((k) => has(p, k)) || endsMate(L)) return null; // attack: another lesson
  if (has(p, 'check') && !inCheck) return null; // a check is not an answer to his threat
  const loose1 = threats(p.after, me); const mt1 = W.matesInOne(p.after); const sum = (a) => a.reduce((n, h) => n + h.gain, 0);
  if (mt1.length || (loose0.length && sum(loose1) >= sum(loose0)) || res(x.f, x.sol, me).net < 0) return null;
  return inCheck ? 'the one safe answer to the check' : mt0.length ? `stops the mate threat ${mt0[0]}` : `answers the threat to the ${loose0[0].type} on ${loose0[0].sq}`;
};
const lastOwnPly = (L, i) => !L.slice(i + 1).some((p) => p.me === L[i].me);
const motifWins = (x, L, i, me) => res(L[i].fen, x.sol.slice(i), me).net >= 1 || endsMate(L) || (x.puzzle && lastOwnPly(L, i));
D.fork = (x, L, me) => { for (let i = 0; i < L.length; i += 2) { const f = get(L[i], 'fork'); if (f && motifWins(x, L, i, me)) return `move ${i / 2 + 1} forks ${f.targets.map((t) => t.type + t.sq).join('+')}`; } return null; };
D.pin = (x, L, me) => {
  for (let i = 0; i < L.length; i += 2) {
    const p = L[i]; if ((has(p, 'pin') || has(p, 'hitpinned')) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} ${has(p, 'pin') ? 'pins' : 'hits a pinned piece'}`;
    const c = get(p, 'capture'); if (c) { const G0 = FX.grid(new Chess(p.fen)); const defs = FX.attackers(G0, p.m.to, other(me)); const pins = pinnedTo(G0, other(me)); if (defs.length && defs.every((d) => pins.has(d.sq)) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} takes where the defender is pinned`; }
    if (c && pinnedTo(FX.grid(new Chess(p.fen)), other(me)).has(c.victim.sq) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} wins the pinned piece`;
    if (has(p, 'pinsafe') && motifWins(x, L, i, me)) return `move ${i / 2 + 1} uses a pinned defender`;
    if (has(p, 'mate')) { const G1 = FX.grid(new Chess(p.after)); const att = FX.attackers(G1, p.m.to, other(me)).filter((a) => a.type !== 'k'); const pins = pinnedTo(G1, other(me)); if (att.length && att.every((a) => pins.has(a.sq))) return 'mate where the defender is pinned'; }
  }
  return null;
};
D.skewer = (x, L, me) => {
  for (let i = 0; i < L.length; i += 2) { const p = L[i]; if (has(p, 'skewer') && motifWins(x, L, i, me)) return `move ${i / 2 + 1} skewers`; }
  for (let i = 0; i + 2 < L.length; i += 2) { const a = L[i], r = L[i + 1], b = L[i + 2]; if (a.m.captured && r.m.to === a.m.to && b.m.to === a.m.to && RAYS[b.m.piece] && (between(b.m.from, b.m.to, a.m.from) || between(b.m.from, b.m.to, r.m.from))) return `x-ray: the ${b.m.piece} on ${b.m.from} sees ${a.m.to} through ${between(b.m.from, b.m.to, a.m.from) ? 'your' : 'his'} piece`; }
  return null;
};
D.disc = (x, L, me) => {
  for (let i = 0; i < L.length; i += 2) {
    const p = L[i]; if ((has(p, 'disc') || has(p, 'double')) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} ${has(p, 'double') ? 'double check' : 'discovered attack'}`;
    const G1 = FX.grid(new Chess(p.after)); // looser: the move opens a line of another slider onto a piece or the king
    for (const [s, q] of Object.entries(G1)) { if (q.color !== me || s === p.m.to || !RAYS[q.type]) continue; for (const [a] of rayHits(G1, s)) if (a && G1[a].color !== me && G1[a].type !== 'p' && between(s, a, p.m.from) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} uncovers the ${q.type} on ${s}`; }
  }
  return null;
};
D.mate1 = (x, L) => (L.length === 1 && has(L[0], 'mate') ? 'mate in one' : null);
D.mate2 = (x, L) => (L.length === 3 && endsMate(L) ? 'mate in two' : null);
D.mate3 = (x, L) => (L.length === 5 && endsMate(L) ? 'mate in three' : L.length >= 5 && res(x.f, x.sol, L[0].me).net >= 3 ? 'a forcing line of three moves that wins' : null);
D.pawns = (x) => (onlyKP(x.f) ? 'king and pawn ending' : null);
D.opening = (x, L, me) => {
  if (x.pool === 'ch01-opening') { const j = x.b ? PL.jobsOf(x.f, x.b) : []; return j.some((k) => ['develop', 'king', 'pawn'].includes(k)) ? `opening move: ${j.join(',')}` : null; }
  return plyOf(x.f) <= 30 && (res(x.f, x.sol, me).net >= 2 || endsMate(L)) ? 'punishes an opening error' : null;
};
D.activity = (x) => { if (!x.b) return null; const fx = W.facts(x.f, x.b, { deep: false }); return fx && fx.F.some((f) => ['file', 'outpost', 'active'].includes(f.k)) || PL.checkJob(x.f, x.b, 'activate').ok ? 'the master move activates a piece' : null; };
D.deflect = (x, L, me) => {
  for (let i = 0; i + 2 < L.length; i += 2) {
    const r = L[i + 1], nx = L[i + 2]; const Gb = FX.grid(new Chess(r.fen)), Ga = FX.grid(new Chess(r.after)); const T = nx.m.to; delete Gb[nx.m.from]; delete Ga[nx.m.from];
    const defBefore = FX.attackers(Gb, T, other(me)).some((d) => d.sq === r.m.from); const defAfter = FX.attackers(Ga, T, other(me)).some((d) => d.sq === r.m.to);
    if (defBefore && !defAfter && (nx.m.captured || nx.m.promotion || has(nx, 'mate') || has(nx, 'check')) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} pulls the ${r.m.piece} on ${r.m.from} away from ${T}`;
  }
  return null;
};
D.attract = (x, L, me) => {
  for (let i = 0; i + 2 < L.length; i += 2) {
    const a = L[i], r = L[i + 1], nx = L[i + 2];
    if (r.m.to === a.m.to && r.m.captured) {
      const P = r.m.to; const G = FX.grid(new Chess(nx.after));
      const used = r.m.piece === 'k' ? has(nx, 'check') || has(nx, 'double') || has(nx, 'mate') : nx.m.to === P || FX.attackers(G, P, me).some((q) => q.sq === nx.m.to) || has(nx, 'mate');
      if (used && motifWins(x, L, i, me)) return `move ${i / 2 + 1} lures the ${r.m.piece} to ${P}`;
    }
  }
  return null;
};
D.removal = (x, L, me) => {
  for (let i = 0; i < L.length; i += 2) { const rm = get(L[i], 'removal'); if (rm && (L.slice(i + 1).some((p) => p.me === me && p.m.captured && p.m.to === rm.guarded.sq) || endsMate(L) || motifWins(x, L, i, me))) return `move ${i / 2 + 1} takes the only guard of ${rm.guarded.sq}`; }
  for (let i = 0; i + 2 < L.length; i += 2) { const a = L[i], nx = L[i + 2]; if (!a.m.captured) continue; const G0 = FX.grid(new Chess(a.fen)); if (FX.attackers(G0, nx.m.to, other(me)).some((d) => d.sq === a.m.to) && (nx.m.captured || has(nx, 'mate')) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} takes a guard of ${nx.m.to}`; }
  return null;
};
D.interfere = (x, L, me) => {
  for (let i = 0; i + 2 < L.length; i += 2) {
    const a = L[i], nx = L[i + 2];
    if (nx.m.piece !== a.m.piece || nx.m.from !== a.m.to) { if ((between(nx.m.from, nx.m.to, a.m.from) || nx.m.to === a.m.from) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} clears the way for the ${nx.m.piece}`; }
    const G0 = FX.grid(new Chess(a.fen)), G1 = FX.grid(new Chess(a.after)); const T = nx.m.to;
    for (const d of FX.attackers(G0, T, other(me))) if (RAYS[d.type] && between(d.sq, T, a.m.to) && !FX.attackers(G1, T, other(me)).some((e) => e.sq === d.sq) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} cuts the ${d.type} on ${d.sq} off ${T}`;
    const r = L[i + 1]; const Gr0 = FX.grid(new Chess(r.fen)), Gr1 = FX.grid(new Chess(r.after));
    for (const d of FX.attackers(Gr0, T, other(me))) if (RAYS[d.type] && d.sq !== r.m.from && between(d.sq, T, r.m.to) && !FX.attackers(Gr1, T, other(me)).some((e) => e.sq === d.sq) && (nx.m.captured || has(nx, 'mate')) && motifWins(x, L, i, me)) return `move ${i / 2 + 1} forces a block that cuts his ${d.type} off ${T}`;
  }
  return null;
};
D.intermezzo = (x, L, me) => {
  if (!x.l) return null; const last = x.l; const lastCap = /x/.test(x.ls || ''); const Q = last.slice(2, 4);
  const first = L[0]; if (!first) return null;
  if (lastCap && first.m.to !== Q && L.slice(1).some((p) => p.me === me && p.m.to === Q && p.m.captured) && res(x.f, x.sol, me).net >= 0) return `does not retake on ${Q} at once: ${first.m.san} first`;
  if (lastCap && first.m.to !== Q && (has(first, 'check') || has(first, 'capture')) && res(x.f, x.sol, me).net >= 3) return `answers the capture on ${Q} with a stronger move`;
  const G0 = FX.grid(new Chess(x.f)); const loose = FX.hanging(G0, me).filter((h) => h.type !== 'p');
  if (!lastCap && loose.length && !has(first, 'escape') && !has(first, 'defend') && (has(first, 'check') || has(first, 'capture') || has(first, 'fork') || has(first, 'threat')) && res(x.f, x.sol, me).net >= 1) return `leaves the threatened ${loose[0].type} on ${loose[0].sq} for a stronger move first`;
  return null;
};
D.trapped = (x, L, me) => {
  for (let i = 0; i < L.length; i++) { const p = L[i]; if (p.me !== me || !p.m.captured || 'pk'.includes(p.m.captured)) continue;
    const j = Math.max(0, i - 1); const fen = i === 0 ? null : L[j].fen; if (!fen) continue; // the position where the opponent had to save it
    const g = new Chess(fen); if (g.turn() === me) continue; const target = p.m.to; const pc = g.get(target); if (!pc) continue;
    const moves = g.moves({ square: target, verbose: true }); const safe = moves.filter((m) => { const h = new Chess(fen); h.move(m); return FX.see(FX.grid(h), m.to, me) <= 0; });
    if (!safe.length) return `the ${pc.type} on ${target} had no safe square`; }
  // the first move attacks a piece that then has no safe square
  const a = L[0]; const g = new Chess(a.after); const G = FX.grid(g);
  for (const [s, q] of Object.entries(G)) { if (q.color === me || 'pk'.includes(q.type) || !FX.attackers(G, s, me).length || FX.see(G, s, me) <= 0) continue; const moves = g.moves({ square: s, verbose: true }); const safe = moves.filter((m) => { const h = new Chess(a.after); h.move(m); return FX.see(FX.grid(h), m.to, me) <= 0; }); if (!safe.length && L.some((p, i) => i > 0 && p.me === me && p.m.captured && 'nbrq'.includes(p.m.captured))) return `the ${q.type} on ${s} is trapped`; }
  return null;
};
D.matepat = (x, L, me) => {
  if (!endsMate(L)) return null; const last = L[L.length - 1]; const g = new Chess(last.after); const G = FX.grid(g); const k = kingSq(G, other(me)); const [kf, kr] = xy(k);
  const adj = []; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { if (!a && !b) continue; const s = at(kf + a, kr + b); if (s) adj.push(s); }
  const mp = last.m.piece === 'p' ? null : G[last.m.to];
  if (mp && mp.type === 'n' && adj.every((s) => G[s] && G[s].color === other(me))) return 'smothered mate';
  const knights = Object.keys(G).filter((s) => G[s].type === 'n' && G[s].color === me);
  const nHelps = knights.some((n) => adj.some((s) => FX.attackers(G, s, me).some((a) => a.sq === n)) || FX.attackers(G, last.m.to, me).some((a) => a.sq === n));
  if (mp && 'rq'.includes(mp.type) && nHelps && (k[0] === 'a' || k[0] === 'h' || k[1] === '1' || k[1] === '8')) return mp.type === 'r' && ['a1', 'h1', 'a8', 'h8'].includes(k) ? 'Arabian mate' : 'Anastasia or hook mate (rook/queen with a knight)';
  if (mp && mp.type === 'n') return 'knight mate';
  if (nHelps) return 'mate with the knight covering the king';
  return null;
};
D.kpk = (x) => (x.pool === 'kpk' || onlyKP(x.f) ? 'king and pawn ending' : null);
D.breaks = (x) => { if (!x.b) return null; const fx = W.facts(x.f, x.b, { deep: false }); return fx && fx.F.some((f) => f.k === 'break' || (f.k === 'capture' && fx.piece === 'p')) ? 'the master move is a pawn break' : null; };
D.weak = (x) => (x.b && PL.checkJob(x.f, x.b, 'weak').ok ? 'the master move presses a weak pawn' : null);
const LESSON_D = { 'L1-01': 'hanging', 'L1-02': 'safety', 'L1-03': 'fork', 'L1-04': 'pin', 'L1-05': 'skewer', 'L1-06': 'disc', 'L1-07': 'mate1', 'L1-09': 'pawns', 'L1-10': 'opening', 'L1-11': 'activity', 'L1-12': 'mate2',
  'L2-01': 'deflect', 'L2-02': 'attract', 'L2-03': 'removal', 'L2-04': 'interfere', 'L2-05': 'intermezzo', 'L2-06': 'trapped', 'L2-07': 'matepat', 'L2-08': 'mate3', 'L2-09': 'kpk', 'L2-10': 'opening', 'L2-11': 'breaks', 'L2-12': 'weak' };

/* an item as {f, sol, l, ls, b, pool} */
function norm(x) {
  if (x.kind === 'puzzle') return { f: x.f, sol: x.s.split(' '), l: x.l, ls: x.ls, pool: null, puzzle: true };
  if (x.kind === 'pos') { const sol = x.line || (x.ok ? sanToUci(x.f, [x.ok[0]]) : x.b ? [x.b] : []); return { f: x.f, sol, b: x.b || sol[0], pool: x.pool }; }
  return null;
}
function check(lessonId, x) {
  const d = D[LESSON_D[lessonId]]; if (!d) return { ok: true, why: 'no detector (basic mates)' };
  const n = norm(x); if (!n) return { ok: true, why: 'basic mate' };
  if (!n.sol.length && !n.b) return { ok: false, why: 'no answer' };
  const L = lineOf(n.f, n.sol); const me = new Chess(n.f).turn();
  try { const why = d(n, L, me); return { ok: !!why, why: why || 'idea not found' }; } catch (e) { return { ok: false, why: 'error ' + e.message }; }
}

/* ---------- run ---------- */
const LV = { 1: rd('data/course/L1.json'), 2: rd('data/course/L2.json') };
const PZ = rd('data/puzzles.json');
const used = new Set();
const mark = (x) => { used.add(x.i); if (x.f) used.add(x.f); };
for (const n of [1, 2]) { const d = LV[n]; for (const L of d.lessons) { for (const x of [...L.work, ...L.test]) mark(x); for (const s of L.steps) { used.add(s.src); used.add(s.fen); } } for (const x of [...d.exam, ...d.woodpecker]) mark(x); }
for (const n of [1, 2]) { try { const v = rd(`data/course/L${n}-video.json`); for (const V of Object.values(v.lessons)) for (const sc of V.scenes) used.add(sc.fen); } catch (e) {} }
const ownMoves = (p) => Math.ceil(p.s.split(' ').length / 2);
const RANGE = { 1: [550, 1400], 2: [800, 1650] };
const report = { built: new Date().toISOString().slice(0, 10), lessons: {} }; const replaced = [];
for (const n of [1, 2]) {
  const d = LV[n];
  for (const L of d.lessons) {
    const rep = report.lessons[L.id] = { title: L.title, steps: [], sets: { work: [], test: [], exam: [] }, replaced: [] };
    for (const s of L.steps) { const P0 = PZ.find((p) => p.i === s.src); const pz = !!P0 || (s.src !== 'built' && /^[0-9A-Za-z]{5}$/.test(s.src));
      const x = pz ? { kind: 'puzzle', f: s.fen, s: sanToUci(s.fen, s.line).join(' '), l: P0 ? P0.l : null, ls: P0 ? P0.ls : null } : { kind: 'pos', f: s.fen, b: sanToUci(s.fen, [s.line[0]])[0], pool: s.src === 'built' && L.id.endsWith('-10') ? 'ch01-opening' : null, line: sanToUci(s.fen, s.line) };
      const c = check(L.id, x); rep.steps.push({ src: s.src, ...c }); }
    const exam = d.exam.filter((x) => x.lesson === L.id);
    for (const [name, arr] of [['work', L.work], ['test', L.test], ['exam', exam]]) {
      for (let k = 0; k < arr.length; k++) {
        const x = arr[k]; const c = check(L.id, x); rep.sets[name].push({ i: x.i, r: x.r, ...c });
        if (!c.ok && FIX && x.kind === 'pos' && x.pool && x.pool.startsWith('ch0')) {
          const items = rd(`data/positions/${x.pool}.json`).items; let pick = null;
          for (const it of items.filter((y) => !used.has(y.fen) && y.b).sort((a, b) => Math.abs((a.r || 0) - (x.r || 0)) - Math.abs((b.r || 0) - (x.r || 0)))) {
            const nx = { kind: 'pos', pool: x.pool, i: `${x.pool}:${it.g || it.ply}:${it.fen.split(' ')[0].slice(0, 12)}`, f: it.fen, b: it.b, r: it.r, x: it.x || null, w: it.w || null, bl: it.bl || null, y: it.y || null, san: it.san || null, ...(x.lesson ? { lesson: x.lesson } : {}) };
            if (new Chess(it.fen).moves().length && check(L.id, nx).ok) { pick = nx; break; }
          }
          if (pick) { arr[k] = pick; mark(pick); rep.replaced.push({ set: name, out: x.i, in: pick.i, why: c.why, now: check(L.id, pick).why }); replaced.push(`${L.id} ${name}: ${x.i} (${c.why}) -> ${pick.i} (${check(L.id, pick).why})`); }
          else rep.replaced.push({ set: name, out: null, keep: x.i, why: c.why + ' (no replacement found)' });
        }
        if (!c.ok && FIX && x.kind === 'puzzle') {
          const [lo, hi] = RANGE[n]; const maxOwn = L.id === 'L2-08' ? 3 : L.id.endsWith('-09') ? 4 : 3;
          const cands = PZ.filter((p) => !used.has(p.i) && !used.has(p.f) && p.r >= lo && p.r <= hi && ownMoves(p) <= maxOwn).sort((a, b) => Math.abs(a.r - x.r) - Math.abs(b.r - x.r));
          let pick = null; for (const p of cands) { if (check(L.id, { kind: 'puzzle', f: p.f, s: p.s, l: p.l, ls: p.ls }).ok) { pick = p; break; } }
          if (pick) { const nx = { kind: 'puzzle', i: pick.i, f: pick.f, l: pick.l, ls: pick.ls, s: pick.s, r: pick.r, t: pick.t, ...(x.lesson ? { lesson: x.lesson } : {}) }; arr[k] = nx; mark(nx); rep.replaced.push({ set: name, out: x.i, in: pick.i, why: c.why, now: check(L.id, nx).why }); replaced.push(`${L.id} ${name}: ${x.i} (${c.why}) -> ${pick.i} (${check(L.id, nx).why})`); }
          else rep.replaced.push({ set: name, out: null, keep: x.i, why: c.why + ' (no replacement found)' });
        }
      }
    }
    if (FIX) { const ex = d.exam.filter((x) => x.lesson !== L.id); d.exam = [...ex, ...exam].sort((a, b) => (a.lesson < b.lesson ? -1 : a.lesson > b.lesson ? 1 : 0)); }
  }
  // Woodpecker: the lesson of each puzzle's idea (the first detector that passes, most specific first)
  if (FIX) {
    const order = n === 1 ? ['L1-07', 'L1-12', 'L1-06', 'L1-05', 'L1-04', 'L1-03', 'L1-01'] : ['L2-07', 'L2-08', 'L2-02', 'L2-01', 'L2-04', 'L2-05', 'L2-06', 'L2-03', 'L1-07', 'L1-12', 'L1-06', 'L1-05', 'L1-04', 'L1-03', 'L1-01'];
    let tagged = 0; for (const x of d.woodpecker) { const id = order.find((l) => check(l, x).ok); if (id) { x.lesson = id; tagged++; } else delete x.lesson; }
    console.log(`level ${n} woodpecker: ${tagged} of ${d.woodpecker.length} tagged with the lesson of their idea`);
  }
}
// print
let bad = 0, total = 0;
for (const [id, r] of Object.entries(report.lessons)) {
  const all = [...r.sets.work, ...r.sets.test, ...r.sets.exam]; const nb = all.filter((y) => !y.ok); total += all.length; bad += nb.length;
  const sb = r.steps.filter((y) => !y.ok);
  console.log(`${id} ${r.title}: sets ${all.length - nb.length}/${all.length} fit${nb.length ? ' | misfits: ' + nb.map((y) => y.i + ' (' + y.why + ')').join('; ') : ''}${sb.length ? ` | guided misfits: ${sb.map((y) => y.src + ' (' + y.why + ')').join('; ')}` : ''}`);
}
console.log(`\ntotal: ${total - bad} of ${total} positions fit their lesson`);
if (FIX) {
  for (const n of [1, 2]) fs.writeFileSync(R + `data/course/L${n}.json`, JSON.stringify(LV[n]));
  fs.writeFileSync(R + 'data/course/audit.json', JSON.stringify(report));
  console.log(`\nreplaced ${replaced.length}:\n` + replaced.join('\n'));
}
