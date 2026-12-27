/* ---------- Saudi short on the Stocks page: rules that hold a share for days, not weeks. What to do tomorrow, every trade, and whether it works.
   One visual code everywhere: dashed = on trial, paper money only; solid green = proven; struck through = stopped. Numbers of past trades: 495-ssnumbers.js ---------- */
const SD = Object.assign({ on: 0, tab: "next", cost: .4, per: "all" }, (() => { try { return JSON.parse(store.get("short") || "{}"); } catch (e) { return {}; } })(), { move: null, ev: 0, pos: "", cell: null, all: 0, dot: "" });
const sdKeep = () => store.set("short", JSON.stringify({ on: SD.on, tab: SD.tab, cost: SD.cost, per: SD.per }));
const sdOn = () => G.mkt === "sa" && !!SD.on, sdOff = () => { if (SD.on) { SD.on = 0; sdKeep(); } };
/* the relief rule as fable/strategies_short.py follows it (relief10): up 1.5% or more, a storm in the last 5 sessions, less than 30% under the 1-year high */
const SDR = { key: "relief10", x: .015, look: 5, depth: .3, k: 3, hold: 10, w: .05, need: 30, end: "2027-12-31" };
Object.assign(MEAN, {
  relief: ["Relief rule", "After a storm, the first day on which the average share rises 1.5% or more. The rule buys the three shares that fell the furthest from their normal, at the next open, and sells them ten sessions later."],
  short: ["Short", "Here it means short in time: a few days. You only buy shares and sell them again. Betting on falling prices is a different thing and is not done here."],
  gates: ["The three gates", "Practice: the old years on which a rule may be built. Exam: later years that are opened once, after the rule is fixed. Real life: trades that come after that, followed on paper. Only a rule that is through all three deserves real money."],
  avgshare: ["The average share", "All busy Saudi shares counted equally, so one giant company cannot hide what most shares do."]
});

/* ---------- what the page knows ---------- */
const sdBook = () => book("short", SDR.key), sdRows = () => { const b = sdBook(); return b ? b.rows.filter(r => r[5] === 1) : []; };
const sdHeld = () => { const b = sdBook(), n = b && b.now || {}; return (n.held || []).concat(n.due || []); };
const sdSell = p => addSessions(p.bought, SDR.hold), sdPos = () => { const L = sdHeld(); return L.find(p => p.sym === SD.pos) || L[0] || null; };
/* the last year, evening by evening: how the average share moved, and whether the rule woke up. The book knows its own evenings; before it is loaded the page works them out itself (the same ones, see test_short.py) */
function sdYear() {
  const m = G.M.sa, b = sdBook(); if (!m || !m.d) return null; if (SD.of === m && SD.ob === b) return SD.yr; const n = m.d.length, T = n - 1, o = [], sig = b ? new Set(b.rows.map(r => r[0])) : null;
  const top = t => { let v = 0; for (let i = Math.max(0, t - 249); i <= t; i++) if (m.idx[i] > v) v = m.idx[i]; return v; }, storm = (t, k) => { for (let i = Math.max(0, t - k + 1); i <= t; i++) if (ok(m.ms[i]) && m.ms[i] <= GATE) return true; return false; }, under = t => m.idx[t] / top(t) - 1;
  for (let t = 1; t < n; t++) { const r = m.idx[t] / m.idx[t - 1] - 1; o.push({ d: m.d[t], r, woke: sig ? sig.has(m.d[t]) : r >= SDR.x && storm(t, SDR.look) && under(t) > -SDR.depth }); }
  SD.of = m; SD.ob = b; return SD.yr = { days: o.slice(-250), all: o, storm: storm(T, SDR.look - 1), under: under(T), T };
}
const sdWakes = v => { const y = sdYear(); return !!y && v >= SDR.x - 1e-9 && y.storm && (1 + y.under) * (1 + v) - 1 > -SDR.depth; };
const sdNext = () => { const own = new Set(sdHeld().map(p => p.sym)); return (G.D.scan || []).filter(r => r.z != null && !own.has(r.sym)).sort((a, b) => a.z - b.z).slice(0, SDR.k); };
const sdName = s => { const c = String(s).split("~")[0], n = nameOf(c), k = n === String(s) ? stName(s, "short") : n; return k === c || k === String(s) ? "Share " + c : k; };
const sdWatch = () => { const s = strat("short", SDR.key), P = s && s.periods || {}, k = Object.keys(P).find(x => /^watch/.test(x)); return k ? P[k] : null; };

