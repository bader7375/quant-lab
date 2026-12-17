// Builds data/course/L1.json from tools/course/L1-lessons.mjs:
//  - every guided position: legal, its line legal, and Stockfish 17.1 (depth 18, MultiPV 8) agrees with the answer:
//    "mate" steps accept moves that keep the fastest mate (basic mates: within 2 moves of it); "draw" steps accept moves
//    that keep the draw (score >= -0.5 for the side to move); others accept moves within 30 cp of the best.
//    The accepted SAN list is stored; moves outside it are judged live in the browser with the same rule.
//  - exercise sets drawn by theme and rating, never reusing a position across lessons, workbook, test, Woodpecker, exam.
// node tools/course/build_L1.mjs
import fs from 'fs'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs'; import { L1 } from './L1-lessons.mjs';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js');
const R = new URL('../../', import.meta.url).pathname; const rd = (f) => JSON.parse(fs.readFileSync(R + f, 'utf8'));
/* a position is usable only if it is legal: the side not to move is not in check, and the side to move has a move
   (data/opposition.json has one broken entry, opp-5, with the black king in check from a pawn on White's turn) */
const legalFen = (fen) => { const g = new Chess(fen); if (!g.validate_fen(fen).valid || !g.moves().length) return false; const p = fen.split(' '); p[1] = p[1] === 'w' ? 'b' : 'w'; p[3] = '-'; return !new Chess(p.join(' ')).in_check(); };
const PZ = rd('data/puzzles.json').filter((p) => legalFen(p.f)); const OPP = rd('data/opposition.json').filter((x) => legalFen(x.f));
const pool = new Pool(4); const errors = []; const used = new Set();
const sanOf = (fen, u) => { const m = new Chess(fen).move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || 'q' }); return m ? m.san : null; };
const material = (fen) => fen.split(' ')[0].replace(/[^a-zA-Z]/g, '').split('').sort().join('');
for (const L of L1) for (const st of L.steps) if (/^[0-9A-Za-z]{5}$/.test(st.src)) used.add(st.src);
const out = { level: 1, built: new Date().toISOString().slice(0, 10), lessons: [] };
for (const L of L1) {
  const steps = [];
  for (const st of L.steps) {
    const g = new Chess(st.fen); const fen0 = g.fen();
    if (!g.fen() || g.game_over() || !/K/.test(st.fen.split(' ')[0]) || !/k/.test(st.fen.split(' ')[0])) { errors.push(`${L.id} bad fen ${st.fen}`); continue; }
    for (const s of st.line) if (!g.move(s, { sloppy: true })) { errors.push(`${L.id} illegal line move ${s} in ${st.fen}`); break; }
    const a = await pool.analyse(fen0, { depth: 18, multipv: 8 }); const stm = fen0.split(' ')[1] === 'w' ? 1 : -1;
    const best = a.lines[0]; const sc = (l) => stm * l.cpWhite; const basic = /^(Kk|KQk|KRk|Kkq|Kkr)$/.test(material(fen0).replace(/[a-z]/g, (c) => c)) || /^[KQRk]+$/.test(fen0.split(' ')[0].replace(/[\d\/]/g, ''));
    let rule, ok;
    if (best.mate != null && best.mate > 0) { const slack = basic && best.mate > 2 ? 2 : 0; /* a mate in one or two is exact */ rule = { kind: 'mate', mate: best.mate, slack }; ok = a.lines.filter((l) => l.mate != null && l.mate > 0 && l.mate <= best.mate + slack); }
    else if (st.goal === 'draw' || Math.abs(sc(best)) < 60 && st.goal === 'draw') { rule = { kind: 'draw' }; ok = a.lines.filter((l) => sc(l) >= -50); }
    else { rule = { kind: 'cp', tol: 30 }; ok = a.lines.filter((l) => sc(best) - sc(l) <= 30); }
    let okSan = ok.map((l) => sanOf(fen0, l.pv[0]));
    if (st.samePiece) { const pc = new Chess(fen0).move(st.line[0], { sloppy: true }).piece; okSan = okSan.filter((x) => new Chess(fen0).move(x).piece === pc); rule.piece = pc; } // "where does the queen go?" accepts queen moves only
    const first = new Chess(fen0).move(st.line[0], { sloppy: true }); const firstSan = first && first.san;
    if (!okSan.includes(firstSan)) {
      // the answer may lie outside the 8 lines: check it directly
      const u = first.from + first.to + (first.promotion || ''); const b = await pool.analyse(fen0, { depth: 18, searchmoves: [u] }); const l = b.lines[0];
      const good = rule.kind === 'mate' ? l.mate != null && l.mate > 0 && l.mate <= rule.mate + rule.slack : rule.kind === 'draw' ? sc(l) >= -50 : sc(best) - sc(l) <= 30;
      if (good) okSan.push(firstSan); else errors.push(`${L.id} answer ${firstSan} not accepted by Stockfish (best ${sanOf(fen0, best.pv[0])} ${best.mate != null ? '#' + best.mate : best.cpWhite}; answer ${l.mate != null ? '#' + l.mate : l.cpWhite}) in ${st.fen}`);
    }
    steps.push({ ...st, fen: fen0, ok: [...new Set(okSan)], rule, eval: best.mate != null ? `#${best.mate}` : best.cpWhite, bestLine: a.lines[0].pv.slice(0, 6).map((u, i, arr) => u) });
  }
  out.lessons.push({ ...L, steps });
}
// ---------- exercise sets ----------
// Level 1 rules: puzzles of at most 3 moves to find (pawn endings 4), easiest first; lesson 1 takes non-mate puzzles before
// mates (mates have their own lessons); real-game positions from the lowest-rated games available.
const spread = (arr, n) => { if (arr.length <= n) return arr.slice(); const o = []; for (let i = 0; i < n; i++) o.push(arr[Math.floor(i * arr.length / n)]); return o; };
const ownMoves = (p) => Math.ceil(p.s.split(' ').length / 2);
const pzBy = (themes, max, { maxOwn = 3, avoid = [] } = {}) => PZ.filter((p) => !used.has(p.i) && p.r <= max && p.t.some((t) => themes.includes(t)) && ownMoves(p) <= maxOwn && !p.t.some((t) => avoid.includes(t))).sort((a, b) => a.r - b.r);
const take = (list, n) => { const s = spread(list, n); for (const p of s) used.add(p.i); return s; };
const pzItem = (p) => ({ kind: 'puzzle', i: p.i, f: p.f, l: p.l, ls: p.ls, s: p.s, r: p.r, t: p.t });
const poolItems = (name, f, n) => { const it = rd(`data/positions/${name}.json`).items.filter(f).filter((x) => !used.has(x.fen) && legalFen(x.fen)).sort((a, b) => (a.r || 0) - (b.r || 0)); const s = it.slice(0, n); for (const x of s) used.add(x.fen); return s.map((x) => ({ kind: 'pos', pool: name, i: `${name}:${x.g || x.ply}:${x.fen.split(' ')[0].slice(0, 12)}`, f: x.fen, b: x.b, r: x.r, x: x.x || null, w: x.w || null, bl: x.bl || null, y: x.y || null, san: x.san || null })); };
const lessonList = (L) => { const W = L.work; if (W.src !== 'puzzles') return []; const maxOwn = W.themes.includes('pawnEndgame') ? 4 : 3;
  if (L.id === 'L1-01') { const a = pzBy(W.themes, W.max, { maxOwn, avoid: ['mate'] }); const m = pzBy(W.themes, W.max, { maxOwn }).filter((p) => !a.includes(p)); return a.concat(m); }
  return pzBy(W.themes, W.max, { maxOwn }); };
