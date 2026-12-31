/* ---------- the shell: views, routes, taps and data ---------- */
const VIEW = { today: [vToday, mToday], stocks: [vStocks, mStocks], chart: [vChart, mChart], strategies: [vStrategies, mStrategies], proof: [vProof, mProof], rebound: [vRebound, mRebound], discount: [vDiscount, mDiscount], january: [vJanuary, mJanuary], account: [vAccount, mAccount] };
const ALIAS = { scanner: "stocks", books: "strategies", research: "proof" };
const main = $("#main");
function paint(keep) {
  if (!G.D) return;
  const y = scrollY, v = VIEW[G.view]; untip();
  document.body.classList.toggle("onsky", G.view === "today"); main.dataset.v = G.view;
  $$("#tabs a").forEach(a => a.dataset.v === (["rebound", "discount", "january", "account"].includes(G.view) ? "strategies" : G.view) ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  const d = G.mkt === "us" && (G.view === "stocks" || G.view === "chart") && G.U ? G.U : G.D;
  $("#dayline").dataset.t = "Prices to " + day(G.view === "rebound" && G.rebp ? G.rebp.asof : G.view === "discount" && G.disc ? G.disc.asof : G.view === "january" && G.jan ? G.jan.priced : G.view === "account" && G.whole ? G.whole.asof : d.asof); updDraw();
  try { main.innerHTML = v[0](); mountFigs(main); v[1](); } catch (e) { console.error("view " + G.view, e); main.innerHTML = `<div class="wrap sec"><h2>This screen could not be drawn</h2><p class="sub">The other screens still work. ${esc(why(e))}</p></div>`; }
  scrollTo(0, keep ? y : 0);
}
function route() { if (CT.full) fullChart(false); const p = location.hash.replace("#", "").split("-"), h = ALIAS[p[0]] || p[0]; if (FM.play) filmStop(); mapStop(); G.view = VIEW[h] ? h : "today"; G.arg = p.slice(1).join("-");
  if (G.view === "chart" && G.arg && G.D) { if (G.D.chart.index[G.arg] != null) pick(G.arg, "sa"); else if (((G.U || {}).chart || {}).index && G.U.chart.index[G.arg] != null) pick(G.arg, "us"); }
  if (G.view === "proof" && ["works", "walk", "books", "ideas", "storms", "leaders", "choices", "record"].includes(G.arg)) { PF.tab = G.arg; store.set("prooftab", G.arg); }
  if (G.view === "stocks" && G.arg === "options") { G.mkt = "us"; store.set("mkt", "us"); OV.on = 1; ovKeep(); }
  if (G.view === "stocks" && G.arg === "short") { G.mkt = "sa"; store.set("mkt", "sa"); SD.on = 1; sdKeep(); hbOff(); }
  if (G.view === "stocks" && G.arg === "habits") { G.mkt = "sa"; store.set("mkt", "sa"); sdOff(); HB.on = 1; hbKeep(); }
  closeSheet(); paint(); }                                                     /* #chart-2222 opens one stock, #proof-storms one part, #strategies-trendR one rule */
const go = v => { if (location.hash === "#" + v) route(); else location.hash = v; };
function pick(sym, mk = G.mkt) { G.mkt = mk; G.sym[mk] = sym; store.set("mkt", mk); store.set(mk === "us" ? "usym" : "sym", sym); }
function toggleFav(sym) { const k = G.fav.indexOf(sym); if (k >= 0) G.fav.splice(k, 1); else G.fav.push(sym); store.set("fav", JSON.stringify(G.fav)); }

const press = el => $$("button", el.parentElement).forEach(b => b.setAttribute("aria-pressed", b === el));
const TAP = {                                                                /* what a tap on a data-<name> button does; the later views add theirs */
  mkt: v => { if (clsNow() === v) return; OV.on = v === "op" ? 1 : 0; ovKeep(); SD.on = v === "sd" ? 1 : 0; sdKeep(); HB.on = v === "hb" ? 1 : 0; hbKeep(); G.mkt = v === "us" || v === "op" ? "us" : "sa"; store.set("mkt", G.mkt); mapStop(); MP.k = 0; MP.wx = MP.patch = null; ST.sec = ""; ST.q = ""; ST.filt = "all"; ST.sort = "near"; paint(true); },
  stmode: v => { mapStop(); MP.k = 0; MP.wx = MP.patch = null; ST.mode = v; ST.n = 40; ST.sec = ""; ST.q = ""; store.set("stmode", v); paint(true); },
  stfilt: (v, el) => { ST.filt = v; ST.n = 40; press(el); refill(); },
  met: v => { ST.met = v; ST.n = 40; paint(true); },
  cf: (v, el) => { ST.cf = v; ST.n = 40; press(el); refill(); },
  more: () => { ST.n += 60; refill(); },
  star: (v, el) => { toggleFav(v); const on = G.fav.includes(v); el.setAttribute("aria-pressed", on); el.textContent = on ? "★ Saved" : "☆ Save"; },
  co: v => { loadFin().then(() => openSheet(esc(nameOf(v)), facts(v) + `<p style="margin-top:18px"><button type="button" class="btn" data-open="${esc(v)}" data-mk="sa">Open the chart</button></p>`)); },
  /* the strategies */
  smkt: v => { if (SB.m === v) return; SB.m = v; SB.hi = ""; store.set("smkt", v); paint(true); },
  per: v => { SB.per[SB.m] = v; paint(true); },
  mixe: (v, el) => { SB.mixe = v; store.set("mixe", v); press(el); mixOut(); },
  choose: v => { const m = SB.m, s = stratAt(m, v), d = { key: v, name: s.name, at: new Date().toLocaleDateString("en-CA") }; SB.saving = true; SB.say = ""; paint(true); G.db.doc(PREFS[m]).set(d).then(() => { G.choice[m] = d; }, e => { SB.say = "It could not be saved (" + why(e) + "). Try again in a moment."; }).then(() => { SB.saving = false; if (G.view === "strategies") paint(true); }); },
  sbf: (v, el) => { SB.filt = v; SB.n = 12; press(el); sigList(); },
  sbmore: () => { SB.n += 40; sigList(); },
  play: () => filmPlay(),
  spd: (v, el) => { FM.spd = +v; press(el); },
  /* the proof */
  ptab: v => go("proof-" + v),
  words: () => openWords(),
  wn: (v, el) => { PF.n = v; press(el); redraw("water"); },
  srule: v => { PF.rule = v; const L = sizeRules()[v][1]; PF.size = Math.max(0, L.findIndex(s => Math.abs(s.mult - 1) < .01)); $("#sizing").innerHTML = sizeBox(); },
  film: v => { SB.m = "sa"; store.set("smkt", "sa"); FM.want = v; go("strategies-A"); },
  /* the chart */
  picker: () => openPicker(),
  pkmk: v => { G.mkt = v; store.set("mkt", v); pkQ = ""; openPicker(); },
  step: v => { const L = stockOrder(), k = L.indexOf(G.sym[G.mkt]); chartGo(L[(k + +v + L.length) % L.length]); },
  pre: v => { CT.pre = v; store.set("preset", v); chartLayers(); },
  rng: (v, el) => { CT.range = +v; store.set("range", v); press(el); CT.hover = null; setRange(+v); },
  full: () => fullChart(!CT.full),
  turn: () => { CT.rot = !CT.rot; $("#full").classList.toggle("rot", CT.rot); CT.lo = null; setRange(rangeNow(), true); },
  lines: () => openLayers(),
  kind: (v, el) => { CT.kind = v; store.set("kind", v); press(el); chartRepaint(); },
  layer: (v, el) => { CT.on.has(v) ? CT.on.delete(v) : CT.on.add(v); el.setAttribute("aria-checked", CT.on.has(v)); CT.pre = "own"; store.set("preset", "own"); store.set("layers", JSON.stringify([...CT.on])); chartLayers(true); }
};
Object.assign(TAP, IDTAP, RBTAP, DSTAP, JNTAP, ACTAP, MPTAP, OVTAP, SDTAP, VWTAP, HBTAP, WKTAP, BKTAP);
const chartLayers = keep => { if (!keep) CT.on = layersNow(); $("#ctpre").innerHTML = presetSeg(); preSee(); $("#ctkey").innerHTML = chartKey(); vwSync(); $("#ro")._k = null; setRange(rangeNow()); };
main.addEventListener("click", tapped); $("#sheetin").addEventListener("click", tapped); $("#fullin").addEventListener("click", tapped);
function tapped(e) {
  const o = e.target.closest("[data-open]"); if (o) { pick(o.dataset.open, o.dataset.mk || "sa"); closeSheet(); go("chart"); return; }
  const g = e.target.closest("[data-goto]"); if (g) { if (g.dataset.mk) { G.mkt = g.dataset.mk; store.set("mkt", G.mkt); ovOff(); sdOff(); hbOff(); } go(g.dataset.goto); return; }
  for (let el = e.target; el && el !== e.currentTarget; el = el.parentElement) for (const k in el.dataset || {}) if (TAP[k]) { TAP[k](el.dataset[k], el); return; }
}
main.addEventListener("change", e => {
  if (e.target.id === "acct") { G.acct = Math.max(0, +e.target.value.replace(/[^0-9.]/g, "") || 0); store.set("acct", G.acct); paint(true); return; }
  const f = CHANGE[e.target.id]; if (f) f(e.target.value, e.target);
});
for (const el of [main, $("#sheetin"), $("#fullin")]) el.addEventListener("input", e => { const f = INPUT[e.target.id]; if (f) f(e.target.value, e.target); });
$("#full").addEventListener("cancel", e => { e.preventDefault(); fullChart(false); });
Object.assign(CHANGE, { sbyear: v => { SB.year = v; SB.n = 12; sigList(); }, sbold: (v, el) => { SB.old = el.checked; sigList(); }, fjump: v => { if (!v || !FM.data) return; filmStop(); const d = dn(v.replace(/-/g, "")) + 45; let k = 0; while (k < FM.data.T.length - 1 && FM.data.T[k + 1] <= d) k++; filmTo(k); } });
Object.assign(INPUT, { sbq: v => { SB.q = v; SB.n = 12; sigList(); }, mixw: v => { SB.mixw = +v; store.set("mixw", v); mixOut(); }, szr: v => { PF.size = +v; $("#szout").innerHTML = sizeOut(); }, fpos: v => { if (!FM.data) return; filmStop(); FM.t = +v; filmDraw(); filmSay(true); } });
addEventListener("hashchange", route);
const recolour = () => { inkCache = {}; chartRepaint(); filmDraw(); };
try { matchMedia("(prefers-color-scheme: dark)").addEventListener("change", recolour); } catch (e) { /* old browser: colours follow on the next draw */ }
new MutationObserver(recolour).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

/* a new version of the page reloads it for everyone who has it open: keep what was typed in the search fields */
const HOT = window.claude && window.claude.hot;
if (HOT && HOT.snapshot) HOT.snapshot(() => ({ v: 1, st: ST.q, sb: SB.q }));
if (HOT && HOT.ready) HOT.ready(d => { if (!d || d.v !== 1 || !(d.st || d.sb)) return; ST.q = String(d.st || ""); SB.q = String(d.sb || ""); if (G.D) paint(true); });

/* ---------- start ---------- */
const say = t => { const w = $("#wait"); if (w) w.textContent = t; };
(async () => {
  try {
    const slow = setTimeout(() => say("Still opening. The first visit of the day takes a few seconds…"), 5000);
    G.db = await (window.claude && window.claude.use ? window.claude.use("db") : null);
    if (!G.db) { clearTimeout(slow); say("Your terminal's data opens inside Claude, signed in as you."); return; }
    G.dbok = true;
    const side = Promise.all([loadBook("sa", "A"), once("plan", () => readDoc("plan/now").then(d => { G.plan = d; })), loadMarket("sa")]);
    G.db.doc("fable/latest").onSnapshot(async s => {
      if (!s.exists) { say("The first list has not been written yet."); return; }
      const first = !G.D, moved = G.D && G.D.asof !== s.data().asof; G.D = s.data(); clearTimeout(slow);
      if (moved) { G.M.sa = null; G.C.sa = {}; G.SDOC = {}; G.SI = { sa: null, us: null, short: null }; G.fin = null; await Promise.all([loadBook("sa", "A"), loadMarket("sa")]); }
      if (first) { await Promise.race([side, new Promise(r => setTimeout(r, 6000))]); G.sym.sa = G.sym.sa && G.D.chart.index[G.sym.sa] != null ? G.sym.sa : ((holdings()[0] || G.D.scan[0] || {}).sym || "2222"); route(); side.then(() => { if (G.view === "today") paint(true); }); }
      else paint(true);
    }, e => say("The data could not be read (" + why(e) + "). Reload the page to try again."));
    G.db.doc("us/latest").onSnapshot(s => { if (!s.exists) return; const first = !G.U; G.U = s.data(); if (!first) { G.M.us = null; G.C.us = {}; } if (G.D && (G.view === "today" || G.mkt === "us")) paint(true); }, e => { G.err.us = why(e); });
    updListen();
    loadJan().then(() => { if (G.jan && G.D && ["today", "strategies", "january"].includes(G.view)) paint(true); });
    loadWhole().then(() => { if (G.whole && G.D && ["strategies", "account"].includes(G.view)) paint(true); });
    readDoc("lab/leaders").then(setLab).catch(e => { G.err.lab = why(e); }).then(() => { G.labDone = true; if (G.D && (G.view === "proof" || G.view === "strategies")) paint(true); });
    G.db.collection("days").orderBy("asof", "desc").limit(30).get().then(q => { G.log = q.docs.map(d => d.data()); }).catch(e => { G.err.log = why(e); });
    for (const [k, p] of [["sa", "prefs/choice"], ["us", "prefs/choice_us"], ["short", "prefs/choice_short"]]) readDoc(p).then(d => { G.choice[k] = d; }).catch(e => { G.err[p] = why(e); });
  } catch (e) { console.error("start", e); say("The terminal could not open (" + why(e) + "). Reload the page to try again."); }
})();
