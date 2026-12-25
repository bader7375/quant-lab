/* ---------- the map: the ground under it, the way back in time, and the facts that are weighed (research/r112) ---------- */
const MP = { k: 0, wx: null, timer: 0, patch: null, vs: "", kin: false, paint: store.get("paint") || "chg", want: 0 };
const SEAL = 20261224;                                                         /* the colours and the sizes were fixed on this day: whatever comes after it is a real test */
const YBACK = 250;                                                             /* how many sessions the map can go back: about a year */
const BANDS = ["Fell to the buy line or lower", "Fell a lot", "Fell", "Fell a little", "Rose a little", "Rose", "Ran far"], THIRDS = ["liked least by the stock model", "in the middle for the stock model", "liked most by the stock model"];
const bandOf = z => { let b = 0; while (b < 6 && z > WT.edges[b]) b++; return b; };
const patchKey = (z, ml, storm) => z == null || (G.mkt !== "us" && ml == null) ? null : (storm ? 1 : 0) + "|" + bandOf(z) + (G.mkt === "us" ? "" : "|" + Math.min(2, Math.floor(ml * 3 + 1e-9)));
const patchAt = k => k && WT[G.mkt].p[k] || null, steady = p => p && p[5] === 1 ? p[0] : null;     /* a number only where every period agreed, and only in a weather that beats luck */
const fades = p => steady(p) != null && p[7] != null && p[7] * p[0] <= 0;      /* painted, but it has given nothing since 2023 */
MEAN.ground[1] = `The map is cut into patches. Each patch is coloured by what happened to the stocks that stood there on past days: did they do better (green) or worse (red) than the average stock over the next 8 weeks? A patch has a colour only where 2004–12, 2013–19 and 2020–26 all agreed. ${WT.sa.luck[2][0]} of the ${WT.sa.luck[2][1]} Saudi patches agree; by pure luck about ${Math.round(WT.sa.luck[2][2])} would. The better test: colours drawn at the end of 2019 were right again in ${WT.sa.drawn[1]} of ${WT.sa.drawn[0]} patches in 2020–26. A number with a question mark has not worked since 2023.`;
const fadeSay = () => Object.entries(WT[G.mkt].p).some(([k, p]) => k[0] === (stormOn() ? "1" : "0") && fades(p)) ? `<p class="note" style="margin:0 0 8px">A number with ? has not worked since 2023.</p>` : "";
const bareSay = () => { const L = WT[G.mkt].luck[stormOn() ? 1 : 0]; return Object.entries(WT[G.mkt].p).some(([k, p]) => k[0] === (stormOn() ? "1" : "0") && p[5] === 1) ? "" : `No colours: ${stormOn() ? "in storms" : "on normal days"} ${L[0]} of ${L[1]} patches agreed, and luck alone gives about ${Math.round(L[2])}.`; };

/* the names people say, for tight places: the exchange's own short names */
const SAY = { 2222: "Aramco", 1120: "Al Rajhi", 1211: "Maaden", 1180: "SNB", 7010: "stc", 2010: "SABIC", 2082: "ACWA Power", 6015: "Americana", 1010: "Riyad Bank", 4013: "Al Habib", 5110: "Saudi Energy", 1060: "SAB", 1150: "Alinma", 2020: "SABIC Agri", 7203: "Elm", 7020: "Mobily", 4280: "Kingdom", 1050: "BSF", 1080: "ANB", 2280: "Almarai", 4030: "Bahri", 1140: "Albilad", 2380: "Petro Rabigh", 7202: "solutions", 8210: "Bupa", 4325: "Umm Al Qura", 4300: "Dar Al Arkan", 4250: "Jabal Omar", 4190: "Jarir", 2382: "ADES", 2223: "Luberef", 2290: "Yansab", 1030: "SAIB", 4142: "Riyadh Cables", 8010: "Tawuniya", 1020: "Aljazira", 4263: "SAL", 4100: "Makkah", 1111: "Tadawul", 2083: "Marafiq", 4164: "Nahdi", 8313: "Rasan", 4002: "Mouwasat", 4200: "Aldrees", 8230: "Al Rajhi Takaful", 1212: "Astra", 7200: "MIS", 2310: "Sipchem", 2381: "Arabian Drilling", 4015: "Jamjoom", 7030: "Zain", 2250: "SIIG", 2350: "Kayan", 4264: "flynas", 2050: "Savola", 2270: "Sadafco", 2330: "Advanced", 4321: "Cenomi Centers", 4004: "Dallah", 4020: "Alakaria", 4003: "eXtra", 4084: "Derayah", 1322: "Amak", 1810: "Seera", 2230: "Saudi Chemical", 3040: "Qassim Cement", 2080: "Gasco", 2060: "Tasnee", 4005: "Care", 6004: "Catrion", 8200: "Saudi Re", 6050: "Fisheries", 1830: "Leejam", 3020: "Yamama", 4031: "SGS", 6010: "Nadec", 4150: "Arriyadh", 4210: "SRMG", 4001: "Al-Othaim", 2320: "Al-Babtain", 4162: "Almunajem", 4007: "Al Hammadi", 4322: "Retal", 2190: "Sisco", 2070: "Spimaco", 4260: "Budget Saudi", 2081: "Alkhorayef", 7040: "GO Telecom", 4071: "Al Arabia", 4050: "Sasco", 8030: "Medgulf", 2040: "Saudi Ceramic", 3060: "Yanbu Cement" };
const shortName = (sym, n = 2) => G.mkt === "us" ? sym : SAY[sym] || nameOf(sym).split(" ").slice(0, n).join(" ");