for (const L of out.lessons) {
  const W = L.work; let work = [], test = [];
  if (W.src === 'puzzles') { const list = lessonList(L); const wl = take(list, 14); const rest = list.filter((p) => !used.has(p.i)); const tl = take(rest, 10); work = wl.map(pzItem); test = tl.map(pzItem); }
  if (W.also && W.also.src === 'pool') { const items = poolItems(W.also.pool, (x) => (!W.also.maxPly || x.ply <= W.also.maxPly) && (W.also.pool !== 'ch02-safety' || x.x), 6); work = work.concat(items.slice(0, 4)); test = test.concat(items.slice(4, 6)); }
  if (W.also && W.also.src === 'opp') { const o = OPP.map((x) => ({ kind: 'pos', pool: 'opp', i: x.i, f: x.f, b: x.best, r: 1000, result: x.result })).filter((x) => !L.steps.some((s) => s.src === x.i)); work = work.concat(o.slice(0, 6)); test = test.concat(o.slice(6, 9)); }
  if (W.src === 'pool') { const items = poolItems(W.pool, (x) => (x.mt || []).some((t) => W.mt.includes(t)) && x.loss === 0 && !L.steps.some((s) => s.fen === x.fen), 26); work = items.slice(0, 16); test = items.slice(16, 24); L._examPool = items.slice(24, 26); }
  if (W.src === 'basic') { work = W.kinds.concat(['kqk', 'krk', 'krk', 'krk', 'kqk', 'krk', 'krk']).slice(0, W.n).map((k, i) => ({ kind: 'basic', i: `basic-${k}-${i}`, basic: k })); test = ['kqk', 'krk', 'krk', 'kqk'].map((k, i) => ({ kind: 'basic', i: `basic-test-${k}-${i}`, basic: k })); }
  L.work = work; L.test = test;
}
// the exam: a fixed share for every lesson, from positions used nowhere else
const examPlan = [['L1-01', 3], ['L1-02', 3], ['L1-03', 3], ['L1-04', 3], ['L1-05', 2], ['L1-06', 2], ['L1-07', 3], ['L1-08', 2], ['L1-09', 3], ['L1-10', 2], ['L1-11', 2], ['L1-12', 2]];
out.exam = [];
for (const [id, n] of examPlan) {
  const L = out.lessons.find((x) => x.id === id); const W = L1.find((x) => x.id === id).work;
  if (W.src === 'basic') { out.exam.push({ kind: 'basic', i: 'exam-kqk', basic: 'kqk', lesson: id }, { kind: 'basic', i: 'exam-krk', basic: 'krk', lesson: id }); continue; }
  if (W.src === 'pool') { out.exam.push(...(L._examPool || []).slice(0, n).map((x) => ({ ...x, lesson: id }))); continue; }
  let got = take(lessonList({ ...L, work: W }).filter((p) => !used.has(p.i)), n).map(pzItem);
  if (got.length < n && W.also && W.also.src === 'pool') got = got.concat(poolItems(W.also.pool, (x) => (!W.also.maxPly || x.ply <= W.also.maxPly) && (W.also.pool !== 'ch02-safety' || x.x), n - got.length));
  out.exam.push(...got.map((x) => ({ ...x, lesson: id })));
}
for (const L of out.lessons) delete L._examPool;
// Woodpecker: the level's tactics, at most 3 moves to find, never seen in a lesson or the exam
const TH = ['fork', 'pin', 'skewer', 'discoveredAttack', 'doubleCheck', 'mateIn1', 'mateIn2', 'hangingPiece', 'backRankMate', 'xRayAttack'];
out.woodpecker = take(pzBy(TH, 1300), 120).map(pzItem);
console.log('exam by lesson', JSON.stringify(out.exam.reduce((o, x) => { const k = x.lesson || x.kind; o[k] = (o[k] || 0) + 1; return o; }, {})));
fs.mkdirSync(R + 'data/course', { recursive: true }); fs.writeFileSync(R + 'data/course/L1.json', JSON.stringify(out));
console.log('lessons', out.lessons.length, 'steps', out.lessons.reduce((s, L) => s + L.steps.length, 0), 'work', out.lessons.map((L) => L.work.length).join(','), 'test', out.lessons.map((L) => L.test.length).join(','), 'woodpecker', out.woodpecker.length, 'exam', out.exam.length, 'bytes', fs.statSync(R + 'data/course/L1.json').size);
for (const L of out.lessons) for (const s of L.steps) console.log(L.id, s.src, s.line[0], '| ok:', s.ok.join(' '), '| eval', s.eval, s.rule.kind);
console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no errors');
pool.close();
