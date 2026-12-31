/* ---------- what buyers paid: the average price paid (VWAP) with its band, who holds at what price, how much money changed hands, and the footprints of the big players.
   Prices come from the chart's own documents, the shares traded from lab/vol (fable/footprints.py). Same formulas as research/r151/lines151.py; test_vwap.py compares them. For reading a share, not for trading: no rule of round 151 beat the average share reliably ---------- */
const VW = Object.assign({ from: "q", how: "s", at: 0 }, (() => { try { return JSON.parse(store.get("vwap") || "{}"); } catch (e) { return {}; } })(), { hint: 0 });
const vwKeep = () => store.set("vwap", JSON.stringify({ from: VW.from, how: VW.how, at: VW.at }));
const VWF = { m: "1 month", q: "3 months", y: "1 year", c: "January", l: "The low", b: "Busiest day", d: "My day" }, VWN = { m: 20, q: 60, y: 250 }, VWL = ["vw", "vh", "vo", "vz"];
const vwOn = () => CT.mk === "sa" && VWL.some(k => CT.on.has(k));
Object.assign(MEAN, {
  vwap: ["Average price paid (VWAP)", "Add up all the money paid for the share since a starting day and divide it by the number of shares. A price at which many shares changed hands counts more than a price at which few did. So it is what the average buyer paid."],
  sdev: ["Standard deviation", "The usual distance of the prices paid from their average. The dark band is one of these distances wide on each side, the light band two. It grows when buyers paid very different prices."],
  atr: ["ATR", "The usual daily range: from the lowest to the highest price of a day, averaged over 14 sessions. The dark band is one such range wide on each side, the light band two."],
  foot: ["Footprints", "Three signs that big money leaves behind, found and tested in round 151. Each gives the share a place among all busy Saudi shares of that evening. The mark is their average. 100 is the best place, 50 the middle."]
});

