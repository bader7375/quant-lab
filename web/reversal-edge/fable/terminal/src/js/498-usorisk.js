/* ---------- US options, the tab "My risk": what happens to all promises at once when the whole market falls. Sums, not forecasts.
   How far a share follows the market, and what a promise then costs, was tested on US shares of 2000 to 2019 (research round 145, crash145.json; numbers: OR.crash). The list of promises stays in this browser. ---------- */
const RK = Object.assign({ m: -10, cash: null, list: [], lim: "4", n: 10 }, (() => { try { return JSON.parse(store.get("optbook") || "{}"); } catch (e) { return {}; } })(), { open: null, draw: null, seen: [], say: "" });
const rkKeep = () => store.set("optbook", JSON.stringify({ m: RK.m, cash: RK.cash, list: RK.list, lim: RK.lim, n: RK.n }));
Object.assign(MEAN, {
  crashsum: ["A sum, not a forecast", "I take today's prices, push the average share down by the figure you chose, let each share follow as far as it usually does, and make every promise dearer, because in a crash everybody wants insurance. It says what would happen, not that it will, and not how likely it is."],
  brokermin: ["What the broker wants", "The least money a US broker must hold for a sold promise: its price now, plus 10% to 20% of the share's price. When your account holds less, the broker may close everything at once, at any price, without asking you. Many brokers ask for more."],
  crashmoney: ["Crash money", "What a fall of the whole market by 20% may cost you, as a part of all your money. 4% is about what safe US bills pay in one year. So one crash takes one year of safe interest."],
  covered: ["You own the shares", "A sold call is only shown with the 100 shares behind it. Without them the loss has no limit."]
});

/* ---------- the sums ---------- */
const rkPhi = x => { const t = 1 / (1 + .2316419 * Math.abs(x)), d = .3989422804 * Math.exp(-x * x / 2), p = d * t * (.31938153 + t * (-.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429)))); return x > 0 ? 1 - p : p; };
/* the price of one promise for one share: S = price of the share, K = the line, v = its swing in a year, days = days left */
function rkOpt(S, K, v, days, put) { if (days <= 0 || v <= 0) return Math.max(put ? K - S : S - K, 0); const w = v * Math.sqrt(days / 365), a = Math.log(S / K) / w + w / 2, q = K * rkPhi(w - a) - S * rkPhi(-a); return Math.max(put ? q : q + S - K, 0); }
/* the swing that belongs to a price */
function rkSwing(price, S, K, days, put) { let a = .02, b = 4; if (!(price > rkOpt(S, K, a, days, put))) return a; for (let i = 0; i < 50; i++) { const c = (a + b) / 2; if (rkOpt(S, K, c, days, put) < price) a = c; else b = c; } return (a + b) / 2; }
/* how far the share goes when the average share goes 1%: the last 250 sessions; never under 0.6, because calm shares fall too, never over 2.5 */
function rkBeta(F, q) { if (q.beta) return q.beta; let k = 0, sx = 0, sy = 0, xx = 0, xy = 0; for (let i = Math.max(1, F.T - 250); i < F.T; i++) { const x = F.av[i], y = q.rc[i]; if (x !== x || y !== y) continue; k++; sx += x; sy += y; xx += x * x; xy += x * y; } const v = xx - sx * sx / k; return q.beta = k >= 60 && v > 0 ? clamp((xy - sx * sy / k) / v, .6, 2.5) : 1.3; }
/* insurance gets dearer when the market falls: the swing that buyers pay for, times this (from the S&P 500 and its fear index, 2002 to 2019, turned into prices of single shares by this project's own price formula) */
const RKDEAR = [[0, 1], [.05, 1.23], [.10, 1.61], [.20, 2.62], [.30, 3.81]];
const rkDear = m => { const f = Math.max(0, -m); let i = 1; while (i < 4 && f > RKDEAR[i][0]) i++; const [a, b] = [RKDEAR[i - 1], RKDEAR[i]]; return Math.min(3.81, a[1] + (f - a[0]) / (b[0] - a[0]) * (b[1] - a[1])); };
/* one promise after a move m of the average share. out = the result when everything is closed at once (the pay counted), last = when prices stay there until the last day, need = what the broker wants to hold */
function rkAfter(q, m) {
  const S = q.S * Math.exp(q.beta * Math.log(1 + m)), at = rkOpt(S, q.K, q.v * rkDear(m), q.days, q.put), end = rkOpt(S, q.K, 0, 0, q.put), u = 100 * q.n, own = q.put ? 0 : S - q.S;
  return { S, x: S / q.S - 1, out: u * (own + q.pay - at), last: u * (own + q.pay - end), need: q.put ? u * (at + Math.max(.2 * S - Math.max(S - q.K, 0), .1 * q.K)) : 0, broke: q.put ? S < q.K : S > q.K };
}
const rkSum = (L, m, k) => L.reduce((s, q) => s + rkAfter(q, m)[k], 0);
/* the whole money for all floors; and the fall from which the broker may close everything, null = not even at 60% */
const rkFull = L => L.reduce((s, q) => s + (q.put ? 100 * q.n * q.K : 0), 0);
function rkForced(L, cash) { if (rkSum(L, 0, "need") > cash) return 0; if (rkSum(L, -.6, "need") <= cash) return null; let a = 0, b = .6; for (let i = 0; i < 40; i++) { const c = (a + b) / 2; if (rkSum(L, -c, "need") > cash) b = c; else a = c; } return b; }

