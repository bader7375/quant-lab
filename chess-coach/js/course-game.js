"use strict";
/* Practice games inside the course (the "apply" step) and their review.
   - A whole game against Maia (human-like networks, 1100-1900): no hints and no take-backs; resigning is allowed; one game
     open at a time, resumed where it stopped. Thinking time is recorded for each of your moves.
   - While you think, Stockfish analyses every position in the background (depth 14), so the review is ready at the end.
   - The review grades each of your moves by the drop in winning chances (wp() of Stockfish's score, 0-100) and explains
     each mistake from the engine's lines only: what the opponent can do next (a piece left hanging, a fork, pin, skewer,
     discovered attack or mate), the threat you missed, the tactic you missed, an opening rule or the endgame technique.
     Each explanation names the Level 1 lesson that teaches it. Every mistake becomes a review position (CS.mine) and can be
     practised at once.
   Games: db docs "cgames/<id>"; a short summary of each game is kept in CS.game.last for the home page. */
const GAME_RATINGS = [1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900];
const MOTIF_LESSON = { take: "L1-01", hung: "L1-01", threat: "L1-02", safety: "L1-02", fork: "L1-03", knightfork: "L1-03", pin: "L1-04", skewer: "L1-05", discovered: "L1-06", mate1: "L1-07", backrank: "L1-07", basic: "L1-08", pawns: "L1-09", opening: "L1-10", quiet: "L1-11", mate2: "L1-12" };
const GS = () => { const g = (CS.game = CS.game || { rating: 1900, color: "alt", confirm: false, open: null, last: [] }); if (g.purpose == null) g.purpose = true; return g; };
const nullFen = (fen) => { const p = fen.split(" "); p[1] = p[1] === "w" ? "b" : "w"; p[3] = "-"; return p.join(" "); };
const fenAt = (G, i) => { const g = new Chess(); for (const u of G.moves.slice(0, i)) uciMove(g, u); return g.fen(); };
const saveGame = (G) => Store.set("cgames/" + G.id, G);
const SECS = (n) => cnt(n, "ثانية واحدة", "ثانيتين", "ثوانٍ", "ثانية");

/* ---------- the opponent ---------- */
async function maiaMove(G, fen) {
  const h = await Human.predict(START_FEN, G.moves.slice(), G.rating).catch(() => null);
  if (h && h.policy && h.policy.length) { // a move real players of that rating play, never one under 1%
    const ok = h.policy.filter((m) => m.p >= 0.01); let x = Math.random() * ok.reduce((s, m) => s + m.p, 0);
    for (const m of ok) { x -= m.p; if (x <= 0) return m.uci; } return ok[0].uci;
  }
  const skill = Math.max(0, Math.min(20, Math.round((G.rating - 800) / 60))); // Maia unavailable: a weakened Stockfish
  return (await Engine.analyse(fen, { depth: 10, movetime: 600, skill })).best;
}

/* ---------- background analysis: every position, depth 14, while you think ---------- */
const evOf = (a) => ({ cp: a.cp, best: a.best, mate: a.lines[0] ? a.lines[0].mate : null, pv: a.lines[0] ? a.lines[0].pv.slice(0, 6) : [], d: a.lines[0] ? a.lines[0].depth : 0 });
function analyseQueue(G, alive) {
  if (G._busy) return; G._busy = true;
  (async () => {
    for (;;) {
      if (!alive()) break;
      const i = [...Array(G.moves.length + 1).keys()].find((k) => !G.ev[k] || G.ev[k].d < 12); if (i == null) break;
      const fen = fenAt(G, i); if (new Chess(fen).game_over()) { G.ev[i] = { cp: 0, best: null, mate: null, pv: [], d: 99 }; continue; }
      const a = await Engine.analyse(fen, { depth: 14, movetime: 900, low: true }).catch(() => null); if (!a) break;
      if (a.lines[0] && a.lines[0].depth >= 12) G.ev[i] = evOf(a); else if (!G.ev[i]) G.ev[i] = { ...evOf(a), d: a.lines[0] ? a.lines[0].depth : 0 };
      if (G.ev[i] && G.ev[i].d < 12) await sleep(300); // a foreground request cut this search short: try again later
    }
    G._busy = false; if (alive()) saveGame(strip(G));
  })();
}
const strip = (G) => { const o = { ...G }; delete o._busy; return o; };

