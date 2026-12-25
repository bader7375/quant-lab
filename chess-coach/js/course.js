"use strict";
/* الطريق إلى أستاذ كبير (the Grandmaster Path): the course. COURSE.md has the design and its sources.
   Levels -> lessons. Every lesson: افهم (concept + guided positions you solve first), تدرّب (a workbook of real positions
   with the hint ladder), أثبت (a test without hints: 5 on the theme + 3 from earlier lessons; 6/8 and 4/5 pass).
   Missed positions become SM-2 review cards; each level has a Woodpecker set solved in timed cycles and a final exam.
   State: one db doc "course/state". Content: data/course/syllabus.json and data/course/L<n>.json (tools/course). */
/* Arabic counts: 1 موقف واحد، 2 موقفان، 3-10 مواقف، 11+ موقفًا */
const cnt = (n, one, two, few, many) => (n === 1 ? one : n === 2 ? two : n >= 3 && n <= 10 ? `${n} ${few}` : `${n} ${many}`);
const POS = (n) => cnt(n, "موقف واحد", "موقفان", "مواقف", "موقفًا");
const MOVES = (n) => cnt(n, "نقلة واحدة", "نقلتين", "نقلات", "نقلة");
const SQS = (n) => cnt(n, "مربع واحد", "مربعان", "مربعات", "مربعًا");
const TRACKS = { T: "التكتيك", C: "الحساب والتفكير", S: "الاستراتيجية", E: "النهايات", O: "الافتتاح" };
const C = { syl: null, lv: {}, index: {}, lessons: {}, lessonOf: {} };
/* levels: a level opens when the previous level's exam is passed (the exam can be taken any time, as a test-out) */
const levelOfId = (id) => +((String(id).match(/^L(\d+)-/) || [])[1] || 1);
const builtLevel = (n) => !!(C.syl && C.syl.levels[n - 1] && C.syl.levels[n - 1].built);
const unlockedLevel = (n) => n === 1 || !!CS.passedLevels[n - 1];
function curLevel() { let n = CS.level || 1; while (n > 1 && !(builtLevel(n) && unlockedLevel(n))) n--; return n; }
const toLevel = (n) => { CS.level = n; csSave(); home(); };
let CS = null;
const CS0 = () => ({ v: 1, started: now(), lessons: {}, cards: {}, wood: {}, exam: {}, passedLevels: {} });
const csSave = () => { CS.t = now(); Store.set("course/state", CS); };
async function fetchJSON(p) { const r = await fetch(p); if (!r.ok) throw new Error(p); return r.json(); }
async function levelData(n) {
  if (!C.lv[n]) {
    const d = await fetchJSON(`data/course/L${n}.json`); C.lv[n] = d; const all = [...d.woodpecker, ...d.exam];
    for (const L of d.lessons) { all.push(...L.work, ...L.test); C.lessons[L.id] = L; for (const x of [...L.work, ...L.test]) C.lessonOf[x.i] = L.id; }
    for (const x of d.exam) if (x.lesson) C.lessonOf[x.i] = x.lesson;
    for (const x of all) C.index[x.i] = x;
  }
  return C.lv[n];
}
const LS = (id) => (CS.lessons[id] = CS.lessons[id] || { learned: null, work: { done: [], first: [] }, tests: [], passed: null });
const lessonDone = (id) => !!(CS.lessons[id] && CS.lessons[id].passed);
/* workbook progress counts the lesson's current positions only (a position replaced later is not counted as done) */
const workDone = (L, s) => L.work.filter((x) => s.work.done.includes(x.i)).length;
const workFirst = (L, s) => L.work.filter((x) => s.work.first.includes(x.i)).length;
const dueCards = () => Object.entries(CS.cards).filter(([, c]) => (c.due ?? 0) <= now()).map(([id]) => id).filter((id) => C.index[id]);
function addCard(x, lesson) { if (x.kind === "basic") return; const c = CS.cards[x.i] || { lesson }; sm2(c, 1); c.due = now() + 10 * 60000; CS.cards[x.i] = c; }
function reviewCard(id, ok) { const c = CS.cards[id]; if (!c) return; sm2(c, ok ? 4 : 1); if (!ok) c.due = now() + 10 * 60000; }

/* ---------- items ---------- */
function asItem(x) {
  if (x.kind === "puzzle") return puzzleItem(x);
  if (x.kind === "pos") {
    const it = { kind: "pos", id: x.i, fen: x.f, rating: x.r || 1200, themes: [], skill: "strategy", note: x.own ? `في مباراتك لعبت هنا ${x.own}.` : x.x ? `في المباراة الأصلية لُعبت هنا ${x.x}.` : x.san ? `لعب الأستاذ هنا ${x.san}.` : null };
    if (x.ok) { /* answers proved exactly (king and pawn): only these moves are right, whatever a short search says */
      const us = x.ok.map((san) => { const g = new Chess(x.f); const m = g.move(san, { sloppy: true }); return m ? m.from + m.to + (m.promotion || "") : null; }).filter(Boolean);
      if (us.length) { it.sol = [us[0]]; it.only = us; }
    }
    return it;
  }
  return { kind: "basic", id: x.i, basic: x.basic };
}
function contextOf(x) {
  if (x.kind === "pos" && x.own) return `<p class="note">من مباراتك: لعبت هنا <bdi class="mv">${esc(x.own)}</bdi> وكانت خطأ. جد نقلة أفضل.</p>`;
  if (x.kind === "pos" && x.x) return `<p class="note">موقف من مباراة حقيقية: لاعب لعب هنا <bdi class="mv">${esc(x.x)}</bdi> وخسر مادة. جد نقلة آمنة وجيدة.</p>`;
  if (x.kind === "pos" && x.pool === "l2-breaks") return `<p class="note">من مباراة ${esc(x.w)} ضد ${esc(x.bl)} (${esc(x.y)}). ابحث عن دفعة بيدق تفتح خطًّا لقطعك.</p>`;
  if (x.kind === "pos" && x.pool === "l2-weak") return `<p class="note">من مباراة ${esc(x.w)} ضد ${esc(x.bl)} (${esc(x.y)}). للخصم بيدق ضعيف${x.target ? ` على <bdi>${esc(x.target)}</bdi>` : ""}: جد نقلة تزيد الضغط عليه.</p>`;
  if (x.kind === "pos" && x.pool === "kpk") return `<p class="note">ملك وبيدق: النتيجة الصحيحة ${x.result === "draw" ? "تعادل" : "فوز الأبيض"}، ونقلة واحدة فقط تحققها (محسوبة بالتحليل الكامل). جدها.</p>`;
  if (x.kind === "pos" && x.w) return `<p class="note">من مباراة ${esc(x.w)} ضد ${esc(x.bl)} (${esc(x.y)}). لا تكتيك هنا: جد نقلة تحسّن موقعك.</p>`;
  if (x.kind === "pos" && x.result) return `<p class="note">ملك وبيدق: النتيجة الصحيحة ${x.result === "draw" ? "تعادل" : "فوز الأبيض"}. جد النقلة التي تحققها.</p>`;
  if (x.kind === "pos" && x.pool === "ch02-punish") return `<p class="note">موقف من مباراة حقيقية: الخصم أخطأ في نقلته الأخيرة. ماذا ترك بلا حماية؟ عاقبه.</p>`;
  if (x.kind === "pos" && x.pool === "ch01-opening") return `<p class="note">افتتاح من مباراة حقيقية: جد نقلة تطوّر قطعة، أو تسيطر على المركز، أو تؤمّن ملكك، دون أن تترك شيئًا بلا حماية.</p>`;
  if (x.kind === "pos") return `<p class="note">جد نقلة جيدة (Stockfish يحكم).</p>`;
  return "";
}

