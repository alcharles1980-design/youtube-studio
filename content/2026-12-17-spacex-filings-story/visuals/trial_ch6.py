"""R18 trial chapter (Albert, 20 Dec 2026, 16:08 ET plan): script paragraphs 45-53 (spec entries 41-49) rebuilt the R18 way. Loaded by spec.py (NOTRIAL=1 skips it).
Every picture is unique (GPU-made, visuals/image_notes.yaml, or a NASA archive photo, visuals/sources.yaml), every background moves (bgm: depth-layer parallax, dust or a light sweep),
and each step has its own layout (chart, timeline, document-zoom, split-screen, photo-wall, map, quote, card, full-bleed photo). Words come only from script.md's own picture notes and claims.
Helpers (card, tag, stamp, kin, src, note, quote, CH_TITLES) come from spec.py."""
def BGM(img, mv='lr', fx='', frac=None): return _f({'k': 'bgm', 'img': img, 'mv': mv, 'fx': fx}, frac)
def CLR(frac=None): return _f({'k': 'clear'}, frac)
def CHART(title, items, mx, note='', lastred=True, frac=None): return _f({'k': 'chart2', 'kind': 'bars', 'title': title, 'items': items, 'max': mx, 'note': note, 'lastred': lastred}, frac)
def PIE(pct, title, a, b, frac=None): return _f({'k': 'chart2', 'kind': 'pie', 'pct': pct, 'title': title, 'a': a, 'b': b}, frac)
def TL(title, items, frac=None): return _f({'k': 'tl', 'title': title, 'items': items}, frac)
def DOCZ(title, hl, src, frac=None): return _f({'k': 'docz', 'title': title, 'hl': hl, 'src': src}, frac)
def SPLIT(a, b, frac=None): return _f({'k': 'split', 'a': a, 'b': b}, frac)
def WALL(imgs, t, frac=None): return _f({'k': 'wall', 'imgs': imgs, 't': t}, frac)
def MAP(img, pins, frac=None): return _f({'k': 'map', 'img': img, 'pins': pins, 'fx': 0.0, 'fy': 0.5}, frac)
Q3 = SRC_Q3
ENTRIES = [
 # 41 / P45 (3): not one unusual quarter
 dict(bg='p45a', cam=SLOW, v4=True, chapter=(6, CH_TITLES[6]), steps=[
   [BGM('p45a', 'zm', 'dust'), card('NOT ONE UNUSUAL QUARTER', 'JAN-SEP 2026', 110, 200, frac=0.15), src('Source: SpaceX Q3 2026 10-Q and release; our sums')],
   [CLR(), BGM('p45b', 'lr', 'dust'), CHART('SALES, JANUARY TO SEPTEMBER', [['2025', 13.7, '$13.7B'], ['2026', 27.1, '$27.1B']], 30, 'ABOUT DOUBLE: +97% (OUR SUMS)', frac=0.08), BGM('p45c', 'rl', 'sweep', 0.4), BGM('p45d', 'up', '', 0.7)],
   [CLR(), SPLIT({'img': 'p45l', 'big': '$27.1B', 'cap': 'SALES, JAN-SEP 2026'}, {'img': 'p45r', 'big': '$48.1B', 'cap': 'BUILDING, JAN-SEP 2026: ABOUT 3.5x THE YEAR BEFORE'}, 0.05)],
 ]),
 # 42 / P46 (6): the backlog
 dict(bg='p46a', cam=SLOW, v4=True, steps=[
   [BGM('p46a', 'zm', 'sweep'), kin('SALES ALREADY LINED UP'), src('Source: SpaceX Q3 2026 release (8-K, 20 Oct 2026); 10-Q Q3 2026')],
   [CLR(), BGM('p46b', 'lr', 'dust'), DOCZ('BACKLOG', 'SIGNED BY CUSTOMERS, NOT YET DONE (SOME ALREADY PAID)', 'SOURCE: SPACEX 10-Q Q3 2026, BACKLOG NOTE', 0.05), BGM('p46c', 'rl', '', 0.55)],
   [CLR(), BGM('p46d', 'zm', 'dust'), TL('BACKLOG, BILLIONS OF DOLLARS', [['31 DEC 2025', '$28.4B'], ['30 SEP 2026', '$63.0B: 2.2x (OUR SUM)']], 0.1), BGM('p46e', 'up', '', 0.55)],
   [CLR(), BGM('p46f', 'dn', 'sweep'), card('SPACEX EXPECTS', 'ABOUT 2/3 IN 12 MONTHS', 110, 260, frac=0.1), src('Source: SpaceX 10-Q Q3 2026, Backlog note')],
   [CLR(), BGM('p46g', 'rl'), WALL(['p46w1', 'p46w2', 'p46w3', 'p46w4', 'p46w5', 'p46w6'], 'MUCH OF NEXT YEAR IS ALREADY SIGNED', 0.05)],
   [CLR(), BGM('nasa_iss073e0735314', 'zm', 'dust'), note('A DRAGON CARGO SHIP AT THE SPACE STATION (NOT STARSHIP). IMAGE: NASA', True, 0.2)],
 ]),
 # 43 / P47 (3): Starship
 dict(bg='p47a', cam=SLOW, v4=True, steps=[
   [CLR(), BGM('p47a', 'zm', 'dust'), tag('WHAT IS BEING BUILT', 'ROCKETS', 110, 300, frac=0.1), BGM('p47b', 'rl', '', 0.5), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)')],
   [CLR(), BGM('p47c', 'up', 'sweep'), card('FIRST ORBITAL FLIGHT', 'Q3 2026', 110, 200, frac=0.1), BGM('p47d', 'zo', 'dust', 0.5), tag('STARLINK V3 ON BOARD', '26 SATELLITES', 900, 700, True, frac=0.55)],
   [CLR(), BGM('p47e', 'lr'), quote('SPACEX SAYS: STARSHIP\'S FIRST MISSION TO BRING IN REVENUE', 'SPACEX Q3 2026 RELEASE', 0.1)],
 ]),
 # 44 / P48 (3): Louisiana; Starlink's building
 dict(bg='p48map', cam=SLOW, v4=True, steps=[
   [CLR(), MAP('p48map', [{'x': 0.045, 'y': 0.49, 'l': 'LOUISIANA'}]), CLR(0.3), BGM('p48b', 'lr', 'dust', 0.3), tag('FIRST LAUNCH TARGETED', '2029', 900, 640, True, frac=0.45), BGM('nasa_2010_11_24_maf_aerials_city_8x10', 'zm', '', 0.7), note('NASA\'S MICHOUD ROCKET FACTORY, LOUISIANA, 2010 (NOT THE SPACEPORT SITE). IMAGE: NASA', False, 0.75), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)')],
   [CLR(), BGM('p48c', 'rl', 'sweep'), kin('STARLINK: GROUND STATIONS TOO')],
   [CLR(), BGM('p48d', 'up', 'dust'), card('EACH STARSHIP LAUNCH', 'UP TO 60 SATELLITES', 110, 260, frac=0.1), BGM('p48e', 'lr', 'sweep', 0.5)],
 ]),
 # 45 / P49 (11): the AI building
 dict(bg='p49a', cam=SLOW, v4=True, steps=[
   [CLR(), BGM('p49a', 'zm', 'dust'), kin('WHAT IS BEING BUILT: AI'), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026); 8-K 1 Dec 2026 (filed 4 Dec 2026)')],
   [CLR(), BGM('p49b', 'lr', 'sweep'), CHART('COMPUTING POWER, GIGAWATTS', [['30 SEP 2025', 0.6, '0.6 GW'], ['30 SEP 2026', 1.7, '1.7 GW']], 2.0, 'SPACEX\'S COUNT, IN GIGAWATTS OF POWER', frac=0.12), BGM('p49c', 'rl', '', 0.55)],
   [CLR(), BGM('p49d', 'zm', 'dust'), card('WITHIN A YEAR', 'NEARLY TRIPLED', 110, 260, frac=0.1)],
   [CLR(), BGM('p49e', 'dn', ''), TL('1 DEC 2026: UP TO $51.3B OF AI EQUIPMENT', [['APOLLO-LINKED VEHICLE', 'BUYS THE EQUIPMENT'], ['SPACEX', 'LEASES IT BACK']], 0.1), BGM('p49f', 'up', 'dust', 0.55)],
   [CLR(), BGM('p49g', 'lr', 'sweep'), note('THEN LEASED TO SPACEX', True, 0.2)],
   [CLR(), BGM('p49h', 'zo', ''), quote('RENT RUNS OVER ABOUT FIVE YEARS, INTEREST INCLUDED', 'SPACEX Q3 2026 FILINGS', 0.05), BGM('p49h2', 'lr', 'dust', 0.5), quote('SO LESS COMES OUT OF THE CASH PILE STRAIGHT AWAY', 'OUR READING OF THE FILINGS', 0.5)],
   [CLR(), SPLIT({'img': 'p49i', 'big': 'TERAFAB', 'cap': 'SPACEX\'S PLAN TO MAKE CHIPS'}, {'img': 'p49j', 'big': 'TESLA + INTEL', 'cap': 'THE PARTNERS IN THE PLAN'}, 0.05)],
   [CLR(), BGM('p49k', 'rl', 'dust'), card('TEXAS, AUG 2026', '$16.8B+ FIRST PHASE', 110, 260, frac=0.1), BGM('p49k2', 'up', 'sweep', 0.5)],
   [CLR(), BGM('p49l', 'zo', 'dust'), kin('FURTHER OUT: AI IN ORBIT')],
   [CLR(), BGM('p49m', 'lr', 'sweep'), DOCZ('SPACEX 424B4 PROSPECTUS, 11 JUN 2026', '"WE EXPECT TO BEGIN DEPLOYING OUR ORBITAL AI COMPUTE SATELLITES AS EARLY AS 2028"', 'SOURCE: SPACEX 424B4 (11 JUN 2026)', 0.05), CLR(0.5), BGM('p49m2', 'zo', '', 0.5), stamp('SPACEX\'S OWN WORDS', 'red', 130, 760, -1, frac=0.52)],
   [CLR(), BGM('p49n', 'dn', 'dust'), BGM('p49n2', 'zm', '', 0.5), CHART('BUILDING FOR EVERY $1 OF SALES, Q3 2026', [['ROCKETS', 0.91, '$0.91'], ['STARLINK', 0.29, '$0.29'], ['AI', 2.18, '$2.18']], 2.4, 'OUR ARITHMETIC', frac=0.5)],
 ]),
 # 46 / P50 (4): good news
 dict(bg='p50a', cam=SLOW, v4=True, chapter=(7, CH_TITLES[7]), steps=[
   [CLR(), BGM('p50a', 'zm', 'dust'), kin('GOOD NEWS IN THE SAME FILINGS'), src(Q3, 0.15)],
   [CLR(), BGM('p50b', 'lr', ''), TL('STARLINK OPERATING PROFIT, JULY TO SEPTEMBER', [['Q3 2025', '$1.2B'], ['Q3 2026', '$2.4B: ABOUT DOUBLE']], 0.1)],
   [CLR(), BGM('p50c', 'up', 'sweep'), card('AI BUSINESS: FIRST OPERATING PROFIT', '+$431M', 110, 240, frac=0.1), BGM('p50c2', 'dn', 'dust', 0.5)],
   [CLR(), BGM('p50d', 'dn', 'dust'), BGM('p50e', 'zm', '', 0.5), quote('THE BUSINESS THAT PAYS FOR THE OTHERS WAS STILL GROWING', 'OUR READING OF THE Q3 2026 FIGURES', 0.05), quote('THE BIGGEST SPENDER COVERED ITS OWN RUNNING COSTS, FOR ONE QUARTER', 'OUR READING OF THE Q3 2026 FIGURES', 0.52)],
 ]),
 # 47 / P51 (3): one customer
 dict(bg='p51a', cam=SLOW, v4=True, steps=[
   [CLR(), BGM('p51a', 'zm', ''), stamp('WHAT COULD GO WRONG', 'red', 130, 300, -1), src('Source: SpaceX 10-Q Q3 2026, Concentration of risk')],
   [CLR(), SPLIT({'img': 'p51b', 'big': '34.5%', 'cap': 'ONE CUSTOMER OF THE AI BUSINESS (NOT NAMED)'}, {'img': 'p51c', 'big': '65.5%', 'cap': 'ALL OTHER SALES, Q3 2026 (OUR SUM)'}, 0.05), SPLIT({'img': 'p51e', 'big': '34.5%', 'cap': 'ONE CUSTOMER OF THE AI BUSINESS (NOT NAMED)'}, {'img': 'p51f', 'big': '65.5%', 'cap': 'ALL OTHER SALES, Q3 2026 (OUR SUM)'}, 0.55)],
   [CLR(), BGM('p51d', 'rl', 'dust'), card('IF THAT CUSTOMER LEFT', 'ABOUT A THIRD OF SALES GOES', 110, 260, frac=0.1)],
 ]),
 # 48 / P52 (2): Musk's votes
 dict(bg='p52a', cam=SLOW, v4=True, steps=[
   [CLR(), BGM('p52a', 'zm', ''), PIE(82.3, 'PROSPECTUS: VOTES AFTER THE SHARE SALE (ABOUT)', 'MUSK\'S SHARE OF THE VOTES', 'ENOUGH TO DECIDE THEM ON HIS OWN', 0.05), BGM('p52b', 'lr', '', 0.35), BGM('p52c', 'rl', '', 0.7), src(SRC_424 + '; our arithmetic')],
   [CLR(), BGM('p52d', 'lr', 'dust'), DOCZ('SPACEX 424B4 PROSPECTUS, RISK FACTORS', 'RISK LISTED: DEPENDENCE ON MR. MUSK', 'SOURCE: SPACEX 424B4 (11 JUN 2026)', 0.05)],
 ]),
 # 49 / P53 (3): two softer spots
 dict(bg='nasa_ksc_20180206_ph_kls02_0042', cam=SLOW, v4=True, steps=[
   [CLR(), BGM('nasa_ksc_20180206_ph_kls02_0042', 'zm', 'dust'), kin('TWO SOFTER SPOTS'), note('ARCHIVE PHOTO: FALCON HEAVY, FEB 2018. IMAGE: NASA', True, 0.3)],
   [CLR(), SPLIT({'img': 'p53b1', 'big': '44', 'cap': 'LAUNCHES, Q3 2025'}, {'img': 'p53b2', 'big': '35', 'cap': 'LAUNCHES, Q3 2026'}, 0.05), SPLIT({'img': 'p53b3', 'big': '44', 'cap': 'LAUNCHES, Q3 2025'}, {'img': 'p53b4', 'big': '35', 'cap': 'LAUNCHES, Q3 2026'}, 0.55)],
   [CLR(), BGM('p53c', 'lr', ''), CHART('STARLINK MONTHLY REVENUE PER CONSUMER SUBSCRIBER', [['Q3 2025', 83, '$83'], ['Q2 2026', 66, '$66'], ['Q3 2026', 69, '$69']], 95, '', frac=0.1), BGM('p53d', 'zm', '', 0.5)],
 ]),
]
