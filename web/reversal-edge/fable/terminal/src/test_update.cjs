// the page's own rule for "a run did not come", with the real source text; every time is Riyadh time
// usage: node test_update.cjs
const fs = require('fs'), path = require('path'), R = f => fs.readFileSync(path.join(__dirname, 'js', f), 'utf8'), src = R('85-update.js'), core = R('10-core.js');
const pick = (s, n) => { const m = s.match(new RegExp('^const ' + n + ' = .*$', 'm')); if (!m) throw 'no ' + n; return m[0]; };
const code = [pick(core, 'MON'), pick(core, 'utc'), pick(core, 'iso'), pick(core, 'day'), pick(core, 'daysBetween'), 'const G = { st: {} };', pick(src, 'UPD'), pick(src, 'riy'), pick(src, 'clock'), src.slice(src.indexOf('function missed'), src.indexOf('const updLate'))].join('\n');
const f = new Function('at', 'now', 'k', code + '\nG.st[k] = at ? { at } : null; const t = missed(k, Date.parse(now)); return t ? day(iso(riy(t))) + " " + clock(t) : null;'); let bad = 0, n = 0;
const T = (k, at, now, want, why) => { n++; const g = f(at && at + ':00+03:00', now + ':00+03:00', k); if (g !== want) { bad++; console.log('WRONG', why, '| got', g, '| want', want); } };
T('refresh', '2026-12-24T17:09', '2026-12-24T22:00', null, 'same evening');
T('refresh', '2026-12-24T17:09', '2026-12-25T16:50', null, 'next day before the run');
T('refresh', '2026-12-24T17:09', '2026-12-25T18:50', null, 'next day while it may still run');
T('refresh', '2026-12-24T17:09', '2026-12-25T18:56', 'Fri 25 Dec 16:55', 'next day, two hours after');
T('refresh', '2026-12-24T17:09', '2026-12-28T09:00', 'Sun 27 Dec 16:55', 'days later: the newest one that is due');
T('refresh', '2026-12-25T17:49', '2026-12-25T19:30', null, 'a slow run after a machine reset');
T('rebound', '2026-12-24T22:02', '2026-12-25T07:00', null, 'before the morning run');
T('rebound', '2026-12-24T22:02', '2026-12-25T08:25', 'Fri 25 Dec 07:20', 'the morning run did not come');
T('rebound', '2026-12-26T07:25', '2026-12-27T12:00', null, 'Sunday has no run');
T('rebound', '2026-12-26T07:25', '2026-12-28T08:25', 'Mon 28 Dec 07:20', 'Monday has one: the positions');
T('rebound', '2026-12-28T07:21', '2026-12-29T08:19', null, 'Tuesday, still in time');
T('rebound', '2026-12-28T07:21', '2026-12-29T08:21', 'Tue 29 Dec 07:20', 'Tuesday, late');
T('rebound', null, '2026-12-29T08:21', null, 'nothing written yet: no false alarm');
console.log(bad ? bad + ' wrong' : n + ' clock checks right'); process.exit(bad ? 1 : 0);
