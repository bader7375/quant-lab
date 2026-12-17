/* Exact distance-to-mate for KQK and KRK by retrograde analysis (no engine guesswork), then a set of
   start positions for the "mate with queen / rook" exercises: White to move, the lone king near the centre,
   not in check, and a real distance to mate. Writes data/course/basic.json: {kqk:[{f,dtm}], krk:[{f,dtm}]}.
   dtm = White's moves to mate with best play on both sides. Run: node tools/course/kxk.mjs */
import fs from 'fs';
const OUT = new URL('../../data/course/basic.json', import.meta.url);
const F = 'abcdefgh'; const name = (s) => F[s & 7] + ((s >> 3) + 1);
const adj = (a, b) => Math.abs((a & 7) - (b & 7)) <= 1 && Math.abs((a >> 3) - (b >> 3)) <= 1;
const KD = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
const kingTo = (s) => KD.map(([df, dr]) => [(s & 7) + df, (s >> 3) + dr]).filter(([f, r]) => f >= 0 && f < 8 && r >= 0 && r < 8).map(([f, r]) => r * 8 + f);
const KT = Array.from({ length: 64 }, (_, s) => kingTo(s));

function solve(kind) {
  const DIRS = kind === 'q' ? KD : KD.slice(0, 4);
  /* squares the piece on p attacks, lines blocked by `blockers` (array of squares) */
  const pieceAtt = (p, blockers) => { const out = []; for (const [df, dr] of DIRS) { let f = (p & 7) + df, r = (p >> 3) + dr; while (f >= 0 && f < 8 && r >= 0 && r < 8) { const s = r * 8 + f; out.push(s); if (blockers.includes(s)) break; f += df; r += dr; } } return out; };
  const idx = (wk, p, bk) => (wk * 64 + p) * 64 + bk;
  const N = 64 * 64 * 64;
  const W = new Int8Array(N).fill(-1); // White to move: moves to mate, -1 unknown
  const B = new Int8Array(N).fill(-1); // Black to move: White's moves to mate, -1 unknown, -2 draw (capture/stalemate)
  const legal = []; // positions with distinct squares and kings apart
  const bInfo = new Array(N); // black-to-move: list of W indices after each black move, or 'draw' markers
  const wMoves = new Array(N);
  for (let wk = 0; wk < 64; wk++) for (let p = 0; p < 64; p++) for (let bk = 0; bk < 64; bk++) {
    if (wk === p || p === bk || wk === bk || adj(wk, bk)) continue;
    const i = idx(wk, p, bk); legal.push(i);
    // Black to move here
    const attNoBk = new Set([...pieceAtt(p, [wk]), ...KT[wk]]); // lines through the black king's square (it is removed)
    const inCheck = pieceAtt(p, [wk, bk]).includes(bk);
    const nexts = []; let draw = false;
    for (const t of KT[bk]) {
      if (t === wk || adj(t, wk)) continue;
      if (t === p) { if (!adj(p, wk)) draw = true; continue; } // takes the unprotected piece: a draw
      if (attNoBk.has(t)) continue;
      nexts.push(idx(wk, p, t));
    }
    bInfo[i] = { nexts, draw, inCheck };
    // White to move here (only legal if Black is not in check)
    if (!inCheck) {
      const wm = [];
      for (const t of KT[wk]) { if (t === p || t === bk || adj(t, bk)) continue; wm.push(idx(t, p, bk)); }
      for (const t of pieceAtt(p, [wk, bk])) { if (t === wk || t === bk) continue; wm.push(idx(wk, t, bk)); }
      wMoves[i] = wm;
    }
  }
  // mates (Black to move, in check, no move) and draws
  for (const i of legal) { const b = bInfo[i]; if (b.draw) B[i] = -2; else if (!b.nexts.length) B[i] = b.inCheck ? 0 : -2; }
  for (let k = 1; k <= 40; k++) {
    let changed = 0;
    for (const i of legal) { if (W[i] !== -1 || !wMoves[i]) continue; if (wMoves[i].some((j) => B[j] === k - 1)) { W[i] = k; changed++; } }
    for (const i of legal) {
      if (B[i] !== -1) continue; const b = bInfo[i];
      let all = true, mx = 0; for (const j of b.nexts) { if (W[j] < 0) { all = false; break; } mx = Math.max(mx, W[j]); }
      if (all) { B[i] = mx; changed++; }
    }
    if (!changed) break;
  }
  return { W, idx, wMoves, legal, bInfo, pieceAtt };
}

function fenOf(kind, wk, p, bk) {
  const rows = []; for (let r = 7; r >= 0; r--) { let row = '', e = 0; for (let f = 0; f < 8; f++) { const s = r * 8 + f; const c = s === wk ? 'K' : s === p ? kind.toUpperCase() : s === bk ? 'k' : null; if (!c) { e++; continue; } if (e) { row += e; e = 0; } row += c; } if (e) row += e; rows.push(row); }
  return rows.join('/') + ' w - - 0 1';
}
let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
const out = {};
for (const kind of ['q', 'r']) {
  const t0 = Date.now(); const S = solve(kind);
  let max = 0, n = 0; for (const i of S.legal) if (S.W[i] > 0) { max = Math.max(max, S.W[i]); n++; }
  const pool = [];
  for (const i of S.legal) {
    const d = S.W[i]; if (d < 0) continue; const bk = i & 63, p = (i >> 6) & 63, wk = i >> 12;
    const kc = Math.abs((bk & 7) - 3.5) + Math.abs((bk >> 3) - 3.5); if (kc > 2) continue; // the lone king in the centre
    if (adj(p, bk)) continue; // the piece is not next to the king at the start
    const minD = kind === 'q' ? 7 : 12; if (d < minD) continue;
    pool.push({ f: fenOf(kind, wk, p, bk), dtm: d });
  }
  const pick = []; const want = 60; const used = new Set();
  while (pick.length < Math.min(want, pool.length)) { const j = Math.floor(rnd() * pool.length); if (used.has(j)) continue; used.add(j); pick.push(pool[j]); }
  pick.sort((a, b) => a.dtm - b.dtm);
  out['k' + kind + 'k'] = pick;
  const hist = {}; for (const x of pick) hist[x.dtm] = (hist[x.dtm] || 0) + 1;
  console.log(`K${kind.toUpperCase()}K: ${n} won positions (White to move), longest mate ${max}; pool ${pool.length}; picked ${pick.length}`, JSON.stringify(hist), `${Date.now() - t0} ms`);
}
fs.writeFileSync(OUT, JSON.stringify({ about: 'Start positions for the queen and rook mates. dtm = moves to mate with best play, by exact retrograde analysis (tools/course/kxk.mjs).', ...out }));
console.log('wrote', OUT.pathname);
