// Builds data/course/plan.json: positions for the plan trainer (choose the job of your move, then play it).
// From master games (pools ch06-plans, ch07-structures): the master's move must be Stockfish 17.1's best by >= 30 cp,
// the position not already decided (|eval| <= 300), and the move must do a planning job by the checker in js/plan.js.
// "امنع خطته" (stop) is proved with the engine: the opponent's best move after a null move (his threat) loses >= 100 cp of
// its value, or becomes illegal, once the master's move is on the board.
// Positions used in Levels 1-2 (sets, guided steps, videos) are left out. node tools/course/build_plan.mjs
import fs from 'fs'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js'); const Plan = require('../../js/plan.js');
const R = new URL('../../', import.meta.url).pathname; const rd = (f) => JSON.parse(fs.readFileSync(R + f, 'utf8'));
/* node tools/course/build_plan.mjs refresh: re-check the engine-free jobs of data/course/plan.json with the current
   js/plan.js (keeps the engine-proved "stop" and its threat), drop items left without a job, re-pick the primary job */
if (process.argv[2] === 'refresh') {
  const D = rd('data/course/plan.json'); const PRI = ['stop', 'weak', 'pawn', 'activate', 'king', 'develop']; const by = {}; const items = [];
  for (const x of D.items) {
    const jobs = [...(x.jobs.includes('stop') ? ['stop'] : []), ...Plan.jobsOf(x.f, x.b).filter((k) => !['tactic', 'safe', 'trade'].includes(k))];
    if (!jobs.length) continue; const why = Object.fromEntries(jobs.filter((k) => k !== 'stop').map((k) => [k, Plan.checkJob(x.f, x.b, k).why])); if (jobs.includes('stop')) why.stop = x.why.stop;
    const primary = PRI.find((k) => jobs.includes(k)); by[primary] = (by[primary] || 0) + 1; items.push({ ...x, jobs, why, primary });
  }
  fs.writeFileSync(R + 'data/course/plan.json', JSON.stringify({ ...D, n: items.length, by, items }));
  console.log('refreshed', D.items.length, '->', items.length, JSON.stringify(by)); process.exit(0);
}
const used = new Set();
for (const n of [1, 2]) { const L = rd(`data/course/L${n}.json`); for (const x of [...L.exam, ...L.woodpecker]) used.add(x.f); for (const l of L.lessons) { for (const x of [...l.work, ...l.test]) used.add(x.f); for (const s of l.steps) used.add(s.fen); }
  const V = rd(`data/course/L${n}-video.json`); for (const v of Object.values(V.lessons)) for (const s of v.scenes) used.add(s.fen); }
const legal = (fen) => { const g = new Chess(fen); if (!g.validate_fen(fen).valid || !g.moves().length) return false; const p = fen.split(' '); p[1] = p[1] === 'w' ? 'b' : 'w'; p[3] = '-'; return !new Chess(p.join(' ')).in_check(); };
const flip = (fen) => { const p = fen.split(' '); p[1] = p[1] === 'w' ? 'b' : 'w'; p[3] = '-'; return p.join(' '); };
let seed = 17; const rnd = (n) => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed % n; };
const cands = [];
/* quiet moves only (no capture, no check): a plan, not a reflex. Master games, plus real opening positions (ch01-opening,
   lower-rated games) where Stockfish's best is the move to find */
