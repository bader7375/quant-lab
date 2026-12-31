"""The document lab/ideas for the terminal's page Proof > Ideas: every idea since the night of 24 December 2026 (rounds 113 to 154), where it stopped, what the learned scores could do, the yearly payout climb, and the cards of the research team of 26 December 2026.

    python3 ideas.py          checks every number and writes $RE_WORK/fable/lab_ideas.json

Nothing is computed here.  The words are written by hand; every number in them must stand in the RESULTS.md (or the .out file) of the round it names, otherwise nothing is written.  The path of the payout climb comes from research/r129/path129.json."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", "research"); WORK = os.environ.get("RE_WORK", HERE)

KINDS = [["s", "Learned scores", "a learned score"], ["i", "Signals", "a signal"], ["t", "Trades", "a trade"], ["m", "Money", "use of money"]]
GATES = [["Practice years", "old years, up to 2019", "stopped in the practice years"], ["Years it had never seen", "2020 to 2026, opened once", "stopped in the unseen years"], ["Real life", "dates, and room beside your other parts", "stopped by real life"], ["Came through", "", "came through"]]

# id, kind, gate, rounds, short name, name, what it was, what came out, where to go on
IDEAS = [
    ("world", "s", 1, "113", "", "A stock score taught by 24 countries", "The score on your stock map, but also taught by the shares of 24 other countries.",
     "On Saudi stocks its order fitted the next weeks far less: 0.015 against 0.118 for the score you have. 0 is pure chance.", ""),
    ("shield", "m", 1, "116", "", "A shield against crashes", "A fund that gains when US shares fall, held beside the discount rebound.",
     "It paid in the autumn of 2008. In the seven good years after, it cost about 1.8 points a year.", ""),
    ("over", "s", 1, "116", "", "Is the storm over?", "A score that says when a storm has ended, taught by 1,077 storms in 34 countries.",
     "Its best days beat its worst days in only 6 of 10 stretches of two years. 7 were needed. Good to know: half of all storms last 20 sessions or less, one in ten more than 64.", ""),
    ("jumps", "s", 1, "116", "", "Which big moves go on?", "A score for US shares after a sudden jump or drop, taught by 7,222 of them.",
     "Its favourites beat the others by 0.12 to 0.51 points in 20 sessions. One full point was needed.", ""),
    ("nets", "s", 1, "119", "", "Another kind of learner", "Small neural nets, a straight line and mixes, in place of the decision trees behind your stock score.",
     "No mix was better on Saudi stocks in both old periods. Your score stays as it is.", ""),
    ("gulfplan", "t", 1, "122", "", "Your plan in Kuwait, Qatar and Dubai", "Strategy A, exactly as it is, on the shares of three neighbours.",
     "It chose better shares than chance in all four periods. But it lost a little in 2006–12, so 2020–26 stayed closed.", ""),
    ("lands", "t", 1, "126", "", "After the tax year in Australia and Britain", "The January rebound, moved to the end of their tax years.",
     "The right direction, but too uneven. Britain: +2.2% a turn, and only 11 of 20 turns up.", ""),
    ("fear", "i", 1, "127", "", "The fear gauge", "Buy all US income funds at once when they are unusually cheap. 44 versions.",
     "It tells how frightened savers are, not when they stop. The best version grew 3.8% a year and once fell 40.4%.", ""),
    ("payscore", "s", 1, "128", "", "A score for payouts", "Which shares climb most before a payout? Taught by up to 19,900 payouts of 20 countries.",
     "Its better half beat the plain rule by 0.19 points a trade at most. 0.30 were needed.", ""),
    ("single", "t", 1, "130", "", "The January rebound in single shares", "The 40 US shares with the deepest fall of the year, bought at the end of December.",
     "A lottery: 9 of 15 winters up, the worst −19.7%. A share that lost half of its price may simply be worth half.", ""),
    ("singles", "s", 1, "130", "", "A January score for single shares", "A score with 25 facts: which fallen shares come back in January?",
     "It had learned the winters before 2004 well. Then it stopped working: +0.9% a winter, the worst −13.1%.", ""),
    ("usprice", "s", 1, "131", "", "A US score from prices", "48 facts from the prices of 2,674 US shares. A machine learned them anew every January.",
     "Its favourites beat the average share by +1.34 points in 1994–2003 and by +0.24 in 2004–12. In 2013–19 it was −0.04: used up.", ""),
    ("usbooks", "i", 1, "132", "", "A US score from company accounts", "16 facts about each US company, from 6.8 million figures in official reports.",
     "Good companies beat the average share by +0.75 points in 2011–15. In 2016–19 it was −0.09: used up too.", ""),
    ("usbounce", "s", 1, "134", "", "A machine that looks for the bounce", "Which US shares jump in the next two weeks? Decision trees taught by 4.2 million old cases from 42 countries.",
     "The simple rule of the map did better: +0.26 points against +0.17. And its best picks were worth +0.31 points in 2013–19, when a trade costs 0.40.", ""),
    ("insure", "t", 1, "139", "", "Insuring the whole market", "Sell puts on the S&P 500 and two other big US indices, only while fear is high and easing.",
     "The closest of all nine ways to earn from forecast moves. It earned in 2006–12 and since 2020, but next to nothing in 2013–19. And since 2023 a small piece of the S&P 500 did better. 1 of 5 lines held.", "opearn"),
    ("dipput", "t", 1, "140", "", "Options where the rebound rule buys", "Sell a put after a sharp drop instead of buying the share.",
     "The share earned 1.8% a trade, the put 0.4%. A few big bounces make the money, and the seller of a put gives them away.", "opearn"),
    ("sizes", "m", 1, "141", "", "More of the calm shares, less of the wild", "The places of Rebound 100, each as big as my forecast of the moves allowed.",
     "Better in three of six groups of US years and in none of three abroad. The places stay equal.", "opearn"),
    ("mix", "m", 2, "113", "", "A bit of everything", "Waiting money in whatever is rising: bonds, gold, property, commodities, shares.",
     "+3.9% a year in 2020–26, with a fall of 13.0% on the way. Safe US bills gave +2.7% without any fall. It beat only 42% of random mixes.", ""),
    ("sectors", "t", 2, "113", "", "The five strongest sectors", "US shares, always the five strongest sectors, out in storms.",
     "+5.5% a year in 2020–26, but once it fell 55.2%.", ""),
    ("calm", "i", 2, "113", "", "The S&P 500 only in calm weather", "Own it when the weather is calm, sell it when it is not.",
     "2020–26: +4.3% a year with a fall of 49.0%. Simply owning it: +14.1% and 33.7%.", ""),
    ("twins", "s", 2, "117", "", "The twins", "Two papers of the same company, one of them too cheap. A score finds them.",
     "The score was one of the best (0.21). But the account fell 22.7% in March 2020, and 20% was the limit.", ""),
    ("brake", "i", 2, "118", "", "A brake for the discount rebound", "Buy nothing new while its market is in a storm.",
     "Past years alone would have picked a weak brake with bigger places. It fell 19.2% in 2020–26, and 12% was the limit. Without a brake the fall was 14.8%.", ""),
    ("pots", "m", 2, "120", "", "Three pots in one account", "Every January the best mix of the past that never fell more than you accept.",
     "With your plan and Rebound 100 the promise held at every limit. With the discount rebound as a third pot it broke: 15% was asked, 20.0% came.", "account"),
    ("gulf", "s", 2, "121", "", "A stock score for the Gulf", "Taught by Saudi and Gulf shares together, used in Kuwait, Qatar and Dubai.",
     "GULF1", ""),
    ("both", "s", 2, "121", "", "Your stock score, also taught by the Gulf", "The score on your stock map with the lessons of 237 Gulf shares.",
     "GULF2", ""),
    ("canada", "t", 2, "126", "", "After the tax year in Canada", "The January rebound with Canadian funds.",
     "+11.0% a winter in the practice years. Then +2.6%, only 4 of 7 winters up, no better than random choices.", ""),
    ("board", "t", 2, "128", "", "Payouts decided by the board", "Buy two sessions before a payout, sell on the day.",
     "705 Saudi trades since 2020: −0.03% each after costs.", ""),
    ("prefs", "t", 2, "123", "", "January in preferred shares", "The January rebound with preferred shares and small bonds.",
     "+4.6% a winter against +1.0% in the other months. But only 9 winters have enough of them, so it is not proven.", ""),
    ("usnews", "i", 2, "133", "", "Was there news behind the move?", "A US share that falls without a company report should come back. One that falls with a report should fall on.",
     "True from 2005 to 2019, by +0.19 points in four weeks. In the years it had never seen 0 of 6 lines held.", ""),
    ("usmark", "i", 2, "135", "", "A mark for every US share", "The simple rule of the map as a number for every share, from best to worst.",
     "Its favourites beat the average share by +0.32 points in two weeks, and it worked in 31 of 36 other countries. But strength alone did +0.36. 5 of 7 lines held, and all had to.", ""),
    ("sell", "t", 2, "137", "", "Selling puts and calls", "Every second week up to 20 puts, 10% below the price, that paid most against my forecast of the moves. Sold at real prices, held to the last day.",
     "+0.2% a year in 2020–26 with a fall of 15.5%. Owning the same shares gave +5.4%. One crash took six years to win back, and sold calls lost a little.", "opearn"),
    ("fearfund", "t", 2, "138", "", "Selling fear through a fund", "A US fund that earns while the fear in the market falls. Held only while fear was high and easing.",
     "+1.8% a year above waiting money in 2020–26, with a fall of 9.5%. A small piece of the S&P 500 that fell as much earned nearly twice that.", "opearn"),
    ("steer", "m", 2, "138", "", "Less of the market when it gets wild", "Every evening my forecast decides how much of the whole market to own.",
     "Smaller falls in 20 of 23 countries, and smaller growth too. After a storm it comes back too late.", "opearn"),
    ("cheapdear", "t", 2, "142", "", "Cheap options against dear ones", "Buy the options that cost least against my forecast of the moves, and sell those that cost most.",
     "It lost. The price knew more than my forecast. And the gap between the buying and the selling price takes 7 to 9 of every 100 dollars of expected move.", "opearn"),
    ("spread", "t", 2, "142", "", "The whole market against single shares", "Sell the moves of the whole market, buy the moves of single shares.",
     "A small gain that can be luck. One evening of delay turned it into a loss.", "opearn"),
    ("reading", "i", 2, "143", "", "Reading option prices", "Five signs from published studies, for example calls that cost more than puts. Do they tell which shares rise?",
     "No. The shares they liked best made the same as the average share: −0.01 points in two weeks. 1 of 6 lines held.", "opearn"),
    ("badmonth", "m", 1, "145", "", "One number for the bad month", "Ten sold promises break together. How much do they cost together on the worst 5 of 100 evenings?",
     "Learned before 2008, it was half of what 2008 brought: the loss came on 11.4 of 100 evenings. So the page has crash buttons instead. You say how far the market falls, it adds up what your promises cost.", "team:risk"),
    ("vwapin", "t", 1, "154", "", "The VWAP inside your own rule", "Let the average price paid choose, delay or end the trades of Strategy A, in eleven ways. Among them: wait for the turn, set a stop, take the gain early.",
     "None passed the old years. Waiting for the turn made 2.50 points less a trade in Saudi and 1.65 less in other countries. A stop made 1.46 and 1.70 less. So your rule stays as it is.", "walk"),
    ("bookrules", "t", 1, "153", "", "Ten rules from famous books", "Narrow days, false openings, climax volume, bases, flags, last year's losers, the calmest shares, the strongest shares.",
     "None beat the average Saudi share in the old years beyond luck. The strongest shares did it in 32 of 39 other countries, +0.31 points a month. At home it was −0.52.", "books"),
    ("ladder", "t", 1, "153", "", "The ladder of 1901", "Buy a little more after every fall of 1%, sell all when the price is back. Robots sell the same today and call it a grid.",
     "86 of 100 ladders won. The few others took back 82 of every 100 riyals won. The average share earned more over the same days.", "books"),
    ("saudimove", "i", 2, "146", "", "How far does a Saudi share move?", "The forecast of the moves, for Saudi shares.",
     "It told calm shares from wild ones. But of the floors that sounded like 84.3 of 100, only 81.7 held since 2023. I had allowed 2 less. So the page gives no chances for Saudi shares.", "team:short"),
    ("moneyback", "t", 2, "147", "", "Money is back", "The average Saudi share rises and far more money than usual is traded. Buy ten shares, sell them five sessions later.",
     "+2.13% a trade in the practice years, +0.01% in 2020–26. Ten shares drawn by chance did better than the ten chosen ones.", "team:short"),
    ("hot", "i", 2, "148", "", "Hot, wait one session", "A Saudi share jumps on heavy trading. Is it cheaper one day later?",
     "For nineteen years it was. In 2020–26 still by 0.23 points against the average share, but since 2023 by 0.00.", "team:short"),
    ("freeshares", "t", 2, "149", "", "Before free shares", "Small buyers love free shares. Buy five sessions before the owners meet, sell on the morning of the meeting.",
     "+1.74% a trade in 2013–19, −0.52% since 2023. What stayed true: in the week after, the share fell in 71 of 100 cases.", "team:short"),
    ("indexfunds", "t", 2, "150", "", "Before the index funds buy", "Big funds must buy a share on the day it joins their list. Buy it five sessions earlier, and sell to them.",
     "The push is real: 2.40 points over the average share. But the average share fell around 18 of the 31 index days. What was left, +1.05% a trade, can still be luck.", "team:short"),
    ("dumped", "t", 2, "150", "", "What the funds dumped", "The same funds sell what leaves their list, at any price. Buy it the next morning, keep it five sessions.",
     "−0.98% a trade in 2020–26. What is dumped does not bounce within a week.", "team:short"),
    ("vwap", "t", 2, "151", "", "Trading around the VWAP", "576 rules around the average price paid: touch, cross, bounce, break out, with bands of standard deviation or ATR.",
     "Every January I took the best rule of the past. What it paid later could still be luck. Buying under the band lost in every year since 2020. A plain average did as well as one weighed by volume.", "walk"),
    ("yearly", "m", 2, "151", "", "Choose your rule again every January", "Strategy A in 1,536 versions. Every January the best version of the past trades for one year.",
     "+0.8% a year in 2016–26, your rule +2.4%, the middle version +2.0%. The rule trades too seldom to learn from. So nobody should tune it.", "walk"),
    ("discount", "s", 3, "114", "Discount rebound", "The discount rebound", "A score with 51 indicators picks US funds of bonds that cost much less than what is inside them.",
     "The strongest learned score so far: +11.0% a year in 2020–26 with a worst fall of 14.8%. But together with Rebound 100 the account fell 23.2%, and 16.9% was the limit. Both fall in the same weeks.", "discount"),
    ("payout1", "t", 3, "128", "Payouts", "Payouts, the first rule", "Buy seven sessions before the payout of a company that pays once or twice a year.",
     "+1.34% a trade on Saudi stocks since 2020. But 3 of the first 11 dates I looked up were public only after the purchase. Nobody could have traded that.", ""),
    ("diprecord", "i", 3, "152", "Own dips", "Does this share come back?", "Every share's own record: what were its last dips worth? Then prefer the shares whose dips came back.",
     "The record is real: it held in 6 of 7 new years and in 28 of 41 other countries. But it is worth 0.52 points a trade, about what a trade costs. Even the best third stayed 0.33 points behind the average share.", "habits"),
    ("january", "t", 4, "123 125", "January", "The January rebound", "US income funds that savers sell in December to pay less tax. Bought at the end of December, sold at the start of February.",
     "+2.30% a winter in the years it had never seen, 6 of 7 up. A copy that needs only prices lost money in 3 of 37 winters since 1989.", "january"),
    ("climb", "t", 4, "129", "Payout climb", "The yearly payout climb", "Companies that pay once a year. Bought seven sessions before the payout date, sold that morning.",
     "+1.18% a trade after costs in Kuwait, Dubai and Qatar, 45 to 55 trades a year. Close to nothing in Saudi Arabia since 2020.", "climb"),
    ("uszone", "t", 4, "135", "US favourites", "The US favourites", "The rule of Rebound 100, not changed by one number, on the shares of the US map: strong shares after a 3-day fall, deep falls in bad weather.",
     "+1.73% a purchase after costs in 2020–26, against +1.06% for the average share. A small gain: 1 in 3 purchases loses money, and costs decide.", "usmap"),
    ("swing", "i", 4, "136", "Size of moves", "How far will a share move?", "A forecast of the size of the moves, not of the direction: which US shares will most likely not fall or rise more than the percentage you choose.",
     "The 20 safest broke a floor of 10% in 3.5 of 100 cases in 2020–26, all shares in 16.0. Its first promises were up to 3 points too kind, so the page shows the lower figure that really came true. It helps to judge a share. It does not earn by itself.", "usopt"),
    ("joined", "i", 4, "144", "Better forecast", "The forecast also hears option prices", "Buyers of options pay for the movement they expect. Half my formula, half their prices.",
     "Fewer wrong chances in 7 of 7 years it had never seen. The 20 safest floors did not get safer: 3.5 of 100 broke. But where option prices ask half as much again as my formula, 24 of 100 floors broke, not the 10 I had said. Now the page warns.", "team:works"),
    ("feet", "i", 4, "151", "Footprints", "The footprints of the big players", "Three signs that big money leaves in the volumes: who bought too high, who is winning since the busiest day, how often a low was broken.",
     "The best fifth of the shares did 0.51 points better than the average share in 20 sessions, the worst fifth 0.54 worse. It held in 33 of 41 other countries. Too small to trade, so it only stands beside the chart.", "feet"),
    ("character", "i", 4, "152", "Habits", "Every share has its habits", "How wild it is, how much it follows the market, how it closes, how dear it is to trade.",
     "11 of 12 habits came back in the same order years later. The five famous tricks of the market maker did not. It tells you how a share behaves, not where it goes.", "habits"),
    ("safe", "m", 4, "113 124", "Safe fund", "A safe fund for the waiting money", "Most of your money waits for the next storm. In a safe fund it earns what the central bank pays.",
     "No skill needed. Your plan alone made +1.1% a year in 2020–26. With a safe fund it would have been +3.7%.", "account"),
]
# the learned scores that reached the unseen years: name, link with what came next in 2020-26, colour (0 no, 1 partly, 2 in use), what followed, round
SCORES = [["The twins", .214, 0, "the account fell too deep", "117"], ["The discount rebound", .214, 1, "earned money, one line failed", "114"], ["Your score, also taught by the Gulf", None, 0, "better order, failed two lines of its exam", "121"], ["The score on your stock map", None, 2, "in use, it explains a stock", "121"], ["A score for the Gulf", None, 0, "right order, but luck earned almost as much", "121"]]
LESSONS = [["A reason beats a pattern.", "The trades that came through have a reason that comes back: people who must sell in December, people who want the payout, people who sell in fright after a sharp fall."],
           ["A right order is not yet money.", "The Gulf score put the shares in the right order in unseen years, and random books earned almost as much. The big gains came from a few wild shares, and luck finds those too."],
           ["Your stock score needs new facts, not a cleverer machine.", "Longer history, nine more facts, neural nets, foreign lessons: none of them passed its exam. The lessons from the Gulf came closest."],
           ["What the buyer knows too earns nothing.", "How far a share will move can be forecast. But the price of an option holds that forecast already. I tried nine ways to earn from it with real prices, and none passed."],
           ["What everybody knows gets used up.", "The January rebound in single shares was strong before 2004 and is a lottery now. Company reports told where a US share would go until 2019, and nothing since."],
           ["The best of the past was mostly lucky.", "Every January I took the best of many rules and traded it for a year. It kept far less than it had promised. So I never show you only the best line of a test."],
           ["A high win rate can hide a bad deal.", "A ladder of ever more purchases wins most of the time, and the few losers eat the gains. Ask for the size of the losses first."],
           ["Crowd habits fade.", "For nineteen years a Saudi share that jumped on heavy trading was cheaper a day later. Until 2022 small buyers paid up before free shares. Both are gone. So every rule needs new proof, again and again."],
           ["The surest extra money is the dullest.", "Let the waiting money rest in a safe fund, for example a riyal murabaha fund. It needs no forecast at all."]]
MISTAKES = [["Payouts counted twice.", "In Dubai 22 payouts were in my prices two times. The first number for the Gulf, +1.77% a trade, was too good. It is +1.36%, and +1.18% in the strictest count.", "129"],
            ["Payouts that were missing.", "The price files of Kuwait held every payout 1000 times too small. All Gulf tests were run again. GULF3", "121"],
            ["Dates from the future.", "3 of 11 payout dates were not public yet when my first rule bought. So that rule failed, and a stricter one took its place.", "128"],
            ["One wrong price.", "It rose +903% in a day and made one January look like +23.5%. The true number was +1.0%.", "125"],
            ["Volumes that were missing.", "On 31 evenings in spring 2023 my source shows almost no trading. I filled the hole and ran both volume tests again. No verdict changed.", "151"],
            ["The wrong list.", "My US tests used the shares with the most trading. The map shows others: those with the busiest options. So the rule was checked again on that kind of list before anything was painted.", "135"]]
# the research team of 26 December 2026 (research/team26): pile, market, name, the idea, what came of it, where to go on, rounds beside the team's own papers
PILES = [["Passed its exam", "passed its exam"], ["Failed its exam", "failed its exam"], ["Built into the page", "built into the page"], ["Waits for data", "waits for data"], ["Stopped by the boss", "stopped by the boss"]]
TEAM = [
    (0, "us", "Ask the options too", "Mix the forecast of the moves with what buyers of options expect.", "The boss asked for three changes. Then it passed. It is the new forecast on the page.", "works", "144"),
    (1, "sa", "Money is back", "Buy on an evening when the market rises and far more money than usual comes in.", "The boss made it stricter and gave it 12 in 100. +2.13% a trade in the practice years, +0.01% in 2020–26.", "short", "147"),
    (1, "sa", "Do not chase", "A share that jumped on heavy trading is cheaper one session later.", "True for nineteen years, gone since 2023.", "short", "148"),
    (1, "sa", "The free-share crowd", "Small buyers love free shares. Buy five sessions before they come.", "+1.74% a trade in the practice years, −0.52% since 2023.", "short", "149"),
    (1, "sa", "Sell to the index funds", "Big funds must buy a share on the day it joins their list. Buy it before them.", "The boss gave it 15 in 100. The push is real, 2.40 points over the average share. But the market fell around 18 of the 31 days, and +1.05% a trade can still be luck.", "short", "150"),
    (1, "sa", "Buy what the funds dumped", "The same funds must sell what leaves their list, at any price.", "The boss gave it 6 in 100. −0.98% a trade in 2020–26.", "short", "150"),
    (2, "us", "How many break together?", "Ten promises are not ten bets. In a crash they break together.", "It earns nothing, but one bad month can eat years. On the page “My risk” you can draw such a month.", "risk", ""),
    (2, "us", "Never show one number alone", "Beside the usual chance, say how often a line held when the whole market fell hard.", "It is the second big number on every card now.", "find", ""),
    (2, "us", "Pay less", "The gap between the buying and the selling price is the only sure loss. Show what it costs, and how to ask for a better price.", "It saves money, it does not earn any. The page says what the gap costs, and how to sell slowly.", "find", ""),
    (3, "us", "Gold, silver, oil and bonds", "Sell insurance on things that do not fall together with shares.", "There are no real option prices for these funds here yet, and a formula proves nothing.", "", ""),
    (3, "us", "The jump on results day", "Read from option prices how far a share will jump when its company publishes results.", "Its practice years were needed for the better forecast. It needs new ones.", "", ""),
    (4, "us", "A storm warning", "A gauge that names the stormy evenings.", "65 to 73 of 100 big falls began on other evenings.", "", ""),
    (4, "us", "The night before results", "Sell the options of the biggest companies for one night, when they are dearest.", "1.7% to win, and a gap of 3.7 to 12% to pay.", "", ""),
    (4, "us", "A bet with a floor", "Buy one option instead of the share, for a dangerous night.", "It costs money by design.", "", ""),
    (4, "us", "Buy back when the line breaks", "Pay to get out of a promise on the first evening below its line.", "The best of about 50 settings, and one year, 2008, carried it. Selling half as many does the same for free.", "", ""),
    (4, "us", "Sell the wobble, not the crash", "Sell only the promises that pay much for each dollar a crash would cost.", "No honest test exists. There are no real prices before 2019, and the years since are used.", "", ""),
    (4, "sa", "The lone fall", "Do not buy a share that fell to its limit all alone.", "Only 15 cases a year. Seven years cannot show it.", "", ""),
    (4, "sa", "New listings", "Ignore a new share for three days, then buy it for five sessions.", "A few big winners made the average. The analyst would not test it either.", "", ""),
    (4, "sa", "Money is back, with more signs", "The same ten shares, bought after two more signs.", "The signs were joined after seeing the results, and once it fell 56%.", "", ""),
]
ACCT = [["your plan alone", [2.6, 5.9], [1.1, 3.8], [.9, 3.4]], ["with the Saudi payouts", [3.3, 6.0], [1.1, 3.8], [.9, 3.4]], ["with the Gulf payouts", [3.6, 6.0], [3.1, 4.0], [3.3, 3.4]], ["the same at double costs", [3.2, 6.3], [2.5, 4.2], [2.7, 3.4]], ["the same, sold at the close", [3.4, 6.0], [2.1, 4.4], [2.1, 3.4]]]


def gulf():
    """the words for round 121, with the numbers after the repair of the payouts (research/r121/repaired, written into RESULTS.md)"""
    return json.load(open(os.path.join(R, "r121", "repaired", "words.json"), encoding="utf-8"))


def plain(t): return t.replace("−", "-").replace("–", "-").replace("**", "").replace(",", "")


def papers(): d = os.path.join(R, "team26"); return "".join(plain(open(os.path.join(d, f), encoding="utf-8").read()) + "\n" for f in sorted(os.listdir(d)))


def source(rounds, more={}):
    """the results of the rounds, as plain text; for the scores also the exam's own printout, which has the third digit"""
    return "".join(plain(open(os.path.join(R, "r" + r, f), encoding="utf-8").read()) for r in rounds.split() for f in ["RESULTS.md"] + more.get(r, []))


