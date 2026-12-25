/* ---------- the market in blocks: size = the company (squeezed), colour = one thing at a time ---------- */
const PAINT = {                                                               /* [name, value, words, how strong the colour is (-1..1 or 0..1), two colours or one, end words] */
  chg: ["Today", r => r.chg, v => pct(v), v => v / .04, "two", "fell 4%", "rose 4%"],
  ground: ["Ground", r => groundNow(r), (v, r) => pts(v) + (fades(groundPatch(r)) ? "?" : ""), v => v / 4, "two", "poor ground", "good ground"],
  z: ["Stretch", r => r.z, v => num(v, 1), v => v / 2.5, "cool", "fell too far", "ran too far"],
  str: ["Strength", r => { const p = usRow(r.sym); return p && isFinite(p.pl) ? p.pl : null; }, v => String(Math.round(100 * v)), v => v, "one", "weakest", "strongest"],
  dip: ["Last 3 days", r => { const p = usRow(r.sym); return p && isFinite(p.z3) ? p.z3 : null; }, v => num(v, 1), v => v / 2.5, "cool", "fell far", "jumped"],
  ml: ["Stock model", r => r.ml == null ? null : r.ml, v => String(Math.round(100 * v)), v => v, "one", "0", "100"],
  dy: ["Dividend", r => { const f = G.fin && G.fin.by[r.sym]; return f ? f.dy || 0 : null; }, v => v ? pct(v, 1, false) : "none", v => v / .07, "one", "none", "7% a year"],
  gr: ["Profit growth", r => { const f = G.fin && G.fin.by[r.sym]; return f ? (f.ni_q != null ? f.ni_q : f.ni_y) : null; }, v => pct(v, 0), v => v / .6, "two", "shrank 60%", "grew 60%"],
  chk: ["Company checks", r => { const a = G.ACC && G.ACC.stocks && G.ACC.stocks[r.sym], k = a && a.k ? a.k.filter(v => v != null) : []; return k.length > 4 ? k.reduce((t, v) => t + v, 0) / k.length : null; }, v => Math.round(8 * v) + " of 8", v => (v - .2) / .8, "one", "few good", "all good"] };