for (const name of ['ch06-plans', 'ch07-structures', 'ch01-opening']) for (const x0 of rd(`data/positions/${name}.json`).items) {
  const x = name === 'ch01-opening' ? { ...x0, mv: x0.b, loss: 0 } : x0;
  if (!x.mv || used.has(x.fen) || x.loss !== 0 || x.mv !== x.b || !legal(x.fen)) continue;
  const m = new Chess(x.fen).move({ from: x.mv.slice(0, 2), to: x.mv.slice(2, 4), promotion: x.mv[4] || 'q' }); if (!m || m.san.includes('+') || m.captured) continue;
  cands.push({ ...x, pool: name, san: m.san });
}
for (let i = cands.length - 1; i > 0; i--) { const j = rnd(i + 1); [cands[i], cands[j]] = [cands[j], cands[i]]; }
const pool = new Pool(4); const out = []; const want = { stop: 30, weak: 30, pawn: 30, activate: 35, king: 15, develop: 20 }; const got = {};
const PRIOR = ['stop', 'weak', 'pawn', 'activate', 'king', 'develop'];
let checked = 0;
async function judge(x) {
  const s = x.fen.split(' ')[1] === 'w' ? 1 : -1; const a = await pool.analyse(x.fen, { depth: 18, multipv: 2 }); checked++;
  const t = a.lines[0], u = a.lines[1]; if (!t || !u) return null;
  if (new Chess(x.fen).move(t.pv[0], { sloppy: true }).san !== x.san) return null;
  const margin = s * (t.cpWhite - u.cpWhite); if (margin < 30 || Math.abs(t.cpWhite) > 300) return null;
  let jobs = Plan.jobsOf(x.fen, x.mv).filter((k) => k !== 'tactic' && k !== 'safe' && k !== 'trade');
  // stop: his threat before (null move) vs after the master's move
  let threat = null;
  try {
    const nf = flip(x.fen); if (legal(nf)) {
      const n0 = await pool.analyse(nf, { depth: 14 }); const tm = n0.lines[0] && n0.best; // the opponent moves twice: his best "free" move
      if (tm) { const v0 = -s * n0.lines[0].cpWhite; // value for the opponent
        const g = new Chess(x.fen); g.move({ from: x.mv.slice(0, 2), to: x.mv.slice(2, 4), promotion: x.mv[4] || 'q' }); const afterFen = g.fen();
        const tsan = new Chess(nf).move(tm, { sloppy: true }).san; const stillLegal = new Chess(afterFen).moves({ verbose: true }).some((mm) => mm.from + mm.to === tm.slice(0, 4));
        let v1 = -Infinity; if (stillLegal) { const n1 = await pool.analyse(afterFen, { depth: 14, searchmoves: [tm] }); v1 = n1.lines[0] ? -s * n1.lines[0].cpWhite : -Infinity; }
        const quietThreat = !new Chess(nf).move(tm, { sloppy: true }).captured; // a plan or a threat, not a capture he could always make
        if (quietThreat && v0 - v1 >= 100 && v0 > -150) { jobs = ['stop', ...jobs]; threat = { san: tsan, quiet: quietThreat }; } // a quiet plan move of his, not a capture
      }
    }
  } catch (e) { /* no stop */ }
  if (!jobs.length) return null;
  const why = Object.fromEntries(jobs.filter((k) => k !== 'stop').map((k) => [k, Plan.checkJob(x.fen, x.mv, k).why]));
  if (threat) why.stop = `يمنع ${threat.san}، وهي ما كان يريده الخصم.`;
  return { i: `plan:${x.fen.split(' ')[0].slice(0, 24)}`, f: x.fen, b: x.mv, san: x.san, jobs, why, margin, ev: t.cpWhite, w: x.w, bl: x.bl, y: x.y, ply: x.ply, pool: x.pool, threat: threat && threat.san };
}
const full = () => PRIOR.every((k) => (got[k] || 0) >= want[k]);
const queue = cands.slice(0, 4000); const BATCH = 16;
for (let i = 0; i < queue.length && !full(); i += BATCH) {
  const res = await Promise.all(queue.slice(i, i + BATCH).map((x) => judge(x).catch(() => null)));
  for (const r of res) { if (!r) continue; const k = PRIOR.find((j) => r.jobs.includes(j)); if (!k || (got[k] || 0) >= want[k]) continue; r.primary = k; got[k] = (got[k] || 0) + 1; out.push(r); }
  if (i % 160 === 0) console.log('checked', checked, 'kept', out.length, JSON.stringify(got));
}
pool.close();
fs.writeFileSync(R + 'data/course/plan.json', JSON.stringify({ about: 'Plan trainer positions from master games (tools/course/build_plan.mjs).', n: out.length, by: got, items: out }));
console.log('done: checked', checked, 'kept', out.length, JSON.stringify(got));
