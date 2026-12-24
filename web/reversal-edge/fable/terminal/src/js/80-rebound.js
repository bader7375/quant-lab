/* ---------- Rebound 100 (research round 109): US reversals, on paper. One screen: what it is, how much of it suits your nerves, its list for the next open, its trades, its exam ---------- */
const RB = { size: ["1", "1.5", "2"].includes(store.get("rbsize")) ? store.get("rbsize") : "1", fall: clamp(+(store.get("rbfall") || 15), 10, 40), lead: store.get("rblead") !== "no", pick: null, t: 0, all: false, pot: Math.max(0, +(store.get("rbpot") || 0)) || 0, fee: Math.max(0, +(store.get("rbfee") || 0)) || 0 };
const RSIZE = { "1": ["Normal size", "normal size", 5, 2.5], "1.5": ["1.5 times", "1.5 times the size", 7.5, 3.75], "2": ["Twice the size", "twice the size", 10, 5] };
Object.assign(MEAN, {
  reversal: ["Reversal", "Buying a share after a sharp fall because such falls often come back part of the way in the next days."],
  sp500: ["S&P 500", "The 500 largest US companies held together in one fund. It is the usual yardstick: a plan that does not beat it in growth or in calm is not worth the work."],
  pot: ["Pot", "A part of your money that follows its own rule with its own cash. Here one pot trades Saudi stocks and one trades US shares."],
  wobble: ["Normal swing", "How much this share usually moves in that many days. Counting in normal swings makes a quiet share and a wild one comparable."],
  crash87: ["October 1987", "On 19 October 1987 the S&P 500 fell about 20% in one day, the worst day in its history. It was then a third below its high of that August."],
  crash06: ["The Saudi crash of 2006", "Saudi stocks reached their high in February 2006 and lost more than half of their value by the end of that year."],
  bankrupt: ["Random accounts", "200 made-up accounts that bought random shares from the same list on the same days, with the same sizes and the same way of selling. A rule must beat them to show that its choice matters."]
});
const loadReb = () => !G.db || G.reb ? Promise.resolve(G.reb) : once("reb", () => Promise.all([readDoc("lab/rebound"), readDoc("lab/rebpaper")]).then(d => { G.rebp = d[1]; if (d[0]) G.reb = d[0]; else G.err.reb = "it has not been written yet"; return G.reb; }));
const rbDay = i => { const R = G.reb, d = iso(new Date(utc(R.first).getTime() + 6048e5 * i)); return d > R.asof ? R.asof : d; };
const rbTimes = v => { const x = Math.exp(v / 1000) * 1000; return "SAR " + (x >= 1e5 ? Math.round(x / 1000) * 1000 : x >= 1e4 ? Math.round(x / 100) * 100 : Math.round(x / 10) * 10).toLocaleString("en-US"); };

/* ---- the mixes: a Saudi pot and a US pot, set back to their shares each January. Growth and falls are stored day by day; the drawn line is weekly ---- */
const rbMix = (s, k, h) => { const v = G.reb.mix[`${s}|${k}|${h}`], o = {}; if (!v) return null; G.reb.mixp.forEach((p, i) => { o[p] = { g: v[2 * i], dd: v[2 * i + 1] }; }); return o; };
let rbList = null;
function rbMixes() {                                                         /* need: the mix's own worst fall since 2004 (Saudi crash of 2006 and world crash of 2008 included), or what an October 1987 took from the US pot with the unluckiest of 40 lists of companies, whichever is deeper */
  if (rbList) return rbList; const L = [], C = G.reb.crash;
  for (const s of ["A", "L50", "L75"]) for (const k of ["1", "1.5", "2"]) for (let h = 0; h <= 10; h++) { if ((h === 0 && k !== "1") || (h === 10 && s !== "A")) continue; const m = rbMix(s, k, h); const q = G.reb.hard[`${s}|${k}|${h}`]; if (m) L.push({ s, k, h, m, g: m["2013-26"].g, was: q[0], in: q[1], crash: h / 10 * C.us[k], both: h / 10 * C.us[k] + (1 - h / 10) * C.sa[s], need: Math.max(q[0], h / 10 * C.us[k]) }); }
  return rbList = L;
}
const rbOpen = () => rbMixes().filter(o => RB.lead || o.s === "A");
const rbBest = () => { const L = rbOpen(), a = L.filter(o => o.need <= RB.fall / 100 + .001); return a.length ? a.sort((x, y) => y.g - x.g || x.need - y.need)[0] : L.slice().sort((x, y) => x.need - y.need)[0]; };
const rbNow = () => RB.pick && rbOpen().find(o => `${o.s}|${o.k}|${o.h}` === RB.pick) || rbBest();
function rbPath(o) {
  const R = G.reb, A = R.sa[o.s], U = R.us[o.k], i0 = Math.round((utc(R.sa0) - utc(R.first)) / 6048e5), y = i => rbDay(i0 + i).slice(0, 4), w = o.h / 10; let a = 1 - w, b = w; const v = [1];
  for (let i = 1; i < A.length; i++) { a *= Math.exp((A[i] - A[i - 1]) / 1e4); b *= Math.exp((U[i0 + i] - U[i0 + i - 1]) / 1e3); const t = a + b; v.push(t); if (y(i + 1) !== y(i)) { a = t * (1 - w); b = t * w; } } return { i0, v };
}
const rbWhen = y => y < 2008 ? ["2006", term("crash06", "the Saudi crash of 2006")] : y < 2010 ? ["2008", "the world crash of 2008"] : [String(y), String(y)];
const saWords = s => s === "A" ? "your plan, as it is" : `your plan with the Leaders (${s === "L50" ? 50 : 75}%)`;

