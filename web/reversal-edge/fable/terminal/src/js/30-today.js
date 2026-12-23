/* ---------- your holdings: from the decision log's copy (plan/now), valued on this page's own closes ---------- */
function holdings() {
  const P = G.plan, M = G.M.sa, D = G.D; if (!P || !D) return [];
  return (P.positions || []).map(p => {
    const hold = p.hold || 40, r = scanRow(p.sym, "sa"), S = stockNow(p.sym, "sa"), last = r ? r.c : S ? [...S.c].reverse().find(ok) : null;
    const k0 = M ? M.ix[+String(p.bought).replace(/-/g, "")] : null, n = M ? M.d.length - 1 : null;
    const held = k0 != null ? n - k0 + 1 : null, left = held != null ? hold - held + 1 : null, asof = D.asof;
    const sell = left == null ? p.sell : left <= 0 ? D.day : addSessions(asof, left);
    return Object.assign({}, p, { name: p.name || nameOf(p.sym), hold, last, ret: ok(last) && p.entry ? last / p.entry - 1 : null, held, left, sell, due: left != null && left <= 1, k0, chg: r ? r.chg : null });
  });
}
/* tomorrow's buy prices for the live rule: the stretch moves in a straight line with the log of the next close, so the close that gives any
   stretch follows from the two the daily file carries (the close at -2.5 and the close at 0). Checked against the prices: within 0.04%. */
const closeAt = (r, z) => r.line && r.sellpx ? r.line * Math.pow(r.sellpx / r.line, (z - LINE_SW) / -LINE_SW) : null;
/* a stock gives one signal per 40 sessions: while the paper trade of its last signal is open, a new one does not count (planbook.py) */
function usedSignal() {
  const A = book("sa", "A"), M = G.M.sa, o = {}; if (!A || !M) return o; const next = M.d.length;
  A.rows.forEach(r => { const k = M.ix[r[6]]; if (r[5] !== -3 && k != null && next < k + 40) o[r[1]] = { signal: ymd(r[0]), free: addSessions(G.D.asof, k + 40 - next + 1) }; });
  return o;
}
function triggers() {
  const D = G.D; if (!D) return { ready: [], blocked: [], under: [] };
  const used = usedSignal(), own = {}; holdings().forEach(h => { own[h.sym] = 1; });
  const all = (D.scan || []).map(r => ({ r, p: closeAt(r, LINE_A), own: own[r.sym], used: used[r.sym], ok: !r.loss && r.ml != null && r.ml >= .5 && !used[r.sym] && !own[r.sym] })).filter(t => t.p && t.r.z != null);
  const open = all.filter(t => t.r.z > LINE_A && t.p / t.r.c - 1 > -.1).map(t => Object.assign(t, { need: t.p / t.r.c - 1 })).sort((a, b) => b.need - a.need);
  return { ready: open.filter(t => t.ok), blocked: open.filter(t => !t.ok), under: all.filter(t => t.r.z <= LINE_A && !t.own) };
}
const missing = t => t.own ? "you already hold it" : [t.r.loss ? "it is losing money" : "", t.r.ml == null || t.r.ml < .5 ? "stock model " + (t.r.ml == null ? "n/a" : Math.round(100 * t.r.ml)) + ", needs 50" : "", t.used ? "it gave its signal on " + dshort(t.used.signal) + "; the next one counts from " + dshort(t.used.free) : ""].filter(Boolean).join("; ");

