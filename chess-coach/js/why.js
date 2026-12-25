"use strict";
/* لماذا؟ سطرًا سطرًا: what a move does and where a line ends, in plain Arabic, from the board alone (no engine).
   - facts(fen, uci): the facts of one move: capture (and whether it is free or loses material after the recapture),
     check, mate, fork, pin, skewer, discovered attack, a pinned piece attacked, the only defender taken, new threats,
     a mate threat, the pieces it leaves loose, a threat it ignores, a mate it allows, and the quiet facts (development,
     castling, centre, pawn break, passed pawn, open file, strong square, a more active piece, opposition, the square).
   - say(fx, who): those facts as one sentence; who = "you" (the student moves) or "he" (the opponent moves).
   - lineRows(fen, pv, me): every move of a line with its main fact, as rows; lineResult(fen, pv, me): what it wins or loses.
   - mistake({...}): the rows that explain a wrong move: your move, his reply (with its line), the result, the better
     move, its line, the lesson's rule. The engine supplies the lines; every sentence comes from the board.
   Browser (globals Chess, Facts, Plan) and Node (require). */
(function (root) {
  const isNode = typeof module !== "undefined" && module.exports;
  const ChessLib = typeof Chess !== "undefined" ? Chess : require("../chess.js").Chess;
  const FX = typeof Facts !== "undefined" ? Facts : require("./facts.js");
  const PL = typeof Plan !== "undefined" ? Plan : isNode ? require("./plan.js") : null;
  const V = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 100 };
  const NAME = { p: "البيدق", n: "الحصان", b: "الفيل", r: "الرخ", q: "الوزير", k: "الملك" };
  const MINE = { p: "بيدقك", n: "حصانك", b: "فيلك", r: "رخك", q: "وزيرك", k: "ملكك" };
  const HIS = { p: "بيدقه", n: "حصانه", b: "فيله", r: "رخه", q: "وزيره", k: "ملكه" };
  const ACC = { p: "بيدقًا", n: "حصانًا", b: "فيلًا", r: "رخًا", q: "وزيرًا", k: "الملك" }; // indefinite, object of a verb
  const GEN = { p: "بيدق", n: "حصان", b: "فيل", r: "رخ", q: "وزير", k: "ملك" }; // after مقابل
  const DUAL = { p: "بيدقين", n: "حصانين", b: "فيلين", r: "رخين", q: "وزيرين" };
  const PLUR = { p: "بيادق", n: "أحصنة", b: "أفيال", r: "رخاخ", q: "وزراء" };
  const FILES = "abcdefgh";
  const other = (c) => (c === "w" ? "b" : "w");
  const xy = (sq) => [FILES.indexOf(sq[0]), +sq[1] - 1];
  const at = (f, r) => (f >= 0 && f < 8 && r >= 0 && r < 8 ? FILES[f] + (r + 1) : null);
  const RAYS = { b: [[1, 1], [1, -1], [-1, 1], [-1, -1]], r: [[1, 0], [-1, 0], [0, 1], [0, -1]] }; RAYS.q = RAYS.b.concat(RAYS.r);
  const kingSq = (G, c) => Object.keys(G).find((s) => G[s].type === "k" && G[s].color === c);
  const cheb = (a, b) => { const [x1, y1] = xy(a), [x2, y2] = xy(b); return Math.max(Math.abs(x1 - x2), Math.abs(y1 - y2)); };
  const cnt = (n, one, two, few, many) => (n === 1 ? one : n === 2 ? two : n >= 3 && n <= 10 ? `${n} ${few}` : `${n} ${many}`);
  const MVS = (n) => cnt(n, "نقلة واحدة", "نقلتين", "نقلات", "نقلة");
  const MVN = (n) => (n === 0 ? "ولا نقلة" : cnt(n, "نقلة واحدة", "نقلتان", "نقلات", "نقلة"));
  const umove = (g, u) => g.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || "q" });
  const flipTurn = (fen) => { const p = fen.split(" "); p[1] = p[1] === "w" ? "b" : "w"; p[3] = "-"; return p.join(" "); };
  const plyOf = (fen) => { const p = fen.split(" "); return (+p[5] - 1) * 2 + (p[1] === "b" ? 1 : 0); };
  const num = (fen, san) => { const p = fen.split(" "); return p[1] === "w" ? `${p[5]}.${san}` : `${p[5]}...${san}`; };

  function lineTargets(G, sq) { // along each ray of the slider on sq: the first and second pieces met
    const p = G[sq]; const out = []; if (!p || !RAYS[p.type]) return out;
    for (const [dx, dy] of RAYS[p.type]) {
      let [f, r] = xy(sq); const hit = [];
      for (;;) { f += dx; r += dy; const s = at(f, r); if (!s) break; if (G[s]) { hit.push(s); if (hit.length === 2) break; } }
      out.push(hit);
    }
    return out;
  }
  function between(a, b, c) { // is c strictly between a and b on one line
    const [ax, ay] = xy(a), [bx, by] = xy(b), [cx, cy] = xy(c); const dx = Math.sign(bx - ax), dy = Math.sign(by - ay);
    if (!(ax === bx || ay === by || Math.abs(bx - ax) === Math.abs(by - ay))) return false;
    let x = ax + dx, y = ay + dy; while (x !== bx || y !== by) { if (x === cx && y === cy) return true; x += dx; y += dy; } return false;
  }
  const hitsFrom = (G, from, to) => FX.attackers(G, to, G[from].color).some((a) => a.sq === from);
  /* the mates in one the side to move has (SAN), at most `max` */
  function matesInOne(fen, max = 1) {
    let g; try { g = new ChessLib(fen); } catch (e) { return []; } const out = [];
    for (const m of g.moves({ verbose: true })) { g.move(m); if (g.in_checkmate()) out.push(m.san); g.undo(); if (out.length >= max) break; }
    return out;
  }
  const passedPawn = (G, sq, c) => { // no enemy pawn ahead on this or a neighbouring file
    const [f, r] = xy(sq); for (const [s, p] of Object.entries(G)) { if (p.type !== "p" || p.color === c) continue; const [ff, rr] = xy(s); if (Math.abs(ff - f) <= 1 && (c === "w" ? rr > r : rr < r)) return false; } return true;
  };
  const onlyKP = (G) => Object.values(G).every((p) => p.type === "k" || p.type === "p");
  /* squares the side to move of `fen` can legally capture on (pins and checks respected) */
  function legalHits(fen) { let g; try { g = new ChessLib(fen); } catch (e) { return new Set(); } return new Set(g.moves({ verbose: true }).filter((m) => m.captured).map((m) => (m.flags.includes("e") ? m.to[0] + m.from[1] : m.to))); }
  const realHanging = (G, color, hits) => FX.hanging(G, color).filter((h) => hits.has(h.sq));
  const pawnMovesToQueen = (sq, c) => { const r = +sq[1]; const d = c === "w" ? 8 - r : r - 1; return (c === "w" && r === 2) || (c === "b" && r === 7) ? d - 1 : d; };

  /* ---------- the facts of one move ---------- */
  function facts(fen, uci, { deep = true } = {}) {
    let g; try { g = new ChessLib(fen); } catch (e) { return null; }
    const me = g.turn(), opp = other(me); const G0 = FX.grid(g); const legal0 = g.moves().length; const wasCheck = g.in_check();
    const m = umove(g, uci); if (!m) return null;
    const after = g.fen(); const G1 = FX.grid(g); const F = []; const mt = G1[m.to].type;
    const isMate = g.in_checkmate(), isCheck = g.in_check(), stale = g.in_stalemate();
    const ek = kingSq(G1, opp); const checkers = isCheck && ek ? FX.attackers(G1, ek, me) : [];
    const add = (k, o = {}) => F.push(Object.assign({ k }, o));
    if (legal0 === 1) add("forced"); else if (wasCheck) add("evade");
    if (isMate) add("mate"); else if (checkers.length >= 2) add("double"); else if (isCheck) add("check", { disc: !!checkers[0] && checkers[0].sq !== m.to, by: checkers[0] ? { type: checkers[0].type, sq: checkers[0].sq } : null });
    if (stale) add("stalemate");
    if (m.captured) {
      const vsq = m.flags.includes("e") ? m.to[0] + m.from[1] : m.to;
      const back = isMate ? 0 : legalHits(after).has(m.to) ? FX.attackers(G1, m.to, opp).length : 0; const s = back ? Math.max(0, FX.see(G1, m.to, opp)) : 0;
      add("capture", { victim: { type: m.captured, sq: vsq }, piece: m.piece, free: !back || isMate, net: V[m.captured] - s });
    }
    if (m.promotion) add("promote", { to: m.promotion });
    if (m.flags.includes("k") || m.flags.includes("q")) add("castle", { side: m.flags.includes("k") ? "k" : "q" });
    if (!isMate && !stale) {
      // fork: the moved piece attacks two targets (the king, a more valuable piece, or a piece it can win)
      const tg = Object.keys(G1).filter((s) => G1[s].color === opp && G1[s].type !== "p" && hitsFrom(G1, m.to, s) && (G1[s].type === "k" || V[G1[s].type] > V[mt] || FX.see(G1, s, me) > 0))
        .sort((a, b) => V[G1[b].type] - V[G1[a].type]);
      if (tg.length >= 2) add("fork", { piece: mt, sq: m.to, targets: tg.map((s) => ({ type: G1[s].type, sq: s })) });
      // pin and skewer along the moved slider's lines
      for (const [a, b] of lineTargets(G1, m.to)) {
        if (!a || !b || G1[a].color !== opp || G1[b].color !== opp || G1[a].type === "p") continue;
        const A = G1[a], B = G1[b];
        if ((B.type === "k" || B.type === "q" || V[B.type] > V[A.type]) && A.type !== "k" && B.type !== "p") add("pin", { piece: mt, pinned: { type: A.type, sq: a }, behind: { type: B.type, sq: b }, abs: B.type === "k" });
        else if ((A.type === "k" || A.type === "q") && B.type !== "p" && V[A.type] > V[B.type] && (A.type === "k" || FX.see(G1, b, me) > 0 || !FX.attackers(G1, b, opp).length)) add("skewer", { piece: mt, front: { type: A.type, sq: a }, behind: { type: B.type, sq: b } });
      }
      // a pinned piece attacked: it cannot run
      for (const x of Object.keys(G1).filter((q) => G1[q].color === opp && G1[q].type !== "k" && G1[q].type !== "p" && hitsFrom(G1, m.to, q))) {
        const pinner = Object.keys(G1).find((s) => G1[s].color === me && s !== m.to && RAYS[G1[s].type] && lineTargets(G1, s).some(([a, b]) => a === x && b && G1[b].type === "k" && G1[b].color === opp));
        if (pinner && !F.some((f) => f.k === "pin" && f.pinned.sq === x)) { add("hitpinned", { target: { type: G1[x].type, sq: x }, pinner: { type: G1[pinner].type, sq: pinner } }); break; }
      }
      // discovered attack: another slider of yours now reaches a target through the square just left
      for (const [s, p] of Object.entries(G1)) {
        if (p.color !== me || s === m.to || !RAYS[p.type]) continue;
        for (const [a] of lineTargets(G1, s)) if (a && G1[a].color === opp && between(s, a, m.from) && (G1[a].type === "k" || FX.see(G1, a, me) > 0 || V[G1[a].type] > V[p.type])) { add("disc", { piece: mt, slider: { type: p.type, sq: s }, target: { type: G1[a].type, sq: a } }); break; }
      }
      // the only defender taken
      if (m.captured) for (const [s, p] of Object.entries(G0)) {
        if (p.color !== opp || s === m.to || p.type === "k") continue;
        const defs = FX.attackers(G0, s, opp); if (defs.length === 1 && defs[0].sq === m.to && FX.attackers(G1, s, me).length) { add("removal", { guarded: { type: p.type, sq: s } }); break; }
      }
      // new threats of the moved piece (not the fork's targets): an undefended piece, or one worth more than the attacker
      const forkSq = new Set((F.find((f) => f.k === "fork") || { targets: [] }).targets.map((t) => t.sq));
      const pinSq = new Set(F.filter((f) => f.k === "pin" || f.k === "skewer" || f.k === "hitpinned").flatMap((f) => [f.pinned, f.front, f.target].filter(Boolean).map((t) => t.sq)));
      for (const s of Object.keys(G1)) {
        const p = G1[s]; if (p.color !== opp || p.type === "k" || forkSq.has(s) || pinSq.has(s) || !hitsFrom(G1, m.to, s)) continue;
        if (G0[m.from] && FX.attackers(G0, s, me).some((a) => a.sq === m.from)) continue; // it attacked this already
        const free = !FX.attackers(G1, s, opp).length; if (free || V[p.type] > V[mt]) add("threat", { target: { type: p.type, sq: s }, free });
      }
      if (deep && !isCheck) { const mt1 = matesInOne(flipTurn(after), 3); const had = new Set(matesInOne(fen, 9)); const fresh = mt1.filter((x) => !had.has(x)); if (fresh.length) add("matethreat", { san: fresh[0] }); }
    }
    // your pieces: threats before the move, and after it
    const h0 = realHanging(G0, me, legalHits(flipTurn(fen))), h1 = isMate ? [] : realHanging(G1, me, legalHits(after));
    for (const h of h0) {
      if (h.sq === m.from) { if (!h1.some((x) => x.sq === m.to)) add("escape", { piece: { type: h.type, sq: h.sq } }); else if (!m.captured) add("hang", { piece: { type: h.type, sq: m.to }, self: true }); continue; }
      if (m.captured && FX.attackers(G0, h.sq, opp).some((a) => a.sq === m.to)) continue; // the attacker was taken
      if (!h1.some((x) => x.sq === h.sq)) add("defend", { piece: { type: h.type, sq: h.sq } });
      else if (!isCheck) add("ignores", { piece: { type: h.type, sq: h.sq } });
    }
    for (const h of h1) {
      if (h0.some((x) => x.sq === h.sq) || (h.sq === m.to && h0.some((x) => x.sq === m.from))) continue;
      if (h.sq === m.to) { if (!m.captured) add("hang", { piece: { type: h.type, sq: h.sq }, self: true }); }
      else if (!isCheck) add("hang", { piece: { type: h.type, sq: h.sq }, guardLeft: FX.attackers(G0, h.sq, me).some((a) => a.sq === m.from) });
    }
    if (!stale && mt !== "k") { // attacked, but every attacker is pinned to its king
      const att = FX.attackers(G1, m.to, opp).filter((a) => a.type !== "k");
      const pinned = (sq) => Object.entries(G1).some(([s2, p2]) => p2.color === me && RAYS[p2.type] && lineTargets(G1, s2).some(([a, b]) => a === sq && b && G1[b].type === "k" && G1[b].color === opp));
      // in check the legal replies are limited by the check, not by a pin: only a real pin counts
      if (att.length && (isMate || isCheck ? att.every((a) => pinned(a.sq)) : !legalHits(after).has(m.to) && FX.see(G1, m.to, opp) > 0)) add("pinsafe", { by: att.filter((a) => pinned(a.sq) || !isCheck).map((a) => ({ type: a.type, sq: a.sq })) });
    }
    if (deep && !isMate && !stale) { const mo = matesInOne(after); if (mo.length) add("allowsmate", { san: mo[0] }); }
    // quiet facts
    const HOME = { w: { b1: "n", g1: "n", c1: "b", f1: "b" }, b: { b8: "n", g8: "n", c8: "b", f8: "b" } };
    if (HOME[me][m.from] === m.piece && plyOf(fen) < 40) add("develop", { piece: m.piece });
    if (m.piece === "p") {
      const dir = me === "w" ? 1 : -1; const [f, r] = xy(m.to);
      const hit = [-1, 1].map((d) => at(f + d, r + dir)).filter((s) => s && G1[s] && G1[s].type === "p" && G1[s].color === opp);
      if (["d4", "e4", "d5", "e5"].includes(m.to) && !m.captured) add("centre", { sq: m.to });
      if (hit.length && !m.captured) add("break", { hits: hit[0] });
      if (!m.promotion && passedPawn(G1, m.to, me)) add("passed", { sq: m.to, moves: pawnMovesToQueen(m.to, me) });
      const k = kingSq(G1, me); // a window for a castled king: a pawn beside it, off the d- and e-files, one step up
      if (k && !hit.length && !"de".includes(k[0]) && !"de".includes(m.to[0]) && Math.abs(xy(k)[0] - f) <= 1 && Math.abs(+m.to[1] - +m.from[1]) === 1 && (me === "w" ? +k[1] === 1 && +m.to[1] === 3 : +k[1] === 8 && +m.to[1] === 6) && !onlyKP(G1)) add("luft");
    }
    if (m.piece === "r" && m.from[0] !== m.to[0]) {
      const own = Object.keys(G1).some((s) => s[0] === m.to[0] && G1[s].type === "p" && G1[s].color === me);
      const his = Object.keys(G1).some((s) => s[0] === m.to[0] && G1[s].type === "p" && G1[s].color === opp);
      const fromOwn = Object.keys(G0).some((s) => s[0] === m.from[0] && G0[s].type === "p" && G0[s].color === me);
      if (!own && fromOwn) add("file", { file: m.to[0], open: !his });
    }
    if (PL && "nb".includes(m.piece) && PL.outpost(G1, m.to, me) && !PL.outpost(G0, m.from, me)) add("outpost", { piece: m.piece, sq: m.to });
    if (PL && "nbrq".includes(m.piece) && !m.captured && !isCheck) { const b = PL.mobility(fen, m.from), a = PL.mobility(after, m.to); if (a >= b + 3) add("active", { piece: m.piece, from: b, to: a }); }
    if (m.piece === "k" && onlyKP(G1) && ek) {
      const k = m.to; const [f1, r1] = xy(k), [f2, r2] = xy(ek);
      if ((f1 === f2 && Math.abs(r1 - r2) === 2) || (r1 === r2 && Math.abs(f1 - f2) === 2)) add("opposition");
      for (const [s, p] of Object.entries(G1)) { // the king steps into the square of an enemy passed pawn (that side to move)
        if (p.type !== "p" || p.color !== opp || !passedPawn(G1, s, opp)) continue;
        const q = s[0] + (opp === "w" ? "8" : "1"); const d = pawnMovesToQueen(s, opp);
        if (cheb(k, q) <= d && cheb(m.from, q) > d) { add("square", { pawn: s }); break; }
      }
    }
    if (!F.length || F.every((f) => f.k === "forced" || f.k === "evade")) add("quiet", { piece: m.piece });
    return { san: m.san, uci, piece: m.piece, from: m.from, to: m.to, me, after, F, has: (k) => F.some((f) => f.k === k), get: (k) => F.find((f) => f.k === k) };
  }

  /* ---------- the facts as a sentence ---------- */
  const VERB = { take: ["تأخذ", "يأخذ"], attack: ["تهاجم", "يهاجم"], leave: ["تترك", "يترك"], protect: ["تحمي", "يحمي"], move: ["تُبعد", "يُبعد"], bring: ["تُدخل", "يُدخل"],
    push: ["تدفع", "يدفع"], promote: ["ترقّي", "يرقّي"], threaten: ["تهدد", "يهدد"], put: ["تضع", "يضع"], give: ["تعطي", "يعطي"], allow: ["تسمح له", "يسمح لك"], take2: ["تأخذ", "يأخذ"] };
  const vb = (k, who) => VERB[k][who === "you" ? 0 : 1];
  const list = (arr) => (arr.length <= 1 ? arr.join("") : arr.slice(0, -1).join("، ") + " و" + arr[arr.length - 1]);
  function say(fx, who = "you", { sac = false, max = 3, neg = true, negMax = 2 } = {}) {
    if (!fx) return "";
    const nar = who === "W" || who === "B"; const OPP = who === "W" ? "الأسود" : "الأبيض"; const OPPL = who === "W" ? "للأسود" : "للأبيض";
    const own = (t) => (who === "you" ? MINE : HIS)[t], foe = (t) => (nar ? `${GEN[t]} ${OPP}` : (who === "you" ? HIS : MINE)[t]);
    const on = (p, f = foe) => `${f(p.type)} على ${p.sq}`; const g = (k) => fx.F.find((f) => f.k === k); const all = (k) => fx.F.filter((f) => f.k === k);
    const you = who === "you"; const P = []; const B = []; let checkSaid = false;
    const mate = g("mate"), chk = g("check"), dbl = g("double"), cap = g("capture"), fork = g("fork"), disc = g("disc");
    const withCheck = () => { checkSaid = true; return mate ? " مع كش مات" : dbl ? " مع كش مزدوج" : chk ? (chk.disc ? " مع كش مكشوف" : " مع كش") : ""; };
    const forkFirst = fork && !(cap && cap.free && cap.victim.type !== "p");
    const sayFork = () => {
      const k = fork.targets.find((t) => t.type === "k"); const rest = fork.targets.filter((t) => t.type !== "k").map((t) => on(t));
      if (k) checkSaid = true;
      P.push(k ? `شوكة: ${own(fork.piece)} يعطي كشًّا ويهاجم ${list(rest)} معًا` : `شوكة: ${own(fork.piece)} يهاجم ${list(rest)} معًا`);
    };
    if (forkFirst) sayFork();
    if (cap) {
      const base = `${vb("take", who)} ${on(cap.victim)}`;
      if (sac && cap.net < 0 && !mate) P.unshift(`تضحية: ${base} ${you ? "وتعطي" : "ويعطي"} ${own(cap.piece)}${checkSaid ? "" : withCheck()}`);
      else P.push(base + (checkSaid ? "" : withCheck()) + (mate ? "" : cap.free ? (cap.victim.type === "p" ? "، وهو بلا حماية" : "، وهو بلا حماية: مكسب صافٍ") : cap.net > 0 ? `، ${you ? "وتبقى" : "ويبقى"} رابحًا بعد الاسترداد` : cap.net === 0 ? " (مبادلة)" : `، لكنه محمي: بعد الاسترداد ${you ? "تخسر" : "يخسر"} أكثر مما ${you ? "أخذت" : "أخذ"}`));
    }
    const psm = g("pinsafe");
    if (mate) return (P.length && cap ? `${vb("take", who)} ${on(cap.victim)} مع كش مات` : "كش مات") + (psm ? `، و${own(fx.piece)} على ${fx.to} لا يؤخذ: ${list(psm.by.map((b) => on(b)))} مثبّت` : "") + ".";
    if (fork && !forkFirst) sayFork();
    const pr = g("promote"); if (pr) P.push(`${vb("promote", who)} ${own("p")} إلى ${GEN[pr.to]}${checkSaid ? "" : withCheck()}`);
    if (dbl && !checkSaid) { P.push(disc && disc.target.type === "k" ? `كش مزدوج: ${own(disc.piece)} يكش، وينفتح خط ${own(disc.slider.type)} إلى ${foe("k")} أيضًا: لا يرد عليه إلا الملك` : "كش مزدوج: لا يرد عليه إلا الملك"); checkSaid = true; }
    else if (disc) { P.push(disc.target.type === "k" ? `كش مكشوف: ${own(disc.piece)} يتحرك فينفتح خط ${own(disc.slider.type)} إلى ${foe("k")}` : `هجوم مكشوف: ${own(disc.piece)} يتحرك فينفتح خط ${own(disc.slider.type)} إلى ${on(disc.target)}`); if (disc.target.type === "k") checkSaid = true; }
    for (const f of all("pin")) P.push(f.abs ? `تثبيت: ${on(f.pinned)} لا يستطيع الحركة، فخلفه ${foe("k")}` : `تثبيت: إن تحرك ${on(f.pinned)} سقط ${on(f.behind)} خلفه`);
    for (const f of all("skewer")) { if (f.front.type === "k") checkSaid = true; P.push(f.front.type === "k" ? `سيخ: كش ${you ? "لملكه" : nar ? `لملك ${OPP}` : "لملكك"}، وخلفه ${on(f.behind)}: يتحرك الملك فيسقط ما خلفه` : `سيخ: هجوم على ${on(f.front)}، وخلفه ${on(f.behind)}`); }
    const hp = g("hitpinned"); if (hp) P.push(`${vb("attack", who)} ${on(hp.target)}، وهو مثبّت لا يستطيع الهروب`);
    const ps = g("pinsafe"); if (ps) P.push(`${own(fx.piece)} على ${fx.to} لا يؤخذ: ${list(ps.by.map((b) => on(b)))} مثبّت`);
    const rm = g("removal"); if (rm) P.push(`${vb("take", who)} المدافع الوحيد عن ${on(rm.guarded)}`);
    if ((chk || dbl) && !checkSaid) { P.push(chk && chk.disc && chk.by ? `كش مكشوف من ${own(chk.by.type)}` : "كش"); checkSaid = true; }
    const T = P.splice(0); /* tactics first; for a quiet move, what it builds comes before what it attacks */
    const thr = all("threat"); if (thr.length) T.push(`${vb("attack", who)} ${list(thr.slice(0, 2).map((f) => on(f.target) + (f.free ? " (بلا حماية)" : "")))}`);
    const mth = g("matethreat"); if (mth) T.push(`${vb("threaten", who)} بكش مات: ${mth.san}`);
    const tactical = T.length > (thr.length ? 1 : 0) + (mth ? 1 : 0);
    if (g("castle")) P.push(you ? "تبيّت: ملكك في أمان، والرخ يدخل اللعب" : nar ? "يبيّت: الملك في أمان، والرخ يدخل اللعب" : "يبيّت ملكه");
    const es = g("escape"); if (es) P.push(`${vb("move", who)} ${own(es.piece.type)} المهدَّد عن ${es.piece.sq}`);
    for (const f of all("defend")) P.push(`${vb("protect", who)} ${own(f.piece.type)} المهدَّد على ${f.piece.sq}`);
    const dv = g("develop"); if (dv) P.push(`${vb("bring", who)} ${own(dv.piece)} إلى اللعب`);
    const ce = g("centre"); if (ce) P.push(`${vb("push", who)} ${own("p")} إلى المركز (${ce.sq})`);
    const br = g("break"); if (br) P.push(`دفعة: البيدق يهاجم ${on({ type: "p", sq: br.hits })} ويفتح خطًّا`);
    const pa = g("passed"); if (pa) P.push(`${vb("push", who)} ${own("p")} الحر (${MVS(pa.moves)} حتى الترقية)`);
    const fl = g("file"); if (fl) P.push(`${own("r")} إلى العمود ${fl.file} ${fl.open ? "المفتوح" : "نصف المفتوح"}`);
    const op = g("outpost"); if (op) P.push(`${own(op.piece)} إلى ${op.sq}: مربع قوي يحميه بيدق ولا يطرده بيدق`);
    const ac = g("active"); if (ac && !op) P.push(`${own(ac.piece)} أنشط: ${MVN(ac.to)} بعد ${MVN(ac.from)}`);
    if (g("opposition")) P.push(you ? "تأخذ المعارضة: الملكان متقابلان والدور له" : nar ? `يأخذ المعارضة: الملكان متقابلان والدور ${OPPL}` : "يأخذ المعارضة: الملكان متقابلان والدور لك");
    const sq = g("square"); if (sq) P.push(`${own("k")} يدخل مربع ${foe("p")} على ${sq.pawn}: يلحق به`);
    if (g("luft")) P.push(`مخرج ${you ? "لملكك" : "لملكه"} من الصف الأخير`);
    if (g("forced") && !mate) P.push("مجبر: لا نقلة غيرها"); else if (g("evade") && !cap && !mate) P.push(you ? "ترد على الكش" : "يرد على الكش");
    if (tactical) P.unshift(...T); else P.push(...T);
    if (!P.length) P.push(fx.piece === "k" ? "نقلة ملك" : you ? (sac ? "نقلة هادئة وآمنة" : "نقلة هادئة: لا تهاجم شيئًا ولا تحمي شيئًا مهدَّدًا") : "نقلة هادئة");
    if (g("stalemate")) B.push("خنق: لا نقلة قانونية للخصم وملكه ليس في كش، فهي تعادل");
    if (neg || sac) {
      const am = g("allowsmate"); if (am && neg) B.push(you ? `تسمح له بكش مات في نقلة: ${am.san}` : nar ? `يسمح ${OPPL} بكش مات في نقلة: ${am.san}` : `يسمح لك بكش مات في نقلة: ${am.san}`);
      for (const f of all("hang")) {
        if (f.piece.sq === fx.to) { if (sac) P.unshift(`تضحية: ${vb("give", who)} ${own(f.piece.type)} على ${f.piece.sq}`); else if (neg) B.push(`${vb("put", who)} ${own(f.piece.type)} على ${f.piece.sq} حيث يمكن أخذه`); }
        else if (neg) B.push(`${vb("leave", who)} ${own(f.piece.type)} على ${f.piece.sq} بلا حماية كافية${f.guardLeft ? ` (${you ? "القطعة التي حرّكتها" : "القطعة التي حرّكها"} كانت تحميه)` : ""}`);
      }
      if (neg) for (const f of all("ignores")) B.push(`${vb("leave", who)} ${own(f.piece.type)} على ${f.piece.sq} مهدَّدًا كما هو`);
    }
    const PP = [...new Set(P)].slice(0, max), BB = [...new Set(B)].slice(0, negMax);
    return PP.reduce((a, x, i) => (i === 0 ? x : a + "، و" + x), "") + (BB.length ? "، لكن " + BB.join("، و") : "") + ".";
  }

  /* ---------- a line ---------- */
  function lineResult(fen, pv, me, { max = 10 } = {}) {
    const g = new ChessLib(fen); const won = [], lost = []; let mate = null, stale = false, n = 0;
    for (const u of pv || []) {
      if (n >= max) { const h = new ChessLib(g.fen()); const nx = umove(h, u); if (!nx || !nx.captured || n >= max + 3) break; } // finish an exchange
      const mover = g.turn(); const m = umove(g, u); if (!m) break; n++;
      if (m.captured) (mover === me ? won : lost).push(m.captured);
      if (m.promotion) (mover === me ? won : lost).push("=" + m.promotion);
      if (g.in_checkmate()) { mate = mover === me ? "me" : "opp"; break; }
      if (g.in_stalemate()) { stale = true; break; }
    }
    const val = (t) => (t[0] === "=" ? V[t[1]] - 1 : V[t]);
    const net = won.reduce((a, t) => a + val(t), 0) - lost.reduce((a, t) => a + val(t), 0);
    return { won, lost, mate, stale, net, plies: n, end: g.fen() };
  }
  function matWords(arr, form = ACC) { // ["n","p","p"] -> "حصانًا وبيدقين"
    const c = {}; let promo = 0; for (const t of arr) { if (t[0] === "=") promo++; else c[t] = (c[t] || 0) + 1; }
    const out = []; for (const t of ["q", "r", "b", "n", "p"]) if (c[t]) out.push(c[t] === 1 ? form[t] : c[t] === 2 ? DUAL[t] : `${c[t]} ${PLUR[t]}`);
    if (promo) out.push(promo === 1 ? (form === ACC ? "وزيرًا جديدًا بالترقية" : "وزير جديد بالترقية") : "وزيرين جديدين");
    return out.join(" و");
  }
  /* what a line does to side `me`, said to the student ("you") or about a side ("w"/"b" -> الأبيض/الأسود) */
  function resultText(r, who = "you") {
    const S = who === "you" ? null : who === "w" ? "الأبيض" : "الأسود";
    const win = S ? `يكسب ${S}` : "تكسب", lose = S ? `يخسر ${S}` : "تخسر";
    if (r.mate === "me") return S ? `كش مات: يفوز ${S}.` : "كش مات: تفوز.";
    if (r.mate === "opp") return S ? `كش مات على ${S}.` : "كش مات عليك: تخسر المباراة.";
    if (r.stale) return "خنق: تعادل.";
    const W = r.won.filter((t) => t !== "k"), L = r.lost.filter((t) => t !== "k"); let traded = false;
    for (let i = W.length - 1; i >= 0; i--) { const j = L.indexOf(W[i]); if (j >= 0) { L.splice(j, 1); W.splice(i, 1); traded = true; } } // what both sides gave cancels out
    const tr = traded ? " (بعد المبادلات)" : "";
    if (!W.length && !L.length) return traded ? "مبادلات متكافئة: لا يتغير ميزان المادة." : "لا تتغير المادة.";
    if (r.net > 0) return (L.length ? `${win} ${matWords(W)} مقابل ${matWords(L, GEN)}` : `${win} ${matWords(W)}`) + tr + ".";
    if (r.net < 0) return (W.length ? `${lose} ${matWords(L)} مقابل ${matWords(W, GEN)}` : `${lose} ${matWords(L)}`) + tr + ".";
    return `مبادلة متكافئة: ${matWords(W)} مقابل ${matWords(L, GEN)}.`;
  }
  /* an evaluation in words, for side `me` (cpWhite: White's view; mateStm: mate in n for the side to move of `fen`) */
  function evalWords(cpWhite, me, who = "you") {
    if (cpWhite == null) return "";
    const S = who === "you" ? null : who === "w" ? "الأبيض" : "الأسود"; const O = who === "you" ? "الخصم" : who === "w" ? "الأسود" : "الأبيض";
    const li = (x) => "لل" + x.slice(2); // "الأبيض" -> "للأبيض"
    const e = me === "w" ? cpWhite : -cpWhite; const mine = S ? li(S) : "لك", his = who === "you" ? "للخصم" : li(O);
    if (Math.abs(e) >= 9000) { const n = Math.max(1, Math.round((10000 - Math.abs(e)) / 10)); return e > 0 ? `كش مات ${mine} في ${MVS(n)}` : `كش مات ${his} في ${MVS(n)}`; }
    const a = Math.abs(e), side = e > 0 ? mine : his;
    const w = a < 40 ? "متعادل تقريبًا" : a < 100 ? `أفضل قليلًا ${side}` : a < 250 ? `أفضل ${side}` : a < 500 ? `ميزة كبيرة ${side}` : `ميزة حاسمة ${side}`;
    const shown = who === "you" ? e : cpWhite; // the student's view, or White's view in commentary (the usual + for White)
    const n = Math.abs(shown) < 5 ? "0.0" : (shown > 0 ? "+" : "") + (shown / 100).toFixed(1);
    return `${w} (${n})`;
  }
  /* each move of a line with its main fact: [{num, san, who ("you"/"he" from me's side), text, fen (before), uci}].
     A fork, pin, skewer, discovered attack, removed defender or threat is named only when a later move of the same side
     takes the piece it hit (that is the point of the move); the other side's moves: captures, checks, forced moves. */
  function lineRows(fen, pv, me, { max = 6, solution = false, narrate = false } = {}) {
    const g = new ChessLib(fen); const seq = [];
    for (const u of pv || []) { const f0 = g.fen(); const fx = facts(f0, u, { deep: false }); if (!fx) break; seq.push(fx); umove(g, u); if (g.game_over()) break; }
    const out = [];
    for (let i = 0; i < Math.min(max, seq.length); i++) {
      const fx = seq[i]; const who = narrate ? (fx.me === "w" ? "W" : "B") : fx.me === me ? "you" : "he"; const later = seq.slice(i + 1).filter((y) => y.me === fx.me);
      const taken = (sq) => later.some((y) => y.F.some((f) => f.k === "capture" && f.victim.sq === sq));
      const takenType = (t) => later.some((y) => y.F.some((f) => f.k === "capture" && f.victim.type === t));
      const mates = later.some((y) => y.has("mate"));
      const lastOwn = solution && !seq.slice(i + 1).some((y) => y.me === fx.me) && i === seq.length - 1;
      const gains = lastOwn || lineResult(seqFen(fen, pv, i), pv.slice(i), fx.me).net >= 2;
      const keep = fx.F.filter((f) => {
        if (["mate", "capture", "check", "double", "promote", "stalemate", "forced", "castle", "pinsafe"].includes(f.k)) return true;
        const loud = fx.F.some((x) => ["capture", "check", "double", "mate"].includes(x.k));
        if (who === "he" || (narrate && fx.me !== me)) return f.k === "evade" || (i === 0 && !solution && (["fork", "pin", "skewer", "disc", "hitpinned", "matethreat"].includes(f.k) || !loud && ["threat", "passed", "break", "centre", "develop", "file", "outpost", "square", "opposition"].includes(f.k)));
        if (f.k === "fork") return f.targets.some((t) => t.type !== "k" && (taken(t.sq) || takenType(t.type))) || mates || gains;
        if (f.k === "pin") return taken(f.pinned.sq) || taken(f.behind.sq) || takenType(f.pinned.type) || gains;
        if (f.k === "skewer") return taken(f.behind.sq) || takenType(f.behind.type) || mates || gains;
        if (f.k === "hitpinned") return taken(f.target.sq) || gains;
        if (f.k === "disc") return taken(f.target.sq) || takenType(f.target.type) || mates || gains;
        if (f.k === "removal") return taken(f.guarded.sq) || lastOwn;
        if (f.k === "threat") return taken(f.target.sq) || takenType(f.target.type) || lastOwn;
        if (f.k === "matethreat") return mates || lastOwn;
        if (f.k === "hang") return solution && f.piece.sq === fx.to;
        return !fx.F.some((x) => ["capture", "check", "mate", "fork", "pin", "skewer", "disc", "promote"].includes(x.k)) && !["escape", "defend", "ignores", "allowsmate", "evade"].includes(f.k);
      });
      const fy = Object.assign({}, fx, { F: keep.length ? keep : fx.F.filter((f) => ["escape", "defend", "evade", "quiet"].includes(f.k)) });
      out.push({ num: num(fx.after ? seqFen(fen, pv, i) : fen, fx.san), san: fx.san, who: narrate ? (fx.me === me ? "you" : "he") : who, side: fx.me, uci: fx.uci, fen: seqFen(fen, pv, i), text: say(fy, who, { sac: solution && fx.me === me, max: 2, neg: false }) });
    }
    return out;
  }
  function seqFen(fen, pv, i) { const g = new ChessLib(fen); for (let k = 0; k < i; k++) umove(g, pv[k]); return g.fen(); }
  /* The rows for a wrong move. fen: the position; uci: the student's move; refPv: the engine's line after it (the
     opponent moves first); aCp: the evaluation after it (White's view); bestPv: the right line from fen (the puzzle's
     solution, or the engine's); bCp: its evaluation (White's view); rule: the lesson's rule. */
  const isMateCp = (cp) => cp != null && Math.abs(cp) >= 9000;
  const mateN = (cp) => Math.max(1, Math.round((10000 - Math.abs(cp)) / 10));
  const hard = (r) => /تأخذ|يأخذ|كش مات|ترقّي|يرقّي/.test(r.text);
  const trim = (rows) => { let last = -1; rows.forEach((r, i) => { if (hard(r)) last = i; }); return rows.slice(0, Math.max(last + 1, Math.min(rows.length, 1))); };
  /* the reply's follow-up worth showing: up to the first capture or mate within two more moves */
  const followUp = (rows) => { const j = rows.findIndex((r, i) => i >= 1 && hard(r)); return j >= 1 && j <= 2 ? rows.slice(1, j + 1) : []; };
  function mistake({ fen, uci, refPv = [], aCp = null, bestPv = [], bCp = null, rule = "", ruleTitle = "" }) {
    const me = new ChessLib(fen).turn(); const fx = facts(fen, uci); if (!fx) return [];
    const sv = (cp) => (cp == null ? null : me === "w" ? cp : -cp);
    const eA = sv(aCp), eB = sv(bCp);
    // what the better line had that this move gives up
    const miss = [];
    if (bestPv.length) {
      const bfx = facts(fen, bestPv[0], { deep: false });
      const br0 = lineResult(fen, bestPv, me);
      if (bfx && bfx.has("mate")) miss.push(`تفوّت كش مات في نقلة: ${bfx.san}`);
      else if (br0.mate === "me" || isMateCp(eB) && eB > 0) miss.push(`تفوّت كش مات في ${MVS(br0.mate === "me" ? Math.ceil(br0.plies / 2) : mateN(eB))}`);
      else if (bfx) {
        const c = bfx.get("capture");
        if (c && c.free && c.victim.type !== "p" && !(fx.get("capture") && fx.get("capture").victim.sq === c.victim.sq)) {
          const hits = fx.F.some((f) => (f.k === "threat" && f.target.sq === c.victim.sq) || (f.k === "fork" && f.targets.some((t) => t.sq === c.victim.sq)));
          miss.push(hits ? `تهاجم ${HIS[c.victim.type]} على ${c.victim.sq} بدل أن تأخذه الآن، وهو بلا حماية` : `تفوّت ${HIS[c.victim.type]} على ${c.victim.sq}: كان بلا حماية`);
        }
      }
    }
    let you = say(fx, "you", { negMax: miss.length ? 1 : 2 }); if (miss.length) you = you.replace(/\.$/, "") + (/، لكن /.test(you) ? "، و" : "، لكن ") + miss[0] + ".";
    const rows = [{ k: "you", label: "نقلتك", num: num(fen, fx.san), uci, fen, text: you }];
    if (fx.has("stalemate")) rows.push({ k: "result", label: "النتيجة", text: "خنق: تعادل، وكان الفوز لك." });
    else if (refPv.length) {
      const lr = lineRows(fx.after, refPv.slice(0, 7), me);
      rows.push({ k: "reply", label: "ردّه", num: lr[0] ? lr[0].num : "", uci: refPv[0], fen: fx.after, text: lr[0] ? lr[0].text : "", line: followUp(lr) });
      const r = lineResult(fen, [uci, ...refPv], me); let t;
      const lostWin = eB != null && eA != null && eB >= 150 && eA < 100 && !isMateCp(eA);
      if (r.mate === "opp" || isMateCp(eA) && eA < 0) t = `كش مات عليك${isMateCp(eA) ? ` في ${MVS(mateN(eA))}` : ""}.`;
      else if (r.net < 0) t = lostWin ? resultText(r).replace(/\.$/, "") + "، وميزتك تضيع." : resultText(r);
      else if (lostWin) t = r.net > 0 ? "ما تأخذه في هذا الخط لا يكفي: ميزتك تضيع." : "ميزتك تضيع.";
      else if (r.net > 0 && eA != null && eA < -100) t = "ما تأخذه في هذا الخط لا يكفي: Stockfish يرى موقفك أسوأ.";
      else if (eB != null && eA != null && eB - eA >= 150) t = "موقفك يسوء.";
      else t = resultText(r);
      rows.push({ k: "result", label: "النتيجة", text: t, ev: evalWords(aCp, me) });
    }
    if (bestPv.length) {
      const lr = lineRows(fen, bestPv, me, { max: 7, solution: true }); const br = lineResult(fen, bestPv, me);
      // what the better move avoids that yours did not
      const bfx = facts(fen, bestPv[0]); const avoid = [];
      if (bfx) {
        const am = fx.get("allowsmate"); if (am && !bfx.has("allowsmate")) avoid.push(`ولا ${am.san ? `تسمح بـ${am.san}` : "تسمح بكش مات"}`);
        for (const h of fx.F.filter((f) => f.k === "hang")) if (!bfx.F.some((f) => f.k === "hang" && f.piece.sq === h.piece.sq) && h.piece.sq !== fx.to) avoid.push(`ولا تترك ${MINE[h.piece.type]} على ${h.piece.sq} بلا حماية`);
        const self = fx.F.find((f) => f.k === "hang" && f.piece.sq === fx.to); if (self && !avoid.length && !bfx.F.some((f) => f.k === "hang")) avoid.push("ولا تترك شيئًا يؤخذ");
      }
      let bt = lr[0] ? lr[0].text : ""; if (avoid.length) bt = bt.replace(/\.$/, "") + "، " + avoid.slice(0, 2).join("، ") + ".";
      rows.push({ k: "best", label: "الأفضل", num: lr[0] ? lr[0].num : "", uci: bestPv[0], fen, text: bt });
      const out = br.mate || br.net !== 0 || eB == null ? resultText(br) : eB >= 100 ? "تحافظ على ميزتك." : eB > -100 ? "تحافظ على التوازن." : "أقل خسارة ممكنة في هذا الموقف.";
      rows.push({ k: "then", label: "بعدها", line: trim(lr), text: out, ev: evalWords(bCp, me) });
    }
    if (rule) rows.push({ k: "rule", label: "القاعدة", title: ruleTitle, text: rule });
    return rows;
  }

  /* the rows as HTML. Rows and sub-rows carry the position and move (data-wfen, data-wuci) so a click can show them. */
  const esc = (x) => String(x == null ? "" : x).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const MOVE_RE = /([KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](=[QRBN])?[+#]?|O-O(-O)?[+#]?)(?=[\s.،,:)]|$)/g;
  const fmt = (t) => esc(t).replace(MOVE_RE, '<bdi class="mv">$1</bdi>');
  const evHtml = (ev) => { if (!ev) return ""; const m = ev.match(/^(.*?)\s*\(([^)]+)\)$/); return `<span class="wev">Stockfish: ${esc(m ? m[1] : ev)}${m ? ` <bdi dir="ltr">${esc(m[2])}</bdi>` : ""}</span>`; };
  const tone = { you: "bad", reply: "bad", result: "bad", best: "good", then: "good", rule: "rule" };
  function html(rows, { title = "لماذا؟ سطرًا سطرًا" } = {}) {
    if (!rows || !rows.length) return "";
    const sub = (line, t) => line && line.length ? `<ol class="wsub">${line.map((l) => `<li class="w-${l.who === "you" ? "me" : "him"}" data-wfen="${esc(l.fen)}" data-wuci="${esc(l.uci)}" data-wt="${t}"><bdi class="mv">${esc(l.num)}</bdi> ${fmt(l.text)}</li>`).join("")}</ol>` : "";
    return `<div class="why"><div class="why-h">${esc(title)}</div><ol class="wrows">${rows.map((r) => {
      const t = tone[r.k] || "";
      const head = r.num ? `<bdi class="mv">${esc(r.num)}</bdi> ` : "";
      const click = r.fen && r.uci ? ` data-wfen="${esc(r.fen)}" data-wuci="${esc(r.uci)}" data-wt="${t}"` : "";
      const body = r.k === "then" ? `${sub(r.line, "good")}<b>${fmt(r.text)}</b> ${evHtml(r.ev)}`
        : r.k === "result" ? `<b>${fmt(r.text)}</b> ${evHtml(r.ev)}`
        : r.k === "rule" ? `${r.title ? `<span class="wtl">${esc(r.title)}</span> ` : ""}${fmt(r.text)}`
        : `${head}${fmt(r.text)}${r.k === "reply" ? sub(r.line, "bad") : ""}`;
      return `<li class="wr wr-${r.k} t-${t}"${click}><span class="wl">${esc(r.label)}</span><div class="wt">${body}</div></li>`;
    }).join("")}</ol></div>`;
  }

  /* a solution line as rows (a guided position, a master's move): each move and what it does, then the result */
  function lineHtml(fen, pv, me, { title = "الخط سطرًا سطرًا", max = 8 } = {}) {
    const rows = lineRows(fen, pv, me, { solution: true, max }); if (!rows.length) return "";
    const res = resultText(lineResult(fen, pv, me));
    return `<div class="why wline"><div class="why-h">${esc(title)}</div><ol class="wsub">${rows.map((l, i) => `<li class="w-${l.who === "you" ? "me" : "him"}" data-wi="${i}" data-wfen="${esc(l.fen)}" data-wuci="${esc(l.uci)}" data-wt="${l.who === "you" ? "good" : "bad"}"><bdi class="mv">${esc(l.num)}</bdi> ${fmt(l.text)}</li>`).join("")}</ol><p class="wres"><b>${fmt(res)}</b></p></div>`;
  }

  const W = { facts, say, lineRows, lineResult, resultText, evalWords, mistake, html, lineHtml, matesInOne, NAME, MINE, HIS };
  if (isNode) module.exports = W; else root.Why = W;
})(typeof window !== "undefined" ? window : globalThis);