/* ---- the screen ---- */
function vRebound() {
  const R = G.reb; if (!R) return `<section class="wrap" style="padding-top:26px"><h1>Rebound 100</h1><p class="sub">${G.err.reb ? "It could not be opened (" + esc(G.err.reb) + "). Reload the page to try again." : "Opening 55 years of prices…"}</p></section>`;
  return `<section class="wrap sec" style="padding-top:8px"><a class="link" href="#strategies">${BACK}All strategies</a>
<div class="row wrapx" style="gap:8px 12px;margin-top:4px"><h1>Rebound 100</h1><span class="chip good">passed its exam</span><span class="chip look">on paper</span></div>
<div class="cols two"><div><p class="sub">Buys big US shares after a sharp drop and sells them after the bounce, about nine days later. This is a ${term("reversal", "reversal")} rule. It watches the 100 most traded shares in New York.</p>
<div class="tools">${seg("rbsize", ["1", "1.5", "2"].map(k => [k, RSIZE[k][0]]), RB.size, "How big each trade is", true)}</div><div id="rbstats">${rbStats()}</div></div>
<div>${fig("fifty", "What SAR 1,000 became since 1972: Rebound 100 against the S&P 500")}<div id="rbkey">${rbKey()}</div></div></div></section>
<section class="wrap sec" id="rbmix"><h2>How deep a fall could you sit through?</h2><p class="sub">Every plan falls now and then. Choose the deepest fall you could watch without selling. You get the tested mix of your Saudi plan and Rebound 100 that grew the most within it.</p>
<div class="cols two" style="margin-top:4px"><div><div class="slide"><label for="rbfall" id="rbfsay"></label><input type="range" id="rbfall" min="10" max="40" step="1" value="${RB.fall}"></div>
<label class="tick"><input type="checkbox" id="rblead"${RB.lead ? " checked" : ""}> May use ${term("leaders", "the Leaders")} in the Saudi part</label><div id="rbout"></div></div>
<div>${fig("rbmap", "Every mix: growth a year against the fall to be ready for")}<p class="note" style="margin-top:8px">Each dot is one mix. Tap one to look at it. The grey line is an ${term("sp500", "S&P 500")} fund with only a part of your money in it. With all of it, the fall was ${pct(R.sp04, 0, false)}, in 2008.</p></div></div>
<div style="margin-top:26px">${fig("rbgrow", "SAR 100,000 since 2013: the mix, your plan alone and the S&P 500")}<div id="rbgkey"></div></div></section>
<section class="wrap sec" id="rbtonight">${rbTonight()}</section>
<section class="wrap sec"><div class="cols two"><div><h2>Its last ${R.trades.length} trades, one by one</h2><p class="sub">The newest finished trades of the tested account, none left out. Tap a bar, or step through them.</p>${fig("rbstrip", "The result of each of the last trades")}<div id="rbtsay"></div></div><div>${fig("rbtrade", "The price of the share around the trade")}${legend([["var(--och)", "bought", "dt"], ["var(--ink)", "sold", "dt"]])}</div></div></section>
<section class="wrap sec"><div class="cols two"><div><h2>Year by year</h2><p class="sub" id="rbysay">${rbYearSay()}</p></div><div>${fig("rbyears", "Each year's result: Rebound 100 above, the S&P 500 below")}</div></div></section>
<section class="wrap sec"><div class="cols two"><div><h2>Its exam</h2><p class="sub">The rule was written down first. Then prices it had never seen were opened once: US shares from 1972 to 1979, and shares of eleven other countries from 1997 to 2000.</p><ul class="gates exam">${[
    ["Money made in both", `US 1972–79 ${pct(.03)} a year, while the S&P 500 once fell 48%. Other countries ${pct(.183)} a year.`],
    ["Small falls", "At most 8.1% and 7.6%. The limit was 15%."],
    [`Better than ${esc("luck")}`, `It beat all 400 ${"random accounts"} in each test.`],
    ["Survives bad conditions", "Still made money with double costs, and when every trade came one day late."],
    ["Not a lucky setting", "All 54 neighbour settings made money too."],
    ["Can be followed by hand", "Read evening by evening since 2004, it gave the same 2,298 trades."],
    ["Checked afterwards: not a lucky list of companies", "A third of the companies was taken away at random, 40 times. It made money every time, in every period since 1980."]].map(g => `<li><i class="mk y">✓</i><span><b>${g[0]}</b><small>${g[1]}</small></span></li>`).join("")}</ul></div>
<div><h2>What failed before it</h2><ul class="gates exam">${[
    ["Round 107: 700 US shares and 39 countries", "Its average trade made money in 32 of the 39 countries, but the account fell 27% in the US and 33% abroad. That is too deep."],
    ["Round 108: the 100 most traded shares", "In October 1987 it fell 26%, because it could hold 20 shares when the crash came."],
    ["Saudi shares", "The same rule lost 2.5% a year on Saudi shares. Do not use it there."]].map(g => `<li><i class="mk no">×</i><span><b>${g[0]}</b><small>${g[1]}</small></span></li>`).join("")}</ul><p class="note">Round 109 changed one thing: at most 8 shares in calm weather. That is the rule on this screen.</p>
<details><summary>The exact rule</summary><ul class="list limits"><li><b>The list.</b> Each evening, the 100 US-listed shares with the most money traded in the last 60 sessions.</li><li><b>The weather.</b> The average of these 100 over 60 sessions, in normal swings. Above −0.59 is calm.</li><li><b>Calm.</b> Buy a share that is in the strongest fifth over 120 sessions and just dropped 1.5 normal swings or more in 3 days. Strongest first, at most 3 a day and 8 at once.</li><li><b>Not calm.</b> Buy a share that fell far below its normal (stretch of −2.22 or lower). Deepest first, at most 2 a day and 20 at once.</li><li><b>Selling.</b> At the next open after the price bounced 1 normal swing in 3 days, or after 20 sessions. There is no stop-loss.</li></ul></details>
<details><summary>All years in numbers</summary><div id="rbper">${rbPer()}</div></details></div></div></section>
<section class="wrap sec"><div class="cols two"><div><h2>Before any real money</h2><ul class="list limits">
<li><b>You need a cheap US account.</b> The test takes 0.4% for each trade. With 1.5% almost nothing is left (${pct(.014)} a year at normal size).</li>
<li><b>A crash can come in one day.</b> In ${term("crash87", "October 1987")} it fell 14.5% at normal size and 28% at twice the size. With other companies in the list it was up to 20% and 39%. Be ready for the deeper one. There is no stop-loss, because stops made it worse.</li>
<li><b>Most of the money waits.</b> On average only 14% is in shares at normal size, and 28% at twice the size. The test gives the waiting money nothing. In a low-risk money market fund, normal size would have made ${pct(.101)} a year since 1972 instead of ${pct(.062)}.</li>
<li><b>Dead companies are missing.</b> The list was made in 2026, so firms that went bankrupt are not in it. If 1 in 100 bad-weather buys had gone to zero, growth would have been ${pct(.055)} a year instead of ${pct(.062)}.</li>
<li><b>US tax.</b> When the owner dies, US law can tax US shares worth more than $60,000. Ask your broker or a tax adviser before the US part grows that large.</li>
<li><b>It is new.</b> Its paper record starts on 24 December 2026. No real money has followed it.</li></ul></div>
<div><h2>Can your account carry it?</h2><p class="sub">A fixed fee eats small trades. Type what your broker takes.</p>
<div class="pair" style="margin-top:14px"><label><span class="mut" style="font-size:14px">US pot, in riyals</span><input id="rbpot" class="fld" inputmode="numeric" autocomplete="off" placeholder="like 50000" value="${RB.pot || ""}"></label><label><span class="mut" style="font-size:14px">Fee per order, in $</span><input id="rbfee" class="fld" inputmode="decimal" autocomplete="off" placeholder="0 or 1.99" value="${RB.fee || ""}"></label></div><div id="rbcost">${rbCost()}</div></div></div></section>`;
}
function mRebound() { if (!G.reb) { if (!G.err.reb) loadReb().then(() => { if (G.view === "rebound") paint(true); }); return; } rbOut(); rbTradeSay(); }