/* ---------- the decision ---------- */
function decision() {
  const D = G.D, W = D.weather, A = book("sa", "A"), H = holdings(), wx = wxOf(W.ms), storm = wx >= 2, now = A && A.now, day_ = D.day;
  const buys = now ? now.buys || [] : null, sells = H.filter(h => h.due);
  const extra = A && G.plan ? A.rows.filter(r => r[5] === 1 && r[0] > +String(G.plan.through).replace(/-/g, "") && r[6]).map(r => String(r[1])) : [];
  let head = buys == null ? "Reading your plan…" : (buys.length ? "Buy " + buys.map(b => nameOf(b.sym)).join(" and ") + "." : "Nothing to buy.") + " " + (sells.length ? "Sell " + sells.map(s => tidy(s.name)).join(" and ") + "." : "Nothing to sell.");
  const T = triggers(), near = T.ready.filter(t => t.need > -.05).length;
  let because = storm ? (W.pm_ok ? "Your plan buys in storms like this one, but no stock fell to its buy price." : "Your plan buys in storms, but the market model is negative, so it waits.") : "Your plan buys only in storms, so it waits.";
  if (buys && buys.length) because = "These fell to their buy price in a storm and passed every condition.";
  else if (storm && W.pm_ok) because += near ? ` ${ways(near, "stock is", "stocks are")} within 5% of it.` : " None is close.";
  if (sells.length) because += " Its 40 sessions are over.";
  return { head, because, buys, sells, extra, wx, storm, day: day_, T };
}

/* ---------- the landscape: the market's last year as a dune, its momentum as the path of the sun.
   The front ridge is the market (each point the average of 5 sessions), the ripples below it are the same line, smoother and smoother. ---------- */