/* ---------- the promises ---------- */
/* an example for an empty list: five shares that everybody knows, of an ordinary price, floors that the page calls 95 of 100, at the fair pay */
const RKEX = ["KO", "INTC", "DIS", "UBER", "BAC", "NKE", "CSCO", "PFE", "WMT", "PYPL", "SBUX", "NFLX", "T", "XOM"];
function rkExample(F, E) {
  const D = ovDate(); if (!D) return []; const L = E.rows.filter(p => p.c > 12 && p.c < 120 && !(p.rep.known && uoInside(p.rep, D.h) >= .5)).sort((a, b) => (RKEX.indexOf(a.sym) + 99) % 99 - (RKEX.indexOf(b.sym) + 99) % 99 || (b.r.dv || 0) - (a.r.dv || 0)), O = [];
  for (const p of L) { if (O.length === 5) break; const x = uoDist(p, D.h, 95, "d"), st = ovStep(p.c); if (x == null || x > .5) continue; const K = +(Math.floor(p.c * (1 - x) / st) * st).toFixed(2); if (!(K > 0)) continue; O.push(rkMake(p, "d", K, D.d, 1, ovFair(p, D.h, 1 - K / p.c, "d") * p.c)); }
  return O;
}
/* a promise as it is kept: mult = how much more swing was paid for than the forecast saw, so that at today's prices the promise costs what was paid for it */
function rkMake(p, s, K, d, n, pay) { const F = uoFacts(), days = Math.max(1, daysBetween(ovAsof(), d)), h = Math.max(1, uoFrom(F.cal, d) - (F.T - 1)), y = uoSwing(p, h).day * Math.sqrt(252); return { id: p.sym + s + K + d, sym: p.sym, s, K, d, n, pay: +pay.toFixed(2), on: ovAsof(), mult: +clamp(rkSwing(pay, p.c, K, days, s === "d") / y, .6, 2.5).toFixed(3) }; }
/* the list with today's prices. ex = it is the example; done = promises whose last day is over */
function rkBook() {
  const F = uoFacts(), D = ovDate(); if (!F || !D) return null; const key = [F.T, D.d, UO.iv ? 1 : 0, JSON.stringify(RK.list)].join("|"); if (RK.k === key && RK.of === F.of) return RK.b;
  const E = uoEve(F.T - 1), ex = !RK.list.length, a = ovAsof(), all = (ex ? rkExample(F, E) : RK.list).map(x => {
    const p = E.by[x.sym], put = x.s === "d", days = daysBetween(a, x.d), q = { ...x, put, p, name: p ? tidy(p.r.name || p.sym) : x.sym, days }; if (!p) return { ...q, gone: 1 };
    if (days <= 0) { const t = F.cal.indexOf(x.d), e = t >= 0 && t < F.T ? Math.exp(F.by[x.sym].lc[t]) : null; return { ...q, over: 1, e }; }
    const h = Math.max(1, uoFrom(F.cal, x.d) - (F.T - 1)); return { ...q, S: p.c, h, v: x.mult * uoSwing(p, h).day * Math.sqrt(252), beta: rkBeta(F, p.q) };
  });
  RK.k = key; RK.of = F.of; return RK.b = { ex, all, L: all.filter(q => q.v), done: all.filter(q => q.over || q.gone) };
}
const rkCash = B => RK.cash != null && !B.ex ? RK.cash : Math.ceil(rkFull(B.L) / 1000) * 1000;
const rkUsd = v => Math.abs(v) < .5 ? "$0" : (v < 0 ? "−" : "+") + usd(Math.abs(v)), rkMove = m => (m > 0 ? "rises " : "falls ") + Math.abs(m) + "%";
const rkLine = q => `${q.put ? "buy" : "hand over"} at ${ovPx(q.K)} · ${dshort(q.d)} · ${ways(q.n, "contract")}`;

