/* ---------- US options, the numbers: how likely is a share to stay above a floor, or below a ceiling, until a date? The frozen forecast of round 136, worked out here from the daily prices.
   What stands still comes from the document lab/usopt: the formula, the tail table, the days of results. Checked against research/r136 by src/test_usopt.py.
   Since round 144 the forecast also listens to the option prices of the evening (document lab/usiv): where they are at most five sessions old, the expected swing is half the formula's and half the one buyers pay for,
   less what they usually pay too much. Without them, or later, the formula of round 136 stands alone. ---------- */
const UO = { doc: null, iv: null, t0: 0, F: null, err: "" }, UOAGE = 5;
const UOH = [5, 10, 21, 42], UOW = [5, 10, 21, 63, 250], UOLV = [.012, .022, .04, .07].map(Math.log), UOGK = 2 * Math.LN2 - 1, UOCAP = .35 * .35;
const loadUO = () => !G.db || UO.doc ? Promise.resolve(UO.doc) : once("usopt", () => Promise.all([readDoc("lab/usopt"), readDoc("lab/usiv").catch(() => null)]).then(([d, v]) => { if (!d) { UO.err = "The forecast has not been written yet."; return null; } uoSet(d, v); return d; }));
const uoTable = T => Object.fromEntries(UOH.map(h => [h, T[h].map(r => { const o = new Float64Array(601).fill(1), a = r[0]; o.fill(0, 0, Math.max(0, a)); for (let i = 1; i < r.length; i++) if (a + i - 1 >= 0) o[a + i - 1] = Math.min(1, r[i] / 1e5); return o; })]));
function uoSet(d, v) { UO.doc = d; UO.F = null; UO.T = uoTable(d.T); UO.iv = v && v.T && v.sh && v.level ? { ...v, tab: uoTable(v.T) } : null; }

/* the sessions of New York before and after the last close: x.d[i] is the date of session i, also for days to come */
function uoCal(m) { const d = m.d.map(ymd); for (let i = 0; i < 330; i++) d.push(nyAdd(d[d.length - 1], 1)); return d; }
const uoFrom = (D, s) => { let a = 0, b = D.length; while (a < b) { const c = (a + b) >> 1; if (D[c] < s) a = c + 1; else b = c; } return a; };                      /* the first session on or after a date */
const plusDays = (s, n) => iso(new Date(utc(s).getTime() + n * 864e5));

