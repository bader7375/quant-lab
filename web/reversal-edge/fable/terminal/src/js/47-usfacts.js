/* ---------- the US favourites, worked out here from the daily prices. The rule is the frozen one of rounds 107 to 111; part C of round 135 allowed it on this list.
   Calm weather: among the strongest fifth of six months, and a fall of 1.5 usual wobbles in 3 sessions. Clouds and storms: a stretch of -2.22 or lower.
   Bought at the next open, sold at the open after a 3-session move above +1, or after 20 sessions. Checked against research/r135 (src/test_usmap.py). ---------- */
const UR = { dip: -1.5, lead: .8, deep: LINE_A, out: 1, hold: 20, fresh: 250, jump: Math.log(1.6), near: 2, seal: 20261225 };      /* near: 'close to one' = at most two of its own normal days away; only a word on the page, not part of the rule */
const mid2 = Math.sqrt(3);

/* New York: closed days, and the opening bell in Riyadh (summer time there runs from the second Sunday of March to the first Sunday of November) */
const NYSHUT = {}; "2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24 2028-01-17 2028-02-21 2028-04-14 2028-05-29 2028-06-19 2028-07-04 2028-09-04 2028-11-23 2028-12-25".split(" ").forEach(d => { NYSHUT[d] = 1; });
function nyAdd(from, n) { let d = utc(from), k = 0; while (k < n) { d = new Date(d.getTime() + 864e5); const w = d.getUTCDay(); if (w > 0 && w < 6 && !NYSHUT[iso(d)]) k++; } return iso(d); }
const nySummer = s => { const y = +s.slice(0, 4), sun = (m, n) => { const w = new Date(Date.UTC(y, m, 1)).getUTCDay(); return iso(new Date(Date.UTC(y, m, 1 + (7 - w) % 7 + 7 * (n - 1)))); }; return s >= sun(2, 2) && s < sun(10, 1); };
const nyOpen = s => utc(s).getTime() + (nySummer(s) ? 13.5 : 14.5) * 36e5, nyHour = s => nySummer(s) ? "16:30" : "17:30";