/* the room that the dollars beside a picture need */
const rkRoom = V => Math.max(46, Math.round(10 + 6.8 * Math.max(...V.map(v => usd(Math.abs(v)).length + (v < 0 ? 1 : 0)))));

/* ---------- the curve: pull the whole market with a finger ---------- */
FIG.rkcurve = (el, W) => {
  const B = rkBook(); if (!B || !B.L.length) { el.innerHTML = `<div class="opwait"></div>`; return; }
  const small = W < 560, H = small ? 268 : 320, R = W - 8, T = 16, Bt = H - 46, lo = -.4, hi = .2, N = 60, X = Array.from({ length: N + 1 }, (_, i) => lo + (hi - lo) * i / N), Y = X.map(m => rkSum(B.L, m, "out")), y1 = Math.max(...Y, 0), y0 = Math.min(...Y), up = y1 + (y1 - y0) * .08, dn = y0 - (y1 - y0) * .04, tk = steps(dn, up, small ? 4 : 5), L = el._L = rkRoom(tk), x = m => L + (m - lo) / (hi - lo) * (R - L), y = v => T + (up - v) / (up - dn) * (Bt - T), z = y(0), m = RK.m / 100, at = q => rkSum(B.L, q, "out");
  const area = s => { const A = X.map((q, i) => [x(q), y(s > 0 ? Math.max(Y[i], 0) : Math.min(Y[i], 0))]); return `M${f1(x(lo))} ${f1(z)}` + A.map(a => `L${f1(a[0])} ${f1(a[1])}`).join("") + `L${f1(x(hi))} ${f1(z)}Z`; }, ticks = tk.filter(v => Math.abs(y(v) - z) > 13);
  let g = ticks.map(v => `<path class="grid" d="M${L} ${f1(y(v))}H${R}"/>` + txt(L - 6, y(v) + 4.5, (v < 0 ? "−" : "") + usd(Math.abs(v)), { a: "end" })).join("") + `<path d="${area(1)}" fill="var(--up)" fill-opacity=".28"/><path d="${area(-1)}" fill="var(--dn)" fill-opacity=".2"/><path d="M${L} ${f1(z)}H${R}" stroke="var(--mut)"/>` + txt(L - 6, z + 4.5, "0", { a: "end" });
  /* the broker's limit */
  const cash = rkCash(B), f = rkForced(B.L, cash); if (f != null && f < .4) g += `<rect x="${L}" y="${T}" width="${f1(Math.max(0, x(-f) - L))}" height="${Bt - T}" fill="var(--dn)" fill-opacity=".09"/><path d="M${f1(x(-f))} ${T}V${Bt}" stroke="var(--dn)" stroke-width="1.6" stroke-dasharray="4 4"/>` + txt(x(-f) - 6, T + 12, f < .02 ? "" : "broker may close all", { a: "end", c: "halo" });
  g += `<path d="${path(X.map((q, i) => [x(q), y(Y[i])]))}" fill="none" stroke="var(--ink)" stroke-width="2.4" stroke-linejoin="round"/>`;
  /* what the S&P 500 really did within a month */
  const FL = OR.falls.map(([d, v]) => [v / 100, d]), nm = d => d.slice(0, 4); g += FL.map(([v]) => `<path d="M${f1(x(v))} ${Bt - 5}V${Bt + 5}" stroke="var(--och)" stroke-width="2.4"/>`).join("") + txt(x(FL[0][0]), Bt + 19, nm(FL[0][1]), { a: "end", c: "ink2" }) + txt(x(FL[1][0]) + 3, Bt + 19, nm(FL[1][1]), { c: "ink2" }) + txt(x(-.195), Bt + 19, FL.slice(2).map(q => nm(q[1])).sort().map((q, i) => i ? "’" + q.slice(2) : q).join(" "), { c: "ink2" });
  g += (small ? [-.4, -.2, 0, .2] : [-.4, -.3, -.2, -.1, 0, .1, .2]).map(v => txt(x(v), H - 5, v ? pct(v, 0) : "today", { a: v === lo ? "start" : v === hi ? "end" : "middle" })).join("") + `<path d="M${L} ${Bt}H${R}" stroke="var(--line2)"/>`;
  const v = at(m), px = x(m), py = y(v), t = rkUsd(v), left = px > W * .62 || (m < 0 && px > W * .45), tw = t.length * 10.5; g += `<path d="M${f1(px)} ${T}V${Bt}" stroke="var(--ink)" stroke-width="1.4" stroke-dasharray="2 3"/><circle cx="${f1(px)}" cy="${f1(py)}" r="11" fill="${v < 0 ? "var(--dn)" : "var(--up)"}" stroke="var(--bg)" stroke-width="3"/>`;
  g += `<text x="${f1(clamp(left ? px - 17 : px + 17, L + (left ? tw : 0) + 4, R - (left ? 0 : tw)))}" y="${f1(clamp(py + (v < 0 && !left ? -8 : 6), T + 14, Bt - 8))}" text-anchor="${left ? "end" : "start"}" class="rkval halo">${t}</text>`;
  el.innerHTML = svg(W, H, g, `Your result in dollars when the whole market moves between −40% and +20%. At ${pct(m, 0)}: ${t}. Orange marks: the deepest falls of the S&P 500 within a month since 1988.`);
  const s = $("svg", el); if (el._ev) return; el._ev = 1; el.classList.add("sddrag"); let on = null; const to = e => { const b = $("svg", el).getBoundingClientRect(), w = el._w, q = (e.clientX - b.left) * w / b.width; rkGo(clamp(Math.round(100 * (lo + (q - el._L) / (w - 8 - el._L) * (hi - lo))), -40, 20)); };
  el.addEventListener("pointerdown", e => { on = e.pointerId; to(e); }); el.addEventListener("pointermove", e => { if (on === e.pointerId) to(e); }); for (const k of ["pointerup", "pointercancel", "pointerleave"]) el.addEventListener(k, e => { if (on === e.pointerId) { on = null; rkKeep(); } });
};
/* the picture, the words and the tracks after a new move of the market */
function rkGo(m) { if (m === RK.m) return; RK.m = m; redraw("rkcurve"); const s = $("#rksay"); if (s) s.innerHTML = rkSay(); rkTracks(); $$("[data-rkm]").forEach(b => b.setAttribute("aria-pressed", +b.dataset.rkm === m)); }
function rkSay() {
  const B = rkBook(); if (!B) return ""; const m = RK.m / 100, R = B.L.map(q => ({ q, ...rkAfter(q, m) })), out = R.reduce((s, r) => s + r.out, 0), last = R.reduce((s, r) => s + r.last, 0), pay = B.L.reduce((s, q) => s + 100 * q.n * q.pay, 0), W = R.slice().sort((a, b) => a.out - b.out)[0], lost = R.reduce((s, r) => s + Math.min(r.out, 0), 0), n = R.filter(r => r.broke).length, cash = rkCash(B), need = R.reduce((s, r) => s + r.need, 0), f = rkForced(B.L, cash), full = rkFull(B.L), many = B.L.length > 1;
  const li = [];
  if (RK.m && W.out < -1) li.push(many ? `<b>Hurts most: ${esc(W.q.name)}.</b> ${Math.round(100 * W.out / lost)}% of the loss. It ${W.x < 0 ? "falls" : "rises"} ${num(Math.abs(100 * W.x), 0)}%.` : `<b>${esc(W.q.name)} ${W.x < 0 ? "falls" : "rises"} ${num(Math.abs(100 * W.x), 0)}%.</b> That is how far it usually follows the market.`);
  if (RK.m) li.push(n ? `<b>${n === B.L.length && many ? "All" : n} of ${B.L.length} ${n === 1 && B.L.length === 1 ? "line breaks" : "lines break"}.</b> ${n > 2 ? "They break together, that is what a crash does." : ""}` : `<b>${many ? "No line breaks yet." : "Your line does not break yet."}</b> ${out < -1 ? `But the ${many ? "promises already cost" : "promise already costs"} more than you were paid, because insurance gets dearer.` : ""}`);
  if (RK.m) li.push(`<b>If the market stays there</b> until the last day${many ? "s" : ""}: ${rkUsd(last)}.`);
  if (full) li.push(need > cash ? `<b class="v-bad">The broker wants ${usd(need)}</b>, you have ${usd(cash)}. It may ${term("brokermin", "close everything")} without asking.` : `<b>The broker wants ${usd(need)}</b>, you have ${usd(cash)}. Enough. ${f == null ? "Even in a deep crash nobody can force you out." : f > .4 ? "" : `From a fall of about ${Math.round(100 * f)}% on it may ${term("brokermin", "close everything")}.`}`);
  return `<p class="rkover">${RK.m ? `If the whole market ${rkMove(RK.m)} tomorrow` : "If nothing moves"}</p><p class="rkbig"><b class="${out < -1 ? "dn" : out > 1 ? "up" : ""}">${rkUsd(out)}</b><span>for ${many ? `all ${B.L.length} promises together` : "your promise"}. The ${usd(pay)} you were paid is already counted.</span></p><ul class="list limits rkli">${li.map(t => `<li>${t}</li>`).join("")}</ul>`;
}