const paintsNow = () => G.mkt === "us" ? ["chg", "str", "dip", "z"] : Object.keys(PAINT).filter(k => k !== "str" && k !== "dip");
const shade = (t, how) => { const a = Math.min(1, Math.abs(t)), c = how === "one" ? "--pet" : how === "cool" ? (t < 0 ? "--pet" : "--och") : t < 0 ? "--dn" : "--up"; return `color-mix(in oklab, var(${c}) ${Math.round(6 + 62 * (how === "one" ? clamp(t, 0, 1) : a))}%, var(--surf2))`; };
/* squares as square as they can be: the biggest first, row by row */
function squarify(L, x, y, w, h) {
  const out = [], sum = L.reduce((t, i) => t + i.v, 0); if (!sum || w <= 0 || h <= 0) return out; const k = w * h / sum; let Q = L.map(i => ({ i, a: i.v * k })), row = [];
  const worst = (r, s) => { const t = r.reduce((p, q) => p + q.a, 0), a = Math.max(...r.map(q => q.a)), b = Math.min(...r.map(q => q.a)); return Math.max(s * s * a / (t * t), t * t / (s * s * b)); };
  const lay = r => { const t = r.reduce((p, q) => p + q.a, 0); if (w >= h) { const cw = t / h; let yy = y; r.forEach(q => { const hh = q.a / cw; out.push({ i: q.i, x, y: yy, w: cw, h: hh }); yy += hh; }); x += cw; w -= cw; } else { const ch = t / w; let xx = x; r.forEach(q => { const ww = q.a / ch; out.push({ i: q.i, x: xx, y, w: ww, h: ch }); xx += ww; }); y += ch; h -= ch; } };
  while (Q.length) { const s = Math.min(w, h), n = Q[0]; if (!row.length || worst(row.concat(n), s) <= worst(row, s)) { row.push(n); Q = Q.slice(1); } else { lay(row); row = []; } } if (row.length) lay(row); return out;
}
FIG.blocks = (el, W) => {
  const firsts = {}; (X().scan || []).forEach(r => { const f = shortName(r.sym).split(" ")[0]; firsts[f] = (firsts[f] || 0) + 1; });      /* a first word alone is a name only when no other company shares it */
  const us = G.mkt === "us", pk = paintsNow().includes(MP.paint) ? MP.paint : "chg", P = PAINT[pk], H = W < 560 ? 640 : 620, lit = {}; rowsNow().forEach(r => { lit[r.sym] = 1; }); const sel = ST.sel[G.mkt];
  const size = r => us ? Math.sqrt(Math.max(1, r.dv || 1)) : Math.sqrt(Math.max(30, ((G.fin && G.fin.by[r.sym]) || {}).mcap || 30)), S = {}; (X().scan || []).forEach(r => { const s = secOf(r) || "US"; (S[s] = S[s] || []).push({ r, v: size(r) }); });
  const G1 = Object.keys(S).map(s => ({ s, L: S[s].sort((a, b) => b.v - a.v), v: S[s].reduce((t, q) => t + q.v, 0) })).sort((a, b) => b.v - a.v); let o = "";
  const cut = (s, w) => { const n = Math.floor((w - 8) / 7.2), t = s.split(" "); if (n < 3) return ""; let a = t[0]; for (const q of t.slice(1)) if ((a + " " + q).length <= n) a += " " + q; else break; a = a.replace(/ &$/, ""); return a.length <= n ? a : ""; };
  squarify(G1, 0, 0, W, H).forEach(g => { const hd = !us && g.h > 58 && g.w > 50 ? 19 : 0, gx = g.x + 1.5, gy = g.y + 1.5, gw = g.w - 3, gh = g.h - 3; if (hd) o += txt(gx + 2, gy + 14, cut(g.i.s, gw + 10) || cut(g.i.s.split(" ")[0], gw + 10), { c: "ink2" });
    squarify(g.i.L, gx, gy + hd, gw, gh - hd).forEach(b => { const r = b.i.r, v = P[1](r), on = lit[r.sym], w = b.w - 1.5, h = b.h - 1.5, full = shortName(r.sym), one = full.split(" ")[0], fits = q => q.length * 7.4 + 6 <= w, nm = w > 30 && h > 20 ? fits(full) ? full : fits(one) && one.length > 3 && firsts[one] === 1 && !/^(Saudi|Arabian|Jabal|Riyadh|National|United|Middle)$/.test(one) ? one : "" : "", two = nm && h > 38, bigT = w > 110 && h > 80;
      o += `<g data-s="${esc(r.sym)}" opacity="${on ? 1 : .22}"><rect x="${f1(b.x)}" y="${f1(b.y)}" width="${f1(Math.max(1, w))}" height="${f1(Math.max(1, h))}" rx="${Math.min(5, w / 4, h / 4).toFixed(1)}" style="fill:${v == null ? "var(--surf)" : shade(clamp(P[3](v), -1, 1), P[4])}"/>${nm ? `<text x="${f1(b.x + w / 2)}" y="${f1(b.y + h / 2 + (two ? -2 : 4.500))}" text-anchor="middle" style="fill:var(--ink);font-weight:500${bigT ? ";font-size:16px" : ""}">${esc(nm)}</text>` : ""}${two ? `<text x="${f1(b.x + w / 2)}" y="${f1(b.y + h / 2 + (bigT ? 18 : 14))}" text-anchor="middle" style="fill:var(--ink)${bigT ? ";font-size:15px" : ""}">${v == null ? "–" : P[2](v, r)}</text>` : ""}${r.sym === sel ? `<rect x="${f1(b.x + 1)}" y="${f1(b.y + 1)}" width="${f1(Math.max(1, w - 2))}" height="${f1(Math.max(1, h - 2))}" rx="4" fill="none" stroke="var(--ink)" stroke-width="2.500"/>` : ""}</g>`; }); });
  el.innerHTML = svg(W, H, o, "Every stock as a block, coloured by " + P[0].toLowerCase()); const s = $("svg", el); s.style.cursor = "pointer"; s.addEventListener("click", e => { const g = e.target.closest("[data-s]"); if (g) { MP.patch = null; choose(g.dataset.s); } });
  s.addEventListener("pointermove", e => { if (e.pointerType !== "mouse") return; const g = e.target.closest("[data-s]"), r = g && scanRow(g.dataset.s); if (!r) { untip(); return; } const b = g.getBoundingClientRect(), v = P[1](r); tip(`<b>${esc(us ? tidy(r.name) : nameOf(r.sym))}</b><br>${P[0].toLowerCase()} ${v == null ? "n/a" : P[2](v, r)}<br>${px(r.c)}, ${pct(r.chg)} today`, b.left + b.width / 2, b.top); }); s.addEventListener("pointerleave", untip);
};
const paintKey = () => { const P = PAINT[paintsNow().includes(MP.paint) ? MP.paint : "chg"], S = P[4] === "one" ? [0, .25, .5, .75, 1] : [-1, -.5, 0, .5, 1]; return `<div class="ramp"><span>${P[5]}</span>${S.map(t => `<i style="background:${shade(t, P[4])}"></i>`).join("")}<span>${P[6]}</span></div>`; };