/* the shares traded: two letters a session */
const loadVol = () => !G.db || G.vol ? Promise.resolve(G.vol) : once("vol", () => readDoc("lab/vol").then(d => { if (!d) throw new Error("not written yet"); const ix = {}; d.d.forEach((v, k) => { ix[v] = k; }); return G.vol = Object.assign({}, d, { ix }); }));
function vwBase(S) {
  const v = G.vol, r = v && v.stocks[CT.sym]; if (!r || !G.M.sa) return null; if (S._vb && S._vb.doc === v) return S._vb;
  const d = G.M.sa.d, n = S.c.length, none = () => new Array(n).fill(null), q = new Array(n).fill(0), P = none(), mon = none(), A = none(), w = new Array(n).fill(0), at = k => { const c = r.v.charCodeAt(k); return c < 92 ? c - 35 : c - 36; }; let last = -1, pc = null, lo = Infinity, hi = -Infinity; const tr = [];
  for (let i = 0; i < n; i++) {
    const c = S.c[i], k = v.ix[d[i]]; if (k != null) last = i; if (c == null) { tr.push(null); continue; } const h = S.h[i] == null ? c : S.h[i], l = S.l[i] == null ? c : S.l[i]; P[i] = (h + l + c) / 3; lo = Math.min(lo, l); hi = Math.max(hi, h);
    if (k != null) { const s = Math.expm1((90 * at(2 * k) + at(2 * k + 1)) / 8099 * 25); if (s > 0) { mon[i] = s * c; q[i] = mon[i] / P[i]; } }
    tr.push(pc == null ? h - l : Math.max(h, pc) - Math.min(l, pc)); pc = c;
  }
  for (let i = 0; i < n; i++) { let s = 0, m = 0; for (let j = Math.max(0, i - 13); j <= i; j++) if (tr[j] != null) { s += tr[j]; m++; } if (m >= 7) A[i] = s / m; }
  /* every day the buyers replace the same part of all holders: the day's shares against a usual year of trading */
  for (let i = 0; i <= last; i++) { if (!q[i]) continue; let s = 0, m = 0; const b = Math.min(last, Math.max(i, 249)); for (let j = Math.max(0, b - 249); j <= b; j++) if (q[j]) { s += q[j]; m++; } w[i] = Math.min(q[i] / (s / m * 250), .5); }
  let big = null; for (let i = Math.max(0, last - 249); i <= last; i++) if (mon[i] != null && (big == null || mon[i] >= mon[big])) big = i;
  return S._vb = { doc: v, q, P, mon, A, w, last, lo, hi, big };
}
/* the line: over the last 20, 60 or 250 sessions, since 1 January, or since one fixed day */
function vwLine(S, B, from, at) {
  const d = G.M.sa.d, n = S.c.length, z = B.last, none = () => new Array(n).fill(null), m = none(), s = none(), p = none(), c0 = [0], c1 = [0], c2 = [0], cn = [0], cp = [0]; let a = null, least = 1;
  for (let i = 0; i < n; i++) { const q = B.q[i], P = B.P[i] || 0; c0.push(c0[i] + q); c1.push(c1[i] + q * P); c2.push(c2[i] + q * P * P); cn.push(cn[i] + (q > 0 ? 1 : 0)); cp.push(cp[i] + (q > 0 ? P : 0)); }
  if (from === "l") { for (let i = Math.max(0, z - 249); i <= z; i++) if (S.l[i] != null && (a == null || S.l[i] <= S.l[a])) a = i; least = 5; } else if (from === "b") { a = B.big; least = 3; } else if (from === "d") a = G.M.sa.ix[at]; else if (from === "c") least = 10; else least = Math.floor(.8 * VWN[from]);
  const first = k => VWN[from] ? k - VWN[from] + 1 : from === "c" ? jan : a; let jan = null;
  for (let k = 0; k <= z; k++) {
    if (k && Math.floor(d[k] / 1e4) !== Math.floor(d[k - 1] / 1e4)) jan = k; const f = first(k); if (f == null || f < 0 || k < f) continue; const w = c0[k + 1] - c0[f], c = cn[k + 1] - cn[f]; if (!(w > 0) || c < least) continue;
    m[k] = (c1[k + 1] - c1[f]) / w; s[k] = Math.max(Math.sqrt(Math.max(0, (c2[k + 1] - c2[f]) / w - m[k] * m[k])), .5 * (B.A[k] || 0)); p[k] = (cp[k + 1] - cp[f]) / c;
  }
  return { a: VWN[from] ? null : from === "c" ? jan : a, m, s, p, least };
}
function vwNow() {
  const S = CT.S; if (!S || !vwOn()) return null; const B = vwBase(S); if (!B) return null; const key = VW.from + VW.how + (VW.from === "d" ? VW.at : ""); if (S._vw && S._vw.key === key && S._vw.B === B) return S._vw;
  const L = vwLine(S, B, VW.from, VW.at), w = VW.how === "a" ? B.A : L.s, off = t => L.m.map((v, k) => v == null || w[k] == null ? null : v + t * w[k]);
  return S._vw = Object.assign(L, { key, B, w, u1: off(1), l1: off(-1), u2: off(2), l2: off(-2), z: S.c.map((c, k) => c == null || L.m[k] == null || !(w[k] > 0) ? null : (c - L.m[k]) / w[k]) });
}
/* who holds on day T: the buyers of every day before it, less those who were replaced since */
function vwHold(S, B, T) {
  if (B.h && B.h.T === T) return B.h; const N = 72, step = (B.hi - B.lo) / N || 1, bins = new Array(N).fill(0); let left = 1, sum = 0, cost = 0, below = 0, c = null; for (let i = T; i >= 0 && c == null; i--) c = S.c[i];
  for (let i = Math.min(T, B.last); i >= 0; i--) {
    const w = B.w[i]; if (!w) continue; const h = w * left, l = S.l[i] == null ? B.P[i] : S.l[i], u = Math.max(S.h[i] == null ? B.P[i] : S.h[i], l + step * .01), a = clamp(Math.floor((l - B.lo) / step), 0, N - 1), b = clamp(Math.floor((u - B.lo) / step), 0, N - 1); left *= 1 - w;
    for (let j = a; j <= b; j++) bins[j] += h * Math.max(0, Math.min(u, B.lo + (j + 1) * step) - Math.max(l, B.lo + j * step)) / (u - l); below += h * clamp((c - l) / (u - l), 0, 1); sum += h; cost += h * B.P[i];
  }
  return B.h = { T, bins, step, lo: B.lo, c, older: left, win: sum ? below / sum : null, avg: sum ? cost / sum : null, max: Math.max(...bins) };
}

