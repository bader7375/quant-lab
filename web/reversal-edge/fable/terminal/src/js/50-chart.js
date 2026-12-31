/* ---------- the chart: one canvas drawn by hand. Prices, your position with its planned sale, buy prices, trades, and the panes below ----------
   Every number is worked out here from the closes in the chart documents, with the same formulas the daily list and the research use. */
const LAYER = {                                                              /* name, what it is, its colour, its market ("" = both) */
  pos: ["Your position", "From the day you bought to the planned sale. The shaded fan is what past storm buys did from their own buying day: the dark part is the middle half, the light part 9 in 10.", "pet", "sa"],
  buy: ["Buy price of the plan", "For each day, the close at which the plan buys in a storm. A close at or under this line is a signal.", "och", ""],
  trA: ["Strategy A's trades", "What the plan's rule bought and sold on past prices, with each result after costs.", "pet", "sa"],
  trP: ["Trades of the paper book", "What the US paper book bought and sold on past prices, with each result after costs.", "pet", "us"],
  m100: ["100-day average", "The average close of the last 100 sessions. The trend book sells after a close below it.", "plum", ""],
  m200: ["200-day average", "The average close of the last 200 sessions. Above it, a stock has been rising for most of a year.", "pet", ""],
  h120: ["6-month high", "The highest close of the last 120 sessions. The trend book buys when a close reaches it.", "ink2", ""],
  trT: ["Trend book's trades", "What the trend book bought and sold on past prices. It is followed on paper only.", "plum", "sa"],
  div: ["Dividends", "The day a cash dividend left the price.", "up", "sa"],
  bb: ["Bollinger bands", "The 20-session average with a band around it. Most closes fall inside the band.", "mut", ""],
  cone: ["What usually followed", "For a stock that fell too far: where similar past cases stood up to 40 sessions later. The dark part is the middle half, the light part 8 in 10.", "w1", ""],
  vw: ["Average price paid (VWAP)", "What the average buyer paid since a day you choose. A price counts more when many shares changed hands at it. The band around it shows how far prices usually stray, and the dashed line is the plain average without volume.", "plum", "sa"],
  vh: ["Who holds at what price", "Bars at the right edge: how many of today's holders bought at each price, worked out from the volumes. Green is in profit, red is under water.", "up", "sa"],
  vo: ["Money traded", "Riyals that changed hands each day. The busiest day of the last year is purple.", "mut", "sa"],
  vz: ["Distance from the average buyer", "How many bands the price stands above or below the average price paid. Beyond 2 is unusually far.", "plum", "sa"],
  pz: ["Stretch", "How far the price is from its normal. At −2.22 or lower the plan buys, in a storm.", "ink2", ""],
  pm: ["Stock model", "The score from 0 to 100 on each day. The plan needs 50 or more.", "pet", "sa"],
  ps: ["Strength", "The stock's last 60 sessions against the whole market's.", "up", ""],
  pe: ["Rebound and Hold Edge", "For a stretched stock, what a buy made on average in similar past cases; for a stock already bought, what the rest of the trade made. They describe the past.", "pet", ""],
  pb: ["Place in the Bollinger bands", "0 is the lower band, 1 the upper band.", "plum", ""]
};
const PRESET = { simple: ["Simple", ["pos"]], storm: ["Storm", ["pos", "buy", "trA", "trP", "cone", "pz", "pm"]], trend: ["Trend", ["pos", "m100", "m200", "h120", "trT", "div", "ps", "pm"]], vwap: ["VWAP", ["pos", "vw", "vh", "vo"]], all: ["All", Object.keys(LAYER)] };
const CT = { S: null, sym: "", mk: "sa", own: null, cone: null, marks: null, cv: null, on: new Set(), r: 0, n: 90, goal: null, vel: 0, vt: 0, hover: null, pin: null, hy: null, lo: null, hi: null, raf: 0, full: false, rot: false, what: null, range: +(store.get("range") || 0), pre: store.get("preset") || "", kind: store.get("kind") || "candles" };
const presetNow = () => CT.pre === "own" || (PRESET[CT.pre] && !(CT.pre === "vwap" && CT.mk === "us")) ? CT.pre : wxOf((X(CT.mk) || G.D).weather.ms) >= 2 ? "storm" : "trend";
function layersNow() {
  const p = presetNow(); let a = p === "own" ? null : PRESET[p][1];
  if (!a) { try { a = JSON.parse(store.get("layers") || "[]"); } catch (e) { a = []; } }
  return new Set(a.filter(k => LAYER[k] && (!LAYER[k][3] || LAYER[k][3] === CT.mk)));
}

