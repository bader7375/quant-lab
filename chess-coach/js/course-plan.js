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
      <div class="row"><button class="btn" data-next>${k < n ? "الموقف التالي" : "النتيجة"}</button></div>`;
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
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ الأكاديمية</button><div><span class="eyebrow">خطة لكل نقلة</span><h2>مباريات نموذجية: نقلة بنقلة</h2><p class="note">مباريات كاملة لأساتذة، كل نقلة فيها مشروحة بوظيفتها. قبل كل نقلة من نقلاتك: اختر وظيفتها، ثم خمّن نقلة الأستاذ.</p></div></div>
    <div class="mgames">${D.games.map((M) => { const s = st.models[M.id]; const mine = M.plies.filter((p) => p.mine).length; return `<button class="panel mgame" data-model="${M.id}"><span class="eyebrow">${esc(M.event)}</span><b>${esc(M.title)}</b><span>${esc(M.white)} ضد ${esc(M.black)}</span><span class="note">${esc(M.lesson)}</span><span class="lst">${s && s.done ? `✓ أنهيتها: ${s.pts} من ${s.max} نقطة` : s && s.k ? `وصلت إلى النقلة ${Math.ceil((s.k + 1) / 2)}` : `${cnt(mine, "نقلة واحدة", "نقلتان", "نقلات", "نقلة")} لك`}</span></button>`; }).join("")}</div>`;
  $("#l-back").onclick = home;
  for (const b of document.querySelectorAll("[data-model]")) b.onclick = () => openModel(b.dataset.model);
}
async function openModel(id, restart = false) {
  const D = await modelData(); const M = D.games.find((x) => x.id === id); if (!M) return openModels(); setRoute("model-" + id);
  const st = PS(); if (restart || !st.models[id]) st.models[id] = { k: 0, pts: 0, max: 0, jobHit: 0, jobN: 0, done: false }; const S = st.models[id];
  const fens = [START_FEN]; { const g = new Chess(); for (const p of M.plies) { uciMove(g, p.uci); fens.push(g.fen()); } }
  const youW = M.side === "w"; const N = M.plies.length;
  V().innerHTML = `<div class="lhead"><button class="btn quiet" id="l-back">→ المباريات</button><div><span class="eyebrow">مباراة نموذجية · نقلة بنقلة</span><h2>${esc(M.white)} ضد ${esc(M.black)}</h2><p class="note">${esc(M.event)}. أنت ${youW ? "بالأبيض" : "بالأسود"}. ${esc(M.lesson)}</p></div></div>
    <div class="train"><div class="boardwrap"><div class="boardcap"><span class="turn" id="mg-turn"></span><span class="note" id="mg-prog"></span></div><div class="board"></div><div class="vbar" aria-hidden="true"><i id="mg-bar"></i></div></div>
      <div class="panel side" id="mg-side"></div></div>`;
  $("#l-back").onclick = openModels;
  const board = Board($(".board", V()), { fen: fens[S.k], orient: M.side, interactive: false });
  const side = $("#mg-side");
  const head = (k) => { $("#mg-prog").textContent = `النقلة ${Math.floor(k / 2) + 1}${k % 2 ? " (الأسود)" : ""} · ${k} من ${N}`; $("#mg-bar").style.width = `${Math.round(100 * k / N)}%`; $("#mg-turn").innerHTML = `<i class="${k % 2 ? "b" : "w"}"></i>${k % 2 ? "الأسود" : "الأبيض"}`; };
  const noteHtml = (p) => `<p><span class="pill-j">${esc(jobName(p.j))}</span> ${mv(p.san)}: ${fmtText(p.w)}</p>`;
  function show(k) {
    S.k = k; csSave();
    if (k >= N) return finale();
    head(k); const p = M.plies[k]; board.update({ fen: fens[k], last: k ? M.plies[k - 1].uci : null, arrows: [], interactive: false });
    if (!p.mine) {
      side.innerHTML = `<span class="eyebrow">${youW ? "نقلة الأسود" : "نقلة الأبيض"}</span><p class="note">ماذا يريد الخصم بهذه النقلة؟ هذا أول سؤال في كل نقلة.</p><div id="mg-op"></div>
        <div class="row"><button class="btn" id="mg-next">التالي</button></div>`;
      setTimeout(() => { if (S.k !== k || !document.body.contains(side)) return; board.update({ fen: fens[k + 1], last: p.uci, arrows: [{ from: p.uci.slice(0, 2), to: p.uci.slice(2, 4), color: "alt" }] }); $("#mg-op").innerHTML = noteHtml(p); }, 450);
      $("#mg-next").onclick = () => show(k + 1); return;
    }
    let job = null, busy = false;
    side.innerHTML = `<span class="eyebrow">دورك: نقلة ${youW ? "الأبيض" : "الأسود"}</span><p class="prompt"><b>1. ما وظيفة النقلة القادمة؟</b> فكّر قبل أن تلمس قطعة.</p><div id="mg-jobs"></div>
      <p class="note" id="mg-2">2. ثم خمّن نقلة الأستاذ على الرقعة.</p><div id="mg-fb"></div>`;
    jobPicker($("#mg-jobs"), { onPick: (j) => { job = j; $("#mg-2").innerHTML = `<b>2. العب النقلة التي تقوم بوظيفة «${esc(jobName(j))}».</b>`; board.update({ interactive: true, onMove }); } });
    async function onMove(m) {
      if (busy) return; busy = true; board.update({ interactive: false, fen: m.fenAfter, last: m.uci });
      const exact = m.uci === p.uci; let pts = exact ? 2 : 0, verdict = exact ? "هذه نقلة الأستاذ." : "";
      if (!exact) { $("#mg-fb").innerHTML = `<p class="note">Stockfish يقارن...</p>`; const j = await judgeMove(fens[k], m.uci, { expected: p.uci }); if (j.correct) { pts = 1; verdict = "ليست نقلة الأستاذ، لكنها جيدة أيضًا عند Stockfish."; } else verdict = `ليست نقلة الأستاذ${j.loss != null ? `، وتخفّض فرصك ${j.loss} من 100` : ""}.`; }
      const hit = job === p.j; S.pts += pts; S.max += 2; S.jobN++; if (hit) S.jobHit++; csSave();
      board.update({ fen: fens[k + 1], last: p.uci, arrows: [{ from: p.uci.slice(0, 2), to: p.uci.slice(2, 4), color: "good" }, ...(exact ? [] : [{ from: m.uci.slice(0, 2), to: m.uci.slice(2, 4), color: pts ? "plan" : "bad" }])] });
      $("#mg-fb").innerHTML = `<div class="callout ${pts === 2 ? "good" : pts ? "" : "bad"}"><b>${exact ? "صحيح." : `لعبت ${mv(m.san)}.`}</b> ${verdict}</div>
        <div class="callout ${hit ? "good" : ""}"><b>الوظيفة:</b> ${hit ? `«${esc(jobName(job))}»، كما اخترت.` : `اخترت «${esc(jobName(job))}»، ووظيفة نقلة الأستاذ «${esc(jobName(p.j))}».`}</div>
        ${noteHtml(p)}<div class="row"><button class="btn" id="mg-next">التالي</button></div>`;
      $("#mg-next").onclick = () => show(k + 1);
    }
  }
  function finale() {
    S.done = true; csSave(); head(N); board.update({ fen: fens[N], last: M.plies[N - 1].uci, arrows: [] });
    const mine = M.plies.filter((p) => p.mine).length;
    side.innerHTML = `<h3>انتهت المباراة</h3><ul class="facts"><li>نقاطك: ${S.pts} من ${S.max} (نقلة الأستاذ: نقطتان، ونقلة جيدة غيرها: نقطة).</li><li>وظيفتك طابقت وظيفة الأستاذ في ${S.jobHit} من ${S.jobN}.</li></ul>
      <p class="callout"><b>الدرس:</b> ${esc(M.lesson)}</p><div class="row"><button class="btn" id="mg-again">أعدها من البداية</button><button class="btn quiet" id="mg-list">مباراة أخرى</button></div>`;
    $("#mg-again").onclick = () => openModel(id, true); $("#mg-list").onclick = openModels;
  }
  // resume where you stopped
  if (S.k > 0 && S.k < N) { head(S.k); board.update({ fen: fens[S.k], last: M.plies[S.k - 1].uci });
    side.innerHTML = `<p>وصلت إلى النقلة ${Math.floor(S.k / 2) + 1}. نقاطك حتى الآن: ${S.pts} من ${S.max}.</p><div class="row"><button class="btn" id="mg-go">أكمل</button><button class="btn quiet" id="mg-re">من البداية</button></div>`;
    $("#mg-go").onclick = () => show(S.k); $("#mg-re").onclick = () => openModel(id, true); }
  else show(S.done ? 0 : S.k);
  window.MODEL_DEBUG = { M, S, fens };
}

