"use strict";
/* خطة لكل نقلة: the part of the course that gives every move a purpose.
   - The thinking method (five steps every move) and the nine jobs a move can do (js/plan.js).
   - The plan trainer: master positions where there is no tactic to find. Read the position, choose the job of your move,
     play it. The checker says whether the move does the job you named, Stockfish says whether it is good, and you see
     what the master played and why. Data: data/course/plan.json (tools/course/build_plan.mjs).
   - Model games move by move: whole master games; before each of your side's moves you choose its job, then guess the
     move; every move of both sides is explained. Data: data/course/models.json (tools/course/build_models.mjs).
   State: CS.plan = {done, n, good, jobOk, jobN, models: {id: {k, pts, max, jobHit, jobN}}}. */
const PLAN = { data: null, models: null };
async function planData() { if (!PLAN.data) PLAN.data = await fetchJSON("data/course/plan.json"); return PLAN.data; }
async function modelData() { if (!PLAN.models) PLAN.models = await fetchJSON("data/course/models.json"); return PLAN.models; }
const PS = () => (CS.plan = CS.plan || { done: [], n: 0, good: 0, jobOk: 0, jobN: 0, models: {} });
const jobName = (k) => (k === "none" ? "لا أعرف" : (Plan.JOB[k] || {}).ar || k);

/* the nine job buttons; onPick(k). unknown: add "لا أعرف" (honest: no purpose) */
function jobPicker(el, { onPick, unknown = false, sel = null } = {}) {
  el.innerHTML = `<div class="jobs" role="group" aria-label="وظيفة النقلة">${Plan.JOBS.map((j) => `<button type="button" class="job ${sel === j.k ? "on" : ""}" data-job="${j.k}">${esc(j.ar)}</button>`).join("")}${unknown ? `<button type="button" class="job none" data-job="none">لا أعرف</button>` : ""}</div><p class="note jobdesc">${sel ? esc((Plan.JOB[sel] || {}).d || "") : "اختر وظيفة واحدة: ماذا ستفعل نقلتك؟"}</p>`;
  for (const b of el.querySelectorAll("[data-job]")) {
    b.onclick = () => { for (const x of el.querySelectorAll("[data-job]")) x.classList.toggle("on", x === b); $(".jobdesc", el).textContent = b.dataset.job === "none" ? "لا بأس: الصراحة أول خطوة. في المراجعة سترى ما كانت وظيفة النقلة الصحيحة." : Plan.JOB[b.dataset.job].d; onPick && onPick(b.dataset.job); };
    b.onmouseenter = () => { if (b.dataset.job !== "none") $(".jobdesc", el).textContent = Plan.JOB[b.dataset.job].d; };
  }
}

/* the five steps, every move */
function methodHtml() {
  return `<ol class="method5">
      <li><b>ماذا يريد الخصم؟</b> انظر إلى نقلته الأخيرة: ماذا تهاجم؟ وما الخطة التي تخدمها؟</li>
      <li><b>هل يوجد تكتيك؟</b> كشاتك وأسرك وتهديداتك، ثم كشاته وأسره. إن وُجد شيء، فهو الأول.</li>
      <li><b>إن لم يوجد: اقرأ الموقف.</b> أي ملك أضعف؟ أين البيادق الضعيفة وأي دفعة تفتح خطًّا لك؟ أي قطعة لك هي الأسوأ؟ أين العمود المفتوح والمربع القوي؟</li>
      <li><b>اختر وظيفة النقلة</b>، واحدة من تسع، ثم ابحث عن النقلة التي تقوم بها.</li>
      <li><b>افحص:</b> ما أقوى رد على نقلتي؟ إن كان سيئًا لي، عُد إلى الخطوة 2.</li></ol>
    <div class="jobgrid">${Plan.JOBS.map((j) => `<div><b>${esc(j.ar)}</b><span>${esc(j.d)}</span></div>`).join("")}</div>
    <p class="note">في الافتتاح أغلب النقلات: طوّر، والمركز، والملك. في وسط اللعب: الخطة تأتي من البيادق والقطعة الأسوأ وضعف الخصم. في النهاية: الملك قطعة نشيطة، والبيدق الحر هو الهدف.</p>`;
}