/* ---- the numbers behind the lines ---- */
const TO_A = (LINE_A - LINE_SW) / -LINE_SW;                                  /* the step from the line at -2.5 to Strategy A's line at -2.22, on the way to 0 */
function prep(S, mk) {
  if (S._p) return S._p; const c = S.c, n = c.length, idx = G.M[mk].idx, us = mk === "us";
  const avg = k => c.map((_, i) => { if (i < k - 1) return null; let s = 0, m = 0; for (let j = i - k + 1; j <= i; j++) if (c[j] != null) { s += c[j]; m++; } return m >= Math.round(.8 * k) ? s / m : null; });
  const h120 = c.map((_, i) => { if (i < 119) return null; let h = null, m = 0; for (let j = i - 119; j <= i; j++) if (c[j] != null) { h = h == null ? c[j] : Math.max(h, c[j]); m++; } return m < 108 ? null : h; });
  const rs = c.map((v, i) => { const j = i - 60; return j >= 0 && v != null && c[j] > 0 && idx[i] != null && idx[j] > 0 ? (v / c[j]) / (idx[i] / idx[j]) - 1 : null; });
  const bb = { m: [], u: [], l: [], p: [], w: [] };
  for (let i = 0; i < n; i++) { let s = 0, q = 0, good = i >= 19; for (let j = i - 19; good && j <= i; j++) { if (c[j] == null) good = false; else { s += c[j]; q += c[j] * c[j]; } }
    const mu = s / 20, sd = good ? Math.sqrt(Math.max(0, q / 20 - mu * mu)) : null; bb.m.push(good ? mu : null); bb.u.push(good ? mu + 2 * sd : null); bb.l.push(good ? mu - 2 * sd : null); bb.p.push(good && sd > 0 ? (c[i] - mu + 2 * sd) / (4 * sd) : null); bb.w.push(good && mu > 0 ? 4 * sd / mu : null); }
  const buy = S.bl.map((b, i) => b == null || S.sl[i] == null ? null : us ? b : b * Math.pow(S.sl[i] / b, TO_A));
  const R40 = !us && G.D.rebound40, H40 = !us && G.D.hold40;                  /* the plan holds 40 sessions, so its edges are the 40-session ones */
  return S._p = { m100: avg(100), m200: avg(200), h120, rs, bb, buy, reb: us ? S.e : S.e4.map(b => b == null || !R40 ? null : R40.bands[b].gain), hold: us ? S.hv : S.h4.map(b => b == null || !H40 ? null : H40.bands[b].rest) };
}
const nextClose = (S, z) => S.nbl > 0 && S.nsl > S.nbl ? S.nbl * Math.pow(S.nsl / S.nbl, (z - LINE_SW) / -LINE_SW) : null;   /* the next close that gives a stretch */
const nextStretch = (S, p) => S.nbl > 0 && S.nsl > S.nbl && p > 0 ? LINE_SW - LINE_SW * Math.log(p / S.nbl) / Math.log(S.nsl / S.nbl) : null;
/* the trades and signals of one stock, from the strategy books, placed on the chart's days */
function marksOf(sym, mk, S) {
  const M = G.M[mk], o = { A: [], T: [], P: [], sig: [] }, at = v => v ? M.ix[v] : null;
  const take = (B, into, sig) => { if (B) B.rows.forEach(r => { if (String(r[1]) !== sym) return; const k0 = at(r[6]), k1 = at(r[8]);
    if (r[5] === 1) { if (k0 != null || k1 != null) into.push({ k0: k0 == null ? -1 : k0, k1: r[8] ? k1 : null, p0: r[7], p1: r[9], ret: r[10], in: ymd(r[6]), out: r[8] ? ymd(r[8]) : null, why: r[12] }); }
    else if (sig && at(r[0]) != null) o.sig.push({ k: at(r[0]), act: r[5] }); }); };
  if (mk === "sa") { take(book("sa", "A"), o.A, true); take(book("sa", "trendR"), o.T); }
  else { S.tr.forEach(t => o.P.push({ k0: Math.max(-1, t[0]), k1: t[1], p0: t[2], p1: t[1] == null ? null : t[3], ret: t[4], in: ymd(M.d[Math.max(0, t[0])]), out: t[1] == null ? null : ymd(M.d[t[1]]), why: t[6] })); S.x.forEach(e => { if (e[1] !== 0) o.sig.push({ k: e[0], gb: e[1] }); }); }
  return o;
}
const NOTBUY = { 0: "no free place", "-1": "the day's limit was reached", "-2": "it was already held", "-3": "last signal under 40 sessions old", "-4": "no money left for it", "-5": "the market had not turned yet", "-6": "three calmer ones came first", "-7": "storm weather", "-9": "left out by the rule" };
const GBW = [[1, "the weather was calm"], [2, "the market model was negative"], [4, "the stock model was under 50"], [8, "it was losing money"], [16, "it traded too little"], [32, "it had under 3 years of prices"]];
const gbSay = b => b < 0 ? "one buy a day, or no free place" : GBW.filter(x => b & x[0]).map(x => x[1]).join(", ");
/* what similar past cases did: a stretched stock only */
function edgeOf(r, mk) {
  if (!r) return null;
  if (mk === "sa") { const R = G.D.rebound40; if (!R || r.r4 == null) return null; const b = R.bands[r.r4], u = r.ru; return { gain: b.gain, win: b.win, dip: u != null ? b.dz * u : null, bad: u != null ? b.dzb * u : null, u, cone: b.cone, h: R.horizons, word: r.r4 <= 2 ? "weak" : r.r4 >= 7 ? "strong" : "fair", days: 40 }; }
  const R = G.U && G.U.rebound; if (!R || r.re == null) return null; let k = 0; while (k < R.band_edges.length && r.re >= R.band_edges[k]) k++; const b = R.bands[k], u = r.ru;
  return { gain: r.re, win: b.win, dip: u != null ? b.dz * u : null, bad: u != null ? b.dzb * u : null, u, cone: b.cone, h: R.horizons, word: r.re < R.zones[0] ? "weak" : r.re >= R.zones[1] ? "strong" : "fair", days: Math.round(b.days) };
}

/* ---- the panes under the price ---- */
const VWNONE = { B: { mon: [] }, z: [] };
const PANE = {
  pz: { f: S => S.z, lo: -3.3, hi: 2.4, say: v => num(v, 2) }, pm: { f: S => S.ml || [], lo: 0, hi: 100, fix: 1, say: v => String(Math.round(v)) }, ps: { f: (S, P) => P.rs, lo: -.1, hi: .1, say: v => pct(v, 0) },
  vo: { f: () => (vwNow() || VWNONE).B.mon, lo: 0, hi: 0, say: v => "SAR " + riyals(v) }, vz: { f: () => (vwNow() || VWNONE).z, lo: -2.4, hi: 2.4, say: v => num(v, 1) + " bands" },
  pe: { f: (S, P) => P.reb, g: (S, P) => P.hold, lo: -.03, hi: .06, say: v => pct(v) }, pb: { f: (S, P) => P.bb.p, lo: -.15, hi: 1.15, say: v => num(v, 2) }
};

