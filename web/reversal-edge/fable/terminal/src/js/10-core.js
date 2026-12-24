/* ---------- helpers ---------- */
const $ = (q, r = document) => r.querySelector(q), $$ = (q, r = document) => [...r.querySelectorAll(q)];
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const minus = s => String(s).replace(/-/g, "−"), ok = x => x != null && isFinite(x), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const pct = (x, n = 1, sign = true) => { if (!ok(x)) return "n/a"; const v = 100 * x, r = v.toFixed(n); return (sign && +r > 0 ? "+" : "") + minus(+r === 0 ? r.replace("-", "") : r) + "%"; };
const num = (x, n = 1) => ok(x) ? minus(Number(x).toFixed(n)) : "n/a";
const px = x => !ok(x) ? "n/a" : x >= 100 ? x.toFixed(1) : x.toFixed(2);
const tickDown = x => Math.floor(x * 100 + 1e-6) / 100;                      /* the highest price in halalas at or below x */
const sar = x => "SAR " + Math.round(x).toLocaleString("en-US");
const big = v => v == null ? "n/a" : (v < 0 ? "−" : "") + (Math.abs(v) >= 1e6 ? (Math.abs(v) / 1e6).toFixed(2) + " tn" : Math.abs(v) >= 1000 ? (Math.abs(v) / 1000).toFixed(1) + " bn" : Math.round(Math.abs(v)) + " m");
const tone = x => !ok(x) || x === 0 ? "" : x > 0 ? "up" : "dn";
const utc = s => { const p = String(s).split("-"); return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])); };
const iso = d => d.toISOString().slice(0, 10);                                /* only ever used on dates built with utc() */
const ymd = n => { const s = String(n || ""); return s.length === 8 ? s.slice(0, 4) + "-" + s.slice(4, 6) + "-" + s.slice(6) : null; };
const day = s => { if (!s) return "n/a"; const d = utc(s); return DOW[d.getUTCDay()] + " " + d.getUTCDate() + " " + MON[d.getUTCMonth()]; };
const dshort = s => { if (!s) return "n/a"; const d = utc(s); return d.getUTCDate() + " " + MON[d.getUTCMonth()]; };
const dfull = s => s ? dshort(s) + " " + s.slice(0, 4) : "n/a";
const ways = (n, one, many) => n + " " + (n === 1 ? one : many || one + "s");
const store = { get: k => { try { return localStorage.getItem("fable." + k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem("fable." + k, v); } catch (e) { /* private mode: nothing kept */ } } };
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const why = e => (e && (e.code || e.message)) || "no answer";

/* ---------- the weather ---------- */
const WX = ["Calm", "Clouds", "Storm", "Deep storm"], LINE_A = -2.22, LINE_AW = -1.87, LINE_SW = -2.5, GATE = -1.18, CALM = -.59, DEEP = -2.53;
const wxOf = ms => !ok(ms) ? null : ms <= DEEP ? 3 : ms <= GATE ? 2 : ms > CALM ? 0 : 1;

/* ---------- colours for canvas: a variable's real colour in the theme on screen ---------- */
let inkCache = {};
const ink = n => { if (inkCache[n]) return inkCache[n]; const p = $("#probe"); p.hidden = false; p.style.color = "var(--" + n + ")"; const c = getComputedStyle(p).color; p.hidden = true; return inkCache[n] = c; };

/* ---------- one-line meanings, a tap away ---------- */
const MEAN = {
  stretch: ["Stretch", "How far a price has moved from its normal, counted in its own usual wobbles. 0 is normal, −2.22 or lower is unusually low. Your plan buys low stretches in a storm."],
  momentum: ["Market momentum", "How strongly the whole market moved over the last 60 sessions, in its own usual wobbles. Above −0.59 is calm, −1.18 or lower is a storm, −2.53 or lower is a deep storm."],
  ranker: ["Stock model", "A model that scores every stock each day from 0 to 100: how likely it is to do better than the other stocks in the coming weeks. Your plan needs 50 or more."],
  marketmodel: ["Market model", "A model that reads the whole market and says whether the coming weeks look positive. Your plan buys only when it is positive."],
  fall: ["Worst fall", "The biggest drop of the account from a high to the next low. It is the pain you would have had to sit through."],
  growth: ["Growth a year", "How much the whole account grew in an average year, after trading costs, with idle money earning nothing."],
  session: ["Session", "One trading day of the exchange. 40 sessions are about 8 weeks."],
  market: ["The market line", "All liquid Saudi stocks counted equally, so one giant company cannot hide what most stocks do."],
  ground: ["The ground", ""],                                                  /* written in 42-ground.js, with the measured numbers */
  gate: ["Condition", "Something that must be true before your plan may buy: storm weather, a positive market model, a stock model score of 50 or more, and a company that is not losing money."],
  paper: ["On paper", "Followed day by day with no real money, to see whether it keeps working before anyone trusts it."],
  replay: ["Tested on past prices", "The rule is followed day by day on old prices, using only what was known on each day. A good past is not a promise."],
  avg200: ["200-day average", "The average closing price of the last 200 sessions. Above it, a stock has been rising for most of a year."],
  high120: ["6-month high", "The highest close of the last 120 sessions."],
  strength: ["Strength", "How much better or worse the stock did than the whole market over the last 60 sessions."],
  pe: ["Price / earnings", "The price of the whole company divided by one year of its profit. Lower is cheaper, but sometimes cheap for a reason."],
  yield: ["Dividend yield", "The cash paid to owners over the last 12 months, as a share of today's price."],
  roe: ["Return on equity", "A year's profit as a share of the owners' money in the company. Higher means the business uses money better."],
  debt: ["Debt / equity", "What the company owes against the owners' money. Higher is riskier when times are bad."],
  margin: ["Net margin", "How much of each riyal of sales is left as profit."],
  boll: ["Bollinger bands", "The 20-session average with a band around it. Most closes fall inside the band; outside it is unusual."],
  rebound: ["Rebound Edge", "For a stretched stock: what a buy at the next open made on average in past cases that looked like this one. It describes the past; it is not a forecast."],
  hold: ["Hold Edge", "For a stock already bought: what the rest of the trade made on average in past trades that stood where this one stands."],
  design: ["Practice years and exam years", "A rule is chosen on the practice years (up to 2019). Then the exam years (2020 to 2026) are opened once to check it. A rule that only looks good in practice fails the exam."],
  interest: ["Interest on idle money", "What the waiting cash would add if it earned the short US government rate, which riyal deposits usually follow. The other numbers here let it earn nothing."],
  costs: ["Costs", "Every test takes 0.4% off each trade for the broker and for the gap between buying and selling prices."],
  leaders: ["The Leaders", "The new calm-weather idea of round 106: once a week, hold up to ten of the stocks the stock model ranks highest, and sell them all when the weather turns."],
  shares: ["Share of the account", "How much of your whole account goes into one position."]
};
const term = (k, label) => MEAN[k] ? `<button type="button" class="term" data-term="${k}">${esc(label || MEAN[k][0].toLowerCase())}</button>` : esc(label || k);

/* ---------- state ---------- */
const G = { db: null, dbok: false, D: null, U: null, plan: null, lab: null, log: [], M: { sa: null, us: null }, C: { sa: {}, us: {} }, err: {}, st: {}, fin: null, finErr: null,
  SI: { sa: null, us: null, short: null }, SDOC: {}, choice: { sa: null, us: null, short: null }, busy: {}, view: "today", mkt: store.get("mkt") === "us" ? "us" : "sa",
  sym: { sa: store.get("sym") || "", us: store.get("usym") || "" }, acct: Math.max(0, +(store.get("acct") || 0)) || 0, fav: (() => { try { return JSON.parse(store.get("fav") || "[]"); } catch (e) { return []; } })() };
const X = (mk = G.mkt) => mk === "us" ? G.U : G.D;                          /* the latest document of a market */
const scanRow = (sym, mk = G.mkt) => { const d = X(mk); return d && (d.scan || []).find(r => r.sym === sym) || null; };
const nameOf = (sym, mk = "sa") => { const f = mk === "sa" && G.fin && G.fin.by[sym]; if (f && f.name) return tidy(f.name); const r = scanRow(sym, mk); if (r && r.name) return tidy(r.name); const n = G.SI[mk] && G.SI[mk].names && G.SI[mk].names[sym]; return n ? tidy(n) : sym; };
/* the daily file cuts names at 26 letters: drop a last word that was cut, and words that only say "company" */
const WHOLE = /^(markets|bank|banking|cement|group|energy|foods?|medical|services|holding|trading|factory|insurance|investments?|industries|development|estate|co|company|gas|water|power|telecom|chemicals?|petrochemical|hospitals?|education|tourism|transport|logistics|electricity)$/i;
function tidy(s) {
  s = String(s || ""); let t = s.trim();
  if ((s.length === 26 || s.length >= 40) && !/\s$/.test(s)) { const m = t.match(/^(.*\S)\s+(\S+)$/); if (m && !WHOLE.test(m[2])) t = m[1]; }
  t = t.replace(/^The\s+(?=\S+\s)/, "").replace(/\s+(Joint Stock|Company|Co\.?|Corporation|Corp\.?|Inc\.?|Limited|Ltd\.?|JSC|SJSC|plc|N\.?V\.?)$/i, "").replace(/\s+(of|for|and|&|the)$/i, "").replace(/[,\s]+$/, "").trim();
  return t.replace(/^aljazira/, "Aljazira") || s;
}

/* ---------- reading the database ---------- */
const flatRows = (f, n) => { if (!f || !f.length || Array.isArray(f[0])) return f || []; const o = []; for (let i = 0; i + n <= f.length; i += n) o.push(f.slice(i, i + n)); return o; };
const once = (key, job) => { if (G.busy[key]) return G.busy[key]; const p = job().catch(e => { G.err[key] = why(e); }).finally(() => { delete G.busy[key]; }); return G.busy[key] = p; };
const readDoc = path => G.db.doc(path).get().then(s => s.exists ? s.data() : null);
function loadMarket(mk) { if (!G.db || G.M[mk]) return Promise.resolve(G.M[mk]);
  return once("market" + mk, () => readDoc((mk === "us" ? "uschart" : "chart") + "/market").then(d => { if (d) { const ix = {}; (d.d || []).forEach((v, k) => { ix[v] = k; }); G.M[mk] = { asof: d.asof, d: d.d, wx: d.wx || [], idx: d.idx || [], ms: d.ms || [], ix }; } return G.M[mk]; })); }
function loadChunk(n, mk) { if (!G.db || n == null) return Promise.resolve(null); if (G.C[mk][n]) return Promise.resolve(G.C[mk][n]);
  return once("c" + mk + n, () => readDoc((mk === "us" ? "uschart" : "chart") + "/c" + n).then(d => { if (!d) return null;
    const out = {}; for (const s in d.stocks || {}) { const x = d.stocks[s], L = (x.c || []).length, pair = f => { const o = new Array(L).fill(null); flatRows(f, 2).forEach(e => { o[e[0]] = e[1]; }); return o; };
      out[s] = Object.assign({}, x, { e: pair(x.ev).map(v => v == null ? null : v / 100), hv: pair(x.hv).map(v => v == null ? null : v / 100), e4: pair(x.e4), h4: pair(x.h4), tr: flatRows(x.tr, 8), x: flatRows(x.x, 2), lt: flatRows(x.lt, 5) }); }
    return G.C[mk][n] = out; })); }
const loadStock = (sym, mk) => { const d = X(mk), ix = d && d.chart && d.chart.index, n = ix ? ix[sym] : null; return Promise.all([loadMarket(mk), n == null ? null : loadChunk(n, mk)]).then(r => r[1] && r[1][sym] || null); };
const stockNow = (sym, mk) => { const d = X(mk), ix = d && d.chart && d.chart.index, n = ix ? ix[sym] : null; return n != null && G.C[mk][n] ? G.C[mk][n][sym] || null : null; };
function loadFin() { if (!G.db || G.fin) return Promise.resolve(G.fin);
  return once("fin", () => readDoc("fable/fin").then(d => { if (!d) { G.finErr = "The company figures have not been written yet."; return null; } const f = d.fields || [], n = f.length, by = {}, list = []; flatRows(d.rows, n).forEach(r => { const o = {}; f.forEach((k, i) => { o[k] = r[i]; }); by[o.sym] = o; list.push(o); });
    return G.fin = { asof: d.asof, by, list, divs: d.divs || {}, sum: d.summary || {} }; })); }
const BOOKS = { sa: "fable/s_", us: "us/s_", short: "fable/s_short_" };
/* the weekly lines are stamped with the end of the week: the last point must not carry a date after the last close */
const trimmed = (s, asof) => { const c = s.curve, z = +String(asof || "").replace(/-/g, ""); return c && c.d && c.d.length && z && c.d[c.d.length - 1] > z ? Object.assign({}, s, { curve: { d: c.d.slice(0, -1).concat(z), v: c.v } }) : s; };
const loadIndex = m => !G.db || G.SI[m] ? Promise.resolve(G.SI[m]) : once("si" + m, () => readDoc(BOOKS[m] + "index").then(d => G.SI[m] = d && Object.assign({}, d, { strategies: (d.strategies || []).map(s => trimmed(s, d.asof)) })));
const loadBook = (m, k) => !G.db || G.SDOC[m + k] ? Promise.resolve(G.SDOC[m + k]) : once("s" + m + k, () => readDoc(BOOKS[m] + k).then(d => { if (d) G.SDOC[m + k] = { asof: d.asof, now: d.now || {}, rows: flatRows(d.sig, (d.fields || []).length || 15) }; return G.SDOC[m + k]; }));
const book = (m, k) => G.SDOC[m + k] || null, strat = (m, k) => G.SI[m] && (G.SI[m].strategies || []).find(s => s.key === k) || null;

/* ---------- sessions: the exchange trades Sunday to Thursday. Days it was closed inside the last 380 sessions are known from the market document. ---------- */
const CLOSED = { "2027-02-22": 1 };                                          /* Founding Day; Eid days are set by the exchange later, so a far date is "about" */
function addSessions(from, n) { let d = utc(from), k = 0; while (k < n) { d = new Date(d.getTime() + 864e5); const w = d.getUTCDay(); if (w < 5 && !CLOSED[iso(d)]) k++; } return iso(d); }
const daysBetween = (a, b) => Math.round((utc(b) - utc(a)) / 864e5);
