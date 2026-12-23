/* ---------- stocks: the map, the list, the companies ---------- */
const CHANGE = {}, INPUT = {};
const ST = { mode: store.get("stmode") || "map", sort: "near", filt: "all", q: "", sec: "", sel: { sa: null, us: null }, met: "pe", cf: "all", n: 40 };
const mktSeg = () => seg("mkt", [["sa", "Saudi"], ["us", "US 200"]], G.mkt, "Market");
const needOf = r => { if (G.mkt === "us") return r.need; const p = closeAt(r, LINE_A); return p ? p / r.c - 1 : null; };
const lineNow = () => G.mkt === "us" ? LINE_SW : LINE_A;
const passes = r => G.mkt === "us" ? !r.new : !r.loss && r.ml != null && r.ml >= .5;
const heldNow = () => { const o = {}; if (G.mkt === "us") { const b = G.U && G.U.swing.book; ((b && b.held) || []).concat((b && b.due) || []).forEach(p => { o[p.sym] = p; }); } else holdings().forEach(h => { o[h.sym] = h; }); return o; };
const secOf = r => G.mkt === "us" ? "" : r.sec || "Other";

function rowsNow() {
  const d = X(), own = heldNow(), q = ST.q.trim().toLowerCase();
  let R = (d.scan || []).filter(r => r.z != null && (!ST.sec || secOf(r) === ST.sec) && (!q || r.sym.toLowerCase().includes(q) || String(r.name || "").toLowerCase().includes(q)));
  if (ST.filt === "near") R = R.filter(r => { const n = needOf(r); return n != null && n > -.05 && passes(r) && r.z > lineNow(); });
  if (ST.filt === "own") R = R.filter(r => own[r.sym]);
  if (ST.filt === "fav") R = R.filter(r => G.fav.includes(r.sym));
  if (ST.filt === "loss") R = R.filter(r => r.loss);
  if (ST.filt === "low") R = R.filter(r => r.z <= -1.5);
  const S = { near: (a, b) => (needOf(b) == null ? -9 : needOf(b)) - (needOf(a) == null ? -9 : needOf(a)), low: (a, b) => a.z - b.z, high: (a, b) => b.z - a.z, model: (a, b) => (b.ml || 0) - (a.ml || 0), up: (a, b) => (b.chg || 0) - (a.chg || 0), down: (a, b) => (a.chg || 0) - (b.chg || 0), name: (a, b) => String(a.name).localeCompare(String(b.name)) };
  return R.sort(S[ST.sort] || S.near);
}