function usFacts() {
  const D = G.U, m = G.M.us; if (!D || !m) return null; if (G.UF && G.UF.of === m && G.UF.rows === D.scan) return G.UF; if (!allIn("us")) return null;
  const T = m.d.length, nan = () => new Float64Array(T).fill(NaN), L = [], by = {}, calm = new Uint8Array(T), known = new Uint8Array(T), up = [];
  for (let t = 0; t < T; t++) { known[t] = ok(m.ms[t]) ? 1 : 0; calm[t] = known[t] && m.ms[t] > CALM ? 1 : 0; }
  for (const r of D.scan) {
    const s = stockNow(r.sym, "us"); if (!s || !s.c || s.c.length !== T) continue;
    const q = { sym: r.sym, r, c: s.c, z: s.z, cf: nan(), mv: nan(), sd: nan(), z3: nan(), up: nan(), op: nan(), pl: nan(), can: new Uint8Array(T), nth: new Uint16Array(T), start: -1 }; let last = NaN, gap = 0, wild = -1e9;
    for (let t = 0; t < T; t++) {
      if (ok(s.c[t])) { last = s.c[t]; gap = 0; if (q.start < 0) q.start = t; } else if (++gap > 10) last = NaN;
      q.cf[t] = last; const x = t ? Math.log(last / q.cf[t - 1]) : NaN; if (x === x) { q.mv[t] = clamp(x, -.25, .25); if (Math.abs(x) > UR.jump) wild = t; }
      q.op[t] = ok(s.o[t]) && s.o[t] > 0 ? s.o[t] : last; if (t >= 120) q.up[t] = last / q.cf[t - 120] - 1;
      let n = 0, a = 0, b = 0; for (let i = Math.max(0, t - 59); i <= t; i++) { const v = q.mv[i]; if (v === v) { n++; a += v; b += v * v; } } if (n >= 40) q.sd[t] = Math.sqrt(Math.max(0, (b - a * a / n) / (n - 1)));
      if (t >= 3) { let k = 0, y = 0; for (let i = t - 2; i <= t; i++) if (q.mv[i] === q.mv[i]) { k++; y += q.mv[i]; } if (k >= 2) q.z3[t] = y / (q.sd[t - 3] * mid2); }
      q.can[t] = ok(s.c[t]) ? t - wild < UR.fresh ? 2 : q.start > 0 && t - q.start + 1 < UR.fresh ? 3 : 1 : 0;      /* 1 may be a favourite, 2 one wild day in the last year, 3 less than a year of prices */
    }
    L.push(q); by[r.sym] = q;
  }
  /* the strength place of every evening: among the shares that may be favourites; the others get the place they would have */
  for (let t = 120; t < T; t++) { const v = []; for (const q of L) if (q.can[t] === 1 && q.up[t] === q.up[t]) v.push(q.up[t]); v.sort((a, b) => a - b); up[t] = v; for (const q of L) if (q.up[t] === q.up[t]) q.pl[t] = placeIn(v, q.up[t], q.can[t] === 1); }
  for (const q of L) for (let t = 0; t < T; t++) q.nth[t] = usIn(q, t, known[t], calm[t]) ? (t ? q.nth[t - 1] : 0) + 1 : 0;
  /* the average share: every share that may be bought, equally, from open to open */
  const A = new Float64Array(T); A[0] = 1; for (let t = 0; t + 1 < T; t++) { let n = 0, a = 0; for (const q of L) { const g = q.op[t + 1] / q.op[t] - 1; if (q.can[t] === 1 && Math.abs(g) < 2) { n++; a += g; } } A[t + 1] = A[t] * (1 + (n ? a / n : 0)); }
  /* the shares' six-month change tomorrow if nothing moves: the price needed tomorrow is measured against it */
  const F = G.UF = { of: m, rows: D.scan, T, d: m.d, asof: ymd(m.d[T - 1]), calm, known, L, by, A, flat: usFlat(L, T), ev: [] };
  for (const q of L) { let free = 0; for (let t = 120; t < T; t++) if (q.nth[t] && t >= free) { const e = usTrade(F, q, t); F.ev.push(e); if (e.b == null || e.b >= T) break; free = e.b; } }
  F.ev.sort((a, b) => a.t - b.t || usFirst(!F.calm[a.t], a, b)); usKeep(F); return F;
}
const usFlat = (L, T) => { const flat = []; for (const q of L) if (q.can[T - 1] === 1) { const v = q.cf[T - 1] / q.cf[T - 120] - 1; if (v === v) flat.push([q.sym, v]); } return flat; };
const placeIn = (v, x, own) => { let lo = 0, eq = 0; for (const u of v) { if (u < x) lo++; else if (u === x) eq++; } return own ? (lo + (eq + 1) / 2) / v.length : v.length ? lo / v.length : NaN; };
const usIn = (q, t, known, calm) => !!known && q.can[t] === 1 && (calm ? q.pl[t] >= UR.lead && q.z3[t] <= UR.dip : q.z[t] != null && q.z[t] <= UR.deep);
/* the order of the rule: the strongest first in calm weather, the deepest fall first in bad weather */
const usFirst = (bad, a, b) => bad ? a.z - b.z || b.pl - a.pl : b.pl - a.pl || a.z3 - b.z3;
/* one purchase by the rule: seen on evening t, bought at the next open. b = the session whose open sells it (T = tomorrow's), null = still running */
function usTrade(F, q, t) {
  const a = t + 1, e = { t, sym: q.sym, a, b: null, z: q.z[t], z3: q.z3[t], pl: q.pl[t], net: null, avg: null, bad: !F.calm[t] }; if (a >= F.T) return Object.assign(e, { st: "new" });
  for (let i = a; i < F.T; i++) if (q.z3[i] > UR.out || i - a + 1 >= UR.hold) { e.b = i + 1; break; }
  const x = e.b != null && e.b < F.T ? q.op[e.b] : q.cf[F.T - 1]; e.st = e.b == null ? "open" : e.b < F.T ? "done" : "due"; const y = x / q.op[a] * .998 / 1.002 - 1; e.net = ok(y) ? y : null; e.avg = F.A[e.st === "done" ? e.b : F.T - 1] / F.A[a] - 1; return e;
}
/* the close of the next session that would make a share a favourite: [price, move in its own normal days], null = no close can (or none within lim normal days) */
function usNeed(F, q, bad, lim = 1e9) {
  const T = F.T, c = q.cf[T - 1], n0 = i => q.mv[i] === q.mv[i] ? q.mv[i] : 0; if (q.can[T - 1] !== 1 || !ok(c)) return null; let x;
  if (bad) { let a = 0, b = 0; for (const k of [10, 20, 60]) { let s = 0; for (let i = T - k + 1; i < T; i++) s += n0(i); const w = q.sd[T - k] * Math.sqrt(k); a += s / w / 3; b += 1 / w / 3; } x = (UR.deep - a) / b; } else x = UR.dip * q.sd[T - 3] * mid2 - n0(T - 1) - n0(T - 2);
  if (!ok(x) || x < -.25 || x / q.sd[T - 1] < -lim) return null; x = Math.min(x, .25); const p = c * Math.exp(x);
  if (!bad) { const v = F.flat.filter(f => f[0] !== q.sym).map(f => f[1]).concat(p / q.cf[T - 120] - 1); if (!(placeIn(v, p / q.cf[T - 120] - 1, true) >= UR.lead)) return null; }
  return [p, x / q.sd[T - 1]];
}
/* the last year: of the shares that stood close to the marked area in the evening, how many stood in it one evening later. [[cases, became one] in calm weather, the same in bad weather] */
function usReach() {
  const F = usFacts(); if (!F) return null; if (F.reach) return F.reach; const R = [[0, 0], [0, 0]];
  for (let t = 125; t + 1 < F.T; t++) { const bad = !F.calm[t], P = Object.assign({}, F, { T: t + 1, flat: bad ? [] : usFlat(F.L, t + 1) }); for (const q of F.L) if (q.can[t] === 1 && !q.nth[t] && usNeed(P, q, bad, UR.near)) { R[+bad][0]++; if (q.nth[t + 1]) R[+bad][1]++; } }
  return F.reach = R;
}
/* the close of the next session after which the rule sells, null = no close can */
const usSellAt = (F, q) => { const T = F.T, x = UR.out * q.sd[T - 3] * mid2 - (q.mv[T - 1] || 0) - (q.mv[T - 2] || 0); return ok(x) && x < .25 ? q.cf[T - 1] * Math.exp(x) : null; };

