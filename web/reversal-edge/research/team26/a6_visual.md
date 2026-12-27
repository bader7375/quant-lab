# Analyst 6: pictures for "US options" and "Saudi short"

**In short.** Build one instrument for US options (pictures 1 and 2) and one screen for Saudi short (pictures 3 and 4). Both work as prototypes with made-up numbers. One idea carries everything: **one dot is one case; move a line and count the dots.** Sold puts win often and lose big, so the chance and the dollars must always stand together.

Folder: a temporary folder (not kept). Prototypes: `landing_dots.html` (L), `saudi_short.html` (S). Their pictures are in `shots/`. To try them: in L pull the line, then press "How much money?"; in S press "there is a signal".

## 1. The pictures, best first

| # | Picture, question | What it shows | What the finger does | Sentence under it |
|---|---|---|---|---|
| 1 | **Where will it land?** "Will my line hold?" (US options) | Three months of price, then 100 dots on the last day. Red: beyond the line. Red rings: also beyond it in the worst year | Pull the line: 92 stay, 8 end below, 18 in the worst year. Another date: the dots spread. Play: one made-up road at a time | "Each dot is one of 100 endings that are equally likely." |
| 2 | **How much money?** "What can I win and lose?" (second tab of 1) | Price and days as a map: green land, red sea, a black shore where the result is zero | Move the ring: your result if you stop that day. Play: the road runs over the map | "All 100 endings together: +$4 each. In a year like the worst one: −$59." |
| 3 | **What would wake a rule?** "What must happen before I trade?" (Saudi short) | 250 evenings as dots, by the market's move. One zone per rule; a sleeping rule is hatched | Slide tomorrow's close from −4% to +4%: the answer and the three shares change | "Nothing happens. The rules wait for a big day." |
| 4 | **The life of a trade.** "How long, and is this normal?" (Saudi short, later Rebound) | One column per evening with ten typical past trades. Your trade is a line. Weekends are gaps | Slide over the evenings: gains turn green, losses red | "Better than 6 of 10 past trades: normal." |
| 5 | **If everything falls together.** "What can one bad week cost?" (US options) | One bar per position, one total | Slide the market's fall from 0 to −35% | "If the market falls 20%, you lose $4,100 of $20,000." |
| 6 | **What do the costs take?** (Saudi short) | The average gain as coins; costs cross coins out. Above: every past trade as a dot | Slide the cost from 0 to 1.2% | "5 of 9 riyals stay with you." |
| 7 | **Good months, bad months.** "How often does it go wrong?" (both) | US: years by 12 months. Saudi short: 13 weeks, Sunday to Thursday | Tap a square: what happened | "Sold at the open. The three trades lost 3.1% on average." |
| 8 | **How dear is fear tonight?** (US, only if a rule with fear passes) | Fear for 9 days, 1, 3 and 6 months, each against its own past | Slide over last year's evenings | "People fear the next days, not the next half year." |

| # | Page data | What to avoid, and how | Drawing code |
|---|---|---|---|
| 1 | Closes; `uoDist` 100 times (floors for the lower 50 dots, ceilings for the upper 50), so dots and printed number agree; `ON.worst`; report day `p.rep` | "No red dot means safe": never print 100 of 100, but 99+ and <1. One ruler (±35%) for all shares and dates. No band with an edge | L: `place`, `draw`, `road`, `play`, `go` (~85 lines) |
| 2 | `uoFair` at other prices and days × `ON.over`; the bid the user types | "Much green means much money": colour strength = dollars, plus "never more than $29". My map keeps the swing constant; real options get dearer in a fall, so raise the swing there | L: `map`, `shore`, `result`, `worth`, `mean`, `rough`, `moneyWords` (~35) |
| 3 | `fable/latest`: `weather.hist`, `weather.ms`, `scan`; signal rows | "It will happen": the dots show how rare it is. Trial rules always say "on paper" | S: `wake`, `finger`; all shares: `swarm` (~25) |
| 4 | **New small table:** ten typical results per rule and evening; `now.held` | "The dots are the limits": say that trades can end lower. Draw no line into the future | S: `life`, `evening`, `stations` (~20) |
| 5 | The user's positions; how each share follows the average; `uoFair` after the fall; S&P 500 closes for real falls as marks | "It is a forecast": the title says "If", no chance is printed | none (~40) |
| 6 | `result` in the signal rows (check first whether costs are already inside) | "0.4% is nothing": compare with the gain, not the price | S: `coins`, `pile` (~15) |
| 7 | `ON.months`, `ON.money.b.curve`; signal rows | "Quiet weeks prove something": the proof is another tab. Add + and −, never colour alone | S: `cells`, `cal`, 13 weeks only (~15) |
| 8 | VIX9D, VIX, VIX3M, VIX6M (not in the page yet) | "High means act": write "weather, not a signal" | none (~20) |

Lines in brackets are rough: from the prototype, or my guess where there is none.

```
5  If the market falls  −20%      8  How dear is fear?
   ├───────────●───────────┤         100┤
   You lose $4,100 of $20,000           │ ●
   put A    ██████████ −$1,900          │     ●
   put B    ██████     −$1,200        50┤- - - - - - usual
   rebound  ████         −$700          │         ●   ●
   put C    ██           −$300         0┴─────────────
7     J F M A M J J A S O N D            9d  1m  3m  6m
2020  · ▓ █ · · · · · ▒ ▒ · ·     (all made up)
2021  · · · · · · · · ▒ · ▒ ·     darker = more dollars lost
```

**Dark mode:** the page's own colours; the main pairs pass the colour-blind check. Found on the way: the page's main button in dark mode is white on #3595c4, contrast 3.4. The usual minimum is 4.5; #2a7ea9 reaches it.

