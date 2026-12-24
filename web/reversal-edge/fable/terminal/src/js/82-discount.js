/* ---------- the discount rebound (research round 114): US funds of bonds, bought when their price falls far below what is inside them. A result page: nothing here is a daily list, nothing has been started ---------- */
const DS = { pay: clamp(+(store.get("dspay") || 85), 75, 99), inside: 0, t: 0, per: "2020-26" };
Object.assign(MEAN, {
  fundbox: ["Closed-end fund", "A company that owns a basket of bonds or shares and does nothing else. You buy a piece of it on the exchange like a share. Every evening it publishes what the basket is worth."],
  worth: ["Worth", "What is really inside the fund, for each of its shares, counted by the company every evening."],
  dgap: ["Gap", "How far the price is below the worth. A gap of 9% means you pay 91 for 100 inside."],
  bills: ["US government bills", "Lending money to the US government for a few months. About as safe as it gets, with a small return. The waiting money of this test earns it."],
  score: ["Learned score", "A computer model that looked at every fund on every day of the past and learned which facts came before a good next few weeks. Each January it learns again, and only from the years before."],
  boxluck: ["Random accounts", "400 made-up accounts that bought random funds of the same kind on the same days and sold them the same way. A rule must beat them to show that its choice matters."],
  payouts: ["Payouts", "The interest a fund collects from its bonds and hands to its owners, usually every month."]
});
const loadDisc = () => !G.db || G.disc ? Promise.resolve(G.disc) : once("disc", () => readDoc("lab/discount").then(d => { if (d) G.disc = d; else G.err.disc = "it has not been written yet"; return G.disc; }));
const dsDay = i => { const D = G.disc, d = iso(new Date(utc(D.w0).getTime() + 6048e5 * i)); return d > D.asof ? D.asof : d; };
const dsMoney = v => { const x = 1e5 * Math.exp(v / 1000); return "SAR " + (Math.round(x / 1000) * 1000).toLocaleString("en-US"); };
const DKIND = { bond: "bonds", muni: "bonds of US cities and states", preferred: "preferred shares" };