/* ---- the view: r = the bar number at the right edge, n = how many bars fit ---- */
function ahead() {
  const S = CT.S, h = CT.own; if (!S) return 5;
  if (h && h.k0 != null && CT.on.has("pos")) return Math.max(6, h.k0 + h.hold - S.c.length + 4);
  return CT.cone && CT.on.has("cone") ? 43 : 6;
}
const bounds = f => { const N = CT.S.c.length; CT.n = clamp(CT.n, 16, N + f); CT.r = clamp(CT.r, CT.n - .5, N - .5 + f); };
function glide(r, n, jump) { CT.vel = 0; if (jump || calm()) { CT.r = r; CT.n = n; CT.goal = null; } else CT.goal = { r0: CT.r, n0: CT.n, r, n, t: performance.now() }; chartRepaint(); }
function setRange(v, jump) { if (!CT.S) return; const N = CT.S.c.length, f = ahead(); glide(N - .5 + f, Math.min(N, v) + f, jump); }
function chartRepaint() { if (CT.cv && !CT.raf) CT.raf = requestAnimationFrame(draw); }
const barDate = k => { const M = G.M[CT.mk], n = M.d.length; if (k < 0) return null; if (k < n) return ymd(M.d[k]); if (CT.mk === "us") return null; const c = CT.dates || (CT.dates = {}); return c[k] || (c[k] = addSessions(ymd(M.d[n - 1]), k - n + 1)); };
const lum = c => { const m = c.match(/[\d.]+/g).map(Number); return (.299 * m[0] + .587 * m[1] + .114 * m[2]) / (c.includes("srgb") ? 1 : 255); };

