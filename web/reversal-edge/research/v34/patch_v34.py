"""v33 -> v34 (2026-12-04): named Z score strategies. The user: "Let's name the current strategy (bader strategy) and we can go back to whenever
we want. ... move to A. Keep the stock that we hold with their %". The terminal now takes the live strategy's stretch-Z lines from the export
(ml/latest zline / wline: Bader strategy -2.62 / -2.08, Strategy A -2.22 / -1.87) for the chart bands, colours, scanner and texts, and shows the
plan book's strategy, size per position (old positions keep their size), slots used and the daily buy cap. Research texts stay as written.
Usage: python3 patch_v34.py <v33 html> <v34 html>"""
import sys
src, dst = sys.argv[1], sys.argv[2]; s = open(src).read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:110], s.count(old)); s = s.replace(old, new)
rep("reversal edge v33 · Saudi + US scanner · Z score plan with its plan book · Industry Z",
    "reversal edge v34 · Saudi + US scanner · Z score plan (named strategies) with its plan book · Industry Z")
rep("const ZC_LINE=-2.62,ZC_EDGES=", "let ZC_LINE=-2.62,ZC_EDGES=")
rep("const TF_LINE_W=-2.08;", "let TF_LINE_W=-2.08;"
    "const fmtL=v=>(v<0?\"−\":\"\")+Math.abs(v).toFixed(2),pctS=v=>(+(100*v).toFixed(2))+\"%\";"
    "function setLiveLines(M){if(!M)return false;const z0=ZC_LINE,w0=TF_LINE_W;if(isF(M.zline))ZC_LINE=M.zline;if(isF(M.wline)){TF_LINE_W=M.wline;if(typeof TF_LINE!==\"undefined\")TF_LINE.W=M.wline}return ZC_LINE!==z0||TF_LINE_W!==w0}   // v34: the live strategy's lines")
rep("MLPF=d.data();try{drawML()}", "MLPF=d.data();try{if(setLiveLines(MLPF)&&chart&&st.tab===\"chart\")buildChart(true)}catch(e){};try{drawML()}")
rep("buy only a Z-swing signal (stretch Z first close ≤ −2.62).`", "buy only a Z-swing signal (stretch Z first close ≤ ${fmtL(ZC_LINE)}).`")
rep('[ZC_LINE,"rgba(79,150,240,.9)","−2.6 extreme"]', '[ZC_LINE,"rgba(79,150,240,.9)",fmtL(ZC_LINE)+" buy line"]')
rep("title:`Z −2.62 next close ${spct(bd/d.c[c]-1,1)}`", "title:`Z ${fmtL(ZC_LINE)} next close ${spct(bd/d.c[c]-1,1)}`")
rep("title:`weekly −2.08 by Thu ${spct(W.price/d.c[c]-1,1)}`", "title:`weekly ${fmtL(TF_LINE_W)} by Thu ${spct(W.price/d.c[c]-1,1)}`")
rep("the weekly line is −2.08, 2% of weeks). `", "the weekly line of the live strategy is ${fmtL(TF_LINE.W)}). `")
rep("Blue arrows: first weekly close at or below the weekly extreme line (−2.08, 2% of weeks in 2013–19).",
    "Blue arrows: first weekly close at or below the live strategy's weekly line (${fmtL(TF_LINE.W)}).")
rep("· weekly line −2.08${w.first?", "· weekly line ${fmtL(TF_LINE.W)}${w.first?")
rep("<tr><td>stretch Z −2.62 (daily Z-swing line)</td><td class=\"n\">${below?'<span class=\"note\">already below: a new touch needs Z back above −2.62 first</span>'",
    "<tr><td>stretch Z ${fmtL(ZC_LINE)} (daily Z-swing line)</td><td class=\"n\">${below?`<span class=\"note\">already below: a new touch needs Z back above ${fmtL(ZC_LINE)} first</span>`")