const rbKey = () => legend([["var(--och)", "Rebound 100, " + RSIZE[RB.size][1]], ["var(--mut)", "S&P 500"]]);
function rbStats() {
  const R = G.reb, p = R.per[RB.size]["1972-2026"], s = R.per.sp["1972-2026"], f = R.feel[RB.size], z = RSIZE[RB.size];
  return `<div class="stats four" style="grid-template-columns:repeat(2,minmax(0,1fr))">${stat(`<span class="up">${pct(p[0])}</span>`, term("growth", "growth a year"), `S&P 500: ${pct(s[0])}`)}${stat(pct(p[1], 1, false), term("fall", "worst fall"), `S&P 500: ${pct(s[1], 1, false)}`)}${stat(num(f.py, 0), "trades a year", `from ${f.fewest[1]} to ${f.most[1]}`)}${stat(pct(f.win, 0, false), "of its trades won", `average trade ${pct(f.avg)}`)}</div>
<p class="note">US prices from 1972 to 2026, after costs. In calm weather each trade takes ${num(z[2], z[2] % 1 ? 1 : 0)}% of the money, in bad weather ${num(z[3], z[3] % 1 ? 2 : 0).replace(/0$/, "")}%.${RB.size === "1" ? " This is the size that passed the exam." : " A bigger size is the same rule with bigger trades: more growth, deeper falls."} With other companies in the list the worst fall was up to ${pct(R.crash.us[RB.size], 0, false)}.</p>`;
}
function rbPer() {
  const R = G.reb, P = Object.keys(R.per.sp), cell = q => `<td><b class="${tone(q[0])}">${pct(q[0])}</b><br><small class="mut">fell ${pct(q[1], 1, false)}</small></td>`;
  return `<table><thead><tr><th></th><th>Rebound 100<br>${RSIZE[RB.size][1]}</th><th>S&P 500</th></tr></thead><tbody>${P.map(p => `<tr><td class="nw">${p.replace("-", "–")}</td>${cell(R.per[RB.size][p])}${cell(R.per.sp[p])}</tr>`).join("")}</tbody></table><p class="note">Growth a year, and the worst fall inside those years. The S&P 500 has no dividends before 1980.</p>`;
}

/* ---- 55 years on one picture: every step up the scale is ten times the money ---- */
FIG.fifty = (el, W) => {
  const R = G.reb, n = R.n, a = R.us[RB.size], s = R.us.sp, H = W < 560 ? 372 : 430, L = 2, Q = 58, T = 12, A1 = H - 124, F0 = H - 94, F1 = H - 26, hi = Math.max(...a, ...s) + 260, lo = Math.min(...a, ...s) - 120, x = i => L + (W - L - Q) * i / (n - 1), y = v => A1 - (A1 - T) * (v - lo) / (hi - lo), g_ = Math.max(1, Math.floor(n / (W * 1.3)));
  const fall = v => { let p = -1e9; return v.map(q => { p = Math.max(p, q); return Math.exp((q - p) / 1000) - 1; }); }, fa = fall(a), fs = fall(s), thin = (v, low) => { const o = []; for (let i = 0; i < n; i += g_) { const e = Math.min(n, i + g_); let k = e - 1; if (low) for (let j = i; j < e; j++) if (v[j] < v[k]) k = j; o.push([k, v[k]]); } return o; }, fl = Math.min(...fa, ...fs) * 1.03, yf = v => F0 + (F1 - F0) * v / fl;
  let g = ""; [[0, "1,000"], [2302.6, "10,000"], [4605.2, "100,000"], [6907.8, "1 million"]].filter(q => q[0] < hi).forEach(q => { g += `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(y(q[0]))}" y2="${f1(y(q[0]))}"/>` + txt(W - Q + 6, y(q[0]) + 4.5, q[1]); });
  for (let Y = 1980; Y <= 2020; Y += 10) g += txt(x(Math.round((Y - 1972) * 52.18)), H - 6, Y, { a: "middle" });
  g += txt(L, T + 8, "SAR 1,000 in 1972 became", { c: "ink2" }) + txt(L, F0 - 8, "below its last high", { c: "ink2" }) + `<line class="grid" x1="${L}" x2="${W - Q}" y1="${F0}" y2="${F0}"/>` + [-.25, -.5].filter(v => v > fl).map(v => `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(yf(v))}" y2="${f1(yf(v))}"/>` + txt(W - Q + 6, yf(v) + 4.5, pct(v, 0))).join("");
  const ln = (v, c, f, wd, low) => `<path d="${path(thin(v, low).map(q => [x(q[0]), f(q[1])]))}" fill="none" stroke="var(--${c})" stroke-width="${wd}" stroke-linejoin="round"/>`, ar = (v, c, op) => { const q = thin(v, true); return `<path d="${path(q.map(z => [x(z[0]), yf(z[1])]))}L${f1(x(n - 1))} ${F0}L${L} ${F0}Z" fill="var(--${c})" opacity="${op}"/>`; };
  g += ar(fs, "mut", .3) + ar(fa, "och", .85) + ln(s, "mut", y, 1.6) + ln(a, "och", y, 2.4);
  el.innerHTML = svg(W, H, g, "SAR 1,000 since 1972 on a scale where each line is ten times the one below: Rebound 100 and the S&P 500, with their falls underneath");
  cross(el, n, x, T, F1, k => ({ y: Math.min(y(a[k]), y(s[k])), dots: [[y(s[k]), "var(--mut)"], [y(a[k]), "var(--och)"]], html: `<b>${dfull(rbDay(k))}</b><br>SAR 1,000 became<br>${rbTimes(a[k])} with Rebound<br>${rbTimes(s[k])} with the S&P 500${fs[k] < -.02 || fa[k] < -.02 ? `<br>below the last high: ${pct(fa[k], 0)} and ${pct(fs[k], 0)}` : ""}` }));
};