/* every price file of a market, for the way back and for the facts */
const chunksOf = mk => { const d = X(mk); return d && d.chart && d.chart.index ? [...new Set(Object.values(d.chart.index))] : []; };
const allIn = mk => { const L = chunksOf(mk); return L.length > 0 && !!G.M[mk] && L.every(n => G.C[mk][n]); };
const loadAll = mk => Promise.all([loadMarket(mk)].concat(chunksOf(mk).map(n => loadChunk(n, mk)))).then(() => allIn(mk));

/* the day the map shows */
const dayIx = () => { const m = G.M[G.mkt]; return m ? m.d.length - 1 - MP.k : null; };
const msThen = () => { const m = G.M[G.mkt]; return MP.k && m ? m.ms[dayIx()] : ((X() || {}).weather || {}).ms; };
const stormThen = () => wxOf(msThen()) >= 2, stormOn = () => MP.wx == null ? stormThen() : MP.wx === 1;
const thenOf = r => { if (!MP.k) return { z: r.z, ml: r.ml }; const s = stockNow(r.sym, G.mkt), i = dayIx(); return s && i >= 0 ? { z: s.z[i], ml: s.ml && s.ml[i] != null ? s.ml[i] / 100 : null } : { z: null, ml: null }; };
/* what came next: bought at the next open, sold at the open 40 sessions later or at the last close so far, after costs */
const openAt = (s, i) => { if (ok(s.o[i]) && s.o[i] > 0) return s.o[i]; for (let j = i; j >= 0; j--) if (ok(s.c[j])) return s.c[j]; return null; };      /* no trade that day: the last price known, as in the research */
function nextOf(sym) { const s = stockNow(sym, G.mkt), i = dayIx(); if (!s || i == null || i + 1 >= s.c.length) return null; const a = openAt(s, i + 1), e = i + 41, b = e < s.c.length ? openAt(s, e) : [...s.c].reverse().find(ok); return a && b ? b / a * .998 / 1.002 - 1 : null; }
const groundPatch = r => patchAt(patchKey(r.z, r.ml, wxOf((X().weather || {}).ms) >= 2));
const groundNow = r => { const m = G.mkt, k = patchKey(r.z, r.ml, wxOf((X(m).weather || {}).ms) >= 2); return steady(patchAt(k)); };

