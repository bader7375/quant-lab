/* ---------- strategies: every rule on one map, a mixer for two engines, and one page per rule where its trades can be played back ---------- */
const SB = { m: BOOKS[store.get("smkt")] ? store.get("smkt") : "sa", open: "", hi: "", per: { sa: "2020-26", short: "2020-26", us: "2020-26" }, filt: "all", year: "all", q: "", n: 12, old: false, mixw: clamp(+(store.get("mixw") || 25), 0, 75), mixe: store.get("mixe") || "trendR", saving: false, say: "" };
const PERS = { sa: ["2013-19", "2020-26", "2023-26"], short: ["2013-19", "2020-26", "2023-26"], us: ["2010-19", "2020-26", "2023-26"] };
const PSAY = { "2013-19": "The practice years: most rules were chosen on these, so they flatter.", "2010-19": "The practice years: the US rule was chosen on 2001 to 2019, so these flatter.", "2020-26": "The exam years: opened to check a rule after it was chosen. Look here first.", "2023-26": "The last four years: the closest to today, but few trades." };
const PREFS = { sa: "prefs/choice", us: "prefs/choice_us", short: "prefs/choice_short" };
const yrs = p => String(p).replace(/^(\d{4})-(\d\d)$/, "$1–$2");
const prose = s => esc(String(s || "").replace(/(^|[\s(])-(?=\d)/g, "$1−").replace(/(\d{4})-(\d\d)\b/g, "$1–$2").replace(/(\d)-(\d)/g, "$1–$2")).replace(/\d{4}–\d{2,4}/g, '<span class="nw">$&</span>');      /* years stay on one line */
/* one plain sentence for each rule; its exact words stay one tap away */
const SAID = {
  "sa.A": "In a storm, buys profitable stocks that have fallen unusually far. Sells each one 40 sessions later.",
  "sa.bader": "The same idea as Strategy A with a stricter line: fewer buys, each twice as big.",
  "sa.MR": "The earlier plan's signals, bought only once the market has begun to recover from a big fall.",
  "sa.ladder": "Storm buys spread out: at most one a day, twelve small places, double size in a deep storm.",
  "sa.swing": "Storm buys sold as soon as the price is back to normal, instead of after a fixed time.",
  "sa.swing3": "The Fable swing with up to three buys a day and smaller positions.",
  "sa.trend": "In calm weather, buys profitable companies at a new 6-month high and keeps them while they rise. Sells everything when a storm starts.",
  "sa.trendR": "In calm weather, buys profitable companies at a new 6-month high, but only those the stock model scores 50 or more. Sells everything when a storm starts.",
  "sa.leaders": "In calm weather, holds up to ten of the stocks the stock model ranks highest, renewed once a week. Sells everything when the weather turns.",
  "sa.swingP": "The Fable swing without its safety conditions, so it can be tested back to 2004.",
  "sa.swingPh": "The Fable swing without its safety conditions, at half the size.",
  "sa.swingPc": "The Fable swing without its safety conditions, plus small buys of dips in calm weather.",
  "sa.baderP": "The earlier plan without its safety conditions, so it can be tested back to 2004.",
  "sa.AP": "Strategy A without its safety conditions, so it can be tested back to 2004.",
  "short.calm": "When the whole market drops 1.5% or more on a calm day, buys the three stocks that fell most and sells them one day later.",
  "short.relief": "On the first strong up day after a storm, buys the three most stretched stocks and holds them 5 sessions.",
  "short.relief10": "On the first strong up day after a storm, buys the three most stretched stocks and holds them 10 sessions.",
  "short.relief10s": "Relief-day buys held 10 sessions, at half size, and only while the market is less than 25% below its 1-year high.",
  "us.swing": "In a US storm, buys stocks that have fallen unusually far. Sells when the price is back to normal.",
  "us.bb": "Buys a stock that drops below its usual band while it is still in a long rise. Sells back in the middle of the band.",
  "us.rsi": "Buys after two sharp down days in a stock that is still in a long rise. Sells after a quick rebound.",
  "us.calm": "The US swing, plus small buys of dips in calm weather."
};
const SHORT = { "sa.trend": "Trend book", "sa.trendR": "Trend book + stock model" }, nm = (s, m = SB.m) => SHORT[m + "." + s.key] || s.name;
const sayOf = s => SAID[SB.m + "." + s.key] || String(s.text || "").split(". ")[0] + ".";
const FAMS = { plan: ["pet", "buys falls in a storm, sells after 40 sessions"], swing: ["och", "buys falls, sells when back to normal"], trend: ["plum", "buys strength in calm weather"], short: ["pet", "held for days"] };
const famOf = s => FAMS[s.fam] || FAMS.plan;
function standing(s) {                                                       /* where a rule stands, in words: [chip colour, words, group] */
  const t = s.status || "", n = s.note || "";
  if (s.stand) return s.stand;
  if (t === "live") return ["pet", "your live plan", 0]; if (/live list/.test(t)) return ["pet", "in your live list", 0]; if (/^was live/.test(t)) return ["", "your earlier plan", 0];
  if (/fail/.test(t)) return ["bad", "failed its exam", 3]; if (/not (chosen|eligible)/.test(t)) return ["", "not chosen", 3]; if (/watch/.test(t)) return ["look", "watched on paper", 1]; if (/^paper/.test(t)) return ["look", "on paper", 1];
  if (/passed/.test(n) && !/fail/.test(n)) return ["good", "passed its exam", 1]; return /fail|barely|no better/.test(n) ? ["", "did not pass", 2] : ["", "research only", 2];
}
const GROUPS = { sa: ["Yours", "Tested and ready to watch", "Research", "Did not pass"], short: ["", "Watched on paper", "Research", "Did not pass"], us: ["", "On paper", "Research", "Did not pass"] };
const stratList = (m = SB.m) => { const L = G.SI[m] ? (G.SI[m].strategies || []).slice() : []; if (m === "sa" && G.lab && G.lab.strat && L.length) L.splice(L.findIndex(s => s.key === "trendR") + 1, 0, G.lab.strat); return L; };
const stratAt = (m, k) => stratList(m).find(s => s.key === k) || null;
const perNow = () => SB.per[SB.m], pOf = (s, p) => (s.periods || {})[p] || null;
const stratLink = s => "#strategies-" + (SB.m === "sa" ? "" : SB.m + "-") + s.key;
const stName = (sym, m = SB.m) => { const s = String(sym).split("~")[0], n = nameOf(s, m === "us" ? "us" : "sa"); return n !== s ? n : tidy((G.SI[m] && G.SI[m].names && G.SI[m].names[s]) || s); };

function vStrategies() {
  const a = String(G.arg || "").split("-"), m = a.length > 1 ? a[0] : a[0] ? "sa" : SB.m, k = a[a.length - 1];
  SB.open = ""; if (k && BOOKS[m]) { SB.m = m; SB.open = k; }
  if (!G.SI[SB.m]) return `<section class="wrap sec"><h1>Strategies</h1><p class="sub">${G.err["si" + SB.m] ? "The strategy book could not be read (" + esc(G.err["si" + SB.m]) + "). Reload the page to try again." : "Opening the strategy book…"}</p></section>`;
  const s = SB.open && stratAt(SB.m, SB.open); if (s) return vStrat(s); SB.open = ""; return vMapOf(G.SI[SB.m]);
}
function mStrategies() {
  const m = SB.m; if (!G.SI[m]) { if (!G.err["si" + m]) loadIndex(m).then(() => { if (!G.SI[m] && !G.err["si" + m]) G.err["si" + m] = "it has not been written yet"; if (G.view === "strategies" && SB.m === m) paint(true); }); return; }
  loadFin().then(() => { if (G.view === "strategies" && SB.open) bookParts(); });
  if (SB.open) { filmReset(); openBook(); } else mixOut();
}

/* ---- the map and the list ---- */
function vMapOf(I) {
  const P = perNow(), L = stratList(), live = stratAt("sa", "A"), withP = L.filter(s => pOf(s, P)), best = withP.slice().sort((a, b) => pOf(b, P).g - pOf(a, P).g)[0];
  if (!SB.hi || !L.some(s => s.key === SB.hi)) SB.hi = best ? best.key : (L[0] || {}).key;
  const mine = G.choice[SB.m], my = mine && stratAt(SB.m, mine.key), pl = SB.m === "sa" && live && pOf(live, P), b = best && pOf(best, P);
  const lead = SB.m === "us" ? "Four rules on 200 US stocks, on paper. Every number here is flattered: the list was picked in 2026 from stocks that had gone up a lot." : SB.m === "short" ? "Trades held for days, not weeks. None has passed its exam. They are here to be watched, and nothing here is traded." : b && pl ? `In ${yrs(P)}, <b>${esc(nm(best))}</b> grew the most: ${pct(b.g)} a year, but it once fell ${pct(b.dd, 1, false)}. Your plan grew ${pct(pl.g)} a year and never fell more than ${pct(pl.dd, 1, false)}.` : "";
  const groups = GROUPS[SB.m].map((t, k) => [t, L.filter(s => standing(s)[2] === k)]).filter(g => g[1].length);
  const fams = [...new Set(L.map(s => s.fam))];
  return `<section class="wrap sec"><h1>Strategies</h1><p class="sub">${lead}</p>
<div class="tools">${seg("smkt", [["sa", "Saudi"], ["short", "Saudi short"], ["us", "US 200"]], SB.m, "Which rules")}</div>
${SB.m === "short" ? "" : jnCard() + rbCard() + dsCard()}
<div class="cols side" style="margin-top:18px"><div>
<h3>Growth against the worst fall</h3><p class="note" style="margin-top:4px">${PSAY[P] || ""}</p>
<div class="tools" style="margin-top:10px">${seg("per", PERS[SB.m].map(p => [p, yrs(p)]), P, "Years")}</div>
${fig("perf", "Every rule: growth a year against its worst fall")}${fams.length > 1 ? legend(fams.filter(f => FAMS[f]).map(f => [`var(--${FAMS[f][0]})`, FAMS[f][1], "dt"])) : ""}
<div id="sbcard">${mapCard()}</div>${(I.repro || []).length ? `<p class="note">Yahoo revised some old prices after the test: ${prose(I.repro.join("; "))}.</p>` : ""}</div>
<div class="stackr">${my ? `<p class="mine"><span class="chip pet">you work with</span> <a class="link" href="${stratLink(my)}">${esc(nm(my))}</a></p>` : ""}${groups.map(g => `<div>${g[0] ? `<h3>${g[0]}</h3>` : ""}<ul class="list" style="margin-top:8px">${g[1].map(s => stratRow(s, P)).join("")}</ul></div>`).join("")}</div></div></section>${SB.m === "sa" ? mixBox() : ""}`;
}
const spark = (s, P) => { const c = s.curve; if (!c || !c.v) return ""; const y0 = +P.slice(0, 4), a = Math.max(0, c.d.findIndex(d => +String(d).slice(0, 4) >= y0) - 1), end = +(P.slice(0, 2) + P.slice(5)), v = c.v.filter((_, i) => i >= a && +String(c.d[i]).slice(0, 4) <= end); if (v.length < 3) return ""; const lo = Math.min(...v), hi = Math.max(...v), n = v.length, st = Math.max(1, Math.floor(n / 60)), pts = []; for (let i = 0; i < n; i += st) pts.push([1 + 72 * i / (n - 1), 27 - 24 * (v[i] - lo) / ((hi - lo) || 1)]); return `<svg viewBox="0 0 74 30" width="74" height="30" aria-hidden="true"><path d="${path(pts)}" fill="none" stroke="var(--${famOf(s)[0]})" stroke-width="2" stroke-linejoin="round"/></svg>`; };
const stratRow = (s, P) => { const p = pOf(s, P), st = standing(s); return `<li><a class="srow" href="${stratLink(s)}"><span><span class="t wrapok">${esc(nm(s))}</span><span class="s">${st[1]}</span></span><span class="mid">${spark(s, P)}</span><span class="v">${p ? `<b class="${tone(p.g)}">${pct(p.g)}</b><span class="s">fell ${pct(p.dd, 1, false)}</span>` : '<span class="s">no record</span>'}</span></a></li>`; };
function mapCard() {
  const s = stratAt(SB.m, SB.hi), p = s && pOf(s, perNow()); if (!s) return ""; const st = standing(s);
  return `<a class="mcard" href="${stratLink(s)}"><span class="row wrapx" style="gap:6px 10px"><b class="t">${esc(nm(s))}</b><span class="chip ${st[0]}">${st[1]}</span></span><span class="d">${esc(sayOf(s))}</span>${p ? `<span class="n"><b class="${tone(p.g)}">${pct(p.g)}</b> a year, worst fall <b>${pct(p.dd, 1, false)}</b>, ${Math.round(p.py)} trades a year, ${pct(p.win, 0, false)} won</span>` : ""}<span class="link">Open it and watch it trade</span></a>`;
}
FIG.perf = (el, W) => {
  const P = perNow(), pts = stratList().map(s => ({ s, p: pOf(s, P) })).filter(o => o.p && ok(o.p.g) && ok(o.p.dd)); if (!pts.length) { el.innerHTML = '<p class="note">No record for these years.</p>'; return; }
  const H = Math.round(clamp(W * .8, 280, 430)), L = 42, R = 10, T = 14, B = 42, mx = Math.max(.06, ...pts.map(o => o.p.dd)) * 1.1, gs = pts.map(o => o.p.g), hi = Math.max(.02, ...gs) * 1.14, lo = Math.min(-.003, ...gs) * 1.2, x = v => L + (W - L - R) * v / mx, y = v => T + (H - T - B) * (hi - v) / (hi - lo);
  let g = `<defs><radialGradient id="gbest" cx="0" cy="0" r="1"><stop offset="0" style="stop-color:var(--upbg)"/><stop offset="1" style="stop-color:var(--upbg);stop-opacity:0"/></radialGradient></defs><rect x="${L}" y="${T - 6}" width="${(W - L - R) * .62}" height="${(H - T - B) * .62}" fill="url(#gbest)"/>`;
  steps(lo, hi, 4).forEach(v => { g += `<line class="grid" x1="${L}" x2="${W - R}" y1="${f1(y(v))}" y2="${f1(y(v))}"${v === 0 ? ' style="stroke:var(--line2)"' : ""}/>` + txt(L - 7, y(v) + 4.5, pct(v, Math.abs(hi - lo) < .04 ? 1 : 0), { a: "end" }); });
  steps(0, mx, W < 480 ? 4 : 6).forEach(v => { g += txt(x(v), H - B + 19, pct(v, mx < .05 ? 1 : 0, false), { a: v === 0 ? "start" : "middle" }); });
  g += txt(W - R, H - 4, "worst fall", { a: "end", c: "ink2" });
  const top = pts.slice().sort((a, b) => b.p.g - a.p.g)[0], named = new Set([SB.hi, SB.m === "sa" ? "A" : top.s.key, top.s.key]), order = pts.slice().sort((a, b) => (named.has(a.s.key) - named.has(b.s.key)) || ((a.s.key === SB.hi) - (b.s.key === SB.hi)));
  order.forEach(o => { const on = o.s.key === SB.hi, c = `var(--${famOf(o.s)[0]})`; g += `<circle cx="${f1(x(o.p.dd))}" cy="${f1(y(o.p.g))}" r="${on ? 9 : 6.5}" fill="${c}" stroke="var(--bg)" stroke-width="2"${named.has(o.s.key) ? "" : ' opacity=".8"'}/>` + (on ? `<circle cx="${f1(x(o.p.dd))}" cy="${f1(y(o.p.g))}" r="13" fill="none" stroke="${c}" stroke-width="2"/>` : ""); });
  const placed = pts.map(o => [x(o.p.dd) - 8, y(o.p.g) - 8, 16, 16]), hit = (a, b) => a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3];
  [...named].map(k => pts.find(o => o.s.key === k)).filter(Boolean).forEach(o => { const t = o.s.key === "A" && SB.m === "sa" ? "Strategy A, your plan" : nm(o.s).length > 26 ? nm(o.s).slice(0, 25) + "…" : nm(o.s), w = t.length * 7.2 + 6, cx = x(o.p.dd), cy = y(o.p.g), rr = o.s.key === SB.hi ? 17 : 11;
    const at = [[cx + rr, cy - 9, 0], [cx - rr - w, cy - 9, 0], [cx - w / 2, cy - rr - 18, 1], [cx - w / 2, cy + rr, 1]]; for (const up of [34, 50, 66, 84, -34, -50]) for (const dx of [10, -w / 2, -w - 6]) at.push([cx + dx, cy - up - 9, 4 + Math.abs(up) / 12]);
    const cost = a => a[2] + (a[0] < L ? 60 : 0) + (a[0] + w > W ? 60 : 0) + (a[1] < 0 || a[1] > H - B - 16 ? 60 : 0) + placed.filter(b => hit([a[0], a[1], w, 18], b)).length * 12, q = at.slice().sort((a, b) => cost(a) - cost(b))[0]; placed.push([q[0], q[1], w, 18]);
    if (q[2] > 3) { const lx = clamp(cx, q[0] + 6, q[0] + w - 8), ly = q[1] < cy ? q[1] + 18 : q[1]; g += `<line x1="${f1(cx)}" y1="${f1(cy + (q[1] < cy ? -rr + 3 : rr - 3))}" x2="${f1(lx)}" y2="${f1(ly)}" stroke="var(--ink2)" stroke-width="1.2"/>`; } g += txt(clamp(q[0] + 3, 2, W - w + 4), q[1] + 13.5, t, { c: "strong halo" }); });
  const rules = steps(lo, hi, 4).map(y); for (let ty = T + 10; ty < T + (H - T - B) * .6; ty += 2) if (!placed.some(b => hit([L + 4, ty - 14, 214, 19], b)) && !rules.some(v => v > ty - 15 && v < ty + 6)) { g += txt(L + 6, ty, "better: more growth, smaller fall", { c: "good" }); break; }      /* the caption takes the first free place */
  el.innerHTML = svg(W, H, g, "Every rule: growth a year against its worst fall");
  const s = $("svg", el), near = e => { const r = s.getBoundingClientRect(), k = W / r.width, ex = (e.clientX - r.left) * k, ey = (e.clientY - r.top) * k; let b = 46, o = null; pts.forEach(q => { const d = Math.hypot(x(q.p.dd) - ex, y(q.p.g) - ey); if (d < b) { b = d; o = q; } }); return o && [o, r, k]; };
  s.addEventListener("pointermove", e => { if (e.pointerType !== "mouse") return; const q = near(e); s.style.cursor = q ? "pointer" : ""; if (q) tip(`<b>${esc(nm(q[0].s))}</b><br>${pct(q[0].p.g)} a year, worst fall ${pct(q[0].p.dd, 1, false)}`, q[1].left + x(q[0].p.dd) / q[2], q[1].top + y(q[0].p.g) / q[2]); else untip(); });
  s.addEventListener("pointerleave", untip);
  s.addEventListener("click", e => { const q = near(e); if (!q) return; untip(); SB.hi = q[0].s.key; $("#sbcard").innerHTML = mapCard(); redraw("perf"); });
};