EXAMS = {"114": ["exam114_train.out"], "117": ["exam117_train.out"]}
ALLOW = {"100", "500", "40", "2020-26", "2006-12"}     # names (Rebound 100, S&P 500), 40 funds or shares, and the years


def unknown(text, rounds, more=""):
    """the numbers of a text that do not stand in the results of its rounds"""
    t = plain(text); src = source(rounds) + more; bad = []
    for n in re.findall(r"[+-]?\d[\d.]*\d|\d", re.sub(r"\b(19|20)\d\d(-\d\d)?\b", " ", t)):
        n = n.rstrip("."); k = n.lstrip("+-")
        if k in ALLOW: continue
        if not re.search(r"(?<![\d.])" + re.escape(n if n[0] in "+-" else k) + r"(?!\d|\.\d)", src): bad.append(n)
    return bad


def build():
    w = gulf(); fill = lambda t: t.replace("GULF1", w["book"]).replace("GULF2", w["score"]).replace("GULF3", w["again"]); rows = []; bad = []
    for i, k, g, rd, sh, nm, what, out, go in IDEAS:
        out = fill(out); bad += [(i, n) for n in unknown(what + " " + out, rd)]; rows.append({"id": i, "k": k, "gate": g, "r": rd.split()[0], "short": sh, "name": nm, "what": what, "out": out, "go": go})
    mis = [[a, fill(b), r] for a, b, r in MISTAKES]; bad += [(a, n) for a, b, r in mis for n in unknown(b, r)]; sc = [list(s) for s in SCORES]; sc[2][1], sc[3][1], sc[4][1] = w["link_both"], w["link_saudi"], w["link_gulf"]
    bad += [(s[0], s[1]) for s in sc if not re.search(rf"(?<!\d){s[1]:.3f}(?!\d)", source(s[4], EXAMS))]; bad += [(a[0], x) for a in ACCT for p in a[1:] for x in [f"{p[0]:+.1f} / {p[1]:.1f}"] if x not in source("129")]
    pap = papers(); bad += [(c[2], n) for c in TEAM for n in unknown(c[3] + " " + c[4], c[6], pap)]; team = {"piles": PILES, "cards": [{"p": p, "m": m, "name": nm, "what": a, "out": b, "go": go} for p, m, nm, a, b, go, rd in TEAM]}
    P = json.load(open(os.path.join(R, "r129", "path129.json"), encoding="utf-8")); a, b = P["k"].index(-10), P["k"].index(6) + 1; cut = lambda v: v[a:b]
    climb = {"k": cut(P["k"]), "gulf": cut(P["all"]["gulf"]), "saudi": cut(P["all"]["saudi"]), "gulf20": cut(P["since20"]["gulf"]), "saudi20": cut(P["since20"]["saudi"]), "n": P["n"], "trades": P["trades"], "acct": ACCT, "per": ["2013-19", "2020-26", "2023-26"]}
    return {"v": 1, "asof": "2026-12-31", "made": "2026-12-31", "team": team, "kinds": KINDS, "gates": GATES, "rows": rows, "scores": sorted(sc, key=lambda s: -s[1]), "climb": climb, "lessons": LESSONS, "mistakes": mis}, bad


if __name__ == "__main__":
    d, bad = build()
    if bad: print("NOT WRITTEN. These numbers do not stand in the results of their round:"); [print("  ", *b) for b in bad]; sys.exit(1)
    p = os.path.join(WORK, "fable", "lab_ideas.json"); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    n = [sum(r["gate"] == g for r in d["rows"]) for g in (1, 2, 3, 4)]; print(f"{len(d['rows'])} ideas: {n[0]} stopped in the practice years, {n[1]} in the unseen years, {n[2]} by real life, {n[3]} came through; every number stands in its round's results; {os.path.getsize(p)} bytes")