rep("<tr><td>weekly stretch Z −2.08 at ${esc(W.week)}</td>", "<tr><td>weekly stretch Z ${fmtL(TF_LINE_W)} at ${esc(W.week)}</td>")
rep("A close at or below the −2.62 band is a daily Z touch", "A close at or below the ${fmtL(ZC_LINE)} band is a daily Z touch")
rep("(high win rate: stretch Z first close ≤ −2.62 with ML rank", "(high win rate: stretch Z first close ≤ \"+fmtL(ZC_LINE)+\" with ML rank")
rep("weekly stretch Z first closed at or below −2.08 this week", "weekly stretch Z first closed at or below ${fmtL(TF_LINE.W)} this week")
rep("the <b>Z −2.62 band</b> (dashed blue, the daily Z-swing line)", "the <b>Z band at the live daily line</b> (dashed blue: −2.62 in the Bader strategy, −2.22 in Strategy A)")
rep("plus the weekly −2.08 line for this week's", "plus the live weekly line (−2.08 Bader strategy, −1.87 Strategy A) for this week's")
# the plan summary on the scanner tab
rep("plan book: <b>${O.book.held.length} of ${O.book.slots}</b> slots in use${O.book.held.length?` (${O.book.held.map(h=>`${esc(nameOf(h.sym))} ${spct(h.ret,1)}, ${h.left} sessions left`).join(\"; \")})`:\"\"}`",
    "plan book: <b>${isF(O.book.used)?+O.book.used.toFixed(2):O.book.held.length} of ${O.book.slots}</b> slots in use${O.book.held.length?` (${O.book.held.map(h=>`${esc(nameOf(h.sym))} ${spct(h.ret,1)}, ${pctS(h.w||O.book.size||.05)}${h.strat?` (${esc(h.strat)})`:\"\"}, ${h.left} sessions left`).join(\"; \")})`:\"\"}`")
rep("${O.plan===\"Z\"?` · <b class=\"up\">your plan: Z score</b> (stretch Z with ML): ${Math.round(100*((O.book&&O.book.size)||.05))}% of the account each, at most 5 (most volatile first), hold 40 sessions; the turn window is context only; idle money in a SAR money-market fund`",
    "${O.plan===\"Z\"?` · <b class=\"up\">your plan: ${esc((O.book&&O.book.strategy)||\"Z score\")}</b> (Z score: stretch Z with ML, first close at ${fmtL(ZC_LINE)} daily / ${fmtL(TF_LINE_W)} weekly): ${pctS((O.book&&O.book.size)||.05)} of the account each, at most ${(O.book&&O.book.slots)||5}${O.book&&O.book.per_day?` and at most ${O.book.per_day} new buys a day`:\"\"} (most volatile first), hold 40 sessions; positions bought before a strategy switch keep their size${O.book&&O.book.saved?` · saved strategies: ${O.book.saved.map(x=>esc(x.name)+(x.key===O.book.key?\" (live)\":\"\")).join(\", \")}`:\"\"}; the turn window is context only; idle money in a SAR money-market fund`")
# the stretch-Z scan note, the plan-book actions and the table
rep("A Z-swing buy needs the <b>first</b> close at or below −2.62 (daily) or −2.08 (weekly, on the week's last session)",
    "A Z-swing buy needs the <b>first</b> close at or below ${fmtL(ZC_LINE)} (daily) or ${fmtL(TF_LINE_W)} (weekly, on the week's last session)")
rep("Record: 2013–19 86% winners, 2020–26 70% (daily); weekly 85% / 86%. ",
    "${MLPF.opt7&&MLPF.opt7.book&&MLPF.opt7.book.strategy?`Live strategy: <b>${esc(MLPF.opt7.book.strategy)}</b> (its record is in the daily list). `:\"Record: 2013–19 86% winners, 2020–26 70% (daily); weekly 85% / 86%. \"}")
rep("Signals cluster in sell-offs: hold at most 5 Z-swing positions, taking the rows from the top",
    "Signals cluster in sell-offs: hold at most ${(MLPF.opt7&&MLPF.opt7.book&&MLPF.opt7.book.slots)||5} Z-swing positions${MLPF.opt7&&MLPF.opt7.book&&MLPF.opt7.book.per_day?` (at most ${MLPF.opt7.book.per_day} new buys a day)`:\"\"}, taking the rows from the top")