/* ---- on the canvas ---- */
function vwDraw({ g, C, x, y, a, b, N, PW, PB, line, tags, lastOf, font }) {
  const S = CT.S, V = vwNow(); if (!V) return;
  if (CT.on.has("vh")) { const H = vwHold(S, V.B, CT.hover != null ? clamp(CT.hover, 0, N - 1) : N - 1), full = Math.min(170, PW * .34);
    if (H.max > 0) H.bins.forEach((v, i) => { const p = H.lo + i * H.step, y0 = y(p + H.step), y1 = y(p), w = full * v / H.max; if (w < .6 || y1 < 0 || y0 > PB) return; g.fillStyle = p + H.step / 2 <= H.c ? C.up : C.dn; g.globalAlpha = .34; g.fillRect(PW - w, y0 + .4, w, Math.max(1, y1 - y0 - .8)); g.globalAlpha = 1; }); }
  if (!CT.on.has("vw")) return;
  const ribbon = (u, l, al) => { g.fillStyle = C.plum; g.globalAlpha = al; let run = []; const end = () => { if (run.length > 1) { g.beginPath(); run.forEach((k, i) => i ? g.lineTo(x(k), y(u[k])) : g.moveTo(x(k), y(u[k]))); run.reverse().forEach(k => g.lineTo(x(k), y(l[k]))); g.closePath(); g.fill(); } run = []; }; for (let k = Math.max(0, a - 1); k <= Math.min(N - 1, b + 1); k++) ok(u[k]) ? run.push(k) : end(); end(); g.globalAlpha = 1; };
  if (VW.how !== "n") { ribbon(V.u2, V.l2, .1); ribbon(V.u1, V.l1, .13); line(V.u2, C.plum, 1); line(V.l2, C.plum, 1); }
  line(V.p, C.mut, 1.5, [4, 4]); line(V.m, C.plum, 2.6); tags.push({ v: lastOf(V.m), c: C.plum });
  if (V.a != null && x(V.a) > 2 && x(V.a) < PW) { const X_ = x(V.a), t = dshort(ymd(G.M.sa.d[V.a])); g.strokeStyle = C.plum; g.lineWidth = 1.4; g.setLineDash([2, 4]); g.beginPath(); g.moveTo(X_, 22); g.lineTo(X_, PB); g.stroke(); g.setLineDash([]); font(600); const w = g.measureText(t).width, X0 = clamp(X_ - w / 2, 4, PW - w - 4); g.fillStyle = C.bg; g.globalAlpha = .85; g.fillRect(X0 - 3, 2, w + 6, 19); g.globalAlpha = 1; g.fillStyle = C.ink; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(t, X0, 12); font(); }
}
const riyals = v => v >= 1e9 ? (v / 1e9).toFixed(1) + " bn" : v >= 1e7 ? Math.round(v / 1e6) + " m" : v >= 1e5 ? (v / 1e6).toFixed(1) + " m" : Math.round(v / 1e3) + " k";