/* ---- the mixer: your plan in storms, a second engine in calm weather, one account. Built on weekly values unless the exact day-by-day figure is stored. ---- */
const K100 = v => sar(1e5 * v);
function span(d, v, a, b) {                                                  /* growth a year and worst fall of a weekly line between two dates */
  let i0 = -1, i1 = -1; d.forEach((x, i) => { if (x >= a && x <= b) { if (i0 < 0) i0 = Math.max(0, i - 1); i1 = i; } }); if (i0 < 0) return null;
  let pk = 0, dd = 0; for (let i = i0; i <= i1; i++) { pk = Math.max(pk, v[i]); dd = Math.max(dd, 1 - v[i] / pk); } return { g: Math.pow(v[i1] / v[i0], 52.14 / (i1 - i0)) - 1, dd };
}
const PDATES = { "2013-19": [20130101, 20191231], "2020-26": [20200101, 20261231], "2023-26": [20230101, 20261231] };
function mixLine(e, w) {                                                     /* e: one calm engine, or "both" = half the share each */
  const a = stratAt("sa", "A"), E = (e === "both" ? ["trendR", "leaders"] : [e]).map(k => stratAt("sa", k)); if (!a || !a.curve || E.some(t => !t || !t.curve)) return null;
  const A = a.curve.v, C = E.map(t => [t.curve.v, w / E.length / (t.share || 1)]), n = Math.min(A.length, ...C.map(c => c[0].length)), v = [1];      /* share: the most of the account the rule's own test puts to work */
  for (let i = 1; i < n; i++) v.push(v[i - 1] * (A[i] / A[i - 1] + C.reduce((q, c) => q + c[1] * (c[0][i] / c[0][i - 1] - 1), 0))); return { d: a.curve.d.slice(0, n), v };
}
const mixAt = (e, w, p, M) => { const x = G.lab && G.lab.mix && G.lab.mix[e] && G.lab.mix[e][String(Math.round(w * 100))]; if (x && x[p]) return { g: x[p][0], dd: x[p][1], exact: true }; return span(M.d, M.v, ...PDATES[p]); };
const mixInt = (e, w) => { const x = G.lab && G.lab.mixi && G.lab.mixi[e] && G.lab.mixi[e][String(Math.round(w * 100))]; return x || null; };   /* the same account when idle money earns the short government rate */
const longest = (d, v) => { let pk = 0, at = 0, best = 0; v.forEach((x, i) => { if (x >= pk) { pk = x; at = i; } best = Math.max(best, i - at); }); return Math.round(best * 12 / 52.14); };
function mixBox() {
  const L = G.lab && G.lab.strat; if (SB.mixe !== "trendR" && !L) SB.mixe = "trendR"; if (!stratAt("sa", "trendR")) return "";
  return `<section class="wrap sec" id="mixer"><div class="cols two"><div><h2>Give the calm weather a job</h2><p class="sub">Your plan buys only in storms, so most of the time its money waits. Slide to see what a second engine, working in calm weather, would have added to the same account.</p>
${L ? `<div class="tools">${seg("mixe", [["trendR", "Trend book"], ["leaders", "The Leaders"], ["both", "Half each"]], SB.mixe, "The calm engine")}</div>` : ""}
<div class="slide"><label for="mixw"><b>Share for the calm engine: <span id="mixv"></span></b></label><input type="range" id="mixw" min="0" max="75" step="5" value="${SB.mixw}"></div><div id="mixout"></div></div><div>${fig("mix", "The mixed account against your plan alone")}<div id="mixkey"></div></div></div></section>`;
}
function mixOut() {
  const o = $("#mixout"), M = mixLine(SB.mixe, SB.mixw / 100), Z = mixLine(SB.mixe, 0); if (!o || !M) return; const w = SB.mixw / 100, end = M.v[M.v.length - 1], P = ["2013-19", "2020-26", "2023-26"], a = P.map(p => mixAt(SB.mixe, w, p, M)), z = P.map(p => mixAt(SB.mixe, 0, p, Z)), exact = a.every(x => x && x.exact), eng = SB.mixe === "both" ? "half the trend book and half the Leaders. Each passed its own exam; the pair was looked at only afterwards, so it is a lead, not proof" : SB.mixe === "leaders" ? `the Leaders${G.lab.strat.stand ? ` (${esc(G.lab.strat.stand[1])}), on paper only` : ""}` : "the trend book with the stock model, which passed its exam and is not traded", I = mixInt(SB.mixe, w);
  $("#mixv").textContent = SB.mixw + "%"; $("#mixw").setAttribute("aria-valuetext", SB.mixw + "% of the account");
  o.innerHTML = `<p class="mixbig"><b>${K100(end)}</b><span>is what SAR 100,000 from January 2013 became. ${w ? `Your plan alone: ${K100(Z.v[Z.v.length - 1])}.` : "This is your plan alone."}</span></p>
<table><thead><tr><th></th>${P.map(p => `<th>${yrs(p)}</th>`).join("")}</tr></thead><tbody><tr><td>${term("growth", "Growth a year")}</td>${a.map(x => `<td><b class="${tone(x.g)}">${pct(x.g)}</b></td>`).join("")}</tr>${w ? `<tr class="sm"><td>your plan alone</td>${z.map(x => `<td>${pct(x.g)}</td>`).join("")}</tr>` : ""}${I ? `<tr class="sm"><td>if idle money earned ${term("interest", "interest")}</td>${P.map(p => `<td>${I[p] ? pct(I[p][0]) : "–"}</td>`).join("")}</tr>` : ""}<tr><td>${term("fall", "Worst fall")}</td>${a.map(x => `<td><b>${pct(x.dd, 1, false)}</b></td>`).join("")}</tr>${w ? `<tr class="sm"><td>your plan alone</td>${z.map(x => `<td>${pct(x.dd, 1, false)}</td>`).join("")}</tr>` : ""}</tbody></table>
<p class="note">${w ? `The longest wait below an old high was ${ways(longest(M.d, M.v), "month")}. ` : ""}${exact ? "Growth and falls are day by day, after costs." : "Read from weekly values, after costs: the real worst falls were up to 3 points deeper."} The second engine here is ${eng}. The stock model is retrained every day, so the same rule can differ by a few tenths between screens. A test on past prices, not a promise. Nothing changes without your yes.</p>`;
  $("#mixkey").innerHTML = legend(w ? [["var(--plum)", `with ${SB.mixw}% for the calm engine`], ["var(--pet)", "your plan alone"]] : [["var(--pet)", "your plan alone"]]); redraw("mix");
}
FIG.mix = (el, W) => {
  const M = mixLine(SB.mixe, SB.mixw / 100), Z = mixLine(SB.mixe, 0); if (!M) return; const n = M.v.length, H = W < 560 ? 330 : 400, L = 2, R = 46, T = 12, A1 = H - 118, F0 = H - 88, F1 = H - 24, fall = v => { let p = 0; return v.map(x => { p = Math.max(p, x); return x / p - 1; }); }, fM = fall(M.v), fZ = fall(Z.v);
  const hi = Math.max(...M.v, ...Z.v) * 1.03, lo = Math.min(1, ...M.v, ...Z.v) * .98, x = i => L + (W - L - R) * i / (n - 1), y = v => A1 - (A1 - T) * (v - lo) / (hi - lo), fl = Math.min(-.05, ...fM, ...fZ) * 1.05, yf = v => F0 + (F1 - F0) * v / fl, two = SB.mixw > 0; let g = "", last = "";
  steps(lo, hi, 4).forEach(v => { g += `<line class="grid" x1="${L}" x2="${W - R}" y1="${f1(y(v))}" y2="${f1(y(v))}"/>` + txt(W - R + 7, y(v) + 4.5, Math.round(v * 100) + "k"); });
  M.d.forEach((d, i) => { const Y = String(d).slice(0, 4); if (Y !== last) { if (last && (+Y % (W < 560 ? 3 : 2) === 0)) g += txt(x(i), H - 5, Y, { a: "middle" }); last = Y; } });
  g += txt(L, F0 - 8, "below its last high", { c: "ink2" }) + `<line class="grid" x1="${L}" x2="${W - R}" y1="${F0}" y2="${F0}"/>` + steps(fl, 0, 2).filter(v => v < -1e-9).map(v => txt(W - R + 7, yf(v) + 4.5, pct(v, 0))).join("");
  const line = (v, c, f, wd = 2) => `<path d="${path(v.map((q, i) => [x(i), f(q)]))}" fill="none" stroke="var(--${c})" stroke-width="${wd}" stroke-linejoin="round"/>`;
  if (two) g += `<path d="${path(fM.map((q, i) => [x(i), yf(q)]))}L${f1(x(n - 1))} ${F0}L${L} ${F0}Z" fill="var(--plum)" opacity=".22"/>` + line(fM, "plum", yf, 1.5); g += line(fZ, "pet", yf, 1.5) + line(Z.v, "pet", y) + (two ? line(M.v, "plum", y, 2.5) : "");
  el.innerHTML = svg(W, H, g, "SAR 100,000 over the years: the mixed account and your plan alone");
  cross(el, n, x, T, F1, k => ({ y: Math.min(y(M.v[k]), y(Z.v[k])), dots: [[y(Z.v[k]), "var(--pet)"]].concat(two ? [[y(M.v[k]), "var(--plum)"]] : []), html: `<b>${dfull(ymd(M.d[k]))}</b>${two ? `<br>mixed: ${K100(M.v[k])}${fM[k] < -.0005 ? `, ${pct(fM[k])} from its high` : ""}` : ""}<br>your plan: ${K100(Z.v[k])}` }));
};

