"use strict";
/* العب مع المحرك: no opponent engine. You move the pieces for both sides (your move and your opponent's, e.g. from a game
   you are playing elsewhere). After you enter the opponent's move, Stockfish 17.1 (WASM, in the browser) searches your
   position and shows your best move as a green arrow, with its evaluation, its line and the next two choices. Each of
   your moves is graded by how much it lowered your winning chances against the best move. Nothing leaves the browser. */
{
const START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const wp = (cp) => 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * cp)) - 1); // winning chances (0-100) from centipawns
const fmtEval = (cp) => (cp == null ? "–" : Math.abs(cp) >= 9000 ? (cp > 0 ? "#" : "-#") + Math.max(1, Math.round((10000 - Math.abs(cp)) / 10)) : (cp > 0 ? "+" : "") + (cp / 100).toFixed(1));
const uciMove = (g, u) => g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || "q" });
const sanOf = (fen, u) => { const g = new Chess(fen); const m = u && uciMove(g, u); return m ? m.san : u || ""; };
function pvToSan(fen, pv, max = 8) { const g = new Chess(fen); const out = []; for (const u of (pv || []).slice(0, max)) { const m = uciMove(g, u); if (!m) break; out.push(m.san); } return out; }
function numbered(fen, sans) { const p = fen.split(" "); let n = +p[5] || 1, white = p[1] === "w"; return sans.map((s, i) => { const t = white ? `${n}. ${s}` : i === 0 ? `${n}... ${s}` : s; if (!white) n++; white = !white; return t; }).join(" "); }
const mvHtml = (s) => `<bdi class="mv">${esc(s)}</bdi>`;
const SIDE = { w: "الأبيض", b: "الأسود" };

/* ---------- Stockfish 17.1: single-threaded WASM, or asm.js when WebAssembly is blocked (from the coach) ---------- */
function parseInfo(l) {
  if (/ (lower|upper)bound/.test(l)) return null;
  const d = l.match(/\bdepth (\d+)/), mp = l.match(/\bmultipv (\d+)/), sc = l.match(/\bscore (cp|mate) (-?\d+)/), pv = l.match(/ pv (.+?)(?: bmc .*)?$/);
  if (!d || !sc || !pv) return null;
  return { depth: +d[1], multipv: mp ? +mp[1] : 1, cp: sc[1] === "cp" ? +sc[2] : null, mate: sc[1] === "mate" ? +sc[2] : null, pv: pv[1].trim().split(/\s+/) };
}
const scoreCp = (s) => (s.mate != null ? (s.mate > 0 ? 10000 - s.mate * 10 : -10000 - s.mate * 10) : s.cp);
const Engine = {
  w: null, onLine: null, chain: Promise.resolve(), ready: null, kind: null,
  start() {
    this.ready = (async () => {
      const boot = (w, ms) => new Promise((res, rej) => {
        const t = setTimeout(() => { try { w.terminate(); } catch {} rej(new Error("timeout")); }, ms);
        w.onerror = (e) => { clearTimeout(t); try { w.terminate(); } catch {} rej(e); };
        w.onmessage = (e) => { if (String(e.data) === "uciok") { clearTimeout(t); res(w); } };
        w.postMessage("uci");
      });
      try { this.w = await boot(new Worker("engines/sf17-lite.js"), 20000); this.kind = "WASM"; }
      catch { this.w = await boot(new Worker("engines/sf17-asm.js"), 60000); this.kind = "asm.js"; }
      this.w.onmessage = (e) => { if (this.onLine) this.onLine(String(e.data)); };
      this.w.postMessage("setoption name Hash value 32");
    })();
    return this.ready;
  },
  /* {best, cp (White's view), lines:[{pv, cpWhite, depth}]}; signal.abort() stops the search and keeps what it found. */
  analyse(fen, { movetime = 0, depth = 0, multipv = 1, signal = null } = {}) {
    const job = () => new Promise((res) => {
      const g = new Chess(fen); const white = fen.split(" ")[1] === "w";
      if (g.game_over()) { const c = g.in_checkmate() ? (white ? -10000 : 10000) : 0; return res({ best: null, cp: c, lines: [] }); }
      if (signal && signal.aborted) return res({ best: null, cp: 0, lines: [], aborted: true });
      const lines = {}; const stop = () => this.w.postMessage("stop");
      if (signal) signal.addEventListener("abort", stop, { once: true });
      this.onLine = (l) => {
        if (l.startsWith("info")) { const p = parseInfo(l); if (p) lines[p.multipv] = p; }
        else if (l.startsWith("bestmove")) {
          this.onLine = null; if (signal) signal.removeEventListener("abort", stop);
          const ls = Object.values(lines).sort((a, b) => a.multipv - b.multipv).map((x) => ({ ...x, cpWhite: (white ? 1 : -1) * scoreCp(x) }));
          const best = l.split(" ")[1];
          res({ best: best && best !== "(none)" ? best : null, cp: ls[0] ? ls[0].cpWhite : 0, lines: ls, aborted: !!(signal && signal.aborted) });
        }
      };
      this.w.postMessage("setoption name MultiPV value " + multipv);
      this.w.postMessage("position fen " + fen);
      this.w.postMessage("go" + (depth ? " depth " + depth : "") + (movetime ? " movetime " + movetime : ""));
    });
    const prev = this.chain; const p = this.ready.then(() => prev).then(job, job); this.chain = p.catch(() => {}); return p;
  },
};