/* ---- the mix you could sit through ---- */
function rbOut() {
  const o = rbNow(), R = G.reb, el = $("#rbout"); if (!el || !o) return; const P = ["2013-19", "2020-26", "2023-26"], z = rbMix("A", "1", 0), sp = {}; R.mixp.forEach((p, i) => { sp[p] = { g: R.sp13[2 * i], dd: R.sp13[2 * i + 1] }; }); const all = o.m["2013-26"], us = o.h * 10, base = G.acct || 1e5;
  $("#rbfsay").innerHTML = `<b>A fall of ${RB.fall}%</b><span class="mut">: ${sar(base)} shows ${sar(base * (1 - RB.fall / 100))} for a while</span>`; $("#rbfall").setAttribute("aria-valuetext", RB.fall + " percent");
  const nA = o.s === "A" ? 9 : 59, per = (us < 100 ? nA : 0) + (us ? 102 : 0);
  el.innerHTML = `<div class="stats" style="grid-template-columns:repeat(3,minmax(0,1fr));margin-top:10px">${stat(`<span class="up">${pct(all.g)}</span>`, term("growth", "growth a year"), "2013 to 2026")}${stat(pct(o.need, 0, false), "fall to be ready for", o.crash >= o.was ? "a crash like 1987" : "as in " + rbWhen(o.in)[0])}${stat((per > 20 ? "~" : "") + (per > 20 ? Math.round(per / 10) * 10 : per), "trades a year", us && us < 100 ? "both parts" : us ? "US" : "Saudi")}</div>
<div class="mixbar" role="img" aria-label="${100 - us}% Saudi, ${us}% US">${us < 100 ? `<i style="flex:${100 - us};background:var(--pet)"></i>` : ""}${us ? `<i style="flex:${us};background:var(--och)"></i>` : ""}</div>
<div class="mixwho">${us < 100 ? `<span><b>${100 - us}% Saudi</b> ${saWords(o.s)}</span>` : "<span></span>"}${us ? `<span style="text-align:right"><b>${us}% US</b> Rebound 100, ${RSIZE[o.k][1]}</span>` : ""}</div>
<table style="margin-top:12px"><thead><tr><th></th>${P.map(p => `<th>${yrs(p)}</th>`).join("")}</tr></thead><tbody><tr><td>${term("growth", "Growth a year")}</td>${P.map(p => `<td><b class="${tone(o.m[p].g)}">${pct(o.m[p].g)}</b></td>`).join("")}</tr><tr class="sm"><td>your plan alone</td>${P.map(p => `<td>${pct(z[p].g)}</td>`).join("")}</tr><tr class="sm"><td>S&P 500</td>${P.map(p => `<td>${pct(sp[p].g)}</td>`).join("")}</tr>
<tr><td>${term("fall", "Worst fall")}</td>${P.map(p => `<td><b>${pct(o.m[p].dd, 1, false)}</b></td>`).join("")}</tr><tr class="sm"><td>your plan alone</td>${P.map(p => `<td>${pct(z[p].dd, 1, false)}</td>`).join("")}</tr><tr class="sm"><td>S&P 500</td>${P.map(p => `<td>${pct(sp[p].dd, 1, false)}</td>`).join("")}</tr></tbody></table>
<h3 style="margin-top:22px">Bad times to be ready for</h3><ul class="list bad">${[[`Its deepest fall since 2004, in ${rbWhen(o.in)[1]}`, o.was, "plum"], us ? [`New York crashes as in ${term("crash87", "October 1987")}`, o.crash, "plum"] : 0, us && us < 100 ? ["Both crashes at the same time", o.both, "plum"] : 0, ["All your money in an S&P 500 fund, in 2008", R.sp04, "mut"]].filter(Boolean).map(q => `<li><span>${q[0]}</span><b>${pct(q[1], 0, false)}</b><i style="width:${(100 * q[1] / .6).toFixed(1)}%;background:var(--${q[2]})"></i></li>`).join("")}</ul>
<p class="note">${us ? `The US part also did better lately than over 55 years (${pct(R.per[o.k]["2020-26"][0])} against ${pct(R.per[o.k]["1972-2026"][0])} a year), so expect less than this table. ` : ""}${!RB.pick && (R.same[RB.lead ? "1" : "0"] || []).includes(RB.fall) ? "Choosing again each January with only the past in hand gave this same mix every year since 2009. " : ""}The parts are set back to their shares each January. Tested on past prices, after costs. Nothing changes without your yes.</p>`;
  $("#rbgkey").innerHTML = legend([["var(--plum)", "this mix"], ["var(--pet)", "your plan alone"], ["var(--mut)", "S&P 500"]]); redraw("rbmap", "rbgrow");
}
FIG.rbmap = (el, W) => {
  const L_ = rbOpen(), o = rbNow(), R = G.reb, H = Math.round(clamp(W * .82, 290, 400)), L = 38, Q = 8, T = 16, B = 40, mx = .42, hi = Math.max(...L_.map(q => q.g)) * 1.14, x = v => L + (W - L - Q) * v / mx, y = v => T + (H - T - B) * (1 - v / hi), lim = RB.fall / 100, plan = rbMixes().find(q => q.s === "A" && q.h === 0);
  let g = `<rect x="${f1(x(lim))}" y="${T - 8}" width="${f1(W - Q - x(lim))}" height="${H - T - B + 8}" fill="var(--dnbg)" opacity=".55"/>`;
  steps(0, hi, 4).forEach(v => { g += `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(y(v))}" y2="${f1(y(v))}"/>` + txt(L - 6, y(v) + 4.5, pct(v, 0, false), { a: "end" }); }); [0, .1, .2, .3, .4].forEach(v => { g += txt(x(v), H - B + 19, pct(v, 0, false), { a: v ? "middle" : "start" }); });
  g += txt(W - Q, H - 4, "the fall to be ready for", { a: "end", c: "ink2" }) + `<line x1="${f1(x(lim))}" x2="${f1(x(lim))}" y1="${T - 8}" y2="${H - B}" stroke="var(--dn)" stroke-width="2"/>` + (x(lim) < W - 120 ? txt(W - Q - 6, H - B - 10, "too deep for you", { a: "end", f: "var(--dnink)" }) : "");
  const sp = R.sppart.map(q => [q[1], q[0]]), cut = sp.findIndex(q => q[0] > mx), e_ = sp[cut], d_ = sp[cut - 1], f_ = (mx - d_[0]) / (e_[0] - d_[0]), sl = sp.slice(0, cut).concat([[mx, d_[1] + f_ * (e_[1] - d_[1])]]); g += `<path d="${path(sl.map(q => [x(q[0]), y(q[1])]))}" fill="none" stroke="var(--mut)" stroke-width="2"/>` + txt(W - Q, y(sl[sl.length - 1][1]) + 52, "S&P 500 fund", { a: "end", c: "halo strong" });
  L_.forEach(q => { const on = q.need <= lim + .001; g += `<circle cx="${f1(x(q.need))}" cy="${f1(y(q.g))}" r="4" fill="var(--plum)" opacity="${on ? .55 : .2}"/>`; });
  const X0 = x(plan.need), Y0 = y(plan.g); g += `<circle cx="${f1(X0)}" cy="${f1(Y0)}" r="7" fill="var(--pet)" stroke="var(--bg)" stroke-width="2"/>` + txt(X0 - 12, Y0 + 5, "your plan", { a: "end", c: "halo strong" });
  const cx = x(o.need), cy = y(o.g); g += `<circle cx="${f1(cx)}" cy="${f1(cy)}" r="9" fill="var(--plum)" stroke="var(--bg)" stroke-width="2"/><circle cx="${f1(cx)}" cy="${f1(cy)}" r="13" fill="none" stroke="var(--plum)" stroke-width="2"/>` + txt(clamp(cx, L + 34, W - 40), cy - 20 < 12 ? cy + 32 : cy - 20, pct(o.g), { a: "middle", c: "strong halo" });
  el.innerHTML = svg(W, H, g, "Every mix as a dot: growth a year against the fall to be ready for"); const s = $("svg", el); s.style.cursor = "pointer";
  s.addEventListener("click", e => { const r = s.getBoundingClientRect(), k = W / r.width, ex = (e.clientX - r.left) * k, ey = (e.clientY - r.top) * k; let b = 34, m = null; L_.forEach(q => { const d = Math.hypot(x(q.need) - ex, y(q.g) - ey); if (d < b) { b = d; m = q; } }); if (m) { RB.pick = `${m.s}|${m.k}|${m.h}`; rbOut(); } });
};
FIG.rbgrow = (el, W) => {
  const o = rbNow(), M = rbPath(o), Z = rbPath(rbMixes().find(q => q.s === "A" && q.h === 0)), S0 = G.reb.us.sp, S_ = M.v.map((_, i) => Math.exp((S0[M.i0 + i] - S0[M.i0]) / 1000)), n = M.v.length, H = W < 560 ? 350 : 380, L = 2, Q = 46, T = 12, A1 = H - 118, F0 = H - 88, F1 = H - 24, fall = v => { let p = 0; return v.map(q => { p = Math.max(p, q); return q / p - 1; }); }, fM = fall(M.v), fZ = fall(Z.v), fS = fall(S_);
  const hi = Math.log(Math.max(...M.v, ...Z.v, ...S_) * 1.04), lo = Math.log(Math.min(1, ...M.v, ...Z.v, ...S_) * .97), x = i => L + (W - L - Q) * i / (n - 1), y = v => A1 - (A1 - T) * (Math.log(v) - lo) / (hi - lo), fl = Math.min(-.05, ...fM, ...fZ, ...fS) * 1.04, yf = v => F0 + (F1 - F0) * v / fl; let g = "", last = "";
  [1, 1.5, 2, 3, 4, 5, 6].filter(v => Math.log(v) < hi).filter((v, i, a) => i === 0 || y(a[i - 1]) - y(v) > 16).forEach(v => { g += `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(y(v))}" y2="${f1(y(v))}"/>` + txt(W - Q + 6, y(v) + 4.5, Math.round(v * 100) + "k"); });
  M.v.forEach((_, i) => { const Y = rbDay(M.i0 + i).slice(0, 4); if (Y !== last) { if (last && +Y % (W < 560 ? 3 : 2) === 0) g += txt(x(i), H - 5, Y, { a: "middle" }); last = Y; } });
  g += txt(L, F0 - 8, "below its last high", { c: "ink2" }) + `<line class="grid" x1="${L}" x2="${W - Q}" y1="${F0}" y2="${F0}"/>` + steps(fl, 0, 3).filter(v => v < -1e-9).map(v => txt(W - Q + 6, yf(v) + 4.5, pct(v, 0))).join("");
  const line = (v, c, f, wd) => `<path d="${path(v.map((q, i) => [x(i), f(q)]))}" fill="none" stroke="var(--${c})" stroke-width="${wd}" stroke-linejoin="round"/>`, ar = (v, c, op) => `<path d="${path(v.map((q, i) => [x(i), yf(q)]))}L${f1(x(n - 1))} ${F0}L${L} ${F0}Z" fill="var(--${c})" opacity="${op}"/>`;
  g += ar(fS, "mut", .25) + ar(fM, "plum", .55) + line(fZ, "pet", yf, 1.5) + line(S_, "mut", y, 1.6) + line(Z.v, "pet", y, 2) + line(M.v, "plum", y, 2.6);
  el.innerHTML = svg(W, H, g, "SAR 100,000 since 2013: the mix, your plan alone and the S&P 500, with their falls underneath");
  cross(el, n, x, T, F1, k => ({ y: Math.min(y(M.v[k]), y(S_[k])), dots: [[y(S_[k]), "var(--mut)"], [y(Z.v[k]), "var(--pet)"], [y(M.v[k]), "var(--plum)"]], html: `<b>${dfull(rbDay(M.i0 + k))}</b><br>this mix: ${sar(1e5 * M.v[k])}${fM[k] < -.005 ? ` (${pct(fM[k], 0)})` : ""}<br>your plan: ${sar(1e5 * Z.v[k])}${fZ[k] < -.005 ? ` (${pct(fZ[k], 0)})` : ""}<br>S&P 500: ${sar(1e5 * S_[k])}${fS[k] < -.005 ? ` (${pct(fS[k], 0)})` : ""}` }));
};

