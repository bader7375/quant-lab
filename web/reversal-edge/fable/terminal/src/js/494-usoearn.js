/* ---------- US options, the tab "What earns?": nine ways to earn from the forecast of moves (research rounds 137 to 143; every number: `money.ways`, written by research/r143/page143.py), what earned instead, and what the forecast is good for: the same risk in every share ---------- */
const OW = () => ON.money.ways, owN = (v, n = 1) => num(Math.abs(v), n);
/* id, name, what it is, why it was not kept */
const OWAY = [
  ["sell", "Sell puts and calls on single shares", "You promise to buy a share at a floor, or to hand it over at a ceiling. You are paid for the promise.", () => "Buyers paid a fair price, not more. One crash took six years to win back."],
  ["fear", "Sell fear through a fund", "A fund that earns while the fear in the market falls (SVXY). Held only while fear was high and easing.", () => "It rose and fell with the S&amp;P 500, and a small piece of the S&amp;P 500 did better."],
  ["steer", "Own less of the market when it gets wild", "Every evening my forecast decided how much of the S&amp;P 500 to hold.", s => `It was no better than always owning a little less. In ${s.lands[2]} of ${s.lands[1]} other countries it even earned less than that: after a storm it came back too late.`],
  ["index", "Insure the whole market, only while fear is high and easing", "Sell puts on the S&amp;P 500 and two other big US indices, 5% below the price.", s => `The closest of all. It beat waiting money in each of ${s.years[1]} years. But it had brought next to nothing in 2013–19, and since 2023 a small piece of the S&amp;P 500 earned more. Only 1 of 5 tests held.`],
  ["dips", "Use options where my rebound rule buys", "After a sharp drop, sell a put or buy a call instead of buying the share.", s => `A few big bounces make the money, and an option gives most of them away. A trade made ${num(s.trade[0])}% with the put, ${num(s.trade[1])}% with the call and ${num(s.trade[2])}% with the share itself.`],
  ["cheap", "Buy cheap options, sell dear ones", "Cheap and dear against my forecast. Always a call and a put together, so it did not matter whether shares rose or fell.", () => "The price knew more than my forecast. And the gap between the buying and the selling price is 6% to 12% of what an option costs."],
  ["whole", "Sell the whole market’s moves, buy those of single shares", "Single shares move more than the whole market. This bets that they move even more than the prices say.", s => `The gain can be luck. One evening of delay turned it into a loss, and the worst round cost as much as ${s.worst} average rounds had earned.`],
  ["sizes", "Buy more of the calm shares, less of the wild ones", "The trades of my rebound rule, each place as big as the forecast allowed.", () => "Better in 3 of 6 groups of US years and in none of 3 abroad. Equal places do as well."],
  ["read", "Read option prices to choose shares", "Five signs from published studies, for example calls that cost more than puts.", s => `The shares they liked best did the same as the average share: ${num(s.read[0], 2)} points in two weeks.`]
];
const owAt = k => { const v = (OW()[k] || {})[OV.wera]; return v ? { g: v[0], f: v[1], s: v[2] } : null; }, owEra = () => OV.wera === "2023-26" ? "since 2023" : "in 2020–26";