/* ---------- state ---------- */
const KEY = "play-vs-engine:v1";
let S = { color: "w", suggest: true, both: false, flip: false, moves: [], grades: {}, result: null, reason: "" };
let game = new Chess(), gid = 0, token = 0, sugg = null, suggJob = null, lastGrade = null, peek = false, altShown = null;
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch {} };
const lastMove = () => S.moves[S.moves.length - 1] || null;
const myTurn = () => game.turn() === S.color;
const showing = () => (myTurn() ? S.suggest || peek : S.both || peek);
const CLS = { best: "أفضل نقلة", great: "ممتازة", good: "جيدة", inacc: "غير دقيقة", mistake: "خطأ", blunder: "خطأ فادح" };

/* ---------- the board: you move both sides ---------- */
const boardEl = $("#board"); let sel = null, promo = null;
const orient = () => (S.flip ? (S.color === "w" ? "b" : "w") : S.color);
function drawBoard(arrows = []) {
  const g = game; const o = orient(); const files = "abcdefgh";
  const legal = sel ? g.moves({ square: sel, verbose: true }) : []; const lm = lastMove();
  let chk = null; if (g.in_check()) for (const f of files) for (let r = 1; r <= 8; r++) { const p = g.get(f + r); if (p && p.type === "k" && p.color === g.turn()) chk = f + r; }
  let h = "";
  for (let row = 0; row < 8; row++) for (let col = 0; col < 8; col++) {
    const f = o === "w" ? col : 7 - col, r = o === "w" ? 7 - row : row; const sq = files[f] + (r + 1); const p = g.get(sq);
    const c = ["sq", (f + r) % 2 ? "l" : "d"];
    if (lm && (lm.slice(0, 2) === sq || lm.slice(2, 4) === sq)) c.push("last");
    if (sel === sq) c.push("sel"); if (chk === sq) c.push("chk");
    const t = legal.find((m) => m.to === sq); if (t) c.push("dot", t.captured ? "cap" : "x");
    const co = (col === 0 ? `<span class="co r">${r + 1}</span>` : "") + (row === 7 ? `<span class="co f">${files[f]}</span>` : "");
    h += `<button type="button" class="${c.join(" ")}" data-sq="${sq}" aria-label="${sq}${p ? " " + p.color + p.type : ""}">${p ? `<img alt="" src="${PIECES[p.color + p.type]}">` : ""}${co}</button>`;
  }
  const ctr = (sq) => { const f = files.indexOf(sq[0]), r = +sq[1] - 1; return [(o === "w" ? f : 7 - f) + 0.5, (o === "w" ? 7 - r : r) + 0.5]; };
  const svg = arrows.length ? `<svg viewBox="0 0 8 8" aria-hidden="true">${arrows.map((a) => {
    const [x1, y1] = ctr(a.from), [x2, y2] = ctr(a.to); const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
    const hx = x2 - ux * 0.34, hy = y2 - uy * 0.34, sx = x1 + ux * 0.2, sy = y1 + uy * 0.2, px = -uy, py = ux, w = a.w || 0.22;
    return `<g style="color:${a.color}"><line x1="${sx}" y1="${sy}" x2="${hx}" y2="${hy}" stroke="currentColor" stroke-width="${w * 0.8}" stroke-linecap="round" opacity=".9"/><polygon points="${x2},${y2} ${hx + px * w},${hy + py * w} ${hx - px * w},${hy - py * w}" fill="currentColor"/></g>`;
  }).join("")}</svg>` : "";
  const pr = promo ? `<div class="promo">${["q", "r", "b", "n"].map((t) => `<button type="button" data-p="${t}" aria-label="${t}"><img alt="" src="${PIECES[g.turn() + t]}"></button>`).join("")}</div>` : "";
  boardEl.innerHTML = h + svg + pr;
}
boardEl.onclick = (e) => {
  const pb = e.target.closest("[data-p]"); if (pb && promo) { const m = promo; promo = null; return play(m.from + m.to + pb.dataset.p); }
  if (promo) { promo = null; return redraw(); }
  const b = e.target.closest(".sq"); if (!b || S.result) return;
  const sq = b.dataset.sq; const p = game.get(sq);
  if (sel) {
    const m = game.moves({ square: sel, verbose: true }).find((x) => x.to === sq);
    if (m) { sel = null; if (m.flags.includes("p")) { promo = { from: m.from, to: m.to }; return redraw(); } return play(m.from + m.to); }
  }
  sel = p && p.color === game.turn() && sel !== sq ? sq : null; redraw();
};
function redraw() {
  const arrows = [];
  if (sugg && sugg.fen === game.fen() && showing() && !S.result && sugg.a.best) {
    if (altShown) arrows.push({ from: altShown.slice(0, 2), to: altShown.slice(2, 4), color: "var(--amber)", w: 0.18 });
    arrows.push({ from: sugg.a.best.slice(0, 2), to: sugg.a.best.slice(2, 4), color: myTurn() ? "var(--mint)" : "var(--amber)" });
  }
  drawBoard(arrows);
}