/* the map: how stretched a price is (across) against how much the stock model likes the company (up) */
FIG.map = (el, W) => {
  const d = X(), us = G.mkt === "us", H = W < 560 ? 400 : 470, L = us ? 12 : 34, R = W - 12, T = 14, B = H - 40, own = heldNow(), wx = wxOf(d.weather.ms), storm = wx >= 2;
  const all = (d.scan || []).filter(r => r.z != null), lo = Math.min(-3.4, ...all.map(r => r.z)) - .15, hi = Math.max(3, ...all.map(r => r.z)) + .2, x = v => L + (v - lo) / (hi - lo) * (R - L), line = lineNow();
  const shown = {}; rowsNow().forEach(r => { shown[r.sym] = 1; });
  let pts;
  if (us) { const col = {}; pts = all.slice().sort((a, b) => a.z - b.z).map(r => { const k = Math.round(x(r.z) / 11), n = col[k] = (col[k] || 0) + 1; return { r, x: x(r.z), y: (T + B) / 2 + (n % 2 ? 1 : -1) * Math.floor(n / 2) * 12 }; }); }
  else pts = all.map(r => ({ r, x: x(r.z), y: B - (r.ml == null ? 0 : r.ml) * (B - T) }));
  const sel = ST.sel[G.mkt], key = r => own[r.sym] ? 3 : shown[r.sym] && needOf(r) != null && needOf(r) > -.05 && passes(r) && r.z > line ? 2 : r.z <= line && passes(r) ? 2 : 1;
  const dot = p => { const r = p.r, k = key(r), on = shown[r.sym], c = k === 3 ? "var(--pet)" : k === 2 ? "var(--och)" : "var(--mut)", s = k === 1 ? 4.6 : 6.5; return `<circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${r.sym === sel ? s + 2.5 : s}" fill="${r.loss ? "var(--bg)" : c}" stroke="${r.sym === sel ? "var(--ink)" : r.loss ? c : "var(--bg)"}" stroke-width="${r.sym === sel ? 2.5 : r.loss ? 1.6 : 1.5}" opacity="${on ? (k === 1 ? .72 : 1) : .13}"/>`; };
  const lab = [], put = (p, s) => { const w = s.length * 7.2 + 8; const off = p.r.sym === ST.sel[G.mkt] ? 15 : 10; let ax = p.x + off, a = "start"; if (ax + w > R) { ax = p.x - off; a = "end"; } let y = p.y + 4.5; for (let t = 0; t < 8 && lab.some(q => Math.abs(q.y - y) < 16 && Math.abs(q.cx - (a === "end" ? ax - w / 2 : ax + w / 2)) < (q.w + w) / 2); t++) y += (t % 2 ? -1 : 1) * 16 * Math.ceil((t + 1) / 2); lab.push({ x: ax, y, a, s, w, cx: a === "end" ? ax - w / 2 : ax + w / 2 }); };
  pts.filter(p => shown[p.r.sym] && key(p.r) > 1).sort((a, b) => key(b.r) - key(a.r)).slice(0, W < 560 ? 7 : 12).forEach(p => put(p, us ? p.r.sym : nameOf(p.r.sym).split(" ").slice(0, 2).join(" ")));
  const zone = us ? `<rect x="${L}" y="${T}" width="${f1(x(line) - L)}" height="${B - T}" rx="8" fill="var(--pet)" opacity="${storm ? .13 : .05}"/>` : `<rect x="${L}" y="${T}" width="${f1(x(line) - L)}" height="${f1((B - T) / 2)}" rx="8" fill="var(--pet)" opacity="${storm ? .15 : .06}"/>`;
  el.innerHTML = svg(W, H, zone + (us ? "" : [0, .5, 1].map(v => `<line class="grid" x1="${L}" x2="${R}" y1="${f1(B - v * (B - T))}" y2="${f1(B - v * (B - T))}"${v === .5 ? ' style="stroke:var(--line2);stroke-dasharray:5 4"' : ""}/>` + txt(L - 7, B - v * (B - T) + (v === 1 ? 9 : 4), String(100 * v), { a: "end" })).join(""))
    + `<line x1="${f1(x(line))}" x2="${f1(x(line))}" y1="${T}" y2="${B}" stroke="var(--pet)" stroke-width="1.5" stroke-dasharray="5 4"/><line class="grid" x1="${f1(x(0))}" x2="${f1(x(0))}" y1="${T}" y2="${B}"/>`
    + txt(L + 8, T + 20, storm ? "Buy corner" : "Buy corner, closed", { c: "strong" }) + (storm ? "" : txt(L + 8, T + 37, "opens in a storm"))
    + pts.filter(p => p.r.sym !== sel).sort((a, b) => key(a.r) - key(b.r)).map(dot).join("") + pts.filter(p => p.r.sym === sel).map(dot).join("") + lab.map(q => txt(q.x, q.y, q.s, { a: q.a, c: "strong halo" })).join("")
    + txt(L, H - 6, "◂ fell too far") + txt(x(0), H - 6, "normal", { a: "middle" }) + txt(R, H - 6, "ran too far ▸", { a: "end" }) + txt(x(line), H - 22, num(line, us ? 1 : 2), { a: "middle", c: "ink2" }), "Every stock by its stretch" + (us ? "" : " and its stock model score"));
  const s = $("svg", el); s.style.cursor = "pointer";
  s.onclick = e => { const b = s.getBoundingClientRect(), k = W / b.width, mx = (e.clientX - b.left) * k, my = (e.clientY - b.top) * k; let best = null, bd = 34; pts.forEach(p => { if (!shown[p.r.sym]) return; const q = Math.hypot(p.x - mx, p.y - my); if (q < bd) { bd = q; best = p; } }); if (best) { ST.sel[G.mkt] = best.r.sym; drawFig(el); const c = $("#picked"); if (c) c.innerHTML = picked(); } };
};
/* the stock picked on the map */
function picked() {
  const r = scanRow(ST.sel[G.mkt]); if (!r) return ""; const us = G.mkt === "us", need = needOf(r), p = us ? r.line : closeAt(r, LINE_A), own = heldNow()[r.sym], storm = wxOf(X().weather.ms) >= 2, used = us ? null : usedSignal()[r.sym];
  let line; if (own) line = us ? "The US paper book holds it." : `You hold it: ${pct(own.ret)} since ${dshort(own.bought)}.`;
  else if (r.z <= lineNow()) line = "It is already below its buy price from an earlier day, so it is not a new signal.";
  else if (p == null) line = "Its buy price is more than a quarter below today's close.";
  else line = `${storm ? "Its buy price for the next close is" : "In a storm, its buy price would be"} <b>${px(tickDown(p))}</b>, ${pct(need)} from here.` + (passes(r) ? "" : us ? " It has under 3 years of prices, so the book skips it." : " It would be skipped: " + esc(missing({ r, used })) + ".");
  return `<div class="row" style="align-items:flex-start"><div class="gr"><h3>${esc(us ? tidy(r.name) : nameOf(r.sym))}</h3><p class="mut" style="font-size:14px">${esc(r.sym)}${us ? "" : " · " + esc(secOf(r))}</p></div><div style="text-align:right"><b style="font-size:22px">${px(r.c)}</b><br><span class="${tone(r.chg)}">${pct(r.chg)}</span></div></div>
    <p style="margin-top:8px"><span class="chip">${term("stretch", "stretch")} <b>${num(r.z, 2)}</b></span> ${us ? "" : `<span class="chip">${term("ranker", "stock model")} <b>${r.ml == null ? "n/a" : Math.round(100 * r.ml)}</b></span> `}${r.loss ? '<span class="chip bad">losing money</span>' : ""}</p>
    <p class="sub">${line}</p><p style="margin-top:14px" class="row"><button type="button" class="btn" data-open="${esc(r.sym)}" data-mk="${G.mkt}">Open the chart</button><button type="button" class="btn quiet" data-star="${esc(r.sym)}" aria-pressed="${G.fav.includes(r.sym)}">${G.fav.includes(r.sym) ? "★ Saved" : "☆ Save"}</button></p>`;
}
const stretchBar = z => { const w = v => clamp((v + 4) / 8, 0, 1) * 100, a = w(Math.min(0, z)), b = w(Math.max(0, z)), l = w(lineNow()); return `<span class="sbar" aria-hidden="true"><i style="left:${a.toFixed(1)}%;width:${Math.max(2, b - a).toFixed(1)}%;background:${z <= lineNow() ? "var(--pet)" : z < 0 ? "var(--w1)" : "var(--w0)"}"></i><b style="left:${l.toFixed(1)}%"></b><u></u></span>`; };
const stockRow = r => { const own = heldNow()[r.sym], n = needOf(r); return `<li><button type="button" class="srow" data-open="${esc(r.sym)}" data-mk="${G.mkt}"><span><span class="t">${esc(G.mkt === "us" ? tidy(r.name) : nameOf(r.sym))}</span><span class="s">${esc(r.sym)}${r.ml != null ? " · model " + Math.round(100 * r.ml) : ""}${own ? ' · <b style="color:var(--petink)">held</b>' : ""}${r.loss ? ' · <span class="dn">losing money</span>' : ""}</span></span><span class="mid">${stretchBar(r.z)}<span class="s tn">${num(r.z, 2)}</span></span><span class="v"><b>${px(r.c)}</b><span class="s ${tone(r.chg)}">${pct(r.chg)}</span></span></button></li>`; };