/* ---------- small pieces ---------- */
function sdRing(kind, k = 0, size = 26) {
  const c = size / 2, r = c - 2.5, L = 2 * Math.PI * r, dash = 'stroke-dasharray="3.5 3.5"';
  return `<svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}" aria-hidden="true">${kind === "pass" ? `<circle cx="${c}" cy="${c}" r="${r + 1}" fill="var(--up)"/><path d="M${c - 5} ${c + .5}l3.5 3.5 6.5-7.5" fill="none" stroke="var(--bg)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>` : kind === "fail" ? `<circle cx="${c}" cy="${c}" r="${r + 1}" fill="var(--dn)"/><path d="M${c - 4.5} ${c - 4.5}l9 9m0-9l-9 9" fill="none" stroke="var(--bg)" stroke-width="2.6" stroke-linecap="round"/>`
    : kind === "seen" ? `<circle cx="${c}" cy="${c}" r="${r}" fill="var(--surf2)" stroke="var(--line2)" stroke-width="2"/><path d="M${c - 5} ${c}h10" stroke="var(--mut)" stroke-width="2.6" stroke-linecap="round"/>` : kind === "none" ? `<circle cx="${c}" cy="${c}" r="${r}" fill="none" stroke="var(--line2)" stroke-width="2" ${dash}/>`
      : `<circle cx="${c}" cy="${c}" r="${r}" fill="none" stroke="var(--och)" stroke-width="2" ${dash}/>${k > 0 ? `<circle cx="${c}" cy="${c}" r="${r}" fill="none" stroke="var(--och)" stroke-width="4" stroke-dasharray="${f1(L * Math.min(1, k))} ${f1(L)}" transform="rotate(-90 ${c} ${c})"/>` : ""}`}</svg>`;
}
/* a finger that slides sideways over a picture; the page still scrolls up and down, and a mere touch while scrolling changes nothing */
function sdFinger(el, at) {
  if (el._f) return; el._f = 1; el.classList.add("sddrag"); let x0 = null, on = false; const go_ = e => at(e.clientX - el.getBoundingClientRect().left);
  el.addEventListener("pointerdown", e => { x0 = e.clientX; on = false; }); el.addEventListener("pointermove", e => { if (x0 == null) return; if (!on && Math.abs(e.clientX - x0) > 4) { on = true; try { el.setPointerCapture(e.pointerId); } catch (_) { /* gone */ } } if (on) go_(e); });
  for (const t of ["pointerup", "pointercancel"]) el.addEventListener(t, () => { x0 = null; }); el.addEventListener("click", go_);
}

/* ---------- picture 1: every evening of the last year is a dot. Move tomorrow's close and see what wakes up ---------- */
const SDW = 4, sdX = (W, m) => 15 + (clamp(m, -SDW, SDW) + SDW) / (2 * SDW) * (W - 30);
FIG.sdwake = (el, W) => {
  const y = sdYear(); if (!y) { el.innerHTML = `<div class="opwait" style="height:170px"></div>`; return; } const n = Math.round((W - 30) / 5.4), w = (W - 30) / n, up = new Array(n).fill(0), bin = r => clamp(Math.floor((100 * r + SDW) / (2 * SDW) * n), 0, n - 1), most = Math.max(...y.days.reduce((h, e) => (h[bin(e.r)]++, h), new Array(n).fill(0))), B = Math.max(118, Math.round(most * w + 12)), H = B + 22, xm = sdX(W, 100 * SD.move), zr = sdX(W, 100 * SDR.x), awake = sdWakes(SD.move);
  let s = `<rect x="${f1(zr)}" y="0" width="${f1(W - zr)}" height="${B}" rx="8" fill="${y.storm ? "var(--ochbg)" : "var(--surf)"}"/>` + txt(W - 10, 20, "Relief rule", { a: "end", c: "strong" }) + txt(W - 10, 38, y.storm ? "wakes up here" : "sleeps: no storm", { a: "end", c: "ink2" });
  s += y.days.slice().sort((a, b) => b.woke - a.woke).map(e => { const c = bin(e.r), k = up[c]++; return `<circle cx="${f1(15 + (c + .5) * w)}" cy="${f1(B - 3 - (k + .5) * w)}" r="${f1(e.woke ? w / 2 + 1 : w / 2 - .4)}" fill="${e.woke ? "var(--och)" : "var(--off,var(--line2))"}"/>`; }).join("");
  s += `<path d="M0 ${B}H${W}" stroke="var(--line2)" stroke-width="1.5"/><path d="M${f1(xm)} 0V${B}" stroke="${awake ? "var(--och)" : "var(--ink)"}" stroke-width="2.4"/>` + [[-4, "−4%", "start"], [-1.5, "−1.5%", "middle"], [0, "0", "middle"], [1.5, "+1.5%", "middle"], [4, "+4%", "end"]].map(([m, t, a]) => txt(m === -4 ? 0 : m === 4 ? W : sdX(W, m), H - 4, t, { a })).join("");
  el.innerHTML = svg(W, H, s, `How the average Saudi share moved on each of the last ${y.days.length} evenings. The rule woke up on ${y.days.filter(d => d.woke).length} of them.`);
};
function sdThen() {
  const v = SD.move, y = sdYear(), d = G.D.day ? day(G.D.day).slice(0, 3) : ""; if (!y) return ""; if (v >= SDR.x - 1e-9) return sdWakes(v) ? `<b>The relief rule wakes up.</b> At the next open it buys, on paper, the three shares on its list.` : `<b>Nothing happens.</b> ${y.storm ? `The market stands more than ${Math.round(100 * SDR.depth)}% under its high of one year. There the rule stays out.` : "The relief rule needs a storm in the last five sessions. There was none."}`;
  return v <= -SDR.x ? `<b>Nothing happens.</b> A rule for big falls was tested too. It failed its exam, so it sleeps for good.` : `<b>Nothing happens.</b> The rule waits for a rise of 1.5% or more after a storm.`;
}

/* ---------- picture 2: the life of a trade. Ten typical past trades on every evening, and yours ---------- */
function sdPath(p) { if (!p) return null; const m = G.M.sa, s = stockNow(p.sym, "sa"); if (!m || !s || !s.c) return null; const a = m.ix[+p.bought.replace(/-/g, "")]; if (a == null) return null; const o = [0]; let last = 0; for (let t = a; t < m.d.length && o.length <= SDR.hold; t++) { if (ok(s.c[t])) last = 100 * (s.c[t] / p.entry - 1); o.push(last); } return o; }
const sdDay = (from, k) => addSessions(from, k), sdEv = () => { const m = sdPath(sdPos()); return clamp(SD.ev || (m && m.length > 1 ? m.length - 1 : sdPos() ? 1 : SDR.hold), 1, SDR.hold); };      /* the evening that is looked at: tonight, until a finger chooses another */
FIG.sdlife = (el, W) => {
  const Lf = SN.life[SDR.key], N = SDR.hold, p = sdPos(), mine = sdPath(p), from = p ? p.bought : G.D.day, H = 268, tT = 8, B = H - 48, lo = -15, hi = 24, y = v => tT + (hi - clamp(v, lo, hi)) / (hi - lo) * (B - tT), L = 38, dates = Array.from({ length: N + 1 }, (_, k) => k ? sdDay(from, k - 1) : from); let gaps = 0; const gapAt = dates.map((d, k) => { if (k > 1 && daysBetween(dates[k - 1], d) > 1) gaps++; return gaps; }), gap = 8, cw = (W - L - gaps * gap) / N, X = k => L + (k - .5) * cw + gapAt[k] * gap, now = mine ? mine.length - 1 : 0, d = sdEv(), r = Math.min(4.2, cw / 6);
  let s = [20, 10, -10].map(v => `<path class="grid" d="M0 ${f1(y(v))}H${W}"/>` + txt(0, y(v) - 5, (v > 0 ? "+" : "−") + Math.abs(v) + "%")).join("") + `<rect x="${f1(X(d) - cw / 2 + 1)}" y="${tT - 6}" width="${f1(cw - 2)}" height="${B - tT + 34}" rx="8" fill="var(--surf)"/><path d="M0 ${f1(y(0))}H${W}" stroke="var(--mut)" stroke-width="1.5"/>` + txt(0, y(0) - 6, "paid", { c: "ink2" });
  for (let k = 1; k <= N; k++) { const on = k === d, Q = Lf.q[k - 1]; put = []; [4, 5, 3, 6, 2, 7, 1, 8, 0, 9].forEach(i => { const yy = y(Q[i]); let dx = 0; for (let q = 0; q < 7; q++) { dx = Math.ceil(q / 2) * (q % 2 ? 1 : -1) * (2 * r + .4); if (!put.some(a => (a[0] - dx) ** 2 + (a[1] - yy) ** 2 < 4 * r * r)) break; } put.push([dx, yy, Q[i]]); }); s += put.map(a => `<circle cx="${f1(X(k) + a[0])}" cy="${f1(a[1])}" r="${f1(r)}" fill="${on ? a[2] > 0 ? "var(--up)" : "var(--dn)" : "var(--line2)"}"/>`).join("") + txt(X(k), B + 20, DOW[utc(dates[k]).getUTCDay()].slice(0, 2), { a: "middle", c: on ? "strong" : k === now ? "ink2" : "" }); }
  if (mine && now) { const P = mine.map((v, k) => [k ? X(k) : L - 6, y(v)]), e = P[now]; s += `<path d="${path(P)}" fill="none" stroke="var(--bg)" stroke-width="6" stroke-linejoin="round"/><path d="${path(P)}" fill="none" stroke="var(--ink)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${f1(e[0])}" cy="${f1(e[1])}" r="7" fill="var(--ink)" stroke="var(--bg)" stroke-width="3"/>`; }
  s += txt(0, H - 8, p ? "bought " + day(p.bought) : "buy " + day(from)) + txt(W, H - 8, (p ? "sell " : "sold ") + day(p ? sdSell(p) : addSessions(from, N)), { a: "end" });
  el.innerHTML = svg(W, H, s, `Where ten typical past trades stood on each of the ${N} evenings${p ? ", and " + sdName(p.sym) + " as a line" : ""}`);
  sdFinger(el, x => { let b = 1, bd = 1e9; for (let k = 1; k <= N; k++) { const q = Math.abs(X(k) - x); if (q < bd) { bd = q; b = k; } } if (b !== sdEv()) { SD.ev = b; redraw("sdlife"); const t = $("#sddaysay"); if (t) t.innerHTML = sdDaySay(); } });
};
function sdDaySay() {
  const Lf = SN.life[SDR.key], p = sdPos(), mine = sdPath(p), k = sdEv(), Q = Lf.q[k - 1], up = Lf.up[k - 1], me = mine && k < mine.length ? mine[k] : null, below = me == null ? 0 : Q.filter(v => v < me).length;
  return `<b class="h">Evening ${k} of ${SDR.hold}, ${day(sdDay(p ? p.bought : G.D.day, k - 1))}</b>` + (me != null ? `It stood at <b class="${tone(me)}">${pct(me / 100)}</b>. That was better than ${below} of 10 past trades${below < 2 ? ": a weak one, but seen before" : below > 8 ? ": a strong one" : ": normal"}.` : `${up} of 100 past trades were up on that evening. The lowest of the ten dots stands at <b class="${tone(Q[0])}">${pct(Q[0] / 100, 0)}</b>, the highest at <b class="up">${pct(Q[9] / 100, 0)}</b>. The worst trade of all: <b class="dn">${pct(Lf.low[k - 1] / 100, 0)}</b>.`);
}

/* ---------- picture 3: all busy shares by how unusual their price is ---------- */
FIG.sdswarm = (el, W) => {
  const R = (G.D.scan || []).filter(r => ok(r.z)), three = new Set(sdNext().map(r => r.sym)), held = new Set(sdHeld().map(p => p.sym)), H = 176, mid = 76, d = 7.4, X = z => 8 + (clamp(z, -3.6, 3.2) + 3.6) / 6.8 * (W - 16), put = [];
  R.slice().sort((a, b) => three.has(b.sym) - three.has(a.sym) || Math.abs(a.z) - Math.abs(b.z)).forEach(r => { const x = X(r.z), near = put.filter(p => Math.abs(p.x - x) < d); let y = mid; for (let i = 0; i < 90; i++) { const o = Math.ceil(i / 2) * (i % 2 ? 1 : -1) * 1.6; if (!near.some(p => (p.x - x) ** 2 + (p.y - mid - o) ** 2 < d * d)) { y = mid + o; break; } } put.push({ x, y, r }); });
  const hit = put.find(p => p.r.sym === SD.dot); let s = `<path d="M${f1(X(0))} 6V${H - 28}" stroke="var(--line2)" stroke-dasharray="4 4"/>` + txt(X(0), H - 32, "normal", { a: "middle", c: "halo" }) + put.map(p => held.has(p.r.sym) ? `<circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="3" fill="var(--bg)" stroke="var(--ink)" stroke-width="2"/>` : `<circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${three.has(p.r.sym) ? 5 : 3.3}" fill="${three.has(p.r.sym) ? "var(--och)" : "var(--line2)"}"/>`).join("");
  if (hit) s += `<circle cx="${f1(hit.x)}" cy="${f1(hit.y)}" r="8" fill="none" stroke="var(--ink)" stroke-width="2.2"/>`; s += txt(0, H - 6, "fell far more than usual") + txt(W, H - 6, "rose more", { a: "end" }); el.innerHTML = svg(W, H, s, `${R.length} busy Saudi shares by how far their price is from normal. Orange: the three on the list.`); const sv = $("svg", el); sv.style.cursor = "pointer";
  sv.addEventListener("click", e => { const b = sv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; let q = null, bd = 900; put.forEach(p => { const v = (p.x - x) ** 2 + (p.y - y) ** 2; if (v < bd) { bd = v; q = p; } }); if (!q) return; SD.dot = q.r.sym; redraw("sdswarm"); const t = $("#sdswarmsay"); if (t) t.innerHTML = sdSwarmSay(); });
};
function sdSwarmSay() { const r = SD.dot && scanRow(SD.dot, "sa"); return r ? `<b>${esc(sdName(r.sym))}</b> stands at ${num(r.z, 1)}. ${r.z <= -2 ? "It fell far more than usual." : r.z < -1 ? "It fell more than usual." : r.z < 1 ? "That is normal." : "It rose more than usual."} <button type="button" class="link opin" data-open="${esc(r.sym)}" data-mk="sa">Open its chart</button>` : `Orange: the three on the list. Rings: held on paper. Tap a dot for its name.`; }