/* ---------- the game screen ---------- */
async function openGame() {
  const S = GS(); setRoute("game");
  if (S.open) { const G = await Store.get("cgames/" + S.open); if (G && !G.done) return playGame(G); S.open = null; csSave(); }
  const lastCol = (S.last[S.last.length - 1] || {}).color;
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">طبّق ما تعلّمت</span><h2>مباراة كاملة</h2>
      <p class="note">بلا تلميحات وبلا تراجع، كمباراة حقيقية. بعدها تراجع كل خطأ، وتعرف أي درس يعالجه، ويصبح الموقف تمرينًا لك.</p></div></div>
    <form class="panel gsetup" id="gs">
      <div class="row"><span>تلعب بـ</span><div class="seg" role="radiogroup" aria-label="اللون">${[["alt", `بالتناوب (${lastCol === "w" ? "الأسود" : "الأبيض"} الآن)`], ["w", "الأبيض"], ["b", "الأسود"]].map(([v, t]) => `<label><input type="radio" name="gc" value="${v}" ${S.color === v ? "checked" : ""}><span>${t}</span></label>`).join("")}</div></div>
      <div class="row"><label for="gr">الخصم</label><select id="gr">${GAME_RATINGS.map((r) => `<option value="${r}" ${S.rating === r ? "selected" : ""}>يلعب كلاعب ${r}</option>`).join("")}</select></div>
      <p class="note">الخصم شبكة Maia تلعب النقلات التي يلعبها بشر بهذا التقييم، بأخطائهم. اختر خصمًا تستطيع الفوز عليه أحيانًا: الخطأ مكلف، والفوز ممكن. إن خسرت كثيرًا متتاليًا فخفّض التقييم.</p>
      <label class="tog"><input type="checkbox" id="gpu" ${S.purpose ? "checked" : ""}> قبل كل نقلة: اختر وظيفتها (خطة لكل نقلة)</label>
      <label class="tog"><input type="checkbox" id="gcf" ${S.confirm ? "checked" : ""}> توقّف قبل كل نقلة: افحص ثم أكّد (يبني عادة الفحص)</label>
      <div class="row"><button class="btn big" type="submit">ابدأ المباراة</button></div></form>`;
  $("#l-back").onclick = home;
  $("#gs").onsubmit = (e) => {
    e.preventDefault(); S.color = (document.querySelector('input[name="gc"]:checked') || {}).value || "alt"; S.rating = +$("#gr").value; S.confirm = $("#gcf").checked; S.purpose = $("#gpu").checked;
    const color = S.color === "alt" ? (lastCol === "w" ? "b" : "w") : S.color;
    const G = { id: "cg" + uid(), t: now(), color, rating: S.rating, moves: [], sans: [], secs: [], ev: [], result: null, reason: "", done: false, purpose: S.purpose, jobs: {} };
    S.open = G.id; csSave(); saveGame(G); playGame(G);
  };
}
function playGame(G) {
  const S = GS(); const me = G.color; const g = new Chess(); for (const u of G.moves) uciMove(g, u); setRoute("game");
  let token = 0, t0 = now(), offered = {};
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">مباراة تطبيق</span><h2>أنت ${me === "w" ? "بالأبيض" : "بالأسود"} ضد لاعب ${G.rating}</h2></div></div>
    <div class="train keep"><div class="boardwrap"><div class="boardcap"><span class="turn" id="gt"></span><span class="note" id="gst"></span></div><div class="board" id="gb"></div><div id="gconf"></div></div>
      <div class="panel side"><p class="note"><b>قبل كل نقلة:</b> ماذا يريد الخصم؟ هل يوجد تكتيك؟ إن لم يوجد: ما وظيفة نقلتي؟ ثم: ما أقوى رد عليها؟</p><div id="gjob"></div>
        <div class="moves gmoves" id="gm"></div><div id="goffer"></div>
        <div class="row"><button class="btn quiet" id="gres">استسلم</button></div><p class="note">المباراة محفوظة: تستطيع الخروج والعودة لإكمالها.</p></div></div>`;
  const alive = () => document.body.dataset.route === "game" && !G.done && !!document.getElementById("gb");
  const board = Board($("#gb"), { fen: g.fen(), orient: me, interactive: false, last: G.moves[G.moves.length - 1] || null });
  $("#l-back").onclick = () => { token++; saveGame(strip(G)); home(); };
  let rsT = null; $("#gres").onclick = (e) => {
    if (G.done) return; if (!rsT) { e.target.textContent = "تأكيد الاستسلام"; rsT = setTimeout(() => { rsT = null; e.target.textContent = "استسلم"; }, 4000); return; }
    clearTimeout(rsT); end("loss", "استسلمت.");
  };
  const moves = () => { const h = new Chess(); let s = ""; G.moves.forEach((u, i) => { const m = uciMove(h, u); if (i % 2 === 0) s += `<span class="mnum">${i / 2 + 1}.</span>`; s += `<span class="mvbtn">${esc(m.san)}</span>`; }); const el = $("#gm"); el.innerHTML = s || `<span class="note">لم تبدأ النقلات بعد.</span>`; el.scrollTop = el.scrollHeight; };
  const turn = () => { $("#gt").innerHTML = `<i class="${g.turn()}"></i>${g.turn() === me ? "دورك" : "دور الخصم"}`; };
  function checkEnd() {
    if (!g.game_over()) return false;
    if (g.in_checkmate()) end(g.turn() === me ? "loss" : "win", g.turn() === me ? "كش مات: خسرت." : "كش مات: فزت.");
    else end("draw", g.in_stalemate() ? "خنق: تعادل." : g.in_threefold_repetition() ? "تكرار الموقف ثلاث مرات: تعادل." : g.insufficient_material() ? "لا مادة كافية للكش مات: تعادل." : "قاعدة الخمسين نقلة: تعادل.");
    return true;
  }
  function end(result, reason) {
    token++; G.done = true; G.result = result; G.reason = reason; G.tEnd = now(); board.update({ interactive: false });
    S.open = null; S.last.push({ id: G.id, t: G.t, color: me, rating: G.rating, result, n: Math.ceil(G.moves.length / 2) }); S.last = S.last.slice(-30); csSave(); saveGame(strip(G));
    $("#gst").textContent = reason;
    $("#goffer").innerHTML = `<div class="callout ${result === "win" ? "good" : result === "loss" ? "bad" : ""}"><b>${{ win: "فزت", loss: "خسرت", draw: "تعادل" }[result]}.</b> ${esc(reason)}<p>الآن أهم جزء: مراجعة أخطائك.</p><div class="row"><button class="btn big" id="grev">راجع المباراة</button></div></div>`;
    $("#grev").onclick = () => gameReview(G.id);
  }
  // the offer to stop a decided game: from the background analysis of the positions after your last three moves
  function offerCheck() {
    if (G.done) return; const s = me === "w" ? 1 : -1; const own = []; for (let i = G.moves.length; i > 0 && own.length < 3; i--) if ((i - 1) % 2 === (me === "w" ? 0 : 1)) own.push(G.ev[i]);
    if (own.length < 3 || own.some((e) => !e)) return;
    if (!offered.w && own.every((e) => s * e.cp >= 1000)) { offered.w = true; $("#goffer").innerHTML = `<div class="callout good">الموقف محسوم لك عند Stockfish منذ ثلاث نقلات. أكمل حتى الكش مات (تدريب على الدرس 8)، أو <button class="btn quiet" id="gclaim">سجّلها فوزًا</button></div>`; $("#gclaim").onclick = () => end("win", "سجّلت الفوز: الموقف محسوم (Stockfish)."); }
    if (!offered.l && own.every((e) => s * e.cp <= -1000)) { offered.l = true; $("#goffer").innerHTML = `<div class="callout bad">الموقف خاسر بوضوح عند Stockfish منذ ثلاث نقلات. تستطيع الاستسلام والانتقال إلى المراجعة.</div>`; }
  }
  let job = null;
  function yourTurn() {
    if (G.done || checkEnd()) return; const t = ++token; t0 = now(); turn(); $("#gst").textContent = "فكّر، ثم العب."; offerCheck();
    if (G.purpose) { // a purpose first: the board opens once you name the job of your move
      job = null; const el = $("#gjob"); const prev = el.querySelector(".jobfit"); const keep = prev ? prev.outerHTML : "";
      el.innerHTML = `<p class="prompt"><b>ما وظيفة نقلتك؟</b></p><div id="gjp"></div>${keep}`;
      jobPicker($("#gjp"), { unknown: true, onPick: (k) => { if (t !== token) return; job = k; $("#gst").textContent = "الآن العب نقلة تقوم بهذه الوظيفة."; board.update({ fen: g.fen(), interactive: true, onMove: handle }); } });
      board.update({ fen: g.fen(), interactive: false }); $("#gst").textContent = "اختر وظيفة نقلتك أولًا.";
      return;
    }
    board.update({ fen: g.fen(), interactive: true, onMove: handle });
    function handle(m) {
      if (t !== token) return;
      if (!S.confirm) return commit(m);
      board.update({ interactive: false, fen: m.fenAfter, last: m.uci });
      $("#gconf").innerHTML = `<div class="callout">نقلتك: <bdi class="mv">${esc(m.san)}</bdi>. هل فحصت أقوى رد للخصم؟<div class="row"><button class="btn" id="gc-ok">العبها</button><button class="btn quiet" id="gc-no">غيّرها</button></div></div>`;
      $("#gc-ok").onclick = () => { $("#gconf").innerHTML = ""; commit(m); };
      $("#gc-no").onclick = () => { $("#gconf").innerHTML = ""; G.rechecks = (G.rechecks || 0) + 1; board.update({ fen: g.fen(), last: G.moves[G.moves.length - 1] || null, interactive: true }); };
    }
  }
  function commit(m) {
    if (G.purpose && job) { // does the move do the job you named? (facts only: no hint about the move's quality)
      const fenB = g.fen(); const r = job === "none" ? { ok: null, why: "" } : Plan.checkJob(fenB, m.uci, job);
      G.jobs = G.jobs || {}; G.jobs[G.moves.length] = { j: job, ok: r.ok, why: r.why };
      $("#gjob").innerHTML = `<p class="note jobfit">${job === "none" ? `نقلتك ${mv(m.san)}: بلا وظيفة محددة.` : `نقلتك ${mv(m.san)}: «${esc(jobName(job))}» ${r.ok === true ? "✓" : r.ok === false ? "✗" : ""} ${fmtText(r.why)}`}</p>`;
    }
    board.update({ interactive: false, fen: m.fenAfter, last: m.uci }); g.move(m.san, { sloppy: true });
    G.moves.push(m.uci); G.sans.push(m.san); G.secs[G.moves.length - 1] = Math.round((now() - t0) / 1000); saveGame(strip(G)); moves(); analyseQueue(G, alive);
    if (checkEnd()) return; theirTurn();
  }
  async function theirTurn() {
    const t = ++token; turn(); $("#gst").textContent = "الخصم يفكّر..."; const fen = g.fen(); const ts = now();
    const u = await maiaMove(G, fen).catch(() => null); if (t !== token || G.done) return;
    if (!u) { $("#gst").textContent = "تعذّر على الخصم أن يلعب. ارجع وافتح المباراة من جديد."; return; }
    const wait = 600 - (now() - ts); if (wait > 0) await sleep(wait); if (t !== token || G.done) return;
    const m = uciMove(g, u); G.moves.push(u); G.sans.push(m.san); saveGame(strip(G)); board.update({ fen: g.fen(), last: u }); moves(); analyseQueue(G, alive);
    yourTurn();
  }
  moves(); analyseQueue(G, alive);
  if (g.turn() === me) yourTurn(); else theirTurn();
  window.GAME_DEBUG = { G, fen: () => g.fen() };
}

