// A writing aid for tools/course/models.mjs: for every move of a game, what Stockfish and Maia say about the position,
// so the notes rest on facts. Per ply: the move and its facts, Stockfish's eval and best line, the loss of the move,
// Maia-1500's most likely moves, and the first tempting move that is clearly worse with Stockfish's answer to it.
//   node tools/course/model_scan.mjs <game id> [depth]      (the moves come from MODELS[].moves or data/masters.json)
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { Pool } from '../sfpool.mjs'; import { MODELS } from './models.mjs';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js'); const W = require('../../js/why.js');
const R = new URL('../../', import.meta.url).pathname; const MaiaNet = require(R + 'engines/maia/maia.js');
const man = JSON.parse(fs.readFileSync(R + 'engines/maia/manifest.json', 'utf8')); const net = MaiaNet.load(fs.readFileSync(path.join(R, 'engines/maia', man.files[1500].file)), man);
const [id, dep = '18'] = process.argv.slice(2); const D = +dep;
const M = MODELS.find((m) => m.id === id); const G = JSON.parse(fs.readFileSync(R + 'data/masters.json', 'utf8')).find((g) => g.id === id);
const sans = M && M.moves ? M.moves.split(/\s+/) : G.sans;
const wp = (cp) => 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * cp)) - 1);
const cpOf = (l) => (l.mate != null ? (l.mate > 0 ? 10000 - l.mate * 10 : -10000 - l.mate * 10) : l.cp);
const pool = new Pool(4);
const g = new Chess(); const fens = [g.fen()], ucis = [];
for (const s of sans) { const m = g.move(s, { sloppy: true }); if (!m) { console.log('ILLEGAL', s); process.exit(1); } ucis.push(m.from + m.to + (m.promotion || '')); fens.push(g.fen()); }
const san = (f, u) => { const m = new Chess(f).move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || 'q' }); return m ? m.san : u; };
const line = (f, pv, n = 5) => { const c = new Chess(f); const o = []; for (const u of pv.slice(0, n)) { const m = c.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || 'q' }); if (!m) break; o.push(m.san); } return o.join(' '); };
const jobs = fens.slice(0, -1).map(async (f, i) => {
  const a = await pool.analyse(f, { depth: D, multipv: 2 }); const best = a.lines[0]; const e0 = cpOf(best);
  const played = a.lines.find((l) => l.pv[0] === ucis[i]) || (await pool.analyse(f, { depth: D, searchmoves: [ucis[i]] })).lines[0];
  const ep = cpOf(played); const loss = Math.max(0, Math.round(wp(e0) - wp(ep)));
  const pol = net.evaluate(MaiaNet.STARTPOS, ucis.slice(0, i)).policy.slice(0, 4);
  let alt = null;
  for (const c of pol.filter((c) => c.uci !== ucis[i] && c.p >= 0.05).slice(0, 3)) {
    const b = await pool.analyse(f, { depth: D - 2, searchmoves: [c.uci] }); const l = b.lines[0]; if (!l) continue; const ea = cpOf(l);
    if (wp(ep) - wp(ea) >= 8) { alt = { san: c.san, p: Math.round(100 * c.p), ev: ea, line: line(f, l.pv, 6), pv: l.pv }; break; }
  }
  const me = f.split(' ')[1]; const fx = W.facts(f, ucis[i]);
  const evW = (cp, f2) => (f2.split(' ')[1] === 'w' ? cp : -cp);
  let o = `\n${i + 1}. ${me === 'w' ? Math.floor(i / 2) + 1 + '.' : Math.floor(i / 2) + 1 + '...'}${sans[i]}  [eval W ${evW(ep, f)} | best ${san(f, best.pv[0])} ${evW(e0, f)} | loss ${loss}%]`;
  o += `\n   does: ${W.say(fx, me === 'w' ? 'W' : 'B')}`;
  if (best.pv[0] !== ucis[i]) o += `\n   SF best: ${line(f, best.pv, 6)}`;
  o += `\n   maia: ${pol.map((c) => `${c.san} ${Math.round(100 * c.p)}%`).join(', ')}`;
  if (alt) { const rows = W.lineRows(f, alt.pv, me, { narrate: true, max: 5 }); o += `\n   IF ${alt.san} (${alt.p}%): eval W ${evW(alt.ev, f)} | ${alt.line}`; for (const r of rows.slice(1)) o += `\n      ${r.num} ${r.text}`; o += `\n      => ${W.resultText(W.lineResult(f, alt.pv, me), me)}`; }
  return o;
});
for (const j of jobs) process.stdout.write(await j);
console.log(); pool.close();