/* ---------- picture 4: the last 13 weeks, one square per evening ---------- */
function sdCells() {
  const m = G.M.sa; if (!m) return null; const T = m.d.length, R = sdRows(), n = 65; let first = T - n; while (first > 0 && utc(ymd(m.d[first])).getUTCDay() !== 0 && first < T - 55) first++; const D = m.d.slice(first), sig = {}, sold = {}, run = {}; R.forEach(r => { (sig[r[0]] = sig[r[0]] || []).push(r); if (r[8]) (sold[r[8]] = sold[r[8]] || []).push(r); D.forEach(d => { if (d >= r[6] && (!r[8] || d < r[8])) (run[d] = run[d] || []).push(r); }); });
  return D.map(d => ({ d, day: utc(ymd(d)), sig: sig[d], sold: sold[d], run: run[d] }));
}
FIG.sdcal = (el, W) => {
  const C = sdCells(); if (!C) { el.innerHTML = ""; return; } const L = 30, w0 = C[0].day.getTime() - C[0].day.getUTCDay() * 864e5, wk = c => Math.floor((c.day.getTime() - w0) / 6048e5), nw = wk(C[C.length - 1]) + 1, c = Math.min(34, (W - L) / nw), z = c - 3, T = 22, H = Math.round(T + 5 * c + 2); let s = "", last = -1, lx = -99;
  C.forEach(a => { const mo = a.day.getUTCMonth(), x = L + wk(a) * c; if (mo !== last) { if (x - lx > 34) { s += txt(x, 13, MON[mo]); lx = x; } last = mo; } }); ["Su", "Mo", "Tu", "We", "Th"].forEach((t, i) => { s += txt(0, T + i * c + z / 2 + 4.5, t); });
  C.forEach((a, i) => { const x = L + wk(a) * c, y = T + a.day.getUTCDay() * c, res = a.sold ? a.sold.reduce((o, r) => o + r[10], 0) / a.sold.length : 0, k = a.sig ? "var(--och)" : a.sold ? res > 0 ? "var(--up)" : "var(--dn)" : a.run ? "color-mix(in srgb,var(--pet) 55%,var(--bg))" : "var(--surf2)"; s += `<rect data-sdcell="${i}" x="${f1(x)}" y="${f1(y)}" width="${f1(z)}" height="${f1(z)}" rx="6" fill="${k}" style="cursor:pointer"/>` + (a.sold && !a.sig ? `<path d="M${f1(x + z / 2 - 4.5)} ${f1(y + z / 2)}h9${res > 0 ? "m-4.5 -4.5v9" : ""}" stroke="var(--bg)" stroke-width="2.4" stroke-linecap="round" pointer-events="none"/>` : "") + (SD.cell === i ? `<rect x="${f1(x - 1)}" y="${f1(y - 1)}" width="${f1(z + 2)}" height="${f1(z + 2)}" rx="7" fill="none" stroke="var(--ink)" stroke-width="2.4" pointer-events="none"/>` : ""); });
  el.innerHTML = svg(W, H, s, "The last 13 weeks, Sunday to Thursday, one square per evening");
};
function sdCellSay() {
  const C = sdCells(), a = C && SD.cell != null ? C[SD.cell] : null; if (!a) return "Tap a square to see what happened that evening."; const names = R => R.map(r => esc(sdName(r[1]))).join(", "), o = [];
  if (a.sold) { const v = a.sold.reduce((q, r) => q + r[10], 0) / a.sold.length; o.push(`Sold at the open: ${names(a.sold)}. ${a.sold.length > 1 ? "On average they" : "It"} ${v >= 0 ? "made" : "lost"} <b class="${tone(v)}">${pct(Math.abs(v), 1, false)}</b> after costs.`); }
  if (a.sig) o.push(`The relief rule woke up. At the next open it bought ${names(a.sig)}.`); if (a.run && !a.sig) o.push(`${ways(a.run.length, "trade")} running.`); return `<b>${day(ymd(a.d))}.</b> ${o.join(" ") || "Quiet. Nothing to buy, nothing to sell."}`;
}