/* ---------- taps of the map, the scale and the blocks ---------- */
const MPTAP = {
  mwx: v => { const s = v === "1"; if (G.mkt === "us") { MP.wx = s === usBadThen() ? null : s ? 1 : 0; MP.patch = null; mapAgain(); return; } MP.wx = s === stormThen() ? null : s ? 1 : 0; if (MP.patch) MP.patch = v + MP.patch.slice(1); const open = $("#mideas") && $("#mideas").open; mapAgain(); const b = $("#ideas"); if (b) { b.innerHTML = ideasBox(); $("#mideas").open = open; mountFigs(b); } },
  mdown: () => { const c = $("#picked"); if (c) c.scrollIntoView({ behavior: calm() ? "auto" : "smooth", block: "start" }); },
  mkin: v => { MP.kin = v === "1"; const go_ = () => { mapAgain(); if (MP.kin && $("#picked").getBoundingClientRect().top < 0) { const f = $('[data-fig="map"]'); if (f) f.scrollIntoView({ behavior: calm() ? "auto" : "smooth", block: "center" }); } }; if (MP.kin && !allIn("sa")) mapReady(go_); else go_(); },
  mtoday: () => { mapStop(); mapTo(0); }, mplay: () => mapPlay(), mpick: v => { MP.patch = null; choose(v); },
  mpaint: (v, el) => { MP.paint = v; store.set("paint", v); press(el); redraw("blocks"); const k = $("#pkey"); if (k) k.innerHTML = paintKey(); if (v === "chk") loadAcc().then(() => redraw("blocks")); }
};
Object.assign(MPTAP, { weigh: v => { ST.sel.sa = v; ST.mode = "map"; store.set("stmode", "map"); MP.patch = null; G.mkt = "sa"; store.set("mkt", "sa"); go("stocks"); MP.aim = 1; setTimeout(toScale, 60); } });
const toScale = () => { const c = $("#picked2"); if (c) c.scrollIntoView({ block: "start" }); };      /* the cards above it grow when the prices arrive: aim again then */
INPUT.mt = v => { mapStop(); const k = YBACK - +v; if (allIn(G.mkt)) mapTo(k); else mapReady(() => { const s = $("#mt"); mapTo(s ? YBACK - +s.value : k); }); };
CHANGE.mvs = v => { MP.vs = v; const y = scrollY; cardAgain(); scrollTo(0, y); };
