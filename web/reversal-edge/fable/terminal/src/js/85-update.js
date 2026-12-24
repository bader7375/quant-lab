/* ---------- the daily update: since 24 December 2026 it writes nothing in the chat, so the page itself says when it ran, what it brought and what went wrong.
   The two runs leave one small document each (fable/updatelog.py); a run that did not come is noticed here, from the clock ---------- */
const UPD = { refresh: { doc: "lab/st_refresh", at: [16, 55], days: [0, 1, 2, 3, 4, 5, 6], slack: 120 }, rebound: { doc: "lab/st_rebound", at: [7, 20], days: [2, 3, 4, 5, 6], slack: 60 } };      /* Riyadh time; slack: minutes a run may need */
const riy = t => new Date(t + 108e5);                                        /* read with the UTC getters, it is the clock in Riyadh */
const clock = t => riy(t).toISOString().slice(11, 16);
const whenRiy = t => { const d = iso(riy(t)), b = daysBetween(d, iso(riy(Date.now()))); return (b === 0 ? "today" : b === 1 ? "yesterday" : day(d)) + " " + clock(t); };
function missed(k, now = Date.now()) {                                       /* the newest planned run that should have ended by now, if nothing was written since: its time, else null */
  const U = UPD[k], s = G.st[k]; if (!s) return null;
  for (let b = 0; b < 8; b++) { const d = riy(now - b * 864e5), t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate(), U.at[0], U.at[1]) - 108e5; if (U.days.includes(d.getUTCDay()) && t + U.slack * 6e4 <= now) return Date.parse(s.at) < t - 6e5 ? t : null; }
  return null;
}
const updLate = k => { const t = missed(k); return t ? `The update of ${day(iso(riy(t)))}, ${clock(t)} did not come.` : ""; };
function updFlag() {                                                         /* above your positions, only when something needs your eye */
  const s = G.st.refresh; if (!s) return ""; const L = s.live, o = a => a.length ? a.map(q => esc(nameOf(q))).join(", ") : "nothing", late = updLate("refresh"), P = (s.problems || []).map(esc);
  const h = (late ? [`${late} Everything here is as of ${day(G.D.asof)}. Your 16:41 list is the record.`] : []).concat(L && !L.same && L.asof === G.D.asof ? [`<b>Your live list says something else than this page for ${day(G.D.day)}:</b> buy ${o(L.buys)}; sell ${o(L.sells)}. Your live list counts.`] : [], P);
  return h.length ? `<div class="wrap"><ul class="upd">${h.map(q => `<li>${q}</li>`).join("")}</ul></div>` : "";
}
function updNotes() {                                                        /* smaller things about the data */
  const D = G.D, n = [...((G.st.refresh || {}).notes || []), ...((G.st.rebound || {}).notes || [])].map(esc).concat(D.stale ? [`The newest Saudi close in the data is ${day(D.asof)}. Yahoo has not published a later one yet, or the market was closed.`] : [], (D.record_warn || []).map(w => `<b>${esc(w.sym)} ${esc(tidy(w.name))}</b>: the old test book of ${w.rule === "live" ? "the Bader rule" : "the ladder"} still counts it (signal ${dshort(w.signal)}, sale ${dshort(w.sell)}), although a later refit of the models no longer shows that signal. It is not one of your positions.`));
  return n.length ? `<details style="margin-top:14px"><summary>${ways(n.length, "note")} about the data</summary>${n.map(q => `<p class="note" style="margin-top:8px">${q}</p>`).join("")}</details>` : "";
}
function updBox() {
  const a = G.st.refresh, b = G.st.rebound; if (!a && !b) return updNotes() ? `<div class="wrap"><h2>About the data</h2>${updNotes()}</div>` : "";
  const row = (t, s, v, w) => `<li class="item"><span><span class="t">${t}</span><br><span class="s">${s}</span></span><span class="v">${v}<br><span class="s">${w}</span></span></li>`, P = [...((a || {}).problems || []), ...((b || {}).problems || [])], late = [a && updLate("refresh"), b && updLate("rebound")].filter(Boolean);
  const ran = "Last run: " + [a && `prices ${whenRiy(Date.parse(a.at))}`, b && `Rebound list ${whenRiy(Date.parse(b.at))}`].filter(Boolean).join(", "), bad = late.concat(P.map(esc));
  return `<div class="wrap cols two"><div><h2>The daily update</h2><p class="sub">It runs by itself and writes only here, never in the chat. If a run fails or does not come, this page says so.</p><p class="note">${ran}. ${bad.length ? "" : "Everything arrived."}</p>${bad.length ? `<ul class="dots">${bad.map(q => `<li>${q}</li>`).join("")}</ul>` : ""}${updNotes()}</div>
<div><ul class="list">${a ? row("Saudi prices and your plan", "Every day at 16:55", day(a.saudi), "close") + row("New York prices", "In the same run", day(a.us), "close") : ""}${G.plan ? row("Your real positions", "Copied from your live list", day(G.plan.through), "close") : ""}${b ? row("Rebound 100 paper list", "Tuesday to Saturday at 07:20", day(b.next), "open") : ""}</ul></div></div>`;
}
function updDraw() {                                                         /* the two places on the Today screen and the line at the top, without drawing the whole screen again */
  if (!G.D) return; const f = $("#updflag"), b = $("#updbox"), k = G.view === "rebound" ? "rebound" : "refresh", d = $("#dayline"); if (f) f.innerHTML = updFlag(); if (b) { b.innerHTML = updBox(); b.hidden = !b.innerHTML; }
  if (d.dataset.t) d.innerHTML = esc(d.dataset.t) + (missed(k) ? ` <b>· late</b>` : "");
}
const setLab = d => { G.lab = d && d.strat ? Object.assign({}, d, { strat: trimmed(d.strat, d.asof) }) : d; };
function updListen() {
  for (const k of Object.keys(UPD)) G.db.doc(UPD[k].doc).onSnapshot(s => {
    const first = G.st[k] === undefined; G.st[k] = s.exists ? s.data() : null; updDraw(); if (first || !G.D) return;      /* a run has just ended while the page was open: read again what only that run writes */
    if (k === "rebound") readDoc("lab/rebpaper").then(d => { if (d) G.rebp = d; if (G.view === "rebound") paint(true); }).catch(() => {});
    else Promise.all([readDoc("plan/now"), readDoc("lab/leaders")]).then(([p, l]) => { if (p) G.plan = p; if (l) setLab(l); if (["today", "strategies", "proof"].includes(G.view)) paint(true); }).catch(() => {});
  }, e => { G.err[k] = why(e); });
  setInterval(() => { if (!document.hidden) updDraw(); }, 3e5);
}