/* ---------- the facts: worked out here from the daily documents by the recipes of research/r112/lib112.py ---------- */
const FACT = { model: "The stock model", high: "Near its one-year high", family: "Its sector is rising", raised: "Raised its dividend", steadyprice: "A calm price", pays: "Pays dividends" }, FK = Object.keys(FACT);
const avg = L => L.length ? L.reduce((a, b) => a + b, 0) / L.length : null, daynum = v => Date.UTC(Math.floor(v / 1e4), Math.floor(v / 100) % 100 - 1, v % 100) / 864e5;
function priceFacts(at) {                                                     /* at = a session's place in the files (nothing after it is read); left out = today */
  const o = { asof: G.D.asof, high: {}, family: {}, steadyprice: {}, young: {} }, sec = {}, m = {};
  G.D.scan.forEach(r => { sec[r.sym] = r.sec; const s = stockNow(r.sym, "sa"), c = s && s.c && (at == null ? s.c : s.c.slice(0, at + 1)); if (!c) return; const n = c.length, now = c[n - 1], y = c.slice(-250).filter(ok);
    if (ok(now) && y.length >= 120) o.high[r.sym] = now / Math.max(...y);
    const mv = []; for (let i = Math.max(1, n - 250); i < n; i++) if (ok(c[i]) && ok(c[i - 1])) mv.push(clamp(Math.log(c[i] / c[i - 1]), -.25, .25));
    if (mv.length >= 120) { const a = avg(mv); o.steadyprice[r.sym] = Math.sqrt(mv.reduce((t, v) => t + (v - a) * (v - a), 0) / (mv.length - 1)); }
    const f = c.slice(); for (let i = 1; i < n; i++) if (!ok(f[i])) f[i] = f[i - 1]; if (c.filter(ok).length > 120 && ok(f[n - 121]) && ok(f[n - 1])) m[r.sym] = Math.log(f[n - 1] / f[n - 121]);
    const b = c.findIndex(ok); if (b > 0) o.young[r.sym] = G.M.sa.d[b]; });
  const all = avg(Object.values(m)); for (const s in sec) { const q = Object.keys(sec).filter(t => t !== s && sec[t] === sec[s] && m[t] != null).map(t => m[t]); if (q.length >= 3) o.family[s] = avg(q) - all; }
  return o;
}
/* the last dividend against the one a year before: 1 raised or started, -1 cut or stopped, 0 the same */
function dividendOf(sym, today) {
  const a = (G.fin.divs || {})[sym] || [], x = [], v = []; for (let i = 0; i + 1 < a.length; i += 2) if (a[i + 1] > 0 && daynum(a[i]) <= today) { x.push(daynum(a[i])); v.push(a[i + 1]); }
  const n = x.length - 1; if (n < 0) return { pays: 0, st: 0, say: "no dividend in three years" };
  const age = today - x[n], pays = age < 400 ? 1 : 0, y = x.slice(0, n).map((d, i) => [Math.abs(x[n] - d - 365), i]).filter(q => q[0] <= 45).sort((p, q) => p[0] - q[0])[0]; let st = 0, say = "the same as a year before";
  if (y) { const g = v[n] / v[y[1]] - 1; st = g > .02 ? 1 : g < -.02 ? -1 : 0; say = st ? (st > 0 ? "raised by " : "cut by ") + pct(Math.abs(g), 0, false) + " against a year before" : say; }
  else if (!x.slice(0, n).some(d => x[n] - d <= 410)) { st = 1; say = "started paying again"; } else say = "too new to compare";
  if (age > 400) { st = age <= 800 ? -1 : 0; say = st ? "stopped paying" : "no dividend in over two years"; }
  return { pays, st, say };
}
/* a stock's place among today's stocks, 0 to 1; unknown = the middle */
function places(L, val) { const v = L.map(s => val[s]).filter(ok).sort((a, b) => a - b), n = v.length, o = {}; L.forEach(s => { const x = val[s]; if (!ok(x) || !n) { o[s] = null; return; } let lo = 0, hi = 0; for (const q of v) { if (q < x) lo++; else if (q === x) hi++; } o[s] = (lo + (hi + 1) / 2 - .5) / n; }); return o; }
/* every fact of a list of stocks on day t, as places from 0 to 1 */
function placed(list, mlOf, P, t) {
  const L = list.map(r => r.sym), V = { model: {}, high: P.high, family: P.family, raised: {}, steadyprice: {}, pays: {} }, dv = {};
  list.forEach(r => { V.model[r.sym] = mlOf(r); if (P.steadyprice[r.sym] != null) V.steadyprice[r.sym] = -P.steadyprice[r.sym]; const y = P.young[r.sym]; if (y && t < daynum(y) + 400) return; const d = dv[r.sym] = dividendOf(r.sym, t); V.raised[r.sym] = d.st; V.pays[r.sym] = d.pays; });
  const at = {}, gap = {}; for (const k of FK) { at[k] = places(L, V[k]); const u = [...new Set(L.map(s => V[k][s]).filter(ok))].sort((a, b) => a - b); const of = x => at[k][L.find(s => V[k][s] === x)]; gap[k] = u.length > 1 && u.length <= 3 ? of(u[u.length - 1]) - of(u[0]) : 2 / 3; }
  return { V, at, gap, dv };
}
function facts112() {
  const D = G.D; if (!D || !G.fin) return null; if (G.WF && G.WF.asof === D.asof) return G.WF;
  let P = null; try { P = JSON.parse(store.get("wf") || "null"); } catch (e) { P = null; }
  if (!P || P.v !== 1 || P.asof !== D.asof) { if (!allIn("sa") || iso(new Date(daynum(G.M.sa.d[G.M.sa.d.length - 1]) * 864e5)) !== D.asof) return null; P = Object.assign({ v: 1 }, priceFacts()); store.set("wf", JSON.stringify(P)); }
  const F = placed(D.scan, r => r.ml, P, daynum(+D.asof.replace(/-/g, "")));
  return G.WF = Object.assign({ asof: D.asof, vol: P.steadyprice }, F);
}
/* what each fact weighs for one stock, in points over 8 weeks: how far it stands from the average stock, times what the gap was worth in 2020–26 */
function weighs(sym, storm) { const F = facts112(); if (!F) return null; const W = storm ? WT.sizeStorm : WT.size, o = {}; FK.forEach(k => { const p = F.at[k][sym]; o[k] = W[k] == null ? null : p == null ? 0 : W[k] * (p - .5) / F.gap[k]; }); return o; }
function sayFact(k, sym) {
  const F = facts112(), r = scanRow(sym, "sa") || {}, v = F && F.V[k][sym]; if (!F) return "";
  if (k === "model") return r.ml == null ? "no score" : "score " + Math.round(100 * r.ml) + " of 100";
  if (k === "high") return v == null ? "too new to say" : v > .9995 ? "at its highest close of a year" : pct(1 - v, 0, false) + " below its highest close of a year";
  if (k === "family") { if (v == null) return "too few stocks in its sector"; const x = 100 * v; return (r.sec || "its sector") + ": " + (Math.abs(x) < .5 ? "level with the market" : Math.abs(x).toFixed(0) + (Math.abs(x) < 1.5 ? " point " : " points ") + (x > 0 ? "ahead of" : "behind") + " the market") + " in 6 months"; }
  if (k === "raised") return F.dv[sym] ? "last dividend: " + F.dv[sym].say : "too new to say";
  if (k === "steadyprice") return F.vol[sym] == null ? "too new to say" : "moves about " + pct(F.vol[sym], 1, false) + " on a normal day";
  const f = G.fin.by[sym] || {}; return v == null ? "too new to say" : v ? (f.dy ? "paid " + pct(f.dy, 1, false) + " of its price in 12 months" : "paid in the last 13 months") : "nothing in the last 13 months";
}
/* the ten stocks that moved most like each one, day by day, over the 250 sessions to the end of last month */
function alikes() {
  if (G.AL && G.AL.asof === G.D.asof) return G.AL; if (!allIn("sa")) return null; const m = G.M.sa, n = m.d.length, mo = i => Math.floor(m.d[i] / 100); let e = n - 1; while (e > 250 && mo(e) === mo(n - 1)) e--;
  const R = {}, at = {}; G.D.scan.forEach(r => { const c = (stockNow(r.sym, "sa") || {}).c; if (!c) return; const v = []; for (let i = e - 249; i <= e; i++) v.push(i > 0 && ok(c[i]) && ok(c[i - 1]) ? clamp(Math.log(c[i] / c[i - 1]), -.25, .25) : null); const k = v.filter(ok); if (k.length < 200) return; const mu = avg(k), w = v.map(q => q == null ? 0 : q - mu), f = Math.sqrt(w.reduce((t, q) => t + q * q, 0)) + 1e-12; R[r.sym] = w.map(q => q / f); });
  const S = Object.keys(R); S.forEach(a => { at[a] = S.filter(b => b !== a).map(b => { let t = 0; const x = R[a], y = R[b]; for (let i = 0; i < x.length; i++) t += x[i] * y[i]; return [t, b]; }).sort((p, q) => q[0] - p[0]).slice(0, 10).map(q => q[1]); });
  return G.AL = { asof: G.D.asof, to: m.d[e], at };
}
const move5 = sym => { const c = (stockNow(sym, "sa") || {}).c; if (!c) return null; const a = c[c.length - 6], b = c[c.length - 1]; return a && b ? b / a - 1 : null; };