/* ---- the list for the next New York open ---- */
function rbTonight() {
  const p = G.rebp; if (!p) return `<h2>Its list</h2><p class="sub">No list has been written yet.</p>`;
  const old = daysBetween(p.asof, iso(new Date())) > 4, no = a => a.length ? a.map(q => `<b>${esc(tidy(q.name))}</b> (${esc(q.sym)})`).join(", ") : "", b = no(p.buys), s = no(p.sells), near = p.shares.slice().map(r => ({ r, gap: p.calm ? (r[3] >= p.lead ? r[4] - p.dip : 99) : r[5] - p.deep })).filter(q => q.gap < 90).sort((a, z) => a.gap - z.gap), lo = -4, hi = 3, X_ = v => clamp((v - lo) / (hi - lo) * 100, 1, 99), n = p.eq.length, open = p.pos.length;
  return `<div class="cols two"><div><h2>${b || s ? "Its orders" : "Nothing to buy, nothing to sell"}</h2><p class="sub">For the New York open of ${day(p.next)}, on paper.${old ? "" : ` ${p.calm ? "The US weather is calm, so it looks for strong shares after a sharp dip." : "The US weather is not calm, so it buys only deep falls."}`} ${!b ? (p.calm ? "No strong share dropped far enough." : "No share of the 100 fell far enough.") : ""}</p>
${old ? `<p class="note"><span class="chip look">Old list</span> It was written after the close of ${dfull(p.asof)}. It is not renewed by itself yet.</p>` : ""}${b ? `<p class="sub">Buy ${b}.</p>` : ""}${s ? `<p class="sub">Sell ${s}.</p>` : ""}
<div class="gauge" role="img" aria-label="US weather ${num(p.weather, 2)}, calm starts at −0.59"><i style="left:${X_(p.line)}%;right:0;background:var(--w0)"></i><i style="left:0;width:${X_(p.line)}%;background:var(--w2)"></i><b style="left:${X_(p.weather)}%"></b></div><div class="ends"><span>not calm: buys deep falls</span><span>calm: buys dips of strong shares</span></div>
<p class="note">US weather ${num(p.weather, 2)}. Calm starts at −0.59. ${open ? `It holds ${ways(open, "share")} on paper.` : "It holds nothing on paper."} ${n > 1 ? `The paper account since ${dfull(p.first)}: ${pct(p.eq[n - 1][1] - 1)}.` : `The paper account starts now.`}</p></div>
<div><h3>${p.calm ? "Strong shares nearest to a buy" : "Shares nearest to a buy"}</h3><p class="note" style="margin-top:4px">${p.calm ? `The 3-day move in ${term("wobble", "normal swings")}. It buys at −1.50 or lower.` : `How far each one is from its normal, in ${term("wobble", "normal swings")}. It buys at −2.22 or lower.`}</p><ul class="list" style="margin-top:10px">${near.slice(0, RB.all ? 100 : 5).map(q => { const v = p.calm ? q.r[4] : q.r[5], line = p.calm ? p.dip : p.deep; return `<li class="srow"><span><span class="t">${esc(tidy(q.r[1]))}</span><span class="s">${esc(q.r[0])} · $${px(q.r[2])}</span></span><span class="mid"><span class="sbar" aria-hidden="true"><i style="${v < 0 ? `right:50%;width:${clamp(-v / 4 * 50, 1, 50)}%;background:var(--och)` : `left:50%;width:${clamp(v / 4 * 50, 1, 50)}%;background:var(--w1)`}"></i><b style="left:${50 + line / 4 * 50}%"></b></span></span><span class="v"><b>${num(v, 2)}</b></span></li>`; }).join("")}</ul>${near.length > 5 ? `<button type="button" class="link" data-rball="1">${RB.all ? "Show fewer" : p.calm ? `Show all ${near.length} strong shares` : `Show all ${near.length}`}</button>` : ""}</div></div>`;
}