function vDiscount() {
  const D = G.disc; if (!D) return `<section class="wrap" style="padding-top:26px"><h1>The discount rebound</h1><p class="sub">${G.err.disc ? "It could not be opened (" + esc(G.err.disc) + "). Reload the page to try again." : "Opening 22 years of prices…"}</p></section>`;
  const f = D.feel, p = D.per, n = D.trades.length, gone = Object.values(D.yrs).filter(v => v > 0).length, years = Object.keys(D.yrs).length;
  return `<section class="wrap sec" style="padding-top:8px"><a class="link" href="#strategies">${BACK}All strategies</a>
<div class="row wrapx" style="gap:8px 12px;margin-top:4px"><h1>The discount rebound</h1><span class="chip look">6 of 7 lines held</span><span class="chip">not started</span></div>
<div class="cols two"><div><p class="sub">Some US ${term("fundbox", "funds")} are boxes full of bonds. Every evening the box is counted, so everyone knows its ${term("worth", "worth")}. When people are afraid, they sell the box for much less. This rule buys then, and sells when the price is normal again.</p>
${fig("dsbox", "A box with 100 inside, and what people pay for it")}<div id="dsboxsay"></div>
<div class="slide" style="margin-top:8px"><label for="dspay" id="dspsay"></label><input type="range" id="dspay" min="75" max="99" step="1" value="${DS.pay}"></div>
<div class="mut" style="font-size:14px;margin-top:6px">What happens inside the box</div><div class="tools" style="margin-top:6px">${seg("dsin", [["0", "Nothing"], ["-10", "It loses 10"], ["5", "It gains 5"]], String(DS.inside), "What happens inside the box", true)}</div></div>
<div><h2>SAR 100,000 since 2005</h2><p class="note" style="margin-top:6px">On past prices, after costs. The right part (2020 to 2026) are years the rule had never seen.</p>${fig("dsgrow", "What SAR 100,000 became since 2005: the discount rebound, the average fund of this kind and the S&P 500")}${legend([["var(--plum)", "the discount rebound"], ["var(--w1)", "all these funds, always held"], ["var(--mut)", "S&P 500"]])}</div></div>
<div class="stats four" style="grid-template-columns:repeat(auto-fit,minmax(140px,1fr));margin-top:26px">${stat(`<span class="up">${pct(p.rule["2020-26"][0])}</span>`, term("growth", "growth a year"), "2020 to 2026")}${stat(pct(p.rule["2020-26"][1], 1, false), term("fall", "worst fall"), "March 2020")}${stat(num(f.year, 0), "trades a year", `about ${num(f.held, 0)} days each`)}${stat(pct(f.win, 0, false), "of its trades won", `average trade ${pct(f.avg)}`)}</div></section>
<section class="wrap sec"><div class="cols two"><div><h2>Period by period</h2><p class="sub">Only about a third of the money is at work at a time. The rest waits in ${term("bills", "US government bills")}.</p><div id="dstable">${dsTable()}</div></div>
<div><h2>What people paid for 100 inside</h2><p class="sub">The boxes get cheapest when people panic. On ${dfull(D.asof)} the average fund cost <b>${num(100 * (1 + D.gaps.now), 0)}</b>, the least since ${MON[+D.gaps.since.slice(5, 7) - 1]} ${D.gaps.since.slice(0, 4)}. The picture shows the lowest evening of each week.</p>${fig("dsgaps", "What the average fund cost for 100 of worth, every week since 2005")}</div></div></section>
<section class="wrap sec"><div class="cols two"><div><h2>The learned score</h2><p class="sub">Every evening a ${term("score", "learned score")} puts all ${f.funds} funds in order. Here they are in ten groups, and what each group did in the next 20 days against the average fund.</p>${fig("dsstairs", "Result of the next 20 sessions for each tenth of the score, years 2020 to 2026")}${legend([["var(--up)", "years it had never seen, 2020–2026", "bx"], ["var(--ink)", "practice years, 2005–2019", ""]])}
<p class="note">The better the score, the better the next weeks, step by step. The best group beat the worst one in ${gone === years ? `each of the ${years} years` : `${gone} of ${years} years`}.</p>${fig("dsyears", "The best group minus the worst group, each year")}</div>
<div><h2>What it looks at</h2><p class="sub">${D.n_ind} facts about each fund, in seven families. The bar shows how much of its choice comes from each.</p><ul class="list bad" style="margin-top:12px">${D.use.slice().sort((a, b) => b.v - a.v).map(u => `<li><span><b>${esc(u.t)}</b><br><small class="mut">${esc(u.s)}</small></span><b>${pct(u.v, 0, false)}</b><i style="width:${(100 * u.v / Math.max(...D.use.map(q => q.v))).toFixed(1)}%;background:var(--plum)"></i></li>`).join("")}</ul>
<p class="note">Without the published worth it does not work: with prices alone, the best group beat the others by less than the costs. More facts (73 instead of ${D.n_ind}) did not help either.</p></div></div></section>
<section class="wrap sec"><div class="cols two"><div><h2>Its exam: one line failed</h2><p class="sub">The seven lines were written down before the years 2020 to 2026 were opened, once.</p><ul class="gates exam">${DSLINES().map(g => `<li><i class="mk ${g[2] ? "y" : "no"}">${g[2] ? "✓" : "×"}</i><span><b>${g[0]}</b><small>${g[1]}</small></span></li>`).join("")}</ul><p class="note">After the exam I found two of the funds with a wrong worth. I took them out and ran everything again. The same lines held, and the numbers here are the corrected ones.</p></div>
<div><h2>What can still go wrong</h2><ul class="list limits">
<li><b>A panic hits it too.</b> From ${dshort(D.fall.a)} to ${dfull(D.fall.b)} it lost ${pct(D.fall.dd, 1, false)}. It was back at its old high on ${dfull(D.fall.c)}. Its worst single trade lost ${pct(-f.worst, 0, false)}.</li>
<li><b>It is no protection.</b> In most weeks it moves with US shares. Bonds in the box do not change that.</li>
<li><b>Costs decide.</b> The test takes 0.4% for each trade. At 0.8% the skill of the score is used up. It needs a broker with about $1 an order or less.</li>
<li><b>It is work.</b> ${Math.round(100 - 100 * f.none)} of 100 evenings had something to do, ${Math.floor(f.orders)} or ${Math.ceil(f.orders)} orders each.</li>
<li><b>US tax.</b> The US usually keeps 30% of ${term("payouts", "payouts")} to people abroad. With that, 2020–26 was ${pct(.102)} a year instead of ${pct(.110)}.</li>
<li><b>Interest.</b> These funds earn interest from bonds, and many borrow money. If you avoid interest, skip this one.</li>
<li><b>Missing funds.</b> Yahoo drops funds that closed or merged. Most of them paid out their worth, a few collapsed. In a hard test where 2 of 100 trades lost 80%, only ${pct(.005)} a year was left.</li></ul></div></div></section>
<section class="wrap sec"><div class="cols two"><div><h2>Its last ${n} trades, one by one</h2><p class="sub">The newest finished trades of the tested account, none left out. Tap a bar, or step through them.</p>${fig("dsstrip", "The result of each of the last trades")}<div id="dstsay"></div></div><div>${fig("dstrade", "Price and worth of the fund around the trade")}${legend([["var(--plum)", "price"], ["var(--ink2)", "worth"], ["var(--ochbg)", "the gap", "bx"], ["var(--och)", "bought", "dt"], ["var(--ink)", "sold", "dt"]])}</div></div></section>
<section class="wrap sec"><h2>In your whole account</h2><p class="sub">What different shares of your money would have done. Each part keeps its own pot, set back to its share every January.</p><div class="tools" style="margin-top:14px">${seg("dsper", ["2013-19", "2020-26", "2023-26", "2005-26"].map(q => [q, yrs(q)]), DS.per, "Years", true)}</div><div id="dsacct">${dsAcct()}</div></section>
<section class="wrap sec"><div class="cols two"><div><h2>If you say yes</h2><ul class="list limits"><li><b>It starts on paper.</b> Its own account with no real money. A new list for New York appears here every morning, with the others.</li><li><b>The rule stays frozen.</b> Its daily list already gives the same 4,864 trades as the test, evening by evening.</li><li><b>It keeps its own pot.</b> That is what the failed line teaches.</li><li><b>Then we wait.</b> Late December and January are often its best weeks, so a good start proves little. Judge it after about 200 trades.</li></ul></div>
<div><h2>What failed the same night</h2><ul class="gates exam">${DSFAIL.slice(0, 5).map(dsFailRow).join("")}</ul><details><summary>${DSFAIL.length - 5} more that failed</summary><ul class="gates exam">${DSFAIL.slice(5).map(dsFailRow).join("")}</ul></details></div></div>
<details><summary>The exact rule</summary><ul class="list limits"><li><b>The funds.</b> US closed-end funds of bonds, city bonds and preferred shares, with a worth on at least 230 of the last 270 days, a price of $2 or more and at least $0.5 million traded on a middle day.</li><li><b>The score.</b> The average place of two models (a straight line and 1,000 small decision trees), which guess the next 5, 10, 20 and 40 days. They learn again each January.</li><li><b>Buying.</b> The best 5 in 100 of all scored funds, best first, at most 4 a day and 20 at once. Each gets 2.5% of the money.</li><li><b>Selling.</b> At the next open after the score drops below the middle. No stop-loss.</li></ul></details>
<details><summary>All years in numbers</summary><table><thead><tr><th></th><th>This rule</th><th>All these funds</th><th>S&P 500</th></tr></thead><tbody>${Object.entries(D.years).reverse().map(([y, v]) => `<tr><td>${y}</td><td><b class="${tone(v[0])}">${pct(v[0])}</b></td><td>${pct(v[2])}</td><td>${pct(v[1])}</td></tr>`).join("")}</tbody></table></details></section>`;
}
const dsFailRow = g => `<li><i class="mk no">×</i><span><b>${g[0]}</b><small>${g[1]}</small></span></li>`;
const DSFAIL = [
  ["A trend rule for the waiting money", `Bonds, gold, oil and shares, each held only while rising: ${pct(.039)} a year since 2020, with a fall of 13%. Bills did ${pct(.027)} without any fall.`],
  ["The twins", `Preferred shares and small bonds of the same company, bought when one falls behind the others: ${pct(.130)} a year since 2020, but with a fall of 22.7%. Two of its nine lines failed.`],
  ["A brake for the discount rebound", `Past years alone would have picked a weak brake with bigger places. It fell 19.2% in 2020–26; without it the fall was 14.8%.`],
  ["Insurance against crashes", `A fund that rises when US shares fall, held in storms: ${pct(.073)} a year instead of ${pct(.091)} in 2013–19.`],
  ["A book of the best Gulf shares", `The Saudi score's recipe in Kuwait, Qatar and Dubai: ${pct(.049)} a year since 2020. Random picks did just as well.`],
  ["Your own plan in the Gulf", "In Kuwait, Qatar and Dubai it chose better shares than chance, but it lost money in 2006–12. So it stopped before the exam."],
  ["The Saudi score, taught by the Gulf too", "Its order became a little better in every window, but not for fallen stocks, the ones your plan buys. The score stays as it is."],
  ["The Saudi score, taught by 24 other countries", "No better than the one you have, on the practice years."],
  ["Another kind of learner for the Saudi score", "Neural networks and straight lines beside the decision trees: no better in both windows."],
  ["Is the storm over?", "A learned score for the end of a storm was right in 6 of 10 tests. Seven were needed."],
  ["Sudden big moves in US shares", "The learned score could tell what to avoid, not what to buy."],
  ["US sectors by trend", `${pct(.055)} a year with a fall of 55%.`],
  ["The S&P 500 only in calm weather", `${pct(.043)} a year with a fall of 49%.`],
  ["Prices alone, without the worth", "Not enough left after costs. So the discount rebound cannot be copied to shares that publish no worth."]];