/* ---------- the review ---------- */
async function gameReview(id) {
  setRoute("game-review-" + id);
  const G = await Store.get("cgames/" + id); if (!G) return home();
  const box = V(); box.innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">مراجعة المباراة</span><h2>أحلّل نقلاتك...</h2><p class="note" id="rp"></p></div></div>`;
  $("#l-back").onclick = home;
  if (!G.review) {
    const N = G.moves.length;
    for (let i = 0; i <= N; i++) {
      if (G.ev[i] && G.ev[i].d >= 12) continue; const el = $("#rp"); if (el) el.textContent = `Stockfish يحلّل الموقف ${i + 1} من ${N + 1}...`;
      const fen = fenAt(G, i); if (new Chess(fen).game_over()) { G.ev[i] = { cp: 0, best: null, mate: null, pv: [], d: 99 }; continue; }
      G.ev[i] = evOf(await Engine.analyse(fen, { depth: 14, movetime: 1200 }));
    }
    G.review = await buildReview(G); saveGame(strip(G));
    // each mistake becomes a review position you can solve
    for (const x of G.review.mistakes) { const it = { kind: "pos", i: `g:${G.id}:${x.ply}`, f: x.fen, b: x.bestUci, r: G.rating, own: x.san, lesson: x.lesson }; CS.mine = CS.mine || {}; CS.mine[it.i] = it; C.index[it.i] = it; addCard(it, x.lesson); }
    const sum = GS().last.find((s) => s.id === G.id); if (sum) { sum.blunders = G.review.counts.blunder; sum.mistakes = G.review.counts.mistake; sum.acc = G.review.acc; sum.lessons = G.review.lessons; }
    csSave();
  }
  if (document.body.dataset.route !== "game-review-" + id) return;
  renderReview(G);
}
const CLS_AR = { blunder: "خطأ فادح", mistake: "خطأ", inacc: "غير دقيقة" };
async function buildReview(G) {
  const me = G.color, s = me === "w" ? 1 : -1; const own = []; const counts = { blunder: 0, mistake: 0, inacc: 0, good: 0 }; const N = Facts.NAME_AR;
  for (let p = 0; p < G.moves.length; p++) {
    if ((p % 2 === 0) !== (me === "w")) continue;
    const eb = G.ev[p], ea = G.ev[p + 1]; if (!eb || !ea) continue;
    const fenB = fenAt(G, p), fenA = fenAt(G, p + 1); const after = new Chess(fenA);
    let drop = after.in_checkmate() || G.moves[p] === eb.best ? 0 : Math.max(0, wp(s * eb.cp) - wp(s * ea.cp));
    const cls = drop >= 20 ? "blunder" : drop >= 10 ? "mistake" : drop >= 5 ? "inacc" : "good"; counts[cls]++;
    own.push({ p, drop: Math.round(drop), raw: drop, cls, secs: G.secs[p] ?? null, job: (G.jobs || {})[p] || null }); // the class uses the unrounded drop
    if (drop < 10) continue;
    const x = own[own.length - 1]; x.ply = p; x.fen = fenB; x.san = G.sans[p]; x.bestUci = eb.best; x.bestSan = sanOf(fenB, eb.best); x.bestLine = pvToSan(fenB, eb.pv, 6); x.refLine = pvToSan(fenA, ea.pv, 5); x.u = G.moves[p]; x.bestPv = (eb.pv || []).slice(0, 6); x.refPv = (ea.pv || []).slice(0, 6); x.cpB = eb.cp; x.cpA = ea.cp;
    x.moveNo = numberedLine(fenB, [x.san]).split(" ")[0];
    x.bestJobs = eb.best ? Plan.jobsOf(fenB, eb.best) : [];
    const m = new Chess(fenB).move(x.san, { sloppy: true }); const refU = ea.best; const refM = refU ? new Chess(fenA).move({ from: refU.slice(0, 2), to: refU.slice(2, 4), promotion: refU[4] || "q" }) : null;
    const tOpp = refU ? Tech.tagsOf(fenA, refU) : []; const tBest = eb.best ? Tech.tagsOf(fenB, eb.best) : [];
    const pcs = fenB.split(" ")[0].replace(/[^a-zA-Z]/g, ""); const onlyKP = /^[KkPp]+$/.test(pcs);
    const mineP = me === "w" ? pcs.replace(/[a-z]/g, "") : pcs.replace(/[A-Z]/g, ""), hisP = me === "w" ? pcs.replace(/[A-Z]/g, "") : pcs.replace(/[a-z]/g, ""); const lone = hisP.toLowerCase() === "k" && /[qr]/i.test(mineP); // your queen or rook against a bare king
    let motif = null; const ref = x.refLine.length ? numberedLine(fenA, x.refLine) : "";
    if (eb.mate != null && eb.mate > 0 && !(ea.mate != null && ea.mate < 0)) motif = { k: eb.mate === 1 ? "mate1" : "mate2", t: `كان عندك كش مات في ${MOVES(eb.mate)}: ${numberedLine(fenB, x.bestLine)}.` };
    else if (ea.mate != null && ea.mate > 0) motif = { k: ea.mate === 1 ? "mate1" : "mate2", t: `بعد نقلتك عند الخصم كش مات في ${MOVES(ea.mate)}: ${ref}. افحص كشات الخصم قبل كل نقلة.` };
    if (!motif && refU && !new Chess(fenB).in_check()) { // the threat that was already there
      const th = await Engine.analyse(nullFen(fenB), { depth: 12, movetime: 700 }).catch(() => null);
      if (th && th.best === refU && (tOpp.includes("take") || tOpp.includes("fork") || tOpp.includes("mate"))) motif = { k: "threat", t: `الخصم كان يهدد ${sanOf(nullFen(fenB), th.best)} قبل نقلتك، ونقلتك لم تمنعه.` };
    }
    if (!motif && refM) {
      const tag = ["fork", "pin", "skewer", "discovered"].find((k) => tOpp.includes(k));
      const AR = { fork: "سمحت بشوكة", pin: "سمحت بتثبيت", skewer: "سمحت بسيخ", discovered: "سمحت بهجوم مكشوف" };
      if (tag) motif = { k: tag, t: `${AR[tag]}: بعد نقلتك يلعب الخصم ${ref}.` };
      else if (tOpp.includes("take") && refM.captured) motif = { k: "hung", t: `تركت ${N[refM.captured]} على ${refM.to} بلا حماية كافية: الخصم يأخذه (${ref}).` };
    }
    if (!motif && eb.best) {
      const tag = ["fork", "pin", "skewer", "discovered"].find((k) => tBest.includes(k));
      const AR = { fork: "فاتتك شوكة", pin: "فاتك تثبيت", skewer: "فاتك سيخ", discovered: "فاتك هجوم مكشوف" };
      const bm = new Chess(fenB).move(x.bestSan, { sloppy: true });
      if (tag) motif = { k: tag, t: `${AR[tag]}: ${numberedLine(fenB, x.bestLine.slice(0, 3))}.` };
      else if (tBest.includes("take") && bm && bm.captured) motif = { k: "take", t: `فاتتك قطعة معلّقة: ${x.bestSan} يأخذ ${N[bm.captured]} على ${bm.to} بلا ثمن.` };
    }
    if (!motif && onlyKP) motif = { k: "pawns", t: `نهاية بيادق: الأفضل ${numberedLine(fenB, x.bestLine.slice(0, 4))}. الملك أولًا، والمعارضة والمربع يحسمان.` };
    if (!motif && lone) motif = { k: "basic", t: `نهاية الكش بالوزير أو الرخ: الأفضل ${x.bestSan}. صغّر الصندوق، واحذر الخنق.` };
    if (!motif && p < 20 && m) {
      const dev = Facts.development(Facts.grid(new Chess(fenB)), me);
      const why = m.piece === "q" && dev.developed < 2 ? "الوزير خرج قبل تطوير الحصانين والفيلين: قطع الخصم ستطارده." : m.piece === "k" && !m.flags.includes("k") && !m.flags.includes("q") ? "الملك تحرك بلا تبييت فخسر حق التبييت." : m.piece === "n" && "ah".includes(m.to[0]) ? "الحصان على الحافة يسيطر على مربعات أقل." : m.piece === "p" && m.from[0] === "f" ? "بيدق f تحرك مبكرًا ففتح القطر نحو ملكك." : null;
      if (why) motif = { k: "opening", t: `${why} الأفضل كان ${x.bestSan}.` };
    }
    if (!motif) motif = drop >= 20 ? { k: "safety", t: `أقوى رد على نقلتك: ${ref || "—"}. هذا ما يكشفه فحص «ما أقوى رد على نقلتي؟» قبل اللعب.` } : { k: "quiet", t: `نقلة أضعف من ${x.bestSan}. خط Stockfish: ${numberedLine(fenB, x.bestLine.slice(0, 4))}.` };
    x.motif = motif.k; x.text = motif.t; x.lesson = MOTIF_LESSON[motif.k] || "L1-02";
  }
  const mistakes = own.filter((o) => o.raw >= 10); const lessons = {}; for (const x of mistakes) lessons[x.lesson] = (lessons[x.lesson] || 0) + 1;
  const timed = (arr) => { const v = arr.map((o) => o.secs).filter((t) => t != null); return v.length ? Math.round(v.reduce((a, b) => a + b, 0) / v.length) : null; };
  // purposes: how many moves had a job, how many did it, and what each kind of job cost you
  const withJob = own.filter((o) => o.job); const purpose = withJob.length ? { n: own.length, stated: withJob.filter((o) => o.job.j !== "none").length, none: withJob.filter((o) => o.job.j === "none").length, fit: withJob.filter((o) => o.job.ok === true).length, by: {} } : null;
  if (purpose) for (const o of withJob) { const b = (purpose.by[o.job.j] = purpose.by[o.job.j] || { n: 0, drop: 0, bad: 0 }); b.n++; b.drop += o.raw; if (o.raw >= 10) b.bad++; }
  return { acc: own.length ? Math.round(100 * own.filter((o) => o.raw < 5).length / own.length) : null, counts, n: own.length, mistakes, lessons, purpose, secsBad: timed(mistakes), secsOk: timed(own.filter((o) => o.raw < 5)), inacc: own.filter((o) => o.cls === "inacc").map((o) => o.p) };
}
function renderReview(G) {
  const R = G.review; const d = C.lv[1]; const lessonTitle = (id) => { const L = d.lessons.find((x) => x.id === id); return L ? `الدرس ${d.lessons.indexOf(L) + 1}: ${L.title}` : id; };
  const top = Object.entries(R.lessons).sort((a, b) => b[1] - a[1])[0];
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">مراجعة المباراة · أنت ${G.color === "w" ? "بالأبيض" : "بالأسود"} ضد لاعب ${G.rating}</span><h2>${{ win: "فزت", loss: "خسرت", draw: "تعادل" }[G.result] || ""}: ${esc(G.reason)}</h2></div></div>
    <div class="kpis">${[["نقلات جيدة", R.acc == null ? "–" : R.acc + "%"], ["أخطاء فادحة", R.counts.blunder], ["أخطاء", R.counts.mistake], ["غير دقيقة", R.counts.inacc]].map(([a, b]) => `<div class="kpi"><b>${b}</b><span>${a}</span></div>`).join("")}</div>
    ${R.secsBad != null && R.secsOk != null && R.mistakes.length && Math.max(R.secsBad, R.secsOk) >= 3 && Math.abs(R.secsBad - R.secsOk) >= 3 ? `<p class="callout">${R.secsBad < R.secsOk ? `أخطاؤك لُعبت في متوسط ${SECS(R.secsBad)}، وبقية نقلاتك في ${SECS(R.secsOk)}: أغلب الخطأ يأتي من السرعة. قبل النقلة: افحص أقوى رد.` : `أخطاؤك لُعبت في متوسط ${SECS(R.secsBad)}، وبقية نقلاتك في ${SECS(R.secsOk)}: الوقت لم يكن المشكلة، الفحص هو المشكلة.`}</p>` : ""}
    ${top ? `<div class="panel next"><span class="eyebrow">الدرس الذي تحتاجه من هذه المباراة</span><h3>${esc(lessonTitle(top[0]))}</h3><p class="note">يعالج ${cnt(top[1], "خطأً واحدًا", "خطأين", "أخطاء", "خطأً")} من أخطائك في هذه المباراة.</p><div class="row"><button class="btn" data-lesson="${top[0]}">افتح الدرس</button><button class="btn quiet" id="rv-own">تدرّب على أخطاء هذه المباراة (${R.mistakes.length})</button></div></div>`
      : `<div class="panel"><p>لا أخطاء ولا أخطاء فادحة في هذه المباراة عند Stockfish. ${R.counts.inacc ? `${cnt(R.counts.inacc, "نقلة واحدة غير دقيقة", "نقلتان غير دقيقتين", "نقلات غير دقيقة", "نقلة غير دقيقة")} فقط.` : ""}</p></div>`}
    ${R.purpose ? `<div class="panel"><h3>وظائف نقلاتك</h3><p>ذكرت وظيفة لـ${R.purpose.stated} من ${MOVES(R.purpose.n)}، وقامت النقلة بالوظيفة التي قلتها في ${R.purpose.fit}.${R.purpose.none ? ` «لا أعرف»: ${R.purpose.none}. هذه النقلات هي التي تحتاج خطة.` : ""}</p>
      <div class="tbl"><table><thead><tr><th>الوظيفة</th><th>نقلات</th><th>متوسط ما خسرته من 100</th><th>أخطاء</th></tr></thead><tbody>${Object.entries(R.purpose.by).sort((a, b) => b[1].n - a[1].n).map(([k, b]) => `<tr><td>${esc(jobName(k))}</td><td class="num">${b.n}</td><td class="num">${Math.round(b.drop / b.n)}</td><td class="num">${b.bad}</td></tr>`).join("")}</tbody></table></div></div>` : ""}
    ${R.mistakes.length ? `<div class="train keep"><div class="boardwrap"><div class="board" id="rb"></div><div class="row stepper"><button class="btn quiet" data-rs="-1" aria-label="السابقة">→</button><span class="note" id="rst"></span><button class="btn quiet" data-rs="1" aria-label="التالية">←</button></div></div>
      <div class="panel side"><div class="mlist">${R.mistakes.map((x, i) => `<button class="chip-mv m-${x.cls}" data-m="${i}"><bdi class="mv">${esc(x.moveNo)} ${esc(x.san)}</bdi></button>`).join("")}</div><div id="rd"></div></div></div>` : ""}`;
  $("#l-back").onclick = home;
  for (const b of document.querySelectorAll("[data-lesson]")) b.onclick = () => openLesson(b.dataset.lesson);
  const ro = $("#rv-own"); if (ro) ro.onclick = () => practiseOwn(G);
  if (!R.mistakes.length) return;
  const board = Board($("#rb"), { interactive: false, orient: G.color });
  let line = [], fens = [], k = 0;
  const step = () => { board.update({ fen: fens[k], last: k ? line[k - 1].u : null, arrows: k ? [{ from: line[k - 1].u.slice(0, 2), to: line[k - 1].u.slice(2, 4), color: line[k - 1].c }] : line.arrows0 }); $("#rst").innerHTML = k ? mv(line[k - 1].s) : "الموقف قبل نقلتك"; };
  for (const b of document.querySelectorAll("[data-rs]")) b.onclick = () => { k = Math.max(0, Math.min(fens.length - 1, k + +b.dataset.rs)); step(); };
  const show = (i) => {
    const x = R.mistakes[i]; for (const b of document.querySelectorAll("[data-m]")) b.classList.toggle("on", +b.dataset.m === i);
    const mk = (fen, sans, c) => { const g = new Chess(fen); const out = []; for (const s of sans) { const m = g.move(s, { sloppy: true }); if (!m) break; out.push({ u: m.from + m.to, s: m.san, c, fen: g.fen() }); } return out; };
    const yours = mk(x.fen, [x.san, ...x.refLine.slice(0, 4)], "bad"); const best = mk(x.fen, x.bestLine.slice(0, 5), "good");
    const pick = (arr) => { line = arr; line.arrows0 = [{ from: x.bestUci.slice(0, 2), to: x.bestUci.slice(2, 4), color: "good" }, { from: yours[0].u.slice(0, 2), to: yours[0].u.slice(2, 4), color: "bad" }]; fens = [x.fen, ...arr.map((a) => a.fen)]; k = 0; step(); };
    $("#rd").innerHTML = `<p><b><bdi class="mv">${esc(x.moveNo)} ${esc(x.san)}</bdi></b> <span class="pill-c m-${x.cls}">${CLS_AR[x.cls]}</span> <span class="note">خفّضت فرصك ${x.drop} ${x.drop >= 3 && x.drop <= 10 ? "نقاط" : "نقطة"} من 100${x.secs != null ? ` · فكّرت ${x.secs < 1 ? "أقل من ثانية" : SECS(x.secs)}` : ""}</span></p>
      <p>${fmtText(x.text)}</p><p class="note">الأفضل: <bdi class="mv">${esc(numberedLine(x.fen, x.bestLine.slice(0, 5)))}</bdi></p>
      ${x.job || (x.bestJobs && x.bestJobs.length) ? `<p class="note">${x.job ? `قلت إن وظيفة نقلتك «${esc(jobName(x.job.j))}»${x.job.ok === true ? " وقامت بها" : x.job.ok === false ? " ولم تقم بها" : ""}. ` : ""}${x.bestJobs && x.bestJobs.length ? `وظيفة النقلة الأفضل: ${x.bestJobs.map((k) => `«${esc(jobName(k))}»`).join(" و")}.` : ""}</p>` : ""}
      ${x.u && typeof Why !== "undefined" ? (() => { try { const L = C.lessons && C.lessons[x.lesson]; return Why.html(Why.mistake({ fen: x.fen, uci: x.u, refPv: x.refPv || [], aCp: x.cpA, bestPv: x.bestPv || [], bCp: x.cpB, rule: L ? L.rule : "", ruleTitle: L ? lessonTitle(x.lesson) : "" })); } catch (e) { return ""; } })() : ""}
      <div class="row"><button class="btn quiet" id="r-y">شاهد نقلتك والرد</button><button class="btn quiet" id="r-b">شاهد الأفضل</button></div>
      <div class="row"><button class="btn" data-lesson="${x.lesson}">${esc(lessonTitle(x.lesson))}</button></div>`;
    $("#r-y").onclick = () => pick(yours); $("#r-b").onclick = () => pick(best);
    for (const b of $("#rd").querySelectorAll("[data-lesson]")) b.onclick = () => openLesson(b.dataset.lesson);
    pick(yours); k = 0; step();
  };
  for (const b of document.querySelectorAll("[data-m]")) b.onclick = () => show(+b.dataset.m);
  show(0);
}
function practiseOwn(G) {
  const items = G.review.mistakes.map((x) => C.index[`g:${G.id}:${x.ply}`]).filter(Boolean); setRoute("game-practise");
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ المراجعة</button><div><span class="eyebrow">أخطاؤك أنت</span><h2>جد النقلة الأفضل حيث أخطأت</h2><p class="note">Stockfish يحكم: نقلة قريبة من الأفضل تكفي.</p></div></div><div id="po"></div>`;
  $("#l-back").onclick = () => gameReview(G.id);
  runSet($("#po"), items, { title: "من مباراتك", ladder: true, onItem: (x, r) => { reviewCard(x.i, r.ok); csSave(); }, onStop: () => gameReview(G.id),
    onEnd: (res) => { $("#po").innerHTML = `<div class="panel"><h3>انتهى</h3><p>${res.filter((r) => r.ok).length} من ${res.length} صحيحة من المحاولة الأولى. هذه المواقف تعود في المراجعة.</p><div class="row"><button class="btn" id="po-h">الأكاديمية</button></div></div>`; $("#po-h").onclick = home; } });
}