FIG.scene = (el, W) => {
  const H = el.clientHeight || 256, h = G.D.weather.hist, n = h.d.length, ms = G.D.weather.ms, wx = wxOf(ms), pad = Math.max(16, (W - 1160) / 2 + 58), R = W - pad - 88;
  const x = i => R * i / (n - 1), skyB = H * .52, mLo = -4.6, mHi = Math.max(1.2, ...h.ms), yM = v => 12 + (mHi - v) / (mHi - mLo) * (skyB - 12);
  const lo = Math.min(...h.idx), hi = Math.max(...h.idx), yI = v => H * .53 + (hi - v) / (hi - lo) * (H * .27);
  const sm = (a, k) => a.map((_, i) => { let s = 0, m = 0; for (let j = Math.max(0, i - k); j <= Math.min(a.length - 1, i + k); j++) { s += a[j]; m++; } return s / m; });
  const SAND = [["#f7d68f", "#d39c40", "#8a5a18"], ["#e6cd9f", "#b18f58", "#6b5026"], ["#cfb88d", "#8a7449", "#43371f"], ["#c3ad86", "#6f6147", "#2b2a22"]][wx], FAR = [["#7fb3c4", "#c9b98d"], ["#7f9ca6", "#a3997e"], ["#4c7080", "#6d7668"], ["#33525f", "#4b5a59"]][wx];
  const ridge = (k, f) => { const v = sm(h.idx, k), p = v.map((q, i) => [x(i), f(yI(q), i)]), e = p[n - 1][1], g = (p[n - 1][1] - p[Math.max(0, n - 40)][1]) / 40; p.push([R + (W - R) * .5, Math.min(H - 6, e + 8 + Math.max(0, g) * 6)], [W, Math.min(H - 3, e + 12)]); return p; };
  const fill = p => path(p) + `L${W} ${H}L0 ${H}Z`, front = ridge(2, y => y), N = Math.round(H / 23);
  const ripples = Array.from({ length: N }, (_, j) => { const t = Math.pow((j + 1) / (N + 1), 1.15), p = ridge(5 + 5 * j, (y, i) => y + (H + 12 - y) * t + 3 * t * Math.sin(i / 17 + j)); return `<path d="${path(p)}" fill="none" stroke="${SAND[2]}" stroke-opacity="${(.42 - .28 * t).toFixed(2)}" stroke-width="1.1"/>`; }).join("");
  const sx = x(n - 1), sy = yM(ms), zone = [["Calm", (mHi + CALM) / 2, CALM], ["Clouds", (CALM + GATE) / 2, GATE], ["Storm", (GATE + DEEP) / 2, DEEP], ["Deep storm", (DEEP + mLo) / 2, null]];
  const gust = wx >= 2 ? `<g class="blow" stroke="${SAND[0]}" stroke-linecap="round" stroke-width="1.2">${Array.from({ length: 11 }, (_, i) => { const k = Math.round((i + .4) * (n - 1) / 11), a = x(k), b = front[k][1] - 5 - (i * 11) % 17; return `<path d="M${f1(a)} ${f1(b)}q${9 + (i * 5) % 9} -3 ${22 + (i * 9) % 20} -1" fill="none" style="animation-delay:-${((i * 1.7) % 6).toFixed(1)}s"/>`; }).join("")}</g>` : "";
  el.innerHTML = svg(W, H, `<defs><radialGradient id="glow"><stop offset="0" stop-color="#ffe3a6" stop-opacity=".8"/><stop offset=".3" stop-color="#ffd58a" stop-opacity=".3"/><stop offset="1" stop-color="#ffd58a" stop-opacity="0"/></radialGradient><linearGradient id="sandg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="${SAND[0]}"/><stop offset="1" stop-color="${SAND[1]}"/></linearGradient></defs>
    ${zone.map((z, i) => (z[2] != null ? `<line x1="0" x2="${W}" y1="${f1(yM(z[2]))}" y2="${f1(yM(z[2]))}" stroke="#fff" stroke-opacity=".17"/>` : "") + `<text x="${f1(W - pad)}" y="${f1(yM(z[1]) + 4.5)}" text-anchor="end" style="fill:${i === wx ? "#fff" : "rgba(255,255,255,.66)"};font-size:13px${i === wx ? ";font-weight:600" : ""}">${z[0]}</text>`).join("")}
    <circle cx="${f1(sx)}" cy="${f1(sy)}" r="${wx < 2 ? 78 : 62}" fill="url(#glow)"/><path d="${path(h.ms.map((v, i) => [x(i), yM(v)]))}" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.7" stroke-linejoin="round"/>
    <circle cx="${f1(sx)}" cy="${f1(sy)}" r="10" fill="#ffe7b3"/>
    <path d="${fill(ridge(40, (y, i) => y - H * .085 + 6 * Math.cos(i / 29)))}" fill="${FAR[0]}" opacity=".75"/><path d="${fill(ridge(20, (y, i) => y - H * .03 - 6 * Math.sin(i / 21)))}" fill="${FAR[1]}"/>
    ${gust}<path d="${fill(front)}" fill="url(#sandg)"/>${ripples}<path d="${path(front)}" fill="none" stroke="#fff6df" stroke-opacity=".8" stroke-width="1.5" stroke-linejoin="round"/>`, "The market over the last " + n + " sessions as a dune, with its momentum above it as the path of the sun");
  cross(el, n, x, 8, H, k => ({ y: Math.min(yM(h.ms[k]), yI(h.idx[k])), html: `<b>${dfull(h.d[k])}</b><br>${WX[wxOf(h.ms[k])]}, momentum ${num(h.ms[k], 2)}<br>Market ${pct(h.idx[k] / hi - 1)} from its high`, dots: [[yM(h.ms[k]), "#ffe7b3"], [front[k][1], "#fff3d6"]] }));
};

/* ---------- is this normal? your positions among past storm buys ---------- */
const HUE = ["var(--pet)", "var(--plum)", "var(--och)", "var(--dn)", "var(--up)"];
FIG.normal = (el, W) => {
  const F = G.D.expect.fan, n = F.p50.length, H = 236, L = 44, R = W - 12, x = i => L + (R - L) * i / (n - 1), hs = holdings();
  const own = hs.map((h, i) => { const S = stockNow(h.sym, "sa"), k0 = h.k0; return S && k0 != null ? { h, c: HUE[i % 5], v: [0].concat(S.c.slice(k0).map(c => ok(c) ? c / h.entry - 1 : null)).slice(0, n) } : { h, c: HUE[i % 5], v: null }; });
  const lo = Math.min(-.2, ...F.p5, ...own.flatMap(o => o.v || [])), hi = Math.max(.3, ...F.p95), y = v => 12 + (hi - v) / (hi - lo) * (H - 40), xs = F.p50.map((_, i) => x(i));
  el.innerHTML = svg(W, H, steps(lo, hi, 4).map(v => `<line class="grid" x1="${L}" x2="${R}" y1="${f1(y(v))}" y2="${f1(y(v))}"${v === 0 ? ' style="stroke:var(--line2)"' : ""}/>` + txt(L - 8, y(v) + 4.5, pct(v, 0), { a: "end" })).join("")
    + `<path d="${band(xs, F.p5.map(y), F.p95.map(y))}" fill="var(--surf2)" opacity=".7"/><path d="${band(xs, F.p25.map(y), F.p75.map(y))}" fill="var(--w0)" opacity=".5"/><path d="${path(F.p50.map((v, i) => [x(i), y(v)]))}" fill="none" stroke="var(--mut)" stroke-width="1.5" stroke-dasharray="5 4"/>`
    + own.filter(o => o.v).map(o => { const k = o.v.length - 1; return `<path d="${path(o.v.map((v, i) => [x(i), y(v)]))}" fill="none" stroke="${o.c}" stroke-width="2.4" stroke-linejoin="round"/><circle cx="${f1(x(k))}" cy="${f1(y(o.v[k]))}" r="5" fill="${o.c}" stroke="var(--bg)" stroke-width="2"/>`; }).join("")
    + [0, 10, 20, 30, 40].map(k => txt(x(k), H - 6, k === 0 ? "bought" : k === 40 ? "sold" : "day " + k, { a: k === 0 ? "start" : k === 40 ? "end" : "middle" })).join(""), "Your positions against past storm buys, day by day since the purchase");
  cross(el, n, x, 8, H - 26, k => ({ html: `<b>Day ${k}</b><br>Middle past buy ${pct(F.p50[k])}<br>Half were ${pct(F.p25[k])} to ${pct(F.p75[k])}` + own.filter(o => o.v && ok(o.v[k])).map(o => `<br>${esc(tidy(o.h.name))} <b>${pct(o.v[k])}</b>`).join(""), dots: own.filter(o => o.v && ok(o.v[k])).map(o => [y(o.v[k]), o.c]).concat([[y(F.p50[k]), "var(--mut)"]]) }));
};

/* ---------- which rule works in which weather ---------- */
FIG.shifts = (el, W) => {
  const ms = G.D.weather.ms, lo = Math.min(-4.2, ms - .4), hi = Math.max(3, ms + .4), x = v => (v - lo) / (hi - lo) * W, RH = 50, T = 48;
  const rows = [["Strategy A, your live plan", "buys stocks that fell too far", lo, GATE, "var(--pet)", 1], ["Trend book, on paper", "buys rising, profitable companies", GATE, hi, "var(--och)", 0], ["The Leaders, being tested", "holds the ten best-ranked stocks", CALM, hi, "var(--plum)", 0]], H = T + rows.length * RH + 4;
  const name = r => r[0] + (ms > r[2] && ms <= r[3] ? ": on duty" : ": waits"), cut = rows.map((r, i) => { const w = name(r).length * 7.3 + 6, m = x(ms); return (i ? m > W - w : m < w) ? [T + i * RH + 12, T + i * RH + 37] : null; }).filter(Boolean);
  const zs = [["Deep storm", lo, DEEP, 3], ["Storm", DEEP, GATE, 2], ["", GATE, CALM, 1], ["Calm", CALM, hi, 0]];
  el.innerHTML = svg(W, H, zs.map(z => `<rect x="${f1(x(z[1]) + (z[1] === lo ? 0 : 1))}" y="20" width="${f1(x(z[2]) - x(z[1]) - (z[1] === lo ? 1 : 2))}" height="12" rx="3" fill="var(--w${z[3]})"/>` + (z[0] ? txt((x(z[1]) + x(z[2])) / 2, 13, z[0], { a: "middle", c: "ink2" }) : "")).join("")
    + `<path d="${cut.reduce((o, c) => o + `V${c[0]}M${f1(x(ms))} ${c[1]}`, `M${f1(x(ms))} 16`)}V${H - 2}" fill="none" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="3 3"/>`      /* broken where the words are */
    + rows.map((r, i) => { const y = T + i * RH, on = ms > r[2] && ms <= r[3], a = x(r[2]), b = x(r[3]); return `<rect x="${f1(a)}" y="${y}" width="${f1(b - a)}" height="10" rx="5" fill="${r[4]}" opacity="${on ? 1 : .32}"/>` + txt(i ? W : 0, y + 26, name(r), { a: i ? "end" : "start", c: "strong halo" }); }).join("")
    + `<circle cx="${f1(x(ms))}" cy="26" r="7" fill="#ffd27a" stroke="var(--ink)" stroke-width="2"/>`, "Each rule and the weather it works in, with today marked");
};

/* ---------- the view ---------- */
const posCard = (h, i) => { const done = h.held != null ? clamp(h.held / h.hold, 0, 1) : 0; return `<button type="button" class="pos" data-open="${esc(h.sym)}">
  <span class="row"><span class="gr"><span class="nm" style="display:block">${esc(tidy(h.name))}</span><span class="mut" style="font-size:14px">${esc(h.sym)} · ${pct(h.w, 1, false)} of the account${G.acct ? ", " + sar(G.acct * h.w * (1 + (h.ret || 0))) + " now" : ""}</span></span><span style="text-align:right"><span class="big tn ${tone(h.ret)}">${pct(h.ret)}</span></span></span>
  <span class="trk" aria-hidden="true"><i style="width:${(100 * done).toFixed(1)}%;background:${HUE[i % 5]}"></i><b style="left:${(100 * done).toFixed(1)}%;background:${HUE[i % 5]}"></b></span>
  <span class="ends"><span>Bought ${dshort(h.bought)}<br>at ${px(h.entry)}, now ${px(h.last)}</span><span>${h.due ? `<b class="dn">Sell at the open, ${day(h.sell)}</b>` : `Sell at the open<br>${h.left > 45 ? "about " : ""}${day(h.sell)}`}<br><span class="mut">${h.held != null ? "day " + h.held + " of " + h.hold : ""}</span></span></span></button>`; };
const trigRow = t => { const r = t.r, w = clamp(-t.need / .1, 0, 1); return `<li><button type="button" class="item" data-open="${esc(r.sym)}"><span><span class="t">${esc(tidy(r.name))}</span><br><span class="s">${esc(r.sym)} · closed at ${px(r.c)}</span></span><span class="v"><b>${px(tickDown(t.p))}</b><br><span class="s">${pct(t.need)}</span></span><span class="gap" aria-hidden="true"><i style="left:${(100 * (1 - w)).toFixed(1)}%;right:0"></i><b style="left:calc(${(100 * (1 - w)).toFixed(1)}% - 1px)"></b></span></button></li>`; };

function vToday() {
  const D = G.D, W = D.weather, E = D.episode, d = decision(), H = holdings(), T = d.T, u = D.us, late = G.plan && D.asof > G.plan.through;
  const nextDay = addSessions(D.day, 1);
  let h = `<section class="sky" data-wx="${d.wx}"><div class="wrap skytext"><p class="cond"><b>${WX[d.wx]}</b>${E.open ? ", day " + E.day : ""} · ${term("momentum", "momentum")} ${num(W.ms, 2)}</p><h1>${esc(d.head)}</h1><p class="because">For the open on ${day(D.day)}, 10:00. ${esc(d.because)}</p></div><figure id="scene" class="fig" style="margin-top:4px" data-fig="scene"></figure></section>`;
  /* holdings */
  h += `<section class="sec"><div class="wrap"><h2>${H.length ? "Your " + (["", "one position", "two positions", "three positions", "four positions", "five positions"][H.length] || H.length + " positions") : "You hold nothing"}</h2>`;
  if (!G.plan) h += `<p class="sub">Your holdings are not in this terminal yet. Your 16:41 list is the record.</p>`;
  else {
    h += `<p class="sub">${H.length ? `Each one is sold 40 ${term("session", "sessions")} after it was bought, whatever its price. ${pct(H.reduce((a, b) => a + b.w, 0), 1, false)} of your account is invested.` : ""}</p>${late || d.extra.length ? `<p class="note"><span class="chip look">Copied from your decision log on ${dshort(G.plan.through)}</span> ${d.extra.length ? "Since then the rule gave a buy in " + d.extra.map(s => esc(nameOf(s))).join(", ") + ". Check your list." : "Your 16:41 list is the record of anything newer."}</p>` : ""}<div class="hold">${H.map(posCard).join("")}</div>`;
    if (H.length && D.expect) h += `<div style="margin-top:30px"><h3>Is this normal?</h3><p class="sub" style="margin-top:4px" id="normsay">${normalSay(H)}</p>${fig("normal", "Your positions against past storm buys")}${legend(H.map((p, i) => [HUE[i % 5], esc(tidy(p.name))]).concat([["var(--w0)", "half of past buys", "bx"], ["var(--surf2)", "9 in 10", "bx"], ["var(--mut)", "the middle one"]]))}<p class="note">${D.expect.n} past storm buys since 2013 on the same 40-session clock, from the slightly stricter buy line your plan used until 3 December. ${pct(D.expect.final.all.win, 0, false)} of them ended in profit, ${pct(D.expect.final.all.avg)} on average.</p></div>`;
  }
  h += `</div></section>`;
  /* triggers */
  h += `<section class="sec"><div class="wrap cols two"><div><h2>What would make it a buy</h2>`;
  if (d.storm && W.pm_ok) h += `<p class="sub">If one of these closes on ${day(D.day)} at its price or lower, your plan buys it at the next open, ${day(nextDay)}. At most two in one day.</p><ul class="list">${T.ready.slice(0, 5).map(trigRow).join("") || `<li class="item"><span class="s">No stock can reach its buy price in one day.</span></li>`}</ul>${T.blocked.length ? `<details><summary>${ways(T.blocked.length, "more is", "more are")} close but would not be bought</summary><ul class="list" style="margin-top:0">${T.blocked.slice(0, 12).map(t => `<li><button type="button" class="item" data-open="${esc(t.r.sym)}"><span><span class="t">${esc(tidy(t.r.name))}</span><br><span class="s">${esc(missing(t))}</span></span><span class="v">${px(tickDown(t.p))}<br><span class="s">${pct(t.need)}</span></span></button></li>`).join("")}</ul></details>` : ""}<p class="note">The bar is the gap between the last close and the buy price; a full bar is 10%, the most a stock may fall in one day. A second, weekly test at the week's last close can also give a buy; it is in your 16:41 list.${T.under.length ? " Already below its price from an earlier day, so not a new signal: " + T.under.map(t => esc(tidy(t.r.name))).join(", ") + "." : ""}</p>`;
  else h += `<p class="sub">${d.storm ? "The market model is negative, so nothing would be bought tomorrow." : `Nothing, in this weather. Your plan starts buying when ${term("momentum", "market momentum")} falls to −1.18; it is ${num(W.ms, 2)} now.`}</p>`;
  h += `</div><div><h2>Who works in this weather</h2><p class="sub">Every rule earns its money in one kind of weather and waits in the others.</p>${fig("shifts", "Which rule works in which weather")}<p class="note">The yellow mark is today. Only Strategy A trades your money. The other two are followed on paper.</p>`;
  if (E.open) h += `<h3 style="margin-top:26px">This storm so far</h3><div class="stats">${stat(E.day, "sessions since it began, " + dshort(E.start))}${stat(`<span class="${tone(E.since)}">${pct(E.since)}</span>`, "market since then")}${stat(E.deeper_than + " of " + E.of, "earlier storms were milder")}</div><a class="link" href="#proof-storms">Compare it with the others</a>`;
  h += `</div></div></section>`;
  /* the US and the account */
  h += `<section class="sec"><div class="wrap cols two"><div><h2>US market</h2><p class="sub">For watching only. Nothing US is traded.</p>${u && !u.error ? `<ul class="list">${Object.keys(u.etf || {}).map(k => { const e = u.etf[k]; return `<li class="item"><span><span class="t">${k === "SPY" ? "The 500 biggest companies" : k === "QQQ" ? "The big technology companies" : esc(k)}</span><br><span class="s">${esc(k)} · ${e.above ? "above" : "below"} its ${term("avg200", "200-day average")}: the dip rule is ${e.above ? "ready" : "off"}</span></span><span class="v">${px(e.close)}<br><span class="s">avg ${px(e.s200)}</span></span></li>`; }).join("")}${G.U && G.U.weather ? `<li><button type="button" class="item" data-mk="us" data-goto="stocks"><span><span class="t">200 busiest US stocks</span><br><span class="s">${WX[wxOf(G.U.weather.ms)]}, momentum ${num(G.U.weather.ms, 2)}</span></span><span class="v">${(G.U.swing.book.held || []).length}<br><span class="s">held on paper</span></span></button></li>` : ""}</ul><p class="note">New York prices to ${day(u.date)}.</p>` : `<p class="note">No US figures in today's file.</p>`}</div>
    <div><h2>Your account size</h2><p class="sub">Type it once to see riyals beside the percentages. It stays on this device.</p><label class="mut" for="acct" style="display:block;margin:16px 0 6px;font-size:14px">Account in riyals</label><input id="acct" class="fld" inputmode="numeric" autocomplete="off" placeholder="for example 100000" value="${G.acct || ""}">${G.acct ? `<p class="note">One Strategy A position is 2.5%: ${sar(G.acct * .025)}. All ten together: ${sar(G.acct * .25)}.</p>` : ""}
    ${(D.record_warn || []).length || D.stale ? `<details style="margin-top:14px"><summary>${ways((D.record_warn || []).length + (D.stale ? 1 : 0), "note")} about the data</summary>${D.stale ? `<p class="note">The newest close in the data is ${day(D.asof)}. Yahoo has not published a later one yet, or the market was closed.</p>` : ""}${(D.record_warn || []).map(w => `<p class="note" style="margin-top:8px"><b>${esc(w.sym)} ${esc(tidy(w.name))}</b>: the old test book of ${w.rule === "live" ? "the Bader rule" : "the ladder"} still counts it (signal ${dshort(w.signal)}, sale ${dshort(w.sell)}), although a later refit of the models no longer shows that signal. It is not one of your positions.</p>`).join("")}</details>` : ""}</div></div></section>`;
  return h;
}
function normalSay(H) {
  const F = G.D.expect.fan; return H.map(h => { if (h.held == null || h.ret == null) return ""; const k = Math.min(h.held, 40), lo = F.p25[k], hi = F.p75[k], p5 = F.p5[k]; const w = h.ret >= lo && h.ret <= hi ? "inside the usual range" : h.ret > hi ? "better than most" : h.ret >= p5 ? "lower than most, but still inside what 9 in 10 past buys did" : "weaker than 19 in 20 past buys"; return `<b>${esc(tidy(h.name))}</b> is ${w} for day ${h.held}.`; }).join(" ");
}
function mToday() { holdings().forEach(h => { if (!stockNow(h.sym, "sa")) loadStock(h.sym, "sa").then(() => { if (G.view === "today") redraw("normal"); }); }); }