const DSLINES = () => { const p = G.disc.per; return [
  ["It cannot share one pot with Rebound 100", `Together they earned more, ${pct(.215)} against ${pct(.157)} a year. But the worst fall became 23.2% instead of 13.9%, and only 3 points more were allowed. Both fall in the same weeks.`, 0],
  ["It made money, and more than bills", `${pct(p.rule["2020-26"][0])} a year in 2020–26 and ${pct(p.rule["2023-26"][0])} in 2023–26. Bills: ${pct(p.bill["2020-26"][0])} and ${pct(p.bill["2023-26"][0])}.`, 1],
  ["Its fall stayed inside the limit", `${pct(p.rule["2020-26"][1], 1, false)}. The limit was 20%.`, 1],
  ["Its choice matters", "Each trade beat the other funds of its kind by 1.15 points on average, after costs. Half a point was needed.", 1],
  [`It beat luck`, `Better than all 400 random accounts. The best of them made ${pct(.02)} a year.`, 1],
  ["It survives bad conditions", `${pct(.083)} a year with double costs, ${pct(.097)} when every order came one day late.`, 1],
  ["It never looked ahead", "With all later data cut off, in 2021 and again in 2024, it gave exactly the same trades.", 1]]; };
function mDiscount() { if (!G.disc) { if (!G.err.disc) loadDisc().then(() => { if (G.view === "discount") paint(true); }); return; } dsBoxSay(); dsTradeSay(); }

