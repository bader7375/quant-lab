// the class "Saudi short" run outside the browser on the terminal's own documents; called by test_short.py
// node test_short.cjs <store>
const fs = require('fs'), path = require('path'), R = f => fs.readFileSync(path.join(__dirname, 'js', f), 'utf8'), pick = (s, n) => { const m = s.match(new RegExp('^(const|function) ' + n + '\\b.*$', 'm')); if (!m) throw 'no ' + n; return m[0]; };
const store = process.argv[2], J = f => JSON.parse(fs.readFileSync(path.join(store, f), 'utf8')), core = R('10-core.js'), view = R('496-ssview.js'), cut = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw 'cut ' + a; return s.slice(i, j); };
const doc = k => { const d = J('fable/s_short_' + k + '.json'); return { asof: d.asof, now: d.now || {}, rows: F(d.sig, 15) }; }, F = new Function(pick(core, 'flatRows') + '\nreturn flatRows;')();
const m = J('chart/market.json'), m2 = Object.assign({}, m, { ix: Object.fromEntries(m.d.map((d, i) => [d, i])) }), G = { D: J('fable/latest.json'), M: { sa: m2 }, SDOC: {}, SI: { short: J('fable/s_short_index.json') } };
const code = ['const ok = v => v != null && isFinite(v), GATE = -1.18, clamp = (x, a, b) => Math.max(a, Math.min(b, x));', pick(core, 'utc'), pick(core, 'iso'), pick(core, 'ymd'), core.match(/^const CLOSED = .*$/m)[0], pick(core, 'addSessions'), pick(core, 'book'), view.match(/^const SDR = .*$/m)[0], 'const SD = { per: "all", cost: .4, pos: "" };',
  cut(view, 'const sdBook = ', 'const sdName = '), pick(view, 'sdPast'), 'const nextSame = 0;'].join('\n');
const A = new Function('G', code + '\nreturn { sdYear, sdNext, sdSell, sdHeld, sdPast, sdWakes, addSessions, SD, SDR };')(G), O = {};
O.own = A.sdYear().days.map(e => [e.d, e.woke ? 1 : 0]); O.storm = A.sdYear().storm; O.under = A.sdYear().under; O.wakes = [-.02, 0, .01, .0149, .015, .03].map(v => A.sdWakes(v) ? 1 : 0);
G.SDOC.shortrelief10 = doc('relief10'); G.SDOC.shortrelief10_old = doc('relief10_old'); O.book = A.sdYear().days.map(e => [e.d, e.woke ? 1 : 0]); O.next = A.sdNext().map(r => r.sym); O.held = A.sdHeld().map(p => [p.sym, p.bought, A.sdSell(p)]);
O.past = {}; for (const p of ['all', '2004-12', '2013-19', '2020-26', '2023-26']) { A.SD.per = p; const V = A.sdPast(); O.past[p] = { n: V.length, mean: V.reduce((a, r) => a + r[10], 0) / V.length, won: V.filter(r => r[10] > 0).length, evenings: new Set(V.map(r => r[0])).size }; }
const N = R('495-ssnumbers.js'); O.SN = new Function(N + '\nreturn SN;')();
process.stdout.write(JSON.stringify(O));