/* ---- under the chart: where the line starts, how the band is measured, and what it all says ---- */
const vwSince = V => { const s = V.a != null ? dshort(ymd(G.M.sa.d[V.a])) : ""; return { m: "of the last month", q: "of the last three months", y: "of the last year", c: "since 1 January", l: `since the low of ${s}`, b: `since the busiest day, ${s}`, d: `since ${s}` }[VW.from]; };
function vwSay() {
  const S = CT.S, V = vwNow(), n = S.c.length - 1; if (!V) return `<p class="sub">No trading volumes for this share yet.</p>`; let c = null; for (let i = n; i >= 0 && c == null; i--) c = S.c[i];
  let k = V.B.last; while (k >= 0 && V.m[k] == null && k > V.B.last - 5) k--; const m = V.m[k], w = V.w[k], H = vwHold(S, V.B, n), old = Math.round(100 * H.older), win = Math.round(100 * H.win);
  const far = ok(m) && w > 0 ? Math.abs(c - m) / w : null, up = c >= m, say = m == null ? `<b>Too few days yet.</b> This line needs ${V.least} sessions.` : `<b>The average buyer ${vwSince(V)} paid ${px(m)}.</b> At ${px(c)} that buyer is <b class="${up ? "up" : "dn"}">${pct(Math.abs(c / m - 1), 1, false)} ${up ? "in profit" : "under water"}</b>. ${VW.how === "n" || far == null ? "" : far > 2 ? `The price stands ${up ? "above" : "below"} the light band: unusually far.` : far > 1 ? "The price stands in the light band: a bit far." : "The price stands in the dark band: nothing unusual."}`;
  return `<p class="vwsay">${say}</p>${CT.on.has("vh") && H.win != null ? `<p class="sub">About <b>${win} of 100</b> holders are in profit at this price. That is an estimate from the volumes: nobody publishes who holds. ${old} of 100 bought before this chart begins. Slide over the chart and the bars show an earlier day.</p>` : ""}${V.B.last < n ? `<p class="note">Volumes are known up to ${dfull(ymd(G.M.sa.d[V.B.last]))}.</p>` : ""}`;
}
function vwPanel() {
  if (!vwOn()) return ""; if (!CT.S || !G.M.sa) return ""; if (!G.vol) return `<p class="note" style="margin-top:14px">${G.err.vol ? "The volumes could not be opened (" + esc(G.err.vol) + "). Reload the page to try again." : "Opening the volumes…"}</p>`;
  const lab = k => k === "d" && VW.at && G.M.sa.ix[VW.at] != null ? "My day: " + dshort(ymd(VW.at)) : VWF[k], chips = CT.on.has("vw") || CT.on.has("vz");
  return `<div class="vwp"><div>${chips ? `<p class="vwl" id="vwl1">Start the ${term("vwap", "average price")} at</p><div class="vwch" role="group" aria-labelledby="vwl1">${Object.keys(VWF).map(k => `<button type="button" data-vwfrom="${k}" aria-pressed="${VW.from === k}">${lab(k)}</button>`).join("")}</div>${VW.hint ? '<p class="note" style="margin-top:8px"><b>Tap a day on the chart first.</b> Then press “Start the line here” above the chart.</p>' : ""}
<div class="row wrapx vwbd"><span class="vwl">Band</span>${seg("vwhow", [["s", "Standard deviation"], ["a", "ATR"], ["n", "None"]], VW.how, "How the band is measured")}</div>` : ""}<div id="vwsay">${vwSay()}</div>
<details><summary>Can I trade with it?</summary><p class="note" style="margin-top:0">Not alone. I tested 576 rules around such lines (touching, crossing, bouncing, breaking out; ${term("sdev", "standard deviation")} and ${term("atr", "ATR")} bands). Coming back into the band from below lost against the average share in every year since 2017. Breaking out above it was better in 8 of those 10 years, but that is the same trend the Leaders already follow on paper. And weighing by volume was no better than the plain average (the dashed line).</p><button type="button" class="link" data-goto="proof-walk">See the test ›</button></details></div>
<div id="footc">${footCard()}</div></div>`;
}
/* the footprints of round 151, beside the picture they belong to */
FIG.ftweeks = (el, W) => {
  const v = G.vol, r = v && v.stocks[CT.sym]; if (!r || !r.w) { el.innerHTML = ""; return; } const n = v.week.length, w = W / n, C = ["", "var(--dn)", "color-mix(in srgb,var(--dn) 45%,var(--surf2))", "var(--surf2)", "color-mix(in srgb,var(--up) 45%,var(--surf2))", "var(--up)"]; let g = "";
  v.week.forEach((d, i) => { const k = +r.w[i] || 0; g += `<rect x="${f1(i * w + .5)}" y="0" width="${f1(Math.max(1, w - 1))}" height="26" rx="2" fill="${k ? C[k] : "none"}"${k ? "" : ' stroke="var(--line)"'}/>`; });
  g += txt(0, 44, dshort(ymd(v.week[0])) + " " + String(v.week[0]).slice(0, 4)) + txt(W, 44, dshort(ymd(v.week[n - 1])), { a: "end" });
  el.innerHTML = svg(W, 48, g, "The mark of this share at the end of each of the last 52 weeks, from the lowest to the highest fifth"); const say = ["no mark: too little traded", "in the lowest fifth", "in the second lowest fifth", "in the middle fifth", "in the second highest fifth", "in the highest fifth"];
  cross(el, n, i => (i + .5) * w, 0, 26, i => ({ html: `<b>${dfull(ymd(v.week[i]))}</b><br>${say[+r.w[i] || 0]}`, y: 0 }));
};
const track = (v, lab) => `<span class="ftk" role="img" aria-label="${esc(lab)}: place ${v} of 100"><i style="left:${clamp(v, 2, 98)}%" class="${v >= 60 ? "hi" : v <= 40 ? "lo" : ""}"></i></span>`;
function footCard() {
  const v = G.vol, r = v && v.stocks[CT.sym]; if (!r) return ""; const f = r.f || [], habits = `<button type="button" class="link" data-habits="${esc(CT.sym)}">The habits of this share ›</button>`;
  if (f[0] == null) return `<h3>Footprints of the big players</h3><p class="sub">No mark: too little of this share is traded each day.</p>${habits}`;
  const word = f[0] >= 80 ? "among the best fifth" : f[0] >= 60 ? "better than most" : f[0] > 40 ? "in the middle" : f[0] > 20 ? "worse than most" : "among the worst fifth", row = (n, p, t) => `<li><span class="fth"><b>${n}</b><span class="tn">${p == null ? "n/a" : p}</span></span>${p == null ? "" : track(p, n)}<small>${t}</small></li>`;
  return `<h3>${term("foot", "Footprints")} of the big players</h3><p class="ftbig"><b class="tn">${f[0]}</b><span>of 100, ${word}<br><small class="mut">evening of ${dfull(ymd(v.last))}</small></span></p>
<ul class="fts">${row("Where the month's shares changed hands", f[1], f[4] == null ? "" : f[4] <= -.05 ? `At its lower prices, ${num(-f[4], 1)}% under the plain average. Good.` : f[4] >= .05 ? `At its higher prices, ${num(f[4], 1)}% over the plain average. Those buyers are easily trapped.` : "Evenly, at high and low prices.")}
${row(`Since its busiest day${f[7] ? ", " + dshort(ymd(f[7])) : ""}`, f[2], f[5] == null ? "" : f[5] >= 0 ? `The price stands ${num(f[5], 1)} bands above what its buyers paid. They are winning.` : `The price stands ${num(-f[5], 1)} bands under what its buyers paid. They are losing.`)}
${row("False breaks", f[3], f[6] ? `${ways(f[6], "time")} in 60 sessions it fell under its month's low and was back the same day. Many are a bad sign, not a gift.` : "None in 60 sessions. Good.")}</ul>
<h4>The mark, week by week</h4>${fig("ftweeks", "The mark week by week")}${legend([["var(--dn)", "lowest fifth", "bx"], ["var(--surf2)", "middle", "bx"], ["var(--up)", "highest fifth", "bx"]])}
<p class="note"><b>How much it says: a little.</b> In 2020–26 the best fifth did 0.5 points better than the average share in the next 20 sessions, the worst fifth 0.5 points worse. One trade costs 0.4. So it is background for your eyes, never a reason to buy.</p>${habits}`;
}
/* put it on the page: after a new share, a new choice of lines, or when the volumes arrive */
function vwSync(from) {
  const el = $("#ctvw"); if (!el) return; el.innerHTML = vwPanel(); mountFigs(el); if (from) { const b = $(from, el); if (b) b.focus({ preventScroll: true }); }
  if (vwOn() && !G.vol && !G.err.vol) loadVol().then(() => { if (G.view === "chart" && vwOn()) { vwSync(); const r = $("#ro"); if (r) r._k = null; $("#ctkey").innerHTML = chartKey(); chartRepaint(); } });
}
/* after another start or another band: the words, the legend, the read-out and the picture */
const vwAgain = from => { vwKeep(); vwSync(from); $("#ctkey").innerHTML = chartKey(); $("#ro")._k = null; chartRepaint(); };
const VWTAP = {
  vwfrom: v => { VW.hint = 0; if (v === "d") { if (CT.hover != null) VW.at = G.M.sa.d[clamp(CT.hover, 0, G.M.sa.d.length - 1)]; if (!VW.at || G.M.sa.ix[VW.at] == null) { VW.hint = 1; vwSync('[data-vwfrom="d"]'); return; } } VW.from = v; vwAgain(`[data-vwfrom="${v}"]`); },
  vwhow: v => { VW.how = v; vwAgain(`[data-vwhow="${v}"]`); },
  vwat: v => { VW.at = +v; VW.from = "d"; VW.hint = 0; vwAgain(); },
  habits: v => { HB.sym = v; HB.on = 1; hbKeep(); SD.on = 0; sdKeep(); G.mkt = "sa"; store.set("mkt", "sa"); go("stocks-habits"); }
};