/* The lesson whose rule explains a position: its own lesson; for a mixed set (Woodpecker), the lesson of its idea. */
const THEME_LESSON = [["smotheredMate", "L2-07"], ["anastasiaMate", "L2-07"], ["hookMate", "L2-07"], ["arabianMate", "L2-07"], ["deflection", "L2-01"], ["attraction", "L2-02"],
  ["capturingDefender", "L2-03"], ["interference", "L2-04"], ["clearance", "L2-04"], ["intermezzo", "L2-05"], ["trappedPiece", "L2-06"], ["mateIn3", "L2-08"],
  ["mateIn1", "L1-07"], ["backRankMate", "L1-07"], ["mateIn2", "L1-12"], ["doubleCheck", "L1-06"], ["discoveredAttack", "L1-06"], ["skewer", "L1-05"], ["xRayAttack", "L1-05"],
  ["pin", "L1-04"], ["fork", "L1-03"], ["hangingPiece", "L1-01"], ["pawnEndgame", "L1-09"]];
function lessonOfItem(x) {
  const id = C.lessonOf[x.i] || x.lesson; if (id && C.lessons[id]) return C.lessons[id];
  for (const [t, l] of THEME_LESSON) if ((x.t || []).includes(t) && C.lessons[l]) return C.lessons[l];
  return null;
}
function whyOf(x) {
  const L = lessonOfItem(x); if (!L) return {};
  const lv = levelOfId(L.id); const d = C.lv[lv]; const n = d ? d.lessons.indexOf(L) + 1 : 0;
  return { rule: L.rule, title: `المستوى ${lv}، الدرس ${n}: ${L.title}` };
}

/* Bring the exercise into view when its board is not fully on screen (phones: the page header takes the first screen). */
function fitView(root) { const bd = root.querySelector(".board"); if (!bd) return; const r = bd.getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight) root.scrollIntoView?.({ block: "start" }); }

/* A set of positions one after another (workbook, test, review, Woodpecker, exam).
   o: {title, ladder, offset, total, onItem, onEnd, onStop}; offset/total number a set resumed part-way. */
function runSet(root, items, o) {
  let k = 0; const res = []; const off = o.offset || 0; const total = o.total || items.length;
  const next = () => {
    if (k >= items.length) return o.onEnd(res);
    const x = items[k]; const it = asItem(x); const t0 = now();
    const label = `<div class="qtop"><div class="row" style="justify-content:space-between"><span class="eyebrow">${esc(o.title)} · ${off + k + 1} من ${total}</span><button class="btn quiet" data-stop>إيقاف</button></div>${o.ladder === false ? `<p class="note">بلا تلميحات: المحاولة الأولى هي المحسوبة.</p>` : ""}${contextOf(x)}</div>`;
    const done = (R) => { const r = { id: x.i, ok: !!R.correct, secs: Math.round((now() - t0) / 1000) }; if (!r.ok && R.wrongUci) { r.u = R.wrongUci; if (R.wrongStep) r.st = R.wrongStep; } if (R.rows) ROWS[x.i] = R.rows; res.push(r); if (o.onItem) o.onItem(x, r); k++; next(); };
    if (it.kind === "basic") BasicMate(root, it, { labelHtml: label, help: o.ladder !== false, onDone: done });
    else Solver(root, it, { askConf: false, ladder: o.ladder !== false, labelHtml: label, why: () => whyOf(x), onDone: done });
    const s = $("[data-stop]", root); if (s) s.onclick = () => (o.onStop ? o.onStop(res) : home());
    fitView(root);
  };
  next();
}

/* ---------- your mistakes, row by row (end of a test or an exam) ---------- */
const ROWS = {}; // position id -> the rows of its last wrong move (this visit)
async function rowsForResult(x, r) {
  if (ROWS[x.i]) return ROWS[x.i];
  const it = asItem(x); if (it.kind === "basic" || !r.u) return null;
  let fen = it.fen; const step = r.st || 0; if (it.sol && step) { const g = new Chess(fen); for (const u of it.sol.slice(0, step)) uciMove(g, u); fen = g.fen(); }
  const j = await judgeMove(fen, r.u, { expected: it.sol ? it.sol[step] : null, only: step === 0 && it.only ? it.only : null });
  let bestPv = it.sol ? it.sol.slice(step) : [], bCp = j.base ? j.base.cp : null;
  if (!it.sol) { const b = j.base || await Engine.analyse(fen, { depth: 16, movetime: 1500 }); bestPv = (b.lines[0] && b.lines[0].pv) || [b.best]; bCp = b.cp; }
  const w = whyOf(x); ROWS[x.i] = Why.mistake({ fen, uci: r.u, refPv: j.refPv || [], aCp: j.aCp, bestPv, bCp, rule: w.rule || "", ruleTitle: w.title || "" });
  return ROWS[x.i];
}
function mistakesPanel(el, res) {
  const bad = res.filter((r) => !r.ok && C.index[r.id] && C.index[r.id].kind !== "basic");
  if (!bad.length || typeof Why === "undefined") { el.innerHTML = ""; return; }
  el.innerHTML = `<div class="panel mpanel"><h3>أخطاؤك سطرًا سطرًا</h3><p class="note">${POS(bad.length)}. لكل موقف: نقلتك وما فعلته، ثم رد الخصم والنتيجة، ثم الأفضل ولماذا، ثم القاعدة. انقر أي سطر لترى النقلة على الرقعة.</p>
    <div class="mcards">${bad.map((r, i) => `<div class="mcard" data-mi="${i}"><div class="mhead"><span class="eyebrow">الموقف ${res.indexOf(r) + 1}</span></div><div class="mbody"><div class="mboard board"></div><div class="mrows"><p class="note">Stockfish يحلل...</p></div></div></div>`).join("")}</div></div>`;
  (async () => {
    for (let i = 0; i < bad.length; i++) {
      const r = bad[i]; const x = C.index[r.id]; const card = el.querySelector(`[data-mi="${i}"]`); if (!card || !document.body.contains(el)) return;
      const rows = await rowsForResult(x, r).catch(() => null); const box = card.querySelector(".mrows");
      const f0 = rows && rows[0] ? rows[0].fen : x.f; const me = sideOf(f0);
      const best = rows && rows.find((y) => y.k === "best");
      const bd = Board(card.querySelector(".mboard"), { fen: f0, orient: me, interactive: false, arrows: [r.u ? { from: r.u.slice(0, 2), to: r.u.slice(2, 4), color: "bad" } : null, best ? { from: best.uci.slice(0, 2), to: best.uci.slice(2, 4), color: "good" } : null].filter(Boolean) });
      if (!rows || !rows.length) { box.innerHTML = `<p class="note">لا شرح لهذا الموقف.</p>`; continue; }
      box.innerHTML = Why.html(rows, { title: "" }) + `<p class="note mlegend"><span class="lg bad"></span>نقلتك <span class="lg good"></span>الأفضل</p>`;
      for (const li of box.querySelectorAll("[data-wfen]")) li.onclick = () => {
        const f = li.dataset.wfen, u = li.dataset.wuci; const a = fenAfter(f, u); if (!a) return;
        for (const y of box.querySelectorAll(".won")) y.classList.remove("won"); li.classList.add("won");
        bd.update({ fen: a, last: u, arrows: [{ from: u.slice(0, 2), to: u.slice(2, 4), color: li.dataset.wt === "good" ? "good" : "bad" }] });
      };
    }
  })();
}

/* ---------- mating with queen or rook, played against Stockfish's defence ---------- */
function randomBasic(kind) {
  const F = "abcdefgh"; const rnd = () => F[Math.floor(Math.random() * 8)] + (1 + Math.floor(Math.random() * 8));
  for (let i = 0; i < 500; i++) {
    const wk = rnd(), pc = rnd(), bk = rnd(); if (new Set([wk, pc, bk]).size < 3) continue;
    if (Math.abs(wk.charCodeAt(0) - bk.charCodeAt(0)) <= 1 && Math.abs(+wk[1] - +bk[1]) <= 1) continue;
    const g = new Chess(); g.clear(); g.put({ type: "k", color: "w" }, wk); g.put({ type: kind === "kqk" ? "q" : "r", color: "w" }, pc); g.put({ type: "k", color: "b" }, bk);
    const fw = g.fen().replace(/ [wb] .*$/, " w - - 0 1"); const fb = fw.replace(" w ", " b ");
    const b = new Chess(fb); if (b.in_check() || b.moves().length < 3) continue;
    const kc = Math.abs(bk.charCodeAt(0) - 100.5) + Math.abs(+bk[1] - 4.5); if (kc > 4) continue; // the lone king starts near the centre
    return fw;
  }
  return kind === "kqk" ? "8/8/8/3k4/8/8/8/3QK3 w - - 0 1" : "8/8/8/3k4/8/8/8/R3K3 w - - 0 1";
}
/* The lone king's box: the squares it can reach without stepping on a square White controls
   (White's lines go through the king's own square). Shrinking it every move is the whole technique. */