/* what is known about every share on every evening: running totals, so that any evening costs nothing */
function uoFacts() {
  const D = G.U, m = G.M.us, doc = UO.doc; if (!D || !m || !doc) return null; if (UO.F && UO.F.of === m && UO.F.rows === D.scan) return UO.F; if (!allIn("us")) return null;
  const T = m.d.length, cal = uoCal(m), L = [], by = {}, run = () => new Float64Array(T + 1), t0 = Math.max(0, uoFrom(cal, plusDays(doc.asof, 1)) - 1), add = new Float64Array(T), cnt = new Float64Array(T);
  for (const r of D.scan) {
    const s = stockNow(r.sym, "us"); if (!s || !s.c || s.c.length !== T) continue; const info = doc.sh[r.sym] || {}, q = { sym: r.sym, r, s, lc: new Float64Array(T).fill(NaN), rc: new Float64Array(T).fill(NaN), has: new Uint8Array(T), V: run(), N: run(), Q: run(), M: run(), O: run(), R1: run(), R2: run(), RA: run(), C: run(), sd: new Float64Array(T).fill(NaN), rep: [] };
    const R = info.r || []; for (let i = 0; i < R.length; i += 3) q.rep.push({ k: t0 + R[i], d: ymd(R[i + 1]), w: R[i + 2] }); q.money = info.m != null ? info.m : Math.log(Math.max(1, (r.dv || 0) * 1e6)) - doc.mid;
    const loud = new Uint8Array(T + 1);      /* odd below: the data step writes the close into an opening price more than 25% away from it; such a day is measured by its whole range */
     q.rep.forEach(x => { if (x.k >= 0 && x.k < T) { loud[x.k] = 1; loud[x.k + 1] = 1; } }); const ln = v => ok(v) && v > 0 ? Math.log(v) : NaN; let last = NaN, gap = 0;
    for (let t = 0; t < T; t++) {
      const c = ln(s.c[t]), pc = t ? q.lc[t - 1] : NaN; if (c === c) { last = c; gap = 0; q.has[t] = 1; } else if (++gap > 10) last = NaN; q.lc[t] = last;
      const hi = ln(s.h[t]), lo = ln(s.l[t]), odd = s.o[t] === s.c[t] && hi - lo > .223, o = odd ? NaN : ln(s.o[t]), g = o - pc, x = c - pc, y = odd ? (Math.max(hi, pc) - Math.min(lo, pc)) ** 2 / (4 * Math.LN2) : g * g + Math.max(.5 * (hi - lo) ** 2 - UOGK * (c - o) ** 2, 0), v = y === y ? y : x * x, good = v === v ? 1 : 0, w = good ? Math.min(v, UOCAP) : 0, k = x === x ? clamp(x, -.25, .25) : NaN; q.rc[t] = k;
      q.V[t + 1] = q.V[t] + w; q.N[t + 1] = q.N[t] + good; q.Q[t + 1] = q.Q[t] + (loud[t] ? 0 : w); q.M[t + 1] = q.M[t] + (loud[t] ? 0 : good); q.O[t + 1] = q.O[t] + (good && g === g ? Math.min(g * g, UOCAP) : 0);
      const e = k === k ? k : 0; q.R1[t + 1] = q.R1[t] + e; q.R2[t + 1] = q.R2[t] + e * e; q.RA[t + 1] = q.RA[t] + Math.abs(e); q.C[t + 1] = q.C[t] + (k === k ? 1 : 0);
      const n = uoBack(q.C, t, 60); if (n >= 40) q.sd[t] = Math.sqrt(Math.max(0, uoBack(q.R2, t, 60) - uoBack(q.R1, t, 60) ** 2 / n) / (n - 1)); if (k === k && q.sd[t] > 0) { add[t] += k; cnt[t]++; }
    }
    L.push(q); by[r.sym] = q;
  }
  return UO.F = { of: m, rows: D.scan, T, cal, L, by, t0, av: add.map((v, t) => v / Math.max(1, cnt[t])), ev: {} };
}
const uoBack = (C, t, k) => C[t + 1] - C[Math.max(0, t + 1 - k)];
const uoMid = v => { const a = v.filter(x => x === x).sort((x, y) => x - y), n = a.length; return n ? n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2 : NaN; };
const uoQuiet = (q, t, k) => { const n = uoBack(q.M, t, k); return n >= Math.max(2, .6 * k) ? Math.log(Math.max(Math.sqrt(uoBack(q.Q, t, k) / n), 1e-4)) : NaN; };
const uoStd = (a, t, k) => { const v = a.slice(Math.max(0, t + 1 - k), t + 1), n = v.length; if (n < Math.floor(.8 * k)) return NaN; const m = v.reduce((x, y) => x + y, 0) / n; return Math.sqrt(v.reduce((x, y) => x + (y - m) ** 2, 0) / (n - 1)); };

/* the next report: expected one year (52 weeks) after last year's of the same quarter. u = sessions until then */
function uoDue(F, q, i) { const d = q.rep[i].d, a = plusDays(d, 40), b = plusDays(d, 150); let best = null; for (let j = 0; j <= i; j++) { const e = plusDays(q.rep[j].d, 364); if (e > a && e <= b && (!best || e < best)) best = e; } return best || plusDays(d, 91); }
function uoReport(F, q, t) {
  const R = q.rep; let i = -1, n = 0, e = 0; for (let j = 0; j < R.length; j++) { if (R[j].k <= t) i = j; if (R[j].w != null && R[j].k + 1 <= t && R[j].k + 1 > t - 400) { n++; e += R[j].w; } }
  const r = { n4: n, e4: e, known: false }; if (i < 0 || n < 2 || Math.min(t, F.t0) - R[i].k > 110) return r;
  const day1 = uoDue(F, q, i), k1 = uoFrom(F.cal, day1); r.known = true; r.last = R[i].d; r.u = k1 - t; r.day = F.cal[k1];
  if (t > F.t0) { const nx = q.rep.concat([{ d: r.day }]), k2 = uoFrom(F.cal, uoDue(F, { rep: nx }, nx.length - 1)); r.s = t - F.t0; r.u0 = k1 - F.t0; r.u2 = k2 - F.t0; r.day2 = F.cal[k2]; }      /* evenings after the list of reports was made: it may have come without the page knowing */
  return r;
}
const uoG = x => x < -40 ? 0 : UO.doc.G[Math.min(x, 40) + 40];
/* the chance that a report falls inside the next h sessions */
function uoInside(r, h) {
  if (!r.known) return 0; if (r.s == null) { const a = uoG(-r.u); return clamp((uoG(h - r.u) - a) / Math.max(1 - a, .02), 0, 1); }
  const a = uoG(-r.u0), b = uoG(r.s - r.u0), left = Math.max(1 - a, .02), c = uoG(r.s - r.u2); return clamp((uoG(h + r.s - r.u0) - b) / left + clamp((b - a) / left, 0, 1) * clamp((uoG(h + r.s - r.u2) - c) / Math.max(1 - c, .02), 0, 1), 0, 1);
}