/* ---------- the plan trainer ---------- */
async function stopCheck(fen, uci) {
  // his threat = his best move if it were his turn now; does your move take it away (>= 1 pawn) or make it illegal?
  const nf = nullFen(fen); let t; try { t = await Engine.analyse(nf, { depth: 12, movetime: 800 }); } catch (e) { return { ok: null, why: "تعذّر الفحص." }; }
  if (!t || !t.best || !t.lines[0]) return { ok: null, why: "تعذّر الفحص." };
  const s = fen.split(" ")[1] === "w" ? 1 : -1; const v0 = -s * t.lines[0].cpWhite; const tsan = sanOf(nf, t.best);
  const after = fenAfter(fen, uci); const still = new Chess(after).moves({ verbose: true }).some((m) => m.from + m.to === t.best.slice(0, 4));
  if (!still) return { ok: true, why: `الخصم كان يريد ${tsan}، ونقلتك جعلتها مستحيلة.` };
  const a = await Engine.analyse(after, { depth: 12, movetime: 800, searchmoves: [t.best] }).catch(() => null); const v1 = a && a.lines[0] ? -s * a.lines[0].cpWhite : v0;
  return v0 - v1 >= 100 ? { ok: true, why: `الخصم كان يريد ${tsan}، وبعد نقلتك صارت سيئة له.` } : { ok: false, why: `الخصم ما زال يستطيع ${tsan}.` };
}
function PlanSolver(root, item, { k, n, onDone, onStop }) {
  const g0 = new Chess(item.f); const me = g0.turn(); let job = null, base = null, done = false; const t0 = now();
  root.innerHTML = `<div class="train"><div class="boardwrap"><div class="boardcap"><span class="turn"><i class="${me}"></i>الدور ${me === "w" ? "للأبيض" : "للأسود"}</span><span class="note">لا تكتيك واضحًا هنا</span></div><div class="board"></div></div>
    <div class="panel side"><div class="qtop"><div class="row" style="justify-content:space-between"><span class="eyebrow">مدرّب الخطة · ${k} من ${n}</span><button class="btn quiet" data-stop>إيقاف</button></div>
      <p class="note">${item.w ? `من مباراة ${esc(item.w)} ضد ${esc(item.bl)} (${esc(item.y)}).` : "من مباراة حقيقية."} ما خطتك في هذا الموقف؟</p></div>
      <p class="prompt"><b>1. اقرأ الموقف</b> بنفسك أولًا: الملكان، والبيادق، وأسوأ قطعة لك.</p>
      <div class="row"><button class="btn quiet" id="ps-read">ماذا يقول الموقف؟</button></div><ul class="facts readout" id="ps-facts" hidden></ul>
      <p><b>2. ما وظيفة نقلتك؟</b></p><div id="ps-jobs"></div>
      <p class="note" id="ps-3">3. ثم العب نقلة تقوم بهذه الوظيفة.</p><div id="ps-fb"></div></div></div>`;
  const board = Board($(".board", root), { fen: item.f, orient: me, interactive: false });
  Engine.analyse(item.f, { depth: 16, movetime: 1500 }).then((b) => { base = b; }).catch(() => {});
  $("[data-stop]", root).onclick = () => onStop && onStop();
  $("#ps-read", root).onclick = () => { const r = Plan.readPosition(item.f); const ul = $("#ps-facts", root); ul.innerHTML = r.lines.map((l) => `<li>${fmtText(l.t)}</li>`).join(""); ul.hidden = false; $("#ps-read", root).hidden = true; };
  jobPicker($("#ps-jobs", root), { onPick: (j) => { job = j; if (done) return; $("#ps-3", root).innerHTML = `<b>3. العب نقلة تقوم بوظيفة «${esc(jobName(j))}».</b>`; board.update({ interactive: true, onMove }); } });
  async function onMove(m) {
    if (done) return; done = true; board.update({ interactive: false, fen: m.fenAfter, last: m.uci });
    $("#ps-fb", root).innerHTML = `<p class="note">أفحص نقلتك...</p>`;
    const fit = job === "stop" ? await stopCheck(item.f, m.uci) : Plan.checkJob(item.f, m.uci, job);
    const j = await judgeMove(item.f, m.uci, { base }); const isMaster = m.uci === item.b; const good = isMaster || j.correct;
    const sameJob = item.jobs.includes(job); const R = { id: item.i, good, jobOk: fit.ok, job, sameJob, secs: Math.round((now() - t0) / 1000) };
    const masterJobs = item.jobs.map((x) => `«${jobName(x)}»`).join(" و");
    $("#ps-fb", root).innerHTML = `<div class="callout ${fit.ok === false ? "bad" : fit.ok ? "good" : ""}"><b>${fit.ok === false ? "نقلتك لا تقوم بالوظيفة التي اخترتها." : fit.ok ? "نقلتك تقوم بالوظيفة التي اخترتها." : "الوظيفة:"}</b> ${fmtText(fit.why)}</div>
      <div class="callout ${good ? "good" : "bad"}"><b>Stockfish: ${good ? (isMaster ? "هذه نقلة الأستاذ نفسها." : "نقلة جيدة.") : "توجد نقلة أفضل بوضوح."}</b>${!good && j.loss != null ? ` خفّضت فرصك ${j.loss} من 100.` : ""}</div>
      <div class="callout"><b>الأستاذ لعب ${mv(item.san)}:</b> ${masterJobs}. ${item.jobs.map((x) => fmtText(item.why[x] || "")).join(" ")}${sameJob ? " <b>وهي الوظيفة نفسها التي اخترتها.</b>" : ""}</div>
      <div id="ps-why"></div>
      <div class="row"><button class="btn" data-next>${k < n ? "الموقف التالي" : "النتيجة"}</button></div>`;
    if (!good && typeof Why !== "undefined") (async () => { /* a move Stockfish rejects: why, row by row, against the master's move */
      const fa = fenAfter(item.f, item.b); const c = fa ? await Engine.analyse(fa, { depth: 14, movetime: 1000 }).catch(() => null) : null;
      const rows = Why.mistake({ fen: item.f, uci: m.uci, refPv: j.refPv || [], aCp: j.aCp, bestPv: [item.b, ...(c && c.lines[0] ? c.lines[0].pv.slice(0, 6) : [])], bCp: c ? c.cp : null });
      const el = $("#ps-why", root); if (el && rows.length) { el.innerHTML = Why.html(rows.map((r) => r.k === "best" ? { ...r, label: "الأستاذ" } : r)); }
    })();
    board.update({ arrows: [{ from: item.b.slice(0, 2), to: item.b.slice(2, 4), color: "good" }, ...(isMaster ? [] : [{ from: m.uci.slice(0, 2), to: m.uci.slice(2, 4), color: good ? "plan" : "bad" }])], fen: item.f, last: null });
    $("[data-next]", root).onclick = () => onDone(R);
  }
}
async function runPlan() {
  const D = await planData(); const st = PS(); setRoute("plan");
  const fresh = D.items.filter((x) => !st.done.includes(x.i)); const pool = fresh.length >= 10 ? fresh : D.items;
  // ten positions, the jobs mixed
  const by = {}; for (const x of shuffle(pool)) (by[x.primary] = by[x.primary] || []).push(x);
  const items = []; while (items.length < 10 && Object.values(by).some((a) => a.length)) for (const a of Object.values(by)) if (a.length && items.length < 10) items.push(a.shift());
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">خطة لكل نقلة</span><h2>مدرّب الخطة: 10 مواقف</h2><p class="note">مواقف من مباريات الأساتذة لا تكتيك فيها. اختر وظيفة نقلتك أولًا، ثم العبها.</p></div></div><div id="pl"></div>`;
  $("#l-back").onclick = home;
  let i = 0; const res = [];
  const next = () => {
    if (i >= items.length) return finish();
    PlanSolver($("#pl"), items[i], { k: i + 1, n: items.length, onStop: home, onDone: (R) => { res.push(R); st.done.push(R.id); st.done = st.done.slice(-400); st.n++; if (R.good) st.good++; if (R.jobOk != null) { st.jobN++; if (R.jobOk) st.jobOk++; } csSave(); i++; next(); } });
    fitView($("#pl"));
  };
  const finish = () => {
    const good = res.filter((r) => r.good).length, fit = res.filter((r) => r.jobOk).length, same = res.filter((r) => r.sameJob).length;
    $("#pl").innerHTML = `<div class="panel result ${good >= 7 ? "pass" : ""}"><h3>انتهت الجلسة</h3>
      <p class="big">${good}/${res.length}</p><ul class="facts"><li>نقلات جيدة عند Stockfish: ${good} من ${res.length}.</li><li>نقلات قامت بالوظيفة التي اخترتها: ${fit} من ${res.length}.</li><li>اخترت وظيفة الأستاذ نفسها: ${same} من ${res.length}.</li></ul>
      <p class="note">الهدف ليس أن تخمّن نقلة الأستاذ، بل أن يكون لكل نقلة سبب تعرفه، وأن تقوم النقلة به فعلًا.</p>
      <div class="row"><button class="btn" id="pl-more">10 أخرى</button><button class="btn quiet" id="pl-h">الأكاديمية</button></div></div>`;
    $("#pl-more").onclick = runPlan; $("#pl-h").onclick = home;
  };
  next();
}