function kingBox(fen) {
  const G = Facts.grid(new Chess(fen)); const bk = Object.keys(G).find((s) => G[s].type === "k" && G[s].color === "b"); if (!bk) return [];
  delete G[bk]; const F = "abcdefgh"; const seen = new Set([bk]); const q = [bk];
  while (q.length) {
    const s = q.shift(); const f = F.indexOf(s[0]), r = +s[1];
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const ff = f + a, rr = r + b; if ((!a && !b) || ff < 0 || ff > 7 || rr < 1 || rr > 8) continue;
      const t = F[ff] + rr; if (seen.has(t) || G[t] || Facts.attackers(G, t, "w").length) continue; seen.add(t); q.push(t);
    }
  }
  return [...seen];
}
async function BasicMate(root, item, { labelHtml = "", help = false, onDone }) {
  root.innerHTML = `<div class="train"><div class="boardwrap"><div class="boardcap"><span class="turn"><i class="w"></i>أنت بالأبيض</span><span class="note" id="bm-n"></span></div><div class="board"></div><p class="note" id="bm-box" hidden></p></div>
    <div class="panel side">${labelHtml}<p class="prompt" id="bm-p">أجهّز الموقف...</p><div class="done"></div></div></div>`;
  const board = Board($(".board", root), { interactive: false });
  /* start positions with the exact distance to mate (retrograde analysis, tools/course/kxk.mjs); Stockfish alone
     often reports a longer mate than the shortest one, so its number is not used as "the fastest path" */
  if (!C.basic) C.basic = await fetchJSON("data/course/basic.json").catch(() => ({}));
  const list = C.basic[item.basic] || []; const pick = list.length ? list[Math.floor(Math.random() * list.length)] : null;
  const fen0 = pick ? pick.f : randomBasic(item.basic); const d = pick ? pick.dtm : item.basic === "kqk" ? 10 : 16; const g = new Chess(fen0); const t0 = now();
  if (!document.body.contains(root)) return;
  board.update({ fen: fen0, orient: "w" });
  /* room for a sound human technique: the box method is slower than the shortest path, the rook's most of all
     (a heuristic "box" player needed up to 7 extra moves with the queen; the rook method needs more). Still inside the 50-move rule. */
  const limit = d + (item.basic === "kqk" ? 8 : 16); let n = 0; const R = { correct: false };
  const pc = item.basic === "kqk" ? "الوزير" : "الرخ";
  $("#bm-p", root).innerHTML = `اكسب بالكش مات في <b>${MOVES(limit)}</b> أو أقل${pick ? ` (أقصر طريق مع أفضل دفاع: ${MOVES(d)})` : ""}. Stockfish يدافع عن الملك الأسود. احذر الخنق، ولا تترك ${pc} قرب الملك الأسود دون حماية.`;
  const count = () => { $("#bm-n", root).textContent = `نقلاتك ${n} من ${limit}`; }; count();
  let prevBox = null;
  const showBox = () => {
    if (!help) return; const box = kingBox(g.fen()); const marks = {}; for (const s of box) marks[s] = "vbox";
    board.update({ marks }); const el = $("#bm-box", root); el.hidden = false;
    el.innerHTML = `المربعات الملوّنة صندوق الملك الأسود: ${SQS(box.length)}${prevBox != null && box.length < prevBox ? ` (كان ${prevBox}). صغّرته: ممتاز.` : prevBox != null && box.length > prevBox ? ` (كان ${prevBox}). نقلتك أعطته مساحة.` : "."} صغّره في كل نقلة.`;
    prevBox = box.length;
  };
  showBox();
  const end = (ok, msg) => { R.correct = ok; R.seconds = Math.round((now() - t0) / 1000); board.update({ interactive: false, marks: {} });
    $(".done", root).innerHTML = `<div class="callout ${ok ? "good" : "bad"}"><b>${esc(msg)}</b></div><div class="row"><button class="btn" data-next>التالي</button></div>`; $("[data-next]", root).onclick = () => onDone(R); };
  board.update({ interactive: true, onMove: async (m) => {
    board.update({ interactive: false }); g.move(m.san, { sloppy: true }); n++; count();
    if (g.in_checkmate()) return end(n <= limit, n > limit ? `كش مات، لكن في ${MOVES(n)} (الحد ${MOVES(limit)}).`
      : !pick ? `كش مات في ${MOVES(n)}.` : n <= d ? `كش مات في ${MOVES(n)}: بأقصر طريق${n < d ? " (الدفاع لم يكن الأفضل)" : ""}. ممتاز.` : `كش مات في ${MOVES(n)}. أقصر طريق مع أفضل دفاع: ${MOVES(d)}.`);
    if (g.in_stalemate()) return end(false, "خنق: الملك الأسود ليس في كش ولا مربع له. تعادل.");
    if (n >= limit) return end(false, `تجاوزت ${MOVES(limit)} دون كش مات. صغّر الصندوق أسرع.`);
    const r = await Engine.analyse(g.fen(), { depth: 12, movetime: 350 }); if (!document.body.contains(root)) return;
    if (r.best) uciMove(g, r.best); board.update({ fen: g.fen(), last: r.best, interactive: !g.insufficient_material() });
    if (g.insufficient_material()) return end(false, `الملك الأسود أخذ ${pc}: تعادل. أبقِ قطعتك بعيدة عنه أو محمية.`);
    showBox();
  } });
}

