# Part 4: Chapter 7 (WHAT COULD GO WRONG), the Payoff and the Close (end card)
RANGE = (46, 58)
ENTRIES = [
 # 46 = script p50 "There is good news in the same filings, too." / "Starlink's profit ..." / "And in that quarter on its own, the AI business ..."
 dict(bg=CH('good', 0), cam=NOCAM, chapter=(7, CH_TITLES[7]), steps=[
   [stamp('GOOD NEWS, SAME FILINGS', 'ink', 1130, 200, -3, frac=0.15), src(SRC_Q3)],
   [CV('good', 1), src(SRC_Q3)],
   [CV('good', 2), stamp('A FIRST FOR AI', 'red', 1380, 760, -3, frac=0.55), src(SRC_Q3)],
 ]),
 # 47 = p51 "They also set out what could go wrong." / "One customer accounted for 20.9 percent of SpaceX's revenue in 2025."
 dict(bg=P, cam=SLOW, steps=[
   [kin('A RISK PAGE', 0.1), stamp('WHAT COULD GO WRONG', 'red', 130, 330, -3, True, frac=0.3), face('calm', 0.4), src(SRC_424)],
   [card('CUSTOMER A, NOT NAMED', '20.9% OF 2025 REVENUE', 130, 600), tag('CUSTOMER A', 'NOT NAMED', 950, 470, True, frac=0.45), face('calm'), src(SRC_424)],
 ]),
 # 48 = p52 "At the share sale, Musk was ... chief executive ..." / "The prospectus said ... 82.3 percent of the votes." / "Elsewhere it lists ... dependence ... as a risk."
 dict(bg='boardroom_empty', cam=SLOW, steps=[
   [name('ELON MUSK, AT THE SHARE SALE (JUNE 2026)', 'CEO, CHIEF TECHNICAL OFFICER, CHAIRMAN'), src(SRC_424)],
   [card('PROSPECTUS: AFTER THE SALE', 'MUSK: ABOUT 82.3% OF THE VOTES', 110, 45), src(SRC_424)],
   [quote('We are highly dependent on the continued service and performance of Mr. Musk', 'SpaceX 424B4, Risk Factors'), src(SRC_424)],
 ]),
 # 49 = p53 "Two softer spots ..." / "SpaceX made 35 launches ..., down from 44 ..." / "And while Starlink kept adding consumer subscribers, each one paid less ..."
 dict(bg=CH('launches', 0), cam=NOCAM, steps=[
   [stamp('TWO SOFTER SPOTS', 'red', 1000, 220, -3, frac=0.15), src(SRC_Q3)],
   [CV('launches', 1, 0.5), src(SRC_Q3)],
   [CV('revsub', 0), CV('revsub', 2, 0.55), src(SRC_Q3)],
 ]),
 # 50 = p54 "Then, on 20 October 2026, ... special committee to look at combining with Tesla."
 dict(bg='boardroom_empty', cam=SLOWER, steps=[
   [kin('20 OCTOBER 2026', 0.1), tag('SPECIAL COMMITTEE', 'SPACEX + TESLA?', 120, 330, frac=0.45), stamp('A POSSIBLE COMBINATION', 'ink', 1050, 330, -3, frac=0.75), src('Source: SpaceX 10-Q, Q3 2026')],
 ]),
 # 51 = p55 "On 7 December 2026, ... 'unable to reach agreement ...'" / "Afterwards its board dissolved the committee ..."
 dict(bg=P, cam=SLOW, steps=[
   [quote('the parties were unable to reach agreement on price and other terms', 'SpaceX 8-K, 7 Dec 2026'), kin('7 DECEMBER 2026', 0.1), src('Source: SpaceX 8-K, 7 Dec 2026')],
   [stamp('COMMITTEE DISSOLVED', 'red', 130, 690, -3, True), card('SPACEX SAYS', 'STAND-ALONE STRATEGY CONTINUES', 130, 820, frac=0.5), src('Source: SpaceX 8-K, 7 Dec 2026')],
 ]),
 # 52 = p56 "The filings leave three questions open." / "They don't say who that one customer is, how the money ..., or which terms ..."
 dict(bg='stepping_stones', cam=SLOW, steps=[
   [kin('THREE QUESTIONS THE FILINGS LEAVE OPEN', 0.15), src('Source: SpaceX 424B4; 8-K 7 Dec 2026')],
   [card('QUESTION 1', 'WHO IS CUSTOMER A?', 110, 250, frac=0.1), card('QUESTION 2', 'HOW IS THE IPO MONEY SPLIT?', 110, 500, frac=0.45), card('QUESTION 3', 'WHICH TERMS, BEYOND PRICE, BLOCKED THE TESLA DEAL?', 110, 750, frac=0.75), src('Source: SpaceX 424B4; 8-K 7 Dec 2026')],
 ]),
 # 53 = p57 (PAYOFF) "So who has paid for SpaceX?" / founder + private / "After that came the millions paying for Starlink." / "Since June 2026 ... shareholders ... bonds." / "With building now running ahead ..."
 dict(bg=CH('payers', 0), cam=NOCAM, chapter=(0, 'THE PAYOFF'), steps=[
   [kin('SO WHO HAS PAID FOR SPACEX?', 0.15), src('Source: SEC filing index; NASA SP-2014-617; SpaceX Q3 2026 release and 10-Q; 8-K 26 Jun 2026; our sums')],
   [stamp('PRIVATE MONEY, THEN NASA', 'ink', 900, 200, -2, frac=0.2), CV('payers', 0, 0.55)],
   [CV('payers', 1)],
   [CV('payers', 2, 0.1)],
   [stamp('BUILDING RUNS AHEAD OF CASH IN', 'ink', 1000, 780, -2, frac=0.1), stamp('OUR READING: THE SHARE SALE PAYS THE DIFFERENCE', 'red', 130, 900, -2, frac=0.45), tag('NEW MONEY SINCE JUNE 2026', 'SHARE SALE + BONDS', 1250, 250, True, frac=0.75), src('Source: SpaceX Q3 2026 release; our sums')],
 ]),
 # 54 = p58 "Four things come next." / "SpaceX's next quarterly results come first, ... date." / "After those, in the first half of 2027, ... airwaves ..."
 dict(bg='calendar_desk', cam=SLOW, steps=[
   [kin('FOUR THINGS COME NEXT', 0.1), src(SRC_Q3)],
   [card('NEXT QUARTERLY RESULTS', 'DATE NOT YET ANNOUNCED', 110, 250), stamp('COMES FIRST', 'ink', 1100, 300, -3, frac=0.5), src(SRC_Q3)],
   [card('FIRST HALF OF 2027', 'AIRWAVES DEAL FOR STARLINK MOBILE', 110, 560, frac=0.3), stamp('EXPECTED TO CLOSE', 'red', 1100, 700, -3, frac=0.7), src(SRC_Q3)],
 ]),
 # 55 = p59 "On 12 June 2027, the lock-up on Musk's own shares ... comes to an end."
 dict(bg=P, cam=SLOW, steps=[
   [card('12 JUNE 2027', "MUSK'S SHARES LEAVE THE LOCK-UP", 130, 250, frac=0.1), stamp('LOCK-UP ENDS', 'red', 130, 560, -3, True, frac=0.5), face('calm', 0.3), src(SRC_424)],
 ]),
 # 56 = p60 "Last, SpaceX assumes ... end of November that year ... EchoStar, paid for mostly in its own shares."
 dict(bg='radio_tower_field', cam=SLOW, steps=[
   [card('BY 30 NOV 2027 (SPACEX\'S ASSUMPTION)', 'ECHOSTAR AIRWAVES PURCHASE', 110, 250, frac=0.1), tag('ABOUT', '$19.6B', 120, 500, frac=0.45), tag('MOSTLY IN SPACEX SHARES', 'ABOUT $11.1B', 120, 740, frac=0.65), src('Source: SpaceX 10-Q Q3 2026, Spectrum Transaction')],
 ]),
 # 57 = p61 "NASA's own history describes the 2006 deal ..." / "In 2026, SpaceX's prospectus said ... 'to fund our growth strategy'."
 dict(bg=CH('words', 0), cam=NOCAM, steps=[
   [src('Source: NASA SP-2014-617, chapter 5; SpaceX 424B4, Use of Proceeds')],
   [CV('words', 1), src('Source: NASA SP-2014-617, chapter 5; SpaceX 424B4, Use of Proceeds')],
 ]),
 # 58 = p62 (CLOSE, end card) "Every figure ... dated source ..." / "Which turn in SpaceX's story surprised you most ...?" / "This video is for education only, not investment advice."
 dict(bg=P, cam=SLOW, steps=[
   [endcard(NO_NEXT, 'calm'), stamp('EVERY FIGURE HAS A DATED SOURCE', 'ink', 130, 400, -2, frac=0.55)],
   [card('YOUR TURN', 'WHICH TURN SURPRISED YOU MOST?', 130, 520)],
   [stamp('FOR EDUCATION ONLY', 'red', 130, 840, -2)],
 ]),
]