/* the option prices that count on evening t for one share: the swing they expect until seven dates, and by how much they usually expect too much. null = none, or too old */
const uoQuoteAge = (F, t) => { const v = UO.iv; if (!v) return null; if (F.q0 == null) F.q0 = uoFrom(F.cal, v.asof); return F.cal[F.q0] === v.asof ? t - F.q0 : null; };
function uoQuote(F, sym, t) { const v = UO.iv, age = uoQuoteAge(F, t), s = v && v.sh[sym]; if (!s || !s.o || age == null || age < 0 || age > UOAGE) return null; const d = F.cal[t], L = v.level[d.slice(0, 4) + "Q" + Math.ceil(+d.slice(5, 7) / 3)]; return L ? { o: s.o, L, age, g: s.g } : null; }
/* everything about one evening: a line of facts for each share. plain = the sealed formula alone, without option prices (its record on the page, and the price of a promise) */
function uoEve(t, plain) {
  const F = uoFacts(); if (!F) return null; const key = plain ? "a" + t : t; if (F.ev[key]) return F.ev[key]; const E = { t, rows: [], by: {} }, own = F.L.map(q => UOW.map(k => uoQuiet(q, t, k))), count = F.L.map(q => q.has[t] && q.sd[t] > 0), mid = UOW.map((k, i) => uoMid(own.filter((o, j) => count[j]).map(o => o[i])) - UO.doc.off[i]), i21 = Math.log(Math.max(uoStd(F.av, t, 21), 1e-4)), i63 = Math.log(Math.max(uoStd(F.av, t, 63), 1e-4)), nz = (v, d) => v === v ? v : d;
  F.L.forEach((q, j) => {
    const o = own[j], base = o[3] === o[3] ? o[3] : o[4]; if (!q.has[t] || base !== base) return; const z = k => t < k || uoBack(q.C, t, k) < Math.max(1, Math.floor(.8 * k)) ? NaN : uoBack(q.R1, t, k) / (q.sd[t - k] * Math.sqrt(k)), S = (z(10) + z(20) + z(60)) / 3;
    let top = -1e9, n = 0; for (let i = Math.max(0, t - 249); i <= t; i++) if (q.lc[i] === q.lc[i]) { n++; if (q.lc[i] > top) top = q.lc[i]; } const c = Math.max(1, uoBack(q.C, t, 250)), rep = uoReport(F, q, t);
    const jump = Math.log(Math.max(Math.sqrt(uoBack(q.R2, t, 250) / c), 1e-5) / Math.max(1.2533 * uoBack(q.RA, t, 250) / c, 1e-5)), night = uoBack(q.O, t, 63) / Math.max(uoBack(q.V, t, 63), 1e-9);
    const p = { iv: plain ? null : uoQuote(F, q.sym, t), q, sym: q.sym, r: q.r, t, c: Math.exp(q.lc[t]), rep, year: Math.exp(nz(o[4], base)), own: o, x: o.map(v => nz(v, base)).concat(mid.map(v => nz(v, -4)), [0, rep.known ? 0 : 1, nz(S, 0), Math.abs(nz(S, 0)), n >= 200 ? q.lc[t] - top : 0, Math.max(q.lc[t], Math.log(.1)), q.money, jump, night, nz(i21, -4.6), nz(i63, -4.6), nz(z(3), 0), 1]) }; p.w = (rep.e4 + 3 * UO.doc.m) / (rep.n4 + 3);
    E.rows.push(p); E.by[p.sym] = p;
  });
  return F.ev[key] = E;
}
const uoNear = h => { if (UOH.includes(h)) return [h, h, 0]; h = clamp(h, UOH[0], UOH[3]); const a = Math.max(...UOH.filter(k => k <= h)), b = Math.min(...UOH.filter(k => k >= h)); return [a, b, b > a ? (Math.log(h) - Math.log(a)) / (Math.log(b) - Math.log(a)) : 0]; };
/* half and half: a = the formula's swing (ln), v = the option prices of the evening */
function uoJoin(v, h, a) { const L = UO.iv.times, n = L.length, x = clamp(h, L[0], L[n - 1]); let i = 0; while (i < n - 2 && x > L[i + 1]) i++; const w = Math.log(x / L[i]) / Math.log(L[i + 1] / L[i]), at = T => (1 - w) * T[i] + w * T[i + 1], o = at(v.o) / 1000; return [a + UO.iv.share * (o - a) + at(v.L), o]; }
/* the expected swing of one day until the date, and the chance of a report until then. A = the formula alone, o = the option prices alone */
function uoSwing(p, h) {
  const k = p.k || (p.k = {}); if (k[h]) return k[h]; const [a, b, w] = uoNear(h), P = uoInside(p.rep, h), x = p.x; x[10] = .5 * Math.log1p(P * Math.max(p.w - 2, 0) / h); const dot = g => UO.doc.b[g].reduce((s, v, i) => s + v * x[i], 0);
  const A = w ? (1 - w) * dot(a) + w * dot(b) : dot(a), [s, o] = p.iv ? uoJoin(p.iv, h, A) : [A, null], y = clamp(s, UOLV[0], UOLV[3]); let i = 0; while (i < 2 && y >= UOLV[i + 1]) i++; const f = (y - UOLV[i]) / (UOLV[i + 1] - UOLV[i]); return k[h] = { h, s, A, o, T: p.iv ? UO.iv.tab : UO.T, day: Math.exp(s), vol: Math.exp(s) * Math.sqrt(h), P, a, b, w, i, f };
}
/* the chance that the price ends below today's price times e^y */
function uoBelow(v, y) {
  const x = clamp((y / v.vol + 15) / .05, 0, 600 - 1e-9), n = Math.floor(x), g = x - n, one = T => { let o = 0; for (let r = 0; r < 2; r++) { const q = r ? v.P : 1 - v.P; if (q) for (let j = 0; j < 2; j++) { const l = j ? v.f : 1 - v.f, R = T[4 * r + v.i + j]; o += q * l * (R[n] * (1 - g) + R[n + 1] * g); } } return o; }, A = one(v.T[v.a]); return v.w ? (1 - v.w) * A + v.w * one(v.T[v.b]) : A;
}
/* the promise: the chance (0 to 1) that the floor x below today's price holds (side d), the ceiling x above it (u), or both (b) */
const uoHold = (p, h, x, side) => { const v = uoSwing(p, h), c = q => clamp(q, .0005, .9995); return side === "b" ? Math.max(0, c(1 - uoBelow(v, Math.log(1 - x))) + c(uoBelow(v, Math.log(1 + x))) - 1) : c(side === "d" ? 1 - uoBelow(v, Math.log(1 - x)) : uoBelow(v, Math.log(1 + x))); };
/* what the page may say for a promise: the lowest figure that came true for such promises, of 100 */
const uoLow = (q, side) => { const P = UO.doc.shown[side], v = 100 * q; let i = 1; while (i < P.length - 1 && v > P[i][0]) i++; const [a, b] = [P[i - 1], P[i]]; return b[0] > a[0] ? a[1] + (v - a[0]) / (b[0] - a[0]) * (b[1] - a[1]) : b[1]; };
const uoSay = (p, h, x, side) => side === "b" ? Math.max(0, uoLow(uoHold(p, h, x, "d"), "d") + uoLow(uoHold(p, h, x, "u"), "u") - 100) : uoLow(uoHold(p, h, x, side), side);
/* the distance (share of today's price) at which the page would say 'lvl of 100' */
function uoDist(p, h, lvl, side) { let a = .001, b = side === "u" ? 4 : .97; if (uoSay(p, h, b, side) < lvl) return null; for (let i = 0; i < 40; i++) { const c = (a + b) / 2; if (uoSay(p, h, c, side) >= lvl) b = c; else a = c; } return b; }
/* what the promise cost on average in the past: the mean of how far the price ended beyond the level, as a share of today's price */
function uoFair(p, h, x, side) {
  const v = uoSwing(p, h), z0 = Math.log(side === "d" ? 1 - x : 1 + x) / v.vol, E = side === "d" ? -15 : 15; let o = 0, pv = 0, pz = 0;
  for (let k = 0; k <= 240; k++) { const z = z0 + (E - z0) * (k / 240) ** 2, F = uoBelow(v, z * v.vol), g = (side === "d" ? F : 1 - F) * Math.exp(z * v.vol); if (k) o += Math.abs(z - pz) * v.vol * (g + pv) / 2; pv = g; pz = z; } return o;
}

/* ---------- the dates on which US options end: Fridays, or the Thursday before when New York is closed. h = sessions from the last close to that day ---------- */
function uoDates(from) {
  const O = []; let d = from, h = 0, last = null; for (let i = 0; i < 75; i++) { const e = plusDays(d, 1), w = utc(e).getUTCDay(); d = e; if (w > 0 && w < 6 && !NYSHUT[e]) { h++; last = e; } if (w === 5 && last && h >= 5 && h <= 42 && (!O.length || O[O.length - 1].d !== last)) { const n = +e.slice(8); O.push({ d: last, h, month: n >= 15 && n <= 21, weeks: Math.round(daysBetween(from, last) / 7) }); } }
  return O;
}