/* ---- the box: 100 small squares ---- */
const dsUsual = () => Math.round(100 * (1 + G.disc.gaps.mean)), dsBack = () => dsUsual() * (100 + DS.inside) / 100 / DS.pay - 1;
FIG.dsbox = (el, W) => {
  const c = 20, r = 5, lid = 26, s = Math.min(30, (W - 16) / c), w = s * c + 16, x0 = 8, h = s * r + 16, H = h + lid + 4, inn = 100 + Math.min(0, DS.inside), us = Math.round(dsUsual() * inn / 100); let g = "";
  g += `<path d="M2 ${lid + 2}L${f1(w * .13)} 5H${f1(w * .87)}L${f1(w - 2)} ${lid + 2}" fill="var(--surf)" stroke="var(--line2)" stroke-width="2" stroke-linejoin="round"/><rect x="1" y="${lid}" width="${f1(w - 2)}" height="${f1(h)}" rx="6" fill="var(--surf)" stroke="var(--line2)" stroke-width="2"/>`;
  for (let i = 0; i < 100; i++) { const X_ = x0 + Math.floor(i / r) * s, Y_ = lid + 8 + (r - 1 - i % r) * s, z = s - 2.5, k = i >= inn ? "gone" : i < DS.pay ? "paid" : i < us ? "win" : "miss"; g += k === "gone" ? `<path d="M${f1(X_ + z * .3)} ${f1(Y_ + z * .3)}l${f1(z * .4)} ${f1(z * .4)}m0 ${f1(-z * .4)}l${f1(-z * .4)} ${f1(z * .4)}" stroke="var(--dn)" stroke-width="1.6" stroke-linecap="round"/>` : `<rect x="${f1(X_ + 1.25)}" y="${f1(Y_ + 1.25)}" width="${f1(z)}" height="${f1(z)}" rx="3" ${k === "miss" ? 'fill="none" stroke="var(--mut)" stroke-width="1.2"' : `fill="var(--${k === "paid" ? "pet" : "och"})"`}/>`; }
  el.innerHTML = svg(W, H, g, `A box with 100 inside. You pay ${DS.pay}, people usually pay ${dsUsual()}`);
};
function dsBoxSay() {
  const el = $("#dsboxsay"); if (!el) return; const U = dsUsual(), v = dsBack(), inn = 100 + DS.inside, back = Math.round(U * inn / 100), win = Math.max(0, back - DS.pay), low = G.disc.gaps.lows, at = q => Math.round(100 * (1 + q));
  $("#dspsay").innerHTML = `<b>You pay ${DS.pay} for 100 inside</b>`; $("#dspay").setAttribute("aria-valuetext", `${DS.pay} for 100 inside`);
  el.innerHTML = `<div class="key"><span><i class="bx" style="--c:var(--pet)"></i>you pay ${DS.pay}</span>${win ? `<span><i class="bx" style="--c:var(--och)"></i>${win} to win back</span>` : ""}<span><i class="bx ho" style="--c:var(--mut)"></i>usually missing</span>${DS.inside < 0 ? `<span><b class="dn">×</b>lost inside</span>` : ""}</div>
<p class="sub" style="min-height:4.6em">People usually pay ${U}.${DS.inside ? ` ${DS.inside < 0 ? "Now the inside falls to 90" : "Now the inside grows to 105"}, so the usual price becomes ${back}.` : ""} When the price is usual again, you ${v >= 0 ? "have made" : "have lost"} <b class="${tone(v)}">${pct(Math.abs(v), 1, false)}</b>${!DS.inside && v > 0 ? ", even if nothing inside got better" : DS.inside < 0 && v > -.1 && DS.pay < U ? ", while the box itself lost 10%" : ""}.</p>
<p class="note" style="margin-top:4px">On ${dfull(low[0][1])} the average fund cost ${at(low[0][2])}, on ${dfull(low[1][1])} it cost ${at(low[1][2])}.</p>`;
}

/* ---- numbers by period ---- */
function dsTable() {
  const p = G.disc.per, P = ["2013-19", "2020-26", "2023-26"], row = (k, t, cls = "") => `<tr class="${cls}"><td>${t}</td>${P.map(q => `<td><b class="${cls ? "" : tone(p[k][q][0])}">${pct(p[k][q][0])}</b><br><small class="mut">${p[k][q][1] ? "fell " + pct(p[k][q][1], 0, false) : "no fall"}</small></td>`).join("")}</tr>`;
  return `<table style="margin-top:14px"><thead><tr><th></th>${P.map(q => `<th>${yrs(q)}</th>`).join("")}</tr></thead><tbody>${row("rule", "<b>The discount rebound</b>")}${row("peer", "All these funds, always held", "dim")}${row("bill", "US bills", "dim")}${row("A", "Your plan alone", "dim")}${row("sp", "S&P 500", "dim")}</tbody></table><p class="note">Growth a year, and the worst fall inside those years. The rule was chosen on the years up to 2019.</p>`;
}