/* ---------- panels ---------- */
function renderTop() {
  const opp = S.color === "w" ? "b" : "w";
  $("#opp").innerHTML = `الخصم: <b>${SIDE[opp]}</b> <span class="note">(أنت تحرّك نقلاته)</span>`;
  $("#me").innerHTML = `أنت: <b>${SIDE[S.color]}</b>`;
  const st = $("#status"); st.className = "status" + (!S.result && myTurn() ? " mine" : "");
  const tip = !S.result && showing() && sugg && sugg.fen === game.fen() && sugg.a.best ? ` · الأفضل: ${sanOf(game.fen(), sugg.a.best)}` : "";
  st.innerHTML = S.result ? "انتهت المباراة" : myTurn() ? `دورك${tip ? mvHtml(tip) : ""}` : `حرّك نقلة الخصم${tip ? mvHtml(tip) : ""}`;
  const V = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 }; let d = 0;
  for (const f of "abcdefgh") for (let r = 1; r <= 8; r++) { const p = game.get(f + r); if (p) d += (p.color === S.color ? 1 : -1) * V[p.type]; }
  $("#mat").textContent = d ? (d > 0 ? "+" : "") + d : "";
}
function renderEval(cp) {
  if (cp == null) return; const white = wp(Math.max(-1500, Math.min(1500, cp))); const bar = $("#evalbar");
  bar.classList.toggle("flip", orient() === "b"); $("#evalfill").style.height = white + "%"; bar.title = "تقييم Stockfish: " + fmtEval(cp);
}
function renderSugg() {
  const el = $("#sugg"); const fen = game.fen(); const mine = myTurn();
  if (S.result) { el.innerHTML = `<p class="lbl">انتهت المباراة.</p><p class="note" style="margin-top:6px">تراجع نقلة لتجرّب غيرها، أو ابدأ رقعة جديدة من الأسفل.</p>`; return; }
  if (!showing()) {
    el.innerHTML = mine
      ? `<p class="lbl">الاقتراح مطفأ. فكّر بنفسك.</p><div class="row" style="margin-top:10px"><button class="btn" type="button" id="peek">أرني أفضل نقلة الآن</button></div>`
      : `<p class="lbl">حرّك نقلة الخصم على الرقعة، كما لعبها.</p><p class="note" style="margin-top:6px">بعدها مباشرة أريك أفضل رد لك.</p><div class="row" style="margin-top:10px"><button class="btn" type="button" id="peek">ما أفضل نقلة للخصم هنا؟</button></div>`;
    $("#peek").onclick = () => { peek = true; renderSugg(); renderTop(); redraw(); }; return;
  }
  if (!sugg || sugg.fen !== fen) { el.innerHTML = `<div class="think"><div class="spin"></div><span>Stockfish يبحث عن أفضل نقلة${mine ? " لك" : " للخصم"}...</span></div>`; return; }
  const a = sugg.a; const me = S.color === "w" ? 1 : -1; const prev = S.moves.length ? sanOf(prevFen(), lastMove()) : null;
  if (!a.best) { el.innerHTML = `<p class="lbl">لا نقلة قانونية.</p>`; return; }
  const line = a.lines[0] ? pvToSan(fen, a.lines[0].pv, 6) : [];
  el.innerHTML = `<p class="lbl">${mine ? `${prev ? `الخصم لعب ${mvHtml(prev)}. ` : ""}أفضل نقلة لك الآن:` : "أفضل نقلة للخصم هنا (Stockfish):"}</p>
    <div class="best ${mine ? "" : "opp"}">${mvHtml(sanOf(fen, a.best))}<span class="ev">${fmtEval(a.cp)}</span><span class="note">فرصك ${Math.round(wp(me * a.cp))}% · عمق ${a.lines[0] ? a.lines[0].depth : "–"}</span></div>
    ${line.length > 1 ? `<p class="line">الخط المتوقع: ${mvHtml(numbered(fen, line))}</p>` : ""}
    ${a.lines.length > 1 ? `<div class="alts">${a.lines.slice(1).map((l) => `<button type="button" class="alt ${altShown === l.pv[0] ? "on" : ""}" data-alt="${esc(l.pv[0])}"><span>بديل: ${mvHtml(sanOf(fen, l.pv[0]))}</span><span class="ev">${fmtEval(l.cpWhite)}</span></button>`).join("")}</div><p class="note" style="margin-top:6px">اضغط بديلًا لترى سهمه البرتقالي.</p>` : ""}
    ${mine ? "" : `<p class="note" style="margin-top:8px">ثم حرّك النقلة التي لعبها الخصم فعلًا.</p>`}`;
  for (const b of el.querySelectorAll("[data-alt]")) b.onclick = () => { altShown = altShown === b.dataset.alt ? null : b.dataset.alt; renderSugg(); redraw(); };
}
function prevFen() { const g = new Chess(); for (const u of S.moves.slice(0, -1)) uciMove(g, u); return g.fen(); }
function renderGrade() {
  const el = $("#grade"); const G = lastGrade;
  if (!G) { el.innerHTML = `<h2>نقلتك الأخيرة</h2><p class="empty" style="margin-top:6px">بعد كل نقلة لك يظهر هنا: هل كانت الأفضل، وكم خسرت من فرصك إن لم تكن.</p>`; return; }
  el.innerHTML = `<h2>نقلتك الأخيرة</h2><p style="margin-top:8px">${mvHtml(G.label)} <span class="pill c-${G.cls}">${CLS[G.cls]}</span></p>
    ${G.cls !== "best" ? `<p class="line" style="margin-top:6px">الأفضل كانت ${mvHtml(G.bestSan)}${G.loss >= 1 ? `، ونقلتك خفّضت فرصك ${G.loss} ${G.loss >= 3 && G.loss <= 10 ? "نقاط" : "نقطة"} من 100` : ""}.</p>` : `<p class="line" style="margin-top:6px">نفس نقلة Stockfish الأولى.</p>`}
    ${G.reply && ["mistake", "blunder"].includes(G.cls) ? `<p class="line">بعدها يستطيع الخصم: ${mvHtml(G.reply)}</p>` : ""}`;
}
function renderMoves() {
  const el = $("#moves"); if (!S.moves.length) { el.innerHTML = `<span class="empty" style="grid-column:1/-1">لم تبدأ النقلات بعد.</span>`; return; }
  const g = new Chess(); let h = "";
  S.moves.forEach((u, i) => {
    const san = uciMove(g, u).san; const gr = S.grades[i];
    if (i % 2 === 0) h += `<span class="n">${i / 2 + 1}.</span>`;
    h += `<span>${gr ? `<i class="dotc c-${gr}" title="${CLS[gr]}"></i>` : ""}${esc(san)}</span>`;
  });
  if (S.moves.length % 2) h += "<span></span>";
  el.innerHTML = h; el.scrollTop = el.scrollHeight;
}
function renderOver() {
  const el = $("#over"); if (!S.result) { el.hidden = true; return; }
  const t = {}; for (const c of Object.values(S.grades)) t[c] = (t[c] || 0) + 1;
  el.hidden = false;
  el.innerHTML = `<div><h2>${S.result === "win" ? "فزت!" : S.result === "loss" ? "خسرت" : "تعادل"}</h2><p>${esc(S.reason)}</p>
    <div class="tally">${Object.keys(CLS).filter((k) => t[k]).map((k) => `<span><span class="pill c-${k}">${CLS[k]}</span> ${t[k]}</span>`).join("")}</div>
    <div class="row" style="justify-content:center"><button class="btn go" type="button" id="again">رقعة جديدة</button><button class="btn" type="button" id="back1">تراجع نقلة</button></div></div>`;
  $("#again").onclick = () => newGame(); $("#back1").onclick = undo;
}
function renderAll() { renderTop(); renderSugg(); renderGrade(); renderMoves(); renderOver(); redraw(); $("#undo").disabled = !S.moves.length; }

