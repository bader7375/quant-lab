/* ---------- the report card: what the colours and the scale were worth, week by week, in the weeks that are already over ---------- */
const RC = { by: {}, what: "map" };
const thirds = (P, key) => { const v = P.map(p => key(p)), n = P.length, rank = P.map((p, i) => { let lo = 0, eq = 0; for (const q of v) { if (q < v[i]) lo++; else if (q === v[i]) eq++; } return lo + (eq + 1) / 2; }), hi = P.filter((p, i) => rank[i] > 2 * n / 3), lo = P.filter((p, i) => rank[i] <= n / 3); return hi.length < 3 || lo.length < 3 ? null : avg(hi.map(p => p.x)) - avg(lo.map(p => p.x)); };
/* one row for the last session of every week that has its 40 sessions behind it: bought at the next open, sold at the open 40 sessions later */
function cardRows() {
  const mk = G.mkt, D = X(), m = G.M[mk]; if (RC.by[mk] && RC.by[mk].asof === D.asof) return RC.by[mk].L; if (!allIn(mk) || (mk === "sa" && !G.fin)) return null;
  const n = m.d.length, wk = i => Math.floor((daynum(m.d[i]) + 4) / 7), S = (D.scan || []).map(r => ({ r, s: stockNow(r.sym, mk) })).filter(q => q.s), L = [];
  for (let i = Math.max(0, n - 42 - YBACK); i + 41 < n; i++) {
    if (wk(i) === wk(i + 1) || m.ms[i] == null) continue; const st = wxOf(m.ms[i]) >= 2;
    const P = S.map(({ r, s }) => { const a = openAt(s, i + 1), b = openAt(s, i + 41); return { sym: r.sym, z: s.z[i], ml: s.ml && s.ml[i] != null ? s.ml[i] / 100 : null, x: a && b ? 100 * (b / a - 1) : null }; }).filter(p => p.z != null && p.x != null && (mk === "us" || p.ml != null)); if (P.length < 60) continue;
    const g = P.map(p => [steady(patchAt(patchKey(p.z, p.ml, st))), p.x]), good = g.filter(q => q[0] > 0).map(q => q[1]), bad = g.filter(q => q[0] < 0).map(q => q[1]), row = { d: m.d[i], st, n: P.length, map: good.length > 4 && bad.length > 4 ? avg(good) - avg(bad) : null, scale: null, model: null };
    if (mk === "sa") { row.model = thirds(P, p => p.ml); if (i >= 249) { const by = {}; P.forEach(p => { by[p.sym] = p; }); const F = placed(D.scan.filter(r => by[r.sym]), r => by[r.sym].ml, priceFacts(i), daynum(m.d[i])), W = st ? WT.sizeStorm : WT.size; row.scale = thirds(P, p => FK.reduce((t, k) => t + (W[k] == null || F.at[k][p.sym] == null ? 0 : W[k] * (F.at[k][p.sym] - .5) / F.gap[k]), 0)); } }
    L.push(row);
  }
  RC.by[mk] = { asof: D.asof, L }; return L;
}
const cardOf = () => { const L = cardRows(), k = G.mkt === "us" ? "map" : RC.what; return L && L.filter(r => r[k] != null).map(r => ({ d: r.d, st: r.st, v: r[k], m: r.model, now: r.d >= SEAL })); };
FIG.card = (el, W) => {
  const L = cardOf(); if (!L || !L.length) { el.innerHTML = ""; return; } const top = Math.max(4, ...L.map(r => Math.abs(r.v))), H = 190, T = 8, B = 164, z = (T + B) / 2, h = v => v / top * (z - T), X0 = 30, step = Math.min(24, (W - X0 - 4) / L.length), bw = Math.max(3, step - 2), t = top > 12 ? 10 : top > 6 ? 5 : 2;
  let o = [t, 0, -t].map(v => `<path d="M${X0} ${f1(z - h(v))}H${W - 2}" stroke="var(--${v ? "line" : "mut"})"/>` + txt(X0 - 6, z - h(v) + 4.5, v > 0 ? "+" + v : v ? minus(v) : "0", { a: "end" })).join(""), last = 0;
  o += L.map((r, i) => { const x = X0 + i * step, a = Math.max(1.5, Math.abs(h(r.v))); return `<rect x="${f1(x)}" y="${f1(r.v >= 0 ? z - a : z)}" width="${f1(bw)}" height="${f1(a)}" rx="${Math.min(3, bw / 3).toFixed(1)}" fill="var(--${r.now ? "pet" : "mut"})"${r.now ? "" : ' opacity=".62"'}/>`; }).join("");
  L.forEach((r, i) => { const x = X0 + i * step, mo = Math.floor(r.d / 100); if (i && Math.floor(L[i - 1].d / 100) === mo) return; if (x - last < 56 && last) return; if (x > W - 40) return; last = x; o += txt(x, H - 6, MON[mo % 100 - 1] + (mo % 100 === 1 || !i ? " " + String(mo).slice(2, 4) : "")); });
  el.innerHTML = svg(W, H, o, "One bar for each week: how much better the favoured stocks did than the others over the next 8 weeks");
  const s = $("svg", el), show = e => { const b = s.getBoundingClientRect(), i = Math.floor(((e.clientX - b.left) * W / b.width - X0) / step), r = L[i]; if (!r) { untip(); return; } tip(`<b>${dfull(ymd(r.d))}</b><br>${r.st ? "storm" : "not a storm"}<br>${pts(r.v)} points over the next 8 weeks`, b.left + (X0 + (i + .5) * step) * b.width / W, b.top + (z - Math.max(0, h(r.v))) * b.width / W); };
  s.addEventListener("pointerdown", show); s.addEventListener("pointermove", e => { if (e.pointerType === "mouse") show(e); }); s.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") untip(); });
};
function cardBody() {
  const us = G.mkt === "us", L = cardOf(), k = us ? "map" : RC.what, h = `<p class="sub">Each bar is one week: how much better ${k === "map" ? "the stocks on good ground did than the stocks on poor ground" : "the third of stocks the scale likes most did than the third it likes least"}, over the 8 weeks that followed.</p>${us ? "" : `<div style="margin:10px 0">${seg("rcw", [["map", "The colours"], ["scale", "The scale"]], k, "Mark what", true)}</div>`}`;
  if (!L) return h + `<p class="sub">Loading a year of prices…</p>`; if (!L.length) return h + `<p class="sub">Nothing to mark: ${us ? "no US storm of the last year has its 8 weeks behind it yet, and on normal days the US map has no colours." : "no week has its 8 weeks behind it yet."}</p>`;
  const say = q => `<b class="${tone(avg(q.map(r => r.v)))}">${pts(avg(q.map(r => r.v)))} points</b> on average, better in ${q.filter(r => r.v > 0).length} of ${ways(q.length, "week")}${k === "scale" ? `; the stock model alone made ${pts(avg(q.map(r => r.m)))}` : ""}`, old = L.filter(r => !r.now), now = L.filter(r => r.now), need = k === "scale" ? 18 : 26;      /* the files hold a year and a half: the scale can never show more than 18 weeks at once */
  return h + fig("card", "The report card") + legend([["var(--mut)", "helped to choose the recipe", "bx"], ["var(--pet)", "never seen before", "bx"]])
    + `<p class="sub">${old.length ? `Grey weeks: ${say(old)}. They prove nothing: the recipe was made with them.` : ""}${k === "scale" ? ` In 2020–26 the six facts together made ${pts(WT.hind[0])} and the stock model alone ${pts(WT.hind[1])}, but the facts were chosen after seeing those years. Hindsight always looks good, so I sealed it.` : ""}</p><p class="sub">${now.length ? `Blue weeks: ${say(now)}.${now.length < need ? ` Wait for ${need} before you trust it.` : ""}` : `Blue weeks: none yet. The recipe was sealed on ${dfull(ymd(SEAL))}. The first blue bar comes at the end of February 2027, and it needs ${need} of them to say something.`}</p><p class="note">Neighbouring bars share most of their days, so a year holds about 6 separate looks. Only today’s stocks are counted. Before costs.</p>`;
}
const cardBox = () => `<details class="ideas" id="mcard"><summary>Report card: did it work lately?</summary><div id="mcardin"></div></details>`;
function cardShow() { const c = $("#mcardin"), d = $("#mcard"); if (!c || !d || !d.open) return; const put = () => { const q = $("#mcardin"); if (q) { q.innerHTML = cardBody(); mountFigs(q); } }; put(); if (!cardOf()) mapReady(() => { (G.fin ? Promise.resolve() : loadFin()).then(() => { sayAgain(); put(); }); }); }
Object.assign(MPTAP, { rcw: v => { RC.what = v; cardShow(); } });
document.addEventListener("toggle", e => { if (e.target.id === "mcard") cardShow(); }, true);
