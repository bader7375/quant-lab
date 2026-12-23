/* ---------- tabs ---------- */
const TABS = [["today", "Today", '<circle cx="16.5" cy="7.5" r="3.2"/><path d="M2 19c4.4 0 5.6-8.5 9.6-8.5 3.4 0 5.4 5.2 10.4 8.5z"/>'], ["stocks", "Stocks", '<circle cx="6" cy="7" r="2"/><circle cx="13" cy="11" r="2"/><circle cx="18" cy="5.5" r="2"/><circle cx="8" cy="17" r="2"/><circle cx="18" cy="17" r="2"/>'],
  ["chart", "Chart", '<path d="M6 4v3M6 15v4M12 6v3M12 17v3M18 3v3M18 12v5"/><rect x="4" y="7" width="4" height="8" rx="1"/><rect x="10" y="9" width="4" height="8" rx="1"/><rect x="16" y="6" width="4" height="6" rx="1"/>'],
  ["strategies", "Strategies", '<path d="M3 17l5-5 4 3 8-9"/><path d="M15 6h5v5"/>'], ["proof", "Proof", '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 11.5l2.2 2.2 4.3-4.2"/>']];
$("#tabs").innerHTML = TABS.map(t => `<a href="#${t[0]}" data-v="${t[0]}"><svg viewBox="0 0 24 24" aria-hidden="true">${t[2]}</svg>${t[1]}</a>`).join("");
const CROSS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';

/* ---------- the sheet ---------- */
const sheet = $("#sheet");
function openSheet(title, html) {
  $("#sheetin").innerHTML = `<div class="shead"><h3>${title}</h3><button type="button" class="x" data-close aria-label="Close">${CROSS}</button></div>${html}`;
  if (!sheet.open) sheet.showModal();
  $("#sheetin").scrollTop = 0;
}
const closeSheet = () => { if (sheet.open) sheet.close(); };
sheet.addEventListener("click", e => { if (e.target === sheet || e.target.closest("[data-close]")) closeSheet(); });
document.addEventListener("click", e => {
  const t = e.target.closest("[data-term]"); if (!t) return;
  e.preventDefault(); e.stopPropagation(); const m = MEAN[t.dataset.term];
  openSheet(esc(m[0]), `<p style="font-size:17px;line-height:1.55">${esc(m[1])}</p>`);
}, true);

/* ---------- the tooltip ---------- */
const tipEl = $("#tip"); let tipOwner = null;
function tip(html, x, y, owner) {
  tipOwner = owner || null; tipEl.innerHTML = html; tipEl.hidden = false;
  const w = tipEl.offsetWidth, h = tipEl.offsetHeight, W = document.documentElement.clientWidth;
  tipEl.style.left = clamp(x - w / 2, 8, W - w - 8) + "px"; tipEl.style.top = (y - h - 16 > 8 ? y - h - 16 : y + 22) + "px";
}
const untip = () => { tipEl.hidden = true; if (tipOwner && tipOwner.clear) tipOwner.clear(); tipOwner = null; };
document.addEventListener("pointerdown", e => { if (!e.target.closest("[data-live]")) untip(); });
addEventListener("scroll", () => { if (!tipEl.hidden) untip(); }, { passive: true });

