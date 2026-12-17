"use strict";
/* The narrated lesson opening ("شاهد"): a board that plays itself while captions (and an Arabic voice, where the device
   has one) explain. Scenes come from data/course/L1-video.json (written and checked by tools/course/build_L1_video.mjs).
   The voice is the browser's own speech synthesis: no voice -> captions only, advancing at reading speed. */
const VID = { data: {}, voice: null, voices: false };
const VSPEECH = (() => { try { return window.speechSynthesis || null; } catch (e) { return null; } })();
function vidPickVoice() {
  if (!VSPEECH) return null;
  try { const vs = VSPEECH.getVoices() || []; VID.voices = vs.length > 0; VID.voice = vs.find((v) => /^ar([-_]|$)/i.test(v.lang)) || null; } catch (e) { VID.voice = null; }
  return VID.voice;
}
if (VSPEECH) { vidPickVoice(); try { VSPEECH.addEventListener?.("voiceschanged", vidPickVoice); } catch (e) {} }
const vidPref = { get() { try { return localStorage.getItem("cc-voice") !== "off"; } catch (e) { return true; } }, set(on) { try { localStorage.setItem("cc-voice", on ? "on" : "off"); } catch (e) {} } };

/* What the voice says: moves and squares in spoken Arabic (captions keep the notation). */
const FILE_AR = { a: "إيه", b: "بي", c: "سي", d: "دي", e: "إي", f: "إف", g: "جي", h: "إتش" };
const NUM_AR = ["", "واحد", "اثنين", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية"];
const PIECE_AR = { K: "الملك", Q: "الوزير", R: "الرخ", B: "الفيل", N: "الحصان" };
const PROMO_AR = { Q: "وزير", R: "رخ", B: "فيل", N: "حصان" };
const sqAr = (s) => `${FILE_AR[s[0]]} ${NUM_AR[+s[1]]}`;
function sanAr(san) {
  const tail = san.endsWith("#") ? "، كش مات" : san.endsWith("+") ? "، كش" : ""; const core = san.replace(/[+#]$/, "");
  if (core === "O-O") return "تبييت قصير" + tail; if (core === "O-O-O") return "تبييت طويل" + tail;
  const m = core.match(/^([KQRBN])?([a-h])?([1-8])?(x)?([a-h][1-8])(?:=([QRBN]))?$/); if (!m) return san;
  return `${m[1] ? PIECE_AR[m[1]] : "البيدق"} ${m[4] ? "يأخذ على" : "إلى"} ${sqAr(m[5])}${m[6] ? `، ويترقى إلى ${PROMO_AR[m[6]]}` : ""}${tail}`;
}
/* "[Re1+]: كش على الصف" would be read "... كش: كش على الصف": say "check" once */
const speakable = (t) => t.replace(/\[([^\]]+)\]/g, (_, s) => sanAr(s)).replace(/، كش مات: كش مات/g, "، كش مات").replace(/، كش: كش/g, "، كش").replace(/العمود ([a-h])(?![a-z0-9])/g, (_, f) => `العمود ${FILE_AR[f]}`).replace(/(^|[^a-z])([a-h])([1-8])(?![0-9])/g, (_, p, f, r) => p + sqAr(f + r));
/* Captions: moves and squares as left-to-right islands inside the Arabic text. */
const vidCaption = (t) => t.split(/(\[[^\]]+\])/).map((part) => (/^\[.+\]$/.test(part) ? `<bdi class="mv">${esc(part.slice(1, -1))}</bdi>`
  : esc(part).replace(/(^|[^a-zA-Z])([a-h][1-8])(?![0-9])/g, (_, p, sq) => `${p}<bdi>${sq}</bdi>`))).join("");
const readMs = (t) => Math.max(2600, t.length * 72);

async function vidData(n = 1) { if (!VID.data[n]) VID.data[n] = await fetchJSON(`data/course/L${n}-video.json`); return VID.data[n]; }
function vidMinutes(V) { return Math.max(1, Math.round(V.secs / 60)); }

/* The player. V = {scenes:[{fen, moves:[{san,uci}], say, arrows, marks, think, last}]}. */
function LessonVideo(root, V, { onEnd, onSkip }) {
  const S = V.scenes; let k = 0, playing = false, token = 0, voiceOn = vidPref.get();
  root.innerHTML = `<div class="panel vplayer"><div class="row" style="justify-content:space-between"><span class="eyebrow">شرح الدرس</span><span class="note" id="v-prog"></span></div>
    <div class="vgrid"><div class="boardwrap"><div class="board" id="v-board"></div><div class="vbar" aria-hidden="true"><i id="v-bar"></i></div></div>
      <div class="vside"><p class="vcap" id="v-cap" aria-live="polite"></p><p class="vthink" id="v-think" hidden></p>
        <div class="row vctl"><button class="btn quiet" id="v-prev" aria-label="المشهد السابق">→</button><button class="btn" id="v-play">▶ تشغيل</button><button class="btn quiet" id="v-next" aria-label="المشهد التالي">←</button><button class="btn quiet" id="v-voice"></button></div>
        <p class="note" id="v-vnote"></p>
        <div class="row"><button class="btn quiet" id="v-skip">تخطَّ إلى المواقف الموجّهة</button></div></div></div></div>`;
  const board = Board($("#v-board", root), { interactive: false, orient: "w" });
  const cap = $("#v-cap", root), think = $("#v-think", root), playBtn = $("#v-play", root), vBtn = $("#v-voice", root), vNote = $("#v-vnote", root);
  const orientOf = () => { const f = S.find((x) => x.fen)?.fen || START_FEN; return f.split(" ")[1] === "b" ? "b" : "w"; };
  const orient = orientOf();
  const hasVoice = () => !!(VSPEECH && (VID.voice || vidPickVoice()));
  const drawVoice = () => {
    const av = hasVoice(); vBtn.hidden = !av; vBtn.textContent = voiceOn ? "🔊 الصوت" : "🔇 بلا صوت";
    vNote.textContent = av ? (voiceOn ? "" : "الصوت مغلق: الشرح مكتوب ويتقدم تلقائيًّا.") : "لا يوجد صوت عربي على هذا الجهاز: الشرح مكتوب ويتقدم تلقائيًّا.";
  };
  drawVoice(); setTimeout(drawVoice, 1200);
  const stopVoice = () => { try { VSPEECH && VSPEECH.cancel(); } catch (e) {} };
  function speak(text, my) {
    return new Promise((resolve) => {
      let done = false; const fin = () => { if (!done) { done = true; resolve(); } };
      if (!voiceOn || !hasVoice()) { setTimeout(fin, readMs(text)); return; }
      try {
        stopVoice(); const parts = []; speakable(text).replace(/[^.،؟!:]+[.،؟!:]?/g, (m) => { if (m.trim()) parts.push(m.trim()); return m; });
        parts.forEach((p, i) => { const u = new SpeechSynthesisUtterance(p); u.voice = VID.voice; u.lang = VID.voice.lang; u.rate = 0.95;
          if (i === parts.length - 1) { u.onend = fin; u.onerror = fin; } VSPEECH.speak(u); });
        setTimeout(fin, readMs(text) * 2.5 + 2000); // never hang on a voice that stops talking
      } catch (e) { setTimeout(fin, readMs(text)); }
    });
  }
  const alive = (my) => my === token && document.body.contains(root);
  function frame(i) {
    const sc = S[i]; $("#v-prog", root).textContent = `المشهد ${i + 1} من ${S.length}`; $("#v-bar", root).style.width = `${Math.round(100 * (i + 1) / S.length)}%`;
    cap.innerHTML = vidCaption(sc.say); think.hidden = true;
    board.update({ fen: sc.fen, orient, last: sc.last || null, arrows: [], marks: {} });
  }
  function finale() {
    playing = false; playBtn.textContent = "↺ أعد المشاهدة"; stopVoice();
    cap.innerHTML = `<b>انتهى الشرح.</b> الآن دورك: حلّ المواقف الموجّهة بنفسك.`; think.hidden = true;
    $("#v-skip", root).textContent = "المواقف الموجّهة"; $("#v-skip", root).className = "btn big"; if (onEnd) onEnd();
  }
  async function run(i) {
    const my = ++token; k = i; stopVoice(); frame(i); const sc = S[i];
    const g = new Chess(sc.fen);
    for (const m of sc.moves) { await sleep(700); if (!alive(my)) return; const mm = uciMove(g, m.uci); if (!mm) break; board.update({ fen: g.fen(), last: m.uci }); }
    board.update({ arrows: sc.arrows || [], marks: sc.marks || {} });
    if (!playing) return;
    await speak(sc.say, my); if (!alive(my) || !playing) return;
    if (sc.think) { think.hidden = false; for (let t = sc.think; t > 0; t--) { think.textContent = `فكّر... ${t}`; await sleep(1000); if (!alive(my) || !playing) return; } think.hidden = true; }
    await sleep(450); if (!alive(my) || !playing) return;
    if (i + 1 < S.length) run(i + 1); else finale();
  }
  function setPlaying(on) { playing = on; playBtn.textContent = on ? "⏸ إيقاف مؤقت" : "▶ تشغيل"; if (!on) { token++; stopVoice(); } }
  playBtn.onclick = () => {
    if (playBtn.textContent.startsWith("↺")) { setPlaying(true); return run(0); }
    if (playing) { setPlaying(false); frame(k); const g = new Chess(S[k].fen); for (const m of S[k].moves) uciMove(g, m.uci); board.update({ fen: g.fen(), arrows: S[k].arrows || [], marks: S[k].marks || {}, last: S[k].moves.length ? S[k].moves[S[k].moves.length - 1].uci : S[k].last }); }
    else { setPlaying(true); run(k); }
  };
  $("#v-prev", root).onclick = () => { if (k > 0) { if (!playing) setPlaying(true); run(k - 1); } };
  $("#v-next", root).onclick = () => { if (k + 1 < S.length) { if (!playing) setPlaying(true); run(k + 1); } else finale(); };
  vBtn.onclick = () => { voiceOn = !voiceOn; vidPref.set(voiceOn); drawVoice(); if (!voiceOn) stopVoice(); if (playing) run(k); };
  $("#v-skip", root).onclick = () => { setPlaying(false); token++; stopVoice(); onSkip && onSkip(); };
  frame(0); const g0 = new Chess(S[0].fen); for (const m of S[0].moves) uciMove(g0, m.uci); board.update({ fen: g0.fen(), arrows: S[0].arrows || [], marks: S[0].marks || {} });
  cap.innerHTML = vidCaption(S[0].say) + `<br><span class="note">اضغط «تشغيل» لتبدأ.</span>`;
  return { stop() { setPlaying(false); token++; stopVoice(); } };
}