/* ---------- moves ---------- */
function rebuild() { game = new Chess(); for (const u of S.moves) if (!uciMove(game, u)) break; }
function checkEnd() {
  if (!game.game_over()) return false;
  if (game.in_checkmate()) { S.result = game.turn() === S.color ? "loss" : "win"; S.reason = `كش مات: فاز ${SIDE[game.turn() === "w" ? "b" : "w"]}.`; }
  else { S.result = "draw"; S.reason = game.in_stalemate() ? "لا نقلة قانونية والملك ليس في كش (stalemate)." : game.in_threefold_repetition() ? "تكرر الموقف ثلاث مرات." : game.insufficient_material() ? "لا مادة كافية للكش مات." : "قاعدة الخمسين نقلة."; }
  save(); return true;
}
/* After every move: Stockfish searches the new position (for your move: the suggestion and the grade of what you play). */
async function next() {
  sel = null; altShown = null; S.result = null; S.reason = "";
  if (checkEnd()) { renderAll(); return; }
  const fen = game.fen(); const t = ++token; renderAll();
  const ctl = new AbortController(); const p = Engine.analyse(fen, { depth: 20, movetime: 1800, multipv: 3, signal: ctl.signal });
  suggJob = { fen, p, ctl };
  const a = await p; if (t !== token || game.fen() !== fen || a.aborted) return;
  sugg = { fen, a }; renderEval(a.cp); renderSugg(); renderTop(); redraw();
}
function play(u) {
  if (S.result) return;
  const fenBefore = game.fen(); const mine = game.turn() === S.color; const m = uciMove(game, u); if (!m) return redraw();
  const label = numbered(fenBefore, [m.san]); const ply = S.moves.length; const g0 = gid; S.moves.push(u); peek = false; save();
  const job = suggJob && suggJob.fen === fenBefore ? suggJob : null; if (job) job.ctl.abort(); // keep what the search found so far
  if (mine) grade(fenBefore, u, job ? job.p : null).then((G) => {
    if (g0 !== gid || S.moves[ply] !== u) return; // the move was taken back or a new board started
    S.grades[ply] = G.cls; lastGrade = { ...G, label }; save(); renderGrade(); renderMoves(); renderOver();
  });
  next();
}
/* How much your move lowered your chances against Stockfish's best (on a 0-100 scale). */
async function grade(fen, u, pending) {
  const s = fen.split(" ")[1] === "w" ? 1 : -1;
  let b = pending ? await pending : null;
  if (!b || !b.lines.length || b.lines[0].depth < 10) b = await Engine.analyse(fen, { depth: 16, movetime: 900, multipv: 1 });
  const best = b.lines[0]; const bestCp = best ? best.cpWhite : b.cp;
  const g = new Chess(fen); uciMove(g, u); const fenAfter = g.fen();
  const mine = b.lines.find((l) => l.pv[0] === u); let cpAfter = mine ? mine.cpWhite : null, reply = null;
  if (g.in_checkmate()) cpAfter = s * 10000;
  else { // the position after your move: its score when the first search did not cover it, and the opponent's best reply
    const a = await Engine.analyse(fenAfter, { depth: 15, movetime: 800 });
    if (cpAfter == null) cpAfter = a.cp;
    if (a.best) reply = numbered(fenAfter, pvToSan(fenAfter, a.lines[0] ? a.lines[0].pv : [a.best], 3));
  }
  const loss = Math.max(0, wp(s * bestCp) - wp(s * cpAfter));
  const cls = u === b.best ? "best" : loss <= 2 ? "great" : loss <= 5 ? "good" : loss <= 10 ? "inacc" : loss <= 20 ? "mistake" : "blunder";
  return { cls, loss: Math.round(loss), bestSan: sanOf(fen, b.best), cpAfter, reply };
}
function undo() {
  if (!S.moves.length) return;
  token++; if (suggJob) suggJob.ctl.abort();
  const i = S.moves.length - 1; S.moves.pop(); delete S.grades[i];
  sugg = null; peek = false; if (lastGrade && !Object.keys(S.grades).length) lastGrade = null; rebuild(); save(); next();
}
function newGame() {
  const col = (document.querySelector('input[name="col"]:checked') || {}).value || "w";
  S = { ...S, color: col, suggest: $("#sug").checked, both: $("#both").checked, flip: false, moves: [], grades: {}, result: null, reason: "" };
  gid++; token++; if (suggJob) suggJob.ctl.abort(); sugg = null; lastGrade = null; peek = false; rebuild(); save(); renderEval(30); next();
}

