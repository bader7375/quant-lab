// the average price paid, its band and the holders (js/51-vwap.js) run outside the browser on the terminal's own documents; called by test_vwap.py
// node test_vwap.cjs <store> <day for "My day", yyyymmdd>
const fs = require('fs'), path = require('path'), store = process.argv[2], day = +process.argv[3], J = f => JSON.parse(fs.readFileSync(path.join(store, f), 'utf8')), S_ = fs.readFileSync(path.join(__dirname, 'js/51-vwap.js'), 'utf8');
const cut = (a, b) => { const i = S_.indexOf(a), j = S_.indexOf(b, i); if (i < 0 || j < 0) throw 'cut ' + a; return S_.slice(i, j); };
const m = J('chart/market.json'), v = J('lab/vol.json'), ix = {}; v.d.forEach((d, k) => { ix[d] = k; });
const G = { M: { sa: Object.assign({}, m, { ix: Object.fromEntries(m.d.map((d, i) => [d, i])) }) }, vol: Object.assign({}, v, { ix }) }, CT = { mk: 'sa', on: new Set(['vw', 'vh']) }, VW = { from: 'q', how: 's', at: day };
const A = new Function('G', 'CT', 'VW', 'const ok = v => v != null && isFinite(v), clamp = (x, a, b) => Math.max(a, Math.min(b, x)), VWL = ["vw", "vh", "vo", "vz"], VWN = ' + S_.match(/VWN = (\{[^}]*\})/)[1] + ';\n' + cut('const vwOn = ', 'Object.assign(MEAN') + cut('function vwBase', '/* ---- on the canvas ---- */') + 'return { vwBase, vwLine, vwNow, vwHold };')(G, CT, VW);
const O = {};
for (const f of fs.readdirSync(path.join(store, 'chart')).filter(f => /^c\d+\.json$/.test(f))) { const D = J('chart/' + f).stocks; for (const s in D) { if (!v.stocks[s]) continue; const S = Object.assign({}, D[s]); CT.S = S; CT.sym = s; const B = A.vwBase(S), n = S.c.length, o = O[s] = { q: B.q, A: B.A, last: B.last, big: B.big, w: B.w, L: {} };
  for (const k of ['m', 'q', 'y', 'c', 'l', 'b', 'd']) { VW.from = k; for (const how of ['s', 'a']) { VW.how = how; const V = A.vwNow(); if (how === 's') o.L[k] = { a: V.a, m: V.m, s: V.w, p: V.p, u2: V.u2[B.last], z: V.z[B.last] }; else o.L[k].za = V.z[B.last]; } }
  o.H = [n - 1, n - 60, 200].map(T => { const H = A.vwHold(S, B, T); return { T, win: H.win, avg: H.avg, older: H.older, c: H.c, sum: H.bins.reduce((x, y) => x + y, 0) }; }); } }
process.stdout.write(JSON.stringify(O));