/* ---- real trades: a strip of results to tap, and the price around the chosen one ---- */
FIG.rbstrip = (el, W) => {
  const L = G.reb.trades.slice().reverse(), n = L.length, H = 150, T = 18, B = 20, v = L.map(t => t.net), hi = Math.max(...v), lo = Math.min(...v), y = q => T + (H - T - B) * (hi - q) / (hi - lo), sw = W / n, bw = Math.max(2, Math.min(12, sw - 2)), cur = n - 1 - RB.t; let g = `<rect x="${f1(sw * cur - 1)}" y="0" width="${f1(sw + 2)}" height="${H - B + 6}" rx="4" fill="var(--surf2)"/><line x1="0" x2="${W}" y1="${f1(y(0))}" y2="${f1(y(0))}" stroke="var(--line2)"/>`;
  L.forEach((t, i) => { const a = y(Math.max(t.net, 0)), h = Math.max(1.5, Math.abs(y(t.net) - y(0))); g += `<rect x="${f1(sw * (i + .5) - bw / 2)}" y="${f1(a)}" width="${f1(bw)}" height="${f1(h)}" rx="1.5" fill="var(--${t.net >= 0 ? "up" : "dn"})"/>`; });
  g += txt(0, H - 3, dshort(L[0].x)) + txt(W, H - 3, dshort(L[n - 1].x), { a: "end" }); el.innerHTML = svg(W, H, g, "The result of each of the last " + n + " trades, oldest first"); const s = $("svg", el), at = e => { const r = s.getBoundingClientRect(); return clamp(Math.floor((e.clientX - r.left) / r.width * n), 0, n - 1); }, set = e => { const t = n - 1 - at(e); if (t !== RB.t) { RB.t = t; rbTradeSay(); redraw("rbtrade"); redraw("rbstrip"); } }; s.style.cursor = "pointer"; s.addEventListener("click", set);
};
function rbTradeSay() {
  const el = $("#rbtsay"), L = G.reb.trades, t = L[RB.t]; if (!el) return; const won = L.filter(q => q.net > 0).length;
  el.innerHTML = `<div class="row" style="margin-top:10px;gap:4px"><button type="button" class="ic" data-rbt="1" aria-label="The trade before this one"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><span class="gr"><b>${esc(tidy(t.n))}</b> <span class="mut">${esc(t.s)}</span></span><b class="tn ${tone(t.net)}" style="font-size:22px">${pct(t.net)}</b><button type="button" class="ic" data-rbt="-1" aria-label="The trade after this one"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></div>
<p class="sub" style="margin-top:4px;min-height:5.9em">${t.k === 0 ? `Calm weather. The share was stronger than ${Math.min(99, Math.round(100 * t.up))} in 100 others over half a year, then dropped ${num(-t.z3, 1)} ${term("wobble", "normal swings")} in three days.` : `Bad weather. The share had fallen ${num(-t.S, 1)} ${term("wobble", "normal swings")} below its normal, deeper than almost all others.`} Bought at the open on ${dshort(t.b)} at $${px(t.bp)}, sold on ${dshort(t.x)} at $${px(t.xp)}.</p><p class="note" style="margin-top:6px">${won} of these ${L.length} trades made money. Over 55 years it was ${pct(G.reb.feel["1"].win, 0, false)}. A winner made ${pct(G.reb.feel["1"].gain)} on average, a loser lost ${pct(-G.reb.feel["1"].loss, 1, false)}.</p>`;
}
FIG.rbtrade = (el, W) => {
  const t = G.reb.trades[RB.t], c = t.c.map(v => v / 1000 * t.bp / (t.pb / 1000)), n = c.length, H = 300, L = 2, Q = 50, T = 26, B = 24, hi = Math.max(...c, t.bp, t.xp), lo = Math.min(...c, t.bp, t.xp), pad = (hi - lo) * .1, x = i => L + (W - L - Q) * i / (n - 1), y = v => T + (H - T - B) * (hi + pad - v) / (hi - lo + 2 * pad), X1 = x(t.bi - .5), X2 = x(t.xi - .5), Y1 = y(t.bp), Y2 = y(t.xp), col = t.net >= 0 ? "up" : "dn";
  let g = steps(lo, hi, 4).map(v => `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(y(v))}" y2="${f1(y(v))}"/>` + txt(W - Q + 6, y(v) + 4.5, "$" + (hi >= 20 ? Math.round(v) : v.toFixed(1)))).join("") + `<rect x="${f1(X1)}" y="${T - 14}" width="${f1(X2 - X1)}" height="${H - T - B + 14}" fill="var(--${col}bg)"/>`;
  g += `<path d="${path(c.map((v, i) => [x(i), y(v)]))}" fill="none" stroke="var(--ink2)" stroke-width="2" stroke-linejoin="round"/><line x1="${f1(X1)}" y1="${f1(Y1)}" x2="${f1(X2)}" y2="${f1(Y2)}" stroke="var(--${col})" stroke-width="2.5" stroke-dasharray="5 4"/><circle cx="${f1(X1)}" cy="${f1(Y1)}" r="7" fill="var(--och)" stroke="var(--bg)" stroke-width="2"/><circle cx="${f1(X2)}" cy="${f1(Y2)}" r="7" fill="var(--ink)" stroke="var(--bg)" stroke-width="2"/>`;
  const wide = X2 - X1 > 96; g += txt(clamp(wide ? X1 : (X1 + X2) / 2, 50, W - Q - 20), 10, pct(t.net), { a: "middle", c: "strong", f: `var(--${col}ink)` }) + txt(L, H - 5, dshort(t.d0)) + txt(clamp(X1, 60, W - Q - 60), H - 5, dshort(t.b), { a: "middle" }) + (X2 - X1 > 60 ? txt(Math.min(X2, W - Q - 22), H - 5, dshort(t.x), { a: "middle" }) : "");
  el.innerHTML = svg(W, H, g, `${tidy(t.n)}: bought ${dshort(t.b)}, sold ${dshort(t.x)}, ${pct(t.net)}`);
  cross(el, n, x, T, H - B, k => ({ y: y(c[k]), dots: [[y(c[k]), "var(--ink2)"]], html: `<b>${k < t.bi ? ways(t.bi - k, "session") + " before the buy" : k < t.xi ? "day " + (k - t.bi + 1) + " of the trade" : ways(k - t.xi + 1, "session") + " after the sale"}</b><br>closed at $${px(c[k])}` }));
};