function draw() {
  CT.raf = 0; const cv = CT.cv, S = CT.S, M = G.M[CT.mk]; if (!cv || !cv.isConnected || !S || !M) return; const box = cv.parentElement, W = box.clientWidth; if (W < 60) return;
  const P = prep(S, CT.mk), N = S.c.length, us = CT.mk === "us", on = k => CT.on.has(k), F = ahead(), T = performance.now(); let again = false;
  if (CT.goal) { const g = CT.goal, t = clamp((T - g.t) / 420, 0, 1), e = 1 - Math.pow(1 - t, 3); CT.r = g.r0 + (g.r - g.r0) * e; CT.n = g.n0 + (g.n - g.n0) * e; if (t < 1) again = true; else CT.goal = null; }
  else if (CT.vel) { const dt = Math.min(40, T - CT.vt); CT.vt = T; CT.r += CT.vel * dt; CT.vel *= Math.exp(-dt / 280); if (Math.abs(CT.vel) < .003) CT.vel = 0; else again = true; }
  bounds(F);
  /* sizes */
  const small = W < 560, GAP = 9, RB = 18, XA = 22; let panes = Object.keys(PANE).filter(k => on(k) && PANE[k].f(S, P).some(ok)); if (CT.full) panes = panes.slice(0, Math.max(0, Math.floor((box.clientHeight * .44 - RB - XA) / (46 + GAP))));   /* full screen: only the panes that leave the price enough room */ const phs = k => ph + (k === "pz" && !CT.full ? 18 : 0); let ph = small ? 72 : 90, H;
  if (CT.full) { H = box.clientHeight; ph = panes.length ? clamp((H * .44 - RB - XA) / panes.length - GAP, 46, 104) : 0; }
  else { H = (small ? 286 : 384) + RB + XA + panes.reduce((t, k) => t + phs(k) + GAP, 0); if (box._h !== H) { box._h = H; box.style.height = H + "px"; } }
  const dpr = Math.min(3, devicePixelRatio || 1), cw_ = Math.round(W * dpr), ch_ = Math.round(H * dpr); if (cv.width !== cw_ || cv.height !== ch_) { cv.width = cw_; cv.height = ch_; }
  const g = cv.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); g.lineJoin = "round"; g.lineCap = "round";
  const font = (w = 400, s = 13) => { g.font = `${w} ${s}px "Readex Pro",system-ui,sans-serif`; }; font();
  const HP = H - RB - XA - panes.reduce((t, k) => t + phs(k) + GAP, 0), TOP = 10, lastC = [...S.c].reverse().find(ok);
  const AX = Math.ceil(Math.max(g.measureText(px(lastC * 1.2)).width, 34)) + 16, PW = W - AX, bw = PW / CT.n, left = CT.r - CT.n, x = k => (k - left) * bw, a = Math.max(0, Math.floor(left + .5)), b = Math.min(N - 1, Math.ceil(CT.r - .5));
  CT.geo = { W, H, PW, bw, left, HP };
  const lineMode = CT.kind === "line" || bw < 2.5, C = {}; for (const k of ["ink", "ink2", "mut", "line", "line2", "bg", "surf", "surf2", "up", "dn", "upink", "dnink", "pet", "och", "plum", "w0", "w1", "w2", "w3"]) C[k] = ink(k);
  /* the price scale: the bars on screen, then everything else that lies near them */
  let lo = Infinity, hi = -Infinity; for (let k = a; k <= b; k++) { const l = lineMode ? S.c[k] : S.l[k], h = lineMode ? S.c[k] : S.h[k]; if (l != null) lo = Math.min(lo, l); if (h != null) hi = Math.max(hi, h); }
  if (!isFinite(lo)) { g.fillStyle = C.mut; g.fillText("No prices in this part of the chart.", 10, 30); return; }
  const VV = vwNow(), lo0 = lo, hi0 = hi, near = (v, t) => { if (ok(v) && v > lo0 * (1 - t) && v < hi0 * (1 + t)) { lo = Math.min(lo, v); hi = Math.max(hi, v); } };
  for (let k = a; k <= b; k++) { if (on("buy")) near(P.buy[k], .1); if (on("m100")) near(P.m100[k], .16); if (on("m200")) near(P.m200[k], .16); if (on("h120")) near(P.h120[k], .16); if (on("bb")) { near(P.bb.u[k], .16); near(P.bb.l[k], .16); } if (VV && on("vw")) { near(VV.m[k], .14); if (VW.how !== "n") { near(VV.u2[k], .07); near(VV.l2[k], .07); } } }
  const own = on("pos") && CT.own && CT.own.k0 != null ? CT.own : null, seeEnd = CT.r > N - .5, target = us ? S.nbl : nextClose(S, LINE_A), FN = G.D.expect && G.D.expect.fan;
  if (own) { near(own.entry, .3); if (FN && seeEnd) { near(own.entry * (1 + Math.min(...FN.p25)), .2); near(own.entry * (1 + Math.max(...FN.p75)), .28); } }
  if (seeEnd) { near(target, .12); if (CT.what != null) near(CT.what, .15); if (CT.cone && on("cone") && !own) { near(CT.cone.p0 * (1 + Math.min(...CT.cone.q.q25)), .25); near(CT.cone.p0 * (1 + Math.max(...CT.cone.q.q75)), .3); } }
  const pad = (hi - lo) * .07 || hi * .02; lo -= pad; hi += pad;
  if (CT.lo == null || calm()) { CT.lo = lo; CT.hi = hi; } else { const s = hi - lo; if (Math.abs(CT.lo - lo) + Math.abs(CT.hi - hi) > .002 * s) { CT.lo += (lo - CT.lo) * .32; CT.hi += (hi - CT.hi) * .32; again = true; } else { CT.lo = lo; CT.hi = hi; } }
  lo = CT.lo; hi = CT.hi; const y = v => TOP + (hi - v) / (hi - lo) * (HP - TOP - 6), PB = HP;
  const tags = [], line = (v, col, w = 1.8, dash) => { g.strokeStyle = col; g.lineWidth = w; g.setLineDash(dash || []); g.beginPath(); let pen = false; for (let k = Math.max(0, a - 1); k <= Math.min(N - 1, b + 1); k++) { if (!ok(v[k])) { pen = false; continue; } pen ? g.lineTo(x(k), y(v[k])) : g.moveTo(x(k), y(v[k])); pen = true; } g.stroke(); g.setLineDash([]); };
  const lastOf = v => { for (let k = b; k >= a; k--) if (ok(v[k])) return v[k]; return null; };
  const rr = (X_, Y_, w, h, r) => { g.beginPath(); if (g.roundRect) g.roundRect(X_, Y_, w, h, r); else g.rect(X_, Y_, w, h); };

  /* the weather: a light veil behind the price in storms, a named ribbon below it */
  const seg = []; for (let k = a; k <= b; k++) { const w = M.wx[k]; if (!seg.length || seg[seg.length - 1].w !== w) seg.push({ w, a: k, b: k }); else seg[seg.length - 1].b = k; }
  g.save(); g.beginPath(); g.rect(0, 0, PW, H - XA); g.clip();
  seg.forEach(s => { if (s.w >= 2) { g.fillStyle = C.w2; g.globalAlpha = s.w === 3 ? .11 : .06; g.fillRect(x(s.a - .5), 0, x(s.b + .5) - x(s.a - .5), PB); g.globalAlpha = 1; } });
  /* the days still to come */
  if (seeEnd) { g.fillStyle = C.surf; g.globalAlpha = .75; g.fillRect(x(N - .5), 0, PW - x(N - .5), PB); g.globalAlpha = 1; }
  g.restore();
  const ticks = steps(lo, hi, small ? 5 : 6).filter(v => y(v) > 6 && y(v) < PB - 4); g.strokeStyle = C.line; g.lineWidth = 1; ticks.forEach(v => { g.beginPath(); g.moveTo(0, Math.round(y(v)) + .5); g.lineTo(PW, Math.round(y(v)) + .5); g.stroke(); });

  g.save(); g.beginPath(); g.rect(0, 0, PW, PB); g.clip();
  /* a fan of past cases, from its first day on */
  const fan = (k0, base, days, q, col, mid) => { const pts = n => days.map((d, i) => [x(k0 + d), y(base * (1 + q[n][i]))]), fill = (u, l, al) => { g.globalAlpha = al; g.fillStyle = col; g.beginPath(); pts(u).forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); pts(l).reverse().forEach(p => g.lineTo(p[0], p[1])); g.closePath(); g.fill(); g.globalAlpha = 1; };
    fill(mid[4], mid[0], .13); fill(mid[3], mid[1], .2); g.strokeStyle = C.mut; g.lineWidth = 1.3; g.setLineDash([4, 4]); g.beginPath(); pts(mid[2]).forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke(); g.setLineDash([]); };
  if (VV && on("vw")) { /* the band of what buyers paid takes the place of the fan: two clouds over each other cannot be read */ }
  else if (own && FN) fan(own.k0 - 1, own.entry, FN.p50.map((_, i) => i), FN, C.w1, ["p5", "p25", "p50", "p75", "p95"]);
  else if (CT.cone && on("cone") && seeEnd) fan(N - 1, CT.cone.p0, [0].concat(CT.cone.h), CT.cone.q0, C.w1, ["q10", "q25", "q50", "q75", "q90"]);
  if (on("bb")) { g.fillStyle = C.mut; g.globalAlpha = .1; g.beginPath(); let up = []; for (let k = a; k <= b; k++) if (ok(P.bb.u[k])) up.push(k); up.forEach((k, i) => i ? g.lineTo(x(k), y(P.bb.u[k])) : g.moveTo(x(k), y(P.bb.u[k]))); up.reverse().forEach(k => g.lineTo(x(k), y(P.bb.l[k]))); g.fill(); g.globalAlpha = 1; line(P.bb.u, C.mut, 1); line(P.bb.l, C.mut, 1); line(P.bb.m, C.mut, 1, [3, 4]); }
  if (VV) vwDraw({ g, C, x, y, a, b, N, PW, PB, line, tags, lastOf, font });
  if (on("h120")) { line(P.h120, C.ink2, 1.3, [2, 4]); tags.push({ v: lastOf(P.h120), c: C.ink2 }); }
  if (on("m200")) { line(P.m200, C.pet, 2); tags.push({ v: lastOf(P.m200), c: C.pet }); }
  if (on("m100")) { line(P.m100, C.plum, 2); tags.push({ v: lastOf(P.m100), c: C.plum }); }
  if (on("buy")) { const v = P.buy.slice(); line(v, C.och, 1.6); if (seeEnd && ok(target)) { g.strokeStyle = C.och; g.lineWidth = 1.6; g.beginPath(); g.moveTo(x(N - 1), y(ok(v[N - 1]) ? v[N - 1] : target)); g.lineTo(x(N), y(target)); g.stroke(); } }

  /* your position: what you paid, today's gain or loss as a filled strip, the planned sale */
  if (own) { const k1 = own.k0 + own.hold, col = own.ret >= 0 ? C.up : C.dn, ye = y(own.entry); g.fillStyle = col; g.globalAlpha = .2; g.beginPath(); g.moveTo(x(own.k0 - .5), ye); for (let k = own.k0; k < N; k++) if (ok(S.c[k])) g.lineTo(x(k), y(S.c[k])); g.lineTo(x(N - 1), ye); g.closePath(); g.fill(); g.globalAlpha = 1;
    g.strokeStyle = C.ink; g.lineWidth = 1.4; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(x(own.k0 - .5), ye); g.lineTo(x(k1 - .5), ye); g.stroke(); g.beginPath(); g.moveTo(x(k1 - .5), 0); g.lineTo(x(k1 - .5), PB); g.stroke(); g.setLineDash([]); tags.push({ v: own.entry, c: C.ink, t: px(own.entry) }); }

  /* the price itself */
  if (lineMode) { const gr = g.createLinearGradient(0, TOP, 0, PB); g.beginPath(); let f = null, l = null; for (let k = Math.max(0, a - 1); k <= Math.min(N - 1, b + 1); k++) if (ok(S.c[k])) { f == null ? g.moveTo(x(f = k), y(S.c[k])) : g.lineTo(x(k), y(S.c[k])); l = k; }
    if (f != null) { g.strokeStyle = C.ink; g.lineWidth = 2; g.stroke(); gr.addColorStop(0, C.pet); gr.addColorStop(1, C.bg); g.lineTo(x(l), PB); g.lineTo(x(f), PB); g.closePath(); g.fillStyle = gr; g.globalAlpha = .13; g.fill(); g.globalAlpha = 1; } }
  else { const cw = clamp(bw * .66, 1.4, 15), R = v => Math.round(v * dpr) / dpr; for (const up of [true, false]) { g.fillStyle = up ? C.up : C.dn; for (let k = a; k <= b; k++) { const o = S.o[k] != null ? S.o[k] : S.c[k], c = S.c[k]; if (c == null || (c >= o) !== up) continue; const xc = x(k), h = S.h[k] != null ? S.h[k] : Math.max(o, c), l = S.l[k] != null ? S.l[k] : Math.min(o, c); g.fillRect(R(xc - .55), y(h), Math.max(1 / dpr, R(1.1)), Math.max(1, y(l) - y(h))); const y0 = y(Math.max(o, c)), y1 = y(Math.min(o, c)); g.fillRect(R(xc - cw / 2), R(y0), R(cw), Math.max(1.2, y1 - y0)); } } }

  /* trades on past prices: from the buy to the sale, the result beside it */
  const said = [], label = (s, X_, Y_, col) => { font(600); const w = g.measureText(s).width + 12; X_ = clamp(X_ - w / 2, 2, PW - w - 2); let yy = clamp(Y_, 4, PB - 22); for (let t = 0; t < 5 && said.some(q => X_ < q[0] + q[2] + 2 && X_ + w + 2 > q[0] && Math.abs(yy - q[1]) < 21); t++) yy += 22; if (yy > PB - 20) return; said.push([X_, yy, w]); g.fillStyle = C.bg; g.globalAlpha = .9; rr(X_, yy, w, 20, 6); g.fill(); g.globalAlpha = 1; g.fillStyle = col; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, X_ + w / 2, yy + 10.5); font(); };
  const dot = (X_, Y_, col, hollow, r = 4.5) => { g.beginPath(); g.arc(X_, Y_, r + 1.8, 0, 7); g.fillStyle = C.bg; g.fill(); g.beginPath(); g.arc(X_, Y_, hollow ? r - .9 : r, 0, 7); if (hollow) { g.strokeStyle = col; g.lineWidth = 2; g.stroke(); } else { g.fillStyle = col; g.fill(); } };
  const trades = (list, hue) => list.forEach(t => { const e = t.k1 == null ? N - 1 : t.k1, x0 = x(t.k0), x1 = x(e); if (x1 < 0 || x0 > PW) return; const p1 = t.k1 == null ? lastC : t.p1, col = t.ret >= 0 ? C.up : C.dn; g.strokeStyle = col; g.lineWidth = 2; g.setLineDash([1, 5]); g.beginPath(); g.moveTo(x0, y(t.p0)); g.lineTo(x1, y(p1)); g.stroke(); g.setLineDash([]); dot(x0, y(t.p0), hue, false); dot(x1, y(p1), col, t.k1 == null); label(pct(t.ret), x1, y(p1) + (t.ret >= 0 ? -32 : 12), t.ret >= 0 ? C.upink : C.dnink); });
  if (on("trT")) trades(CT.marks.T, C.plum); if (on("trA")) trades(CT.marks.A.filter(t => !own || t.k0 !== own.k0), C.pet); if (on("trP")) trades(CT.marks.P, C.pet);
  if (on("div") && G.fin) { const dv = G.fin.divs[CT.sym] || []; for (let i = 0; i + 1 < dv.length; i += 2) { const k = M.ix[dv[i]]; if (k == null || k < a || k > b) continue; const X_ = x(k), Y_ = PB - 11; g.fillStyle = C.bg; g.beginPath(); g.arc(X_, Y_, 8.5, 0, 7); g.fill(); g.fillStyle = C.up; g.beginPath(); g.moveTo(X_, Y_ - 6); g.lineTo(X_ + 6, Y_); g.lineTo(X_, Y_ + 6); g.lineTo(X_ - 6, Y_); g.fill(); } }

  /* tomorrow: the buy price, and the close you are trying out */
  if (seeEnd && ok(target) && !own && (on("buy") || CT.pre === "simple") && y(target) < PB) { g.strokeStyle = C.och; g.lineWidth = 2.4; g.beginPath(); g.moveTo(x(N - .4), y(target)); g.lineTo(x(N + 1.4), y(target)); g.stroke(); tags.push({ v: target, c: C.och, t: px(tickDown(target)), solid: true }); }
  if (seeEnd && CT.what != null) { const c = CT.what, o = lastC, col = c >= o ? C.up : C.dn, cw = clamp(bw * .66, 3, 15), y0 = y(Math.max(o, c)), y1 = y(Math.min(o, c)); g.fillStyle = col; g.globalAlpha = .35; g.fillRect(x(N) - cw / 2, y0, cw, Math.max(2, y1 - y0)); g.globalAlpha = 1; g.strokeStyle = col; g.lineWidth = 1.5; g.strokeRect(x(N) - cw / 2, y0, cw, Math.max(2, y1 - y0)); }
  if (own) { const yb = y(own.entry); dot(x(own.k0 - .5), yb, C.pet); const l = `sell ${dshort(own.sell)}`; font(500); const w = g.measureText(l).width; g.fillStyle = C.ink; g.textBaseline = "middle"; const xs = x(own.k0 + own.hold - .5); g.textAlign = xs - w - 8 > 4 ? "right" : "left"; g.fillText(l, g.textAlign === "right" ? xs - 6 : xs + 6, 14); font(); }
  g.restore();

  /* the ribbon and the days */
  seg.forEach(s => { const X0 = Math.max(0, x(s.a - .5)), X1 = Math.min(PW, x(s.b + .5)), col = C["w" + s.w] || C.line; if (X1 - X0 < .5) return; g.fillStyle = col; rr(X0 + .5, PB + 2, Math.max(1, X1 - X0 - 1), RB - 4, 3); g.fill(); const t = ["Calm", "Clouds", "Storm", "Deep storm"][s.w]; font(500); if (t && g.measureText(t).width + 12 < X1 - X0) { g.fillStyle = lum(col) > .55 ? "#0e1e26" : "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(t, (X0 + X1) / 2, PB + RB / 2 + .5); } font(); });
  g.fillStyle = C.mut; g.textBaseline = "alphabetic"; g.textAlign = "left"; { /* month names, every 1, 2, 3 or 6 months, whatever fits */
    const st = []; for (let k = Math.max(1, Math.ceil(left)); k <= CT.r; k++) { const d = barDate(k), e = barDate(k - 1); if (d && e && d.slice(0, 7) !== e.slice(0, 7)) st.push([k, +d.slice(5, 7) - 1, d.slice(0, 4)]); }
    const each = [1, 2, 3, 6].find(m => 21 * bw * m > 44) || 12; let lastX = -99; st.filter(t => t[1] % each === 0).forEach(t => { const s = MON[t[1]] + (t[1] === 0 ? " " + t[2] : ""), w = g.measureText(s).width, X_ = x(t[0] - .5); if (X_ - lastX > 10 && X_ + w < W - 4) { g.fillText(s, X_, H - 6); lastX = X_ + w; } }); }

  /* the panes */
  let py = PB + RB + GAP; const boxes = panes.map(k => { const q = { k, y0: py, h: phs(k) }; py += q.h + GAP; return q; }), HK = CT.hover != null ? clamp(CT.hover, a, b) : null;
  boxes.forEach(q => {
    const D_ = PANE[q.k], v = D_.f(S, P), v2 = D_.g ? D_.g(S, P) : null; let l = D_.lo, h = D_.hi; if (!D_.fix) for (let k = a; k <= b; k++) for (const s of [v, v2]) if (s && ok(s[k])) { l = Math.min(l, s[k]); h = Math.max(h, s[k]); } if (!D_.fix) { const p = (h - l) * .06; l -= p; h += p; }
    const Y = t => q.y0 + 22 + (h - t) / (h - l) * (q.h - 24), yb = q.y0 + q.h; q.Y = Y; q.v = v;
    g.strokeStyle = C.line; g.lineWidth = 1; g.beginPath(); g.moveTo(0, q.y0 + .5); g.lineTo(W, q.y0 + .5); g.stroke(); g.save(); g.beginPath(); g.rect(0, q.y0, PW, q.h); g.clip();
    const rule = (t, dash, col) => { g.strokeStyle = col || C.line2; g.lineWidth = 1; g.setLineDash(dash || []); g.beginPath(); g.moveTo(0, Math.round(Y(t)) + .5); g.lineTo(PW, Math.round(Y(t)) + .5); g.stroke(); g.setLineDash([]); };
    const curve = (s, col, w) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); let pen = false; for (let k = Math.max(0, a - 1); k <= Math.min(N - 1, b + 1); k++) { if (!ok(s[k])) { pen = false; continue; } pen ? g.lineTo(x(k), Y(s[k])) : g.moveTo(x(k), Y(s[k])); pen = true; } g.stroke(); };
    const fillTo = (s, base, keep, col, al) => { g.fillStyle = col; g.globalAlpha = al; for (let k = a; k <= b; k++) if (ok(s[k]) && keep(s[k])) { const y0 = Y(s[k]), y1 = Y(base); g.fillRect(x(k - .5), Math.min(y0, y1), bw + .3, Math.abs(y1 - y0)); } g.globalAlpha = 1; };
    const axis = []; font();
    if (q.k === "pz") { const L = us ? LINE_SW : LINE_A; g.fillStyle = C.pet; g.globalAlpha = .1; g.fillRect(0, Y(L), PW, yb - Y(L)); g.globalAlpha = 1; rule(0); rule(L, [5, 4], C.pet); fillTo(v, L, t => t <= L, C.pet, .55); curve(v, C.ink2, 1.7); axis.push([0, "0"], [L, num(L, us ? 1 : 2)]); if (on("trA") || on("trP")) { CT.marks.sig.forEach(s => { if (s.k >= a && s.k <= b && ok(v[s.k]) && s.act !== -3) dot(x(s.k), Y(v[s.k]), C.ink2, true, 4); }); (us ? CT.marks.P : CT.marks.A).forEach(t => { const k = t.k0 - 1; if (k >= a && k <= b && ok(v[k])) dot(x(k), Y(v[k]), C.pet, false, 4.2); }); } }
    if (q.k === "pm") { rule(50, [5, 4]); fillTo(v, 50, t => t >= 50, C.pet, .22); fillTo(v, 50, t => t < 50, C.mut, .13); curve(v, C.pet, 1.7); axis.push([50, "50"], [100, "100"]); }
    if (q.k === "ps") { rule(0); fillTo(v, 0, t => t > 0, C.up, .3); fillTo(v, 0, t => t < 0, C.dn, .3); curve(v, C.ink2, 1.5); axis.push([0, "0%"], [steps(l, h, 2).filter(t => t > 0).pop(), null], [steps(l, h, 2).filter(t => t < 0)[0], null]); }
    if (q.k === "pe") { rule(0); g.lineWidth = 1; for (let k = a; k <= b; k++) { if (ok(v[k])) { g.fillStyle = C.pet; g.globalAlpha = .75; g.fillRect(x(k) - bw * .33, Math.min(Y(0), Y(v[k])), Math.max(1, bw * .66), Math.abs(Y(0) - Y(v[k]))); g.globalAlpha = 1; } } if (v2) curve(v2, C.plum, 2); axis.push([0, "0%"], [steps(l, h, 2).filter(t => t > 0).pop(), null]); }
    if (q.k === "vo") { const big = VV && VV.B.big; for (let k = a; k <= b; k++) { if (ok(v[k])) { g.fillStyle = k === big ? C.plum : C.mut; g.globalAlpha = k === big ? 1 : .6; g.fillRect(x(k) - bw * .36, Y(v[k]), Math.max(1, bw * .72), Math.max(.8, Y(0) - Y(v[k]))); g.globalAlpha = 1; } else if (S.c[k] != null) { g.fillStyle = C.line2; g.fillRect(x(k) - bw * .36, Y(0) - 2, Math.max(1, bw * .72), 2); } } axis.push([steps(0, h, 2).filter(t => t > 0).pop(), null]); axis.forEach(t => { if (ok(t[0])) t[1] = riyals(t[0]); }); }
    if (q.k === "vz") { rule(0); rule(2, [5, 4]); rule(-2, [5, 4]); fillTo(v, 0, t => t > 0, C.up, .22); fillTo(v, 0, t => t < 0, C.dn, .22); curve(v, C.plum, 1.7); axis.push([2, "2"], [0, "0"], [-2, "−2"]); }
    if (q.k === "pb") { rule(0, [5, 4]); rule(1, [5, 4]); curve(v, C.plum, 1.7); axis.push([0, "0"], [1, "1"]); }
    const k_ = HK != null ? HK : N - 1, val = ok(v[k_]) ? D_.say(v[k_]) : v2 && ok(v2[k_]) ? D_.say(v2[k_]) : q.k === "vo" || q.k === "vz" ? "not known" : "none", name = LAYER[q.k][0] + "  "; font(500); const w1 = g.measureText(name).width; font(600); const w2 = g.measureText(val).width; g.fillStyle = C.bg; g.globalAlpha = .82; rr(0, q.y0 + 3, w1 + w2 + 8, 18, 4); g.fill(); g.globalAlpha = 1; g.textAlign = "left"; g.textBaseline = "middle"; font(500); g.fillStyle = C.mut; g.fillText(name, 2, q.y0 + 12.5); font(600); g.fillStyle = C.ink; g.fillText(val, 2 + w1, q.y0 + 12.5); g.restore(); font();
    let yl = -99; g.fillStyle = C.mut; g.textAlign = "right"; g.textBaseline = "middle"; axis.filter(t => ok(t[0])).sort((m, n) => Y(m[0]) - Y(n[0])).forEach(t => { const Y_ = clamp(Y(t[0]), q.y0 + 9, yb - 6); if (Y_ - yl < 14) return; g.fillText(t[1] || D_.say(t[0]), W - 6, Y_); yl = Y_; });
  });

  /* the numbers on the right: the last price first, the others pushed apart so none covers another */
  tags.push({ v: HK != null && ok(S.c[HK]) ? S.c[HK] : lastC, c: C.ink, solid: true, first: true, t: px(HK != null && ok(S.c[HK]) ? S.c[HK] : lastC) });
  const T_ = tags.filter(t => ok(t.v)).map(t => { const Y_ = y(t.v); return Object.assign(t, { y: clamp(Y_, 11, PB - 11), off: Y_ < 0 ? "▴" : Y_ > PB ? "▾" : "" }); }).sort((m, n) => m.y - n.y); const HT = 19;
  for (let i = 1; i < T_.length; i++) if (T_[i].y - T_[i - 1].y < HT) T_[i].y = T_[i - 1].y + HT; for (let i = T_.length - 1; i >= 0; i--) { const m = i === T_.length - 1 ? PB - 10 : T_[i + 1].y - HT; if (T_[i].y > m) T_[i].y = m; }
  g.textBaseline = "middle"; g.textAlign = "right"; g.fillStyle = C.mut; ticks.forEach(v => { if (!T_.some(t => Math.abs(t.y - y(v)) < 17)) g.fillText(px(v), W - 6, y(v)); });
  T_.forEach(t => { font(600); const s = (t.t || px(t.v)) + t.off; if (t.solid) { g.fillStyle = t.c; rr(PW + 3, t.y - 9.5, AX - 4, 19, 5); g.fill(); g.fillStyle = t.first ? C.bg : "#ffffff"; } else { g.fillStyle = t.c; rr(PW + 3, t.y - 6, 3, 12, 1.5); g.fill(); g.fillStyle = C.ink; } g.fillText(s, W - 6, t.y + .5); }); font();

  /* the crosshair */
  if (HK != null) { const X_ = x(HK); g.strokeStyle = C.mut; g.lineWidth = 1; g.setLineDash([3, 3]); g.beginPath(); g.moveTo(X_, 0); g.lineTo(X_, H - XA); g.stroke(); g.setLineDash([]); if (ok(S.c[HK])) dot(X_, y(S.c[HK]), C.ink); boxes.forEach(q => { if (ok(q.v[HK])) dot(X_, q.Y(q.v[HK]), C.ink, false, 3.6); }); }
  readout(HK); if (again) chartRepaint();
}
const xToBar = X_ => { const q = CT.geo; return q ? Math.round(q.left + X_ / q.bw) : null; };