/* the picture: up = it earned more, left = it fell less. The line is a smaller or larger piece of the S&P 500 */
FIG.opways = (el, W) => {
  const small = W < 560, H = small ? 336 : 400, L = 44, R = W - 6, T = 30, B = H - 40, P = OWAY.map(([k], i) => ({ k, n: String(i + 1), ...owAt(k) })).filter(p => p.f != null), rb = { k: "reb", ...owAt("reb") }, sp = { k: "sp", ...owAt("sp") }, all = [...P, rb, sp], X1 = sp.f * 1.09, lo = Math.min(...all.map(p => p.g)) - 1.5, hi = sp.g * 1.12, x = f => L + f / X1 * (R - L), y = g => T + (hi - g) / (hi - lo) * (B - T), x0 = x(0), y0 = y(0), xs = x(sp.f), ys = y(sp.g), kx = (hi / sp.g) * sp.f, ex = Math.min(kx, X1), ey = sp.g * ex / sp.f;
  let g = `<path d="M${f1(x0)} ${f1(y0)}L${f1(x(ex))} ${f1(y(ey))}${ex < X1 ? "" : `V${T}`}H${f1(x0)}Z" fill="var(--upbg)"/>`;
  g += steps(lo, hi, 4).filter(v => y(v) > T + 6 && y(v) < B - 2).map(v => `<path class="grid" d="M${L} ${f1(y(v))}H${R}"${v === 0 ? ' style="stroke:var(--mut)"' : ""}/>` + txt(L - 6, y(v) + 4.5, v ? pct(v / 100, 0) : "0", { a: "end" })).join("") + steps(0, X1, small ? 3 : 6).filter(v => v < X1 * .97).map(v => txt(x(v), H - 22, v ? "−" + v + "%" : "0", { a: v ? "middle" : "start" })).join("");
  g += txt(0, 13, "growth a year above waiting money", { c: "ink2" }) + txt(R, H - 5, "worst fall on the way", { a: "end", c: "ink2" }) + `<path d="M${f1(x0)} ${f1(y0)}L${f1(x(ex))} ${f1(y(ey))}" stroke="var(--mut)" stroke-width="1.800" stroke-dasharray="5 4"/>`;
  const an = Math.atan2(ys - y0, xs - x0) * 180 / Math.PI, along = q => { const a = x0 + (xs - x0) * q; return [a, y0 + (ys - y0) * q + 17]; }, away = r => ([a, b]) => ![-68, -46, -23, 0, 23, 46, 68].some(q => all.some(p => Math.hypot(x(p.f) - a - q * Math.cos(an * Math.PI / 180), y(p.g) - b + 4 - q * Math.sin(an * Math.PI / 180)) < r)), spots = [.74, .7, .66, .62, .58, .54, .5].map(along), [mx, my] = spots.find(away(18)) || spots.find(away(12)) || spots[0]; g += `<text x="${f1(mx)}" y="${f1(my)}" text-anchor="middle" transform="rotate(${an.toFixed(1)} ${f1(mx)} ${f1(my)})">a piece of the S&amp;P 500</text>` + txt(x0 + 10, T + 18, "earns more, falls less", { c: "good" });
  /* the numbers beside the dots: the first free place around each one */
  const D = all.map(p => [x(p.f), y(p.g), p]), used = [[(x0 + 86), T + 14, 90, 9]].concat([-68, -46, -23, 0, 23, 46, 68].map(q => [mx + q * Math.cos(an * Math.PI / 180), my - 4 + q * Math.sin(an * Math.PI / 180), 13, 7])), free = (a, b, w, me) => a - w > L - 2 && a + w < R + 2 && b > T + 4 && b < B && !D.some(d => d[2] !== me && Math.abs(d[0] - a) < w + 7 && Math.abs(d[1] - b + 4) < 13) && !used.some(u => Math.abs(u[0] - a) < u[2] + w && Math.abs(u[1] - b) < u[3] + 8), tags = [];
  const clear = (a, b) => Math.abs(y0 + (ys - y0) * (a - x0) / (xs - x0) - b + 4) * Math.cos(an * Math.PI / 180) > 7 && Math.abs(b - 4 - y0) > 8;      /* neither on the dashed line, where a 2 looks like a −2, nor on the zero line */
  const tag = (p, t, w, L_, cls) => { const X = x(p.f), Y = y(p.g), ok = ([a, b]) => free(X + a, Y + b, w, p), c = L_.find(q => ok(q) && clear(X + q[0], Y + q[1])) || L_.find(ok) || L_[0]; used.push([X + c[0], Y + c[1], w, 8]); tags.push([X + c[0], Y + c[1] - 4, p]); g += txt(X + c[0], Y + c[1], t, { a: "middle", c: cls }); };
  P.forEach(p => { const me = OV.way === p.k; g += `<circle cx="${f1(x(p.f))}" cy="${f1(y(p.g))}" r="${me ? 7.5 : 6}" fill="${me ? "var(--ink)" : "var(--bg)"}" stroke="var(--ink2)" stroke-width="2"/>`; });
  g += `<circle cx="${f1(xs)}" cy="${f1(ys)}" r="${OV.way === "sp" ? 9 : 7}" fill="var(--mut)" stroke="var(--bg)" stroke-width="2"/><circle cx="${f1(x(rb.f))}" cy="${f1(y(rb.g))}" r="${OV.way === "reb" ? 11 : 9}" fill="var(--och)" stroke="var(--bg)" stroke-width="2"/>`;
  tag(sp, "S&P 500", 30, [[-34, -9], [-44, 4], [0, 24]], "strong halo"); tag(rb, "rebound rule", 46, [[60, 4], [0, -16], [-16, -16], [-60, 4]], "strong halo"); const ring = [[0, -12], [14, 5], [-14, 5], [0, 21], [12, -8], [-12, -8], [12, 16], [-12, 16], [0, -20], [22, 5], [-22, 5]]; P.slice().sort((a, b) => b.g - a.g).forEach(p => tag(p, p.n, 6, ring, "strong halo"));
  el.innerHTML = svg(W, H, g, `Nine ways to earn from the forecast, ${owEra()}: growth a year above waiting money against the worst fall. ` + P.map(p => `${p.n}: ${pct(p.g / 100)}, fell ${num(p.f, 0)}%`).join("; ") + `; the rebound rule: ${pct(rb.g / 100)}, fell ${num(rb.f, 0)}%; the S&P 500: ${pct(sp.g / 100)}, fell ${num(sp.f, 0)}%`);
  const sv = $("svg", el); sv.style.cursor = "pointer"; sv.addEventListener("click", e => { const b = sv.getBoundingClientRect(), a = (e.clientX - b.left) * W / b.width, c = (e.clientY - b.top) * H / b.height, q = D.map(d => [Math.hypot(d[0] - a, d[1] - c), d[2].k]).concat(tags.map(t => [Math.hypot(t[0] - a, t[1] - c), t[2].k])).sort((u, v) => u[0] - v[0])[0]; if (q) owPick(q[1]); });
};
function owPick(k) { OV.way = k; redraw("opways"); const c = $("#opwaysay"); if (c) c.innerHTML = owSay(); }
function owSay() {
  const k = OV.way, i = OWAY.findIndex(w => w[0] === k), v = owAt(k), nm = k === "reb" ? "The rebound rule, owning the shares" : k === "sp" ? "The S&amp;P 500, owned" : `${i + 1}. ${OWAY[i][1]}`;
  if (!v) return `<b>${nm}</b><span>It has no account of its own, so it has no dot. ${OWAY[i][3](OW().say)}</span>`;
  return `<b>${nm}</b><span>${v.g < 0 ? `It lost ${owN(v.g)}% a year against waiting money` : `It earned ${owN(v.g)}% a year more than waiting money`} and once fell ${num(v.f, 0)}%.${k === "sp" ? "" : ` A piece of the S&amp;P 500 that fell no deeper: ${pct(v.s / 100)}.`}</span>${i < 0 ? k === "reb" ? "<span>The only one far inside the green. More about it below.</span>" : "" : `<span><b>Why it was not kept:</b> ${OWAY[i][3](OW().say)}</span>`}`;
}
const owList = () => `<ul class="list opwl">${OWAY.map(([k, t, what, why], i) => { const v = owAt(k); return `<li><details data-opw="${k}"${OV.wopen === k ? " open" : ""}><summary><i class="opwn">${i + 1}</i><span class="t">${t}</span><span class="v">${v ? `<b class="${v.g < 0 ? "v-bad" : ""}">${pct(v.g / 100)}</b><small>fell ${num(v.f, 0)}%</small>` : `<small>no better</small>`}</span></summary><p>${what}</p><p><b>Why it was not kept:</b> ${why(OW().say)}</p></details></li>`; }).join("")}</ul>`;

