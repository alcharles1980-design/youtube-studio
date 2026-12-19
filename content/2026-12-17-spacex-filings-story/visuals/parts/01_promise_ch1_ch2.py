# Part 1: Promise (0-1), Chapter 1 (2-11), Chapter 2 (12-17). Built by the lead art-director, 19 Dec 2026. Helpers come from spec.py's header (no import).
RANGE = (0, 17)
ENTRIES = [
 # 0 Promise, 1 sentence: three blocks fill in as named
 dict(bg=P, cam=SLOW, steps=[
   [kin('SPACEX TODAY: THREE BUSINESSES'), blocks(['ROCKETS', 'STARLINK', 'AI']), src('Source: SpaceX 424B4, 11 Jun 2026; Q3 2026 release')],
 ]),
 # 1 Promise, 2 sentences: Q3 2026 sales split (12% / 36% / 52%, ledger c64-c65: $1.77B, $5.25B, $7.56B)
 dict(bg=P, cam=SLOW, steps=[
   [bars('SALES, JULY TO SEPTEMBER 2026', [['ROCKETS', '12%  $1,767M', 12]]), src('Source: SpaceX Q3 2026 release; our sums')],
   [bars('SALES, JULY TO SEPTEMBER 2026', [['ROCKETS', '12%  $1,767M', 12], ['STARLINK', '36%  $5,248M', 36], ['AI', '52%  $7,560M', 52]]),
    stamp('OUR ARITHMETIC', 'ink', 1250, 100, -3), face('thinking', 0.6), stamp('WHICH PAYS FOR THE OTHERS?', 'red', 110, 800, -2, frac=0.75)],
 ]),
 # 2 Ch1 start, 2 sentences: incorporation, 14 March 2002; Musk name card
 dict(bg='incorporation_desk', cam=SLOW, chapter=(1, CH_TITLES[1]), steps=[
   [card('DELAWARE, INCORPORATED', '14 MARCH 2002', 110, 300, frac=0.15), src('Source: SpaceX 424B4, Corporate Information')],
   [kin('SPACE EXPLORATION TECHNOLOGIES'), name('ELON MUSK', 'FOUNDER'), stamp('INCORPORATED', 'red', 1100, 700, -3, frac=0.5)],
 ]),
 # 3 SEC notice, August 2002, amount not shown
 dict(bg='piggy_bank_table', cam=SLOW, steps=[
   [kin('PRIVATE MONEY FIRST')],
   [card('SEC NOTICE: PRIVATE SHARE SALE', 'AUGUST 2002', 110, 300), note('Amount not shown in the notice'), src('Source: SEC EDGAR, SpaceX filing index (Regulation D notices)')],
 ]),
 # 4 atoll again: Falcon 1, attempt 1; fuel leak
 dict(bg='atoll_rocket_dusk_v3', cam=(1.0, 1.1, 0.2, 0.1), steps=[
   [tag('FALCON 1', 'ATTEMPT 1', 110, 330, red=True), stamp('X', 'red', 1000, 330, -4, big=True), kin('FAA: A FUEL LEAK', frac=0.55), src('Source: FAA, 2Q 2006 launch report')],
 ]),
 # 5 NASA agreement 18 Aug 2006, $278 million
 dict(bg='nasa_table', cam=SLOW, steps=[
   [card('NASA + SPACEX', '18 AUG 2006', 110, 300), tag('NASA AGREEMENT', '$278 MILLION', 900, 620, frac=0.6), src('Source: NASA SP-2014-617, chapters 3 and 5')],
   [kin('A WAY TO CARRY CARGO TO ORBIT'), stamp('A COMMERCIAL WAY TO ORBIT', 'ink', 110, 700, -2, frac=0.55)],
 ]),
 # 6 stepping stones; the quote; steps FINANCE, DESIGN REVIEWS, DEMO FLIGHTS
 dict(bg='stepping_stones', cam=SLOW, steps=[
   [quote('TO BE PAID IN INCREMENTS UPON SUCCESSFUL MILESTONE COMPLETION', 'NASA, SP-2014-617, chapter 5'), src('Source: NASA SP-2014-617, chapter 5'), stamp('PAID AS EACH STEP IS DONE', 'red', 110, 130, -2, frac=0.6)],
   [card('FIRST', 'FINANCE', 100, 780), stamp('SPACEX RAISES ITS OWN PART', 'ink', 110, 130, -2, frac=0.5)],
   [card('THEN, WITH TESTS', 'DESIGN REVIEWS', 520, 780, frac=0.1), card('ON THE WAY TO', 'DEMO FLIGHTS', 1260, 780, frac=0.6)],
 ]),
 # 7 coin stacks: NASA 278 + 118 = 396; SpaceX 454 = 53%
 dict(bg=CH('cots', 0), cam=NOCAM, steps=[
   [src('Source: NASA SP-2014-617, chapters 5 and 6; our sum'), stamp('NASA ADDED MORE', 'ink', 1100, 200, 2, frac=0.5)],
   [CV('cots', 1), tag('SPACEX PUT IN', '53%', 1480, 300, red=True), stamp('OUR ARITHMETIC', 'ink', 1300, 700, -3, frac=0.5)],
   [tag('MUSK, THEN COLLEAGUES IN', 'SILICON VALLEY', 130, 215, frac=0.1), stamp('LATER ROUNDS', 'red', 1300, 150, 2, frac=0.1)],
 ]),
 # 8 Shotwell: financial struggles, name card, her answer, quote
 dict(bg='open_book_desk', cam=SLOW, steps=[
   [kin('FINANCIAL STRUGGLES'), src('Source: NASA SP-2014-617, chapter 5')],
   [name('GWYNNE SHOTWELL', 'PRESIDENT OF SPACEX')],
   [stamp('FINDING INVESTORS', 'ink', 700, 780, -2, frac=0.1), stamp('PERSUADING CUSTOMERS', 'red', 700, 890, 2, frac=0.55)],
   [quote('I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it', 'Gwynne Shotwell, NASA interview, 15 Jan 2013'), stamp('IN HER OWN WORDS', 'ink', 700, 800, -2, frac=0.5)],
 ]),
 # 9 Falcon 1 attempt 2, March 2007, about 300 km, roll problem
 dict(bg='rocket_high_sky', cam=SLOW, steps=[
   [tag('FALCON 1, MARCH 2007', 'ATTEMPT 2', 110, 330, red=True), src('Source: FAA, 2Q 2007 launch report')],
   [tag('CLIMBED TO', 'ABOUT 300 KM', 1100, 760)],
   [kin('SECOND STAGE: A ROLL PROBLEM'), stamp('NO ORBIT', 'red', 1250, 420, -4, frac=0.5)],
 ]),
 # 10 attempt 3, August 2008, stages collide
 dict(bg='stages_separate', cam=SLOW, steps=[
   [tag('FALCON 1', 'ATTEMPT 3', 110, 330, red=True), kin('AUGUST 2008'), src('Source: FAA, 2008 Year in Review')],
   [stamp('FIRST STAGE STRUCK THE SECOND', 'ink', 110, 800, -2), stamp('NO ORBIT', 'red', 1250, 300, 3, frac=0.5)],
 ]),
 # 11 timeline: three crosses, one tick; FAA words (chapter 1 last line: late step)
 dict(bg=CH('attempts', 0), cam=NOCAM, steps=[
   [CV('attempts', 1), src('Source: NASA SP-2014-617; FAA, 2008 Year in Review')],
   [CV('p01_faa', 0, frac=0.6), src('Source: FAA, 2008 Year in Review')],
 ]),
 # 12 Ch2 start, 2 sentences: payslip, then NASA offers work
 dict(bg='incorporation_desk', cam=(1.0, 1.1, 0.3, 0.2), chapter=(2, CH_TITLES[2]), steps=[
   [card('REACHING ORBIT ONCE', "DOESN'T PAY WAGES", 110, 300, frac=0.15), src('Source: NASA SP-2014-617, chapter 6'), stamp('A PAYSLIP, NO NAME ON IT', 'ink', 110, 600, -2, frac=0.6)],
   [card('ONLY MONTHS LATER', 'NASA OFFERS WORK', 110, 300), stamp('REGULAR WORK PAYS', 'red', 1000, 650, 3, frac=0.5)],
 ]),
 # 13 contract card, 23 Dec 2008, $1.6 billion, 12 flights
 dict(bg='dragon_capsule_orbit', cam=SLOW, steps=[
   [card('CARGO TO THE SPACE STATION, 23 DEC 2008', '$1.6 BILLION', 110, 300), tag('DRAGON CAPSULE', '12 FLIGHTS', 110, 650, red=True, frac=0.55), kin('A NASA CONTRACT', frac=0.2), stamp('CARGO FLIGHTS ON DRAGON', 'red', 900, 880, -2, frac=0.75), src('Source: NASA SP-2014-617, chapter 6')],
 ]),
 # 14 split: milestones vs deliveries
 dict(bg='nasa_table', cam=(1.0, 1.1, 0.4, 0.2), steps=[
   [split2('2006: PAID PER MILESTONE', '2008: PAID PER DELIVERY'), stamp('THROUGH 2012', 'ink', 110, 760, -2, frac=0.3),
    note('In all, NASA paid $396M under the 2006 agreement; 18 milestones added', big=False, frac=0.6), src('Source: NASA SP-2014-617, chapters 5 and 6')],
 ]),
 # 15 Falcon 9 and Dragon: 4 sentences
 dict(bg='falcon9_pad_day_v2', cam=SLOW, steps=[
   [card('ROCKET', 'FALCON 9', 110, 300), card('CAPSULE', 'DRAGON', 110, 560, frac=0.3), kin('DEVELOPED WITH NASA MONEY'), src('Source: NASA SP-2014-617; SpaceX 424B4'), stamp('BOTH CAME GOOD', 'red', 1050, 700, -3, frac=0.65)],
   [tag('FIRST FLIGHT', '4 JUNE 2010', 1150, 200)],
   [BG('dragon_capsule_orbit'), stamp('BERTHED AT THE STATION: 25 MAY 2012', 'red', 110, 720, -2), note("SpaceX: first commercial spacecraft to deliver cargo to and from the station", frac=0.5)],
   [stamp('DRAGON CARRIED PEOPLE TOO', 'ink', 110, 330, -2, frac=0.05), stamp('78 CREW MEMBERS FROM 20 COUNTRIES, BY 31 MAR 2026', 'red', 110, 800, -2, frac=0.45)],
 ]),
 # 16 landing, December 2015
 dict(bg='booster_landing', cam=SLOW, steps=[
   [kin('A DIFFERENT KIND OF SUCCESS')],
   [tag('LANDED UPRIGHT', 'DECEMBER 2015', 110, 700), quote('what many deemed impossible', "SpaceX's own words, 424B4 Prospectus Summary")],
 ]),
 # 17 reuse (chapter 2 last line: late step)
 dict(bg='booster_landing', cam=(1.0, 1.1, 0.3, 0.1), steps=[
   [kin('A ROCKET THAT LANDS CAN FLY AGAIN')],
   [tag('REUSED ROUTINELY', 'BY 2017', 110, 700), src("Source: SpaceX 424B4, Business (SpaceX's own account)")],
   [CV('reuse', 1, frac=0.1), stamp("SPACEX'S OWN COUNT", 'ink', 1150, 575, -2, frac=0.6)],
 ]),
]