/* ---------- a track for each promise: the dot runs as far as the share, the mark is your line ---------- */
const RKLO = -.62, RKHI = .32, rkAt = x => clamp((x - RKLO) / (RKHI - RKLO), 0, 1) * 100;
function rkRows() {
  const B = rkBook(); if (!B) return ""; return B.all.map((q, i) => {
    if (q.gone || q.over) { const held = q.e == null ? null : q.put ? q.e >= q.K : q.e <= q.K; return `<li><div class="rkrow over"><span class="r"><b class="nm">${esc(q.name)}</b><span class="mut">${q.gone ? "no price" : held == null ? "over" : held ? "held" : "broke"}</span></span><span class="s">${rkLine(q)}${q.e != null ? `. It ended at ${ovPx(q.e)}` : ""}</span><button type="button" class="link" data-rkdel="${esc(q.id)}">Remove</button></div></li>`; }
    const me = RK.open === q.id; return `<li><button type="button" class="rkrow" data-rkopen="${esc(q.id)}" aria-expanded="${me}"><span class="r"><b class="nm">${esc(q.name)}</b><b class="rkout" data-i="${i}"></b></span><span class="trk rktrk" aria-hidden="true"><u style="left:${rkAt(0).toFixed(1)}%"></u><i></i><s style="left:${rkAt(q.K / q.S - 1).toFixed(1)}%;border-color:${ovCol(q.s)}"></s><b></b></span><span class="s r"><span>${rkLine(q)}</span><em>${num(q.beta, 1)}× market</em></span></button>${me ? rkEdit(B, q) : ""}</li>`; }).join("");
}
function rkTracks() {
  const B = rkBook(); if (!B) return; $$(".rkout").forEach(o => { const q = B.all[+o.dataset.i], r = rkAfter(q, RK.m / 100), w = o.closest(".rkrow"), a = rkAt(r.x), z = rkAt(0), t = $(".rktrk", w); o.textContent = rkUsd(r.out); o.className = "rkout " + (r.out < -.5 ? "dn" : r.out > .5 ? "up" : ""); $("i", t).style.cssText = `left:${Math.min(a, z).toFixed(1)}%;width:${Math.abs(a - z).toFixed(1)}%`; $("b", t).style.left = a.toFixed(1) + "%"; t.classList.toggle("bad", r.broke); });
}
function rkEdit(B, q) {
  if (B.ex) return `<div class="rkedit"><p class="note">This is only an example. Find a share, choose its line and tap “Add to my risk”.</p><button type="button" class="btn quiet" data-oppick="${esc(q.sym)}">Look at ${esc(q.name)}</button></div>`;
  return `<div class="rkedit"><div class="row wrapx"><span class="rkn"><button type="button" class="opstep" data-rkn="-1" data-id="${esc(q.id)}" aria-label="One contract less">−</button><b>${ways(q.n, "contract")}</b><button type="button" class="opstep" data-rkn="1" data-id="${esc(q.id)}" aria-label="One contract more">+</button></span><button type="button" class="link" data-rkdel="${esc(q.id)}">Remove</button></div><p class="note">You were paid ${usd(100 * q.n * q.pay)} on ${dshort(q.on)}. ${q.put ? `The whole money for this floor: ${usd(100 * q.n * q.K)}.` : `The ${100 * q.n} ${term("covered", "shares you own")} are counted too.`}</p></div>`;
}

