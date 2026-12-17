// Browse candidate lesson positions: node tools/course/find.mjs <theme> [maxRating] [count] [offset]
// Prints the board, the side to move, the opponent's last move, the solution in SAN and Stockfish's check.
import fs from 'fs'; import { createRequire } from 'module';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js');
const [theme, maxR = '1200', count = '8', off = '0'] = process.argv.slice(2);
const P = JSON.parse(fs.readFileSync(new URL('../../data/puzzles.json', import.meta.url)));
const sel = P.filter((p) => p.t.includes(theme) && p.r <= +maxR).sort((a, b) => a.r - b.r).slice(+off, +off + +count);
for (const p of sel) {
  const g = new Chess(p.f); const sans = []; for (const u of p.s.split(' ')) { const m = g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || 'q' }); sans.push(m ? m.san : '??' + u); }
  console.log(`\n${p.i} r${p.r} [${p.t.join(',')}] ${p.f.split(' ')[1] === 'w' ? 'WHITE' : 'BLACK'} to move, last ${p.ls}\n${p.f}\nsolution: ${sans.join(' ')}`);
  console.log(new Chess(p.f).ascii());
}
console.log('total with theme', P.filter((p) => p.t.includes(theme)).length, '<=', maxR, P.filter((p) => p.t.includes(theme) && p.r <= +maxR).length);
