/* ---------- the daily update: the page itself says when it ran, what it brought and what went wrong (the user, 24 December 2026: "on artifact only, no need to write anything in the chat").
   Each run leaves one small document (fable/updatelog.py); a run that did not come is noticed here, from the clock.
   Until the 16:55 task has its new text it leaves none: then its time is read from the prices it brought, and only prices that stopped coming are told ---------- */
const UPD = { refresh: { doc: "lab/st_refresh", at: [16, 55], days: [0, 1, 2, 3, 4, 5, 6], slack: 120 }, rebound: { doc: "lab/st_rebound", at: [7, 20], days: [1, 2, 3, 4, 5, 6], slack: 60 } };      /* Riyadh time; slack: minutes a run may need. "rebound" is the whole morning run */
const riy = t => new Date(t + 108e5);                                        /* read with the UTC getters, it is the clock in Riyadh */
const clock = t => riy(t).toISOString().slice(11, 16);
const whenRiy = t => { const d = iso(riy(t)), b = daysBetween(d, iso(riy(Date.now()))); return (b === 0 ? "today" : b === 1 ? "yesterday" : day(d)) + " " + clock(t); };
function missed(k, now = Date.now()) {                                       /* the newest planned run that should have ended by now, if nothing was written since: its time, else null */
  const U = UPD[k], s = G.st[k]; if (!s) return null;
  for (let b = 0; b < 8; b++) { const d = riy(now - b * 864e5), t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate(), U.at[0], U.at[1]) - 108e5; if (U.days.includes(d.getUTCDay()) && t + U.slack * 6e4 <= now) return Date.parse(s.at) < t - 6e5 ? t : null; }
  return null;
}
const updLate = k => { const t = missed(k); return t ? `The update of ${day(iso(riy(t)))}, ${clock(t)} did not come.` : ""; };
const noPrices = () => !G.st.refresh && daysBetween(G.D.asof, iso(riy(Date.now()))) > 4 ? `No newer Saudi prices have come since ${day(G.D.asof)}: the market was closed, or the update did not run.` : "";
const madeAt = d => { const m = /^(\d{4}-\d\d-\d\d) (\d\d:\d\d) Riyadh$/.exec((d && d.made) || ""); return m ? Date.parse(m[1] + "T" + m[2] + ":00+03:00") : 0; };
const updSaid = k => ((G.st[k] || {}).problems || []);
const liveSaid = () => [G.st.refresh, G.st.rebound].filter(s => s && s.live).sort((a, b) => Date.parse(b.at) - Date.parse(a.at))[0];      /* the newest comparison with your live list */
function updFlag() {                                                         /* above your positions, only when something needs your eye */
  const s = liveSaid(), L = s && s.live, o = a => a.length ? a.map(q => esc(nameOf(q))).join(", ") : "nothing", late = updLate("refresh"), old = noPrices(), am = updLate("rebound"), h = [];
  if (late || old) h.push(`${late ? late + ` Everything here is as of ${day(G.D.asof)}.` : old} Your 16:41 list is the record.`);
  if (am && G.plan) h.push(`${am} Your positions here are from the list of ${day(G.plan.through)}.`);
  if (L && !L.same && L.asof === G.D.asof) h.push(`<b>Your live list says something else than this page for ${day(G.D.day)}:</b> buy ${o(L.buys)}; sell ${o(L.sells)}. Your live list counts.`);
  h.push(...new Set(updSaid("refresh").concat(updSaid("rebound").filter(q => /live list/.test(q))).map(esc)));        /* the paper list's own problems stand in the box below and on its screen */
  return h.length ? `<div class="wrap"><ul class="upd">${h.map(q => `<li>${q}</li>`).join("")}</ul></div>` : "";
}
function updNotes() {                                                        /* smaller things about the data */
  const D = G.D, n = [...((G.st.refresh || {}).notes || []), ...((G.st.rebound || {}).notes || [])].map(esc).concat(D.stale ? [`The newest Saudi close in the data is ${day(D.asof)}. Yahoo has not published a later one yet, or the market was closed.`] : [], (D.record_warn || []).map(w => `<b>${esc(w.sym)} ${esc(tidy(w.name))}</b>: the old test book of ${w.rule === "live" ? "the Bader rule" : "the ladder"} still counts it (signal ${dshort(w.signal)}, sale ${dshort(w.sell)}), although a later refit of the models no longer shows that signal. It is not one of your positions.`));
  return n.length ? `<details style="margin-top:14px"><summary>${ways(n.length, "note")} about the data</summary>${n.map(q => `<p class="note" style="margin-top:8px">${q}</p>`).join("")}</details>` : "";
}
function updBox() {
  const a = G.st.refresh, b = G.st.rebound, P = G.plan, at = a ? Date.parse(a.at) : Math.max(madeAt(G.D), madeAt(G.U)), row = (t, s, v, w) => `<li class="item"><span><span class="t">${t}</span><br><span class="s">${s}</span></span><span class="v">${v}<br><span class="s">${w}</span></span></li>`;
  const bad = [updLate("refresh"), updLate("rebound"), noPrices()].filter(Boolean).concat([...new Set([...updSaid("refresh"), ...updSaid("rebound")])].map(esc)), ran = [at && `prices ${whenRiy(at)}`, b && `positions and Rebound list ${whenRiy(Date.parse(b.at))}`].filter(Boolean).join(", ");
  return `<div class="wrap cols two"><div><h2>The daily update</h2><p class="sub">It runs by itself, twice a day.${a && b ? " If something goes wrong, it says so here." : ""}</p>${ran ? `<p class="note">Last run: ${ran}.${a && b && !bad.length ? " Everything arrived." : ""}</p>` : ""}${bad.length ? `<ul class="dots">${bad.map(q => `<li>${q}</li>`).join("")}</ul>` : ""}${updNotes()}</div>
<div><ul class="list">${row("Saudi prices and your plan", "Every day at 16:55", day(G.D.asof), "close")}${G.U ? row("New York prices", "In the same run", day(G.U.asof), "close") : ""}${P ? row("Your real positions", /live list/.test(P.source) ? "From your live list, mornings at 07:20" : "From your decision log", day(P.through), "close") : ""}${b && b.next ? row("Rebound 100 paper list", "Tuesday to Saturday at 07:20", day(b.next), "open") : ""}</ul></div></div>`;
}
function updDraw() {                                                         /* the two places on the Today screen and the line at the top, without drawing the whole screen again */
  if (!G.D) return; const f = $("#updflag"), b = $("#updbox"), d = $("#dayline"), late = G.view === "rebound" ? missed("rebound") : missed("refresh") || noPrices(); if (f) f.innerHTML = updFlag(); if (b) b.innerHTML = updBox();
  if (d.dataset.t) d.innerHTML = esc(d.dataset.t) + (late ? ` <b>· late</b>` : "");
}
const setLab = d => { G.lab = d && d.strat ? Object.assign({}, d, { strat: trimmed(d.strat, d.asof) }) : d; };
function updListen() {
  for (const k of Object.keys(UPD)) G.db.doc(UPD[k].doc).onSnapshot(s => {
    const first = G.st[k] === undefined; G.st[k] = s.exists ? s.data() : null; updDraw(); if (first || !G.D) return;      /* a run has just ended while the page was open: read again what only that run writes */
    Promise.all([readDoc("plan/now"), readDoc(k === "rebound" ? "lab/rebpaper" : "lab/leaders")]).then(([p, d]) => { if (p) G.plan = p; if (d) k === "rebound" ? G.rebp = d : setLab(d); if (["today", "strategies", "proof", "rebound"].includes(G.view)) paint(true); }).catch(() => {});
  }, e => { G.err[k] = why(e); });
  setInterval(() => { if (!document.hidden) updDraw(); }, 3e5);
}