/* ---------- how many may I sell? Four limits, the smallest one decides ---------- */
const RKLIM = [["4", "4%"], ["10", "10%"], ["20", "20%"]];
function rkMany() {
  const d = ovDeal(), B = rkBook(); if (!d || !B) return null; const q = { ...rkMake(d.r.p, d.s, d.k, d.D.d, 1, d.bid), put: d.s === "d" }, F = uoFacts(); Object.assign(q, { S: d.r.c, days: Math.max(1, daysBetween(ovAsof(), d.D.d)), v: q.mult * uoSwing(d.r.p, d.D.h).day * Math.sqrt(252), beta: rkBeta(F, d.r.p.q) });
  const mine = B.ex ? [] : B.L, c = Math.max(1, -rkAfter(q, -.2).out), all = owPot(), M = +RK.lim / 100 * all, open = L => Math.max(0, -rkSum(L, -.2, "out")), free = Math.max(0, all - rkFull(mine));
  const by = [["Crash money, for all promises", (M - open(mine)) / c], ["A fifth of it for one company", (M / 5 - open(mine.filter(z => z.sym === q.sym))) / c], ["Half of it for one last day", (M / 2 - open(mine.filter(z => z.d === q.d))) / c], [q.put ? "Money to buy the shares" : "Money for the 100 shares", free / (100 * (q.put ? q.K : q.S))]].map(([t, v]) => [t, Math.max(0, v)]), n = Math.floor(Math.min(...by.map(b => b[1])) + 1e-9), stop = by.reduce((a, b) => b[1] < a[1] ? b : a);
  return { d, q, c, M, all, by, n, stop, need: Math.max(5 * c / (+RK.lim / 100), 100 * (q.put ? q.K : q.S)) };
}
function rkManySay() {
  const o = rkMany(); if (!o) return ""; const top = clamp(Math.max(...o.by.map(b => b[1])), 1.5, 12) * 1.05, one = (100 / top).toFixed(1);
  return `<div class="rkn1"><b>${o.n}</b><span>${o.n === 1 ? "contract" : "contracts"} of ${esc(o.d.r.name)}, ${o.q.put ? "floor" : "ceiling"} ${ovPx(o.d.k)}, at most.</span></div><div class="rkby" role="img" aria-label="${o.by.map(b => `${b[0]}: ${num(b[1])}`).join("; ")}">${o.by.map(b => `<div class="${b === o.stop ? "on" : ""}"><span>${b[0]}</span><span class="b"><span class="t"><i style="width:${clamp(100 * b[1] / top, .8, 100).toFixed(1)}%"></i><u style="left:${one}%"></u></span><b>${b[1] >= 12 ? "12+" : num(Math.floor(b[1] * 10) / 10)}</b></span></div>`).join("")}</div>
    <p class="note">So many contracts each limit allows. The thin mark is one contract. ${o.n ? `The shortest bar decides. ` : `One contract is already too much. You would need about ${usd(Math.ceil(o.need / 1000) * 1000)}. `}If the market falls 20%, one contract costs about ${usd(o.c)}. Your ${term("crashmoney", "crash money")} is ${usd(o.M)}. It can still get worse than that.</p>`;
}