/* ---------- on the home page ---------- */
function planHomeHtml() {
  const st = PS(); const played = Object.values(st.models || {}).filter((s) => s.done).length;
  return `<section class="panel planhome"><span class="eyebrow">الأساس لكل نقلة</span><h3>خطة لكل نقلة</h3>
      <p>التكتيكات أدوات، والخطة تقول لك أي أداة ومتى. في كل نقلة تسأل خمسة أسئلة، وتختار لنقلتك وظيفة واحدة من تسع. هنا تتدرّب على ذلك حتى يصبح عادة.</p>
      <details class="method"><summary><b>طريقة التفكير في كل نقلة</b></summary>${methodHtml()}</details>
      <div class="row"><button class="btn quiet" id="go-method">▶ شاهد: كيف تفكر في كل نقلة${st.watched ? " ✓" : ""}</button></div><div id="ph-vid"></div>
      <div class="row"><button class="btn" id="go-plan">مدرّب الخطة (10 مواقف)</button><button class="btn quiet" id="go-models">مباريات نموذجية: نقلة بنقلة</button></div>
      ${st.n ? `<p class="note">مدرّب الخطة: ${st.n} موقفًا، نقلات جيدة ${Math.round(100 * st.good / st.n)}%، ونقلات قامت بالوظيفة التي اخترتها ${st.jobN ? Math.round(100 * st.jobOk / st.jobN) : 0}%.${played ? ` مباريات نموذجية أنهيتها: ${played}.` : ""}</p>` : ""}
    </section>`;
}
function wirePlanHome(el) {
  const v = $("#go-method", el); if (v) v.onclick = () => vidData("P").then((VD) => { const box = $("#ph-vid", el); v.hidden = true;
    LessonVideo(box, VD.lessons.method, { onEnd: () => { const st = PS(); if (!st.watched) { st.watched = now(); csSave(); } }, onSkip: () => { box.innerHTML = ""; v.hidden = false; } });
    const skip = $("#v-skip", box); if (skip) skip.textContent = "أغلق الشرح"; $("#v-play", box).click(); box.scrollIntoView?.({ block: "start" }); }).catch(() => {});
  const a = $("#go-plan", el); if (a) a.onclick = runPlan;
  const b = $("#go-models", el); if (b) b.onclick = openModels;
}