/* ---- growth since 2005, with the falls underneath ---- */
FIG.dsgrow = (el, W) => {
  const D = G.disc, n = D.n, R_ = D.week.rule, A = D.week.peer, S = D.week.sp, H = W < 560 ? 360 : 400, L = 2, Q = 46, T = 12, A1 = H - 118, F0 = H - 88, F1 = H - 24, hi = Math.max(...R_, ...A, ...S) + 90, lo = Math.min(0, ...R_, ...A, ...S) - 60, x = i => L + (W - L - Q) * i / (n - 1), y = v => A1 - (A1 - T) * (v - lo) / (hi - lo), fall = v => { let p = -1e9; return v.map(q => { p = Math.max(p, q); return Math.exp((q - p) / 1000) - 1; }); }, fR = fall(R_), fA = fall(A), fS = fall(S), fl = Math.min(...fR, ...fA, ...fS) * 1.03, yf = v => F0 + (F1 - F0) * v / fl, k0 = D.week.rule.findIndex((_, i) => dsDay(i) >= "2020-01-01");
  let g = `<rect x="${f1(x(k0))}" y="${T - 8}" width="${f1(W - Q - x(k0))}" height="${f1(F1 - T + 8)}" fill="var(--surf)"/>` + txt(W - Q - 7, A1 - 8, W < 420 ? "never seen" : "years it had never seen", { a: "end", c: "ink2" });
  [[-693, "50k"], [0, "100k"], [693, "200k"], [1386, "400k"], [2079, "800k"]].filter(q => q[0] > lo && q[0] < hi).forEach(q => { g += `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(y(q[0]))}" y2="${f1(y(q[0]))}"/>` + txt(W - Q + 6, y(q[0]) + 4.5, q[1]); });
  for (let Y = 2005; Y <= 2025; Y += W < 560 ? 5 : 4) g += txt(x(Math.max(0, Math.round((Y - 2005) * 52.18))), H - 5, Y, { a: Y === 2005 ? "start" : "middle" });
  g += txt(L, F0 - 8, "below its last high", { c: "ink2" }) + `<line class="grid" x1="${L}" x2="${W - Q}" y1="${F0}" y2="${F0}"/>` + [-.25, -.5].filter(v => v > fl).map(v => `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(yf(v))}" y2="${f1(yf(v))}"/>` + txt(W - Q + 6, yf(v) + 4.5, pct(v, 0))).join("");
  const ln = (v, c, wd) => `<path d="${path(v.map((q, i) => [x(i), y(q)]))}" fill="none" stroke="var(--${c})" stroke-width="${wd}" stroke-linejoin="round"/>`, ar = (v, c, o) => `<path d="${path(v.map((q, i) => [x(i), yf(q)]))}L${f1(x(n - 1))} ${F0}L${L} ${F0}Z" fill="var(--${c})" opacity="${o}"/>`;
  g += ar(fS, "mut", .28) + ar(fA, "w1", .4) + ar(fR, "plum", .9) + ln(S, "mut", 1.6) + ln(A, "w1", 1.8) + ln(R_, "plum", 2.6);
  el.innerHTML = svg(W, H, g, "SAR 100,000 since 2005: the discount rebound, all funds of this kind and the S&P 500, with their falls underneath");
  const b = v => v < -.02 ? ` (${pct(v, 0)})` : "";
  cross(el, n, x, T, F1, k => ({ y: Math.min(y(R_[k]), y(S[k]), y(A[k])), dots: [[y(S[k]), "var(--mut)"], [y(A[k]), "var(--w1)"], [y(R_[k]), "var(--plum)"]], html: `<b>${dfull(dsDay(k))}</b><br>this rule: ${dsMoney(R_[k])}${b(fR[k])}<br>all these funds: ${dsMoney(A[k])}${b(fA[k])}<br>S&P 500: ${dsMoney(S[k])}${b(fS[k])}` }));
};