/* ---------- figures: each one draws itself at its own width, again when the width changes ---------- */
const FIG = {};
const sizes = new ResizeObserver(es => es.forEach(e => { const el = e.target, w = Math.round(e.contentRect.width); if (w > 40 && w !== el._w) { el._w = w; drawFig(el); } }));
const fig = (name, label, cls = "") => `<figure class="fig ${cls}" data-fig="${name}" aria-label="${esc(label)}"></figure>`;
function drawFig(el) {
  const f = FIG[el.dataset.fig]; if (!f) return;
  try { f(el, el._w || el.clientWidth); } catch (e) { el.innerHTML = '<p class="note">This picture could not be drawn.</p>'; console.error("figure " + el.dataset.fig, e); }
}
const mountFigs = root => $$("[data-fig]", root).forEach(el => { if (el._on) return; el._on = 1; el._w = Math.round(el.clientWidth); if (el._w > 40) drawFig(el); sizes.observe(el); });
const redraw = (...names) => names.forEach(n => $$(`[data-fig="${n}"]`).forEach(drawFig));
const svg = (w, h, inner, label) => `<svg viewBox="0 0 ${w} ${h}" height="${h}" role="img" aria-label="${esc(label)}" data-live>${inner}</svg>`;
const f1 = v => v.toFixed(1);
const path = pts => { let d = "", pen = false; for (const p of pts) { if (p == null || !ok(p[1])) { pen = false; continue; } d += (pen ? "L" : "M") + f1(p[0]) + " " + f1(p[1]); pen = true; } return d; };
const band = (xs, lo, hi) => path(xs.map((x, i) => [x, hi[i]])) + path(xs.map((x, i) => [x, lo[i]]).reverse()).replace("M", "L") + "Z";
const txt = (x, y, s, o = {}) => `<text x="${f1(x)}" y="${f1(y)}"${o.a ? ` text-anchor="${o.a}"` : ""}${o.c ? ` class="${o.c}"` : ""}${o.f ? ` style="fill:${o.f}"` : ""}>${esc(s)}</text>`;
const steps = (lo, hi, n) => { const r = (hi - lo) / n, p = Math.pow(10, Math.floor(Math.log10(r))), f = r / p, s = (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * p, o = []; for (let v = Math.ceil(lo / s - 1e-9) * s; v <= hi + s * 1e-6; v += s) o.push(+v.toFixed(10)); return o; };

/* a crosshair that follows the finger or the mouse: at(k) gives the tooltip's words and the dots for the k-th point */
function cross(el, n, xOf, top, bot, at) {
  const s = $("svg", el); if (!s) return;
  const NS = "http://www.w3.org/2000/svg", ln = document.createElementNS(NS, "line"), dots = document.createElementNS(NS, "g");
  ln.setAttribute("y1", top); ln.setAttribute("y2", bot); ln.setAttribute("stroke", "var(--mut)"); ln.setAttribute("stroke-width", "1"); ln.style.display = "none"; s.append(ln, dots);
  const own = { clear() { ln.style.display = "none"; dots.innerHTML = ""; } };
  const go = e => {
    const r = s.getBoundingClientRect(), vb = s.viewBox.baseVal, x = (e.clientX - r.left) * (vb.width / r.width);
    let k = 0, b = 1e9; for (let i = 0; i < n; i++) { const d = Math.abs(xOf(i) - x); if (d < b) { b = d; k = i; } }
    const o = at(k); if (!o) return; const x_ = xOf(k);
    ln.setAttribute("x1", x_); ln.setAttribute("x2", x_); ln.style.display = "";
    dots.innerHTML = (o.dots || []).filter(d => ok(d[0])).map(d => `<circle cx="${f1(x_)}" cy="${f1(d[0])}" r="4.5" fill="${d[1]}" stroke="var(--bg)" stroke-width="2"/>`).join("");
    tip(o.html, r.left + x_ * r.width / vb.width, r.top + (o.y != null ? o.y : top) * r.height / vb.height, own);
  };
  let down = null;
  s.addEventListener("pointermove", e => { if (e.pointerType === "mouse" || down != null) go(e); });
  s.addEventListener("pointerdown", e => { down = e.pointerId; go(e); });
  s.addEventListener("pointerup", () => { down = null; });
  s.addEventListener("pointercancel", () => { down = null; untip(); });
  s.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") untip(); });
}
const seg = (name, items, cur, label, fit) => `<div class="seg${fit ? " fit" : ""}" role="group" aria-label="${esc(label)}">${items.map(i => `<button type="button" data-${name}="${esc(i[0])}" aria-pressed="${i[0] === cur}">${esc(i[1])}</button>`).join("")}</div>`;
const legend = items => `<div class="key">${items.map(i => `<span><i class="${i[2] || ""}" style="--c:${i[0]}"></i>${i[1]}</span>`).join("")}</div>`;
const stat = (v, l, s) => `<div class="stat"><b>${v}</b><span>${l}</span>${s ? `<small>${s}</small>` : ""}</div>`;