/* the lenses: light up the stocks that carry one fact */
const topThird = k => r => { const F = facts112(), p = F && F.at[k][r.sym]; return p != null && p >= 2 / 3; };
const LENS = { good: ["Good ground", r => groundNow(r) > 0 && !fades(groundPatch(r))], high: ["Near its high", topThird("high")], family: ["Rising sector", topThird("family")], raised: ["Raised dividend", r => { const F = facts112(); return !!F && F.V.raised[r.sym] === 1; }], pays: ["Pays dividends", r => { const F = facts112(); return !!F && F.V.pays[r.sym] === 1; }], steadyprice: ["Calm price", topThird("steadyprice")] };
function lensSay() {
  if (G.mkt === "us") return LENS[ST.filt] ? usLens() : "";
  const k = ST.filt, n = rowsNow().length, L = LENS[k]; if (!L) return ""; if (k === "good") { const w = wxOf((X().weather || {}).ms) >= 2; return n ? `${ways(n, "stock")} on ground that beat the average stock after past ${w ? "storms" : "normal days"}, also since 2023.` : "No stock stands on good ground today."; }
  if (!facts112()) return "Weighing the stocks…"; const i = WT.ideas.find(q => q.k === k), top = k === "raised" ? "Raisers against cutters" : k === "pays" ? "Payers against the rest" : "The top third against the bottom third";
  return `${ways(n, "stock")} lit. ${top}, on normal days: <b>+${num(i.sa[1])} points</b> in 8 weeks (2020–26), +${num(i.sa[0])} before 2020. In storms it changed sides, so it is no reason to buy in one.`;
}