/* ---- fingers, mouse and keys ----
   drag: move. two fingers: zoom. tap or hold: read a day. double tap: back to the start. ctrl + wheel: zoom, wheel sideways: move. */
function bindChart(cv) {
  const at = {}, loc = e => { const r = cv.getBoundingClientRect(); return CT.full && CT.rot ? [e.clientY - r.top, r.right - e.clientX] : [e.clientX - r.left, e.clientY - r.top]; };
  let s = null, pinch = null, scrub = false, timer = 0, trail = [], tapT = 0, tapX = 0; const N = () => CT.S.c.length;
  const read = p => { CT.hover = clamp(xToBar(p[0]), 0, N() - 1); chartRepaint(); };
  cv.addEventListener("pointerdown", e => { if (!CT.S || !CT.geo) return; try { cv.setPointerCapture(e.pointerId); } catch (x) { /* the finger already left */ } const p = loc(e); at[e.pointerId] = p; CT.vel = 0; CT.goal = null; const ids = Object.keys(at);
    if (ids.length === 1) { s = { x: p[0], y: p[1], r: CT.r, moved: false }; trail = [[p[0], performance.now()]]; clearTimeout(timer); if (e.pointerType !== "mouse") timer = setTimeout(() => { if (s && !s.moved) { scrub = true; read(p); } }, 260); }
    else if (ids.length === 2) { clearTimeout(timer); scrub = false; const [m, n] = ids.map(i => at[i]); pinch = { d: Math.max(20, Math.hypot(m[0] - n[0], m[1] - n[1])), n: CT.n, k: CT.geo.left + (m[0] + n[0]) / 2 / CT.geo.bw }; if (s) s.moved = true; } });
  cv.addEventListener("pointermove", e => { if (!CT.S || !CT.geo) return; const p = loc(e);
    if (at[e.pointerId] == null) { if (e.pointerType === "mouse") read(p); return; } at[e.pointerId] = p; const ids = Object.keys(at);
    if (pinch && ids.length >= 2) { const [m, n] = ids.map(i => at[i]), d = Math.max(20, Math.hypot(m[0] - n[0], m[1] - n[1])), mid = (m[0] + n[0]) / 2; CT.n = clamp(pinch.n * pinch.d / d, 16, N() + ahead()); CT.r = pinch.k + (1 - mid / CT.geo.PW) * CT.n; CT.hover = null; chartRepaint(); return; }
    if (scrub) { read(p); return; } if (!s) return; const dx = p[0] - s.x; if (!s.moved && Math.abs(dx) > 5) { s.moved = true; clearTimeout(timer); CT.hover = CT.pin = null; } if (s.moved) { CT.r = s.r - dx / CT.geo.bw; const t = performance.now(); trail.push([p[0], t]); while (trail.length > 2 && t - trail[0][1] > 90) trail.shift(); chartRepaint(); } });
  const end = e => { if (at[e.pointerId] == null) return; const p = at[e.pointerId]; delete at[e.pointerId]; clearTimeout(timer); const left = Object.keys(at).length;
    if (pinch) { if (left < 2) { pinch = null; const id = Object.keys(at)[0]; s = id ? { x: at[id][0], r: CT.r, moved: true } : null; trail = []; } return; } if (left) return;
    if (scrub) { scrub = false; s = null; return; }
    if (s && s.moved && trail.length > 1) { const m = trail[0], n = trail[trail.length - 1], dt = n[1] - m[1]; if (dt > 12 && performance.now() - n[1] < 60 && !calm()) { CT.vel = clamp(-(n[0] - m[0]) / dt / CT.geo.bw, -4, 4); CT.vt = performance.now(); chartRepaint(); } }
    else if (s && e.type === "pointerup") { const t = performance.now(); if (t - tapT < 320 && Math.abs(p[0] - tapX) < 30) { CT.hover = CT.pin = null; setRange(rangeNow()); tapT = 0; } else { if (e.pointerType === "mouse") { read(p); CT.pin = CT.pin === CT.hover ? null : CT.hover; } else if (CT.hover != null && Math.abs(xToBar(p[0]) - CT.hover) < 2) { CT.hover = null; chartRepaint(); } else read(p); tapT = t; tapX = p[0]; } } s = null; };
  cv.addEventListener("pointerup", end); cv.addEventListener("pointercancel", end); cv.addEventListener("pointerleave", e => { if (e.pointerType === "mouse" && at[e.pointerId] == null) { CT.hover = CT.pin; chartRepaint(); } });
  cv.addEventListener("touchmove", e => { if (scrub || pinch) e.preventDefault(); }, { passive: false }); cv.addEventListener("contextmenu", e => e.preventDefault());
  cv.addEventListener("wheel", e => { if (!CT.S || !CT.geo) return; const side = Math.abs(e.deltaX) > Math.abs(e.deltaY); if (!side && !(e.ctrlKey || e.metaKey || CT.full)) return; e.preventDefault(); CT.goal = null; if (side) CT.r += e.deltaX / CT.geo.bw; else { const p = loc(e), k = CT.geo.left + p[0] / CT.geo.bw; CT.n = clamp(CT.n * Math.exp(e.deltaY * (e.ctrlKey ? .01 : .0022)), 16, N() + ahead()); CT.r = k + (1 - p[0] / CT.geo.PW) * CT.n; } chartRepaint(); }, { passive: false });
  cv.addEventListener("keydown", e => { if (!CT.S) return; const k = e.key, h = CT.hover == null ? N() - 1 : CT.hover; if (k === "ArrowLeft" || k === "ArrowRight") { CT.hover = clamp(h + (k === "ArrowLeft" ? -1 : 1), 0, N() - 1); if (CT.hover < CT.geo.left + 1) CT.r -= 3; if (CT.hover > CT.r - 1) CT.r += 3; } else if (k === "+" || k === "=") CT.n *= .8; else if (k === "-") CT.n *= 1.25; else if (k === "Escape" && CT.hover != null) CT.hover = CT.pin = null; else return; e.preventDefault(); chartRepaint(); });
}
