/* ---------- stocks: the map, the list, the companies ---------- */
const CHANGE = {}, INPUT = {};
const ST = { mode: store.get("stmode") || "map", sort: "near", filt: "all", q: "", sec: "", sel: { sa: null, us: null }, met: "pe", cf: "all", n: 40 };
const mktSeg = () => seg("mkt", [["sa", "Saudi"], ["us", "US 200"], ["op", "US options"]], ovOn() ? "op" : G.mkt, "Market");
const needOf = r => { if (G.mkt === "us") { const u = usRow(r.sym), n = u && (usBadThen() ? u.needB : u.needC); return n ? n[1] : null; } const p = closeAt(r, LINE_A); return p ? p / r.c - 1 : null; };
const lineNow = () => LINE_A;
const passes = r => !r.loss && r.ml != null && r.ml >= .5;
/* the US side: the running favourites of the map. The older US paper book stands on the chart page (paperUS) */
const heldNow = () => { const o = {}; if (G.mkt === "us") usOpen().forEach(e => { o[e.sym] = { sym: e.sym, ev: e, ret: e.net }; }); else holdings().forEach(h => { o[h.sym] = h; }); return o; };
const secOf = r => G.mkt === "us" ? "" : r.sec || "Other";

function rowsNow() {
  const d = X(), own = heldNow(), q = ST.q.trim().toLowerCase();
  let R = (d.scan || []).filter(r => r.z != null && (!ST.sec || secOf(r) === ST.sec) && (!q || r.sym.toLowerCase().includes(q) || String(r.name || "").toLowerCase().includes(q)));
  if (ST.filt === "near") R = R.filter(r => { const n = needOf(r); return n != null && n > -.05 && passes(r) && r.z > lineNow(); });
  if (ST.filt === "own") R = R.filter(r => own[r.sym]);
  if (ST.filt === "fav") R = R.filter(r => G.fav.includes(r.sym));
  if (ST.filt === "loss") R = R.filter(r => r.loss);
  if (ST.filt === "low") R = R.filter(r => r.z <= -1.5);
  if (LENS[ST.filt]) R = R.filter(LENS[ST.filt][1]);
  const S = { near: (a, b) => (needOf(b) == null ? -9 : needOf(b)) - (needOf(a) == null ? -9 : needOf(a)), low: (a, b) => a.z - b.z, high: (a, b) => b.z - a.z, model: (a, b) => (b.ml || 0) - (a.ml || 0), up: (a, b) => (b.chg || 0) - (a.chg || 0), down: (a, b) => (a.chg || 0) - (b.chg || 0), strong: (a, b) => (usRow(b.sym) || {}).pl - (usRow(a.sym) || {}).pl || 0, ground: (a, b) => (groundNow(b) || 0) - (groundNow(a) || 0) || a.z - b.z, name: (a, b) => String(a.name).localeCompare(String(b.name)) };
  return R.sort(S[ST.sort] || S.near);
}