/* the companies: one figure at a time, every company beside its sector's middle value */
const MET = { pe: ["Price / earnings", f => f.pe, v => num(v), "pe", 1, 40, "pe", "lowest first"], dy: ["Dividend", f => f.dy, v => pct(v, 1, false), "yield", -1, .1, "dy", "highest first"], roe: ["Return on equity", f => f.roe, v => pct(v, 0), "roe", -1, .35, "roe", "highest first"], gr: ["Profit growth", f => f.ni_q != null ? f.ni_q : f.ni_y, v => pct(v, 0), null, -1, 1, null, "fastest first"], de: ["Debt", f => f.de, v => num(v, 2), "debt", 1, 2, "de", "lowest first"], nm: ["Margin", f => f.nm, v => pct(v, 0), "margin", -1, .5, "nm", "highest first"], mcap: ["Size", f => f.mcap, v => big(v), null, -1, 2e5, null, "biggest first"] };
function finRows() {
  const m = MET[ST.met], q = ST.q.trim().toLowerCase(); let L = G.fin.list.filter(f => (!ST.sec || (f.sector || "Other") === ST.sec) && (!q || f.sym.includes(q) || String(f.name || "").toLowerCase().includes(q)));
  if (ST.cf === "profit") L = L.filter(f => f.profit === true); if (ST.cf === "pay") L = L.filter(f => f.dps > 0); if (ST.cf === "loss") L = L.filter(f => f.profit === false); if (ST.cf === "fav") L = L.filter(f => G.fav.includes(f.sym));
  return L.sort((a, b) => { const u = m[1](a), v = m[1](b); return u == null ? 1 : v == null ? -1 : m[4] * (u - v); });
}
const finRow = f => { const m = MET[ST.met], v = m[1](f), sc = (G.fin.sum.sectors || {})[f.sector || "Other"] || {}, s = m[6] ? sc[m[6]] : null, w = x => clamp(Math.abs(x) / m[5], 0, 1) * 100; return `<li><button type="button" class="srow two" data-co="${esc(f.sym)}"><span><span class="t">${esc(tidy(f.name))}</span><span class="s">${esc(f.sym)} · ${esc(f.sector || "Other")}</span></span><span class="v"><b class="${v != null && v < 0 ? "dn" : ""}">${v == null ? (ST.met === "pe" && f.profit === false ? "loss" : "none") : m[2](v)}</b>${s != null ? `<span class="s">sector ${m[2](s).replace("+", "")}</span>` : ""}</span><span class="gap" aria-hidden="true">${v != null ? `<i style="left:0;width:${w(v).toFixed(1)}%;background:${v < 0 ? "var(--dn)" : "var(--w1)"}"></i>` : ""}${s != null ? `<b style="left:calc(${w(s).toFixed(1)}% - 1px)"></b>` : ""}</span></button></li>`; };
function facts(sym) {
  if (!G.fin) return ""; const f = G.fin.by[sym]; if (!f) return `<p class="note">Yahoo has no accounts for ${esc(sym)}.</p>`;
  const sc = (G.fin.sum.sectors || {})[f.sector || "Other"] || {}, vs = (v, n) => v == null ? "" : "sector " + n(v), p0 = v => pct(v, 0, false), gr = f.ni_q != null ? [f.ni_q, "last quarter against a year before"] : [f.ni_y, "last year against the year before"];
  return `<p style="margin-top:6px"><span class="chip ${f.profit === false ? "bad" : f.profit ? "good" : ""}">${f.profit === false ? "losing money" : f.profit ? "making money" : "profit not known"}</span> <span class="chip ${f.dps > 0 ? "good" : ""}">${f.dps > 0 ? "paid " + px(f.dps) + " a share in dividends" : "no dividend in 12 months"}</span>${f.years ? ` <span class="chip">${f.years_loss ? ways(f.years_loss, "losing year") + " of " + f.years : "no losing year in " + f.years}</span>` : ""}</p>
    <div class="stats">${stat(big(f.mcap), "size, riyals")}${stat(f.pe != null ? num(f.pe) : f.profit === false ? "loss" : "n/a", term("pe", "price / earnings"), vs(sc.pe, num))}${stat(f.dy ? pct(f.dy, 1, false) : "none", term("yield", "dividend, a year"), vs(sc.dy, v => pct(v, 1, false)))}${stat(f.roe != null ? p0(f.roe) : "n/a", term("roe", "return on equity"), vs(sc.roe, p0))}
    ${stat(`<span class="${tone(f.ni)}">${big(f.ni)}</span>`, "profit, 12 months")}${stat(gr[0] != null ? `<span class="${tone(gr[0])}">${pct(gr[0], 0)}</span>` : "n/a", "profit growth", gr[1])}${stat(f.nm != null ? p0(f.nm) : "n/a", term("margin", "net margin"), vs(sc.nm, p0))}${stat(f.de != null ? num(f.de, 2) : "n/a", term("debt", "debt / equity"), vs(sc.de, v => num(v, 2)))}
    ${stat(big(f.rev), "sales, 12 months")}${stat(`<span class="${tone(f.fcf)}">${big(f.fcf)}</span>`, "free cash, 12 months", "what is left after bills and building")}${stat(f.pb != null ? num(f.pb, 2) : "n/a", "price / book", "against the owners' money")}${stat(f.cr != null ? num(f.cr, 2) : "n/a", "current ratio", "above 1: it can pay this year's bills")}</div>
    <p class="note">Yahoo's figures${f.last_q ? ", accounts to " + dfull(f.last_q) : ""}, in riyals (m million, bn billion, tn trillion). Tested in your research: profitable companies and dividend payers did better. The other figures are for understanding only.</p>`;
}
const secSelect = list => `<label class="mut" for="st-sec" style="display:none">Sector</label><select id="st-sec" class="fld" aria-label="Sector"><option value="">Every sector</option>${list.map(s => `<option${s === ST.sec ? " selected" : ""}>${esc(s)}</option>`).join("")}</select>`;

