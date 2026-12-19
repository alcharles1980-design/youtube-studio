# Part 3: Chapter 5 (body 33-40 = script paragraphs 37-44) and Chapter 6 (body 41-45 = script paragraphs 45-49). Art-director builder, 19 Dec 2026.
# Overlay order in the engine: tags under cards (covers hide tags), stamps/kin/src/note on top of covers; so tags only where no cover follows.
RANGE = (33, 45)
_p03_Q3 = 'Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Note 3'
ENTRIES = [
 # 33 = p37 "So SpaceX went into the summer with that cash in hand, and eleven days after..." (2 sentences)
 dict(bg='vault_door', cam=SLOW, chapter=(5, CH_TITLES[5]), steps=[
   [src('Source: SpaceX 8-Ks of 23 and 26 Jun 2026; 10-Q Q3 2026'),
    card('THE SHARE SALE CLOSED', '15 JUN 2026', x=70, y=170, frac=0.15),
    stamp('11 DAYS AFTER THE SALE', 'red', x=1180, y=250, r=-3, frac=0.55),
    card('SOLD: BONDS', '$25B OF BONDS', x=70, y=400, frac=0.8)],
   [card('BRIDGE LOAN ($20B)', 'REPAID IN FULL', x=70, y=630, frac=0.25),
    note('THE REST: FEES AND GENERAL PURPOSES', big=False, frac=0.7)],
 ]),
 # 34 = p38 "Third-quarter sales were far higher than a year earlier, and the AI business grew fastest." (1 sentence)
 dict(bg=CH('q3', 0), cam=NOCAM, steps=[
   [src('Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Note 3'),
    CV('q3', 1, 0.1),
    stamp('UP 161%', 'red', x=1400, y=600, r=-3, big=True, frac=0.38),
    CV('q3seg', 0, 0.58),
    stamp('AI GREW FASTEST', 'ink', x=1000, y=880, r=-2, frac=0.64)],
 ]),
 # 35 = p39 "SpaceX gives three main reasons." / "New contracts renting computing power ... Cursor ..." (2 sentences)
 dict(bg=P, cam=NOCAM, steps=[
   [src('Source: SpaceX Q3 2026 release; 424B4, Business; 8-K 14 Aug 2026'),
    tag('SPACEX GIVES', 'THREE REASONS', 520, 380, frac=0.1)],
   [CV('reasons', 0),
    stamp('$1.25B A MONTH', 'ink', x=1050, y=760, r=-3, frac=0.2),
    CV('reasons', 1, 0.42),
    CV('reasons', 2, 0.62)],
 ]),
 # 36 = p40 "To see how the whole group was doing, we added up ..." / "We used SpaceX's own figures ..." (2 sentences)
 dict(bg=P, cam=NOCAM, steps=[
   [src('Source: SpaceX Q3 2026 release; our sum'),
    kin('OPERATING RESULTS, JAN-SEPT 2026', 0.1),
    blocks(['STARLINK +$5.2B', 'ROCKETS -$1.2B', 'AI -$3.3B'], 0.35)],
   [stamp("SPACEX'S OWN FIGURES", 'ink', x=130, y=330, r=-2, frac=0.1),
    tag('OUR ARITHMETIC', 'ADDED UP', 1100, 330, frac=0.5)],
 ]),
 # 37 = p41 "Across those nine months, Starlink's profit was bigger ..." / "What was left over, ... 705 million dollars ..." (2 sentences)
 dict(bg=CH('ops9', 0), cam=NOCAM, steps=[
   [src('Source: SpaceX Q3 2026 release; our sum'),
    stamp('ROCKETS + AI LOSSES', 'red', x=640, y=235, r=-2, frac=0.5)],
   [CV('ops9', 1, 0.35),
    stamp('OUR ARITHMETIC', 'red', x=1250, y=215, r=-2, frac=0.72)],
 ]),
 # 38 = p42 "Building was a different matter, ..." / "By our arithmetic, its spending on building ran about 10 billion ahead ..." (2 sentences)
 dict(bg=P, cam=NOCAM, steps=[
   [src('Source: SpaceX 10-Qs for Q2 and Q3 2026; Q3 2026 release; our sums'),
    tag('THE THIRD QUARTER', 'ON ITS OWN', 300, 330, frac=0.15),
    tag('BUILDING', 'DIFFERENT', 1000, 560, red=True, frac=0.5)],
   [CV('gap', 1, 0.04),
    stamp('OUR ARITHMETIC', 'red', x=130, y=300, r=-2, frac=0.3),
    stamp('ABOUT $10B AHEAD', 'ink', x=130, y=410, r=-2, frac=0.52)],
 ]),
 # 39 = p43 "During those same three months, its cash and the investments ... fell by about as much." / "Already, the pile ... was shrinking."
 dict(bg=CH('cash', 0), cam=NOCAM, steps=[
   [src('Source: SpaceX 10-Qs; our sum'),
    tag('JULY TO SEPTEMBER', 'SAME 3 MONTHS', 1050, 380, frac=0.3),
    CV('cash', 1, 0.72)],
   [stamp('THE PILE IS SHRINKING', 'red', x=1000, y=250, r=-2, frac=0.1)],
 ]),
 # 40 = p44 "Most of that building was for AI." / "For every dollar of AI sales that quarter, ... 2 dollars and 18 cents ..." (chapter 5 last)
 dict(bg=CH('gap', 1), cam=NOCAM, steps=[
   [src('Source: SpaceX Q3 2026 release; our sums')],
   [CV('perdollar', 1),
    stamp('OUR ARITHMETIC', 'red', x=1150, y=300, r=-2, frac=0.3),
    CV('perdollar', 2, 0.55),
    stamp('EVERY $1 OF AI SALES', 'ink', x=1200, y=820, r=-2, frac=0.82)],
 ]),
 # 41 = p45 "The spending was racing ahead, but so were sales." / "Over the first three quarters of 2026 ... 13.7 ... 27.1" / "Spending on building, though, grew much faster" (chapter 6 first)
 dict(bg='factory_cranes', cam=SLOW, chapter=(6, CH_TITLES[6]), steps=[
   [src('Source: SpaceX Q3 2026 10-Q and release; our sums'),
    tag('JANUARY TO SEPTEMBER 2026', 'SALES + SPENDING', 150, 250, frac=0.15)],
   [stamp('ALMOST DOUBLED: +97%', 'red', x=1150, y=330, r=-2, frac=0.2),
    CV('nine', 1, 0.45)],
   [CV('nine', 2),
    stamp('ABOUT 3.5x, OUR SUM', 'ink', x=1150, y=560, r=-2, frac=0.3)],
 ]),
 # 42 = p46 "SpaceX's filings also show work lined up ahead." / "That is work customers have signed up for ..." / "SpaceX calls this its backlog." / "This backlog grew from 28.4 ... to 63 ..."
 dict(bg=P, cam=NOCAM, steps=[
   [src('Source: SpaceX 10-Q Q3 2026; 424B4; Q2 and Q3 2026 releases; our sum'),
    card("IN SPACEX'S FILINGS", 'WORK AHEAD', x=110, y=280, frac=0.1)],
   [card('CUSTOMERS SIGNED UP', 'NOT YET DONE', x=110, y=560, frac=0.15),
    stamp('SOME ALREADY PAID FOR', 'ink', x=1000, y=480, r=-3, frac=0.55)],
   [stamp('BACKLOG', 'red', x=1100, y=650, r=-4, big=True)],
   [CV('backlog', 0, 0.15),
    CV('backlog', 1, 0.62)],
 ]),
 # 43 = p47 "For the rockets, the filings point to Starship ..." / "Starship made its first orbital flight ..." / "According to SpaceX, that was also Starship's first mission to bring in revenue."
 dict(bg='starship_launch', cam=SLOW, steps=[
   [src('Source: SpaceX Q3 2026 release; 424B4'),
    kin('STARSHIP: 2025 RESEARCH BILL', 0.12)],
   [stamp('FIRST ORBITAL FLIGHT', 'red', x=110, y=300, r=-2, frac=0.12),
    tag('STARLINK V3 ON BOARD', '26 SATELLITES', 1150, 300, frac=0.6)],
   [stamp('FIRST REVENUE MISSION', 'ink', x=110, y=430, r=-2),
    note('STARSHIP V3 (PLAN): 100 TONNES TO ORBIT, FULLY REUSABLE', frac=0.4)],
 ]),
 # 44 = p48 "Beyond Starship itself, SpaceX plans a new spaceport in Louisiana ... first launch targeted for 2029."
 dict(bg='spaceport_coast', cam=SLOW, steps=[
   [src('Source: SpaceX Q3 2026 release'),
    kin('STARBASE, LOUISIANA', 0.1),
    stamp('THOUSANDS OF FLIGHTS A YEAR', 'ink', x=1000, y=300, r=-2, frac=0.45),
    tag('FIRST LAUNCH TARGETED', '2029', 1250, 640, frac=0.72)],
 ]),
 # 45 = p49 "For AI, much of the money goes into computing power on the ground ... 1.7 gigawatts" / "Further out, ... satellites" / "In the words of its prospectus ..." (chapter 6 last)
 dict(bg='data_centre_hall', cam=SLOW, steps=[
   [src('Source: SpaceX 424B4; Q3 2026 release'),
    stamp('COMPUTING POWER ON THE GROUND', 'ink', x=130, y=150, r=-2, frac=0.3),
    tag('NAMEPLATE COMPUTE, 30 SEP 2026', '1.7 GW', 1000, 600, frac=0.72)],
   [BG('orbit_satellite'),
    stamp('FURTHER OUT', 'ink', x=130, y=760, r=-2, frac=0.05)],
   [quote('"We expect to begin deploying our orbital AI compute satellites as early as 2028"', 'SpaceX prospectus (424B4)', 0.1),
    stamp('A PLAN, NOT A RESULT', 'red', x=130, y=880, r=-2, frac=0.6)],
 ]),
]