/* ---------- picture 5: every past trade is a dot. Turn up the costs and watch the heap slide to the left ---------- */
const SDP = [["all", "All"], ["2004-12", "2004–12"], ["2013-19", "2013–19"], ["2020-26", "2020–26"], ["2023-26", "since ’23"]];
function sdPast() { const a = sdRows().filter(r => r[10] != null && r[8]), b = book("short", SDR.key + "_old"), o = b ? b.rows.filter(r => r[5] === 1 && r[10] != null && r[8]) : [], [y0, y1] = SD.per === "all" ? [2000, 2099] : SD.per.split("-").map((v, i) => i ? 2000 + +v : +v); return o.filter(r => r[0] < 20130101).concat(a).filter(r => { const y = Math.floor(r[0] / 1e4); return y >= y0 && y <= y1; }); }
FIG.sdpile = (el, W) => {
  const V = sdPast().map(r => 100 * r[10] + .4 - SD.cost); if (!V.length) { el.innerHTML = `<div class="opwait" style="height:200px"></div>`; return; } const lo = -25, hi = 35, n = Math.min(60, Math.floor(W / 5.6)), w = W / n, up = new Array(n).fill(0), bin = v => clamp(Math.floor((v - lo) / (hi - lo) * n), 0, n - 1), h = V.reduce((o, v) => (o[bin(v)]++, o), new Array(n).fill(0)), most = Math.max(...h), wy = Math.min(w, 200 / Math.max(most, 1)), B = Math.round(Math.max(120, most * wy) + 24), H = B + 24, X = v => (v - lo) / (hi - lo) * W, m = V.reduce((a, b) => a + b, 0) / V.length;
  let s = V.slice().sort((a, b) => a - b).map(v => { const c = bin(v), k = up[c]++; return `<circle cx="${f1((c + .5) * w)}" cy="${f1(B - 3 - (k + .5) * wy)}" r="${f1(Math.max(1.4, Math.min(w, wy) / 2 - .4))}" fill="${v > 0 ? "var(--up)" : "var(--dn)"}"/>`; }).join("");
  s += `<path d="M0 ${B}H${W}" stroke="var(--line2)" stroke-width="1.5"/><path d="M${f1(X(0))} 20V${B}" stroke="var(--mut)" stroke-width="1.2" stroke-dasharray="3 3"/><path d="M${f1(X(m))} 18V${B}" stroke="var(--ink)" stroke-width="2.2"/>` + txt(clamp(X(m) + (m >= 0 ? 6 : -6), 90, W - 100), 13, "average " + pct(m / 100), { c: "strong halo", a: m >= 0 ? "start" : "end" }) + [-20, -10, 0, 10, 20, 30].map(v => txt(X(v), H - 5, v ? (v > 0 ? "+" : "−") + Math.abs(v) + "%" : "0", { a: "middle" })).join("");
  el.innerHTML = svg(W, H, s, `${V.length} past trades by result after costs of ${SD.cost.toFixed(1)}%. ${V.filter(v => v > 0).length} won. The average trade: ${pct(m / 100)}.`);
};
function sdPileSay() {
  const V = sdPast().map(r => 100 * r[10] + .4 - SD.cost); if (!V.length) return "Reading the old trades…"; const won = V.filter(v => v > 0).length, m = V.reduce((a, b) => a + b, 0) / V.length, k = Math.round(10 * Math.abs(m));
  return `<b>${won} of ${V.length} trades won,</b> from ${ways(new Set(sdPast().map(r => r[0])).size, "evening")}. With costs of ${SD.cost.toFixed(1)}%, the average trade ${m >= 0 ? "made" : "lost"} ${k ? ways(k, "riyal") : "less than a riyal"} on every 1,000.`;
}