/* ---- what the average fund cost for 100 inside ---- */
FIG.dsgaps = (el, W) => {
  const D = G.disc, v = D.gap.map(q => 100 + q / 10), n = v.length, H = W < 560 ? 270 : 300, L = 2, Q = 34, T = 14, B = 24, hi = 106, lo = Math.min(...v) - 2, x = i => L + (W - L - Q) * i / (n - 1), y = q => T + (H - T - B) * (hi - q) / (hi - lo), U = 100 * (1 + D.gaps.mean);
  let g = [100, 90, 80].filter(q => q > lo).map(q => `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(y(q))}" y2="${f1(y(q))}"/>` + txt(W - Q + 6, y(q) + 4.5, q)).join("");
  g += `<path d="${path(v.map((q, i) => [x(i), y(Math.min(q, 100))]))}L${f1(x(n - 1))} ${f1(y(100))}L${L} ${f1(y(100))}Z" fill="var(--och)" opacity=".28"/><path d="${path(v.map((q, i) => [x(i), y(q)]))}" fill="none" stroke="var(--och)" stroke-width="2" stroke-linejoin="round"/><line x1="${L}" x2="${W - Q}" y1="${f1(y(100))}" y2="${f1(y(100))}" stroke="var(--ink2)" stroke-width="1.5"/>`;
  for (let Y = 2005; Y <= 2025; Y += W < 560 ? 5 : 4) g += txt(x(Math.max(0, Math.round((Y - 2005) * 52.18))), H - 5, Y, { a: Y === 2005 ? "start" : "middle" });
  g += txt(L, y(100) - 7, "100 inside", { c: "ink2 halo" }); const mark = (a, b, t, an, dx) => { let k = -1; v.forEach((q, i) => { const d = dsDay(i); if (d >= a && d <= b && (k < 0 || q < v[k])) k = i; }); if (k < 0) return ""; return `<circle cx="${f1(x(k))}" cy="${f1(y(v[k]))}" r="4.5" fill="var(--och)" stroke="var(--bg)" stroke-width="2"/>` + txt(x(k) + dx, y(v[k]) + 5, t + " " + num(v[k], 0), { a: an, c: "strong halo" }); };
  g += mark("2008-09-01", "2008-12-31", "2008:", "start", 10) + mark("2020-03-01", "2020-04-30", "2020:", "end", -10) + `<circle cx="${f1(x(n - 1))}" cy="${f1(y(v[n - 1]))}" r="5.5" fill="var(--och)" stroke="var(--bg)" stroke-width="2"/>` + txt(x(n - 1), y(v[n - 1]) + 22, dshort(D.asof) + ": " + num(v[n - 1], 0), { a: "end", c: "strong halo" });
  el.innerHTML = svg(W, H, g, `What the average fund cost for 100 of worth since 2005. Usually ${num(U, 0)}, on ${dfull(D.asof)} ${num(v[n - 1], 0)}`); cross(el, n, x, T, H - B, k => ({ y: y(v[k]), dots: [[y(v[k]), "var(--och)"]], html: `<b>Week to ${dfull(dsDay(k))}</b><br>${num(v[k], 1)} for 100 inside` }));
};

/* ---- the staircase of the score ---- */
FIG.dsstairs = (el, W) => {
  const a = G.disc.dec.exam, b = G.disc.dec.design, H = 250, T = 22, B = 26, hi = Math.max(...a, ...b) * 1.08, lo = Math.min(...a, ...b) * 1.08, y = q => T + (H - T - B) * (hi - q) / (hi - lo), sw = W / 10, bw = Math.min(46, sw - 6), x = i => sw * (i + .5);
  let g = `<line x1="0" x2="${W}" y1="${f1(y(0))}" y2="${f1(y(0))}" stroke="var(--line2)"/>`;
  a.forEach((q, i) => { const A = y(Math.max(q, 0)), h = Math.max(1.5, Math.abs(y(q) - y(0))); g += `<rect x="${f1(x(i) - bw / 2)}" y="${f1(A)}" width="${f1(bw)}" height="${f1(h)}" rx="3" fill="var(--${q >= 0 ? "up" : "dn"})"/>`; });
  b.forEach((q, i) => { g += `<line x1="${f1(x(i) - bw / 2 - 1)}" x2="${f1(x(i) + bw / 2 + 1)}" y1="${f1(y(q))}" y2="${f1(y(q))}" stroke="var(--bg)" stroke-width="5"/><line x1="${f1(x(i) - bw / 2 - 1)}" x2="${f1(x(i) + bw / 2 + 1)}" y1="${f1(y(q))}" y2="${f1(y(q))}" stroke="var(--ink)" stroke-width="2.4"/>`; });
  g += txt(x(9) + bw / 2, y(a[9]) - 7, pct(a[9]), { a: "end", c: "strong", f: "var(--upink)" }) + txt(x(0) - bw / 2, y(0) - 7, pct(a[0]), { c: "strong", f: "var(--dnink)" }) + txt(0, H - 4, "worst scores") + txt(W, H - 4, "best scores", { a: "end" });
  el.innerHTML = svg(W, H, g, "The next 20 sessions of each tenth of the score, against the average fund"); cross(el, 10, x, T, H - B, i => ({ y: T, html: `<b>Group ${i + 1} of 10</b><br>2020–2026: ${pct(a[i], 2)}<br>2005–2019: ${pct(b[i], 2)}<br>against the average fund, in 20 days` }));
};
FIG.dsyears = (el, W) => {
  const E = Object.entries(G.disc.yrs), v = E.map(q => q[1]), n = v.length, H = 118, T = 8, B = 22, hi = Math.max(...v), y = q => T + (H - T - B) * (1 - Math.max(q, 0) / hi), sw = W / n, bw = Math.max(4, Math.min(22, sw - 3)); let g = `<line x1="0" x2="${W}" y1="${f1(y(0))}" y2="${f1(y(0))}" stroke="var(--line2)"/>`;
  v.forEach((q, i) => { g += `<rect x="${f1(sw * (i + .5) - bw / 2)}" y="${f1(y(q))}" width="${f1(bw)}" height="${f1(Math.max(1.5, y(0) - y(q)))}" rx="2" fill="var(--up)" opacity="${E[i][0] >= "2020" ? 1 : .5}"/>`; if (+E[i][0] % 5 === 0) g += txt(sw * (i + .5), H - 5, E[i][0], { a: i ? "middle" : "start" }); });
  el.innerHTML = svg(W, H, g, "The best group minus the worst group in the next 20 sessions, year by year"); cross(el, n, i => sw * (i + .5), T, H - B, i => ({ y: T, html: `<b>${E[i][0]}</b><br>best group ${pct(v[i], 1)} better than the worst, in 20 days` }));
};