function vStocks() {
  const us = G.mkt === "us", d = X(); if (us && ST.mode === "co") ST.mode = "map";
  let h = `<section class="sec"><div class="wrap"><div class="row wrapx" style="justify-content:space-between"><h2>${ST.mode === "co" ? "Companies" : ST.mode === "list" ? "Every stock" : "The map"}</h2>${mktSeg()}</div><div style="margin-top:14px">${seg("stmode", us ? [["map", "Map"], ["list", "List"]] : [["map", "Map"], ["list", "List"], ["co", "Companies"]], ST.mode, "Show as")}</div>`;
  if (!d) return h + `<p class="sub">${G.err.us ? "The US figures could not be loaded." : "Loading the US figures…"}</p></div></section>`;
  if (ST.mode === "co") {
    if (!G.fin) return h + `<p class="sub">${esc(G.finErr || G.err.fin || "Loading the accounts…")}</p></div></section>`;
    const secs = [...new Set(G.fin.list.map(f => f.sector || "Other"))].sort();
    return h + `<p class="sub">One figure at a time for ${G.fin.list.length} companies. The black mark is the middle of the company's own sector. Tap a company for all its figures.</p><div class="tools">${seg("met", Object.keys(MET).map(k => [k, MET[k][0]]), ST.met, "Figure")}${seg("cf", [["all", "All"], ["profit", "Making money"], ["pay", "Pay dividends"], ["loss", "Losing money"], ["fav", "Saved"]], ST.cf, "Filter")}<div class="pair"><input id="st-q" class="fld" type="search" placeholder="Find a stock" value="${esc(ST.q)}" aria-label="Find a company" autocomplete="off">${secSelect(secs)}</div></div><div id="rows">${finList()}</div></div></section>`;
  }
  const secs = us ? [] : [...new Set((d.scan || []).map(secOf))].sort(), storm = wxOf(d.weather.ms) >= 2;
  if (!ST.sel[G.mkt] || !scanRow(ST.sel[G.mkt])) { const t = us ? null : triggers().ready[0]; ST.sel[G.mkt] = t ? t.r.sym : ((d.scan || [])[0] || {}).sym; }
  const filters = `<div class="tools">${seg("stfilt", [["all", "All " + (d.scan || []).length], ["near", "Near a buy"], ["low", "Fell too far"], ["own", us ? "Held on paper" : "You hold"], ["fav", "Saved"]].concat(us ? [] : [["loss", "Losing money"]]), ST.filt, "Filter")}<div class="pair"><input id="st-q" class="fld" type="search" placeholder="Find a stock" value="${esc(ST.q)}" aria-label="Find a stock" autocomplete="off">${us ? "" : secSelect(secs)}</div></div>`;
  if (ST.mode === "list") return h + filters + `<div class="pair" style="margin-top:10px"><select id="st-sort" class="fld" aria-label="Order">${[["near", "Closest to its buy price"], ["low", "Fell the most first"], ["high", "Ran the most first"], ["model", "Best model score first"], ["up", "Rose the most today"], ["down", "Fell the most today"], ["name", "By name"]].filter(o => !(us && o[0] === "model")).map(o => `<option value="${o[0]}"${o[0] === ST.sort ? " selected" : ""}>${o[1]}</option>`).join("")}</select></div><div id="rows">${stockList()}</div></div></section>`;
  return h + `<p class="sub">${us ? `Each dot is one of the 200 US stocks people trade most options on. Left: the price ${term("stretch", "fell too far")}.` : `Each dot is a stock. Left: the price ${term("stretch", "fell too far")}. Higher: the ${term("ranker", "stock model")} likes it more. Your plan buys in the shaded corner${storm ? "." : ", but only in a storm."}`}</p>${filters}${fig("map", "Map of every stock")}${legend([["var(--pet)", us ? "held on paper" : "you hold it", "dt"], ["var(--och)", "in the corner or within 5% of its buy price", "dt"], ["var(--mut)", us ? "the others" : "the others (hollow: losing money)", "dt"]])}<div id="picked" class="pick">${picked()}</div></div></section>`;
}
const stockList = () => { const R = rowsNow(); return `<p class="note" style="margin:12px 0 0">${ways(R.length, "stock")}. The bar is the stretch: left of the middle the price fell, right it rose, the dashed mark is the buy line.</p><ul class="list">${R.slice(0, ST.n).map(stockRow).join("") || `<li class="item"><span class="s">No stock fits.</span></li>`}</ul>${R.length > ST.n ? `<button type="button" class="btn quiet" data-more style="margin-top:14px;width:100%">Show ${Math.min(60, R.length - ST.n)} more</button>` : ""}`; };
const finList = () => { const R = finRows(); return `<p class="note" style="margin:12px 0 0">${ways(R.length, "company", "companies")}, ${MET[ST.met][7]}.${MET[ST.met][3] ? " " + esc(MEAN[MET[ST.met][3]][1]) : ""}</p><ul class="list">${R.slice(0, ST.n).map(finRow).join("") || `<li class="item"><span class="s">No company fits.</span></li>`}</ul>${R.length > ST.n ? `<button type="button" class="btn quiet" data-more style="margin-top:14px;width:100%">Show ${Math.min(60, R.length - ST.n)} more</button>` : ""}`; };
const refill = () => { const r = $("#rows"); if (r) r.innerHTML = ST.mode === "co" ? finList() : stockList(); redraw("map"); };
function mStocks() { if (!G.fin && ST.mode === "co") loadFin().then(() => { if (G.view === "stocks") paint(true); }); if (G.mkt === "us" && !G.U && !G.err.us) setTimeout(() => { if (G.view === "stocks") paint(true); }, 1200); }
CHANGE["st-sec"] = v => { ST.sec = v; ST.n = 40; refill(); }; CHANGE["st-sort"] = v => { ST.sort = v; ST.n = 40; refill(); }; INPUT["st-q"] = v => { ST.q = v; ST.n = 40; clearTimeout(INPUT.t); INPUT.t = setTimeout(refill, 140); };