rep("sz=Math.round(100*(B.size||.05)),", "sz=+(100*(B.size||.05)).toFixed(2),")
rep("noslot:`<span class=\"note\">Z score: skip (no free slot, ${B.slots} positions held)</span>`,rule:'<span class=\"note\">Z score: not bought (held back by the plan\\'s own limits)</span>',",
    "noslot:`<span class=\"note\">Z score: skip (no free slot: ${isF(B.used)?+B.used.toFixed(2):B.slots} of ${B.slots} slots in use)</span>`,rule:`<span class=\"note\">${B.per_day?`Z score: not bought (at most ${B.per_day} new buys a day; the most volatile were taken)`:\"Z score: not bought (held back by the plan's own limits)\"}</span>`,")
rep("<th title=\"Close at the next session that puts the daily stretch Z at −2.62 (a daily Z touch). Struck through when it is beyond the ±10% daily limit.\">close for Z −2.62</th><th title=\"Weekly close (Thursday) that puts the weekly stretch Z at −2.08 (a weekly Z touch); only when last week was above the line.\">week close for −2.08</th>",
    "<th title=\"Close at the next session that puts the daily stretch Z at ${fmtL(ZC_LINE)} (a daily Z touch at the live strategy's line). Struck through when it is beyond the ±10% daily limit.\">close for Z ${fmtL(ZC_LINE)}</th><th title=\"Weekly close (Thursday) that puts the weekly stretch Z at ${fmtL(TF_LINE_W)} (a weekly Z touch); only when last week was above the line.\">week close for ${fmtL(TF_LINE_W)}</th>")
rep("r.zw<=-2.08?\"#4f96f0\"", "r.zw<=TF_LINE_W?\"#4f96f0\"")
rep('title="Z score signals: the live Z-swing rule (first close at stretch Z -2.62 daily / -2.08 weekly, ML rank 50%+, market model positive, market momentum -1.18 or lower, profitable company). Buy at the next open, 5%, hold 40 sessions, at most 5 positions."',
    'title="Z score signals: the live plan\'s named strategy, as in the daily list (Bader strategy: first close at stretch Z -2.62 daily / -2.08 weekly, 5% each, at most 5; Strategy A: -2.22 / -1.87, 2.5% each, at most 10 and at most 2 new buys a day). Both need ML rank 50%+, the market model positive, market momentum -1.18 or lower and a profitable company. Buy at the next open, hold 40 sessions, no stop."')
rep('["zband","Z bands: close for stretch Z \u22122.62 / 0","#4f96f0"]', '["zband","Z bands: close for the live Z line / 0","#4f96f0"]')
rep('function setLiveLines(M){', 'const zsBook=()=>typeof MLPF!=="undefined"&&MLPF&&MLPF.opt7&&MLPF.opt7.book||null,zsSizeTxt=()=>{const B=zsBook();return pctS(B&&B.size||.05)},zsSlotsTxt=()=>{const B=zsBook();return String(B&&B.slots||5)+(B&&B.per_day?", at most "+B.per_day+" new buys a day":"")};function setLiveLines(M){')
rep('Plan: buy 5% of the account at the next open, no stop (stops lowered both win rate and return in tests), sell at the open 40 sessions later; at most 5 Z-swing positions at once (signals cluster in sell-offs).',
    'Plan: buy "+zsSizeTxt()+" of the account at the next open, no stop (stops lowered both win rate and return in tests), sell at the open 40 sessions later; at most "+zsSlotsTxt()+" Z-swing positions at once (signals cluster in sell-offs).')
rep('Plan: 5% of the account, no stop, sell at the open 40 sessions later; it shares the 5 Z-swing slots.',
    'Plan: "+zsSizeTxt()+" of the account, no stop, sell at the open 40 sessions later; it shares the "+zsSlotsTxt()+" Z-swing slots.')