/* ---- each year: two strips on the same scale ---- */
function rbYearSay() { const R = G.reb, f = R.feel[RB.size], s = R.feel.sp; return `At ${RSIZE[RB.size][1]} it lost money in <b>${f.lose} of 54 years</b>; the worst was ${pct(f.badyear[1])} in ${f.badyear[0]}. The ${term("sp500", "S&P 500")} lost in ${s.lose} years; the worst was ${pct(s.badyear[1])} in ${s.badyear[0]}. The longest wait for a new high was ${num(f.wait)} years, against ${num(s.wait)} for the S&P 500.`; }
FIG.rbyears = (el, W) => {
  const R = G.reb, a = R.years[RB.size], s = R.years.sp, n = a.length, H = 320, T = 20, B = 22, G_ = 34, hi = Math.max(...a, ...s) * 1.02, lo = Math.min(...a, ...s) * 1.02, h1 = (H - T - B - G_) / 2, sw = W / n, bw = Math.max(2, sw - 1.6), row = (v, top, c) => { const y = q => top + h1 * (hi - q) / (hi - lo); return `<line x1="0" x2="${W}" y1="${f1(y(0))}" y2="${f1(y(0))}" stroke="var(--line2)"/>` + v.map((q, i) => { const A = y(Math.max(q, 0)), z = Math.max(1, Math.abs(y(q) - y(0))); return `<rect x="${f1(sw * i + .8)}" y="${f1(A)}" width="${f1(bw)}" height="${f1(z)}" rx="1" fill="var(--${q < 0 ? "dn" : c})"/>`; }).join(""); };
  let g = txt(0, 12, "Rebound 100, " + RSIZE[RB.size][1], { c: "strong" }) + row(a, T, "och") + txt(0, T + h1 + G_ - 8, "S&P 500", { c: "strong" }) + row(s, T + h1 + G_, "mut"); for (let Y = 1980; Y <= 2020; Y += 10) g += txt(sw * (Y - R.years.y0 + .5), H - 4, Y, { a: "middle" });
  el.innerHTML = svg(W, H, g, "The result of each year since 1972, Rebound 100 above and the S&P 500 below, on the same scale"); cross(el, n, i => sw * (i + .5), T, H - B, i => ({ y: T, html: `<b>${R.years.y0 + i}</b><br>Rebound ${pct(a[i])}<br>S&P 500 ${pct(s[i])}` }));
};