/* ---------- the map ---------- */
FIG.map = (el, W) => {
  if (G.mkt === "us") { FIG.usmap(el, W); return; }
  const d = X(), us = G.mkt === "us", H = W < 560 ? 424 : 520, L = us ? 2 : 30, R = W - 2, T = 4, B = H - 38, lo = -3.45, hi = 3.1, x = v => L + (clamp(v, lo + .08, hi - .08) - lo) / (hi - lo) * (R - L), y = m => B - 7 - m * (B - T - 14), line = lineNow(), storm = stormOn(), own = heldNow(), G_ = WT[G.mkt].p;
  const all = (d.scan || []).filter(r => r.z != null), lit = {}, sel = ST.sel[G.mkt], past = MP.k > 0, A = MP.kin && !us && !past && !MP.patch ? alikes() : null, kin = A && A.at[sel] || null; if (kin) kin.concat(sel).forEach(s => { lit[s] = 1; }); else rowsNow().forEach(r => { lit[r.sym] = 1; }); const E = [lo].concat(WT.edges, [hi]);
  /* the stocks, on the day shown */
  let P = all.map(r => ({ r, at: thenOf(r) })).filter(p => p.at.z != null && (us || p.at.ml != null));
  if (us) { const col = {}; P.sort((a, b) => a.at.z - b.at.z).forEach(p => { const k = Math.round(x(p.at.z) / 11), n = col[k] = (col[k] || 0) + 1; p.x = x(p.at.z); p.y = clamp((T + B) / 2 + (n % 2 ? 1 : -1) * Math.floor(n / 2) * 12, T + 6, B - 6); }); } else P.forEach(p => { p.x = x(p.at.z); p.y = y(p.at.ml); });
  let mean = null; if (past) { P.forEach(p => { p.nx = nextOf(p.r.sym); }); mean = avg(P.map(p => p.nx).filter(ok)); }
  const near = p => { const r = p.r; return !past && passes(r) && ((needOf(r) != null && needOf(r) > -.05 && r.z > line) || r.z <= line); };
  const key = p => own[p.r.sym] && !past ? 3 : near(p) ? 2 : 1, col = p => past ? (p.nx == null ? "var(--mut)" : p.nx >= mean ? "var(--up)" : "var(--dn)") : key(p) === 3 ? "var(--pet)" : key(p) === 2 ? "var(--och)" : "var(--mut)";
  /* the ground: a colour only where all three periods agreed */
  const cell = (b, t, k) => { const p = G_[k], v = steady(p), x0 = x(E[b] + (b ? 0 : -9)) - (b ? 0 : x(lo) - L), x1 = b === 6 ? R : x(E[b + 1]), y0 = us || t === 2 ? T : y((t + 1) / 3), y1 = us || !t ? B : y(t / 3), w = x1 - x0 - 2, h = y1 - y0 - 2; return `<rect data-p="${k}" x="${f1(x0 + 1)}" y="${f1(y0 + 1)}" width="${f1(w)}" height="${f1(h)}" rx="7" fill="${v == null ? "var(--surf)" : v > 0 ? "var(--up)" : "var(--dn)"}" fill-opacity="${v == null ? .75 : (.1 + .3 * Math.min(1, Math.abs(v) / 4.5)).toFixed(2)}"/>` ; };
  const tag = (b, t, k) => { const v = steady(G_[k]); if (v == null) return ""; const x0 = b ? x(E[b]) : L, x1 = b === 6 ? R : x(E[b + 1]); return `<text x="${f1((x0 + x1) / 2)}" y="${f1((us || t === 2 ? T : y((t + 1) / 3)) + 17)}" text-anchor="middle" class="gn" style="fill:var(--${v > 0 ? "upink" : "dnink"})">${v > 0 ? "+" : "−"}${Math.abs(v).toFixed(1)}${fades(G_[k]) ? "?" : ""}</text>`; };
  let g = "", gt = ""; for (let b = 0; b < 7; b++) for (let t = 0; t < (us ? 1 : 3); t++) { const k = (storm ? 1 : 0) + "|" + b + (us ? "" : "|" + t); g += cell(b, t, k); gt += tag(b, t, k); }
  const s0 = P.find(p => p.r.sym === sel), hot = MP.patch || (s0 ? patchKey(s0.at.z, s0.at.ml, storm) : null);
  /* the plan's corner, the axis words */
  const cx = x(line), corner = `<path d="M${f1(cx)} ${T}V${f1(us ? B : y(.5))}${us ? "" : "H" + L}" fill="none" stroke="var(--pet)" stroke-width="2" stroke-dasharray="6 4"/>` + txt(L + 8, us ? B - 24 : y(.5) - 26, "Buy", { c: "strong halo" }) + txt(L + 8, us ? B - 8 : y(.5) - 10, "corner", { c: "strong halo" });
  const axis = (us ? "" : [0, .5, 1].map(v => txt(L - 6, y(v) + (v === 1 ? 6 : 4), String(100 * v), { a: "end" })).join("")) + txt(L, H - 6, "◂ fell too far") + txt(x(0), H - 6, "normal", { a: "middle" }) + txt(R, H - 6, "ran too far ▸", { a: "end" }) + txt(cx, H - 21, num(line, us ? 1 : 2), { a: "middle", c: "ink2" });
  /* the picked stock and the ten that move like it, joined by lines */
  const web = kin && s0 ? P.filter(p => kin.includes(p.r.sym)).map(p => `<path d="M${f1(s0.x)} ${f1(s0.y)}L${f1(p.x)} ${f1(p.y)}" stroke="var(--ink2)" stroke-width="1.400" opacity=".7"/>`).join("") : "";
  /* where the picked stock stood one, two, three and four weeks earlier */
  let tr = web; if (!us && s0 && !web) { const s = stockNow(sel, "sa"), m = G.M.sa; if (s && m) { const i1 = m.d.length - 1 - MP.k, q = [20, 15, 10, 5].map(n => i1 - n).filter(i => i >= 0 && s.z[i] != null && s.ml[i] != null).map(i => [x(s.z[i]), y(s.ml[i] / 100)]).concat([[s0.x, s0.y]]); tr = q.slice(1).map((p, i) => `<path d="M${f1(q[i][0])} ${f1(q[i][1])}L${f1(p[0])} ${f1(p[1])}" stroke="var(--ink)" stroke-width="2.200" stroke-linecap="round" opacity="${(.2 + .55 * (i + 1) / q.length).toFixed(2)}"/>`).join("") + q.slice(0, -1).map((p, i) => `<circle cx="${f1(p[0])}" cy="${f1(p[1])}" r="${2.4 + .35 * i}" fill="var(--ink)" stroke="var(--bg)" stroke-width="1" opacity="${(.35 + .15 * i).toFixed(2)}"/>`).join(""); } }
  const dot = p => { const k = key(p), s = p.r.sym === sel ? 8.5 : k === 1 ? 4.6 : 6.5, c = col(p), on = lit[p.r.sym], ring = p.r.sym === sel ? false : past ? p.nx != null && p.nx < mean : p.r.loss; return `<circle class="md" data-s="${esc(p.r.sym)}" r="${s}" style="transform:translate(${f1(p.x)}px,${f1(p.y)}px)" fill="${ring ? "var(--bg)" : c}" stroke="${p.r.sym === sel ? "var(--ink)" : ring ? c : "var(--bg)"}" stroke-width="${p.r.sym === sel ? 2.5 : ring ? 1.8 : 1.4}" opacity="${on ? (k === 1 && !past ? .8 : 1) : .14}"/>`; };
  /* names: beside, above or below the dot, never over a number, another name or a named dot */
  const lab = [], block = []; for (let i = 0; i < 7; i++) for (let t = 0; t < (us ? 1 : 3); t++) if (steady(G_[(storm ? 1 : 0) + "|" + i + (us ? "" : "|" + t)]) != null) block.push({ cx: ((i ? x(E[i]) : L) + (i === 6 ? R : x(E[i + 1]))) / 2, y: (us || t === 2 ? T : y((t + 1) / 3)) + 17, w: 34 });
  block.push({ cx: L + 32, y: us ? B - 24 : y(.5) - 26, w: 50 }, { cx: L + 32, y: us ? B - 8 : y(.5) - 10, w: 50 });
  const named = (s0 ? [s0] : []).concat(P.filter(p => p !== s0 && lit[p.r.sym] && (kin || key(p) > 1 || (past && own[p.r.sym]))).sort((a, b) => key(b) - key(a)).slice(0, kin ? 10 : W < 560 ? 5 : 11));
  const put = (p, s, off, must) => { const w = s.length * 7.3 + 8, at = (dx, dy, a) => ({ x: p.x + dx, y: p.y + 4.5 + dy, a, s, w, cx: p.x + dx + (a === "start" ? w / 2 : a === "end" ? -w / 2 : 0) }), bad = q => q.cx - w / 2 < L - 2 || q.cx + w / 2 > R + 2 || q.y < T + 12 || q.y > B - 3 || lab.concat(block).some(o => Math.abs(o.y - q.y) < 15 && Math.abs(o.cx - q.cx) < (o.w + w) / 2) || named.some(o => o !== p && Math.abs(o.x - q.cx) < w / 2 + 4 && Math.abs(o.y - q.y + 4.5) < 11);
    const C = [at(off, 0, "start"), at(-off, 0, "end"), at(off - 3, 13, "start"), at(off - 3, -13, "start"), at(3 - off, 13, "end"), at(3 - off, -13, "end"), at(0, off + 11, "middle"), at(0, -off - 7, "middle")], q = C.find(c => !bad(c)); if (q) lab.push(q); else if (must) { const c = C.find(c => c.cx - w / 2 >= L - 2 && c.cx + w / 2 <= R + 2) || C[0]; c.y = clamp(c.y, T + 12, B - 4); lab.push(c); } };
  named.forEach(p => put(p, shortName(p.r.sym), p === s0 ? 13 : 10, p === s0 || (!kin && key(p) === 3)));
  const o = P.filter(p => p !== s0).sort((a, b) => (lit[a.r.sym] ? 1 : 0) - (lit[b.r.sym] ? 1 : 0) || key(a) - key(b)).concat(s0 || []);
  const kept = el._map === G.mkt + W && $("svg", el), html = [g + (hot ? `<rect class="hot" x="0" y="0" width="0" height="0"/>` : ""), corner + axis, tr];
  if (kept) { $$(".mg,.ma,.mt", kept).forEach((n, i) => { n.innerHTML = html[i]; }); const have = {}; $$(".md", kept).forEach(c => { have[c.dataset.s] = c; }); const box = $(".mdots", kept); o.forEach(p => { const c = have[p.r.sym]; if (!c) { box.insertAdjacentHTML("beforeend", dot(p)); return; } const t = document.createElementNS("http://www.w3.org/2000/svg", "g"); t.innerHTML = dot(p); const n = t.firstChild; for (const a of ["r", "fill", "stroke", "stroke-width", "opacity"]) c.setAttribute(a, n.getAttribute(a)); c.style.transform = n.style.transform; delete have[p.r.sym]; if (!MP.timer && box.lastChild !== c) box.append(c); }); Object.values(have).forEach(c => c.remove()); $(".ml", kept).innerHTML = gt + lab.map(q => txt(q.x, q.y, q.s, { a: q.a, c: "strong halo" })).join(""); }
  else { el.innerHTML = svg(W, H, `<g class="mg">${html[0]}</g><g class="ma">${html[1]}</g><g class="mt">${html[2]}</g><g class="mdots">${o.map(dot).join("")}</g><g class="ml">${gt}${lab.map(q => txt(q.x, q.y, q.s, { a: q.a, c: "strong halo" })).join("")}</g>`, us ? "Every stock by its stretch, on ground coloured by what usually came next" : "Every stock by its stretch and its stock model score, on ground coloured by what usually came next"); el._map = G.mkt + W; }
  const s = $("svg", el), h = hot && $(`rect[data-p="${hot}"]`, s), f = $(".hot", s); if (h && f) { for (const a of ["x", "y", "width", "height"]) f.setAttribute(a, h.getAttribute(a)); }
  el._pts = P.filter(p => lit[p.r.sym]); el._W = W; if (kept) return;
  s.style.cursor = "pointer"; const find = (e, reach) => { const b = s.getBoundingClientRect(), k = el._W / b.width, mx = (e.clientX - b.left) * k, my = (e.clientY - b.top) * k; let best = null, bd = reach; el._pts.forEach(p => { const q = Math.hypot(p.x - mx, p.y - my); if (q < bd) { bd = q; best = p; } }); return best; };
  s.addEventListener("click", e => { const p = find(e, 20); if (p) { MP.patch = null; choose(p.r.sym); } else { const c = e.target.closest("[data-p]") || document.elementsFromPoint(e.clientX, e.clientY).find(n => n.dataset && n.dataset.p); if (c) { MP.patch = c.dataset.p; mapAgain(); } } });
  s.addEventListener("pointermove", e => { if (e.pointerType !== "mouse" || MP.timer) return; const p = find(e, 12); if (!p) { untip(); return; } const b = s.getBoundingClientRect(), k = b.width / el._W; tip(`<b>${esc(us ? tidy(p.r.name) : nameOf(p.r.sym))}</b><br>stretch ${num(p.at.z, 2)}${us ? "" : " · model " + Math.round(100 * p.at.ml)}${past && p.nx != null ? "<br>next: " + pct(p.nx) : ""}`, b.left + p.x * k, b.top + p.y * k - 4); });
  s.addEventListener("pointerleave", untip);
};
/* a stock is picked: draw its way here, its ground and its scale */
function choose(sym) { ST.sel[G.mkt] = sym; if (G.mkt === "us") UM.hand = 1; mapAgain(); loadStock(sym, G.mkt).then(() => { if (G.view === "stocks" && ST.sel[G.mkt] === sym && !MP.k) redraw("map"); }); }
function cardAgain() { const s = $("#mstrip"); if (s) s.innerHTML = strip(); for (const [q, f] of [["#picked", picked], ["#picked2", weighed]]) { const c = $(q); if (c) { c.innerHTML = f(); mountFigs(c); } } }
function mapAgain() { redraw("map", "blocks"); cardAgain(); sayAgain(); }
function sayAgain() { const u = $("#ustop"), l = $("#lens"); if (u) { u.innerHTML = usTop(); if (l && !l.hidden) l.innerHTML = lensSay(); } const t = $("#mtsay"); if (t) { t.innerHTML = timeSay(); t.classList.toggle("past", MP.k > 0); } const w = $("#mwx"); if (w) w.innerHTML = wxSeg(); const k = $("#mkey"); if (k) k.innerHTML = mapKey(); }