/* ---- real trades: price against worth ---- */
FIG.dsstrip = (el, W) => {
  const L = G.disc.trades.slice().reverse(), n = L.length, H = 150, T = 14, B = 20, v = L.map(t => t.net), hi = Math.max(...v), lo = Math.min(...v, -.001), y = q => T + (H - T - B) * (hi - q) / (hi - lo), sw = W / n, bw = Math.max(2, Math.min(12, sw - 2)), cur = n - 1 - DS.t; let g = `<rect x="${f1(sw * cur - 1)}" y="0" width="${f1(sw + 2)}" height="${H - B + 6}" rx="4" fill="var(--surf2)"/><line x1="0" x2="${W}" y1="${f1(y(0))}" y2="${f1(y(0))}" stroke="var(--line2)"/>`;
  L.forEach((t, i) => { const a = y(Math.max(t.net, 0)), h = Math.max(1.5, Math.abs(y(t.net) - y(0))); g += `<rect x="${f1(sw * (i + .5) - bw / 2)}" y="${f1(a)}" width="${f1(bw)}" height="${f1(h)}" rx="1.5" fill="var(--${t.net >= 0 ? "up" : "dn"})"/>`; });
  g += txt(0, H - 3, dshort(L[0].x)) + txt(W, H - 3, dshort(L[n - 1].x), { a: "end" }); el.innerHTML = svg(W, H, g, "The result of each of the last " + n + " trades, oldest first"); const s = $("svg", el); s.style.cursor = "pointer";
  s.addEventListener("click", e => { const r = s.getBoundingClientRect(), t = n - 1 - clamp(Math.floor((e.clientX - r.left) / r.width * n), 0, n - 1); if (t !== DS.t) { DS.t = t; dsTradeSay(); redraw("dstrade", "dsstrip"); } });
};
function dsTradeSay() {
  const el = $("#dstsay"), L = G.disc.trades, t = L[DS.t], f = G.disc.feel; if (!el) return; const c = q => num(100 * (1 + q), 1);
  el.innerHTML = `<div class="row" style="margin-top:10px;gap:4px"><button type="button" class="ic" data-dst="1" aria-label="The trade before this one"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><span class="gr"><b>${esc(tidy(t.n))}</b> <span class="mut">${esc(t.s)}</span></span><b class="tn ${tone(t.net)}" style="font-size:22px">${pct(t.net)}</b><button type="button" class="ic" data-dst="-1" aria-label="The trade after this one"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></div>
<p class="sub" style="margin-top:4px;min-height:5.9em">A box of ${DKIND[t.g] || "bonds"}. People usually paid ${c(t.us)} for 100 inside; that evening it was ${c(t.g0)}. Bought at the open on ${dshort(t.b)} at $${px(t.bp)}, sold on ${dshort(t.x)} at $${px(t.xp)}, when it cost ${c(t.g1)}.${t.pay > .001 ? ` ${pct(t.pay)} of the result came from ${term("payouts", "payouts")}.` : ""}</p><p class="note" style="margin-top:6px">${L.filter(q => q.net > 0).length} of these ${L.length} trades made money, fewer than usual (${pct(f.win, 0, false)}). The account still made ${pct(f.last3[0])} since October 2026, while the average fund of this kind lost ${pct(-f.last3[1], 1, false)}.</p>`;
}
FIG.dstrade = (el, W) => {
  const t = G.disc.trades[DS.t], k = v => v == null ? null : v / 1000 * t.bp, p = t.p.map(k), w = t.w.map(k), n = p.length, H = 310, L = 2, Q = 50, T = 26, B = 24, all = p.concat(w).filter(ok), hi = Math.max(...all, t.xp), lo = Math.min(...all, t.bp), pad = (hi - lo) * .08, x = i => L + (W - L - Q) * i / (n - 1), y = v => T + (H - T - B) * (hi + pad - v) / (hi - lo + 2 * pad), X1 = x(t.bi - .5), X2 = x(t.xi - .5), Y1 = y(t.bp), Y2 = y(t.xp);
  let g = `<path d="${band(p.map((_, i) => x(i)), p.map((v, i) => ok(v) && ok(w[i]) ? y(v) : null), p.map((v, i) => ok(v) && ok(w[i]) ? y(w[i]) : null))}" fill="var(--ochbg)"/>` + steps(lo, hi, 4).map(v => `<line class="grid" x1="${L}" x2="${W - Q}" y1="${f1(y(v))}" y2="${f1(y(v))}"/>` + txt(W - Q + 6, y(v) + 4.5, "$" + (hi - lo > 4 ? Math.round(v) : v.toFixed(hi - lo > .8 ? 1 : 2)))).join("") + [X1, X2].map(q => `<line x1="${f1(q)}" x2="${f1(q)}" y1="${T - 12}" y2="${H - B}" stroke="var(--line2)" stroke-dasharray="3 4"/>`).join("");
  g += `<path d="${path(w.map((v, i) => ok(v) ? [x(i), y(v)] : null))}" fill="none" stroke="var(--ink2)" stroke-width="2" stroke-linejoin="round"/><path d="${path(p.map((v, i) => ok(v) ? [x(i), y(v)] : null))}" fill="none" stroke="var(--plum)" stroke-width="2.4" stroke-linejoin="round"/><circle cx="${f1(X1)}" cy="${f1(Y1)}" r="7" fill="var(--och)" stroke="var(--bg)" stroke-width="2"/><circle cx="${f1(X2)}" cy="${f1(Y2)}" r="7" fill="var(--ink)" stroke="var(--bg)" stroke-width="2"/>`;
  g += txt(clamp((X1 + X2) / 2, 50, W - Q - 20), 10, pct(t.net), { a: "middle", c: "strong", f: `var(--${t.net >= 0 ? "up" : "dn"}ink)` }) + txt(L, H - 5, dshort(t.d0)) + txt(clamp(X1, 60, W - Q - 60), H - 5, dshort(t.b), { a: "middle" }) + (X2 - X1 > 60 && X2 < W - Q - 10 ? txt(X2, H - 5, dshort(t.x), { a: "middle" }) : "");
  el.innerHTML = svg(W, H, g, `${tidy(t.n)}: bought ${dshort(t.b)}, sold ${dshort(t.x)}, ${pct(t.net)}`);
  cross(el, n, x, T, H - B, i => ok(p[i]) ? { y: y(p[i]), dots: [[y(p[i]), "var(--plum)"], [ok(w[i]) ? y(w[i]) : null, "var(--ink2)"]], html: `<b>${i < t.bi ? ways(t.bi - i, "session") + " before the buy" : i < t.xi ? "day " + (i - t.bi + 1) + " of the trade" : ways(i - t.xi + 1, "session") + " after the sale"}</b><br>price $${px(p[i])}${ok(w[i]) ? `<br>worth $${px(w[i])}<br>${num(100 * p[i] / w[i], 1)} for 100 inside` : ""}` } : null);
};