/* ---------- on the home page ---------- */
function gamesHomeHtml() {
  const S = GS(); const d = C.lv[1]; const recent = S.last.slice(-5).reverse();
  const agg = {}; for (const s of S.last.slice(-10)) for (const [k, v] of Object.entries(s.lessons || {})) agg[k] = (agg[k] || 0) + v;
  const rows = Object.entries(agg).sort((a, b) => b[1] - a[1]); const max = rows.length ? rows[0][1] : 1;
  return `<section><h3 class="sect">مبارياتك</h3><div class="cols">
    <div class="panel"><h3>آخر المباريات</h3>${recent.length ? `<div class="tbl"><table><thead><tr><th>اللون</th><th>الخصم</th><th>النتيجة</th><th>أخطاء فادحة</th><th>أخطاء</th><th></th></tr></thead><tbody>${recent.map((s) => `<tr><td>${s.color === "w" ? "أبيض" : "أسود"}</td><td class="num">${s.rating}</td><td>${{ win: "فوز", loss: "خسارة", draw: "تعادل" }[s.result]}</td><td class="num">${s.blunders ?? "–"}</td><td class="num">${s.mistakes ?? "–"}</td><td><button class="btn quiet" data-gr="${s.id}">${s.lessons ? "المراجعة" : "راجع الآن"}</button></td></tr>`).join("")}</tbody></table></div>` : `<p class="note">لم تلعب مباراة في المنهج بعد. المباراة هي المكان الذي تطبّق فيه الدروس.</p>`}
      <div class="row"><button class="btn" id="go-game2">${S.open ? "أكمل مباراتك" : "العب مباراة"}</button></div></div>
    <div class="panel"><h3>أخطاؤك في المباريات حسب الدرس</h3>${rows.length ? `<p class="note">من آخر ${cnt(Math.min(10, S.last.length), "مباراة واحدة", "مباراتين", "مباريات", "مباراة")}. الدرس الأطول هنا هو ما تحتاجه أكثر.</p><div class="bars">${rows.map(([id, n]) => { const L = d.lessons.find((x) => x.id === id); return `<button class="bar" data-lesson="${id}"><span>${esc(L ? `${d.lessons.indexOf(L) + 1}. ${L.title}` : id)}</span><i style="width:${Math.max(8, Math.round(100 * n / max))}%"></i><b>${n}</b></button>`; }).join("")}</div>` : `<p class="note">بعد أول مباراة تُراجعها، يظهر هنا أي الدروس تعالج أخطاءك.</p>`}</div>
  </div></section>`;
}
function wireGamesHome(el) {
  for (const b of el.querySelectorAll("[data-gr]")) b.onclick = () => gameReview(b.dataset.gr);
  for (const b of el.querySelectorAll(".bar[data-lesson]")) b.onclick = () => openLesson(b.dataset.lesson);
  const g2 = $("#go-game2", el); if (g2) g2.onclick = openGame;
}
const gameMistakesFor = (lessonId) => { let n = 0; for (const s of GS().last.slice(-10)) n += (s.lessons || {})[lessonId] || 0; return n; };
