/* ---------- the chart's screen: which stock, the read-out, the slider, the verdict, the company, its past signals ---------- */
const rangeNow = () => CT.range || (innerWidth < 560 ? 63 : 126);
const ownOf = sym => G.mkt === "us" ? null : holdings().find(h => h.sym === sym) || null;
const paperUS = sym => { const b = G.U && G.U.swing.book; return b ? (b.held || []).concat(b.due || []).find(p => p.sym === sym) || null : null; };
const stockOrder = () => { const own = G.mkt === "us" ? [] : holdings().map(h => h.sym); return own.concat((X().scan || []).map(r => r.sym).filter(s => !own.includes(s))); };
const ICON = { full: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>', turn: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 1 2.6 5.9"/><path d="M4 20v-4.5h4.5"/></svg>', prev: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5l-7 7 7 7"/></svg>', next: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 5l7 7-7 7"/></svg>', down: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9.5l6 6 6-6"/></svg>', lines: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h10M18 7h2M4 12h2M10 12h10M4 17h8M16 17h4"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="12" r="2"/><circle cx="14" cy="17" r="2"/></svg>' };
const presetSeg = () => seg("pre", Object.keys(PRESET).filter(k => k !== "vwap" || CT.mk === "sa").map(k => [k, PRESET[k][0]]).concat(CT.pre === "own" ? [["own", "My choice"]] : []), presetNow(), "What the chart shows");
const preSee = () => { const on = $("#ctpre [aria-pressed=true]"), b = on && on.parentElement; if (b) b.scrollLeft = on.offsetLeft - (b.clientWidth - on.offsetWidth) / 2; };      /* the row is wider than a small phone once "My choice" joins it */

function vChart() {
  const d = X(); if (!d) return `<section class="sec"><div class="wrap"><h2>Chart</h2><p class="sub">${G.err.us ? "The US figures could not be loaded." : "Loading the US figures…"}</p></div></section>`;
  const idx = (d.chart && d.chart.index) || {}; if (idx[G.sym[G.mkt]] == null) G.sym[G.mkt] = stockOrder()[0];
  CT.mk = G.mkt; CT.on = layersNow();
  return `<section class="ctsec"><div class="wrap"><div id="cthead">${chartHead()}</div>
    <div id="ctbox"><div class="row ctbar"><div class="gr" id="ctpre">${presetSeg()}</div><button type="button" class="ic turn" data-turn aria-label="Turn the chart sideways">${ICON.turn}</button><button type="button" class="ic" data-full aria-label="Full screen">${ICON.full}</button></div>
    <div id="ro" aria-live="off"></div><div id="cvbox"><canvas id="cv" tabindex="0" role="img" aria-label="Price chart. Drag to move, pinch to zoom, tap or hold to read a day. Arrow keys read day by day."></canvas><p id="ctnote" class="note">Loading prices…</p></div>
    <div class="row ctfoot"><div class="gr">${seg("rng", [["63", "3 mo"], ["126", "6 mo"], ["250", "1 yr"], ["380", "All"]], String(rangeNow()), "How much time")}</div><button type="button" class="ic" data-lines aria-label="Choose what the chart shows">${ICON.lines}</button></div></div>
    <div id="ctkey"></div><div id="ctvw"></div><div id="cttry"></div></div></section><div id="ctcards"></div>`;
}
function chartHead() {
  const sym = G.sym[G.mkt], r = scanRow(sym), us = G.mkt === "us", star = G.fav.includes(sym);
  return `<div class="cthead"><button type="button" class="ic" data-step="-1" aria-label="Previous stock">${ICON.prev}</button><button type="button" class="who" data-picker><span class="nm"><span>${esc(us ? tidy(r ? r.name : sym) : nameOf(sym))}</span>${ICON.down}</span><span class="s">${esc(sym)}${us ? " · US 200" : r && r.sec ? " · " + esc(r.sec) : ""}${star ? " · ★" : ""}</span></button><span class="pr"><b class="tn">${r ? px(r.c) : ""}</b><span class="tn ${r ? tone(r.chg) : ""}">${r ? pct(r.chg) : ""}</span></span><button type="button" class="ic" data-step="1" aria-label="Next stock">${ICON.next}</button></div>`;
}
/* load the stock, then draw. The canvas stays in place while the next stock arrives. */
let ctSizes = null;
function mChart() {
  const cv = $("#cv"); if (!cv) return; CT.cv = cv; CT.geo = null; bindChart(cv);
  if (ctSizes) ctSizes.disconnect(); ctSizes = new ResizeObserver(() => { if (CT.S && CT.cv) chartRepaint(); }); ctSizes.observe($("#cvbox")); chartLoad();
}
function chartLoad() {
  const mk = G.mkt, sym = G.sym[mk], note = $("#ctnote"); CT.want = mk + sym;
  loadStock(sym, mk).then(S => {
    if (G.view !== "chart" || CT.want !== mk + sym) return;
    if (!S || !G.M[mk]) { CT.S = null; note.hidden = false; note.textContent = "The prices for this chart could not be loaded. Choose the stock again to retry."; return; }
    note.hidden = true; const r = scanRow(sym, mk); Object.assign(CT, { S, sym, mk, own: mk === "us" ? null : ownOf(sym), marks: marksOf(sym, mk, S), hover: null, pin: null, hy: null, lo: null, hi: null, what: null, dates: null, vel: 0, goal: null });
    const e = edgeOf(r, mk), last = S.c[S.c.length - 1]; CT.edge = e; CT.cone = null;
    if (e && e.u != null && last != null) { const q = {}, q0 = {}; for (const n in e.cone) { q[n] = e.cone[n].map(v => v * e.u); q0[n] = [0].concat(q[n]); } CT.cone = { p0: last, h: e.h, q, q0 }; }
    $("#ro")._k = null; setRange(rangeNow(), true); chartCards();
    const more = mk === "sa" ? Promise.all([loadBook("sa", "trendR"), loadBook("sa", "A"), loadFin()]) : Promise.resolve(); more.then(() => { if (CT.want === mk + sym && G.view === "chart") { CT.marks = marksOf(sym, mk, S); chartCards(); chartRepaint(); } });
    const L = stockOrder(), k = L.indexOf(sym), ix = X(mk).chart.index; [k + 1, k - 1].forEach(j => { const s = L[(j + L.length) % L.length]; if (s) loadChunk(ix[s], mk); });   /* the neighbours, so the arrows feel instant */
  });
}
function chartGo(sym) { pick(sym); $("#cthead").innerHTML = chartHead(); chartLoad(); }
function chartCards() { const k = $("#ctkey"), t = $("#cttry"), c = $("#ctcards"); if (!c) return; preSee(); k.innerHTML = chartKey(); vwSync(); t.innerHTML = tryBox(); c.innerHTML = CT.mk === "us" ? cardsUS() : cardsSA(); }
function chartKey() {
  const on = [...CT.on].filter(k => !PANE[k]), it = []; const add = (k, s, c) => it.push([`var(--${LAYER[k][2]})`, s, c]);
  if (on.includes("buy")) add("buy", CT.mk === "us" ? "buy price of the paper book" : "buy price of your plan"); if (on.includes("m100")) add("m100", "100-day average"); if (on.includes("m200")) add("m200", "200-day average"); if (on.includes("h120")) it.push(["var(--ink2)", "6-month high"]);
  if ((on.includes("trA") && CT.marks.A.length) || (on.includes("trP") && CT.marks.P.length)) it.push(["var(--pet)", CT.mk === "us" ? "the paper book bought" : "Strategy A bought (tested)", "dt"]); if (on.includes("trT") && CT.marks.T.length) it.push(["var(--plum)", "the trend book bought (tested)", "dt"]);
  if (on.includes("vw") && vwNow()) { it.push(["var(--plum)", "average price paid"], ["var(--mut)", "plain average", "da"]); if (VW.how !== "n") it.push(["color-mix(in srgb,var(--plum) 34%,var(--bg))", VW.how === "a" ? "1 and 2 usual daily ranges" : "1 and 2 standard deviations", "bx"]); }
  if (on.includes("vh") && vwNow()) it.push(["color-mix(in srgb,var(--up) 50%,var(--bg))", "holders in profit", "bx"], ["color-mix(in srgb,var(--dn) 50%,var(--bg))", "holders under water", "bx"]);
  if (on.includes("bb")) it.push(["var(--mut)", "Bollinger bands"]); if (on.includes("div") && G.fin && (G.fin.divs[CT.sym] || []).length) it.push(["var(--up)", "dividend", "dt"]);
  if (on.includes("vw") && vwNow()) { /* no fan under the band */ } else if (on.includes("pos") && CT.own) it.push(["var(--w1)", "where past storm buys stood by day", "bx"]); else if (on.includes("cone") && CT.cone) it.push(["var(--w1)", "where similar cases went next", "bx"]);
  if (on.includes("pe")) it.push(["var(--plum)", "Hold Edge line"]);
  return it.length ? legend(it) : "";
}

/* the read-out over the chart: the day under your finger, or the last one */
function readout(k) {
  const el = $("#ro"), S = CT.S, M = G.M[CT.mk]; if (!el || !S || !M) return; const n = S.c.length - 1, i = k == null ? n : k, V = vwNow(), id = CT.sym + i + (k == null) + (G.fin ? 1 : 0) + (V ? V.key : ""); if (el._k === id) return; el._k = id;
  const c = S.c[i]; let p = null; for (let j = i - 1; j >= 0 && p == null; j--) p = S.c[j]; const w = M.wx[i], ev = [], T = (list, who) => list.forEach(t => { if (t.k0 === i) ev.push(`${who} bought at ${px(t.p0)}`); if (t.k1 === i) ev.push(`${who} sold at ${px(t.p1)}, <b class="${tone(t.ret)}">${pct(t.ret)}</b>`); });
  if (CT.own && CT.own.k0 === i) ev.push(`<b>You bought at ${px(CT.own.entry)}</b>`); if (CT.on.has("trA")) T(CT.marks.A, "Strategy A (tested)"); if (CT.on.has("trT")) T(CT.marks.T, "Trend book (paper)"); if (CT.on.has("trP")) T(CT.marks.P, "Paper book");
  if (CT.on.has("trA") || CT.on.has("trP")) CT.marks.sig.forEach(s => { if (s.k === i) ev.push("Signal not bought: " + (s.gb != null ? gbSay(s.gb) : NOTBUY[s.act] || "not bought")); });
  if (G.fin && CT.mk === "sa") { const dv = G.fin.divs[CT.sym] || []; for (let j = 0; j + 1 < dv.length; j += 2) if (M.ix[dv[j]] === i) ev.push(`Dividend ${px(dv[j + 1])} left the price`); }
  if (V && CT.on.has("vw") && c != null && V.m[i] != null && k != null) ev.unshift(`The average buyer paid ${px(V.m[i])}, now <b class="${tone(c / V.m[i] - 1)}">${pct(c / V.m[i] - 1)}</b>`);
  const start = !V || k == null || c == null || i > V.B.last || !CT.on.has("vw") ? "" : VW.from === "d" && VW.at === M.d[i] ? '<em class="vwat">The line starts here</em>' : `<button type="button" class="vwat" data-vwat="${M.d[i]}">Start the line here</button>`;
  const f = (l, v, t) => `<span><small>${l}</small><b class="tn ${t || ""}">${v}</b></span>`;
  el.innerHTML = `<p class="roday"><b>${dfull(barDate(i))}</b>${start}<span>${WX[w] ? WX[w] : ""}</span></p>${c == null ? '<p class="mut">No trade that day.</p>' : `<div class="ohlc">${f("Open", px(S.o[i] == null ? c : S.o[i]))}${f("High", px(S.h[i]))}${f("Low", px(S.l[i]))}${f("Close", px(c))}${f("Change", p ? pct(c / p - 1) : "n/a", p ? tone(c / p - 1) : "")}</div>`}<p class="roev">${ev.length ? ev.join(" · ") : k == null ? '<span class="mut">Drag, pinch to zoom, tap a day to read it.</span>' : "&nbsp;"}</p>`;
}

/* ---- try tomorrow's close ---- */
function tryBox() {
  const S = CT.S; if (!S || nextStretch(S, 1) == null) return ""; const last = S.c[S.c.length - 1]; if (last == null) return "";
  return `<div class="try"><label for="what"><b>Try a close for ${CT.mk === "us" ? "the next session" : day(G.D.day)}</b></label><input type="range" id="what" min="-100" max="100" step="1" value="${CT.what != null ? Math.round(1000 * (CT.what / last - 1)) : 0}" aria-describedby="whatsay"><p id="whatsay">${trySay(CT.what == null ? null : CT.what)}</p></div>`;
}
function trySay(p) {
  const S = CT.S, us = CT.mk === "us", last = S.c[S.c.length - 1], r = scanRow(CT.sym, CT.mk), L = us ? LINE_SW : LINE_A, target = us ? S.nbl : nextClose(S, LINE_A), D = X(CT.mk), storm = wxOf(D.weather.ms) >= 2;
  if (p == null) return CT.own ? `Slide to see what your position would be worth.` : `Slide to see what ${us ? "the paper book" : "your plan"} would do. Its buy price is ${ok(target) ? px(tickDown(target)) : "n/a"}, ${ok(target) ? pct(target / last - 1) + " from here" : ""}.`;
  const z = nextStretch(S, p), at = `<b>${px(p)}</b> (${pct(p / last - 1)})`;
  if (CT.own) return `At ${at} your position stands at <b class="${tone(p / CT.own.entry - 1)}">${pct(p / CT.own.entry - 1)}</b>. The plan does nothing: it is sold on ${day(CT.own.sell)}, whatever the price.`;
  if (us && paperUS(CT.sym)) return `At ${at} the stretch is ${num(z, 2)}. ${z >= 0 ? "That is back to normal: the paper book would sell at the next open." : "The paper book keeps it until the stretch is back to 0."}`;
  if (z > L) return `At ${at} the stretch is ${num(z, 2)}. Nothing happens: the buy line is ${num(L, us ? 1 : 2)}, a close of ${ok(target) ? px(tickDown(target)) : "n/a"}.`;
  if (r && r.z != null && r.z <= L) return `At ${at} the stretch is ${num(z, 2)}. It is under the line, but it was there already, so it is not a new signal.`;
  const need = [!storm ? "a storm" : "", !us && storm && !D.weather.pm_ok ? "a positive market model" : ""].filter(Boolean), stop = !us && r ? missing({ r, used: usedSignal()[r.sym] }) : us && r && r.new ? "it has under 3 years of prices" : "";
  return `At ${at} the stretch is ${num(z, 2)}, under the buy line. ${need.length ? `It would still need ${need.join(" and ")}.` : stop ? `It would be skipped: ${esc(stop)}.` : us ? "The paper book would buy it at the next open." : `<b>That is a buy</b>: at the open on ${day(addSessions(G.D.day, 1))}, 2.5% of the account, if the other conditions still hold that evening and no two wilder stocks come first.`}`;
}
INPUT.what = v => { const S = CT.S, last = S.c[S.c.length - 1], p = Math.round(last * (1 + v / 1000) * 100) / 100; CT.what = +v === 0 ? null : p; $("#whatsay").innerHTML = trySay(CT.what); if (CT.r < S.c.length + ahead() - 1.5) CT.r = S.c.length - .5 + ahead(); chartRepaint(); };

/* ---- the verdict: what your rules say about this stock at the last close ---- */
const bars5 = k => `<span class="b5" role="img" aria-label="${k} of 5">${[1, 2, 3, 4, 5].map(i => `<i class="${i <= k ? "on" : ""}"></i>`).join("")}</span>`;
const mark = x => x == null ? '<i class="mk n" aria-label="depends">•</i>' : x ? '<i class="mk y" aria-label="yes">✓</i>' : '<i class="mk no" aria-label="no">✕</i>';
const inBook = (now, sym) => { if (!now) return null; for (const [k, a] of [["buy", now.buys], ["due", now.due], ["held", now.held]]) { const p = (a || []).find(q => q.sym === sym); if (p) return { k, p }; } return null; };
function stand() {
  const S = CT.S, P = prep(S, "sa"), M = G.M.sa, n = S.c.length - 1, c = S.c[n], r = scanRow(CT.sym, "sa"), f = G.fin && G.fin.by[CT.sym], dv = (G.fin && G.fin.divs[CT.sym]) || [], ex = dv.length > 1 ? ymd(dv[dv.length - 2]) : null;
  const ml = S.ml ? S.ml[n] : null, wx = M.wx[n]; return { S, P, n, c, r, f, ml, wx, storm: wx >= 2, ex, paid: !!ex && daysBetween(ex, ymd(M.d[n])) <= 400, loss: !!((r && r.loss) || (f && f.profit === false && (!r || r.loss))), m100: P.m100[n], m200: P.m200[n], h120: P.h120[n], rs: P.rs[n], up200: ok(c) && ok(P.m200[n]) && c > P.m200[n], high: ok(c) && ok(P.h120[n]) && c >= P.h120[n], near: ok(c) && ok(P.h120[n]) && c >= .95 * P.h120[n], mlOk: ml != null && ml >= 50 };
}
function verdict(s) {
  const W = G.D.weather, own = CT.own, A = inBook((book("sa", "A") || {}).now, CT.sym), T = inBook((book("sa", "trendR") || {}).now, CT.sym), r = s.r, used = r && usedSignal()[CT.sym], tr = s.paid && !s.loss && s.mlOk;
  const need = r ? [!s.storm && "a storm", !W.pm_ok && "a positive market model", !s.mlOk && "a stock model score of 50 or more", used && `40 sessions since its last signal (from ${dshort(used.free)})`].filter(Boolean) : [], tp = nextClose(s.S, LINE_A), trendWait = `${s.storm ? "After the storm, the trend book (on paper) would buy" : "The trend book (on paper) would buy"} a close at ${px(s.h120)} or higher${s.up200 ? "" : `, above the 200-day average (${px(s.m200)})`}.`;
  if (own) return own.due ? ["Sell it at the next open", "look", `Its 40 sessions are over. You bought it on ${dshort(own.bought)} at ${px(own.entry)}; it stands at ${pct(own.ret)}.`] : ["You hold it. Nothing to do.", "pet", `Bought ${day(own.bought)} at ${px(own.entry)}${own.strat === "bader" ? " under your earlier plan, the Bader rule" : ""}, ${pct(own.ret)} so far. It is sold at the open on ${day(own.sell)}, whatever the price.`];
  if (!r) return ["None of your rules trades it", "", "Too little of it changes hands each day."];
  if (A && A.k === "buy") return ["Buy at the next open", "good", `It fell to its buy price in a storm and passed every condition. ${pct(A.p.w, 1, false)} of the account. Your 16:41 list is the record.`];
  if (s.loss) return ["Leave it: it is losing money", "bad", `${s.f && s.f.ni < 0 ? `It lost ${big(-s.f.ni)} riyals over the last 12 months.` : "Its latest yearly accounts show a loss."} Your rules skip such companies, because their dips did worse in your research.`];
  if (T && T.k === "buy") return ["A paper buy: the trend book", "good", `A profitable dividend payer at its 6-month high, above its 200-day average, stock model ${s.ml}. Followed on paper only.`];
  if (T) return [T.k === "due" ? "The trend book sells it (paper)" : "The trend book holds it (paper)", "", `Bought ${day(T.p.bought)} at ${px(T.p.entry)}, ${pct(T.p.ret)} so far. It is sold after a close below the 100-day average (${px(s.m100)}) or in a storm.`];
  if (s.storm && r.z != null && r.z <= LINE_A) return ["Under its buy price already", "look", `It crossed the line on an earlier day, so it is not a new signal.${need.length ? " It would also need " + need.join(" and ") + "." : ""}`];
  if (s.storm && r.z != null && r.z <= -1.7) return ["Close to its buy price", "look", `A close at ${px(tickDown(tp))} or lower (${pct(tp / s.c - 1)}) ${need.length ? "would be a signal, but it would be skipped: it needs " + need.join(" and ") + "." : "is a buy: every other condition holds today."}`];
  if (tr && s.near) return ["Close to a trend buy (paper)", "look", `A profitable dividend payer within 5% of its 6-month high, stock model ${s.ml}. ${trendWait}`];
  return ["Nothing to do", "", `No rule has a signal close by. ${s.storm && ok(tp) ? `In this storm your plan would buy a close at ${px(tickDown(tp))} or lower (${pct(tp / s.c - 1)})${need.length ? ", but it would also need " + need.join(" and ") : ""}. ` : ""}${tr ? trendWait : s.paid ? "The trend book also needs a stock model score of 50 or more." : "The trend book buys only companies that pay dividends."}`];
}
function matters(s) {
  const f = s.f, sc = f && G.fin.sum.sectors ? G.fin.sum.sectors[f.sector || "Other"] || {} : {}, prof = !s.loss && (!f || f.profit !== false || !(s.r && s.r.loss)), gr = f ? f.ni_q != null ? f.ni_q : f.ni_y : null, de = f && f.de != null && sc.de != null ? f.de <= sc.de * .9 ? "less than" : f.de >= sc.de * 1.5 ? "more than" : "about as much as" : null, z = s.r ? s.r.z : null, trig = s.storm ? z != null && z <= LINE_A : s.high && s.up200;
  const L = [[5, null, s.storm ? `The market is in a ${WX[s.wx].toLowerCase()}. Your plan buys now; the trend book waits.` : `The market is ${WX[s.wx] === "Clouds" ? "cloudy" : "calm"}. The trend book may buy; your plan waits for a storm.`],
    [4, prof, prof ? `It makes money${f && f.years ? f.years_loss ? `, but lost money in ${f.years_loss} of the last ${f.years} years` : `, with no losing year in the last ${f.years}` : ""}.` : "It is losing money."],
    [4, s.ml == null ? null : s.mlOk, s.ml == null ? "The stock model has no score for it." : `The stock model gives it ${s.ml} of 100. 50 is needed.`],
    [4, s.paid, s.paid ? `It pays dividends${f && f.dy ? `, ${pct(f.dy, 1, false)} a year at this price` : ""}.` : "No dividend in the last 400 days, so the trend book skips it."],
    [4, trig, s.storm ? `Its stretch is ${num(z, 2)}. The buy line is −2.22.` : trig ? "The price is at the trend book's buy point: a 6-month high above the 200-day average." : `The price is not at its 6-month high (${px(s.h120)})${s.up200 ? "" : " and below its 200-day average"}.`],
    [2, de == null ? null : de !== "more than", de == null ? "No figure for its debt." : `It owes ${de} is usual for its sector.`],
    [1, null, `Never tested, only for understanding: ${f ? `price / earnings ${f.pe != null ? num(f.pe) + (sc.pe != null ? ` (sector ${num(sc.pe)})` : "") : "n/a"}, profit ${gr != null ? pct(gr, 0) + " against a year before" : "growth n/a"}, ` : ""}${s.rs != null ? `${s.rs >= 0 ? "ahead of" : "behind"} the market by ${pct(Math.abs(s.rs), 0, false)} over 60 sessions` : "strength n/a"}.`]];
  return `<ul class="matters">${L.map(a => `<li>${bars5(a[0])}${mark(a[1])}<span>${a[2]}</span></li>`).join("")}</ul><details><summary>Where this order comes from</summary><p class="note" style="margin-top:0">From trades in your own research, after costs. Dips bought in storms made +19.9% on average, in calm weather −9.3% (round 31). Dips in companies that lose money made −0.1%, in the others +5.3% (round 33). Trend buys with the best model scores made +8.4%, with the worst +2.1% (round 105). Trend buys in dividend payers made +5.3%, in the others +0.5% (round 104). Buying at the stretch line made +6.1%, on random days +1.2% (round 27). Debt helped in one period only (round 33).</p></details>`;
}
const gateRow = g => `<li>${mark(g[0])}<span>${g[1]}</span><b>${g[2]}</b></li>`;
function trendGates(s) {
  const L = [[!!s.r, "enough of it is traded", s.r ? "yes" : "no"], [s.paid, "paid a dividend in the last 400 days", s.ex ? dshort(s.ex) + " " + s.ex.slice(0, 4) : "none"], [!s.loss, "not losing money", s.loss ? "loss" : "profit"], [s.up200, "close above its 200-day average", px(s.m200)], [s.high, "close at its 6-month high", px(s.h120)], [s.mlOk, "stock model 50 or more", s.ml == null ? "n/a" : s.ml], [!s.storm, "no storm", WX[s.wx].toLowerCase()]], n = L.filter(g => g[0]).length;
  return `<details><summary>The trend book: ${n} of ${L.length} conditions hold</summary><ul class="gates">${L.map(gateRow).join("")}</ul><p class="note">Followed on paper only. It sells after a close below the 100-day average (${px(s.m100)} now), or everything at once when a storm begins.</p></details>`;
}
const edgeCard = (e, us) => `<div><h3>What usually followed</h3><p class="sub" style="margin-top:4px">Past cases with a stretch like this in weather like this, bought at the next open${us ? "" : " and held 40 sessions"}.</p><div class="stats">${stat(`<span class="${tone(e.gain)}">${pct(e.gain)}</span>`, "average result", "after costs")}${stat(Math.round(100 * e.win) + " in 100", "made money")}${stat(e.dip != null ? pct(e.dip) : "n/a", "usual dip on the way")}${stat(e.bad != null ? pct(e.bad) : "n/a", "1 in 10 dipped below this")}</div><p class="note">This describes the past, it does not predict this stock. It sorts good setups from bad ones no better than market momentum alone${us ? ", and no US prices went into it" : ", and did not separate them reliably in 2023 to 2026"}.</p></div>`;
/* what is left of a trade you already hold, where the daily file carries that reading */
function restCard() {
  const own = CT.own; if (!own) return ""; let q = null; for (const b of [G.D.live, G.D.fable, (G.D.replay || {}).live, (G.D.replay || {}).fable]) if (!q && b) q = (b.held || []).find(p => p.sym === own.sym && p.bought === own.bought && p.he40) || null; if (!q) return ""; const e = q.he40;
  return `<div><h3>The rest of this trade</h3><p class="sub" style="margin-top:4px">Past storm buys that stood where yours stands today, from today's close to their sale.</p><div class="stats">${stat(`<span class="${tone(e.rest)}">${pct(e.rest)}</span>`, "average result from here")}${stat(Math.round(100 * e.up) + " in 100", "were sold above today's close")}${stat(e.fur != null ? pct(e.fur) : "n/a", "usual further dip")}${stat(e.fur_bad != null ? pct(e.fur_bad) : "n/a", "1 in 10 dipped below this")}</div><p class="note">This describes the past and is not a reason to sell early. In the tests, selling when this number turned negative made the account worse.</p></div>`;
}
/* every signal of a rule in this stock, newest first */
function history(rows, what) {
  const R = rows.slice().sort((a, b) => b[0] - a[0]); if (!R.length) return ""; const B = R.filter(r => r[5] === 1), done = B.filter(r => r[8]), top = Math.max(.1, ...R.map(r => Math.abs(r[10] || 0)));
  const row = r => { const v = r[10], w = ok(v) ? Math.abs(v) / top * 50 : 0; return `<li class="hrow${r[5] === 1 ? "" : " off"}"><span><span class="t">${dfull(ymd(r[0]))}</span><span class="s">${r[5] === 1 ? `bought at ${px(r[7])}${r[8] ? `, sold ${dfull(ymd(r[8]))}` : ", still open"}` : "not bought: " + (NOTBUY[r[5]] || "skipped")}</span></span><span class="div" aria-hidden="true"><i style="${v >= 0 ? "left:50%" : `right:50%`};width:${w.toFixed(1)}%;background:var(--${v >= 0 ? "up" : "dn"})"></i></span><b class="${tone(v)}">${pct(v)}</b></li>`; };
  return `<div><h3>${what}</h3><p class="sub" style="margin-top:4px">${ways(R.length, "signal")} since ${ymd(R[R.length - 1][0]).slice(0, 4)}, ${B.length} bought${done.length > 1 ? `. ${done.filter(r => r[10] > 0).length} of the ${done.length} finished ones made money, ${pct(done.reduce((a, r) => a + r[10], 0) / done.length)} on average` : done.length ? `. The one that finished made ${pct(done[0][10])}` : ""}. After costs, on past prices.</p><ul class="list">${R.slice(0, 5).map(row).join("")}</ul>${R.length > 5 ? `<details><summary>All ${R.length}</summary><ul class="list" style="margin-top:0">${R.slice(5).map(row).join("")}</ul></details>` : ""}</div>`;
}
function cardsSA() {
  const s = stand(), v = verdict(s), A = book("sa", "A"), T = book("sa", "trendR"), hA = A ? history(A.rows.filter(r => String(r[1]) === CT.sym), "Strategy A in this stock") : "", hT = T ? history(T.rows.filter(r => String(r[1]) === CT.sym), "The trend book in this stock") : "", side = (CT.edge && !CT.own ? edgeCard(CT.edge) : "") + restCard();
  return `<section class="sec"><div class="wrap cols two"><div><h2 class="v-${v[1]}">${esc(v[0])}</h2><p class="sub">${v[2]}</p><h3 style="margin-top:26px">What matters most, in order</h3>${matters(s)}${s.r ? `<p style="margin-top:4px"><button type="button" class="link" data-weigh="${esc(CT.sym)}">Put it on the scale ›</button></p>` : ""}${trendGates(s)}</div><div class="stackr">${side}<div><h3>The company</h3>${G.fin ? facts(CT.sym) : `<p class="note">${esc(G.finErr || "Loading the accounts…")}</p>`}</div></div></div></section>${hA || hT ? `<section class="sec"><div class="wrap cols two">${hA}${hT}</div></section>` : ""}`;
}
function cardsUS() {
  const r = scanRow(CT.sym, "us"), W = G.U.weather, S = CT.S, h = paperUS(CT.sym), storm = wxOf(W.ms) >= 2; if (!r) return "";
  const v = h ? ["It holds this share", `Bought ${day(h.bought)} at ${px(h.entry)}, ${pct(h.ret)} so far. It is sold when the stretch is back to 0${h.sellpx != null ? ` (a close of ${px(h.sellpx)} or higher)` : ""}, or by ${day(h.latest)}.`] : r.z <= LINE_SW ? ["Under its buy line already", `The stretch is ${num(r.z, 2)}. It crossed on an earlier day, so it is not a new signal.`] : ["For watching only", `The stretch is ${num(r.z, 2)}. ${ok(r.line) ? `A close at ${px(r.line)} or lower (${pct(r.need)}) ${storm ? "is a signal for the paper book" : "would be a signal in a storm"}.` : "Its buy line is more than a quarter away."}`];
  const he = h && h.he, tr = CT.marks.P.slice().sort((a, b) => b.k0 - a.k0);
  return `<section class="sec"><div class="wrap cols two"><div>${usChartCard(CT.sym)}<h3 style="margin-top:28px">The older US paper book</h3><p class="sub"><b>${v[0]}.</b> ${v[1]} Nothing US is traded.</p><ul class="gates" style="margin-top:18px">${[[storm, "storm weather in the US 200", num(W.ms, 2)], [!r.new, "3 years of prices or more", r.new ? "no" : "yes"]].map(gateRow).join("")}</ul><p class="note">The US test uses prices only: no stock model, no market model and no company accounts.</p>${he ? `<h3 style="margin-top:26px">The rest of this trade</h3><div class="stats">${stat(`<span class="${tone(he.edge)}">${pct(he.edge)}</span>`, "average result from here")}${stat(Math.round(100 * he.up) + " in 100", "were sold above this close")}${stat(he.fur != null ? pct(he.fur) : "n/a", "usual further dip")}</div><p class="note">From past trades in other markets. It describes the past.</p>` : ""}</div>
    <div>${CT.edge && !h ? edgeCard(CT.edge, true) : ""}<h3 style="${CT.edge && !h ? "margin-top:26px" : ""}">Paper trades in this stock</h3>${tr.length ? `<ul class="list">${tr.map(t => `<li class="item"><span><span class="t">${dfull(t.in)}</span><br><span class="s">at ${px(t.p0)}${t.out ? `, sold ${dfull(t.out)}` : ", still open"}</span></span><b class="${tone(t.ret)}">${pct(t.ret)}</b></li>`).join("")}</ul>` : '<p class="note">None in the last 380 sessions.</p>'}</div></div></section>`;
}

/* ---- the picker and the layers ---- */
let pkQ = "";
const pkRow = r => `<li><button type="button" class="item" data-open="${esc(r.sym)}" data-mk="${G.mkt}"><span><span class="t">${esc(G.mkt === "us" ? tidy(r.name) : nameOf(r.sym))}</span><br><span class="s">${esc(r.sym)}${r.sec ? " · " + esc(r.sec) : ""}</span></span><span class="v">${px(r.c)}<br><span class="s ${tone(r.chg)}">${pct(r.chg)}</span></span></button></li>`;
function pkList() {
  const d = X(); if (!d) return '<p class="note">Loading…</p>'; const L = d.scan || [], q = pkQ.trim().toLowerCase(), by = s => L.find(r => r.sym === s), grp = (t, R) => R.length ? `<h3 style="margin-top:18px">${t}</h3><ul class="list" style="margin-top:6px">${R.map(pkRow).join("")}</ul>` : "";
  if (q) { const R = L.filter(r => r.sym.toLowerCase().includes(q) || String(r.name).toLowerCase().includes(q) || nameOf(r.sym, G.mkt).toLowerCase().includes(q)); return R.length ? `<ul class="list">${R.slice(0, 40).map(pkRow).join("")}</ul>` : '<p class="note" style="margin-top:14px">No stock with that name or number.</p>'; }
  const us = G.mkt === "us", own = us ? Object.keys(heldNow()) : holdings().map(h => h.sym), old = us ? L.filter(r => paperUS(r.sym)) : [];
  return grp(us ? "Running favourites" : "You hold", own.map(by).filter(Boolean)) + grp("Saved", G.fav.map(by).filter(Boolean)) + (G.mkt === "us" && usNow() ? grp("Favourites and the closest", usToday(() => usFavs().slice(0, 8).concat(usNext().slice(0, 5))).map(p => p.r)) : us ? "" : grp("Closest to a buy", L.slice(0, 6))) + grp("In the older US paper book", old) + grp("All, by name", L.slice().sort((a, b) => nameOf(a.sym, G.mkt).localeCompare(nameOf(b.sym, G.mkt))));
}
const openPicker = () => { pkQ = ""; openSheet("Choose a stock", `<div class="tools" style="margin-top:0">${seg("pkmk", [["sa", "Saudi"], ["us", "US 200"]], G.mkt, "Market")}<input id="pk-q" class="fld" type="search" placeholder="Name or number" aria-label="Find a stock" autocomplete="off"></div><div id="pklist">${pkList()}</div>`); };
INPUT["pk-q"] = v => { pkQ = v; $("#pklist").innerHTML = pkList(); };
function openLayers() {
  const rows = Object.keys(LAYER).filter(k => !LAYER[k][3] || LAYER[k][3] === CT.mk), sw = k => `<li><button type="button" class="lay" role="switch" aria-checked="${CT.on.has(k)}" data-layer="${k}"><i style="--c:var(--${LAYER[k][2]})"></i><span><b>${LAYER[k][0]}</b><small>${LAYER[k][1]}</small></span><u></u></button></li>`;
  openSheet("What the chart shows", `<div style="margin:6px 0 4px">${seg("kind", [["candles", "Candles"], ["line", "Line"]], CT.kind, "How prices are drawn")}</div><p class="note">A candle is one day: its body runs from the opening to the closing price, the thin line from the lowest to the highest. Green closed higher, red lower. Zoomed out, days become a line.</p><h3 style="margin-top:18px">On the price</h3><ul class="lays">${rows.filter(k => !PANE[k]).map(sw).join("")}</ul><h3 style="margin-top:18px">Under the price</h3><ul class="lays">${rows.filter(k => PANE[k]).map(sw).join("")}</ul>`);
}
/* full screen: the same chart, moved into a dialog that covers the page; turned sideways on a phone if you like */
function fullChart(onoff) {
  const d = $("#full"), b = $("#ctbox"); CT.full = onoff; CT.hover = null; CT.lo = null; if (onoff) { $("#fullin").append(b); d.showModal(); } else { CT.rot = false; d.classList.remove("rot"); $("#cthead").after(b); if (d.open) d.close(); $("#cvbox")._h = null; }
  const i = $("[data-full]", b); i.innerHTML = onoff ? CROSS : ICON.full; i.setAttribute("aria-label", onoff ? "Close full screen" : "Full screen"); $("#ro")._k = null; setRange(rangeNow(), true); preSee();
}