/* ---------- the way back in time ---------- */
const wxSeg = () => { if (G.mkt === "us") return usSeg(); const st = stormThen(), when = MP.k ? "that day" : "today"; return seg("mwx", [["1", st ? "Storm, " + when : "In a storm"], ["0", st ? "On normal days" : "Normal, " + when]], stormOn() ? "1" : "0", "The ground in which weather", true) + (bareSay() ? `<p class="note" style="margin:0 0 10px">${bareSay()}</p>` : ""); };
const sw = (c, w) => `<span class="sw"><i style="background:color-mix(in oklab,var(--${c}) 38%,var(--bg))"></i>${w}</span>`, GKEY = `${sw("up", "better")}, ${sw("dn", "worse")} or <span class="sw"><i style="background:var(--surf2)"></i>no steady answer</span>`;
/* the last gate of the live plan: in a storm it also needs a positive market model */
const waits = () => G.mkt === "sa" && !MP.k && wxOf(X().weather.ms) >= 2 && !X().weather.pm_ok;
const waitSay = () => waits() ? `<p class="note" style="margin:0 0 8px"><b>The market model is negative today, so your plan waits, even in the buy corner.</b></p>` : "";
const mapKey = () => G.mkt === "us" ? usKey() : waitSay() + fadeSay() + legend(MP.k ? [["var(--up)", "beat the average stock after that day", "dt"], ["var(--dn)", "did not", "dt ho"]] : [["var(--pet)", G.mkt === "us" ? "held on paper" : "you hold it", "dt"], ["var(--och)", "near its buy price", "dt"]].concat(G.mkt === "us" ? [] : [["var(--mut)", "losing money", "dt ho"]]));
function timeSay() {
  if (G.mkt === "us") return usTime();
  const us = G.mkt === "us"; if (MP.want && !allIn(G.mkt)) return `<b>Loading the last year…</b><span>Every price of ${us ? "200" : "143"} stocks. A few seconds.</span>`;
  if (!MP.k) return `<b>Today</b><span>Pull the handle to the left to see any day of the last year, and what came next.</span>`;
  const m = G.M[G.mkt], i = dayIx(), dd = ymd(m.d[i]), n = Math.min(40, MP.k - 1), st = stormThen(), P = (X().scan || []).map(r => { const t = thenOf(r), p = patchAt(patchKey(t.z, t.ml, st)); return { v: steady(p), nx: nextOf(r.sym), z: t.z }; }).filter(p => p.z != null && p.nx != null), mean = avg(P.map(p => p.nx)), grp = f => { const q = P.filter(f); return { n: q.length, a: avg(q.map(p => p.nx)), w: q.filter(p => p.nx > mean).length }; }, good = grp(p => p.v > 0), bad = grp(p => p.v < 0);
  const head = `<b>${day(dd)} ${dd.slice(0, 4)}</b><span class="wx" style="--c:var(--w${wxOf(m.ms[i]) || 0})">${WX[wxOf(m.ms[i]) || 0].toLowerCase()}, ${ways(MP.k, "session")} ago</span>`; if (n < 1) return head + `<span>Nothing has followed yet.</span>`;
  const say = (g, nm) => g.n ? `${nm} (${g.n}): <b class="${tone(g.a)}">${pct(g.a)}</b>, ${g.w} of ${g.n} beat the average` : `${nm}: no stock stood there`;
  return head + `<span>${n === 40 ? "The 8 weeks after it" : "Since then, " + ways(n, "session")}: the average stock made <b class="${tone(mean)}">${pct(mean)}</b> after costs.</span><span>${say(good, "Good ground")}.</span><span>${say(bad, "Poor ground")}.</span><span class="mut">${m.d[i] < SEAL ? "A replay, not a test: these months helped to make the colours." : `A real test: the colours were fixed on ${dfull(ymd(SEAL))}, before this day.`}</span>`;
}
const mapStop = () => { if (MP.timer) { clearInterval(MP.timer); MP.timer = 0; const b = $("#mplay"); if (b) { b.innerHTML = PLAY; b.setAttribute("aria-label", "Play the last six months"); } document.body.classList.remove("mplaying"); } };
function mapTo(k) { MP.k = clamp(k, 0, YBACK); MP.patch = null; MP.wx = null; const s = $("#mt"); if (s && +s.value !== YBACK - MP.k) s.value = YBACK - MP.k; redraw("map"); sayAgain(); if (!MP.timer) cardAgain(); }
/* the prices are read only when somebody asks for the past */
function mapReady(then) { if (allIn(G.mkt)) { then(); return; } const mk = G.mkt; MP.want = 1; const t = $("#mtsay"); if (t) t.innerHTML = timeSay(); loadAll(mk).then(okay => { MP.want = 0; if (G.view !== "stocks" || G.mkt !== mk) return; if (okay) then(); else { const q = $("#mtsay"); if (q) q.innerHTML = `<b>Today</b><span>The older prices could not be loaded. Try again in a moment.</span>`; } }); }
function mapPlay() { if (MP.timer) { mapStop(); mapTo(MP.k); return; } mapReady(() => { let k = MP.k || 125; document.body.classList.add("mplaying"); const b = $("#mplay"); if (b) { b.innerHTML = PAUSE; b.setAttribute("aria-label", "Stop"); } MP.timer = setInterval(() => { if (G.view !== "stocks" || !$("#mt")) { mapStop(); return; } k -= 1; if (k <= 0) { mapStop(); mapTo(0); return; } mapTo(k); }, calm() ? 400 : 110); mapTo(k); }); }
const timeBox = () => `<div class="mtime"><button type="button" class="play" id="mplay" data-mplay aria-label="Play the last six months">${PLAY}</button><div class="slide"><input id="mt" type="range" min="0" max="${YBACK}" step="1" value="${YBACK - MP.k}" aria-label="The day the map shows"></div></div><div id="mtsay" class="mtsay${MP.k ? " past" : ""}">${timeSay()}</div>`;