/* ---- fees against the size of a trade ---- */
function rbCost() {
  if (!RB.pot) return `<p class="note">The dollar is fixed at SAR 3.75. The smallest trade is 2.5% of the pot, or 5% at twice the size.</p>`;
  const line = (k, t) => { const a = RB.pot * RSIZE[k][3] / 100, c = 2 * RB.fee * 3.75 / a, fine = c <= .002, no = c > .004; return `<li><i class="mk ${no ? "no" : fine ? "y" : ""}">${no ? "×" : fine ? "✓" : "~"}</i><span><b>${t}</b><small>The smallest trade is ${sar(a)}. Fees take ${pct(c, 2, false)} of it. ${no ? "That is more than the whole 0.4% the test allows: too expensive." : fine ? "That leaves room inside the 0.4% of the test." : "That is most of the 0.4% the test allows. The gap between buying and selling prices comes on top."}</small></span></li>`; };
  return `<ul class="gates exam">${line("1", "Normal size")}${line("2", "Twice the size")}</ul><p class="note">Ask your broker about the fee for changing riyals into dollars too. Change a larger amount once, not for every trade.</p>`;
}
const RBTAP = {
  rbsize: v => { RB.size = v; store.set("rbsize", v); $$("[data-rbsize]").forEach(b => b.setAttribute("aria-pressed", b.dataset.rbsize === v)); $("#rbstats").innerHTML = rbStats(); $("#rbkey").innerHTML = rbKey(); $("#rbysay").innerHTML = rbYearSay(); $("#rbper").innerHTML = rbPer(); redraw("fifty", "rbyears"); },
  rball: () => { RB.all = !RB.all; $("#rbtonight").innerHTML = rbTonight(); },
  rbt: v => { const n = G.reb.trades.length; RB.t = (RB.t + +v + n) % n; rbTradeSay(); redraw("rbtrade", "rbstrip"); }
};
Object.assign(CHANGE, { rblead: (v, el) => { RB.lead = el.checked; store.set("rblead", RB.lead ? "yes" : "no"); RB.pick = null; rbOut(); } });
Object.assign(INPUT, { rbfall: v => { RB.fall = +v; RB.pick = null; store.set("rbfall", v); rbOut(); }, rbpot: v => { RB.pot = Math.max(0, +String(v).replace(/[^0-9.]/g, "") || 0); store.set("rbpot", RB.pot); $("#rbcost").innerHTML = rbCost(); }, rbfee: v => { RB.fee = Math.max(0, +String(v).replace(",", ".").replace(/[^0-9.]/g, "") || 0); store.set("rbfee", RB.fee); $("#rbcost").innerHTML = rbCost(); } });
/* the way in, from the list of strategies */
const rbCard = () => `<a class="mcard" href="#rebound" style="margin:18px 0 0"><span class="row wrapx" style="gap:6px 10px"><b class="t">Rebound 100: US reversals</b><span class="chip good">passed its exam</span><span class="chip look">on paper</span></span><span class="d">Buys big US shares after a sharp drop, sells after the bounce. About 100 trades a year. See which mix with your Saudi plan suits you, and its list for the next open.</span><span class="link">Open Rebound 100</span></a>`;