/* ---------- the three views ---------- */
function sdPaper() {
  const b = sdBook(); if (!b) return `<h2 class="sdhero">…</h2><p class="sub">Opening the paper book.</p>`; if (G.D.stale) return `<h2 class="sdhero">Wait.</h2><p class="sub">Tonight’s prices have not arrived. An old signal is worse than none.</p>`;
  const n = b.now || {}, buys = n.buys || [], due = n.due || [], held = n.held || [], open = day(G.D.day), all = held.concat(due), what = buys.length ? `buy ${ways(buys.length, "share")}` : due.length ? `sell ${ways(due.length, "share")}` : held.length ? "keep holding" : "";
  if (!what) return `<h2 class="sdhero">Do nothing.</h2><p class="sdlead">No short-term rule has a signal tonight. The cash stays where it is.</p><div class="sdtrial">${sdRing("trial")}<span><b>On trial, no real money.</b> No short-term rule has passed its exam yet, so this page only plays them on paper. A dashed ring always means: not proven.</span></div>`;
  const next = held.map(sdSell).sort()[0], line = [buys.length ? `At the open on ${open} the rule buys these: ${pct(SDR.w, 0, false)} of the account each, for ten sessions.` : "", due.length ? `At the open on ${open} it sells ${due.map(p => esc(sdName(p.sym))).join(", ")}.` : "", !buys.length && !due.length ? `Nothing to buy and nothing to sell on ${open}. The next sale is on ${day(next)}.` : ""].filter(Boolean).join(" ");
  const row = p => { const k = clamp(p.held, 0, SDR.hold), on = sdPos() && sdPos().sym === p.sym; return `<li><button type="button" class="sdpos" data-sdpos="${esc(p.sym)}" aria-pressed="${on}"><span class="r"><b class="nm">${esc(sdName(p.sym))}</b><b class="big ${tone(p.ret)}">${pct(p.ret)}</b></span><span class="trk"><i style="width:${10 * k}%"></i><b style="left:${10 * k}%"></b></span><span class="ends"><span>evening ${k} of ${SDR.hold}</span><span>sell ${day(sdSell(p))}</span></span></button></li>`; };
  return `<h2 class="sdhero">Do nothing with real money.</h2><div class="sdpaper"><h3>${sdRing("trial")}<span>On paper: ${what}</span></h3><p class="sdlead">${line}</p>${buys.length ? `<ul class="list">${buys.map(p => `<li class="item"><span class="t">${esc(sdName(p.sym))}</span><span class="v"><b>${px(p.close)}</b></span></li>`).join("")}</ul>` : ""}${all.length ? `<ul class="sdposs">${all.map(row).join("")}</ul>` : ""}<p class="note">Why only on paper? No short-term rule has passed its exam yet. A dashed frame always means: not proven.</p></div>`;
}
const sdItem = r => `<li><button type="button" class="srow two" data-open="${esc(r.sym)}" data-mk="sa"><span><span class="t">${esc(sdName(r.sym))}</span><span class="s">${esc(r.sym)} · SAR ${px(r.c)}</span></span><span class="v"><b>${num(r.z, 1)}</b><span class="s">stretch</span></span></button></li>`;
function sdNextView() {
  const y = sdYear(), p = sdPos(), three = sdNext(), n = y ? y.days.filter(d => d.woke).length : 0; if (SD.move == null) SD.move = .004;
  return `<div class="cols two sdtop"><div><p class="mut sdover">Next open: ${day(G.D.day)}, 10:00</p>${sdPaper()}</div>
    <div class="sdbox"><h2>What would wake the rule?</h2><p class="sdif"><b id="sdv">${pct(SD.move)}</b><span>if ${term("avgshare", "the average share")} closes like this on ${day(G.D.day).slice(0, 3)}</span></p><p class="sdthen" id="sdthen">${sdThen()}</p>${fig("sdwake", "Every evening of the last year")}<div class="slide sdslide"><input id="sdm" type="range" min="-4" max="4" step="0.1" value="${(100 * SD.move).toFixed(1)}" aria-label="How the average share closes, in percent"></div><p class="note">Each dot is one evening of the last year. On the ${n} orange ones the ${term("relief", "relief rule")} woke up. Grey dots in its zone: there had been no storm before.</p></div></div>
    <div class="cols two"><div class="sdbox"><h2>${p ? "Is " + esc(sdName(p.sym)) + " normal?" : "The life of a trade"}</h2>${fig("sdlife", "Ten typical past trades on every evening")}<p class="sdday" id="sddaysay">${sdDaySay()}</p><p class="note">In every column: ten typical results out of ${SN.life[SDR.key].n} past trades of this rule since 2004, before costs. Slide your finger over the evenings.</p></div>
    <div class="sdbox"><h2>${p ? "The next three on its list" : "The three on its list"}</h2><p class="sub">The shares that fell the furthest from their normal: the lowest ${term("stretch", "stretch")}. They are bought only on an evening on which the rule wakes up.</p><ul class="list">${three.map(sdItem).join("")}</ul><button type="button" class="link" data-sdall="${SD.all ? 0 : 1}" aria-expanded="${!!SD.all}">${SD.all ? "Hide the other shares" : `See all ${(G.D.scan || []).length} busy shares`}</button>${SD.all ? `${fig("sdswarm", "All busy shares by how unusual their price is")}<p class="note" id="sdswarmsay">${sdSwarmSay()}</p>` : ""}</div></div>`;
}
function sdTradesView() {
  const R = sdRows().filter(r => r[8] && r[10] != null).slice(-12).reverse();
  return `<div class="cols two sdtop"><div><h2>The last 13 weeks</h2>${fig("sdcal", "One square per evening")}${legend([["var(--surf2)", "quiet", "bx"], ["var(--och)", "the rule woke up", "bx"], ["color-mix(in srgb,var(--pet) 55%,var(--bg))", "trades running", "bx"], ["var(--up)", "sold with a gain", "bx"], ["var(--dn)", "sold with a loss", "bx"]])}<p class="sdcellsay" id="sdcellsay">${sdCellSay()}</p></div>
    <div class="sdbox"><h2>The last trades</h2><p class="sub">Results after costs of 0.4%. Before 17 December 2026 they were worked out on past prices. Since then they are followed day by day.</p><ul class="list">${R.map(r => `<li class="item"><span><span class="t">${esc(sdName(r[1]))}</span><br><span class="s">bought ${dshort(ymd(r[6]))}, sold ${dshort(ymd(r[8]))} ${String(r[8]).slice(0, 4)}</span></span><span class="v"><b class="${tone(r[10])}">${pct(r[10])}</b></span></li>`).join("") || `<li class="item"><span class="s">Reading the book…</span></li>`}</ul><a class="link" href="#strategies-short-${SDR.key}">Every trade since 2013, and its film</a></div></div>`;
}
/* the rules on trial and where they stand: [name, state, three gates, words] */
function sdRules() {
  const w = sdWatch(), n = w ? w.closed || 0 : 0, k = new Set(sdRows().filter(r => r[0] >= 20261217).map(r => r[0])).size, ev = k ? ` So far there was ${k === 1 ? "one" : k}.` : "";
  return [["Relief rule, 10 sessions", "trial", [["pass", 0, "Practice", "2004 to 2019"], ["seen", 0, "Exam", "seen before"], ["trial", n / SDR.need, "Real life", `${n} of ${SDR.need} trades`]], `It was chosen after I had seen the exam years, so that exam does not count. Only new trades can prove it. Decision after ${SDR.need} trades, or on ${dfull(SDR.end)}. Three shares bought on one evening rise and fall together: ${SDR.need} trades are only about ${Math.round(SDR.need / SDR.k)} evenings, and that is not many.${ev}`],
    ["Its careful twin: half the size", "trial", [["pass", 0, "Practice", "2004 to 2019"], ["seen", 0, "Exam", "seen before"], ["trial", n / SDR.need, "Real life", "same evenings"]], "The same trades at half the size, and none while the market stands more than 25% under its high. Smaller gains, smaller falls."]];
}
const sdRule = ([n, st, g, t]) => `<div class="sdrule ${st === "fail" ? "off" : ""}"><h3><span>${n}</span><span class="chip ${st === "fail" ? "" : st === "pass" ? "good" : "trialc"}">${st === "fail" ? "stopped" : st === "pass" ? "proven" : "on trial"}</span></h3><div class="sdgate">${g.map(([k, p, b, s]) => `<div>${sdRing(k, p, 36)}<span><b>${b}</b>${s}</span></div>`).join("")}</div><p class="note">${t}</p></div>`;
function sdWorksView() {
  const s = strat("short", SDR.key), P = s && s.periods || {}, per = ["2004-12", "2013-19", "2020-26", "2023-26"].filter(k => P[k]), R = sdRules(), through = R.filter(r => r[1] === "pass").length;
  return `<div class="cols two sdtop"><div><h2>${term("gates", "Three gates")}, and ${through ? ways(through, "rule") + (through > 1 ? " are" : " is") : "no rule is"} through</h2>${R.map(sdRule).join("")}<p class="sub" style="margin-top:16px">Six more ideas were stopped. <button type="button" class="link opin" data-sdtab="ideas">See why</button></p></div>
    <div class="sdbox"><h2>Every past trade is a dot</h2><p class="sub">The relief rule, 10 sessions. Green won, red lost.</p><div style="margin-top:14px">${seg("sdper", SDP, SD.per, "Which years", true)}</div>${fig("sdpile", "Every past trade by its result")}<p class="sdthen" id="sdpilesay">${sdPileSay()}</p>
    <div class="slide"><label for="sdc">Cost of one trade, in and out: <b id="sdcv">${SD.cost.toFixed(1)}%</b></label><input id="sdc" type="range" min="0" max="1.6" step="0.1" value="${SD.cost}"></div><p class="note">Usual is 0.4%. In a rush, or with a small share, it can be 0.8%. Short trades pay it often: that is why a short rule needs a bigger edge than a slow one.</p>
    <h3 style="margin-top:28px">The whole account, with 5% in each trade</h3><table class="wrap3 sdtab"><thead><tr><th>Years</th><th>Growth a year</th><th>${term("fall", "Worst fall")}</th><th>Evenings</th></tr></thead><tbody>${per.map(k => `<tr><td>${k === "2023-26" ? "since 2023" : yrs(k)}</td><td class="${tone(P[k].g)}">${pct(P[k].g)}</td><td>${pct(P[k].dd, 1, false)}</td><td>${Math.round(P[k].py / SDR.k)} a year</td></tr>`).join("")}</tbody></table><p class="note">Three shares are bought on each such evening. Costs of 0.4% are taken off, idle money earns nothing. The money works only a few weeks a year, so the growth stays small even when the trades are good.</p></div></div>`;
}
/* ---------- the ideas: how each did in practice, and in its exam ---------- */
/* [name, on trial?, average result of one trade in % (practice 2013-19, 2020-26, since 2023), the rule, what came out] */
function sdIdeas() {
  const T = SN.tests, P = k => { const s = strat("short", k), p = s && s.periods || {}; return ["2013-19", "2020-26", "2023-26"].map(x => p[x] && ok(p[x].avg) ? 100 * p[x].avg : null); };
  return [["Relief rule, 10 sessions", 1, P("relief10"), "After a storm, on the first day up 1.5% or more, buy the three shares that fell the furthest. Sell ten sessions later.", "It was chosen after I had seen the exam years. So its good middle figure proves nothing. It runs on paper only."],
    ["Relief rule, 5 sessions", 0, P("relief"), "The same purchase, sold five sessions later.", "It earned every year from 2014 to 2022. Then it lost."],
    ["Big fall on a calm day", 0, P("calm"), "The whole market falls 1.5% or more while no storm is on. Buy the three shares that fell the most, sell them one session later.", "Strong until 2022, then it lost."],
    ["Money is back", 0, T.money[0], "The average share rises 0.5% or more and clearly more money than usual is traded. Buy ten lively shares that stand far below their high, sell them five sessions later.", `Tested once in December 2026, on ${T.money[1][1]} evenings. The evenings were a little better than usual. But ten shares drawn by chance did better than the ten chosen ones.`],
    ["Before free shares", 0, T.crowd[0], "A company will hand out free shares. Small buyers love that. Buy five sessions before the owners meet, sell on the morning of the meeting.", `Tested once in December 2026, on ${T.crowd[1][1]} meetings. It paid until 2022. Since then the crowd is gone, or others sell to it first.`]];
}
FIG.sdfade = (el, W) => {
  const V = sdIdeas(), e = SD.era === "2023-26" ? 2 : 1, rh = 54, T = 22, H = T + V.length * rh, L = 4, R = W - 40, lo = -2, hi = 5, x = v => L + (clamp(v, lo, hi) - lo) / (hi - lo) * (R - L), two = v => pct(v / 100, 1);
  el.innerHTML = svg(W, H, [0, 2, 4].map(v => `<path class="grid" d="M${f1(x(v))} ${T - 4}V${H - 6}"${v ? "" : ' style="stroke:var(--mut)"'}/>` + txt(x(v), 12, v ? "+" + v + "%" : "0", { a: "middle" })).join("") + V.map(([n, on, q], i) => {
    const y = T + i * rh + 34, a = q[0], b = q[e], c = Math.abs(b) < .05 ? "var(--mut)" : b > 0 ? "var(--up)" : "var(--dn)"; if (a == null || b == null) return "";
    return txt(0, y - 16, n, { c: "strong halo" }) + `<path d="M${f1(x(b))} ${y}H${f1(x(a))}" stroke="var(--line2)" stroke-width="5"/><circle cx="${f1(x(a))}" cy="${y}" r="6" fill="var(--bg)" stroke="var(--mut)" stroke-width="2.200"/>` + txt(x(a) + 11, y + 4.5, two(a), { c: "ink2" }) + `<circle cx="${f1(x(b))}" cy="${y}" r="7" fill="${on ? "var(--bg)" : c}" stroke="${on ? "var(--och)" : "var(--bg)"}" stroke-width="${on ? 2.4 : 2}"${on ? ' stroke-dasharray="3 2.500"' : ""}/>` + txt(x(b) - 13, y + 4.5, two(b), { a: "end", c: "strong halo" });
  }).join(""), `Average result of one trade in practice and ${e === 2 ? "since 2023" : "in the exam 2020 to 2026"}: ` + V.map(v => `${v[0]} ${two(v[2][0])} then ${two(v[2][e])}`).join("; "));
};
FIG.sdgift = (el, W) => {
  const V = SN.tests.week, H = 196, T = 30, B = H - 30, lo = -4, cw = W / V.length, bw = Math.min(46, cw - 26), y = v => T + v / lo * (B - T);
  el.innerHTML = svg(W, H, `<path d="M0 ${T}H${W}" stroke="var(--mut)" stroke-width="1.5"/>` + V.map(([k, n, m, o, f], i) => { const c = (i + .5) * cw, b = y(m); return `<path d="M${f1(c - bw / 2)} ${T}H${f1(c + bw / 2)}V${f1(b - 5)}q0 5 -5 5H${f1(c - bw / 2 + 5)}q-5 0 -5 -5Z" fill="var(--dn)"/>` + txt(c, b + 18, pct(m / 100), { a: "middle", c: "strong" }) + txt(c, 13, k, { a: "middle", c: "ink2" }) + txt(c, H - 6, `${n} cases`, { a: "middle" }); }).join(""), "The week after free shares: " + V.map(v => `${v[0]} ${pct(v[2] / 100)} on average in ${v[1]} cases, ${v[4]} of 100 fell`).join("; "));
};
function sdIdeasView() {
  const V = sdIdeas(), T = SN.tests, w = T.week[3], era = SD.era || "2020-26", cell = v => v == null ? "<td></td>" : `<td class="${Math.abs(v) < .05 ? "" : tone(v)}">${pct(v / 100)}</td>`, idea = ([n, on, q, a, b]) => `<details class="ideas"><summary>${n}<span class="chip ${on ? "trialc" : ""}">${on ? "on trial" : "stopped"}</span></summary><p class="sub">${a}</p><table class="wrap3 sdtab"><thead><tr><th>Practice 2013–19</th><th>Exam 2020–26</th><th>since 2023</th></tr></thead><tbody><tr>${q.map(cell).join("")}</tr></tbody></table><p class="sub">${b}</p></details>`;
  return `<div class="cols two sdtop"><div><h2>Good in practice, gone in the exam</h2><p class="sub">Every idea here earned well on the old years on which it was built. Then came years it had never seen. That is why I test before you pay.</p><div style="margin-top:14px">${seg("sdera", [["2020-26", "2020–26"], ["2023-26", "since 2023"]], era, "Which years", true)}</div>${fig("sdfade", "Each idea in practice and in its exam")}${legend([["var(--mut)", "practice, 2013–19", "dt ho"], ["var(--up)", "exam: gain", "dt"], ["var(--dn)", "exam: loss", "dt"], ["var(--och)", "on trial", "dt ho"]])}<p class="note">What one trade made on average, after costs of 0.4%. The rule on trial was chosen when I knew these years already, so its dot proves nothing.</p>
    <div class="sdidea">${V.map(idea).join("")}
      <details class="ideas"><summary>A mark “hot, wait one session”<span class="chip">stopped</span></summary><p class="sub">A share jumps 3% or more on heavy trading. Is it cheaper one day later? Until 2019 it was, by ${num(Math.abs(T.hot[0][1]))}% against the average share. In 2020–26 by ${num(Math.abs(T.hot[1]))}%. Since 2023: ${T.hot[2] ? pct(T.hot[2] / 100) : "not at all"}. So there is no such mark.</p></details>
      <details class="ideas"><summary>How far will a Saudi share move?<span class="chip">stopped</span></summary><p class="sub">The way that works for US shares sorts calm Saudi shares from wild ones well. But promises that sounded like ${num(T.far[1][0], 0)} of 100 came true ${num(T.far[1][1], 0)} of 100 times since 2023. I had allowed 2 less, it was ${num(T.far[1][0] - T.far[1][1])}. So this page gives no chances for Saudi shares.</p></details></div></div>
    <div class="sdbox"><h2>Free shares are no gift</h2><p class="sub">You get more pieces, but each piece is worth less: the price is cut on the same day. After that it usually slid for a week.</p>${fig("sdgift", "The week after free shares, in four groups of years")}<p class="sdthen"><b>Since 2023 the share fell in ${w[4]} of 100 cases.</b> Bought at the first open after the cut and held for five sessions.</p><p class="note">A fact of the past, no rule: it was not what I had set out to test, and nothing is sold short here. If you want such a share, wait a week.</p>
    <h2 style="margin-top:34px">One idea still waits</h2><p class="sub">Big index funds must buy a share on the day it joins their list. That day is known two to three weeks before. It could be a short trade. But I have complete lists for only 3 of the reviews since 2020. Without all of them a test would fool us both.</p></div></div>`;
}
function vShort() {
  const h = `<section class="sec"><div class="wrap sdw"><div class="row wrapx" style="justify-content:space-between"><h1>Saudi short</h1>${mktSeg()}</div><p class="sub">${term("short", "Short")} means a few days. You only buy.</p><div class="optabs">${seg("sdtab", [["next", "Tomorrow"], ["trades", "Trades"], ["works", "Proof"], ["ideas", "Ideas"]], SD.tab, "Show")}</div>`;
  if (!sdBook() || !G.M.sa || !G.SI.short) return h + `<p class="sub" style="margin-top:22px">${G.err.shortrelief10 || G.err.sishort ? "The short book could not be read. Reload the page to try again." : "Opening the short book…"}</p></div></section>`;
  return h + `<div id="sdview">${(SD.tab === "trades" ? sdTradesView : SD.tab === "works" ? sdWorksView : SD.tab === "ideas" ? sdIdeasView : sdNextView)()}</div><p class="note" style="margin-top:28px">Nothing here trades, and none of it is advice. Prices from the close of ${day(G.D.asof)}.</p></div></section>`;
}
function mShort() {
  const here = () => G.view === "stocks" && sdOn(), need = !sdBook() || !G.M.sa || !G.SI.short;
  if (need) { if (!mShort.t) { mShort.t = 1; Promise.all([loadMarket("sa"), loadIndex("short"), loadBook("short", SDR.key)]).then(() => { mShort.t = 0; if (here() && sdBook() && G.M.sa && G.SI.short) paint(true); }); } return; }
  if (SD.tab === "works" && !book("short", SDR.key + "_old")) loadBook("short", SDR.key + "_old").then(() => { if (here() && SD.tab === "works") { redraw("sdpile"); const t = $("#sdpilesay"); if (t) t.innerHTML = sdPileSay(); } });
  if (SD.tab === "next") Promise.all(sdHeld().map(p => loadStock(p.sym, "sa"))).then(() => { if (!here() || SD.tab !== "next") return; redraw("sdlife"); const t = $("#sddaysay"); if (t) t.innerHTML = sdDaySay(); });
}
const SDTAP = {
  sdtab: (v, el) => { SD.tab = v; sdKeep(); paint(!el.classList.contains("link")); },
  sdpos: v => { SD.pos = v; SD.ev = 0; const y = scrollY; paint(true); scrollTo(0, y); },
  sdall: v => { SD.all = +v; const y = scrollY; paint(true); scrollTo(0, y); },
  sdper: (v, el) => { SD.per = v; sdKeep(); press(el); redraw("sdpile"); $("#sdpilesay").innerHTML = sdPileSay(); },
  sdera: (v, el) => { SD.era = v; press(el); redraw("sdfade"); },
  sdcell: v => { SD.cell = +v; redraw("sdcal"); $("#sdcellsay").innerHTML = sdCellSay(); }
};
Object.assign(INPUT, { sdm: v => { SD.move = +v / 100; $("#sdv").textContent = pct(SD.move); $("#sdthen").innerHTML = sdThen(); redraw("sdwake"); }, sdc: v => { SD.cost = +v; sdKeep(); $("#sdcv").textContent = SD.cost.toFixed(1) + "%"; $("#sdpilesay").innerHTML = sdPileSay(); redraw("sdpile"); } });
