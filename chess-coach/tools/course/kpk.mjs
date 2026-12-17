/* Exact win/draw for king + pawn vs king (White has the pawn) by retrograde analysis.
   A promotion wins unless the new queen (or rook) can be taken at once or Black is stalemated (KQK/KRK are won otherwise).
   export solveKPK() -> { result(fen) -> 'win' | 'draw' | null, moves(fen) -> [{san, result}] } for positions with
   exactly white K, white P, black K. Used to check the king-and-pawn drills of Level 2. */
import { createRequire } from 'module';
const require = createRequire(import.meta.url); const { Chess } = require('../../chess.js');
const F = 'abcdefgh'; const name = (s) => F[s & 7] + ((s >> 3) + 1); const sqOf = (n) => (+n[1] - 1) * 8 + F.indexOf(n[0]);
const adj = (a, b) => a !== b && Math.abs((a & 7) - (b & 7)) <= 1 && Math.abs((a >> 3) - (b >> 3)) <= 1;
const KT = Array.from({ length: 64 }, (_, s) => { const o = []; for (let df = -1; df <= 1; df++) for (let dr = -1; dr <= 1; dr++) { if (!df && !dr) continue; const f = (s & 7) + df, r = (s >> 3) + dr; if (f >= 0 && f < 8 && r >= 0 && r < 8) o.push(r * 8 + f); } return o; });
const pawnAtt = (p) => { const o = []; const f = p & 7, r = (p >> 3) + 1; if (r > 7) return o; if (f > 0) o.push(r * 8 + f - 1); if (f < 7) o.push(r * 8 + f + 1); return o; };
/* after a promotion on sq (Black to move): does White win? */
function promoWins(wk, sq, bk, kind) {
  // can Black take the new piece?
  if (adj(bk, sq) && !adj(wk, sq)) return false;
  // attacked squares by the new piece (queen or rook), lines blocked by the white king, through the black king
  const dirs = kind === 'q' ? [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]] : [[1, 0], [-1, 0], [0, 1], [0, -1]];
  const att = new Set(KT[wk]);
  for (const [df, dr] of dirs) { let f = (sq & 7) + df, r = (sq >> 3) + dr; while (f >= 0 && f < 8 && r >= 0 && r < 8) { const s = r * 8 + f; att.add(s); if (s === wk) break; f += df; r += dr; } }
  const inCheck = att.has(bk);
  const escapes = KT[bk].filter((t) => t !== wk && !adj(t, wk) && (!att.has(t) || (t === sq && !adj(wk, sq))));
  if (!escapes.length && !inCheck) return false; // stalemate
  return true; // KQK / KRK: won unless the piece falls at once or stalemate
}
export function solveKPK() {
  const N = 64 * 64 * 64; const idx = (wk, p, bk) => (wk * 64 + p) * 64 + bk;
  const W = new Int8Array(N).fill(-1), B = new Int8Array(N).fill(-1); // 1 = White wins, 0 = draw, -1 unknown
  const legalPos = (wk, p, bk) => wk !== p && p !== bk && wk !== bk && !adj(wk, bk) && (p >> 3) >= 1 && (p >> 3) <= 6;
  const wMoves = (wk, p, bk) => { // -> list of {kind:'pos', i} | {kind:'win'} | {kind:'draw'}
    const o = [];
    for (const t of KT[wk]) if (t !== p && !adj(t, bk) && !pawnAtt(p).includes(t) && t !== bk) o.push({ kind: 'pos', i: idx(t, p, bk), wk: t, p, bk, san: 'K' + name(t) });
    const one = p + 8; if (one !== wk && one !== bk) {
      if ((one >> 3) === 7) o.push({ kind: promoWins(wk, one, bk, 'q') || promoWins(wk, one, bk, 'r') ? 'win' : 'draw', san: name(one) + '=Q' });
      else { o.push({ kind: 'pos', i: idx(wk, one, bk), wk, p: one, bk, san: name(one) }); const two = p + 16; if ((p >> 3) === 1 && two !== wk && two !== bk) o.push({ kind: 'pos', i: idx(wk, two, bk), wk, p: two, bk, san: name(two) }); }
    }
    return o;
  };
  const bInfo = (wk, p, bk) => { const att = new Set([...KT[wk], ...pawnAtt(p)]); const inCheck = pawnAtt(p).includes(bk); const nx = []; let draw = false;
    for (const t of KT[bk]) { if (adj(t, wk) || t === wk) continue; if (t === p) { if (!adj(p, wk)) draw = true; continue; } if (pawnAtt(p).includes(t)) continue; nx.push(idx(wk, p, t)); }
    return { nx, draw, inCheck }; };
  const all = []; for (let wk = 0; wk < 64; wk++) for (let p = 8; p < 56; p++) for (let bk = 0; bk < 64; bk++) if (legalPos(wk, p, bk)) all.push([wk, p, bk]);
  const WM = new Map(), BI = new Map();
  for (const [wk, p, bk] of all) { const i = idx(wk, p, bk); const b = bInfo(wk, p, bk); BI.set(i, b); if (!pawnAtt(p).includes(bk)) WM.set(i, wMoves(wk, p, bk)); }
  for (const [wk, p, bk] of all) { const i = idx(wk, p, bk); const b = BI.get(i); if (b.draw) B[i] = 0; else if (!b.nx.length) B[i] = b.inCheck ? 1 : 0; }
  let changed = true;
  while (changed) { changed = false;
    for (const [i, ms] of WM) { if (W[i] !== -1) continue; if (ms.some((m) => m.kind === 'win' || (m.kind === 'pos' && B[m.i] === 1))) { W[i] = 1; changed = true; } }
    for (const [i, b] of BI) { if (B[i] !== -1) continue; if (b.nx.every((j) => W[j] === 1)) { B[i] = 1; changed = true; } }
  }
  for (const [i] of WM) if (W[i] === -1) W[i] = 0; for (const [i] of BI) if (B[i] === -1) B[i] = 0;
  const parse = (fen) => { const g = new Chess(fen); let wk, p, bk, n = 0; const bd = g.board(); for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) { const c = bd[r][f]; if (!c) continue; n++; const s = (7 - r) * 8 + f; if (c.type === 'k' && c.color === 'w') wk = s; else if (c.type === 'k') bk = s; else if (c.type === 'p' && c.color === 'w') p = s; } return n === 3 && wk != null && bk != null && p != null ? { wk, p, bk, stm: g.turn() } : null; };
  const result = (fen) => { const q = parse(fen); if (!q) return null; const i = idx(q.wk, q.p, q.bk); const v = q.stm === 'w' ? W[i] : B[i]; return v === 1 ? 'win' : v === 0 ? 'draw' : null; };
  const moves = (fen) => { const g = new Chess(fen); return g.moves({ verbose: true }).map((m) => { const h = new Chess(fen); h.move(m); const r = h.in_checkmate() ? 'win' : h.in_draw() ? 'draw' : (h.board().flat().filter(Boolean).length === 3 ? result(h.fen()) : (m.promotion ? (promoWins(sqOf(find(h, 'k', 'w')), sqOf(m.to), sqOf(find(h, 'k', 'b')), m.promotion) ? 'win' : 'draw') : null)); return { san: m.san, result: r }; }); };
  const find = (g, t, c) => { const b = g.board(); for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) { const x = b[r][f]; if (x && x.type === t && x.color === c) return F[f] + (8 - r); } };
  return { result, moves, count: { win: [...WM.keys()].filter((i) => W[i] === 1).length, all: WM.size } };
}
if (process.argv[1] && process.argv[1].endsWith('kpk.mjs')) {
  const S = solveKPK(); console.log('KPK white-to-move positions', S.count.all, 'won', S.count.win, `(${Math.round(100 * S.count.win / S.count.all)}%)`);
  for (const fen of process.argv.slice(2)) console.log(fen, S.result(fen), JSON.stringify(S.moves(fen)));
}