/* ---------- what the forecast is good for: how much of a share costs the same when it goes badly ---------- */
const OWR = [["0.5", "0.5%"], ["1", "1%"], ["2", "2%"]];
function owFar() {
  const F = uoFacts(), D = ovDate(); if (!F || !D) return null; const E = uoEve(F.T - 1), far = E.far || (E.far = {}), k = D.h + "|95"; if (!far[k]) far[k] = E.rows.map(p => ({ d: uoDist(p, D.h, 95, "d"), u: uoDist(p, D.h, 95, "u") }));
  if (E.owk === k) return E.owr; E.owk = k; return E.owr = E.rows.map((p, i) => ({ sym: p.sym, name: tidy(p.r.name || p.sym), dv: p.r.dv || 0, far: far[k][i].d })).filter(r => r.far > 0);
}
const owPot = () => Math.max(0, +OV.pot || 0), owMost = r => Math.min(1, +OV.risk / 100 / r.far), owSel = R => R.find(r => r.sym === OV.rsym) || R.slice().sort((a, b) => b.dv - a.dv)[0];
/* seven well-known shares from calm to wild, and the chosen one */
function owRows(R) { const top = R.slice().sort((a, b) => b.dv - a.dv).slice(0, 60).sort((a, b) => a.far - b.far), me = owSel(R), q = [0, 1, 2, 3, 4, 5, 6].map(i => top[Math.round(i / 6 * (top.length - 1))]); if (!q.includes(me)) { let b = 1; for (let i = 1; i < 6; i++) if (Math.abs(q[i].far - me.far) < Math.abs(q[b].far - me.far)) b = i; q[b] = me; } return q.sort((a, b) => a.far - b.far); }
FIG.opsame = (el, W) => {
  const R = owFar(); if (!R) { el.innerHTML = `<div class="opwait"></div>`; return; } const Q = owRows(R), me = owSel(R), pot = owPot(), rh = 46, T = 30, H = T + Q.length * rh + 4, mid = Math.round(W * .4), lw = mid - 50, rw = W - mid - 76, far = Math.max(...Q.map(r => r.far)), big = Math.max(...Q.map(owMost), .05), z = mid + 3 + rw * .05 / big;
  el.innerHTML = svg(W, H, txt(mid - 6, 12, "may fall by", { a: "end", c: "ink2" }) + txt(mid + 6, 12, "so hold at most", { c: "ink2" }) + `<path d="M${mid} ${T - 8}V${H}" stroke="var(--line2)" stroke-width="1.500"/>` + Q.map((r, i) => { const y = T + i * rh, on = r === me, a = lw * r.far / far, b = rw * owMost(r) / big; return `<g data-rs="${esc(r.sym)}"><rect x="0" y="${y - 4}" width="${W}" height="${rh}" fill="transparent"/>` + txt(0, y + 11, r.name.length > (W < 560 ? 34 : 60) ? r.sym : r.name, { c: on ? "strong" : "ink2" }) + `<rect x="${f1(mid - 3 - a)}" y="${y + 18}" width="${f1(a)}" height="13" rx="3" fill="var(--dn)" opacity="${on ? 1 : .5}"/><rect x="${mid + 3}" y="${y + 18}" width="${f1(b)}" height="13" rx="3" fill="var(--pet)" opacity="${on ? 1 : .5}"/>` + txt(mid - 9 - a, y + 29.5, pct(-r.far, 0), { a: "end", c: on ? "strong" : "" }) + txt(mid + 9 + b < z + 5 && mid + 9 + b > z - 52 ? z + 6 : mid + 9 + b, y + 29.5, usd(pot * owMost(r)), { c: on ? "strong" : "" }) + "</g>"; }).join("") + `<path d="M${f1(z)} ${T - 2}V${H}" stroke="var(--och)" stroke-width="1.800" stroke-dasharray="4 4"/>`, `For the same possible loss: how far each share may fall until the last day, and how much of it you could hold. ` + Q.map(r => `${r.name}: ${pct(-r.far, 0)}, ${usd(pot * owMost(r))}`).join("; "));
  $("svg", el).addEventListener("click", e => { const g = e.target.closest("[data-rs]"); if (g) owShare(g.dataset.rs); });
};
function owShare(s) { OV.rsym = s; ovKeep(); const c = $("#oprs"); if (c && c.value !== s) c.value = s; owAgain(); }
function owAgain() { const c = $("#oprisksay"); if (c) c.innerHTML = owRiskSay(); redraw("opsame"); }
function owRiskSay() {
  const R = owFar(), D = ovDate(); if (!R || !D) return `<b>…</b><span>${UO.err || G.UOerr ? esc(UO.err || "The prices could not be loaded. Reload the page to try again.") : "Reading a year of prices. A few seconds."}</span>`;
  const r = owSel(R), m = owMost(r), pot = owPot(); return `<b>${usd(pot * m)}</b><span>of ${esc(r.name)} at most. In 95 of 100 cases it costs you less than ${usd(pot * m * r.far)} until ${ovWhen(D)}.</span>`;
}
function owRisk() {
  const R = owFar(), me = R && owSel(R), D = ovDate();
  return `<div class="cols two"><div><h2>What the forecast is good for</h2><p class="sub">Not for earning, but for knowing your risk <b>before</b> you buy. The wilder a share, the less of it you need for the same risk.</p>
    <div class="opask owask"><div><p class="opq">If it goes badly, one share may cost me</p>${seg("oprisk", OWR, String(OV.risk), "How much of all my money", true)}</div><div><p class="opq">of all my money, in dollars</p><input id="oppot" class="fld" inputmode="numeric" autocomplete="off" value="${owPot().toLocaleString("en-US")}" aria-label="All my money in dollars"></div><div><p class="opq">The share</p><select id="oprs" class="fld" aria-label="The share">${R ? R.slice().sort((a, b) => a.name.localeCompare(b.name)).map(r => `<option value="${esc(r.sym)}"${r === me ? " selected" : ""}>${esc(r.name)}</option>`).join("") : "<option>…</option>"}</select></div></div>
    <p class="opans" id="oprisksay">${owRiskSay()}</p></div><div>${fig("opsame", "How much of each share costs the same when it goes badly")}${legend([["var(--och)", "5% of your money: the largest place my rebound rule takes", "da"]])}
    <p class="note">Red: how far the share may fall until ${D ? ovWhen(D) : "the last day"}; 95 of 100 fall less. Blue: how much of it then costs the same. Tap a share.</p></div></div>
    <ul class="list limits"><li><b>It does not earn more.</b> In my tests equal places earned just as much. It only shows what you risk.</li><li><b>5 of 100 cases are worse,</b> and some much worse.</li><li><b>Add up all your shares.</b> In a crash nearly all fall together. Ten shares at 1% each can cost about 10% at once.</li></ul>`;
}

