// node tools/course/pool.mjs <pool> <filterJS> [count] — prints pool positions with the move played (x), best (b), tags
import fs from 'fs'; import { createRequire } from 'module';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js');
const [pool, filt = 'true', count = '5'] = process.argv.slice(2);
const items = JSON.parse(fs.readFileSync(new URL(`../../data/positions/${pool}.json`, import.meta.url))).items;
const f = new Function('x', 'return ' + filt);
const san = (fen, u) => { const m = new Chess(fen).move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || 'q' }); return m ? m.san : u; };
const sel = items.filter(f).slice(0, +count);
for (const x of sel) { console.log(`\n${x.fen} | r${x.r} ply${x.ply} | played ${x.x || x.san || '-'} | best ${san(x.fen, x.b)} | ${(x.mt || x.t || []).join(',')}`); console.log(new Chess(x.fen).ascii().split('\n').slice(1, 9).join('\n')); }
console.log('matches', items.filter(f).length);
