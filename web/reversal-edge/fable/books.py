"""The document lab/books for the page Proof > Books: 100 books, one lesson each in plain words, and what our own tests say about it.

    python3 books.py          checks the list (100 books, every number of our own tests stands in the files of its rounds) and writes $RE_WORK/fable/lab_books.json

How they were read: I (Claude) know these books from my training; the lessons are in my own words, nothing is quoted. Seven old ones are free of copyright and were opened word for word on 31 December 2026
(texts of the public PG-19 library, storage.googleapis.com/deepmind-gutenberg): read = 2 the whole book, 1 its key chapters. The verdict is about the RULE in our data, not about the book."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", "research"); WORK = os.environ.get("RE_WORK", HERE)
SHELF = [["tape", "Big players and volume"], ["chart", "Charts and signals"], ["trend", "Trends and strength"], ["value", "Value and patience"], ["proof", "Testing and machines"], ["size", "How much to bet"], ["opt", "Options and swings"], ["crowd", "Crowds and your own head"], ["inside", "How a market works inside"]]
VERDICT = [["h", "Held", "its lesson held in our tests"], ["m", "Partly", "one part held, another did not"], ["f", "Failed", "its rule did not work in our tests"], ["n", "Not a test", "good to know, nothing to measure"]]
# shelf, verdict, title, author, year, lesson, what our data say, rounds, read
B = [
    ("tape", "m", "Studies in Tape Reading", "Richard D. Wyckoff", 1910, "Big players have to hide. Compare how much was traded with how far the price moved.", "His climax day (a new low on heavy money, closing strong) did worse than the average share: −0.42 points in Saudi. But three footprints of big money, put together, do sort Saudi shares a little.", "153 151", 0),
    ("tape", "f", "Master the Markets", "Tom Williams", 2005, "A fall on huge volume that closes well above its low means that strong hands are buying.", "Such days did worse than the average share afterwards, in Saudi and in 40 other countries (−0.38 points).", "153", 0),
    ("tape", "f", "Trades About to Happen", "David H. Weis", 2013, "When a fall gets quieter and quieter, nobody is left to sell.", "Three lower closes, each on less money: −0.50 points in Saudi, −0.39 abroad, after costs.", "153", 0),
    ("tape", "m", "A Complete Guide to Volume Price Analysis", "Anna Coulling", 2013, "Volume tells you whether to believe a move.", "In 576 rules, an average price weighted by volume was no better than a plain average. But where a share stands against its busiest day does say a little.", "151", 0),
    ("tape", "m", "Maximum Trading Gains with Anchored VWAP", "Brian Shannon", 2023, "Start the average price on a day that mattered. Then you see whether its buyers are winning or losing.", "As a rule to buy and sell: no. As a sign: yes. Shares above the average price since their busiest day did a little better afterwards.", "151", 0),
    ("tape", "f", "Steidlmayer on Markets", "J. Peter Steidlmayer", 1989, "Price is only an advert. Where most of the trading happened is what people accepted as fair.", "Buying far under that zone and selling on the way back lost against the average share in every year 2020–26.", "151", 0),
    ("tape", "m", "Mind Over Markets", "James Dalton", 1990, "Know the day before you trade it: quiet inside the usual zone, or breaking out of it.", "Breaking out upwards beat the average share in 8 of the last 10 years, most of all in 2023. Coming back inside from below lost in all 10.", "151", 0),
    ("tape", "h", "How to Trade in Stocks", "Jesse Livermore", 1940, "Never buy more of a share only because it fell.", "True. 86 of 100 ladders of extra purchases win, but the few others take back 82 of every 100 won.", "153", 0),
    ("tape", "m", "Reminiscences of a Stock Operator", "Edwin Lefèvre", 1923, "The big money is in the sitting, not in the trading.", "The best holding time turned round: 60 sessions in 2013–19, 30 since 2020. Neither patience nor hurry always wins.", "151", 0),
    ("tape", "m", "My Adventures with Your Money", "George Graham Rice", 1913, "A promoter confesses: he held the price up himself while he sold, and the public heard the news last.", "The official market makers in Riyadh do not do that: after they start, the price does what the average share does. And false breaks downward are no gift: many of them are a slightly bad sign.", "152 151", 1),
    ("tape", "h", "Frenzied Finance", "Thomas W. Lawson", 1905, "Insiders first create the good mood, then hand their shares to the public in it.", "There is a trace of it. When most of a month's shares changed hands near its top, the next weeks were a little worse. That held on 2020–26.", "151", 1),
    ("tape", "f", "Profitable Stock Exchange Investments", "H. V. Brandenburg & Co.", 1901, "A broker's booklet: buy a little more after every fall of 1%, sell when the price is back. “It has never failed to win.”", "Today's “grid” robots sell the same idea. 86 of 100 win. All together they earned less than the average share, in Saudi and in nearly every other country.", "153", 2),

    ("chart", "f", "Technical Analysis of Stock Trends", "Robert Edwards and John Magee", 1948, "Shapes repeat because people repeat. A sharp rise, a short pause, and the rise goes on (the flag).", "The flag: −1.36 points in Saudi, +0.03 in 40 other countries, after costs.", "153", 0),
    ("chart", "m", "Encyclopedia of Chart Patterns", "Thomas Bulkowski", 2000, "Do not believe a pattern. Count how often it worked.", "The counting is right: this page does the same. His own filter against false bounces did not help our rule.", "43", 0),
    ("chart", "f", "Technical Analysis of the Financial Markets", "John J. Murphy", 1999, "Trade with the trend. A rising average is a floor under the price.", "Buying when the price touches its rising average did worse than the average share in 5 of 7 years since 2020.", "151", 0),
    ("chart", "m", "New Concepts in Technical Trading Systems", "J. Welles Wilder", 1978, "Measure a share's usual daily range (ATR), and see when it ran too far too fast (RSI).", "His ruler is good, we still use it. His signal is not: buying a two-day RSI dip in US shares loses money at double costs.", "98", 0),
    ("chart", "f", "Bollinger on Bollinger Bands", "John Bollinger", 2001, "Two lines around an average show when a price is unusually far away.", "US shares in an uptrend, bought at the lower line: −1.7% a year in 2020–26, and once a fall of 50%.", "98", 0),
    ("chart", "f", "Japanese Candlestick Charting Techniques", "Steve Nison", 1991, "The shape of one day shows who won, buyers or sellers.", "Waiting for a strong green candle after our signal did not make better purchases than buying at once.", "42", 0),
    ("chart", "m", "Trading for a Living", "Alexander Elder", 1993, "Mind, method, money. Risk little on one trade, and use a stop.", "Small bets: yes, each position of Strategy A is 2.5% of the account. Stops: tried in three rounds, none was good.", "151 69", 0),
    ("chart", "h", "Trading Systems and Methods", "Perry J. Kaufman", 1978, "A rule that works only with one exact setting does not work.", "Strategy A passes this test: all 1,536 settings of it made money in 2016–26.", "151", 0),
    ("chart", "h", "Beyond Technical Analysis", "Tushar Chande", 1997, "Keep your rule simple, and expect less than the test shows.", "Expect the middle of all settings: about +1.2% a year on the whole account since 2020. Not the best line on a chart.", "151", 0),
    ("chart", "f", "Day Trading with Short Term Price Patterns", "Toby Crabel", 1990, "After the narrowest day of seven, the price is ready to run.", "Not far enough: −0.35 points in Saudi, −0.40 abroad after costs. Above 0 in 1 of 40 countries.", "153", 0),
    ("chart", "f", "Long-Term Secrets to Short-Term Trading", "Larry Williams", 1999, "“Oops”: a share opens in panic under yesterday's low and comes back. Buy it.", "−0.34 points in Saudi, −0.38 abroad after costs. Above 0 in none of 40 countries.", "153", 0),
    ("chart", "f", "Street Smarts", "Laurence Connors and Linda Raschke", 1995, "“Turtle soup”: buy when the break of a 20-day low turns out to be false.", "Inside our rule it was no better than without. And shares with many false breaks did not do better afterwards.", "43 151", 0),
    ("chart", "f", "Short Term Trading Strategies That Work", "Larry Connors and Cesar Alvarez", 2008, "Buy short, sharp dips in strong shares, sell at the first bounce.", "In the US it loses at double costs. In Saudi single dips lose; only dips in a market-wide storm pay.", "98", 0),
    ("chart", "f", "Winning on Wall Street", "Martin Zweig", 1986, "When suddenly almost every share rises at once, a new rise has begun.", "14 famous signals of a turning market were tried, his among them. None passed at home and abroad.", "47", 0),
    ("chart", "m", "Stock Trader's Almanac", "Yale Hirsch", 1967, "Markets have seasons: January, the turn of the month, the days before a holiday.", "In Saudi no calendar effect held. In US income funds the January rebound did.", "45 123", 0),

    ("trend", "m", "How I Made $2,000,000 in the Stock Market", "Nicolas Darvas", 1960, "Buy a share when it breaks out of its box upwards, never when it falls.", "New highs pay in Saudi only together with the stock score, and in calm weather. That book is followed on paper: the Leaders.", "106", 0),
    ("trend", "f", "How to Make Money in Stocks", "William J. O'Neil", 1988, "Own the leaders: strong profits, a strong price, new highs.", "In the US a strong price was worth +1.34 points in 1994–2003, then +0.24, and −0.04 in 2013–19. Used up.", "131", 0),
    ("trend", "f", "Trade Like a Stock Market Wizard", "Mark Minervini", 2013, "A strong share whose swings get smaller and smaller is about to jump.", "−0.29 points in Saudi, −0.16 abroad, after costs.", "153", 0),
    ("trend", "f", "Secrets for Profiting in Bull and Bear Markets", "Stan Weinstein", 1988, "Buy only when a share leaves its long bottom and climbs over its 30-week average.", "+1.40 points in Saudi, but only 160 cases: that can be luck. Abroad −0.77.", "153", 0),
    ("trend", "m", "Way of the Turtle", "Curtis Faith", 2007, "A simple trend rule, the right bet size, and the nerve to take every signal.", "41 versions without the stock score: none held in all old periods. With the score and in calm weather it does.", "106", 0),
    ("trend", "f", "Following the Trend", "Andreas Clenow", 2013, "Follow trends in many markets at once: bonds, gold, oil, shares.", "As a home for our waiting money it was worse than safe US bills in 2020–26, with a fall of 13% on the way.", "113", 0),
    ("trend", "m", "Stocks on the Move", "Andreas Clenow", 2015, "Every week, own the shares that climb most steadily.", "In Saudi this sign came late: weak before 2020, +2.0 points since.", "112", 0),
    ("trend", "m", "Dual Momentum Investing", "Gary Antonacci", 2014, "Own what was strongest for a year, and only while it is rising at all.", "Abroad it holds: +0.31 points a month, above 0 in 32 of 39 countries. In Saudi −0.52.", "153", 0),
    ("trend", "f", "Quantitative Momentum", "Wesley Gray and Jack Vogel", 2016, "A smooth climb beats a jumpy one.", "Saudi shares without a sudden jump: +0.1 points before 2020, −0.2 since, −0.5 since 2023.", "112", 0),
    ("trend", "m", "Systematic Trading", "Robert Carver", 2015, "Do not look for the best version. Spread the money over many.", "Spread over all 1,536 versions, Strategy A fell less since 2016 (3.2% against 3.8%) and grew nearly as much. On 2004–19 it was worse. So no change.", "151", 0),
    ("trend", "m", "The Ivy Portfolio", "Mebane Faber and Eric Richardson", 2009, "Own a market only while it stands above its ten-month average.", "In Saudi it fell too far in 2013–19 and worked after 2020. Not steady enough.", "45", 0),
    ("trend", "m", "What Works on Wall Street", "James O'Shaughnessy", 1996, "Join cheap and strong. One sign alone is not enough.", "Several signs helped a little for Saudi shares. Together they were not better than the stock score alone.", "112", 0),

    ("value", "m", "Security Analysis", "Benjamin Graham and David Dodd", 1934, "A price is not a worth. Read the accounts and ask for a margin of safety.", "Skipping companies that lose money is part of Strategy A. A US score from accounts gave +0.75 points in 2011–15 and −0.09 in 2016–19.", "132", 0),
    ("value", "m", "The Intelligent Investor", "Benjamin Graham", 1949, "The market is a moody partner. Use his bad days, for example to buy a fund for less than what is inside it.", "Funds far under their worth do come back: six of seven lines held. The rule waits for your yes.", "114", 0),
    ("value", "n", "How to Invest Money", "George Garr Henry", 1908, "Two tides move all prices: the interest on money, and the state of business.", "Not tested. Our rules look at prices, not at interest rates.", "", 1),
    ("value", "n", "One Up on Wall Street", "Peter Lynch", 1989, "Buy what you understand, at a fair price for its growth.", "Too early to judge: our dated Saudi accounts are only a few years old.", "", 0),
    ("value", "h", "The Essays of Warren Buffett", "Warren Buffett, Lawrence Cunningham", 1997, "Be greedy only when others are fearful.", "The heart of Strategy A: it buys only while the whole market is in a storm. The same dips on ordinary days lose money.", "100", 0),
    ("value", "h", "Margin of Safety", "Seth Klarman", 1991, "First, do not lose. Cash is not lazy, it waits for its price.", "Most of the account waits. Three ways to put that money to work were all worse than safe US bills in 2020–26.", "113", 0),
    ("value", "h", "The Most Important Thing", "Howard Marks", 2011, "Do not ask how much you can win. Ask how far you can fall.", "Every growth number on this page stands beside its worst fall. That is the number that makes people give up.", "", 0),
    ("value", "f", "The Little Book That Beats the Market", "Joel Greenblatt", 2005, "Rank companies by good and cheap, and buy the top of the list every year.", "Our US score from company accounts helped until 2015 and gave −0.09 points in 2016–19.", "132", 0),
    ("value", "h", "A Random Walk Down Wall Street", "Burton Malkiel", 1973, "Most patterns die once you pay the costs.", "576 rules around the average price, all together: −0.33 points a trade against the average share since 2020.", "151", 0),
    ("value", "h", "The Little Book of Common Sense Investing", "John C. Bogle", 2007, "Costs are certain. Profits are not.", "Every idea here is tested again at double costs. Most short-term ideas die exactly there.", "98", 0),
    ("value", "m", "Stocks for the Long Run", "Jeremy Siegel", 1994, "Over decades, shares beat everything.", "The average Saudi share grew +7.1% a year in 2004–19. On the way it once fell 73%. “Long” has to be long enough.", "153", 0),
    ("value", "h", "Triumph of the Optimists", "Elroy Dimson, Paul Marsh, Mike Staunton", 2002, "Do not learn from the winning country only. Look at all of them.", "That is why new ideas also have to work in about 40 other countries. A year of strength works in most of them, and not in Saudi.", "153", 0),
    ("value", "f", "Contrarian Investment Strategies", "David Dreman", 1998, "The crowd goes too far. Buy what everybody has given up.", "The Saudi shares with the worst three years did 0.85 points worse than the average share in the year after.", "153", 0),
    ("value", "f", "The New Finance", "Robert Haugen", 1995, "Calm shares earn as much as wild ones, with less fear.", "In Saudi the calmest fifth grew +4.0% a year, all shares together +7.1%. It fell a little less, 65% against 73%. Less fear, but less money.", "153", 0),

    ("proof", "h", "The Evaluation and Optimization of Trading Strategies", "Robert Pardo", 2008, "Walk forward: choose on the past, trade the next year, count only that.", "This is the test you asked for. The best VWAP rule of each January 2009–19 promised +2.2% a trade and paid −1.4%.", "151", 0),
    ("proof", "h", "Evidence-Based Technical Analysis", "David Aronson", 2006, "The best of a thousand tries is mostly luck.", "A machine searched thousands of rules here. Its best one earned nothing in the years it had not seen.", "46", 0),
    ("proof", "m", "Advances in Financial Machine Learning", "Marcos López de Prado", 2018, "Most backtests are false discoveries. Let a second model decide how much to bet.", "The warning held every time. The second model did not help our rule.", "62", 0),
    ("proof", "h", "Active Portfolio Management", "Richard Grinold and Ronald Kahn", 1995, "A small edge is enough if you can use it often.", "The stock score on your map has only a small link with the next weeks (0.118, 0 is chance). But it has it evening after evening.", "113", 0),
    ("proof", "h", "Quantitative Portfolio Management", "Michael Isichenko", 2021, "Mix weak forecasts that make different mistakes.", "It worked for the size of moves: our formula and the option prices together were better than the formula alone.", "144", 0),
    ("proof", "h", "Advanced Portfolio Management", "Giuseppe Paleologo", 2021, "Split every move into the market's part and the share's own part.", "Both are habits that stay. How much a Saudi share follows the market kept its order for years (0.61, then 0.65; 1 = the same order).", "152", 0),
    ("proof", "h", "Quantitative Trading", "Ernest Chan", 2008, "The most common mistake is to use tomorrow's data by accident.", "Every rule here is run again with the later days cut off. If one old signal changes, the rule is wrong.", "", 0),
    ("proof", "f", "Algorithmic Trading", "Ernest Chan", 2013, "Prices that belong together come back together. Measure how fast.", "Measuring how fast did not help our rule. And the twins (two papers of one company) once fell 22.7%, too much.", "117", 0),
    ("proof", "h", "Adaptive Markets", "Andrew Lo", 2017, "Edges live like species: they are born, they spread, they die.", "Seen three times: price strength in the US, reports behind the moves (gone after 2019), and the hot Saudi share that cools the next day (gone since 2023).", "131 133 148", 0),
    ("proof", "h", "A Non-Random Walk Down Wall Street", "Andrew Lo and Craig MacKinlay", 1999, "Prices are not pure chance. But the part that is not chance is small.", "The three footprints are like that: real on 2020–26 (+5.7 of 100), and small.", "151", 0),
    ("proof", "h", "Efficiently Inefficient", "Lasse Heje Pedersen", 2015, "Markets leave just enough on the table to pay the people who do the work.", "Cheap and dear options can be told apart a little. The gap between the buying and the selling price takes it all.", "142", 0),
    ("proof", "n", "The Man Who Solved the Market", "Gregory Zuckerman", 2019, "Thousands of tiny edges, traded cheaply, by machines that never argue.", "Not for us. Tiny edges need far lower costs than ours.", "", 0),

    ("size", "m", "Trade Your Way to Financial Freedom", "Van K. Tharp", 1998, "Not the entry but the size of the bet decides how you end.", "Size: yes, the worst fall follows it closely. His stops: tried in three rounds, none was good.", "45 69", 0),
    ("size", "h", "Portfolio Management Formulas", "Ralph Vince", 1990, "Even a winning rule ruins you if each bet is too big.", "The same trades with bigger places fell much deeper and did not grow faster in step.", "45 67", 0),
    ("size", "h", "Fortune's Formula", "William Poundstone", 2005, "Bet in line with your edge, and then only half of that.", "Strategy A stays far below even the half: 2.5% of the account in one share.", "151", 0),
    ("size", "h", "A Man for All Markets", "Edward O. Thorp", 2017, "Find an edge you can prove, bet so that you survive being wrong, stop when it is gone.", "The three questions of every round here: is it real, how far can it fall, does it still work since 2023?", "", 0),
    ("size", "h", "Against the Gods", "Peter L. Bernstein", 1996, "Risk can be measured. The future cannot be known.", "How far a share will move can be forecast well. Where it goes cannot.", "136", 0),
    ("size", "n", "When Genius Failed", "Roger Lowenstein", 2000, "Right in the long run, and broke in a month: they had borrowed too much.", "Not a rule to test. It is why nothing on this page is bought with borrowed money.", "", 0),
    ("size", "f", "Value at Risk", "Philippe Jorion", 1996, "Name the loss you must expect in a bad month.", "For ten sold promises at once we could not name it honestly through 2008. So the page does not show such a number.", "145", 0),
    ("size", "m", "Market Wizards", "Jack D. Schwager", 1989, "All winners are different. All of them made sure that no single loss could hurt.", "Small places did that here: the worst fall since 2020 was 3.8%. Quick stops did not help.", "151 69", 0),

    ("opt", "m", "Option Volatility and Pricing", "Sheldon Natenberg", 1988, "Trade the size of the moves, not the direction.", "The size can be forecast: 92 of 100 floors promised, 91 held. Earning from it after costs: not yet.", "137", 0),
    ("opt", "m", "Volatility Trading", "Euan Sinclair", 2008, "Forecast the swing, then buy it cheap or sell it dear.", "The cheapest options were worth only 3.6 more than the dearest for each 100 of swing. The gap between buying and selling costs 7 to 9.", "142", 0),
    ("opt", "h", "Positional Option Trading", "Euan Sinclair", 2020, "Selling insurance is paid for a reason: sometimes the house burns.", "One crash took six years to win back. Sold puts grew +0.2% a year in 2020–26, the same shares +5.4%.", "137", 0),
    ("opt", "f", "Options as a Strategic Investment", "Lawrence G. McMillan", 1980, "There is an option strategy for every opinion.", "Selling a put instead of buying the share, at the best moments we know: 0.4% a trade against 1.8%.", "140", 0),
    ("opt", "h", "Options, Futures, and Other Derivatives", "John C. Hull", 1989, "An option costs what it costs to copy it.", "That is why its price already contains nearly all of our forecast.", "142", 0),
    ("opt", "h", "The Volatility Surface", "Jim Gatheral", 2006, "Every date and every distance has its own price of fear, and they move together.", "Adding these prices made our forecast of moves better, on 52,551 cases.", "144", 0),
    ("opt", "f", "The Volatility Smile", "Emanuel Derman and Michael Miller", 2016, "Deep falls are insured at a dearer price, and that price says something.", "Not which shares will rise: −0.01 points in 2020–26.", "143", 0),
    ("opt", "h", "Dynamic Hedging", "Nassim Nicholas Taleb", 1997, "On paper you can protect yourself every second. In real life the gap eats you.", "Seen with real option prices: the gap between buying and selling was larger than the edge.", "142", 0),

    ("crowd", "h", "Memoirs of Extraordinary Popular Delusions", "Charles Mackay", 1841, "People go mad together and come to their senses one by one.", "Riyadh had its own chapter in 2006. The average Saudi share fell 73% from its top.", "153", 1),
    ("crowd", "n", "Lombard Street", "Walter Bagehot", 1873, "A panic feeds on refusal. It ends when somebody with money keeps lending.", "Not a rule to test. But it says why storms end, and Strategy A lives on that.", "", 1),
    ("crowd", "n", "The New York Stock Exchange in the Crisis of 1914", "H. G. S. Noble", 1915, "The exchange closed for months. Whoever had to sell could not.", "No test can show this. It is a reason for small places and no borrowed money.", "", 1),
    ("crowd", "f", "Manias, Panics, and Crashes", "Charles P. Kindleberger", 1978, "Every bubble has the same chapters: a story, easy credit, greed, doubt, flight.", "We tried to teach a machine when a storm is over, with 1,077 storms. It was not good enough.", "116", 0),
    ("crowd", "h", "The Art of Contrary Thinking", "Humphrey B. Neill", 1954, "When everybody thinks alike, everybody is likely to be wrong.", "In Saudi you are paid for buying a fall only when nearly everyone is selling.", "100", 0),
    ("crowd", "h", "Fooled by Randomness", "Nassim Nicholas Taleb", 2001, "A long row of wins can be luck.", "So every idea plays against shuffled names. The footprints beat 200 of 200 mixes.", "151", 0),
    ("crowd", "h", "The Black Swan", "Nassim Nicholas Taleb", 2007, "One day can decide ten years.", "One crash took the sold puts six years to win back.", "137", 0),
    ("crowd", "h", "The (Mis)Behavior of Markets", "Benoit Mandelbrot and Richard Hudson", 2004, "Wild days come in groups, and they are far wilder than the textbook says.", "The groups are what makes the size of moves forecastable.", "136", 0),
    ("crowd", "n", "Thinking, Fast and Slow", "Daniel Kahneman", 2011, "Our head sees stories in noise, and a loss hurts more than a gain pleases.", "Not a rule to test. It is why every plan here is written before the test, not after.", "", 0),
    ("crowd", "h", "The Winner's Curse", "Richard Thaler", 1992, "Strange prices that should not exist: funds below their worth, and January.", "In US income funds both are there. The January rebound passed its exam and waits for your yes.", "123", 0),
    ("crowd", "f", "Beyond Greed and Fear", "Hersh Shefrin", 1999, "People sell winners too early and keep losers, so prices remember what holders paid.", "The average price the holders paid gave no rule that beat a plain average.", "151", 0),
    ("crowd", "n", "Trading in the Zone", "Mark Douglas", 2000, "Think in rows of trades, not in the next one.", "Not a rule to test. But Strategy A trades so seldom that one year says little.", "", 0),
    ("crowd", "h", "Superforecasting", "Philip Tetlock and Dan Gardner", 2015, "Say a chance in numbers, then keep score.", "The page does. Of 100 floors, 92 were promised and 91 held.", "137", 0),

    ("inside", "h", "Trading and Exchanges", "Larry Harris", 2003, "A dealer does not push prices. He is paid for being there.", "True for the official market makers in Riyadh: a smaller daily range (−3.8 of 100), and no effect on where the price goes.", "152", 0),
    ("inside", "h", "Market Microstructure Theory", "Maureen O'Hara", 1995, "Those who know more leave traces when they trade.", "Three footprints show it: the best fifth of Saudi shares did +0.51 points, the worst −0.54, in 20 sessions.", "151", 0),
    ("inside", "h", "Empirical Market Microstructure", "Joel Hasbrouck", 2007, "The hidden cost of a share can be read from its prices.", "Measured that way, the cost of a Saudi share is a habit that stays (0.62, then 0.63; 1 = the same order).", "152", 0),
    ("inside", "h", "Trades, Quotes and Prices", "Jean-Philippe Bouchaud and others", 2018, "Big orders are cut into small pieces, so the same hand buys for days.", "Which Saudi shares are lifted into the close stays the same for years (0.74, then 0.68).", "152", 0),
    ("inside", "h", "Market Microstructure in Practice", "Charles-Albert Lehalle and Sophie Laruelle", 2013, "The opening and the closing auction are where the crowd meets.", "The bounce after a deep opening gap sits in the opening price itself. An hour later nothing was left.", "", 0),
    ("inside", "h", "The Science of Algorithmic Trading", "Robert Kissell", 2013, "Count the cost before the trade, not after.", "A share's own dip record is worth about as much as one trade costs. So the page shows it and does not trade it.", "152", 0),
]
KEEP = [  # what I take from the shelf: the lesson, where the page uses it, books (titles)
    ["Choose on the past, count only the future.", "The new tab Walk-forward shows it for every January since 2009.", ["The Evaluation and Optimization of Trading Strategies", "Evidence-Based Technical Analysis"]],
    ["Never buy more only because it fell.", "Strategy A buys a share once. The ladder of 1901 shows why.", ["How to Trade in Stocks", "Profitable Stock Exchange Investments"]],
    ["Buy a fall only when everybody is selling.", "The storm gate of Strategy A.", ["The Essays of Warren Buffett", "The Art of Contrary Thinking"]],
    ["The size of the bet decides the fall.", "2.5% of the account in one share, no borrowed money.", ["Portfolio Management Formulas", "Fortune's Formula"]],
    ["Big players leave traces, small ones.", "New on the chart of a Saudi share: the VWAP picture and the footprints.", ["Studies in Tape Reading", "Market Microstructure Theory"]],
    ["A share has a character.", "New on the Stocks page: Habits.", ["Empirical Market Microstructure", "Trades, Quotes and Prices"]],
    ["Costs decide.", "Every idea is tested again at double costs.", ["The Little Book of Common Sense Investing", "The Science of Algorithmic Trading"]]]


def plain(t): return t.replace("−", "-").replace("–", "-").replace("**", "").replace(",", "")


def source(rounds):
    o = ""
    for r in rounds.split():
        d = os.path.join(R, "r" + r); assert os.path.isdir(d), r
        for f in sorted(os.listdir(d)):
            if f.endswith((".md", ".out", ".json")) and os.path.getsize(os.path.join(d, f)) < 400_000: o += plain(open(os.path.join(d, f), encoding="utf-8", errors="replace").read()) + "\n"
    return o + plain(open(os.path.join(HERE, "..", "HANDOFF.md"), encoding="utf-8").read())


def unknown(text, rounds):
    """the numbers of a text that stand neither in the files of its rounds nor in HANDOFF.md"""
    t = re.sub(r"\b(19|20)\d\d(-\d\d(\d\d)?)?\b", " ", plain(text)); src = source(rounds) if re.search(r"\d", t) else ""; bad = []
    for n in re.findall(r"[+-]?\d[\d.]*\d|\d", t):
        n = n.rstrip("."); k = n.lstrip("+-")
        if k in ("0", "1", "100"): continue
        if not re.search(r"(?<![\d.])" + (re.escape(n) if n[0] == "-" else r"\+?" + re.escape(k)) + r"(?!\d|\.\d)", src) and not re.search(r"(?<![\d.])" + re.escape(k) + r"0*(?!\d|\.\d)", src): bad.append(n)
    return bad


def build():
    bad = []; t = [b[2] for b in B]; bad += [("count", len(B))] if len(B) != 100 else []; bad += [("twice", x) for x in t if t.count(x) > 1]; bad += [("shelf or verdict", b[2]) for b in B if b[0] not in [s[0] for s in SHELF] or b[1] not in [v[0] for v in VERDICT]]
    bad += [(b[2], n) for b in B for n in unknown(b[6], b[7])]; bad += [("no book", x) for k in KEEP for x in k[2] if x not in t]; bad += [("no round", b[2]) for b in B if b[1] in "mf" and not b[7]]
    rows = [[SHELF.index(next(s for s in SHELF if s[0] == b[0])), b[1], b[2], b[3], b[4], b[5], b[6], b[7].split()[0] if b[7] else "", b[8]] for b in B]
    return {"v": 1, "asof": "2026-12-31", "shelf": [s[1] for s in SHELF], "verdict": VERDICT, "rows": rows, "keep": [[a, b, [t.index(x) for x in c]] for a, b, c in KEEP], "ladder": json.load(open(os.path.join(R, "r153", "ladder153_sa.json"))), "ladder_world": json.load(open(os.path.join(R, "r153", "ladder153_world.json")))}, bad


if __name__ == "__main__":
    d, bad = build()
    if bad: print("NOT WRITTEN:"); [print("  ", *b) for b in bad]; sys.exit(1)
    p = os.path.join(WORK, "fable", "lab_books.json"); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(d["rows"]), "books:", ", ".join(f"{sum(r[1] == v[0] for r in d['rows'])} {v[1].lower()}" for v in VERDICT), "|", sum(r[8] > 0 for r in d["rows"]), "opened in the original | every number of our tests stands in its round |", os.path.getsize(p), "bytes")