/* ---------- how many break together: a month from the past, drawn by chance ---------- */
const rkMonths = () => { const M = ovMonths(); return ON.months.d.map((v, i) => [v[0], M[i]]); };
FIG.rkdraw = (el, W) => {
  const n = RK.n, d = RK.draw, k = d == null ? 0 : Math.round(rkMonths()[d][0] / 100 * n), c = Math.min(n, 10), r = Math.min(15, (W - 8) / c / 2 - 4), st = 2 * r + 8, H = Math.ceil(n / c) * st + 4; el.innerHTML = svg(W, H, Array.from({ length: n }, (_, i) => `<circle cx="${f1(4 + r + (i % c) * st)}" cy="${f1(4 + r + Math.floor(i / c) * st)}" r="${f1(r)}" fill="${d == null ? "var(--opoff)" : i < k ? "var(--dn)" : "var(--pet)"}"/>`).join(""), d == null ? "No month drawn yet" : `${k} of ${n} broke`);
};
function rkDrawSay() {
  const M = rkMonths(), n = RK.n, s = M.map(m => m[0]).sort((a, b) => a - b), at = q => Math.round(s[Math.min(s.length - 1, Math.floor(q * s.length))] / 100 * n), none = s.filter(v => v / 100 * n < .5).length, w = M.reduce((a, b) => b[0] > a[0] ? b : a);
  if (RK.draw == null) return `<b>${none} of ${M.length} months were quiet: none broke.</b><span>In one month out of twenty ${at(.95)} or more of ${n} broke. In the worst, ${ovMonName(w[1])}, ${Math.round(w[0] / 100 * n)} of ${n}.</span>`;
  const m = M[RK.draw], k = Math.round(m[0] / 100 * n), q = RK.seen; return `<b>${ovMonName(m[1])}: ${k ? `${k} of ${n} broke` : "none broke"}.</b><span>You drew ${ways(q.length, "month")}: ${q.filter(v => !v).length} quiet, the worst had ${Math.max(...q)} of ${n}.${q.length > 7 && q.filter(v => !v).length / q.length > .5 ? " Many quiet months say nothing about the next one." : ""}</span>`;
}