/* ---------- the tab ---------- */
function ovEarn() {
  const m = OW(), r = m.reb["2020-26"], w = m.won["2020-26"];
  return `<h2>Nine ways to earn from the forecast. None passed.</h2><p class="sub">How far shares move can be forecast. But the people who trade options know it too, so their prices contain it already. I tried nine ways around that, with real prices and all costs.</p>
    <div style="margin-top:16px">${seg("opwera", [["2020-26", "2020–26"], ["2023-26", "since 2023"]], OV.wera, "Which years", true)}</div>
    <div class="cols two" style="margin-top:14px"><div>${fig("opways", "Nine ways by growth and worst fall")}<div id="opwaysay" class="mtsay owsay" aria-live="polite">${owSay()}</div><p class="note">Up: it earned more. Left: it fell less. Green: better than a piece of the S&amp;P 500 that fell as much. Tap a dot. Waiting money means safe US bills, ${num(m.bills[OV.wera])}% a year ${owEra()}.</p></div>
    <div><h3>The nine ways</h3>${owList()}<p class="note">With nine tries one can look good by luck. So each had to pass tests that I had written down before.</p></div></div>
    <div style="margin-top:38px"><h2>What earned instead: the share itself</h2><p class="sub">After a sharp drop many people sell in fright. My rebound rule buys the share then and sells it after the bounce. It keeps the risk small with many small places: never more than 5% of the money in one share at its normal size.</p>
    <div class="opvs optwo owgap"><div><span>The rebound rule, 2020–26</span><b class="v-pet">${pct(r[0] / 100)}</b><span>a year above waiting money, worst fall ${num(r[1], 0)}%</span></div><div><span>A piece of the S&amp;P 500 that fell no deeper</span><b>${pct(r[2] / 100)}</b><span>a year above waiting money</span></div></div>
    <p class="note">It is no gift: ${100 - w} of 100 trades lost money. It runs on paper since December 2026, without real money. Its own page shows +8.9%: there it buys in the morning instead of the evening, and waiting money earns nothing.</p><a class="link" href="#rebound">Open Rebound 100</a></div>
    <div style="margin-top:38px" id="owrisk">${owRisk()}</div>`;
}
function owMount() { $$("[data-opw]").forEach(d => d.addEventListener("toggle", () => { if (d.open) { OV.wopen = d.dataset.opw; $$("[data-opw]").forEach(o => { if (o !== d) o.open = false; }); if (OV.way !== OV.wopen) owPick(OV.wopen); } else if (OV.wopen === d.dataset.opw) OV.wopen = ""; })); }
Object.assign(OVTAP, {
  opearn: () => { OV.tab = "earn"; ovKeep(); paint(true); scrollTo(0, 0); },
  opways: () => { OV.tab = "earn"; ovKeep(); go("stocks-options"); },      /* from the ideas on the Proof page */
  opwera: v => { OV.wera = v; ovKeep(); const y = scrollY; ovPut("#opearn", ovEarn()); owMount(); scrollTo(0, y); },
  oprisk: v => { OV.risk = v; ovKeep(); ovPress("oprisk", v); owAgain(); }
});
CHANGE.oprs = v => owShare(v);
INPUT.oppot = v => { OV.pot = +String(v).replace(/[^0-9.]/g, "") || 0; ovKeep(); owAgain(); };