/* ---- one rule ---- */
const BACK = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>';
function chooseBox(s) { const c = G.choice[SB.m]; return c && c.key === s.key ? `<p class="row wrapx" style="margin-top:16px"><span class="chip pet">You work with this one</span><span class="mut" style="font-size:14px">since ${dshort(c.at)}. It opens nothing and trades nothing.</span></p>` : `<p style="margin-top:16px"><button type="button" class="btn quiet" data-choose="${esc(s.key)}"${SB.saving ? " disabled" : ""}>${SB.saving ? "Saving…" : "Work with this one"}</button></p>${SB.say ? `<p class="note">${esc(SB.say)}</p>` : '<p class="note" style="margin-top:8px">A bookmark, kept in this terminal. Your live plan does not change.</p>'}`; }
function vStrat(s) {
  const st = standing(s), P = "2020-26", p = pOf(s, P) || Object.values(s.periods || {})[0] || {}, cols = ["2001-09", "2004-12", "2010-19", "2013-19", "2020-26", "2023-26"].filter(k => pOf(s, k)), has = f => cols.some(k => ok(pOf(s, k)[f]));
  const line = (t, f) => `<tr><td>${t}</td>${cols.map(k => `<td>${f(pOf(s, k))}</td>`).join("")}</tr>`, watch = Object.keys(s.periods || {}).find(k => /^watch/.test(k)), wp = watch && s.periods[watch];
  const pk = Object.keys(s.pick || {}).filter(k => s.pick[k].days && !/2013-26|2001-26/.test(k)).sort();
  return `<section class="wrap sec" style="padding-top:8px"><a class="link" href="#strategies">${BACK}All strategies</a>
<div class="row wrapx" style="gap:8px 12px;margin-top:4px"><h1>${esc(nm(s))}</h1><span class="chip ${st[0]}">${st[1]}</span></div><p class="sub">${esc(sayOf(s))}</p>
<div class="stats four">${stat(`<span class="${tone(p.g)}">${pct(p.g)}</span>`, term("growth", "growth a year"), "2020 to 2026")}${stat(pct(p.dd, 1, false), term("fall", "worst fall"), "2020 to 2026")}${stat(pct(p.win, 0, false), "of its trades won")}${stat(`<span class="${tone(p.avg)}">${pct(p.avg)}</span>`, "average trade", "after costs")}</div>
${watch ? `<p class="note">Since the watch began on 17 December: ${ways(wp.trades, "trade")}, account ${pct(wp.g)}.</p>` : ""}${chooseBox(s)}</section>
<section class="wrap sec"><h2>Watch it trade</h2><p class="sub">The whole account at the top, one bar for each trade below. Press play, or drag to any day since ${String((s.curve.d || [])[0]).slice(0, 4)}.</p><div id="film">${filmBox()}</div></section>
<section class="wrap sec"><div class="cols two"><div><h2>Year by year</h2>${fig("years", "The account's result each year")}<p class="note">What the whole account made each year, after costs, with idle money earning nothing. Tap a year for its trades.</p></div>
<div><h2>Its numbers</h2><div class="scroll" style="margin-top:12px"><table><thead><tr><th></th>${cols.map(k => `<th>${yrs(k)}${k < "2013" && SB.m !== "us" ? "<br>library" : ""}</th>`).join("")}</tr></thead><tbody>${line(term("growth", "Growth a year"), x => `<b class="${tone(x.g)}">${pct(x.g)}</b>`)}${has("gi") ? line(`with ${term("interest", "interest")} on idle money`, x => ok(x.gi) ? pct(x.gi) : "–") : ""}${line(term("fall", "Worst fall"), x => `<b>${pct(x.dd, 1, false)}</b>`)}${line("Trades a year", x => num(x.py, 0))}${line("Winners", x => pct(x.win, 0, false))}${line("Average trade", x => pct(x.avg))}${line("Worst trade", x => pct(x.worst))}${line("Sessions held", x => num(x.held, 0))}${has("skip_avg") ? line("Signals it had to skip, average", x => ok(x.skip_avg) ? pct(x.skip_avg) : "–") : ""}</tbody></table></div>
<p class="note">${SB.m === "us" ? "The US rule was chosen on 2001–19 and tested once on 2020–26." : "Most rules were chosen on the years up to 2019; 2020–26 is the exam."} A signal is skipped when there is no free place or the day's limit is reached.</p>
<details><summary>The exact rule</summary><p class="sub">${prose(s.text)}</p>${nm(s) !== s.name ? `<p class="note">In the research notes this rule is called “${esc(s.name)}”.</p>` : ""}</details><details><summary>What the research found</summary><p class="sub">${prose(s.note || "No note.")}</p></details>
${pk.length ? `<details><summary>When several stocks signal on one day</summary><p class="sub">The most volatile one is bought first: the stock that usually moves the most. On past busy days, compared with a random pick from the same day:</p><table style="margin-top:8px"><thead><tr><th></th><th>Busy days</th><th>Most volatile</th><th>Random pick</th></tr></thead><tbody>${pk.map(k => `<tr><td>${yrs(k)}</td><td>${s.pick[k].days}</td><td>${pct((s.pick[k].first || {}).avg)}</td><td>${pct((s.pick[k].random || {}).avg)}</td></tr>`).join("")}</tbody></table><p class="note">A learned way to choose was tested twice (rounds 95 and 96) and did not beat this simple order.</p></details>` : ""}</div></div></section>
<section class="wrap sec"><div class="cols two"><div id="sbnow"><h2>What it holds now</h2><p class="sub">Opening its book…</p></div><div id="sbsig"><h2>Every signal</h2><p class="sub">Opening its signals…</p></div></div></section>`;
}
FIG.years = (el, W) => {
  const s = stratAt(SB.m, SB.open); if (!s) return; const ys = Object.keys(s.years || {}).sort(), n = ys.length, ref = SB.m === "sa" && s.key !== "A" ? stratAt("sa", "A") : null, v = ys.map(y => s.years[y][1]), H = 244, T = 22, B = 42, hi = Math.max(.02, ...v) * 1.08, lo = Math.min(-.02, ...v) * 1.15, y = q => T + (H - T - B) * (hi - q) / (hi - lo), sw = W / n, bw = Math.min(24, sw - 4), x = i => sw * (i + .5);
  let g = `<line x1="0" x2="${W}" y1="${f1(y(0))}" y2="${f1(y(0))}" stroke="var(--line2)"/>`; const best = v.indexOf(Math.max(...v)), bad = v.indexOf(Math.min(...v));
  v.forEach((q, i) => { const a = y(Math.max(q, 0)), h = Math.max(1.5, Math.abs(y(q) - y(0))), r = Math.min(4, h, bw / 2), X0 = x(i) - bw / 2, up = q >= 0; g += `<path d="${up ? `M${f1(X0)} ${f1(a + h)}v${f1(-(h - r))}q0 ${-r} ${r} ${-r}h${f1(bw - 2 * r)}q${r} 0 ${r} ${r}v${f1(h - r)}z` : `M${f1(X0)} ${f1(y(0))}v${f1(h - r)}q0 ${r} ${r} ${r}h${f1(bw - 2 * r)}q${r} 0 ${r} ${-r}v${f1(-(h - r))}z`}" fill="var(--${up ? "up" : "dn"})"/>`;
    if (ref && ref.years[ys[i]]) { const z = y(ref.years[ys[i]][1]); g += `<line x1="${f1(X0 - 2)}" x2="${f1(X0 + bw + 2)}" y1="${f1(z)}" y2="${f1(z)}" stroke="var(--ink)" stroke-width="2"/>`; }
    if (i === best || (i === bad && q < 0)) g += txt(clamp(x(i), 20, W - 20), up ? a - 7 : a + h + 16, pct(q, 0), { a: "middle", c: "strong" });
    if (n < 16 ? (W > 460 || i % 2 === (n - 1) % 2) : +ys[i] % 5 === 0) g += txt(x(i), H - 5, W > 460 && n < 16 ? ys[i] : "’" + ys[i].slice(2), { a: "middle" }); });
  el.innerHTML = svg(W, H, g, "The account's result each year") + (ref ? legend([["var(--ink)", "Strategy A in the same year"]]) : "");
  cross(el, n, x, T, H - B, i => ({ y: y(Math.max(v[i], 0)), html: `<b>${ys[i]}</b><br>account ${pct(v[i])}<br>${ways(s.years[ys[i]][0], "trade")} bought${ref && ref.years[ys[i]] ? `<br>Strategy A ${pct(ref.years[ys[i]][1])}` : ""}` }));
};