/* ---------- controls ---------- */
let confirmT = null;
$("#newg").addEventListener("submit", (e) => {
  e.preventDefault(); const btn = $("#start");
  if (S.moves.length && !S.result && !confirmT) { btn.textContent = "تأكيد: امسح هذه النقلات"; $("#startnote").textContent = "النقلات الحالية ستُمسح."; confirmT = setTimeout(() => { confirmT = null; btn.textContent = "رقعة جديدة"; $("#startnote").textContent = ""; }, 4000); return; }
  clearTimeout(confirmT); confirmT = null; btn.textContent = "رقعة جديدة"; $("#startnote").textContent = ""; newGame();
});
$("#sug").onchange = (e) => { S.suggest = e.target.checked; save(); renderSugg(); renderTop(); redraw(); };
$("#both").onchange = (e) => { S.both = e.target.checked; save(); renderSugg(); renderTop(); redraw(); };
for (const r of document.querySelectorAll('input[name="col"]')) r.onchange = () => { if (!S.moves.length) newGame(); };
$("#flip").onclick = () => { S.flip = !S.flip; save(); redraw(); renderEval(sugg ? sugg.a.cp : 30); };
$("#undo").onclick = undo;

/* ---------- start ---------- */
function start(data) {
  let saved = data && Array.isArray(data.moves) ? data : null;
  if (!saved) { try { saved = JSON.parse(localStorage.getItem(KEY) || "null"); } catch { saved = null; } }
  if (saved && Array.isArray(saved.moves)) S = { ...S, ...saved, grades: saved.grades || {} };
  S.color = S.color === "b" ? "b" : "w";
  $("#sug").checked = S.suggest !== false; $("#both").checked = !!S.both; const cr = document.getElementById("col-" + S.color); if (cr) cr.checked = true;
  rebuild(); renderAll();
  const chip = $("#eng");
  Engine.start().then(() => { chip.textContent = `Stockfish 17.1 (${Engine.kind}): جاهز`; chip.className = "chip ok"; next(); })
    .catch(() => { chip.textContent = "تعذّر تشغيل Stockfish في هذا المتصفح"; chip.className = "chip bad"; });
  if (window.claude && window.claude.hot && window.claude.hot.snapshot) window.claude.hot.snapshot(() => S);
  window.PLAY_DEBUG = { fen: () => game.fen(), state: () => S, sugg: () => sugg, grade: () => lastGrade };
}
if (window.claude && window.claude.hot && window.claude.hot.ready) window.claude.hot.ready(start); else start(window.claude && window.claude.hot ? window.claude.hot.data : {});
}