**Effort:** both prototypes took me about 16 minutes with checks. In the page, with real data and tests, my guess from that is 10 to 20 minutes per picture for a session like mine.

## 2. Saudi short, from top to bottom

| Place | Content |
|---|---|
| Switch | Saudi, Saudi short, US 200, US options: fits one row |
| Tab **Tomorrow** | Next open with date and hour. One huge sentence. The card: signal tonight, buy, sell, with dates. Picture 3. The three shares (all 150 on a tap). Picture 4 |
| Tab **Trades** | Picture 7, then closed trades |
| Tab **Does it work?** | Three gates per rule: practice, exam, real life ("3 of 30 trades"). Picture 6 |

| When | Big sentence | Below |
|---|---|---|
| No signal | Do nothing. | Picture 3 |
| Trial rule has a signal | Do nothing with real money. | Dashed card "On paper: buy three shares" |
| Trial trades running | Do nothing with real money. | Dashed card "On paper: keep holding" |
| Proven rule has a signal | Buy three shares. | Solid green card |
| Exchange closed / prices late | Closed. / Wait. | "An old signal is worse than none." |
| All places taken; no closed trade yet (not in prototype) | Do nothing. | The date of the next sale |

**Honesty code:** dashed frame = on trial, solid green = proven, struck through = stopped. An exam on years already seen gets a grey mark, not a green one. "Buy" is never the big sentence for a trial rule.

**Same as the other classes:** ochre = signal, petrol = running, green and red = results only. Add one line under the title: "Short means a few days. You only buy." The old Saudi short page under Strategies should become a link.

## 3. US options: from 5 tabs and 11 pictures to 3 tabs and 6 pictures

Pictures 1 and 2 count as one instrument.

| Now | Then |
|---|---|
| Find, List | Tab **Look**, with a switch picture/list |
| `opsay`, `opfan`, `opend`, price ladder | Pictures 1 and 2; ladder folded |
| `opsame` | Tab **My risk**, under picture 5 |
| `opmon`, `ophun`, `opacc` | Tab **Proof**: picture 7 |
| `opways` | Stays in Proof; its list folded |
| `oprel`, `opgrp`, `opiv`, five lines, "What went wrong" | Folded: "For the curious" |
| How | A "?" sheet |

## 4. Why these forms

I read search summaries, not full papers.

- Dots gave steadier estimates than curves in a [phone study](https://users.eecs.northwestern.edu/~jhullman/busUncertaintyVis.pdf) and were among the best forms in a [decision test](https://www.mjskay.com/papers/chi2018-uncertain-bus-decisions.pdf).
- 36% misread the two ends of a [forecast range](https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2020.590232/full). [Hurricane cones](https://link.springer.com/article/10.1186/s41235-017-0076-1) are misread too. A review told the Bank of England to drop its [fan charts](https://www.cnbc.com/2024/04/12/bernanke-review-bank-of-england-scraps-fan-charts-in-forecast-overhaul.html).
- A [narrow axis](https://pmc.ncbi.nlm.nih.gov/articles/PMC6373342/) makes the same share look riskier. Hence one ruler.
- People judge risk mainly by the [chance of a loss](https://research.vu.nl/en/publications/what-drives-risk-perception-a-global-survey-with-financial-profes/). A sold put loses rarely, so the chance alone flatters it. The page's own published test (2020-26): for every $100 set aside, 92 of 100 sold puts earned $0.62 on average and 8 lost $6.38 (`491-usonumbers.js`).
- Playing futures teaches, but one study saw [more risk taken](https://www.researchgate.net/publication/228426153_The_Role_of_Experience_Sampling_and_Graphical_Displays_on_One's_Investment_Risk_Appetite) afterwards; [another did not](https://www.cambridge.org/core/journals/judgment-and-decision-making/article/can-simulated-experience-be-harnessed-to-help-people-make-investment-decisions/6D949C84701000F49E6AF8EBBD710DF9). So the average of all 100 endings stays on screen.
- A plain ["low quality" label](https://www.sas.upenn.edu/~baron/journal/21/210525b/jdm210525b.html) lowers trust. So a "not proven" frame should work.
- Readers scroll, few tap ([reports of a New York Times talk](https://www.niemanlab.org/2016/03/at-the-malofiej-infographics-world-summit-the-best-form-of-storytelling-is-often-static/)). Every picture speaks before it is touched.

## 5. Checked and not checked

**Checked** (`shot.cjs`, `check.cjs`, `states.cjs`): 320, 360, 390 and 430 px, light and dark: no overlapping text, no sideways scroll, no network. Also with a wider font at 390 px. In 128 states: exactly 100 dots, and red dots equal the printed number. The shore is zero on all 912 days tried.

**Not done:** pictures 5, 8 and the years-by-months version of 7 have no prototype. Nothing ran with the page's real engine, prices or font, on a real phone, or with a real reader. No trading idea was tested. Nothing here comes from memory notes.

## 6. Rejected

- Fan or cone: its edge looks like a wall.
- Payoff line alone: hides the days between.
- Table of profit by date and price: too many numbers for a phone.
- 3D swing surface: unreadable at 390 px.
- [Volatility cone](https://www.semanticscholar.org/paper/How-to-tell-if-options-are-cheap-Burghardt-Lane/2fd9d64cda07a7787fe28af796db8bf32f455606): for experts; picture 8 says it with four dots.
- [Horizon chart](https://vis.stanford.edu/papers/horizon.html): must be learned first.
- Map of dear and cheap options: the forecast does not find them, so it would promise something false.
- One score from 0 to 100: hides the reason.
- Live profit tickers and winner lists: push people to trade.