const usMove = (q, t, k) => q.cf[t] / q.cf[t - k] - 1;
/* tonight in short, kept on this device so that the map stands there at once when the page is opened again the same day */
const usShort = F => { const T = F.T - 1, o = {}, n = (v, k) => v === v && v != null ? +v.toFixed(k) : null; F.L.forEach(q => { const a = usNeed(F, q, false), b = usNeed(F, q, true); o[q.sym] = [n(q.z3[T], 3), n(q.pl[T], 4), q.can[T], q.nth[T], n(q.sd[T], 4), n(q.cf[T], 4), q.z[T], a && [n(a[0], 4), n(a[1], 2)], b && [n(b[0], 4), n(b[1], 2)], n(usMove(q, T, 3), 4), n(usMove(q, T, 20), 4)]; }); return { v: 2, asof: F.asof, calm: F.calm[T], rows: o }; };
function usKeep(F) { G.US = usShort(F); store.set("us1", JSON.stringify(G.US)); }
function usNow() { if (G.UF && G.US && G.UF.rows === (G.U || {}).scan) return G.US; if (usFacts()) return G.US; const D = G.U; if (!D) return null; if (!G.US) { try { G.US = JSON.parse(store.get("us1") || "null"); } catch (e) { G.US = null; } } return G.US && G.US.v === 2 && G.US.asof === D.asof ? G.US : null; }

/* every share on the evening the map shows */
const usT = () => { const F = usFacts(); return F ? F.T - 1 - MP.k : null; };
const usBadThen = () => { const N = MP.k ? null : usNow(); return N ? !N.calm : !(msThen() > CALM); }, usBad = () => MP.wx == null ? usBadThen() : MP.wx === 1;
function usRows() {
  const D = G.U, F = MP.k ? usFacts() : null, N = MP.k ? null : usNow(), t = MP.k ? usT() : null, bad = usBad(), key = [MP.k, bad, F, N, D]; if (UM.rows && key.every((v, i) => v === UM.key[i])) return UM.rows; UM.key = key;      /* asked for many times while one picture is drawn */
  return UM.rows = (D.scan || []).map(r => {
    if (MP.k) { const q = F && F.by[r.sym]; return q ? { r, sym: r.sym, z3: q.z3[t], pl: q.pl[t], can: q.can[t], nth: q.nth[t], z: q.z[t] == null ? NaN : q.z[t], c: q.cf[t], sd: q.sd[t], m3: usMove(q, t, 3), m20: usMove(q, t, 20), q } : null; }
    const s = N && N.rows[r.sym]; return s ? { r, sym: r.sym, z3: s[0] == null ? NaN : s[0], pl: s[1] == null ? NaN : s[1], can: s[2], nth: s[3], sd: s[4], c: s[5], z: s[6] == null ? NaN : s[6], needC: s[7], needB: s[8], m3: s[9], m20: s[10] } : { r, sym: r.sym, z3: NaN, pl: NaN, can: 0, nth: 0, c: r.c, z: r.z == null ? NaN : r.z, wait: true };
  }).filter(Boolean).map(p => { p.x = bad ? p.z : p.z3; p.in = p.can === 1 && (bad ? p.z <= UR.deep : p.pl >= UR.lead && p.z3 <= UR.dip); return p; });
}
const usRow = sym => usRows().find(p => p.sym === sym) || null;
/* the favourites of the evening by the weather it really had, in the order of the rule */
const usFavs = () => { const bad = usBadThen(); return usRows().filter(p => p.nth > 0).sort((a, b) => usFirst(bad, a, b)); };
/* the nearest ones that are not favourites yet: the fewest normal days away. usClose = near enough for the words 'close to one' */
const usNext = (bad = usBadThen()) => MP.k ? [] : usRows().map(p => Object.assign(p, { need: bad ? p.needB : p.needC })).filter(p => p.need && !(p.nth > 0)).sort((a, b) => b.need[1] - a.need[1]);
const usClose = bad => usNext(bad).filter(p => p.need[1] >= -UR.near);
const usOpen = () => { const F = usFacts(); return F ? F.ev.filter(e => e.st === "open" || e.st === "due") : []; };
