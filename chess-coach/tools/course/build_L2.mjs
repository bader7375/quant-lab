// Builds data/course/L2.json from tools/course/L2-lessons.mjs (the same checks as build_L1.mjs) and the pools of
// tools/course/l2_pools.mjs. Nothing used in Level 1 (sets, guided positions, videos) is used again.
//  - guided positions: legal; a puzzle's position must equal the Lichess position; the line legal; the answer accepted
//    by Stockfish 17.1 (mate: keeps the fastest mate; otherwise within 30 cp of the best), or for king-and-pawn steps
//    marked `exact`, the only winning move by the exact solver (kpk.mjs);
//  - sets: puzzles of the lesson's themes (900-1650, at most 3 moves to find), easiest first, spread over the range;
//    king-and-pawn drills with their single correct move (judged exactly in the app); master positions for strategy.
// node tools/course/build_L2.mjs
import fs from 'fs'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs'; import { L2 } from './L2-lessons.mjs'; import { solveKPK } from './kpk.mjs';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js');
const R = new URL('../../', import.meta.url).pathname; const rd = (f) => JSON.parse(fs.readFileSync(R + f, 'utf8'));
const legalFen = (fen) => { const g = new Chess(fen); if (!g.validate_fen(fen).valid || !g.moves().length) return false; const p = fen.split(' '); p[1] = p[1] === 'w' ? 'b' : 'w'; p[3] = '-'; return !new Chess(p.join(' ')).in_check(); };
const PZ = rd('data/puzzles.json').filter((p) => legalFen(p.f)); const PZI = Object.fromEntries(PZ.map((p) => [p.i, p]));
const pool = new Pool(4); const errors = []; const used = new Set(); const KPK = solveKPK();
// everything Level 1 uses
const L1 = rd('data/course/L1.json'); const V1 = rd('data/course/L1-video.json');
for (const L of L1.lessons) { for (const x of [...L.work, ...L.test]) { used.add(x.i); used.add(x.f); } for (const s of L.steps) { used.add(s.src); used.add(s.fen); } }
for (const x of [...L1.exam, ...L1.woodpecker]) { used.add(x.i); used.add(x.f); }
for (const V of Object.values(V1.lessons)) for (const s of V.scenes) used.add(s.fen);
// Level 2's own video demonstrations stay out of its sets
const { VIDEO: V2 } = await import('./L2-video.mjs'); for (const sc of Object.values(V2).flat()) if (sc.fen && sc.fen !== 'START') used.add(sc.fen);
for (const p of PZ) if (used.has(p.f)) used.add(p.i);
const sanOf = (fen, u) => { const m = new Chess(fen).move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || 'q' }); return m ? m.san : null; };
for (const L of L2) for (const st of L.steps) { if (PZI[st.src]) used.add(st.src); used.add(st.fen); }
const out = { level: 2, built: new Date().toISOString().slice(0, 10), lessons: [] };
for (const L of L2) {
  const steps = [];
  for (const st of L.steps) {
    const g = new Chess(st.fen); const fen0 = g.fen();
    if (!legalFen(st.fen)) { errors.push(`${L.id} illegal position ${st.fen}`); continue; }
    if (PZI[st.src] && PZI[st.src].f !== st.fen) errors.push(`${L.id} ${st.src}: the position differs from the puzzle (${PZI[st.src].f})`);
    for (const s of st.line) if (!g.move(s, { sloppy: true })) { errors.push(`${L.id} illegal line move ${s} in ${st.fen}`); break; }
    const first = new Chess(fen0).move(st.line[0], { sloppy: true }); const firstSan = first && first.san;
    if (st.exact) { // king and pawn: the exact solver must give this as the only winning move
      const ms = KPK.moves(fen0); const win = ms.filter((m) => m.result === 'win').map((m) => m.san);
      if (win.length !== 1 || win[0] !== firstSan) errors.push(`${L.id} exact: winning moves ${win.join(' ')} (answer ${firstSan}) in ${st.fen}`);
      steps.push({ ...st, fen: fen0, ok: win, rule: { kind: 'exact' }, eval: 'win' }); continue;
    }
    const a = await pool.analyse(fen0, { depth: 18, multipv: 8 }); const stm = fen0.split(' ')[1] === 'w' ? 1 : -1;
    const best = a.lines[0]; const sc = (l) => stm * l.cpWhite;
    let rule, ok;
    if (best.mate != null && best.mate > 0) { rule = { kind: 'mate', mate: best.mate, slack: 0 }; ok = a.lines.filter((l) => l.mate != null && l.mate > 0 && l.mate <= best.mate); }
    else { rule = { kind: 'cp', tol: 30 }; ok = a.lines.filter((l) => sc(best) - sc(l) <= 30); }
    const okSan = ok.map((l) => sanOf(fen0, l.pv[0]));
    if (!okSan.includes(firstSan)) {
      const u = first.from + first.to + (first.promotion || ''); const b = await pool.analyse(fen0, { depth: 18, searchmoves: [u] }); const l = b.lines[0];
      const good = rule.kind === 'mate' ? l.mate != null && l.mate > 0 && l.mate <= rule.mate : sc(best) - sc(l) <= 30;
      if (good) okSan.push(firstSan); else errors.push(`${L.id} answer ${firstSan} not accepted (best ${sanOf(fen0, best.pv[0])} ${best.mate != null ? '#' + best.mate : best.cpWhite}; answer ${l.mate != null ? '#' + l.mate : l.cpWhite}) in ${st.fen}`);
    }
    steps.push({ ...st, fen: fen0, ok: [...new Set(okSan)], rule, eval: best.mate != null ? `#${best.mate}` : best.cpWhite });
  }
  out.lessons.push({ ...L, steps });
}
// ---------- exercise sets ----------
const spread = (arr, n) => { if (arr.length <= n) return arr.slice(); const o = []; for (let i = 0; i < n; i++) o.push(arr[Math.floor(i * arr.length / n)]); return o; };
const ownMoves = (p) => Math.ceil(p.s.split(' ').length / 2);
const pzBy = (themes, min, max, maxOwn = 3) => PZ.filter((p) => !used.has(p.i) && !used.has(p.f) && p.r >= min && p.r <= max && p.t.some((t) => themes.includes(t)) && ownMoves(p) <= maxOwn).sort((a, b) => a.r - b.r);
const take = (list, n) => { const s = spread(list, n); for (const p of s) { used.add(p.i); used.add(p.f); } return s; };
const pzItem = (p) => ({ kind: 'puzzle', i: p.i, f: p.f, l: p.l, ls: p.ls, s: p.s, r: p.r, t: p.t });
const poolList = (name) => rd(`data/positions/${name}.json`).items.filter((x) => !used.has(x.fen) && legalFen(x.fen)).sort((a, b) => (a.r || 0) - (b.r || 0));
const posItem = (name, x) => ({ kind: 'pos', pool: name, i: `${name}:${x.fen.split(' ')[0].slice(0, 20)}`, f: x.fen, b: x.b, r: x.r, w: x.w || null, bl: x.bl || null, y: x.y || null, san: x.san || null, target: x.target || null });
const takePool = (name, n) => { const s = spread(poolList(name), n); for (const x of s) used.add(x.fen); return s.map((x) => posItem(name, x)); };
let seed = 5; const rnd = (n) => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed % n; };
const KD = rd('data/positions/l2-kpk.json').items.filter((x) => !used.has(x.fen));
const kpkTake = (result, n) => { const c = KD.filter((x) => x.result === result && !used.has(x.fen)); const o = []; while (o.length < n && c.length) { const x = c.splice(rnd(c.length), 1)[0]; used.add(x.fen); o.push({ kind: 'pos', pool: 'kpk', i: `kpk:${x.fen.split(' ').slice(0, 2).join(' ')}`, f: x.fen, ok: x.ok, result: x.result, r: 1200 }); } return o; };
for (const L of out.lessons) {
  const W = L.work; let work = [], test = [];
  if (W.src === 'puzzles') { const list = pzBy(W.themes, W.min || 900, W.max || 1650); work = take(list, 14).map(pzItem); test = take(list.filter((p) => !used.has(p.i)), 10).map(pzItem); }
  if (W.src === 'pool') { work = takePool(W.pool, 16); test = takePool(W.pool, 8); }
  if (W.src === 'kpk') {
    const pz = pzBy(W.also.themes, W.also.min, W.also.max, 4); const pw = take(pz, 6).map(pzItem); const pt = take(pz.filter((p) => !used.has(p.i)), 5).map(pzItem);
    work = [...kpkTake('win', 5), ...kpkTake('draw', 3), ...pw]; test = [...kpkTake('win', 3), ...kpkTake('draw', 2), ...pt];
  }
  L.work = work; L.test = test;
}
// the exam: a fixed share for every lesson, from positions used nowhere else
const examPlan = [['L2-01', 3], ['L2-02', 3], ['L2-03', 2], ['L2-04', 3], ['L2-05', 3], ['L2-06', 2], ['L2-07', 3], ['L2-08', 3], ['L2-09', 2], ['L2-10', 2], ['L2-11', 2], ['L2-12', 2]];
out.exam = [];
for (const [id, n] of examPlan) {
  const W = L2.find((x) => x.id === id).work; let got = [];
  if (W.src === 'puzzles') got = take(pzBy(W.themes, W.min || 900, W.max || 1650), n).map(pzItem);
  if (W.src === 'pool') got = takePool(W.pool, n);
  if (W.src === 'kpk') got = [...kpkTake('win', 1), ...kpkTake('draw', 1)].slice(0, n);
  if (got.length < n) errors.push(`exam ${id}: only ${got.length} of ${n}`);
  out.exam.push(...got.map((x) => ({ ...x, lesson: id })));
}
// Woodpecker: the level's tactics, at most 3 moves to find, never seen elsewhere
const TH = ['deflection', 'attraction', 'capturingDefender', 'interference', 'clearance', 'intermezzo', 'trappedPiece', 'smotheredMate', 'anastasiaMate', 'hookMate', 'mateIn3', 'fork', 'pin', 'skewer', 'discoveredAttack', 'doubleCheck', 'xRayAttack', 'sacrifice'];
out.woodpecker = take(pzBy(TH, 1000, 1650), 120).map(pzItem);
fs.writeFileSync(R + 'data/course/L2.json', JSON.stringify(out));
console.log('exam by lesson', JSON.stringify(out.exam.reduce((o, x) => { o[x.lesson] = (o[x.lesson] || 0) + 1; return o; }, {})), 'total', out.exam.length);
console.log('lessons', out.lessons.length, 'steps', out.lessons.reduce((s, L) => s + L.steps.length, 0), 'work', out.lessons.map((L) => L.work.length).join(','), 'test', out.lessons.map((L) => L.test.length).join(','), 'woodpecker', out.woodpecker.length, 'bytes', fs.statSync(R + 'data/course/L2.json').size);
const rr = (arr) => arr.filter((x) => x.r).map((x) => x.r); const ratings = out.lessons.flatMap((L) => rr(L.work.filter((x) => x.kind === 'puzzle')));
console.log('workbook puzzle ratings', Math.min(...ratings), '-', Math.max(...ratings));
for (const L of out.lessons) for (const s of L.steps) console.log(L.id, s.src, s.line[0], '| ok:', s.ok.join(' '), '| eval', s.eval, s.rule.kind);
console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no errors');
pool.close();