/* ---- its book and its signals ---- */
const bookOf = (m, k) => m === "sa" && k === "leaders" && G.lab ? G.lab.book || (G.lab.sig ? (G.lab.book = { asof: G.lab.asof, now: G.lab.now || null, rows: flatRows(G.lab.sig, (G.lab.fields || []).length || 15) }) : { rows: [], now: null }) : book(m, k);
function openBook() { const m = SB.m, k = SB.open; if (bookOf(m, k)) { bookParts(); filmLoad(); return; } loadBook(m, k).then(() => { if (G.view !== "strategies" || SB.m !== m || SB.open !== k) return; bookParts(); filmLoad(); }); }
function bookParts() {
  const s = stratAt(SB.m, SB.open), b = s && bookOf(SB.m, SB.open), e = G.err["s" + SB.m + SB.open], a = $("#sbnow"), z = $("#sbsig"); if (!a || !s) return;
  if (!b) { a.innerHTML = `<h2>What it holds now</h2><p class="sub">${e ? "Its book could not be read (" + esc(e) + ")." : "Opening its book…"}</p>`; z.innerHTML = ""; return; }
  const now = b.now, late = SB.m === "sa" && b.asof && b.asof < G.D.asof, mk = SB.m === "us" ? "us" : "sa", P = now ? (now.due || []).map(p => Object.assign({ due: 1 }, p)).concat(now.held || []) : [], row = p => `<li><button type="button" class="item" data-open="${esc(p.sym)}" data-mk="${mk}"><span><span class="t">${esc(stName(p.sym))}</span><br><span class="s">${pct(p.w, 1, false)} of the account, bought ${dshort(p.bought)} at ${px(p.entry)}. ${p.due ? "<b>Sold at the next open.</b>" : p.sell ? "Sold about " + dshort(p.sell) + "." : s.sellnote ? `Sold ${esc(s.sellnote)}.` : s.fam === "short" ? "Sold " + esc(s.exit1 || "after its fixed time") + "." : "Sold when back to normal."}</span></span><span class="v"><b class="${tone(p.ret)}">${pct(p.ret)}</b></span></button></li>`;
  a.innerHTML = `<h2>What it holds now</h2><p class="sub">${!now ? "Its daily book starts when it is followed on paper." : P.length ? `${ways(P.length, "position")}, ${pct(now.invested, 1, false)} of its account, at the close of ${dshort(b.asof)}. This is the test's book, not yours.` : s.fam === "trend" ? "Nothing. In a storm it sells everything and waits." : "Nothing at the moment."}${late && !P.length ? ` Its book was last worked out at the close of ${dshort(b.asof)}.` : ""}</p>${P.length ? `<ul class="list">${P.map(row).join("")}</ul>` : ""}${now && (now.buys || []).length ? `<p class="sub"><b>${late ? "Buys at the open after that close:" : "Buys at the next open:"}</b> ${now.buys.map(q => esc(stName(q.sym))).join(", ")}.</p>` : ""}`;
  const ys = [...new Set(b.rows.map(r => String(r[0]).slice(0, 4)))].sort().reverse();
  z.innerHTML = `<h2>Every signal</h2><div class="tools">${seg("sbf", [["all", "All"], ["bought", "Bought"], ["skipped", "Skipped"]], SB.filt, "Which signals")}<div class="pair"><select class="fld" id="sbyear" aria-label="Year"><option value="all">Every year</option>${ys.map(y => `<option${SB.year === y ? " selected" : ""}>${y}</option>`).join("")}</select><input class="fld" id="sbq" type="search" placeholder="Find a stock" aria-label="Find a stock" autocomplete="off" value="${esc(SB.q)}"></div>${s.old ? `<label class="tick"><input type="checkbox" id="sbold"${SB.old ? " checked" : ""}> also show ${SB.m === "us" ? s.ofrom + "–" + String((s.rfrom || 2020) - 1).slice(2) : "2004–12"}</label>` : ""}</div><div id="siglist"></div>`;
  sigList();
}
function sigList() {
  const s = stratAt(SB.m, SB.open), b = s && bookOf(SB.m, SB.open), o = $("#siglist"); if (!o || !b) return; let all = b.rows; if (SB.old && s.old) { const x = book(SB.m, s.key + "_old"); if (x) all = x.rows.concat(all); else { o.innerHTML = '<p class="note">Opening the older signals…</p>'; loadBook(SB.m, s.key + "_old").then(sigList); return; } }
  const q = SB.q.trim().toLowerCase(), R = all.filter(r => (SB.filt === "all" || (r[5] === 1) === (SB.filt === "bought")) && (SB.year === "all" || String(r[0]).slice(0, 4) === SB.year) && (!q || String(r[1]).toLowerCase().includes(q) || stName(r[1]).toLowerCase().includes(q))).sort((x, y) => y[0] - x[0]), done = R.filter(r => r[8] && ok(r[10])), won = done.filter(r => r[10] > 0).length, top = Math.max(.1, ...R.slice(0, SB.n).map(r => Math.abs(r[10] || 0))), mk = SB.m === "us" ? "us" : "sa", ix = (X(mk) && X(mk).chart || {}).index || {}, act = (G.SI[SB.m] || {}).actions || {};
  const row = r => { const v = r[10], w = ok(v) ? Math.min(50, Math.abs(v) / top * 50) : 0, base = String(r[1]).split("~")[0], can = ix[base] != null, in_ = `<span><span class="t">${esc(stName(r[1]))}</span><span class="s">${dfull(ymd(r[0]))}, ${r[5] === 1 ? `bought${r[7] ? " at " + px(r[7]) : ""}${r[8] ? `, ${ways(r[11], "session")}` : r[6] ? ", still open" : " at the next open"}` : "not bought: " + (NOTBUY[r[5]] || act[r[5]] || "skipped")}</span></span><span class="div" aria-hidden="true"><i style="${v >= 0 ? "left:50%" : "right:50%"};width:${w.toFixed(1)}%;background:var(--${v >= 0 ? "up" : "dn"})"></i></span><b class="${tone(v)}">${ok(v) ? pct(v) : "–"}</b>`; return can ? `<li><button type="button" class="hrow${r[5] === 1 ? "" : " off"}" data-open="${esc(base)}" data-mk="${mk}">${in_}</button></li>` : `<li class="hrow${r[5] === 1 ? "" : " off"}">${in_}</li>`; };
  o.innerHTML = `<p class="sub">${ways(R.length, "signal")}, ${R.filter(r => r[5] === 1).length} bought${done.length ? `. ${SB.filt === "all" ? "Bought and skipped together, " : ""}${pct(won / done.length, 0, false)} of the finished ones made money, ${pct(done.reduce((x, r) => x + r[10], 0) / done.length)} on average, after costs` : ""}.</p><ul class="list">${R.slice(0, SB.n).map(row).join("")}</ul>${R.length > SB.n ? `<p><button type="button" class="link" data-sbmore="1">Show ${Math.min(40, R.length - SB.n)} more</button></p>` : ""}<p class="note">Pale rows were not bought. They show what the trade would have made.</p>`;
}