/* ---------- the tab ---------- */
function rkView() {
  const B = rkBook(); if (!B) return ovAnswer(); const o = ovDeal(), pre = [-5, -10, -20, -30, 10];
  return `<h2>If everything falls together</h2><p class="sub">Each promise alone looks safe. In a crash nearly all shares fall at once. Pull the whole market down with your finger and see what all your promises then cost.</p>
    ${B.ex ? `<div class="rkex"><b>An example, not yours.</b> <span>Five well-known shares, one floor each, at today’s prices. Your own list starts when you choose a share under “Find” and tap “Add to my risk”.</span> <button type="button" class="link opin" data-optab="find">Find a share</button></div>` : ""}
    <div class="cols two rktop"><div>${B.L.length ? `<div class="seg fit rkpre" role="group" aria-label="How far the market moves">${pre.map(m => `<button type="button" data-rkm="${m}" aria-pressed="${m === RK.m}">${m > 0 ? "+" : "−"}${Math.abs(m)}%</button>`).join("")}</div>${fig("rkcurve", "Your result when the whole market moves")}${legend([["var(--och)", "really happened within one month (S&amp;P 500)", "bx"]])}` : `<p class="sub">All promises on your list are over. Remove them below and add new ones.</p>`}</div><div id="rksay" aria-live="polite">${B.L.length ? rkSay() : ""}</div></div>
    <div class="rkbox"><h3>${B.ex ? "The five promises of the example" : "Your promises"}</h3><p class="note" style="margin-top:4px">The dot is the share, the dashed mark is your line. Red: the line is broken. 2× market: the share moves twice as far as the average share. Tap one to change it.</p><ul class="rkrows" id="rkrows">${rkRows()}</ul>${B.ex ? "" : `<div class="rkcash"><label for="rkcash">Money kept ready for these promises, in dollars</label><input id="rkcash" class="fld" inputmode="numeric" autocomplete="off" value="${rkCash(B).toLocaleString("en-US")}"><p class="note">${RK.cash == null ? "I filled in the whole money for all floors. That is the safe way." : `The whole money for all floors would be ${usd(rkFull(B.L))}.`}</p></div>`}</div>
    <div class="cols two rkbox"><div><h2>How many may I sell?</h2><p class="sub">Four limits, so that no single crash, company or day can ruin you. The smallest one decides.</p>
      <div class="opask owask rkask"><div><p class="opq">A crash may cost me</p>${seg("rklim", RKLIM, String(RK.lim), "How much of all my money a crash may cost", true)}</div><div><p class="opq">of all my money, in dollars</p><input id="rkpot" class="fld" inputmode="numeric" autocomplete="off" value="${owPot().toLocaleString("en-US")}" aria-label="All my money in dollars"></div></div>
      <div id="rkmany" style="margin-top:16px">${rkManySay()}</div>${o ? `<p class="note">The promise is the one chosen under “Find”. <button type="button" class="link opin" data-optab="find">Choose another</button></p>` : ""}</div>
      <div><h2>How many break together?</h2><p class="sub">“95 of 100” also means: 5 break, and often many at once. Draw a real month from ${ovMonths().length} and see.</p><div class="row wrapx" style="margin-top:14px"><span>Promises</span>${seg("rknum", [["5", "5"], ["10", "10"], ["20", "20"]], String(RK.n), "How many promises")}<button type="button" class="btn" data-rkdraw="1">Draw a month</button></div>${fig("rkdraw", "How many broke in the month drawn")}<div id="rkdrawsay" class="mtsay" aria-live="polite">${rkDrawSay()}</div><p class="note">The 20 safest US shares of each evening, floors 10% below the price, four weeks. Months of 1994–2004 and since 2008.</p></div></div>
    <details class="ideas" style="margin-top:30px"><summary>How good is this sum?</summary><p class="sub">I tested it on US shares of 2000 to 2019, with 2000–02 and 2008 in it. For each move of the market: what the sum said a floor or ceiling 5% to 10% away would cost, and what it did cost, in % of the money set aside.</p><table class="optab"><thead><tr><th>The market</th><th>cases</th><th>sum said</th><th>it cost</th></tr></thead><tbody>${OR.crash.map(([t, n, a, b]) => `<tr><td>${t}</td><td>${n}</td><td>${num(a)}</td><td><b>${num(b)}</b></td></tr>`).join("")}</tbody></table><p class="note">Good for falls, about a fifth too dark for rises. In falls of more than 10% the sum for ten promises missed by 2.4 points on average, up or down. A sum for one share can miss by much more.</p><p class="sub">I also tried to forecast “the bad month of a whole list” as one number. In 2008–09 that number was passed far too often, so this page does not show one. The button −30% must do.</p></details>
    <p class="note" style="margin-top:22px">${term("crashsum", "A sum, not a forecast")}. Your list stays in this browser, nobody else sees it. Nothing here trades.</p>`;
}
const rkAgain = () => { const y = scrollY; ovPut("#rkview", rkView()); rkTracks(); scrollTo(0, y); };
/* from the card of a share */
function rkAdd() {
  const d = ovDeal(); if (!d) return; const q = rkMake(d.r.p, d.s, d.k, d.D.d, 1, d.bid), k = RK.list.findIndex(z => z.id === q.id); if (k >= 0) RK.list[k].n = Math.min(99, RK.list[k].n + 1); else RK.list.push(q); if (RK.list.length > 40) RK.list.shift(); rkKeep();
  const b = $("#rkadd"); if (b) b.innerHTML = rkAddSay(d);
}
function rkAddSay(d) { const q = RK.list.find(z => z.id === d.r.sym + d.s + d.k + d.D.d); return `<button type="button" class="btn" data-rkadd="1">${q ? "Add one more" : "Add to my risk"}</button>${RK.list.length ? `<button type="button" class="link" data-optab="risk">${q ? `${ways(q.n, "contract")} on your list. ` : ""}See my risk</button>` : ""}`; }
Object.assign(OVTAP, {
  rkm: v => { rkGo(+v); rkKeep(); }, rkadd: () => rkAdd(), rkopen: v => { RK.open = RK.open === v ? null : v; ovPut("#rkrows", rkRows()); rkTracks(); },
  rkn: (v, el) => { const q = RK.list.find(z => z.id === el.dataset.id); if (!q) return; q.n = clamp(q.n + +v, 1, 99); rkKeep(); rkAgain(); }, rkdel: v => { RK.list = RK.list.filter(z => z.id !== v); if (!RK.list.length) RK.cash = null; RK.open = null; rkKeep(); rkAgain(); },
  rklim: v => { RK.lim = v; rkKeep(); ovPress("rklim", v); ovPut("#rkmany", rkManySay()); }, rknum: v => { RK.n = +v; RK.draw = null; RK.seen = []; rkKeep(); ovPress("rknum", v); redraw("rkdraw"); $("#rkdrawsay").innerHTML = rkDrawSay(); },
  rkdraw: () => { const M = rkMonths(); RK.draw = Math.floor(Math.random() * M.length); RK.seen.push(Math.round(M[RK.draw][0] / 100 * RK.n)); redraw("rkdraw"); $("#rkdrawsay").innerHTML = rkDrawSay(); }
});
INPUT.rkpot = v => { OV.pot = +String(v).replace(/[^0-9.]/g, "") || 0; ovKeep(); ovPut("#rkmany", rkManySay()); };
CHANGE.rkcash = v => { const x = +String(v).replace(/[^0-9.]/g, ""); RK.cash = x > 0 ? x : null; rkKeep(); rkAgain(); };