/* ---------- model games, move by move ---------- */
async function openModels() {
  const D = await modelData(); setRoute("models"); const st = PS();
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">خطة لكل نقلة</span><h2>مباريات الأساتذة: كل نقلة سطرًا سطرًا</h2><p class="note">${cnt(D.games.length, "مباراة واحدة", "مباراتان", "مباريات", "مباراة")} كاملة. لكل نقلة من الطرفين: ماذا تفعل، ولماذا، وماذا كان سيحدث لو لعب النقلة التي يلعبها أغلب اللاعبين، والدرس الذي تعلّمه. شاهدها، ثم خمّن نقلات الأستاذ بنفسك.</p></div></div>
    <div class="mgames">${D.games.map((M) => { const s = st.models[M.id]; const mine = M.plies.filter((p) => p.mine).length; return `<button class="panel mgame" data-model="${M.id}"><span class="eyebrow">${esc(M.event)}</span><b>${esc(M.title)}</b><span>${esc(M.white)} ضد ${esc(M.black)}</span><span class="note">${esc(M.lesson)}</span><span class="lst">${s && s.done ? `✓ خمّنتها: ${s.pts} من ${s.max} نقطة` : s && s.k ? `في التخمين: النقلة ${Math.ceil((s.k + 1) / 2)}` : s && s.seen ? `شاهدت ${Math.min(s.seen, M.plies.length)} من ${MOVES(M.plies.length)}` : `${MOVES(M.plies.length)}، منها ${cnt(mine, "نقلة واحدة", "نقلتان", "نقلات", "نقلة")} للأستاذ`}</span></button>`; }).join("")}</div>`;
  $("#l-back").onclick = home;
  for (const b of document.querySelectorAll("[data-model]")) b.onclick = () => openModel(b.dataset.model);
}
/* one move of a master game as rows: what it does, why, the plan, Stockfish, "if instead", the lesson */
const lossWord = (l) => (l <= 2 ? "من أفضل النقلات" : l <= 6 ? "نقلة جيدة" : l < 15 ? "أضعف من الأفضل" : "خطأ واضح");
function plyRowsHtml(M, p, k) {
  const who = k % 2 ? M.black : M.white; const side = k % 2 ? "الأسود" : "الأبيض";
  const L = p.lesson; const alt = p.alt;
  const rows = [
    `<li class="wr t-good"><span class="wl">النقلة</span><div class="wt"><bdi class="mv">${esc(numFor(k, p.san))}</bdi> ${fmtText(p.does)}</div></li>`,
    `<li class="wr t-good"><span class="wl">لماذا</span><div class="wt"><span class="pill-j">${esc(jobName(p.j))}</span> ${fmtText(p.w)}</div></li>`,
    p.p ? `<li class="wr t-good"><span class="wl">الخطة</span><div class="wt">${fmtText(p.p)}</div></li>` : "",
    alt ? `<li class="wr t-bad" data-alt="${k}"><span class="wl">لو لعب</span><div class="wt"><b><bdi class="mv">${esc(numFor(k, alt.san))}</bdi> بدلها</b> <span class="note">(نقلة يلعبها ${alt.p}% من لاعبي مستوى 1500، حسب Maia)</span>
      <ol class="wsub">${alt.rows.slice(1).map((r, i) => `<li class="w-${r.side === (k % 2 ? "b" : "w") ? "me" : "him"}" data-ai="${i + 1}"><bdi class="mv">${esc(r.num)}</bdi> ${fmtText(r.text)}</li>`).join("")}</ol>
      <b>${fmtText(alt.result)}</b><span class="wev">Stockfish: ${esc((alt.ev || "").replace(/\s*\([^)]*\)$/, ""))} <bdi dir="ltr">${esc(((alt.ev || "").match(/\(([^)]*)\)$/) || [])[1] || "")}</bdi>. لهذا لعب ${side} ${mv(p.san)}.</span>
      <button class="btn quiet sm" data-altshow="${k}">شاهد هذا الخط على الرقعة</button></div></li>` : "",
    `<li class="wr"><span class="wl">Stockfish</span><div class="wt">${lossWord(p.loss)}${p.loss > 2 ? ` <span class="note">(خسرت ${p.loss} من 100 من فرص ${side})</span>` : ""}.</div></li>`,
    L ? `<li class="wr t-rule"><span class="wl">الدرس</span><div class="wt"><span class="wtl">المستوى ${L.lv}، الدرس ${L.n}: ${esc(L.title)}</span>${fmtText(L.rule)} <button class="btn quiet sm" data-lesson="${L.id}">افتح الدرس</button></div></li>` : "",
  ];
  return `<div class="why mrows"><div class="why-h">${esc(side)}: ${esc(who)}</div><ol class="wrows">${rows.join("")}</ol></div>`;
}
const numFor = (k, san) => `${Math.floor(k / 2) + 1}${k % 2 ? "..." : "."}${san}`;
async function openModel(id, restart = false, mode = null) {
  const D = await modelData(); const M = D.games.find((x) => x.id === id); if (!M) return openModels(); setRoute("model-" + id);
  const st = PS(); if (restart || !st.models[id]) st.models[id] = Object.assign({ k: 0, pts: 0, max: 0, jobHit: 0, jobN: 0, done: false }, restart && st.models[id] ? { seen: st.models[id].seen } : {}); const S = st.models[id];
  const fens = [START_FEN]; { const g = new Chess(); for (const p of M.plies) { uciMove(g, p.uci); fens.push(g.fen()); } }
  const youW = M.side === "w"; const N = M.plies.length;
  mode = mode || (S.k > 0 && S.k < N && !S.done ? "guess" : "watch");
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ المباريات</button><div><span class="eyebrow">${esc(M.event)}</span><h2>${esc(M.white)} ضد ${esc(M.black)}</h2><p class="note">${esc(M.title)}</p></div></div>
    <nav class="ltabs" aria-label="طريقة الدراسة"><button data-mode="watch" class="${mode === "watch" ? "on" : ""}"><i>1</i>شاهد سطرًا سطرًا</button><button data-mode="guess" class="${mode === "guess" ? "on" : ""}"><i>2</i>خمّن نقلات ${esc(youW ? M.white : M.black)}</button></nav>
    <div class="train keep"><div class="boardwrap"><div class="boardcap"><span class="turn" id="mg-turn"></span><span class="note" id="mg-prog"></span></div><div class="board"></div><div class="vbar" aria-hidden="true"><i id="mg-bar"></i></div>
      <div class="row stepper" id="mg-nav"></div></div>
      <div class="panel side" id="mg-side"></div></div>`;
  $("#l-back").onclick = openModels;
  for (const b of document.querySelectorAll("[data-mode]")) b.onclick = () => openModel(id, false, b.dataset.mode);
  const board = Board($(".board", V()), { fen: fens[0], orient: M.side, interactive: false });
  const side = $("#mg-side"), nav = $("#mg-nav");
  const head = (k) => { $("#mg-prog").textContent = k ? `${numFor(k - 1, M.plies[k - 1].san)} · ${k} من ${N}` : `البداية · 0 من ${N}`; $("#mg-bar").style.width = `${Math.round(100 * k / N)}%`; $("#mg-turn").innerHTML = `<i class="${k % 2 ? "b" : "w"}"></i>الدور ${k % 2 ? "للأسود" : "للأبيض"}`; };
  /* the "if instead" line on the board: the alternative, his answer, and what follows */
  function wireRows(box, k) {
    for (const b of box.querySelectorAll("[data-lesson]")) b.onclick = () => openLesson(b.dataset.lesson);
    const p = M.plies[k]; if (!p || !p.alt) return;
    const line = [p.alt.uci, ...p.alt.rows.slice(1).map((r) => r.uci)]; const pos = [fens[k]]; { const g = new Chess(fens[k]); for (const u of line) { if (!uciMove(g, u)) break; pos.push(g.fen()); } }
    const showAlt = (i) => { board.update({ fen: pos[i], last: line[i - 1], arrows: [{ from: line[i - 1].slice(0, 2), to: line[i - 1].slice(2, 4), color: i % 2 ? "bad" : "alt" }] }); for (const y of box.querySelectorAll(".won")) y.classList.remove("won"); const li = box.querySelector(`[data-ai="${i - 1}"]`); if (li) li.classList.add("won"); $("#mg-prog").textContent = `خط بديل: ${pvToSan(fens[k], line.slice(0, i), 12).join(" ")}`; };
    let ai = 0; const sb = box.querySelector("[data-altshow]");
    if (sb) sb.onclick = () => { ai = ai >= pos.length - 1 ? 1 : ai + 1; showAlt(ai); sb.textContent = ai < pos.length - 1 ? "النقلة التالية في الخط" : "من بداية الخط"; };
    for (const li of box.querySelectorAll("[data-ai]")) li.onclick = () => { ai = +li.dataset.ai + 1; showAlt(ai); };
  }
  if (mode === "watch") return watch(Math.min(S.seen || 0, N) && S.seen < N ? S.seen : 0);
  function watch(k) {
    head(k); let timer = null;
    const go = (n) => { if (timer) { clearInterval(timer); timer = null; } watch(Math.max(0, Math.min(N, n))); };
    nav.innerHTML = `<button class="btn quiet" data-w="0" aria-label="البداية">⏮</button><button class="btn quiet" data-w="-1" aria-label="السابقة">→</button><button class="btn" data-w="1">${k ? "التالية ←" : "ابدأ ←"}</button><button class="btn quiet" id="mg-auto">▶ تلقائي</button>`;
    for (const b of nav.querySelectorAll("[data-w]")) b.onclick = () => go(+b.dataset.w === 0 ? 0 : k + +b.dataset.w);
    $("#mg-auto").onclick = () => { if (timer) { clearInterval(timer); timer = null; $("#mg-auto").textContent = "▶ تلقائي"; return; } $("#mg-auto").textContent = "⏸ توقف"; let n = k; timer = setInterval(() => { if (!document.body.contains(nav) || n >= N) { clearInterval(timer); return; } n++; watchPos(n); }, 6000); };
    watchPos(k, true);
    function watchPos(n, first) {
      if (!first) { k = n; head(n); nav.querySelector('[data-w="1"]').textContent = "التالية ←"; }
      const p = M.plies[n - 1];
      board.update({ fen: fens[n], last: p ? p.uci : null, arrows: p ? [{ from: p.uci.slice(0, 2), to: p.uci.slice(2, 4), color: "good" }] : [] });
      if (n > (S.seen || 0)) { S.seen = n; csSave(); }
      side.innerHTML = n === 0 ? `<span class="eyebrow">قبل أن تبدأ</span><p>${fmtText(M.intro)}</p><p class="callout"><b>الدرس:</b> ${fmtText(M.lesson)}</p><p class="note">لكل نقلة ستقرأ سطورًا: النقلة وما تفعله، ولماذا لُعبت، وماذا كان سيحدث لو لعب النقلة التي يختارها أغلب اللاعبين، والدرس الذي تعلّمه. انقر سطر «لو لعب» لترى الخط على الرقعة.</p>`
        : n >= N ? `${plyRowsHtml(M, p, n - 1)}<div class="callout good"><b>انتهت المباراة.</b> ${fmtText(M.lesson)}</div><div class="row"><button class="btn" id="mg-try">خمّن نقلات ${esc(youW ? M.white : M.black)} بنفسك</button></div>`
        : plyRowsHtml(M, p, n - 1);
      const ml = M.plies.map((q, i) => `<button class="chip-mv${i === n - 1 ? " on" : ""}" data-j="${i + 1}"><bdi class="mv">${esc(i % 2 ? q.san : numFor(i, q.san))}</bdi></button>`).join("");
      side.insertAdjacentHTML("beforeend", `<details class="mlistall"><summary>كل النقلات</summary><div class="mlist">${ml}</div></details>`);
      for (const b of side.querySelectorAll("[data-j]")) b.onclick = () => go(+b.dataset.j);
      const t = $("#mg-try"); if (t) t.onclick = () => openModel(id, true, "guess");
      if (n > 0) wireRows(side, n - 1);
    }
  }
  function show(k) {
    S.k = k; csSave(); nav.innerHTML = "";
    if (k >= N) return finale();
    head(k); const p = M.plies[k]; board.update({ fen: fens[k], last: k ? M.plies[k - 1].uci : null, arrows: [], interactive: false });
    if (!p.mine) {
      side.innerHTML = `<span class="eyebrow">${youW ? "نقلة الأسود" : "نقلة الأبيض"}</span><p class="note">ماذا يريد الخصم بهذه النقلة؟ هذا أول سؤال في كل نقلة.</p><div id="mg-op"></div>
        <div class="row"><button class="btn" id="mg-next">التالي</button></div>`;
      setTimeout(() => { if (S.k !== k || !document.body.contains(side)) return; board.update({ fen: fens[k + 1], last: p.uci, arrows: [{ from: p.uci.slice(0, 2), to: p.uci.slice(2, 4), color: "alt" }] }); $("#mg-op").innerHTML = plyRowsHtml(M, p, k); wireRows($("#mg-op"), k); }, 450);
      $("#mg-next").onclick = () => show(k + 1); return;
    }
    let job = null, busy = false;
    side.innerHTML = `<span class="eyebrow">دورك: نقلة ${youW ? "الأبيض" : "الأسود"}</span><p class="prompt"><b>1. ما وظيفة النقلة القادمة؟</b> فكّر قبل أن تلمس قطعة.</p><div id="mg-jobs"></div>
      <p class="note" id="mg-2">2. ثم خمّن نقلة الأستاذ على الرقعة.</p><div id="mg-fb"></div>`;
    jobPicker($("#mg-jobs"), { onPick: (j) => { job = j; $("#mg-2").innerHTML = `<b>2. العب النقلة التي تقوم بوظيفة «${esc(jobName(j))}».</b>`; board.update({ interactive: true, onMove }); } });
    async function onMove(m) {
      if (busy) return; busy = true; board.update({ interactive: false, fen: m.fenAfter, last: m.uci });
      const exact = m.uci === p.uci; let pts = exact ? 2 : 0, verdict = exact ? "هذه نقلة الأستاذ." : ""; let j = null;
      if (!exact) { $("#mg-fb").innerHTML = `<p class="note">Stockfish يقارن...</p>`; j = await judgeMove(fens[k], m.uci, { expected: p.uci }); if (j.correct) { pts = 1; verdict = "ليست نقلة الأستاذ، لكنها جيدة أيضًا عند Stockfish."; } else verdict = `ليست نقلة الأستاذ${j.loss ? `، وتخسر ${j.loss} من 100 من فرصك عند Stockfish` : ""}.`; }
      const hit = job === p.j; S.pts += pts; S.max += 2; S.jobN++; if (hit) S.jobHit++; csSave();
      board.update({ fen: fens[k + 1], last: p.uci, arrows: [{ from: p.uci.slice(0, 2), to: p.uci.slice(2, 4), color: "good" }, ...(exact ? [] : [{ from: m.uci.slice(0, 2), to: m.uci.slice(2, 4), color: pts ? "plan" : "bad" }])] });
      /* a guess Stockfish rejects: why, row by row, against the master's move */
      let mine = ""; if (!exact && j && !j.correct && typeof Why !== "undefined") { try { mine = Why.html(Why.mistake({ fen: fens[k], uci: m.uci, refPv: j.refPv || [], aCp: j.aCp }), { title: `نقلتك ${m.san}: لماذا أضعف؟` }); } catch (e) { mine = ""; } }
      $("#mg-fb").innerHTML = `<div class="callout ${pts === 2 ? "good" : pts ? "" : "bad"}"><b>${exact ? "صحيح." : `لعبت ${mv(m.san)}.`}</b> ${verdict}</div>
        <div class="callout ${hit ? "good" : ""}"><b>الوظيفة:</b> ${hit ? `«${esc(jobName(job))}»، كما اخترت.` : `اخترت «${esc(jobName(job))}»، ووظيفة نقلة الأستاذ «${esc(jobName(p.j))}».`}</div>
        ${mine}${plyRowsHtml(M, p, k)}<div class="row"><button class="btn" id="mg-next">التالي</button></div>`;
      wireRows($("#mg-fb"), k);
      $("#mg-next").onclick = () => show(k + 1);
    }
  }
  function finale() {
    S.done = true; csSave(); head(N); board.update({ fen: fens[N], last: M.plies[N - 1].uci, arrows: [] });
    side.innerHTML = `<h3>انتهت المباراة</h3><ul class="facts"><li>نقاطك: ${S.pts} من ${S.max} (نقلة الأستاذ: نقطتان، ونقلة جيدة غيرها: نقطة).</li><li>وظيفتك طابقت وظيفة الأستاذ في ${S.jobHit} من ${S.jobN}.</li></ul>
      <p class="callout"><b>الدرس:</b> ${esc(M.lesson)}</p><div class="row"><button class="btn" id="mg-again">أعدها من البداية</button><button class="btn quiet" id="mg-watch">شاهدها سطرًا سطرًا</button><button class="btn quiet" id="mg-list">مباراة أخرى</button></div>`;
    $("#mg-again").onclick = () => openModel(id, true, "guess"); $("#mg-watch").onclick = () => openModel(id, false, "watch"); $("#mg-list").onclick = openModels;
  }
  // guess mode: resume where you stopped
  if (S.k > 0 && S.k < N && !S.done) { head(S.k); board.update({ fen: fens[S.k], last: M.plies[S.k - 1].uci });
    side.innerHTML = `<p>وصلت إلى النقلة ${Math.floor(S.k / 2) + 1}. نقاطك حتى الآن: ${S.pts} من ${S.max}.</p><div class="row"><button class="btn" id="mg-go">أكمل</button><button class="btn quiet" id="mg-re">من البداية</button></div>`;
    $("#mg-go").onclick = () => show(S.k); $("#mg-re").onclick = () => openModel(id, true, "guess"); }
  else { if (S.done) { S.k = 0; S.pts = 0; S.max = 0; S.jobHit = 0; S.jobN = 0; S.done = false; } show(0); }
  window.MODEL_DEBUG = { M, S, fens };
}
function planHomeHtml() {
  const st = PS(); const played = Object.values(st.models || {}).filter((s) => s.done).length;
  return `<section class="panel planhome"><span class="eyebrow">الأساس لكل نقلة</span><h3>خطة لكل نقلة</h3>
      <p>التكتيكات أدوات، والخطة تقول لك أي أداة ومتى. في كل نقلة تسأل خمسة أسئلة، وتختار لنقلتك وظيفة واحدة من تسع. هنا تتدرّب على ذلك حتى يصبح عادة.</p>
      <details class="method"><summary><b>طريقة التفكير في كل نقلة</b></summary>${methodHtml()}</details>
      <div class="row"><button class="btn quiet" id="go-method">▶ شاهد: كيف تفكر في كل نقلة${st.watched ? " ✓" : ""}</button></div><div id="ph-vid"></div>
      <div class="row"><button class="btn" id="go-plan">مدرّب الخطة (10 مواقف)</button><button class="btn quiet" id="go-models">مباريات الأساتذة: كل نقلة سطرًا سطرًا</button></div>
      ${st.n ? `<p class="note">مدرّب الخطة: ${st.n} موقفًا، نقلات جيدة ${Math.round(100 * st.good / st.n)}%، ونقلات قامت بالوظيفة التي اخترتها ${st.jobN ? Math.round(100 * st.jobOk / st.jobN) : 0}%.${played ? ` مباريات خمّنت نقلاتها: ${played}.` : ""}</p>` : ""}
    </section>`;
}
function wirePlanHome(el) {
  const v = $("#go-method", el); if (v) v.onclick = () => vidData("P").then((VD) => { const box = $("#ph-vid", el); v.hidden = true;
    LessonVideo(box, VD.lessons.method, { onEnd: () => { const st = PS(); if (!st.watched) { st.watched = now(); csSave(); } }, onSkip: () => { box.innerHTML = ""; v.hidden = false; } });
    const skip = $("#v-skip", box); if (skip) skip.textContent = "أغلق الشرح"; $("#v-play", box).click(); box.scrollIntoView?.({ block: "start" }); }).catch(() => {});
  const a = $("#go-plan", el); if (a) a.onclick = runPlan;
  const b = $("#go-models", el); if (b) b.onclick = openModels;
}