/* ---------- a guided lesson position: try first, then the explanation and the line ---------- */
function Guide(root, L, { onDone }) {
  let k = 0;
  const show = () => {
    if (k >= L.steps.length) return onDone();
    const st = L.steps[k]; const g = new Chess(st.fen); const me = g.turn(); let fails = 0, solved = false;
    root.innerHTML = `<div class="train"><div class="boardwrap"><div class="boardcap"><span class="turn"><i class="${me}"></i>الدور ${me === "w" ? "للأبيض" : "للأسود"}</span><span class="note">الموقف ${k + 1} من ${L.steps.length}</span></div><div class="board"></div>
      <div class="row stepper" hidden><button class="btn quiet" data-st="-1" aria-label="السابقة">→</button><span class="note sttext"></span><button class="btn quiet" data-st="1" aria-label="التالية">←</button></div></div>
      <div class="panel side"><span class="eyebrow">${st.src !== "built" && /^[0-9A-Za-z]{5}$/.test(st.src) ? "موقف من مباراة حقيقية (Lichess)" : st.src === "master" ? "من مباراة أساتذة" : st.src === "game" ? "من مباراة بين لاعبين بمستواك" : st.src.startsWith("opp") ? "نهاية بيادق" : "موقف الدرس"}</span>
        <p class="prompt"><b>${esc(st.ask)}</b></p><p class="note" id="g-st">حاول أولًا: انقر القطعة ثم المربع.</p><div id="g-fb"></div></div></div>`;
    const board = Board($(".board", root), { fen: st.fen, orient: me, interactive: true, onMove }); fitView(root);
    const fb = $("#g-fb", root), stEl = $("#g-st", root);
    async function judge(m) {
      if (st.ok.includes(m.san)) return true;
      if (st.rule.piece && m.piece !== st.rule.piece) return false;
      if (st.rule.kind === "exact") return false; /* the exact solver proved the listed moves are the only ones */
      const a = await Engine.analyse(st.fen, { depth: 16, movetime: 1500, searchmoves: [m.uci] }); const l = a.lines[0]; if (!l) return false;
      const s = me === "w" ? 1 : -1;
      if (st.rule.kind === "mate") return l.mate != null && l.mate > 0 && l.mate <= st.rule.mate + st.rule.slack;
      if (st.rule.kind === "draw") return s * l.cpWhite >= -50;
      const b = await Engine.analyse(st.fen, { depth: 16, movetime: 1500 }); return s * (b.lines[0].cpWhite - l.cpWhite) <= 30;
    }
    async function onMove(m) {
      if (solved) return; board.update({ interactive: false, fen: m.fenAfter, last: m.uci }); stEl.textContent = "Stockfish يتحقق...";
      const piece = new Chess(st.fen).move(m.san, { sloppy: true }); m.piece = piece && piece.piece;
      if (await judge(m)) return win(m.san);
      fails++; const after = new Chess(st.fen); after.move(m.san, { sloppy: true });
      const a = after.game_over() ? null : await Engine.analyse(after.fen(), { depth: 14, movetime: 1200 });
      const reply = a && a.best ? pvToSan(after.fen(), a.lines[0] ? a.lines[0].pv : [a.best], 3) : [];
      let rows = null; try { if (typeof Why !== "undefined") rows = Why.mistake({ fen: st.fen, uci: m.uci, refPv: a && a.lines[0] ? a.lines[0].pv : [], aCp: a ? a.cp : null }); } catch (e) { rows = null; }
      fb.innerHTML = `<div class="callout bad"><b>${mv(m.san)} ليست الحل.</b>${!rows && reply.length ? ` بعدها يرد الخصم: ${mv(numberedLine(after.fen(), reply))}` : after.in_stalemate() ? " إنها خنق: تعادل." : ""}</div>${rows ? Why.html(rows, { title: "لماذا ليست الحل؟ سطرًا سطرًا" }) : ""}<p class="note"><b>تلميح:</b> ${esc(st.hint)}</p>
        ${fails >= 2 ? `<div class="row"><button class="btn ghost" data-show>أرني الحل</button></div>` : ""}`;
      const sb = $("[data-show]", fb); if (sb) sb.onclick = () => win(null);
      board.update({ fen: st.fen, last: null, interactive: true, onMove }); stEl.textContent = "حاول مرة أخرى.";
    }
    function win(san) {
      solved = true; L._g = L._g || []; L._g[k] = san && !fails;
      const alt = san && new Chess(st.fen).move(st.line[0], { sloppy: true }).san !== san;
      stEl.textContent = "";
      fb.innerHTML = `<div class="callout ${san ? "good" : ""}"><b>${san ? (fails ? "وجدتها." : "صحيح من المحاولة الأولى.") : "الحل:"}</b> ${san && alt ? `${mv(san)} جيدة أيضًا عند Stockfish. حل الدرس: ${mv(st.line[0])}.` : ""}</div>
        <p>${fmtText(st.explain)}</p>${typeof Why !== "undefined" ? Why.lineHtml(st.fen, lineUcis(st.fen, st.line), me) : `<p class="note">الخط: ${mv(numberedLine(st.fen, st.line))}</p>`}<div class="row"><button class="btn" data-next>${k + 1 < L.steps.length ? "الموقف التالي" : "الخلاصة"}</button></div>`;
      // step through the line on the board
      const fens = [st.fen], ucis = []; const h = new Chess(st.fen); for (const s of st.line) { const mm = h.move(s, { sloppy: true }); if (!mm) break; fens.push(h.fen()); ucis.push(mm.from + mm.to); }
      let i = 1; const stp = $(".stepper", root); stp.hidden = false;
      const draw = () => { board.update({ fen: fens[i], last: ucis[i - 1] || null, interactive: false, arrows: i ? [{ from: ucis[i - 1].slice(0, 2), to: ucis[i - 1].slice(2, 4), color: i % 2 ? "good" : "alt" }] : [] }); $(".sttext", root).innerHTML = i ? mv(numberedLine(st.fen, st.line.slice(0, i))) : "الموقف"; };
      for (const b of root.querySelectorAll("[data-st]")) b.onclick = () => { i = Math.max(0, Math.min(fens.length - 1, i + +b.dataset.st)); draw(); };
      for (const li of fb.querySelectorAll(".wline [data-wi]")) li.onclick = () => { i = Math.min(fens.length - 1, +li.dataset.wi + 1); draw(); for (const y of fb.querySelectorAll(".won")) y.classList.remove("won"); li.classList.add("won"); };
      draw(); $("[data-next]", fb).onclick = () => { k++; show(); };
    }
  };
  show();
}
const lineUcis = (fen, sans) => { const g = new Chess(fen); const out = []; for (const s of sans) { const m = g.move(s, { sloppy: true }); if (!m) break; out.push(m.from + m.to + (m.promotion || "")); } return out; };
const fmtText = (t) => esc(t).replace(/([KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](=[QRBN])?[+#]?|O-O(-O)?[+#]?)(?=[\s.،,:)]|$)/g, '<bdi class="mv">$1</bdi>');

/* ---------- views ---------- */
const V = () => $("#v-main");
/* the route is kept in the address without firing hashchange (a re-render would cut a running exercise) */
function setRoute(h) { document.body.dataset.route = h; if (location.hash.slice(1) !== h) { try { history.replaceState(null, "", "#" + h); } catch {} } window.scrollTo?.(0, 0); }
function home() { setRoute("home"); renderHome(); }
function nextStep(d, lv = 1) {
  const due = dueCards().length;
  if (due >= 10) return { k: "review", t: `المراجعة (مستحق الآن: ${POS(due)})`, d: "المواقف التي أخطأت فيها تعود قبل أن تُنسى. ابدأ بها." };
  const L = d.lessons.find((x) => !lessonDone(x.id));
  if (!L) {
    const XR = CS.examRun && CS.examRun[lv] && CS.examRun[lv].res.length ? CS.examRun[lv] : null;
    if (CS.passedLevels[lv]) return builtLevel(lv + 1) ? { k: "level", n: lv + 1, t: `انتقل إلى المستوى ${lv + 1}: ${C.syl.levels[lv].ar}`, d: "اجتزت هذا المستوى، والمستوى التالي مفتوح الآن." } : { k: "done", t: `أنهيت المستوى ${lv}`, d: `المستوى ${lv + 1} قيد الإعداد. حتى ذلك الحين: دورات التكتيك والمراجعة يوميًّا.` };
    return XR ? { k: "exam", n: lv, t: `أكمل اختبار المستوى ${lv} (${XR.res.length} من ${XR.ids.length})`, d: "تقدّمك في الاختبار محفوظ. أكمل من حيث توقفت." } : { k: "exam", n: lv, t: `اختبار المستوى ${lv}`, d: `${POS(d.exam.length)} من كل دروس المستوى. ${Math.ceil(0.8 * d.exam.length)} صحيحة تفتح المستوى التالي.` };
  }
  const s = LS(L.id); const n = d.lessons.indexOf(L) + 1;
  if (!s.learned) return { k: "lesson", L, tab: "learn", t: `الدرس ${n}: ${L.title}`, d: "افهم الفكرة وحلّ المواقف الموجّهة." };
  if (workDone(L, s) < L.work.length) return { k: "lesson", L, tab: "work", t: `الدرس ${n}: التمرين (${workDone(L, s)} من ${L.work.length})`, d: "مواقف حقيقية على الفكرة نفسها، من الأسهل إلى الأصعب." };
  return { k: "lesson", L, tab: "test", t: `الدرس ${n}: الاختبار`, d: "8 مواقف بلا تلميحات. 6 صحيحة تنهي الدرس." };
}
function goStep(ns) {
  if (ns.k === "review") return runReview(); if (ns.k === "exam") return runExam(ns.n); if (ns.k === "level") return toLevel(ns.n); if (ns.k === "lesson") return openLesson(ns.L.id, ns.tab);
}
async function renderHome() {
  const lv = curLevel(); const d = await levelData(lv); const el = V(); const ns = nextStep(d, lv); const LV = C.syl.levels[lv - 1];
  const passed = d.lessons.filter((x) => lessonDone(x.id)).length; const due = dueCards().length; const W = CS.wood[lv]; const XR = CS.examRun && CS.examRun[lv] && CS.examRun[lv].res.length ? CS.examRun[lv] : null;
  el.innerHTML = `
    <section class="chero"><div><span class="eyebrow">${esc(C.syl.title)}</span><h2>المستوى ${lv}: ${esc(LV.ar)}</h2>
      <p class="lead">${esc(LV.focus)}</p></div>
      <div class="meter" role="img" aria-label="الدروس المنجزة ${passed} من ${d.lessons.length}"><b>${passed}<small>/${d.lessons.length}</small></b><span>دروس منجزة</span><i style="width:${Math.round(100 * passed / d.lessons.length)}%"></i></div></section>
    <section class="panel next"><span class="eyebrow">خطوتك التالية</span><h3>${esc(ns.t)}</h3><p class="note">${esc(ns.d)}</p>
      ${ns.k !== "done" ? `<div class="row"><button class="btn big" id="go-next">ابدأ</button></div>` : ""}</section>
    ${planHomeHtml()}
    <section class="panel"><h3>يومك (نحو ساعة)</h3><ol class="plan">
      <li><b>المراجعة</b> <span class="note">${due ? `مستحق الآن: ${POS(due)}` : "لا شيء مستحق الآن"}</span> ${due ? `<button class="btn quiet" id="go-rev">راجع</button>` : ""}</li>
      <li><b>الدرس التالي</b> <span class="note">خطوة واحدة على الأقل: افهم، أو تدرّب، أو أثبت</span></li>
      <li><b>مدرّب الخطة</b> <span class="note">10 مواقف: اختر وظيفة النقلة، ثم العبها</span> <button class="btn quiet" id="go-plan2">ابدأ</button></li>
      <li><b>دورة التكتيك</b> <span class="note">20 موقفًا من مجموعة المستوى الثابتة${W ? ` · الدورة ${W.cycle}، الموقف ${W.pos + 1} من ${d.woodpecker.length}` : ""}</span> <button class="btn quiet" id="go-wood">ابدأ 20</button></li>
      <li><b>مباراة</b> <span class="note">مباراة كاملة كل يوم أو يومين، ثم مراجعة أخطائها: هنا تطبّق ما تعلّمت.</span> <button class="btn quiet" id="go-game">${GS().open ? "أكمل مباراتك" : "العب"}</button></li></ol></section>
    <section><h3 class="sect">دروس المستوى ${lv}</h3><div class="lgrid">${d.lessons.map((L, i) => { const s = CS.lessons[L.id]; const best = bestTest(s);
      const stt = lessonDone(L.id) ? "s-done" : s && s.learned ? "s-part" : "s-new";
      return `<button class="lcard ${stt}" data-l="${L.id}"><span class="lnum">${i + 1}</span><span class="ltr t-${L.track}">${TRACKS[L.track]}</span><b>${esc(L.title)}</b>
        ${gameMistakesFor(L.id) ? `<span class="gbadge">في مبارياتك: ${gameMistakesFor(L.id)}</span>` : ""}<span class="lst">${stt === "s-done" ? `✓ اجتزت الاختبار <bdi>${testScore(best)}</bdi>` : stt === "s-part" ? `تعلّمت · التمرين ${s.work.done.length}/${L.work.length}${best ? ` · أفضل اختبار <bdi>${testScore(best)}</bdi>` : ""}` : "لم تبدأ"}</span></button>`; }).join("")}</div></section>
    ${gamesHomeHtml()}
    <section class="cols">
      <div class="panel"><h3>دورات التكتيك (Woodpecker)</h3><p class="note">${d.woodpecker.length} موقفًا ثابتًا من تكتيكات المستوى. تحلّها كلها، ثم تعيدها في دورة جديدة أسرع. الهدف: الدقة نفسها في نصف الوقت.</p>
        ${W && W.cycles.length ? `<div class="tbl"><table><thead><tr><th>الدورة</th><th>صحيحة</th><th>الوقت</th></tr></thead><tbody>${W.cycles.map((c, i) => `<tr><td class="num">${i + 1}</td><td class="num">${c.ok}/${c.n}</td><td class="num">${Math.round(c.secs / 60)} د</td></tr>`).join("")}</tbody></table></div>` : ""}
        <div class="row"><button class="btn quiet" id="go-wood2">${W ? `أكمل الدورة ${W.cycle}` : "ابدأ الدورة الأولى"}</button></div></div>
      <div class="panel"><h3>اختبار المستوى ${lv}</h3><p class="note">${POS(d.exam.length)} لم تَرَها في الدروس، من كل المستوى، بلا تلميحات. النجاح ${Math.ceil(0.8 * d.exam.length)} من ${d.exam.length} (80%)، ويفتح المستوى التالي.</p>
        ${passed < d.lessons.length && !CS.passedLevels[lv] ? `<p class="note">تعرف هذا المستوى؟ تستطيع أن تختبر نفسك الآن قبل أن تنهي الدروس.</p>` : ""}
        ${(CS.exam[lv] || []).length ? `<p>محاولاتك: ${CS.exam[lv].map((e) => `<bdi>${e.ok}/${e.n}</bdi>${e.pass ? " ✓" : ""}`).join("، ")}</p>` : ""}
        <div class="row"><button class="btn quiet" id="go-exam">${XR ? `أكمل الاختبار (${XR.res.length} من ${XR.ids.length})` : passed < d.lessons.length ? "اختبر نفسك الآن" : "ابدأ الاختبار"}</button>${XR ? `<button class="btn quiet" id="go-exam-new">ابدأ من جديد</button>` : ""}</div></div>
    </section>
    <section><h3 class="sect">المستويات السبعة</h3><div class="levels">${C.syl.levels.map((Lv) => { const open = Lv.built && unlockedLevel(Lv.n);
      const st = CS.passedLevels[Lv.n] ? ["on", "اجتزته"] : open ? ["open", Lv.n === lv ? "الحالي" : "مفتوح"] : Lv.built ? ["next", "مقفل"] : ["next", "قيد الإعداد"];
      return `<details class="lvx ${Lv.n === lv ? "cur" : ""}"><summary><span class="lvn">${Lv.n}</span><b>${esc(Lv.ar)}</b><span class="note">${esc(Lv.rating)}</span><span class="state ${st[0]}">${st[1]}</span></summary>
      <p class="note">${esc(Lv.focus)}</p>${Lv.n === lv ? `<p class="note">${d.lessons.length} درسًا، مفصّلة أعلاه.</p>` : Lv.lessons ? `<ol class="lvl">${Lv.lessons.map(([t, x]) => `<li><span class="ltr t-${t}">${TRACKS[t]}</span> ${esc(x)}</li>`).join("")}</ol>` : ""}
      ${Lv.n !== lv && open ? `<div class="row"><button class="btn" data-lv="${Lv.n}">افتح المستوى ${Lv.n}</button></div>` : Lv.built && !open ? `<p class="note">يُفتح عندما تجتاز اختبار المستوى ${Lv.n - 1}، وتستطيع أن تأخذ ذلك الاختبار في أي وقت.</p>` : ""}</details>`; }).join("")}</div></section>
    <details class="panel method"><summary><b>لماذا هذه الطريقة؟</b></summary><ul class="facts">${C.syl.method.map((m) => `<li>${esc(m)}</li>`).join("")}</ul></details>`;
  const gn = $("#go-next", el); if (gn) gn.onclick = () => goStep(ns);
  const gr = $("#go-rev", el); if (gr) gr.onclick = runReview;
  for (const id of ["#go-wood", "#go-wood2"]) { const b = $(id, el); if (b) b.onclick = () => runWood(lv); }
  const ge = $("#go-exam", el); if (ge) ge.onclick = () => runExam(lv);
  const gx = $("#go-exam-new", el); if (gx) gx.onclick = () => runExam(lv, true);
  for (const b of el.querySelectorAll("[data-lv]")) b.onclick = (e) => { e.preventDefault(); toLevel(+b.dataset.lv); };
  const gg = $("#go-game", el); if (gg) gg.onclick = openGame; wireGamesHome(el); wirePlanHome(el);
  const gp = $("#go-plan2", el); if (gp) gp.onclick = runPlan;
  for (const b of el.querySelectorAll("[data-l]")) b.onclick = () => openLesson(b.dataset.l);
}

/* ---------- a lesson ---------- */
async function openLesson(id, tab) {
  const lv = levelOfId(id); if (!builtLevel(lv)) return home(); const d = await levelData(lv); const L = d.lessons.find((x) => x.id === id); if (!L) return home();
  if (CS.level !== lv) { CS.level = lv; csSave(); }
  const s = LS(id); const n = d.lessons.indexOf(L) + 1; setRoute("lesson-" + id);
  tab = tab || (!s.learned ? "learn" : workDone(L, s) < L.work.length ? "work" : "test");
  const best = bestTest(s);
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ المستوى ${lv}</button>
      <div><span class="eyebrow">المستوى ${lv} · الدرس ${n} من ${d.lessons.length} · <span class="ltr t-${L.track}">${TRACKS[L.track]}</span></span><h2>${esc(L.title)}</h2><p class="note">${esc(L.goal)}</p></div></div>
    <nav class="ltabs" aria-label="خطوات الدرس">
      <button data-tab="learn" class="${tab === "learn" ? "on" : ""}"><i>1</i>افهم ${s.learned ? "✓" : ""}</button>
      <button data-tab="work" class="${tab === "work" ? "on" : ""}"><i>2</i>تدرّب <small>${workDone(L, s)}/${L.work.length}</small></button>
      <button data-tab="test" class="${tab === "test" ? "on" : ""}"><i>3</i>أثبت ${s.passed ? "✓" : best ? `<small>${testScore(best)}</small>` : ""}</button></nav>
    <div id="l-body"></div>`;
  $("#l-back").onclick = home;
  for (const b of document.querySelectorAll("[data-tab]")) b.onclick = () => openLesson(id, b.dataset.tab);
  const body = $("#l-body");
  if (tab === "learn") return learnTab(body, L, s, d);
  if (tab === "work") return workTab(body, L, s, d);
  return testTab(body, L, s, d);
}
function conceptHtml(L, full) {
  return `<div class="panel concept"><p class="callout"><b>لماذا؟</b> ${esc(L.why)}</p>${L.intro.map((p) => `<p>${fmtText(p)}</p>`).join("")}
    ${full ? `<div class="rule"><span class="eyebrow">القاعدة</span><p>${fmtText(L.rule)}</p></div>
    <div class="cols2"><div><h4>كيف تراها</h4><ul class="facts">${L.see.map((x) => `<li>${fmtText(x)}</li>`).join("")}</ul></div>
    <div><h4>أخطاء شائعة</h4><ul class="facts">${L.mistakes.map((x) => `<li>${fmtText(x)}</li>`).join("")}</ul></div></div>` : ""}</div>`;
}
function learnTab(body, L, s, d) {
  body.innerHTML = `<div id="v-box"></div>` + conceptHtml(L, false) + `<div class="row" id="g-row"><button class="btn" id="g-start">المواقف الموجّهة (${L.steps.length})</button>${!s.passed ? `<button class="btn quiet" id="g-skip">أعرف هذا: اختبرني مباشرة</button>` : ""}</div><div id="g-box"></div>`;
  $("#g-skip", body) && ($("#g-skip", body).onclick = () => openLesson(L.id, "test"));
  let player = null;
  /* watch first: the narrated opening of the lesson (if this lesson has one) */
  vidData(levelOfId(L.id)).then((VD) => {
    const V = VD.lessons[L.id]; const vb = $("#v-box", body); if (!V || !vb) return;
    vb.innerHTML = `<div class="panel vcard"><div><span class="eyebrow">شاهد أولًا</span><h3>شرح الدرس (${vidMinutes(V) === 1 ? "دقيقة تقريبًا" : `${vidMinutes(V)} دقائق تقريبًا`})${s.watched ? " ✓" : ""}</h3><p class="note">لوحة تتحرك وصوت يشرح الفكرة على مواقف حقيقية، ثم تحلّ أنت.</p></div><button class="btn big" id="v-go">▶ شاهد الشرح</button></div>`;
    $("#v-go", vb).onclick = () => {
      player = LessonVideo(vb, V, { onEnd: () => { if (!s.watched) { s.watched = now(); csSave(); } }, onSkip: () => { player = null; startGuide(); } });
      $("#v-play", vb).click(); vb.scrollIntoView?.({ block: "start" });
    };
  }).catch(() => {});
  const startGuide = () => {
    if (player) { player.stop(); player = null; } const vb = $("#v-box", body); if (vb) vb.hidden = true;
    const box = $("#g-box", body); body.querySelector(".concept").hidden = true; $("#g-row", body).hidden = true;
    Guide(box, L, { onDone: () => {
      if (!s.learned) { s.learned = now(); csSave(); }
      const first = (L._g || []).filter(Boolean).length;
      box.innerHTML = conceptHtml(L, true) + `<div class="panel"><p>حللت ${first} من ${L.steps.length} من المحاولة الأولى.</p><div class="row"><button class="btn big" id="g-work">إلى التمرين (${L.work.length})</button></div></div>`;
      $("#g-work", box).onclick = () => openLesson(L.id, "work"); box.scrollIntoView?.({ block: "start" });
    } });
  };
  $("#g-start", body).onclick = startGuide;
}
function workTab(body, L, s, d) {
  const left = L.work.filter((x) => !s.work.done.includes(x.i));
  if (!left.length) {
    const first = workFirst(L, s);
    body.innerHTML = conceptHtml(L, true) + `<div class="panel"><h3>أنهيت التمرين</h3><p>صحيحة من المحاولة الأولى: <b>${first} من ${L.work.length}</b>. المواقف التي أخطأت فيها أُضيفت إلى المراجعة.</p>
      <div class="row"><button class="btn big" id="w-test">إلى الاختبار</button><button class="btn quiet" id="w-again">أعد التمرين</button></div></div>`;
    $("#w-test", body).onclick = () => openLesson(L.id, "test");
    $("#w-again", body).onclick = () => { s.work = { done: [], first: [] }; csSave(); openLesson(L.id, "work"); };
    return;
  }
  body.innerHTML = `<div class="panel"><p class="note"><b>القاعدة:</b> ${fmtText(L.rule)}</p></div><div id="w-run"></div>`;
  runSet($("#w-run", body), left, { title: `تمرين: ${L.title}`, ladder: true,
    onItem: (x, r) => { s.work.done.push(x.i); if (r.ok) s.work.first.push(x.i); else addCard(x, L.id); csSave(); },
    onStop: () => openLesson(L.id, "work"), onEnd: () => openLesson(L.id, "work") });
}
/* The lesson test: always 8 positions not met in the workbook. 5 on the theme and 3 from earlier lessons
   (lesson 1: all 8 on the theme). Each attempt takes the positions not seen in earlier attempts first. */
function testPlan(L, s, d) {
  const idx = d.lessons.indexOf(L); const seen = new Set(s.testSeen || []);
  const fresh = (arr) => { const sh = shuffle(arr); return [...sh.filter((x) => !seen.has(x.i)), ...sh.filter((x) => seen.has(x.i))]; };
  const mine = fresh(L.test); const ownN = Math.min(idx > 0 ? 5 : 8, mine.length); const own = mine.slice(0, ownN);
  let basics = own.filter((x) => x.kind === "basic").length; const prev = [];
  for (const x of fresh(d.lessons.slice(0, idx).flatMap((y) => y.test))) {
    if (own.length + prev.length >= 8) break; if (x.kind === "basic") { if (basics >= 1) continue; basics++; } prev.push(x);
  }
  const extra = mine.slice(ownN, ownN + Math.max(0, 8 - own.length - prev.length));
  const themeN = own.length + extra.length; const need = Math.min(4, themeN - 1);
  return { items: shuffle([...own, ...prev, ...extra]), ownIds: new Set([...own, ...extra].map((x) => x.i)), themeN, need, prevN: prev.length };
}
const testScore = (t) => `${t.ok}/${t.n || 8}`;
const bestTest = (s) => (s && s.tests.length ? s.tests.reduce((a, t) => (t.ok / (t.n || 8) > a.ok / (a.n || 8) ? t : a)) : null);
function testTab(body, L, s, d) {
  const last = s.tests[s.tests.length - 1]; const plan0 = testPlan(L, s, d); const N = plan0.items.length;
  body.innerHTML = `<div class="panel"><h3>اختبار الدرس</h3><ul class="facts"><li>${plan0.prevN ? `${POS(N)} لم تَرَها في التمرين: ${plan0.themeN} على فكرة هذا الدرس و${plan0.prevN} من الدروس السابقة.` : `${POS(N)} على فكرة هذا الدرس، لم تَرَها في التمرين.`}</li>
      <li>بلا تلميحات، والمحاولة الأولى هي المحسوبة.</li><li>تنجح بـ ${Math.ceil(0.75 * N)} من ${N}${plan0.prevN ? `، منها ${plan0.need} من ${plan0.themeN} على فكرة الدرس` : ""}.</li></ul>
    ${s.tests.length ? `<p>محاولاتك: ${s.tests.map((t) => `<bdi>${testScore(t)}</bdi>${t.pass ? " ✓" : ""}`).join("، ")}</p>` : ""}
    ${last && !last.pass ? `<p class="note">راجع المواقف التي أخطأت فيها (المراجعة)، ثم أعد الاختبار: كل محاولة تبدأ بمواقف لم تَرَها في المحاولات السابقة.</p>` : ""}
    <div class="row"><button class="btn big" id="t-go">${s.tests.length ? "اختبار جديد" : "ابدأ الاختبار"}</button></div></div><div id="t-run"></div>`;
  $("#t-go", body).onclick = () => {
    const P = testPlan(L, s, d); const idx = d.lessons.indexOf(L);
    s.testSeen = [...new Set([...(s.testSeen || []), ...P.items.filter((x) => P.ownIds.has(x.i)).map((x) => x.i)])]; csSave();
    body.querySelector(".panel").hidden = true;
    runSet($("#t-run", body), P.items, { title: `اختبار: ${L.title}`, ladder: false,
      onItem: (x, r) => { if (!r.ok) addCard(x, L.id); },
      onStop: () => openLesson(L.id, "test"),
      onEnd: (res) => {
        const n = res.length; const ok = res.filter((r) => r.ok).length; const theme = res.filter((r) => r.ok && P.ownIds.has(r.id)).length; const themeN = res.filter((r) => P.ownIds.has(r.id)).length;
        const pass = ok >= Math.ceil(0.75 * n) && theme >= Math.min(4, themeN - 1); s.tests.push({ t: now(), ok, n, theme, themeN, pass }); if (pass && !s.passed) s.passed = now(); csSave();
        const nextL = d.lessons[idx + 1];
        $("#t-run", body).innerHTML = `<div class="panel result ${pass ? "pass" : "fail"}"><h3>${pass ? "اجتزت الدرس" : "لم تجتز بعد"}</h3><p class="big">${ok}/${n}${themeN < n ? ` <span class="note">(فكرة الدرس ${theme}/${themeN})</span>` : ""}</p>
          <p>${pass ? "الفكرة ثابتة عندك الآن. المواقف التي أخطأت فيها ستعود في المراجعة." : "هذا طبيعي: الفكرة تحتاج تكرارًا. حلّ المراجعة، أعد قراءة القاعدة، ثم اختبر من جديد."}</p>
          ${pass ? `<p class="note">الخطوة الأقوى الآن: مباراة تطبّق فيها الفكرة. المراجعة بعدها تربط كل خطأ بدرسه.</p>` : ""}
          <div class="row">${pass && nextL ? `<button class="btn big" id="r-next">الدرس التالي: ${esc(nextL.title)}</button>` : ""}${pass ? `<button class="btn" id="r-game">طبّق في مباراة</button>` : ""}<button class="btn quiet" id="r-home">المستوى ${levelOfId(L.id)}</button>${!pass ? `<button class="btn" id="r-again">اختبار جديد</button>` : ""}</div></div>`;
        $("#t-run", body).insertAdjacentHTML("beforeend", `<div id="t-miss"></div>`); mistakesPanel($("#t-miss", body), res);
        const rn = $("#r-next", body); if (rn) rn.onclick = () => openLesson(nextL.id);
        const rg = $("#r-game", body); if (rg) rg.onclick = openGame;
        $("#r-home", body).onclick = home; const ra = $("#r-again", body); if (ra) ra.onclick = () => openLesson(L.id, "test");
      } });
  };
}

/* ---------- review, Woodpecker, exam ---------- */
function runReview() {
  const ids = shuffle(dueCards()).slice(0, 20); const items = ids.map((id) => C.index[id]).filter(Boolean);
  if (!items.length) return home(); setRoute("review");
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">المراجعة</span><h2>مراجعة: ${POS(items.length)}</h2><p class="note">مواقف أخطأت فيها من قبل. ما تصيبه يبتعد (بعد يوم، ثم 3 أيام، ثم أكثر)، وما تخطئ فيه يعود بعد 10 دقائق.</p></div></div><div id="rv"></div>`;
  $("#l-back").onclick = home;
  runSet($("#rv"), items, { title: "مراجعة", ladder: true, onItem: (x, r) => { reviewCard(x.i, r.ok); csSave(); }, onStop: home,
    onEnd: (res) => { $("#rv").innerHTML = `<div class="panel"><h3>انتهت المراجعة</h3><p>${res.filter((r) => r.ok).length} من ${res.length} صحيحة من المحاولة الأولى.</p><div class="row"><button class="btn" id="rv-h">الأكاديمية</button></div></div>`; $("#rv-h").onclick = home; } });
}
async function runWood(n) {
  const d = await levelData(n); const W = CS.wood[n] = CS.wood[n] || { cycle: 1, pos: 0, cycles: [], cur: { n: 0, ok: 0, secs: 0, start: now() } };
  const items = d.woodpecker.slice(W.pos, W.pos + 20); setRoute("woodpecker");
  const prev = W.cycles[W.cycles.length - 1];
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ المستوى ${n}</button><div><span class="eyebrow">دورات التكتيك (Woodpecker) · المستوى ${n}</span><h2>الدورة ${W.cycle}: المواقف ${W.pos + 1}-${W.pos + items.length} من ${d.woodpecker.length}</h2>
    <p class="note">حلّ بسرعة ودقة: بلا تلميحات، الخطأ يُظهر الحل فورًا. ${prev ? `الدورة السابقة: ${prev.ok}/${prev.n} في ${Math.round(prev.secs / 60)} دقيقة. الهدف الآن: الدقة نفسها في وقت أقل.` : "الدورة الأولى تأخذ وقتًا. الدورات التالية تصبح أسرع."}</p></div></div><div id="wd"></div>`;
  $("#l-back").onclick = home;
  runSet($("#wd"), items, { title: `الدورة ${W.cycle}`, ladder: false,
    onItem: (x, r) => { W.pos++; W.cur.n++; W.cur.secs += r.secs; if (r.ok) W.cur.ok++; else addCard(x, "wood");
      if (W.pos >= d.woodpecker.length) { W.cycles.push({ ...W.cur, end: now() }); W.cycle++; W.pos = 0; W.cur = { n: 0, ok: 0, secs: 0, start: now() }; }
      csSave(); },
    onStop: home, onEnd: (res) => { $("#wd").innerHTML = `<div class="panel"><h3>انتهت الجلسة</h3><p>${res.filter((r) => r.ok).length} من ${res.length} صحيحة، في ${Math.round(res.reduce((a, r) => a + r.secs, 0) / 60)} دقيقة.</p><div class="row"><button class="btn" id="wd-more">20 أخرى</button><button class="btn quiet" id="wd-h">المستوى ${n}</button></div></div>`; $("#wd-more").onclick = () => runWood(n); $("#wd-h").onclick = home; } });
}
/* The level exam. The run (order and answers so far) is saved, so stopping part-way and coming back continues it. */
async function runExam(n, fresh = false) {
  const d = await levelData(n); setRoute("exam"); CS.examRun = CS.examRun || {};
  let run = CS.examRun[n];
  if (fresh || !run || run.res.length >= run.ids.length || !run.ids.every((id) => C.index[id])) { run = CS.examRun[n] = { ids: shuffle(d.exam).map((x) => x.i), res: [], t: now() }; csSave(); }
  const total = run.ids.length; const pass0 = Math.ceil(0.8 * total);
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ المستوى ${n}</button><div><span class="eyebrow">اختبار المستوى ${n}</span><h2>${POS(total)}، بلا تلميحات</h2><p class="note">خذ وقتك في كل موقف. النجاح ${pass0} من ${total}. تستطيع التوقف والعودة: تقدّمك محفوظ.</p></div></div><div id="ex"></div>`;
  $("#l-back").onclick = home;
  const finish = () => {
    const res = run.res; const ok = res.filter((r) => r.ok).length; const pass = ok >= pass0;
    (CS.exam[n] = CS.exam[n] || []).push({ t: now(), ok, n: res.length, pass }); if (pass) CS.passedLevels[n] = now(); delete CS.examRun[n]; csSave();
    const byLesson = {}; for (const r of res) { const x = C.index[r.id]; const L = x && d.lessons.find((y) => y.id === x.lesson); if (L && !r.ok) byLesson[L.title] = (byLesson[L.title] || 0) + 1; }
    const weak = Object.entries(byLesson).sort((p, q) => q[1] - p[1]);
    $("#ex").innerHTML = `<div class="panel result ${pass ? "pass" : "fail"}"><h3>${pass ? `اجتزت المستوى ${n}` : "لم تجتز بعد"}</h3><p class="big">${ok}/${res.length}</p>
      <p>${pass ? (builtLevel(n + 1) ? `مبروك. المستوى ${n + 1} مفتوح الآن.` : "مبروك. المستوى التالي يُفتح عندما تجهز مادته.") : "راجع الدروس التي أخطأت في مواقفها، وأكمل دورات التكتيك، ثم أعد الاختبار."}</p>
      ${weak.length ? `<p class="note">أخطاؤك حسب الدرس: ${weak.map(([t, c]) => `${esc(t)} (${c})`).join("، ")}</p>` : ""}
      <div class="row">${pass && builtLevel(n + 1) ? `<button class="btn big" id="ex-next">إلى المستوى ${n + 1}</button>` : ""}<button class="btn quiet" id="ex-h">المستوى ${n}</button></div></div>`; $("#ex-h").onclick = home;
    $("#ex").insertAdjacentHTML("beforeend", `<div id="ex-miss"></div>`); mistakesPanel($("#ex-miss"), res);
    const xn = $("#ex-next"); if (xn) xn.onclick = () => toLevel(n + 1);
  };
  const left = run.ids.slice(run.res.length).map((id) => C.index[id]);
  if (!left.length) return finish();
  runSet($("#ex"), left, { title: "اختبار المستوى", ladder: false, offset: run.res.length, total,
    onItem: (x, r) => { run.res.push(r); if (!r.ok) addCard(x, "exam"); csSave(); }, onStop: home, onEnd: finish });
}

/* ---------- progress ---------- */
async function renderProgress() {
  const lv = curLevel(); const d = await levelData(lv); const el = V(); setRoute("progress");
  const rows = d.lessons.map((L, i) => { const s = CS.lessons[L.id] || { work: { done: [], first: [] }, tests: [] }; const wAcc = s.work.done.length ? Math.round(100 * s.work.first.length / s.work.done.length) : null; const best = bestTest(s);
    return `<tr><td class="num">${i + 1}</td><td>${esc(L.title)}</td><td>${TRACKS[L.track]}</td><td class="num">${wAcc == null ? "–" : wAcc + "%"}</td><td class="num">${best ? testScore(best) : "–"}</td><td>${s.passed ? "✓" : ""}</td></tr>`; }).join("");
  const W = CS.wood[lv]; const due = dueCards().length; const cards = Object.keys(CS.cards).length;
  el.innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ المستوى ${lv}</button><div><span class="eyebrow">تقدمي</span><h2>المستوى ${lv}</h2></div></div>
    <div class="kpis">${[["دروس منجزة", d.lessons.filter((x) => lessonDone(x.id)).length + "/" + d.lessons.length], ["مواقف في المراجعة", `${cards}`], ["مستحقة الآن", `${due}`], ["دورات التكتيك", W ? `${W.cycles.length} كاملة` : "0"]].map(([a, b]) => `<div class="kpi"><b>${b}</b><span>${a}</span></div>`).join("")}</div>
    <div class="panel"><h3>الدروس</h3><div class="tbl"><table><thead><tr><th>#</th><th>الدرس</th><th>المسار</th><th>التمرين (أول محاولة)</th><th>أفضل اختبار</th><th>اجتزت</th></tr></thead><tbody>${rows}</tbody></table></div></div>
    ${W && W.cycles.length ? `<div class="panel"><h3>دورات التكتيك</h3><div class="tbl"><table><thead><tr><th>الدورة</th><th>صحيحة</th><th>الوقت</th><th>متوسط الموقف</th></tr></thead><tbody>${W.cycles.map((c, i) => `<tr><td class="num">${i + 1}</td><td class="num">${c.ok}/${c.n}</td><td class="num">${Math.round(c.secs / 60)} د</td><td class="num">${Math.round(c.secs / c.n)} ث</td></tr>`).join("")}</tbody></table></div></div>` : ""}`;
  $("#l-back").onclick = home;
}

/* ---------- boot ---------- */
function route() {
  const h = location.hash.slice(1);
  if (h.startsWith("lesson-")) return openLesson(h.slice(7));
  if (h === "progress") return renderProgress();
  if (h === "game") return openGame();
  if (h === "plan") return runPlan();
  if (h === "models") return openModels();
  if (h.startsWith("model-")) return openModel(h.slice(6));
  if (h.startsWith("game-review-")) return gameReview(h.slice(12));
  return renderHome();
}
async function boot() {
  $("#brandimg").src = PIECES.wn;
  const stS = $("#st-store"), stE = $("#st-engine");
  Engine.start().then(() => { stE.textContent = `Stockfish 17.1 (${Engine.kind === "wasm" ? "WASM" : "asm.js"}): جاهز`; stE.className = "chip ok"; })
    .catch(() => { stE.textContent = "Stockfish: تعذّر التشغيل"; stE.className = "chip bad"; });
  await Store.init(); stS.textContent = { db: "تقدمك محفوظ", local: "تقدمك في هذا المتصفح فقط", memory: "تقدمك مؤقت" }[Store.kind]; stS.className = "chip " + (Store.kind === "memory" ? "warn" : "ok");
  C.syl = await fetchJSON("data/course/syllabus.json"); CS = (await Store.get("course/state")) || CS0();
  for (let n = 1; n <= C.syl.levels.length; n++) if (builtLevel(n) && unlockedLevel(n)) await levelData(n); // their review cards need the positions
  for (const [id, it] of Object.entries(CS.mine || {})) C.index[id] = it; // positions from your own games
  for (const b of document.querySelectorAll("#nav button")) b.onclick = () => (b.dataset.view === "progress" ? renderProgress() : home());
  window.addEventListener("hashchange", () => { const h = location.hash.slice(1); if (document.body.dataset.route !== h) { document.body.dataset.route = h; route(); } });
  document.body.dataset.route = location.hash.slice(1); route();
  try { SAMPLE = window.claude ? await window.claude.use("sample") : null; } catch { SAMPLE = null; }
  window.COURSE_DEBUG = { state: () => CS, C, nextStep: () => nextStep(C.lv[curLevel()], curLevel()), curLevel };
}
boot();