/* ---- the film: the account and its trades, played day by day ---- */
const FM = { id: "", t: 0, play: false, spd: 3, raf: 0, at: 0, said: 0, data: null, want: "" };
const dn = n => { const s = String(n); return Date.UTC(+s.slice(0, 4), +s.slice(4, 6) - 1, +s.slice(6, 8)) / 864e5; }, dnIso = d => new Date(Math.round(d) * 864e5).toISOString().slice(0, 10);
const PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>', PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 5.5v13M16.5 5.5v13" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>';
function filmBox() {
  const st = SB.m === "us" ? [] : (G.D.past || []);
  return `<div class="fsay"><b id="fday">&nbsp;</b><span id="fval"></span><span id="fuse"></span></div><div class="fbox"><canvas id="fcv" aria-label="The account and its trades over time"></canvas></div>
<div class="fctl"><button type="button" class="play" data-play="1" aria-label="Play">${PLAY}</button><div class="slide"><input type="range" id="fpos" min="0" max="1000" step="1" value="1000" aria-label="Day"></div></div>
<div class="row wrapx" style="gap:10px;margin-top:6px">${seg("spd", [["1", "Slow"], ["3", "Normal"], ["9", "Fast"]], String(FM.spd), "Speed")}${st.length ? `<select class="fld" id="fjump" style="width:auto;flex:1;min-width:190px" aria-label="Jump to a storm"><option value="">Jump to a storm…</option>${st.map(p => `<option value="${p.start}">${MON[+p.start.slice(5, 7) - 1]} ${p.start.slice(0, 4)}, market ${pct(p.low, 0)}</option>`).reverse().join("")}</select>` : ""}</div>
<div class="cols two" style="gap:20px 56px;margin-top:18px"><div><h3 id="fhold">In the account</h3><p id="fnow" class="names"></p></div><div><h3>Last sales</h3><ul class="list" id="flast" style="margin-top:8px"></ul></div></div>
${legend([["var(--up)", "made money", "bx"], ["var(--dn)", "lost money", "bx"], ["var(--pet)", "still held", "bx"]].concat(st.length ? [["color-mix(in srgb,var(--w2) 26%,transparent)", "storm", "bx"]] : []))}`;
}
function filmReset() { cancelAnimationFrame(FM.raf); const id = SB.m + SB.open; if (FM.id !== id) { FM.id = id; FM.data = null; FM.t = 1e9; } FM.play = false; filmFit(); }
function filmLoad() {
  const s = stratAt(SB.m, SB.open), b = s && bookOf(SB.m, SB.open); if (!s || !s.curve) return; const T = s.curve.d.map(dn), V = s.curve.v;
  const tr = (b ? b.rows : []).filter(r => r[5] === 1 && r[6]).map(r => ({ sym: r[1], b: dn(r[6]), s: r[8] ? dn(r[8]) : null, r: r[10] })).sort((x, y) => x.b - y.b), free = [];
  tr.forEach(x => { let k = free.findIndex(e => e <= x.b); if (k < 0) k = free.length; free[k] = x.s == null ? 1e9 : x.s; x.lane = k; });
  const st = SB.m === "us" ? [] : (G.D.past || []).map(p => [dn(p.start.replace(/-/g, "")), p.open ? T[T.length - 1] : dn(p.start.replace(/-/g, "")) + Math.round(p.sessions * 1.42)]);
  FM.data = { T, V, tr, st, lanes: Math.max(5, free.length), hue: famOf(s)[0], first: tr.length ? tr[0].b : T[0] }; if (FM.t > T.length - 1) FM.t = T.length - 1; $("#fpos").max = T.length - 1; if (FM.want) { const d = dn(FM.want.replace(/-/g, "")) + 45; let k = 0; while (k < T.length - 1 && T[k + 1] <= d) k++; FM.t = k; FM.want = ""; const f = $("#film"); if (f) f.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" }); } $("#fpos").value = FM.t; filmFit(); filmSay(true);
}
function filmFit() { const c = $("#fcv"), D = FM.data; if (!c) return; const h = D ? 118 + 30 + D.lanes * clamp(190 / D.lanes, 8, 15) + 22 : 320; c.parentElement.style.height = Math.round(h) + "px"; if (!c._on) { c._on = 1; new ResizeObserver(() => filmDraw()).observe(c.parentElement); c.addEventListener("pointerdown", e => { c.setPointerCapture(e.pointerId); c._d = 1; filmDrag(e); }); c.addEventListener("pointermove", e => { if (c._d) filmDrag(e); }); ["pointerup", "pointercancel"].forEach(t => c.addEventListener(t, () => { c._d = 0; })); } filmDraw(); }
function filmDrag(e) {                                                       /* on the account: go to that day. On the trades: move with the finger. */
  const c = $("#fcv"), D = FM.data; if (!D) return; const r = c.getBoundingClientRect(), n = D.T.length - 1; filmStop();
  if (e.type === "pointerdown") c._m = e.clientY - r.top < 140 ? "all" : "near";
  if (c._m === "all") { const d = D.T[0] + (D.T[n] - D.T[0]) * clamp((e.clientX - r.left) / (r.width - 46), 0, 1); let k = 0; while (k < n && D.T[k + 1] <= d) k++; filmTo(k); } else if (e.type === "pointermove") filmTo(FM.t - (e.movementX || 0) * 630 / 7 / r.width);
}
const filmTo = t => { FM.t = clamp(t, 0, FM.data.T.length - 1); const p = $("#fpos"); if (p) p.value = FM.t; filmDraw(); filmSay(true); };
const filmBtn = () => { const b = $("[data-play]"); if (b) { b.innerHTML = FM.play ? PAUSE : PLAY; b.setAttribute("aria-label", FM.play ? "Pause" : "Play"); } };
const filmStop = () => { FM.play = false; cancelAnimationFrame(FM.raf); clearTimeout(FM.raf2); filmBtn(); };
function filmPlay() {
  const D = FM.data; if (!D) return; if (FM.play) { filmStop(); return; } const n = D.T.length - 1; if (FM.t >= n - .5) { let k = 0; while (k < n && D.T[k] < D.first - 40) k++; FM.t = k; } FM.play = true; FM.at = 0; filmBtn();
  if (calm()) { const hop = () => { if (!FM.play || !$("#fcv")) return; filmTo(FM.t + 5 * FM.spd); if (FM.t >= n) filmStop(); else FM.raf2 = setTimeout(hop, 800); }; hop(); return; }
  const go = now => { if (!FM.play || !$("#fcv")) return; if (FM.at) FM.t = Math.min(n, FM.t + Math.min(80, now - FM.at) / 1000 * 4.4 * FM.spd); FM.at = now; const p = $("#fpos"); if (p) p.value = FM.t; filmDraw(); if (now - FM.said > 140) { FM.said = now; filmSay(); } if (FM.t >= n) { filmStop(); filmSay(true); } else FM.raf = requestAnimationFrame(go); };
  FM.raf = requestAnimationFrame(go);
}
const filmDay = () => { const D = FM.data, n = D.T.length - 1, i = Math.floor(FM.t), f = FM.t - i; return i >= n ? [D.T[n], D.V[n]] : [D.T[i] + (D.T[i + 1] - D.T[i]) * f, D.V[i] + (D.V[i + 1] - D.V[i]) * f]; };
function filmSay(full) {
  const D = FM.data; if (!D || !$("#fday")) return; const [d, v] = filmDay(), on = D.tr.filter(x => x.b <= d && (x.s == null || x.s > d)), sold = D.tr.filter(x => x.s != null && x.s <= d).sort((x, y) => y.s - x.s).slice(0, 3);
  $("#fday").textContent = dfull(dnIso(d)); $("#fval").textContent = K100(v); $("#fuse").textContent = D.st.some(s => d >= s[0] && d <= s[1]) ? "storm" : SB.m === "us" ? "" : "no storm";
  const key = on.map(x => x.sym + x.b).join(), k2 = sold.map(x => x.sym + x.s).join(); if (FM.k1 !== key || full) { FM.k1 = key; $("#fhold").textContent = on.length ? `${ways(on.length, "stock")} in the account` : "The account is waiting"; $("#fnow").textContent = on.length ? on.slice(0, 12).map(x => stName(x.sym)).join(", ") + (on.length > 12 ? ` and ${on.length - 12} more` : "") + "." : "No position on this day."; }
  if (FM.k2 !== k2 || full) { FM.k2 = k2; $("#flast").innerHTML = sold.length ? sold.map(x => `<li class="row" style="padding:8px 0"><span class="gr">${esc(stName(x.sym))} <span class="mut">${dfull(dnIso(x.s))}</span></span><b class="tn ${tone(x.r)}">${pct(x.r)}</b></li>`).join("") : '<li style="padding:8px 0" class="mut">None yet.</li>'; }
}
function filmDraw() {
  const c = $("#fcv"), D = FM.data; if (!c) return; const W = c.clientWidth, H = c.clientHeight, r = Math.min(3, devicePixelRatio || 1); if (W < 40) return; if (c.width !== Math.round(W * r) || c.height !== Math.round(H * r)) { c.width = Math.round(W * r); c.height = Math.round(H * r); }
  const g = c.getContext("2d"); g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, W, H); g.font = '400 13px "Readex Pro",system-ui,sans-serif'; if (!D) { g.fillStyle = ink("mut"); g.fillText("Opening its trades…", 2, 60); return; }
  const n = D.T.length, R = 46, a = D.T[0], z = D.T[n - 1], x = d => (W - R) * (d - a) / (z - a), T = 8, B = 104, hi = Math.max(...D.V) * 1.02, lo = Math.min(1, ...D.V), y = v => B - (B - T) * (v - lo) / ((hi - lo) || 1), [day_, val] = filmDay(), st = (f, t0, t1) => { g.globalAlpha = .2; g.fillStyle = ink("w2"); D.st.forEach(s => { const p = f(s[0]), q = f(s[1]); if (q > 0 && p < W) g.fillRect(p, t0, Math.max(1.5, q - p), t1 - t0); }); g.globalAlpha = 1; };
  /* the whole account */
  g.save(); g.beginPath(); g.rect(0, 0, W - R, B + 2); g.clip(); st(x, T - 4, B); g.restore();
  g.lineWidth = 1; steps(lo, hi, 3).forEach(v => { g.strokeStyle = ink("line"); g.beginPath(); g.moveTo(0, y(v)); g.lineTo(W - R, y(v)); g.stroke(); g.fillStyle = ink("mut"); g.textAlign = "left"; g.fillText(Math.round(v * 100) + "k", W - R + 7, y(v) + 4.5); });
  const ln = (e, col, w) => { g.beginPath(); let k = 0; for (; k < n && D.T[k] <= e; k++) k ? g.lineTo(x(D.T[k]), y(D.V[k])) : g.moveTo(x(D.T[k]), y(D.V[k])); if (e < z) g.lineTo(x(day_), y(val)); g.strokeStyle = col; g.lineWidth = w; g.lineJoin = "round"; g.stroke(); };
  ln(z, ink("line2"), 1.5); ln(day_, ink(D.hue), 2.2); g.lineTo(x(day_), B); g.lineTo(0, B); g.globalAlpha = .13; g.fillStyle = ink(D.hue); g.fill(); g.globalAlpha = 1;
  g.fillStyle = ink("mut"); g.textAlign = "center"; let lastY = ""; const ev = (z - a) / 365 > 18 ? 5 : W < 560 ? 3 : 2; D.T.forEach((d, i) => { const Y = dnIso(d).slice(0, 4); if (Y !== lastY) { if (lastY && +Y % ev === 0) g.fillText(Y, clamp(x(d), 16, W - R - 10), B + 17); lastY = Y; } });
  const w0 = day_ - 520, w1 = day_ + 110, L0 = B + 34, L1 = H - 20, lh = (L1 - L0) / D.lanes, X2 = d => W * (d - w0) / (w1 - w0);
  g.strokeStyle = ink("mut"); g.lineWidth = 1; g.beginPath(); g.roundRect(clamp(x(w0), 1, W - R - 4), T - 5, Math.max(6, Math.min(x(w1), W - R + 2) - clamp(x(w0), 1, W - R - 4)), B - T + 6, 5); g.stroke();
  g.beginPath(); g.arc(x(day_), y(val), 5, 0, 7); g.fillStyle = ink(D.hue); g.fill(); g.strokeStyle = ink("bg"); g.lineWidth = 2; g.stroke();
  /* the trades around this day */
  st(X2, L0, L1); g.lineWidth = 1; g.strokeStyle = ink("line"); g.fillStyle = ink("mut"); for (let q = new Date(Math.round(w0) * 864e5), k = 0; k < 24; k++) { const m = new Date(Date.UTC(q.getUTCFullYear(), q.getUTCMonth() + k + 1, 1)), p = X2(m.getTime() / 864e5); if (p > W) break; if (m.getUTCMonth() % (W < 560 ? 4 : 2)) continue; g.beginPath(); g.moveTo(p, L0); g.lineTo(p, L1); g.stroke(); if (p > 14 && p < W - 30) g.fillText(MON[m.getUTCMonth()] + (m.getUTCMonth() === 0 ? " " + m.getUTCFullYear() : ""), p, H - 3); }
  const fresh = []; D.tr.forEach(q => { if (q.b > day_ || (q.s != null && q.s < w0)) return; const open_ = q.s == null || q.s > day_, p = X2(q.b), e = X2(open_ ? day_ : q.s), t = L0 + q.lane * lh + 1; g.fillStyle = open_ ? ink("pet") : ink(q.r > 0 ? "up" : "dn"); g.globalAlpha = open_ ? 1 : .45 + .55 * Math.min(1, Math.abs(q.r || 0) / .15); g.beginPath(); g.roundRect(p, t, Math.max(2, e - p - 1), lh - 2, Math.min(3, lh / 3)); g.fill(); g.globalAlpha = 1; if (!open_ && day_ - q.s < 60 && Math.abs(q.r) >= .04) fresh.push([e + 4, t + lh / 2, q.r, day_ - q.s]); });
  g.strokeStyle = ink("ink"); g.lineWidth = 1.5; g.beginPath(); g.moveTo(X2(day_), L0 - 4); g.lineTo(X2(day_), L1); g.stroke();
  const used = []; g.font = '600 13px "Readex Pro",system-ui,sans-serif'; g.textAlign = "left"; fresh.sort((p, q) => Math.abs(q[2]) - Math.abs(p[2])).forEach(q => { if (used.some(u => Math.abs(u - q[1]) < 15)) return; used.push(q[1]); g.globalAlpha = clamp(1.4 - q[3] / 60, 0, 1); g.lineWidth = 4; g.strokeStyle = ink("bg"); const s = pct(q[2], 0), xx = Math.min(q[0], W - g.measureText(s).width - 3); g.strokeText(s, xx, q[1] + 4.5); g.fillStyle = ink(q[2] > 0 ? "upink" : "dnink"); g.fillText(s, xx, q[1] + 4.5); }); g.globalAlpha = 1;
}