/* ---- the whole account ---- */
function dsAcct() {
  const A = G.disc.acct, i = A.per.indexOf(DS.per), R_ = A.rows.concat([{ t: "All of it in an S&P 500 fund", mix: null, v: A.sp }]), mg = Math.max(...R_.map(r => r.v[i][0])), md = Math.max(...R_.map(r => r.v[i][1]));
  return `<ul class="acct">${R_.map(r => `<li><div class="who2"><b>${esc(r.t)}</b>${r.mix ? `<span class="mixbar" role="img" aria-label="${r.mix[0]}% Saudi plan, ${r.mix[1]}% Rebound 100, ${r.mix[2]}% discount rebound">${r.mix.map((q, k) => q ? `<i style="flex:${q};background:var(--${["pet", "och", "plum"][k]})"></i>` : "").join("")}</span>` : `<span class="mixbar"><i style="flex:1;background:var(--mut)"></i></span>`}</div><div class="two2"><span><b class="${tone(r.v[i][0])}">${pct(r.v[i][0])}</b><i style="width:${(100 * Math.max(0, r.v[i][0]) / mg).toFixed(1)}%;background:var(--up)"></i></span><span><b>${pct(r.v[i][1], 1, false)}</b><i style="width:${(100 * r.v[i][1] / md).toFixed(1)}%;background:var(--dn)"></i></span></div></li>`).join("")}</ul>
${legend([["var(--pet)", "Saudi plan", "bx"], ["var(--och)", "Rebound 100", "bx"], ["var(--plum)", "the discount rebound", "bx"]])}<p class="note">Green: growth a year. Red: worst fall. Rebound 100 at 1.5 times its size, both US pots with waiting money in bills. ${DS.per === "2013-19" ? "These are practice years." : DS.per === "2005-26" ? "Practice and exam years together." : "Years the discount rule had never seen."} Past prices, after costs.</p>`;
}
const DSTAP = { dsin: (v, el) => { DS.inside = +v; press(el); dsBoxSay(); redraw("dsbox"); }, dst: v => { const n = G.disc.trades.length; DS.t = (DS.t + +v + n) % n; dsTradeSay(); redraw("dstrade", "dsstrip"); }, dsper: (v, el) => { DS.per = v; press(el); $("#dsacct").innerHTML = dsAcct(); } };
Object.assign(INPUT, { dspay: v => { DS.pay = +v; store.set("dspay", v); dsBoxSay(); redraw("dsbox"); } });
const dsCard = () => `<a class="mcard" href="#discount" style="margin:12px 0 0"><span class="row wrapx" style="gap:6px 10px"><b class="t">The discount rebound</b><span class="chip look">6 of 7 lines held</span><span class="chip">not started</span></span><span class="d">New: a learned score finds US funds of bonds that cost much less than what is inside them. ${pct(.11)} a year in years it had never seen, with one failed line.</span><span class="link">See the result</span></a>`;