const stretchBar = z => { const w = v => clamp((v + 4) / 8, 0, 1) * 100, a = w(Math.min(0, z)), b = w(Math.max(0, z)), l = w(lineNow()); return `<span class="sbar" aria-hidden="true"><i style="left:${a.toFixed(1)}%;width:${Math.max(2, b - a).toFixed(1)}%;background:${z <= lineNow() ? "var(--pet)" : z < 0 ? "var(--w1)" : "var(--w0)"}"></i><b style="left:${l.toFixed(1)}%"></b><u></u></span>`; };
const stockRow = r => { if (G.mkt === "us") return usListRow(r); const own = heldNow()[r.sym], n = needOf(r); return `<li><button type="button" class="srow" data-open="${esc(r.sym)}" data-mk="${G.mkt}"><span><span class="t">${esc(G.mkt === "us" ? tidy(r.name) : nameOf(r.sym))}</span><span class="s">${esc(r.sym)}${ST.sort === "ground" ? (groundNow(r) == null ? " · no steady ground" : " · ground " + pts(groundNow(r)) + (fades(groundPatch(r)) ? "?" : "")) : r.ml != null ? " · model " + Math.round(100 * r.ml) : ""}${own ? ' · <b style="color:var(--petink)">held</b>' : ""}${r.loss ? ' · <span class="dn">losing money</span>' : ""}</span></span><span class="mid">${stretchBar(r.z)}<span class="s tn">${num(r.z, 2)}</span></span><span class="v"><b>${px(r.c)}</b><span class="s ${tone(r.chg)}">${pct(r.chg)}</span></span></button></li>`; };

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
  if (ovOn()) return vOptions();
  const us = G.mkt === "us", d = X(); if (us && ST.mode === "co") ST.mode = "map"; const M = ST.mode;
  let h = `<section class="sec"><div class="wrap"><div class="row wrapx" style="justify-content:space-between"><h1>${M === "co" ? "Companies" : M === "list" ? "Every stock" : M === "blocks" ? "The market" : "The map"}</h1>${mktSeg()}</div><div style="margin-top:14px">${seg("stmode", [["map", "Map"], ["blocks", "Blocks"], ["list", "List"]].concat(us ? [] : [["co", "Companies"]]), M, "Show as")}</div>`;
  if (!d) return h + `<p class="sub">${G.err.us ? "The US figures could not be loaded." : "Loading the US figures…"}</p></div></section>`;
  if (M === "co") {
    if (!G.fin) return h + `<p class="sub">${esc(G.finErr || G.err.fin || "Loading the accounts…")}</p></div></section>`;
    const secs = [...new Set(G.fin.list.map(f => f.sector || "Other"))].sort();
    return h + `<p class="sub">One figure at a time for ${G.fin.list.length} companies. The black mark is the middle of the company's own sector. Tap a company for all its figures.</p><div class="tools">${seg("met", Object.keys(MET).map(k => [k, MET[k][0]]), ST.met, "Figure")}${seg("cf", [["all", "All"], ["profit", "Making money"], ["pay", "Pay dividends"], ["loss", "Losing money"], ["fav", "Saved"]], ST.cf, "Filter")}<div class="pair"><input id="st-q" class="fld" type="search" placeholder="Find a stock" value="${esc(ST.q)}" aria-label="Find a company" autocomplete="off">${secSelect(secs)}</div></div><div id="rows">${finList()}</div></div></section>`;
  }
  const secs = us ? [] : [...new Set((d.scan || []).map(secOf))].sort(), n = (d.scan || []).length;
  if (!ST.sel[G.mkt] || !scanRow(ST.sel[G.mkt])) { const t = us ? null : triggers().ready[0]; ST.sel[G.mkt] = t ? t.r.sym : ((d.scan || [])[0] || {}).sym; }
  if (us) usFirstPick();
  const filters = `<div class="tools">${seg("stfilt", us ? [["all", "All " + n], ["usfav", "Favourites"], ["usnear", "Close to one"], ["strong", "Strong"], ["low", "Fell too far"], ["own", "Running"], ["fav", "Saved"]] : [["all", "All " + n], ["near", "Near a buy"], ["own", "You hold"], ["good", "Good ground"], ["low", "Fell too far"]].concat([["high", "Near its high"], ["family", "Rising sector"], ["raised", "Raised dividend"], ["pays", "Pays dividends"], ["steadyprice", "Calm price"], ["fav", "Saved"], ["loss", "Losing money"]]), ST.filt, "Light up")}<div class="pair"><input id="st-q" class="fld" type="search" placeholder="Find a stock" value="${esc(ST.q)}" aria-label="Find a stock" autocomplete="off">${us ? "" : secSelect(secs)}</div></div><p id="lens" class="note"${LENS[ST.filt] ? "" : " hidden"} style="margin-top:10px">${lensSay()}</p>`;
  if (M === "list") return h + filters + `<div class="pair" style="margin-top:10px"><select id="st-sort" class="fld" aria-label="Order">${(us ? [["near", "Closest to a favourite"], ["strong", "Strongest first"]] : [["near", "Closest to its buy price"], ["ground", "Best ground first"]]).concat([["low", "Fell the most first"], ["high", "Ran the most first"], ["model", "Best model score first"], ["up", "Rose the most today"], ["down", "Fell the most today"], ["name", "By name"]]).filter(o => !(us && o[0] === "model")).map(o => `<option value="${o[0]}"${o[0] === ST.sort ? " selected" : ""}>${o[1]}</option>`).join("")}</select></div><div id="rows">${stockList()}</div></div></section>`;
  const grid = (left, below) => `<div class="mapgrid"><div>${left}</div><div id="picked" class="pick">${picked()}</div></div><div id="picked2">${weighed()}</div>${below || ""}</div></section>`, st = `<div id="mstrip">${strip()}</div>`;
  if (M === "blocks") return h + `<p class="sub">${us ? "A bigger block: more money traded in it each day." : "A bigger block is a bigger company. The sizes are squeezed, or Aramco would fill the picture."}</p>` + grid(`${seg("mpaint", paintsNow().map(k => [k, PAINT[k][0]]), paintsNow().includes(MP.paint) ? MP.paint : "chg", "Colour by")}${fig("blocks", "Every stock as a block")}<div id="pkey">${paintKey()}</div>${st}${filters}`);
  if (us) return h + usView(filters);
  return h + `<p class="sub">Left: the price ${term("stretch", "fell too far")}. Higher: the ${term("ranker", "stock model")} likes it more. The ${term("ground", "ground")} shows what usually came next: ${GKEY}.</p>` + grid(`<div id="mwx">${wxSeg()}</div>${fig("map", "Map of every stock")}${st}${timeBox()}<div id="mkey">${mapKey()}</div>${filters}`, `${cardBox()}<div id="ideas">${ideasBox()}</div>`);
}
const stockList = () => { const R = rowsNow(), us = G.mkt === "us"; return `<p class="note" style="margin:12px 0 0">${ways(R.length, us ? "share" : "stock")}. ${us && !usBadThen() ? "The bar is the move of the last 3 days: left of the middle the price fell, right it rose. A favourite is strong (80 or more) and left of the dashed mark." : `The bar is the stretch: left of the middle the price fell, right it rose, the dashed mark is ${us ? "the line of the favourites" : "the buy line"}.`}</p><ul class="list">${R.slice(0, ST.n).map(stockRow).join("") || `<li class="item"><span class="s">No stock fits.</span></li>`}</ul>${R.length > ST.n ? `<button type="button" class="btn quiet" data-more style="margin-top:14px;width:100%">Show ${Math.min(60, R.length - ST.n)} more</button>` : ""}`; };
const finList = () => { const R = finRows(); return `<p class="note" style="margin:12px 0 0">${ways(R.length, "company", "companies")}, ${MET[ST.met][7]}.${MET[ST.met][3] ? " " + esc(MEAN[MET[ST.met][3]][1]) : ""}</p><ul class="list">${R.slice(0, ST.n).map(finRow).join("") || `<li class="item"><span class="s">No company fits.</span></li>`}</ul>${R.length > ST.n ? `<button type="button" class="btn quiet" data-more style="margin-top:14px;width:100%">Show ${Math.min(60, R.length - ST.n)} more</button>` : ""}`; };
const refill = () => { const r = $("#rows"); if (r) r.innerHTML = ST.mode === "co" ? finList() : stockList(); redraw("map", "blocks"); const l = $("#lens"); if (l) { l.hidden = !LENS[ST.filt]; l.innerHTML = lensSay(); } };
function mStocks() {
  if (ovOn()) { mOptions(); return; }
  if (!G.fin && ST.mode === "co") loadFin().then(() => { if (G.view === "stocks") paint(true); });
  if (G.mkt === "us" && !G.U && !G.err.us) setTimeout(() => { if (G.view === "stocks") paint(true); }, 1200);
  if (ST.mode === "co" || !X()) return; const mk = G.mkt, sel = ST.sel[mk], here = () => G.view === "stocks" && G.mkt === mk && ST.mode !== "co"; loadStock(sel, mk).then(() => { if (here() && !MP.k) redraw("map"); });
  if (mk === "us") { usLoad(here); return; }                                  /* the prices behind the favourites, or the accounts and prices behind the scale, arrive after the map is on the screen */
  Promise.all([loadFin(), loadAcc()]).then(() => facts112() ? null : loadAll("sa")).then(() => { if (!facts112()) G.WFerr = 1; if (!here()) return; cardAgain(); refill(); if (MP.aim) requestAnimationFrame(toScale); MP.aim = 0; });
}
CHANGE["st-sec"] = v => { ST.sec = v; ST.n = 40; refill(); }; CHANGE["st-sort"] = v => { ST.sort = v; ST.n = 40; refill(); }; INPUT["st-q"] = v => { ST.q = v; ST.n = 40; clearTimeout(INPUT.t); INPUT.t = setTimeout(refill, 140); };
