"use strict";
/* خطة لكل نقلة (a purpose for every move): the nine jobs a move can do, a checker that says from facts on the board
   (no engine) whether a move does the job you named, which jobs a move does, and a reading of the position (the facts a
   plan comes from: material, threats, kings, pawn weaknesses, the worst piece, open files, strong squares).
   Browser (globals Chess, Facts, Tech) and Node (require). "امنع خطته" needs Stockfish: the checker returns null for it. */
(function (root) {
  const isNode = typeof module !== "undefined" && module.exports;
  const ChessLib = typeof Chess !== "undefined" ? Chess : require("../chess.js").Chess;
  const FX = typeof Facts !== "undefined" ? Facts : require("./facts.js");
  const TX = typeof Tech !== "undefined" ? Tech : require("./techniques.js");
  const JOBS = [
    { k: "safe", ar: "أمّن", d: "رُدّ على تهديد: احمِ القطعة أو أبعدها أو سُدّ الخط." },
    { k: "tactic", ar: "تكتيك", d: "كش أو أسر أو تهديد يكسب شيئًا." },
    { k: "develop", ar: "طوّر", d: "أدخل قطعة جديدة إلى اللعب نحو المركز." },
    { k: "king", ar: "الملك", d: "بيّت أو أمّن ملكك، أو نشّطه في النهاية." },
    { k: "activate", ar: "نشّط قطعة", d: "حسّن قطعة خاملة: عمود مفتوح، مربع قوي، قطر أطول." },
    { k: "pawn", ar: "دفعة بيدق", d: "افتح خطًّا، أو خذ مساحة، أو ادفع بيدقًا حرًّا." },
    { k: "weak", ar: "هاجم ضعفًا", d: "بيدق ضعيف، أو مربع ضعيف، أو ملك مكشوف عند الخصم." },
    { k: "stop", ar: "امنع خطته", d: "امنع ما يريده الخصم قبل أن يلعبه." },
    { k: "trade", ar: "بادل", d: "بادل حين تتقدم، أو لتزيل قطعة قوية له أو سيئة لك." },
  ];
  const JOB = Object.fromEntries(JOBS.map((j) => [j.k, j]));
  const VAL = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 };
  const NAME = FX.NAME_AR || { p: "البيدق", n: "الحصان", b: "الفيل", r: "الرخ", q: "الوزير", k: "الملك" };
  const FILES = "abcdefgh";
  const other = (c) => (c === "w" ? "b" : "w");
  const fr = (sq) => [FILES.indexOf(sq[0]), +sq[1] - 1];
  const sqOf = (f, r) => FILES[f] + (r + 1);
  const rel = (sq, c) => (c === "w" ? +sq[1] : 9 - +sq[1]); // rank from c's side (1 = home rank)
  const HOME = { w: { b1: "n", g1: "n", c1: "b", f1: "b" }, b: { b8: "n", g8: "n", c8: "b", f8: "b" } };
  const cnt = (n, one, two, few, many) => (n === 1 ? one : n === 2 ? two : n >= 3 && n <= 10 ? `${n} ${few}` : `${n} ${many}`);
  const MV = (n) => (n === 0 ? "ولا نقلة" : cnt(n, "نقلة واحدة", "نقلتان", "نقلات", "نقلة"));
  const lil = (name) => (name.startsWith("ال") ? "لل" + name.slice(2) : "لـ" + name); // "الفيل" -> "للفيل"
  const flip = (fen) => { const p = fen.split(" "); p[1] = p[1] === "w" ? "b" : "w"; p[3] = "-"; return p.join(" "); };
  const kingSq = (G, c) => Object.keys(G).find((s) => G[s].type === "k" && G[s].color === c);

  /* moves of the piece on sq when its side is to move (the turn is flipped if needed) */
  function mobility(fen, sq) {
    const p = fen.split(" "); const g0 = new ChessLib(fen); const pc = g0.get(sq); if (!pc) return 0;
    const f = pc.color === p[1] ? fen : flip(fen); let g; try { g = new ChessLib(f); } catch (e) { return 0; }
    return g.moves({ square: sq, verbose: true }).length;
  }
  function pieceMobility(fen, color) { // N/B/R/Q of color -> moves
    const G = FX.grid(new ChessLib(fen)); const o = {};
    for (const [s, p] of Object.entries(G)) if (p.color === color && "nbrq".includes(p.type)) o[s] = mobility(fen, s);
    return o;
  }
  const pawnsOn = (G, c, f) => Object.keys(G).filter((s) => s[0] === f && G[s].type === "p" && G[s].color === c);
  const openFile = (G, f) => !pawnsOn(G, "w", f).length && !pawnsOn(G, "b", f).length;
  const halfOpen = (G, f, c) => !pawnsOn(G, c, f).length && pawnsOn(G, other(c), f).length > 0;
  /* a strong square for c: in the enemy half, protected by c's pawn, and no enemy pawn can ever attack it */
  function outpost(G, sq, c) {
    const [f, r] = fr(sq); if (rel(sq, c) < 4 || rel(sq, c) > 7) return false;
    const behind = c === "w" ? r - 1 : r + 1; const prot = [f - 1, f + 1].some((ff) => ff >= 0 && ff < 8 && G[sqOf(ff, behind)] && G[sqOf(ff, behind)].type === "p" && G[sqOf(ff, behind)].color === c);
    if (!prot) return false;
    const e = other(c); // enemy pawns on adjacent files that are still "behind" the square from the enemy's side could come and attack it
    for (const ff of [f - 1, f + 1]) { if (ff < 0 || ff > 7) continue; for (const s of pawnsOn(G, e, FILES[ff])) { const er = +s[1] - 1; if (c === "w" ? er > r : er < r) return false; } }
    return true;
  }
  /* weak pawns of c: isolated, the front pawn of doubled pawns, backward (no friend beside or behind, the square ahead hit by an enemy pawn) */
  function weakPawns(G, c) {
    const ps = FX.pawnStructure(G, c); const out = new Map();
    for (const s of ps.isolated) out.set(s, "معزول");
    for (const f of ps.doubled) { const sqs = pawnsOn(G, c, f).sort((a, b) => rel(b, c) - rel(a, c)); out.set(sqs[0], out.get(sqs[0]) || "مضاعف"); }
    for (const [s, p] of Object.entries(G)) {
      if (p.type !== "p" || p.color !== c || out.has(s)) continue; const [f, r] = fr(s);
      const friend = [f - 1, f + 1].some((ff) => ff >= 0 && ff < 8 && pawnsOn(G, c, FILES[ff]).some((q) => rel(q, c) <= rel(s, c)));
      if (friend) continue; const ahead = sqOf(f, c === "w" ? r + 1 : r - 1); if (r + (c === "w" ? 1 : -1) < 0 || r + (c === "w" ? 1 : -1) > 7) continue;
      if (FX.attackers(G, ahead, other(c)).some((a) => a.type === "p")) out.set(s, "متخلف");
    }
    return [...out].map(([sq, kind]) => ({ sq, kind }));
  }
  /* attackers of sq by c, counting batteries (a rook or queen behind a friendly rook/queen, a bishop or queen behind a bishop/queen) */
  function pressure(G, sq, c) {
    let n = FX.attackers(G, sq, c).filter((a) => a.type !== "k").length; const [f, r] = fr(sq);
    for (const [a, b, kinds] of [[1, 0, "rq"], [-1, 0, "rq"], [0, 1, "rq"], [0, -1, "rq"], [1, 1, "bq"], [1, -1, "bq"], [-1, 1, "bq"], [-1, -1, "bq"]]) {
      let ff = f + a, rr = r + b, seen = 0;
      while (ff >= 0 && ff < 8 && rr >= 0 && rr < 8) { const p = G[sqOf(ff, rr)]; if (p) { if (p.color === c && kinds.includes(p.type)) { seen++; if (seen >= 2) n++; } else break; } ff += a; rr += b; }
    }
    return n;
  }
  const zone = (G, c) => { const k = kingSq(G, c); if (!k) return []; const [f, r] = fr(k); const o = []; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const ff = f + a, rr = r + b; if (ff >= 0 && ff < 8 && rr >= 0 && rr < 8) o.push(sqOf(ff, rr)); } return o; };
  const hits = (G, sqs, c) => sqs.reduce((n, s) => n + FX.attackers(G, s, c).filter((a) => a.type !== "k").length, 0);
  const passedOf = (G, c) => FX.pawnStructure(G, c).passed;

  function ctx(fen, uci) {
    const g = new ChessLib(fen); const me = g.turn(); const G = FX.grid(g); const inCheck = g.in_check();
    const m = g.move({ from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4] || "q" }); if (!m) return null;
    const H = FX.grid(g); return { fen, after: g.fen(), me, opp: other(me), G, H, m, inCheck, ply: (+fen.split(" ")[5] - 1) * 2 + (me === "b" ? 1 : 0) };
  }
  const CHECK = {
    safe(c) {
      if (c.inCheck) return { ok: true, why: "كنت في كش، ونقلتك أبعدته." };
      const hb = FX.hanging(c.G, c.me), ha = FX.hanging(c.H, c.me);
      if (!hb.length) return { ok: false, why: "لم يكن على قطعك تهديد تردّ عليه." };
      const saved = hb.filter((h) => !ha.some((x) => x.sq === (h.sq === c.m.from ? c.m.to : h.sq)));
      if (saved.length && ha.length < hb.length) return { ok: true, why: `أمّنت ${NAME[saved[0].type]} الذي كان على ${saved[0].sq}.` };
      return { ok: false, why: `ما زال ${NAME[hb[0].type]} على ${hb[0].sq === c.m.from ? c.m.to : hb[0].sq} تحت التهديد.` };
    },
    tactic(c) {
      if (/#/.test(c.m.san)) return { ok: true, why: "كش مات." };
      if (/\+/.test(c.m.san)) return { ok: true, why: "كش: الخصم مجبر على الرد." };
      if (c.m.captured) { const gain = VAL[c.m.captured] - (FX.attackers(c.H, c.m.to, c.opp).length ? VAL[c.m.piece] : 0); if (gain >= 0) return { ok: true, why: `أسرت ${NAME[c.m.captured]}${gain > 0 ? " وكسبت مادة" : ""}.` }; }
      const t = TX.tagsOf(c.fen, c.m.from + c.m.to + (c.m.promotion || "")); const T = t.filter((x) => ["fork", "knightfork", "pin", "skewer", "discovered", "mate", "backrank", "removal"].includes(x));
      if (T.length) return { ok: true, why: { fork: "شوكة: هجوم على هدفين.", knightfork: "شوكة بالحصان.", pin: "تثبيت.", skewer: "سيخ.", discovered: "هجوم مكشوف.", mate: "تهديد بالكش مات.", backrank: "تهديد على الصف الأخير.", removal: "إزالة مدافع." }[T[0]] };
      // a new attack on an undefended piece, or on a more valuable one
      for (const [s, p] of Object.entries(c.H)) {
        if (p.color !== c.opp || p.type === "k") continue;
        const by = FX.attackers(c.H, s, c.me).find((a) => a.sq === c.m.to); if (!by) continue;
        const before = FX.attackers(c.G, s, c.me).some((a) => a.sq === c.m.from); if (before) continue;
        if (!FX.attackers(c.H, s, c.opp).length || VAL[p.type] > VAL[c.m.piece]) return { ok: true, why: `تهديد: ${NAME[c.m.piece]} يهاجم ${NAME[p.type]} على ${s}.` };
      }
      return { ok: false, why: "لا كش ولا أسر ولا تهديد جديد يكسب شيئًا." };
    },
    develop(c) {
      if (c.m.flags.includes("k") || c.m.flags.includes("q")) return { ok: true, why: "التبييت يطوّر الرخ ويؤمّن الملك." };
      if (HOME[c.me][c.m.from] === c.m.piece) return { ok: true, why: `أدخلت ${NAME[c.m.piece]} إلى اللعب.` };
      if (c.m.piece === "p") return { ok: false, why: "نقلة بيدق، لا تطوّر قطعة جديدة." };
      if (c.m.piece === "r" && c.ply < 30 && "cde".includes(c.m.to[0]) && rel(c.m.from, c.me) === 1) return { ok: true, why: "الرخ إلى عمود مركزي." };
      return { ok: false, why: `${NAME[c.m.piece]} كان في اللعب من قبل: هذا ليس تطويرًا جديدًا.` };
    },
    king(c) {
      if (c.m.flags.includes("k") || c.m.flags.includes("q")) return { ok: true, why: "بيّت ملكك." };
      if (c.m.piece === "k") return { ok: true, why: "نقلة ملك." };
      const k = kingSq(c.G, c.me);
      if (c.m.piece === "p" && k && rel(k, c.me) === 1 && Math.abs(FILES.indexOf(c.m.from[0]) - FILES.indexOf(k[0])) <= 1 && rel(c.m.to, c.me) === 3) return { ok: true, why: "مخرج للملك من الصف الأخير." };
      // a defender brought to the king: only when his pieces already aim at it, and not by a capture (that is a trade)
      if (c.m.piece !== "p" && !c.m.captured && hits(c.G, zone(c.G, c.me), c.opp) >= 2 && hits(c.H, zone(c.H, c.me), c.me) > hits(c.G, zone(c.G, c.me), c.me) && hits(c.H, zone(c.H, c.me), c.opp) <= hits(c.G, zone(c.G, c.me), c.opp)) return { ok: true, why: "قطعة أخرى تدافع عن محيط ملكك المهدَّد." };
      return { ok: false, why: "النقلة لا تحرك الملك ولا تحميه." };
    },
    activate(c) {
      if (!"nbrq".includes(c.m.piece)) return { ok: false, why: "تنشيط القطعة يكون بحصان أو فيل أو رخ أو وزير." };
      if (c.m.piece === "r" && (openFile(c.H, c.m.to[0]) || halfOpen(c.H, c.m.to[0], c.me)) && !(openFile(c.G, c.m.from[0]) || halfOpen(c.G, c.m.from[0], c.me)) && c.m.from[0] !== c.m.to[0])
        return { ok: true, why: `الرخ إلى العمود ${c.m.to[0]} ${openFile(c.H, c.m.to[0]) ? "المفتوح" : "نصف المفتوح"}.` };
      if ("rq".includes(c.m.piece) && c.m.from[0] !== c.m.to[0] && openFile(c.H, c.m.to[0]) && Object.entries(c.H).some(([s, p]) => s !== c.m.to && s[0] === c.m.to[0] && p.color === c.me && "rq".includes(p.type)))
        return { ok: true, why: `قطعتان ثقيلتان على العمود ${c.m.to[0]} المفتوح: ${c.m.piece === "r" ? "الرخ الثاني يضاعف الضغط" : "الوزير ينضم إلى الرخ"}.` };
      if ("nb".includes(c.m.piece) && outpost(c.H, c.m.to, c.me) && !outpost(c.G, c.m.from, c.me)) return { ok: true, why: `${NAME[c.m.piece]} على ${c.m.to}: مربع قوي لا يطرده بيدق.` };
      const before = pieceMobility(c.fen, c.me); const mb = before[c.m.from] ?? 0; const ma = mobility(c.after, c.m.to);
      const ranks = Object.values(before).sort((a, b) => a - b); const worstish = mb <= (ranks[1] ?? ranks[0] ?? 0);
      if (ma >= mb + 2 && worstish) return { ok: true, why: `كان ${lil(NAME[c.m.piece])} ${MV(mb)} وصار له ${MV(ma)}، وكان من أقل قطعك حركة.` };
      if (ma >= mb + 2) return { ok: true, why: `${NAME[c.m.piece]} صار أنشط: ${MV(mb)} قبلها، و${MV(ma)} بعدها.` };
      return { ok: false, why: `${NAME[c.m.piece]} لم يصبح أنشط: ${MV(mb)} قبلها، و${MV(ma)} بعدها.` };
    },
    pawn(c) {
      if (c.m.piece !== "p") return { ok: false, why: "ليست نقلة بيدق." };
      const t = TX.tagsOf(c.fen, c.m.from + c.m.to + (c.m.promotion || ""));
      if (t.includes("break")) return { ok: true, why: "دفعة تهاجم بيدقًا للخصم وتفتح خطًّا." };
      if (c.m.promotion) return { ok: true, why: "ترقية." };
      if (passedOf(c.H, c.me).includes(c.m.to)) return { ok: true, why: "بيدق حر يتقدم." };
      if (["d4", "e4", "c4", "f4"].includes(c.m.to) && c.me === "w" || ["d5", "e5", "c5", "f5"].includes(c.m.to) && c.me === "b") return { ok: true, why: "بيدق إلى المركز: مساحة وسيطرة." };
      if (rel(c.m.to, c.me) >= 5) return { ok: true, why: "بيدق يتقدم ويأخذ مساحة." };
      const k = kingSq(c.G, c.me); if (k && rel(k, c.me) === 1 && Math.abs(FILES.indexOf(c.m.from[0]) - FILES.indexOf(k[0])) <= 1 && rel(c.m.to, c.me) === 3) return { ok: true, why: "مخرج للملك." };
      return { ok: false, why: "دفعة لا تفتح خطًّا ولا تأخذ مساحة ولا تصنع بيدقًا حرًّا." };
    },
    weak(c) {
      const targets = weakPawns(c.G, c.opp);
      for (const t of targets) { const b = pressure(c.G, t.sq, c.me), a = pressure(c.H, t.sq, c.me); if (a > b) return { ok: true, why: `زدت الضغط على البيدق ${t.kind === "معزول" ? "المعزول" : t.kind === "مضاعف" ? "المضاعف" : "المتخلف"} على ${t.sq} (${b} ← ${a}).` }; }
      const zb = hits(c.G, zone(c.G, c.opp), c.me), za = hits(c.H, zone(c.H, c.opp), c.me); if (za >= zb + 2 && za >= 3) return { ok: true, why: `ضغط أكبر حول ملك الخصم (${zb} ← ${za} هجومًا).` };
      if ("nb".includes(c.m.piece) && outpost(c.H, c.m.to, c.me) && rel(c.m.to, c.me) >= 5) return { ok: true, why: `${NAME[c.m.piece]} يحتل مربعًا ضعيفًا في معسكر الخصم.` };
      return { ok: false, why: targets.length ? `لم تزد الضغط على ضعف الخصم (${targets.map((t) => t.sq).join("، ")}).` : "لا ضعف واضحًا عند الخصم هاجمته هذه النقلة." };
    },
    stop() { return { ok: null, why: "منع خطة الخصم يحكم عليه Stockfish." }; },
    trade(c) {
      if (!c.m.captured) return { ok: false, why: "ليست مبادلة: لم تأخذ شيئًا." };
      const back = FX.attackers(c.H, c.m.to, c.opp).length > 0;
      if (VAL[c.m.captured] >= VAL[c.m.piece] - 1 && back) return { ok: true, why: `مبادلة: ${NAME[c.m.piece]} مقابل ${NAME[c.m.captured]}.` };
      if (!back) return { ok: true, why: `أخذت ${NAME[c.m.captured]} بلا رد: أكثر من مبادلة.` };
      return { ok: false, why: `أعطيت ${NAME[c.m.piece]} مقابل ${NAME[c.m.captured]} فقط.` };
    },
  };
  /* does the move uci do job k? -> {ok: true|false|null, why} */
  function checkJob(fen, uci, k) { const c = ctx(fen, uci); if (!c) return { ok: false, why: "نقلة غير قانونية." }; return (CHECK[k] || CHECK.stop)(c); }
  /* every job the move does (engine-free) */
  function jobsOf(fen, uci) { const c = ctx(fen, uci); if (!c) return []; return JOBS.map((j) => j.k).filter((k) => k !== "stop" && CHECK[k](c).ok === true); }

  /* the facts a plan comes from, for the side to move */
  function readPosition(fen) {
    const g = new ChessLib(fen); const me = g.turn(), opp = other(me); const G = FX.grid(g); const L = [];
    const mat = FX.material(G); const d = me === "w" ? mat.diff : -mat.diff;
    const pts = (n) => cnt(n, "بنقطة واحدة", "بنقطتين", "نقاط", "نقطة").replace(/^(\d+)/, "بـ$1");
    L.push({ k: "material", t: d === 0 ? "المادة متساوية." : d > 0 ? `أنت متقدم ${pts(d)}.` : `أنت متأخر ${pts(-d)}.` });
    const hm = FX.hanging(G, me), ho = FX.hanging(G, opp);
    if (g.in_check()) L.push({ k: "threat", t: "أنت في كش: الرد عليه أولًا." });
    if (hm.length) L.push({ k: "threat", t: `تهديد عليك: ${hm.map((h) => `${NAME[h.type]} على ${h.sq}`).join("، ")} يمكن أن يُؤخذ.` });
    if (ho.length) L.push({ k: "tactic", t: `فرصة: ${ho.map((h) => `${NAME[h.type]} على ${h.sq}`).join("، ")} للخصم يمكن أن يُؤخذ.` });
    const checks = g.moves({ verbose: true }).filter((m) => /[+#]/.test(m.san)).map((m) => m.san); if (checks.length) L.push({ k: "tactic", t: `كشاتك الممكنة: ${checks.slice(0, 4).join("، ")}.` });
    const ply = (+fen.split(" ")[5] - 1) * 2; const phase = FX.phaseOf(G, ply);
    const dm = FX.development(G, me), dop = FX.development(G, opp);
    if (phase === "opening") { if (dm.undeveloped.length) L.push({ k: "develop", t: `قطع لم تتطور بعد: ${dm.undeveloped.map((s) => `${NAME[G[s].type]} على ${s}`).join("، ")}.` }); if (!dm.castled) L.push({ k: "king", t: "ملكك لم يبيّت بعد." }); if (!dop.castled && dop.kingCenter) L.push({ k: "weak", t: "ملك الخصم ما زال في الوسط: افتح الخطوط نحوه." }); }
    const ks = FX.kingSafety(G, me), ko = FX.kingSafety(G, opp);
    if (ks && ks.attackers >= 2) L.push({ k: "king", t: `قطع الخصم تهاجم ما حول ملكك (${ks.attackers}).` });
    if (ko && phase !== "endgame" && (ko.shield <= 1 || ko.openFiles.length >= 2)) L.push({ k: "weak", t: `ملك الخصم مكشوف: ${ko.shield <= 1 ? "بيادق قليلة أمامه" : `أعمدة مفتوحة قربه (${ko.openFiles.join("، ")})`}.` });
    if (phase === "endgame") L.push({ k: "king", t: "نهاية: الملك قطعة قوية الآن، نشّطه نحو المركز أو البيادق." });
    const wo = weakPawns(G, opp), wm = weakPawns(G, me);
    if (wo.length) L.push({ k: "weak", t: `بيادق الخصم الضعيفة: ${wo.map((w) => `${w.sq} (${w.kind})`).join("، ")}.` });
    if (wm.length) L.push({ k: "safe", t: `بيادقك الضعيفة: ${wm.map((w) => `${w.sq} (${w.kind})`).join("، ")}.` });
    const pm = passedOf(G, me), po = passedOf(G, opp); if (pm.length) L.push({ k: "pawn", t: `بيدقك الحر: ${pm.join("، ")}.` }); if (po.length) L.push({ k: "stop", t: `بيدق الخصم الحر: ${po.join("، ")}: أوقفه.` });
    const mob = pieceMobility(fen, me); const worst = Object.entries(mob).sort((a, b) => a[1] - b[1])[0];
    if (worst && Object.keys(mob).length >= 2 && phase !== "opening") L.push({ k: "activate", t: `أسوأ قطعة عندك: ${NAME[G[worst[0]].type]} على ${worst[0]} (${MV(worst[1])}).` });
    const open = [...FILES].filter((f) => openFile(G, f)), half = [...FILES].filter((f) => halfOpen(G, f, me));
    if (open.length) L.push({ k: "activate", t: `أعمدة مفتوحة: ${open.join("، ")}${Object.entries(G).some(([s, p]) => p.color === me && p.type === "r" && open.includes(s[0])) ? "" : " (لا رخ لك عليها بعد)"}.` });
    if (half.length) L.push({ k: "activate", t: `أعمدة نصف مفتوحة لك: ${half.join("، ")}.` });
    const outs = []; for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) { const s = sqOf(f, r); if (outpost(G, s, me) && (!G[s] || G[s].color !== me || !"nb".includes(G[s].type))) outs.push(s); }
    if (outs.length) L.push({ k: "activate", t: `مربعات قوية لحصانك أو فيلك: ${outs.slice(0, 4).join("، ")}.` });
    try { const cp = TX.compass(fen, me); if (cp && cp.name) L.push({ k: "plan", t: `أين تلعب: ${cp.name}${cp.reasons && cp.reasons[0] ? ` (${cp.reasons[0]})` : ""}.` }); } catch (e) {}
    return { me, phase, lines: L };
  }
  const PlanAPI = { JOBS, JOB, checkJob, jobsOf, readPosition, weakPawns, outpost, mobility, pressure };
  if (isNode) module.exports = PlanAPI; else root.Plan = PlanAPI;
})(typeof window !== "undefined" ? window : globalThis);