rep('action:ok?(wko?"Weekly Z-swing buy (5%, hold 40 sessions)":"Z-swing buy (5%, hold 40 sessions)")',
    'action:ok?(wko?"Weekly Z-swing buy ("+zsSizeTxt()+", hold 40 sessions)":"Z-swing buy ("+zsSizeTxt()+", hold 40 sessions)")')
rep('warn.push("size: 5% per position, at most 5 Z-swing positions at once (signals cluster in sell-offs:',
    'warn.push("size: "+zsSizeTxt()+" per position, at most "+zsSlotsTxt()+" Z-swing positions at once (signals cluster in sell-offs:')
rep('zsOn()&&!again?"Z score 5%":""', 'zsOn()&&!again?"Z score "+zsSizeTxt():""')
rep("<b>3 · Z swing — the high-win-rate signal (separate small sleeve, 5% per stock, at most 5):</b> buy at the next open when a stock's <b>stretch Z</b> first closes at or below −2.62 (2% of days),",
    "<b>3 · Z swing — the high-win-rate signal (separate small sleeve, ${zsSizeTxt()} per stock, at most ${zsSlotsTxt()}; live strategy: ${esc((MLPF.opt7&&MLPF.opt7.book&&MLPF.opt7.book.strategy)||\"Z score\")}):</b> buy at the next open when a stock's <b>stretch Z</b> first closes at or below ${fmtL(ZC_LINE)},")
rep("the same rule on weekly candles (weekly stretch Z first closing at or below −2.08 on a Thursday) won 85% / 86% of trades in 2013–19 / 2020–26 and shares the 5 Z-swing slots.",
    "the same rule on weekly candles (weekly stretch Z first closing at or below ${fmtL(TF_LINE_W)} on a Thursday; the record is for the Bader strategy's −2.08 line) won 85% / 86% of trades in 2013–19 / 2020–26 and shares the Z-swing slots.")
rep('<h2 style="font-size:18px">How this system was built, and what the evidence says (v15)</h2>',
    '<h2 style="font-size:18px">How this system was built, and what the evidence says (v15)</h2>\n<h2>v34 (2026-12-04): named strategies — Bader strategy and Strategy A</h2>\n<p>The Z score plan now runs as a <b>named strategy</b>, chosen in the daily list. The <b>Bader strategy</b> is the plan as it ran from 10 Nov to 3 Dec 2026: 5 positions of 5%, stretch-Z lines −2.62 daily / −2.08 weekly. <b>Strategy A</b> (round 88, live from the 3 Dec close) uses 10 positions of 2.5%, at most 2 new buys a day, and slightly wider lines (−2.22 / −1.87, the 3% quantile of 2013–19). The ML rank, market model, market momentum and profit rules are the same. Round 88 found Strategy A had a lower worst drawdown in 2013–19, 2020–26 and 2004–12 and about twice the trades, for about 0.6 points a year less growth in 2020–26 (fast rebounds favour buying everything on the first day). Positions bought before a switch keep their size until their own sale; a 5% position counts as two 2.5% slots. The terminal takes the live strategy\'s lines from the daily export for the chart bands, colours and the scanner; the research write-ups below keep the lines they were tested with.</p>')
rep("- Realistic diversified portfolio Sharpe on fresh data: about 0.45-0.7.`;",
    "- Realistic diversified portfolio Sharpe on fresh data: about 0.45-0.7.\n- NAMED STRATEGIES (2026-12-04): the live Z score plan is a named strategy set in the daily list. Bader strategy: 5 x 5%, stretch-Z lines -2.62 daily / -2.08 weekly (live 2026-11-10 to 2026-12-03). Strategy A (live from the 2026-12-03 close; round 88): 10 x 2.5%, at most 2 new buys a day, lines -2.22 / -1.87; lower worst drawdown in 2013-19, 2020-26 and 2004-12 and about twice the trades, about 0.6 points a year less growth in 2020-26. Positions bought before a switch keep their size. The export's opt7.book carries the live strategy, size, slots and daily cap.`;")
open(dst, "w").write(s); print("v34 written", dst, len(s))
