# Picture plan for the BODY of the SpaceX video (script draft 3o). HEADER written by the lead art-director, 19 Dec 2026.
# The 59 entries (one per script paragraph after the hook, in order) live in visuals/parts/NN_*.py; see parts/README.md for the ranges.
# Shared helpers below are the ONLY place figures/colours/covers are defined; parts use them directly (no import; see parts/README.md).
# Steps: step i appears with sentence i; an overlay with 'frac' appears that far into its sentence. Engine limits (page_tmpl.html):
#   cards: last 3 kept per paragraph (a COVER is a card); stamps: last 2; quote, kin, name, src, note, face: 1 each; tags: all.
import pathlib, runpy
HOOK_PARAGRAPHS = 4   # script paragraphs 0-3 are the hook; spec index 0 = script paragraph 4 (Promise, 1 sentence)
P = 'paper'           # the plain paper page (the only background that may be used more than twice)
HERE = pathlib.Path(__file__).resolve().parent
# ---- sources: one constant per claim group (R12: the on-screen source line = the script note's Source:)
SRC_Q3 = 'Source: SpaceX Q3 2026 release; 10-Q'
SRC_424 = 'Source: SpaceX 424B4, 11 Jun 2026'
SRC_NASA = 'Source: NASA SP-2014-617'
SRC_FAA = 'Source: FAA launch reports'
# ---- COVER / DROP / IMG: a full-frame picture swapped in INSIDE a paragraph (copied from the NVIDIA video; tilt cancelled exactly).
# A cover is a card, so at most 3 per paragraph, and never mix other cards in a paragraph that uses covers beyond the 3-card limit.
# Sizes are vw/vh sums on purpose: contract_check NUMBERS would read px values as numbers drawn on screen.
def COVER(inner):
    return {'k': 'card', 'kick': '', 'x': 828, 'y': 456, 'big': '</div><div style="width:9vw;height:9vh;position:relative"><div style="position:absolute;z-index:-1;left:calc(5%*9 + 5%);top:calc(5%*9 + 5%);width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);transform:translate(calc(-5%*9 - 5%),calc(-5%*9 - 5%)) rotate(1.2deg);overflow:hidden">' + inner + '</div></div><div>'}
def DROP(frac=None):   # three empty off-screen cards push a cover out of the 3-card window (a hard cut back to the background)
    return [dict({'k': 'card', 'kick': '', 'big': '', 'x': 3000 + i * 10, 'y': 3000}, **({'frac': frac} if frac else {})) for i in range(3)]
def IMG(name):         # any picture in backgrounds/ as a cover's content
    return '<img src="bg/' + name + '.jpg" style="display:block;width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);object-fit:cover">'
def CV(name, stage, frac=None):
    """A chart/plate cover: backgrounds/cv_<name>_<stage>.jpg made by charts.py (same pixels as the matching bg CH(name, stage)). Returns an overlay dict."""
    d = COVER(IMG(f'cv_{name}_{stage}'))
    if frac: d['frac'] = frac
    return d
def CH(name, stage):   # background name of a chart picture, for dict(bg=CH('cots', 0), cam=NOCAM, ...)
    return f'ch_{name}_{stage}'
def BG(name):          # a background used as a cover's picture (e.g. a drawn scene swapped in mid-paragraph)
    return COVER(IMG(name))
NOCAM = (1.0, 1.0, 0, 0)       # charts: no camera move (the chart must not crop or drift)
SLOW = (1.09, 1.15, 0, 0)      # drawn scenes: gentle push-in; z0 1.09 keeps every drawn picture's frame line and paper margin outside the 40-727 crop (pictures review r7 finding 11; needs z >= 1.077 at the bottom)
SLOWER = (1.09, 1.13, 0.2, 0)
# ---- charts.py: what each chart picture is (name -> stages). Drawn to scale, labelled, >= 90 px inside the frame.
#   cots(2) starlink_sales(3) starlink_profit(2) rocket_sales(2) two2025(2) group_sales(2) ai_vs_starlink(3) ipo(3) q3(2) q3seg(5) ops9(2) gap(2) cash(2)
#   perdollar(3) nine(4) backlog(5) launches(3) revsub(3) good(3) reuse(2) attempts(2) reasons(3) compute(3) words(2) payers(3)
# ---- overlay helpers (positions keep every overlay >= 32 px inside every edge; the chapter band covers y > 910 for the first 3 s)
def kin(t, frac=None):                  return _f({'k': 'kin', 't': t}, frac)
def src(t, frac=None):                  return _f({'k': 'src', 't': t}, frac)
def note(t, big=True, frac=None):       return _f({'k': 'note', 't': t, 'big': big}, frac)   # big=True: 34 px boxed note (phone legible)
def stamp(t, c='ink', x=110, y=300, r=-3, big=False, frac=None): return _f({'k': 'stamp', 't': t, 'c': c, 'x': x, 'y': y, 'r': r, **({'big': True} if big else {})}, frac)
def card(kick, big, x=110, y=300, frac=None): return _f({'k': 'card', 'kick': kick, 'big': big, 'x': x, 'y': y}, frac)
def tag(a, v, x, y, red=False, frac=None):    return _f({'k': 'tag', 'a': a, 'v': v, 'x': x, 'y': y, **({'red': True} if red else {})}, frac)
def quote(q, s, frac=None):             return _f({'k': 'quote', 'q': q, 's': s}, frac)
def name(n, r, frac=None):              return _f({'k': 'name', 'n': n, 'r': r}, frac)   # a name card only: NO drawn likeness of a real person (P24)
def face(f, frac=None):                 return _f({'k': 'face', 'f': f}, frac)          # the Analyst (our own character)
def chap(n, t, frac=None):              return _f({'k': 'chap', 'n': n, 't': t}, frac)
def blocks(items, frac=None):           return _f({'k': 'blocks', 'items': items}, frac)
def split2(a, b, frac=None):            return _f({'k': 'split2', 'a': a, 'b': b}, frac)
def pie(pct, a, b, title, frac=None):   return _f({'k': 'pie', 'pct': pct, 'a': a, 'b': b, 'title': title, 'big': f'{round(pct, 1)}%', 'rest': f'{round(100 - pct, 1)}%: {b}'}, frac)   # rounded here: the engine would print 17.700000000000003%
def bars(title, items, frac=None):      return _f({'k': 'bars', 'title': title, 'items': items}, frac)   # items [label, text, value]; width = value x 9.5 px; first bar red
def endcard(nxt, f='calm', frac=None):  return _f({'k': 'endcard', 'next': nxt, 'f': f}, frac)
def _f(d, frac):
    if frac: d['frac'] = frac
    return d
# The end card names no next video (the script names none): cover the engine's 'NEXT VIDEO' panel with a paper block (copied from the NVIDIA spec).
NO_NEXT = '<div style="position:absolute;inset:-44px;background:#F7F5F0"></div>'
# ---- chapter titles for the band (kept short enough for one line)
CH_TITLES = {1: 'PAID STEP BY STEP', 2: 'A CUSTOMER, THEN A ROCKET THAT COMES BACK', 3: 'THE DISH PAYS', 4: 'A THIRD BUSINESS, AND A SHARE SALE',
             5: 'THE THIRD QUARTER OF 2026', 6: 'WHAT SPACEX SAYS IT IS BUILDING', 7: 'GOOD NEWS, THEN WHAT COULD GO WRONG'}

# ==== BODY PICTURE PLAN: joined by scripts/spec_join.py on 2026-12-19 from visuals/parts/ (4 parts, 59 entries). Edit this file from now on;
#      the part files are in git history (git log --diff-filter=D -- visuals/parts/). ====

# ---- part 01_promise_ch1_ch2.py: body indexes 0-17 (script paragraphs 4-21)
# Part 1: Promise (0-1), Chapter 1 (2-11), Chapter 2 (12-17). Built by the lead art-director, 19 Dec 2026. Helpers come from spec.py's header (no import).
_RANGE_01 = (0, 17)
_PART_01 = [
 # 0 Promise, 1 sentence: three blocks fill in as named
 dict(bg=P, cam=SLOW, steps=[
   [kin('SPACEX TODAY: THREE BUSINESSES'), blocks(['ROCKETS'], 0.25), blocks(['ROCKETS', 'STARLINK'], 0.5), blocks(['ROCKETS', 'STARLINK', 'AI'], 0.78), src('Source: SpaceX 424B4, 11 Jun 2026; Q3 2026 release')],
 ]),
 # 1 Promise, 2 sentences: Q3 2026 sales split (12% / 36% / 52%, ledger c64-c65: $1.77B, $5.25B, $7.56B)
 dict(bg=P, cam=SLOW, steps=[
   [bars('SALES, JULY TO SEPTEMBER 2026', [['ROCKETS', '12%  $1,767M', 12]]), src('Source: SpaceX Q3 2026 release; our sums')],
   [bars('SALES, JULY TO SEPTEMBER 2026', [['ROCKETS', '12%  $1,767M', 12], ['STARLINK', '36%  $5,248M', 36], ['AI', '52%  $7,560M', 52]]),
    stamp('OUR ARITHMETIC', 'ink', 1250, 100, -3), face('thinking', 0.6), stamp('WHICH PAYS FOR THE OTHERS?', 'red', 110, 800, -2, frac=0.75)],
 ]),
 # 2 Ch1 start, 2 sentences: incorporation, 14 March 2002; Musk name card
 dict(bg=P, cam=SLOW, chapter=(1, CH_TITLES[1]), steps=[
   [CV('doc', 0), card('DELAWARE, INCORPORATED', '14 MARCH 2002', 80, 640, frac=0.15), src('Source: SpaceX 424B4 (11 Jun 2026), Corporate Information')],
   [CV('doc', 0, 0.02), kin('SPACE EXPLORATION TECHNOLOGIES'), name('ELON MUSK', 'FOUNDER'), stamp('INCORPORATED 14 MARCH 2002', 'red', 640, 700, -3, frac=0.5)],
 ]),
 # 3 SEC notice, August 2002, amount not shown
 dict(bg='piggy_bank_table', cam=SLOW, steps=[
   [kin('PRIVATE MONEY FIRST')],
   [card('SEC NOTICE: PRIVATE SHARE SALE', 'AUGUST 2002', 110, 300), note('A PAPER FILING: NO AMOUNT ONLINE'), src('Source: SEC EDGAR, SpaceX filing index (Regulation D notices)')],
 ]),
 # 4 atoll again: Falcon 1, attempt 1; fuel leak
 dict(bg='atoll_rocket_dusk_v4', cam=(1.09, 1.17, 0.2, 0), steps=[
   [tag('FALCON 1', 'ATTEMPT 1', 110, 330, red=True), stamp('X', 'red', 1000, 330, -4, big=True), kin('FAA: THOUGHT TO BE A FUEL LEAK', frac=0.55), src('Source: FAA, 2Q 2006 launch report')],
 ]),
 # 5 NASA agreement 18 Aug 2006, $278 million
 dict(bg='nasa_table', cam=SLOW, steps=[
   [card('NASA + SPACEX', '18 AUG 2006', 110, 300), tag('NASA AGREEMENT', '$278 MILLION', 900, 620, frac=0.6), src('Source: NASA SP-2014-617, chapters 3 and 5')],
   [kin('A WAY TO CARRY CARGO TO ORBIT')],
 ]),
 # 6 stepping stones; the quote; steps FINANCE, DESIGN REVIEWS, DEMO FLIGHTS
 dict(bg='stepping_stones', cam=SLOW, steps=[
   [quote('TO BE PAID IN INCREMENTS UPON SUCCESSFUL MILESTONE COMPLETION', 'NASA, SP-2014-617, chapter 5'), src('Source: NASA SP-2014-617, chapter 5'), stamp('PAID AS EACH STEP IS DONE', 'red', 110, 130, -2, frac=0.6)],
   [card('EARLY STEPS', 'FINANCE', 70, 780), stamp('SPACEX RAISES ITS OWN PART', 'ink', 110, 130, -2, frac=0.5)],
   [card('OTHERS', 'DESIGN REVIEWS, TESTS', 470, 780, frac=0.1), card('ON THE WAY TO', 'DEMO FLIGHTS', 1260, 780, frac=0.6)],
 ]),
 # 7 coin stacks: NASA 278 + 118 = 396; SpaceX 454 = 53%
 dict(bg=CH('cots', 0), cam=NOCAM, steps=[
   [src('Source: NASA SP-2014-617, chapters 5 and 6; our sum'), stamp('NASA ADDED MORE', 'ink', 130, 235, 2, frac=0.5)],
   [CV('cots', 1, 0.5)],
   [stamp('SILICON VALLEY', 'ink', 1440, 560, -2, frac=0.1), stamp('LATER ROUNDS', 'red', 1440, 700, 2, frac=0.45)],
 ]),
 # 8 Shotwell: financial struggles, name card, her answer, quote
 dict(bg='open_book_desk', cam=SLOW, steps=[
   [kin('FINANCIAL STRUGGLES'), src('Source: NASA SP-2014-617, chapter 5')],
   [CV('doc', 2, 0.02), name('GWYNNE SHOTWELL', 'PRESIDENT OF SPACEX')],
   [stamp('FINDING INVESTORS', 'ink', 700, 780, -2, frac=0.1), stamp('PERSUADING CUSTOMERS', 'red', 700, 890, 2, frac=0.55)],
   [*DROP(), quote('I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it', 'Gwynne Shotwell, NASA interview, 15 Jan 2013'), stamp('IN HER OWN WORDS', 'ink', 700, 800, -2, frac=0.5)],
 ]),
 # 9 Falcon 1 attempt 2, March 2007, about 300 km, roll problem
 dict(bg='rocket_high_sky_v2', cam=SLOW, steps=[
   [tag('FALCON 1, MARCH 2007', 'ATTEMPT 2', 110, 330, red=True), src('Source: FAA, 2Q 2007 launch report')],
   [tag('CLIMBED TO', 'ABOUT 300 KM', 1100, 760)],
   [kin('SECOND STAGE: A ROLL PROBLEM'), stamp('NO ORBIT', 'red', 1250, 420, -4, frac=0.5)],
 ]),
 # 10 attempt 3, August 2008, stages collide
 dict(bg='stages_separate_v2', cam=SLOW, steps=[
   [tag('FALCON 1', 'ATTEMPT 3', 110, 330, red=True), kin('AUGUST 2008'), src('Source: FAA, 2008 Year in Review')],
   [stamp('FIRST STAGE STRUCK THE SECOND', 'ink', 110, 800, -2), stamp('NO ORBIT', 'red', 1250, 300, 3, frac=0.5), face('sad', 0.5)],
 ]),
 # 11 timeline: three crosses, one tick; FAA words (chapter 1 last line: late step)
 dict(bg=CH('attempts', 0), cam=NOCAM, steps=[
   [CV('attempts', 1, 0.55), src('Source: NASA SP-2014-617; FAA, 2008 Year in Review')],
   [CV('p01_faa', 0, frac=0.3), stamp('FALCON 1 REACHED ORBIT', 'ink', 130, 850, -2, frac=0.35), stamp('AT THE FOURTH TRY', 'red', 1050, 880, -2, frac=0.8), *DROP(0.7), CV('attempts', 1, 0.7), src('Source: FAA, 2008 Year in Review')],
 ]),
 # 12 Ch2 start, 2 sentences: payslip, then NASA offers work
 dict(bg=P, cam=NOCAM, chapter=(2, CH_TITLES[2]), steps=[
   [CV('payslip', 0, 0.2), card('REACHING ORBIT ONCE', "DOESN'T PAY WAGES", 110, 300, frac=0.45), src('Source: NASA SP-2014-617, chapter 6')],
   [card('ONLY MONTHS LATER', 'NASA OFFERS WORK', 110, 300), stamp('REGULAR WORK PAYS', 'red', 1000, 650, 3, frac=0.5)],
 ]),
 # 13 contract card, 23 Dec 2008, $1.6 billion, 12 flights
 dict(bg='dragon_a', cam=SLOW, steps=[
   [card('CARGO TO THE SPACE STATION, 23 DEC 2008', '$1.6 BILLION', 110, 300), tag('DRAGON CAPSULE', '12 FLIGHTS', 110, 650, red=True, frac=0.55), kin('A NASA CONTRACT', frac=0.2), stamp('CARGO FLIGHTS ON DRAGON', 'red', 900, 880, -2, frac=0.75), src('Source: NASA SP-2014-617, chapter 6')],
 ]),
 # 14 split: milestones vs deliveries
 dict(bg='nasa_table', cam=(1.09, 1.17, 0.4, 0), steps=[
   [split2('2006: PAID PER MILESTONE', '2008: PAID PER DELIVERY'), stamp('THROUGH 2012', 'ink', 1300, 870, -2, frac=0.3),
    tag('NASA PAID UNDER THE 2006 AGREEMENT', '$396M; 18 MILESTONES ADDED', 110, 700, frac=0.6), src('Source: NASA SP-2014-617, chapters 5 and 6')],
 ]),
 # 15 Falcon 9 and Dragon: 4 sentences
 dict(bg='falcon9_pad_day_v2', cam=SLOW, steps=[
   [card('ROCKET', 'FALCON 9', 110, 300), card('CAPSULE', 'DRAGON', 110, 560, frac=0.3), kin('DEVELOPED PARTLY WITH NASA MONEY'), src('Source: NASA SP-2014-617; SpaceX 424B4 (11 Jun 2026)'), stamp('BOTH CAME GOOD', 'red', 1050, 700, -3, frac=0.65)],
   [tag('FIRST FLIGHT', '4 JUNE 2010', 1150, 200)],
   [BG('dragon_b'), stamp('BERTHED AT THE STATION: 25 MAY 2012', 'red', 110, 720, -2), note("SpaceX: first commercial spacecraft to deliver cargo to and from the station", frac=0.5)],
   [BG('dragon_c'), stamp('', 'ink', 3000, 3000), stamp('FIRST CREW FLIGHT 2020', 'ink', 110, 720, -2)],
 ]),
 # 16 landing, December 2015
 dict(bg='booster_landing', cam=SLOW, steps=[
   [kin('A DIFFERENT KIND OF SUCCESS')],
   [tag('LANDED UPRIGHT', 'DECEMBER 2015', 110, 700), quote('what many deemed impossible', "SpaceX's own words, 424B4 Prospectus Summary", 0.62)],
 ]),
 # 17 reuse (chapter 2 last line: late step)
 dict(bg='booster_landing', cam=(1.09, 1.17, 0.3, 0), steps=[
   [kin('A ROCKET THAT LANDS CAN FLY AGAIN')],
   [kin("SPACEX'S OWN ACCOUNT: REUSED ROUTINELY", 0.5), tag('REUSED ROUTINELY', 'BY 2017', 110, 700), src("Source: SpaceX 424B4 (11 Jun 2026), Business (SpaceX's own account)")],
   [CV('reuse', 1, frac=0.1), kin('LAUNCHES TO 31 MARCH 2026', 0.1), stamp('ONE BOOSTER, REFLOWN 34 TIMES', 'red', 1000, 520, -2, frac=0.6)],
 ]),
]

# ---- part 02_ch3_ch4.py: body indexes 18-32 (script paragraphs 22-36)
# Part 2: Chapter 3 (THE DISH PAYS) and Chapter 4 (A THIRD BUSINESS, AND A SHARE SALE); script paragraphs 22-36 = body indexes 18-32.
# p22 (idx 18) "A rocket that can fly that often still needs something to carry." (chapter 3 opens)
# p23 (idx 19) "Service for customers was switched on in 2020."
# p24 (idx 20) "Starlink went on to win millions of subscribers, and unlike a launch..."
# p25 (idx 21) "Starlink grew into a big business fast."
# p26 (idx 22) "Its profit grew even faster than its sales..."
# p27 (idx 23) "Launches kept coming too, and by SpaceX's own count..."
# p28 (idx 24) "Yet for all those launches, the rocket business's sales grew slowly."
# p29 (idx 25) "It's easy to think of SpaceX as a rocket company."
# p30 (idx 26) "Then, in June 2026, SpaceX published its prospectus..." (chapter 4 opens)
# p31 (idx 27) "On 2 February 2026, SpaceX had bought xAI..."
# p32 (idx 28) "Because the companies were under common control..."
# p33 (idx 29) "Counted that way, by our arithmetic, the group's sales grew..."
# p34 (idx 30) "What made the difference was the AI business."
# p35 (idx 31) "Days after publishing that prospectus, SpaceX sold shares to the public..."
# p36 (idx 32) "As for the money, the prospectus said it would fund the company's growth."
_RANGE_02 = (18, 32)
_p02_424 = SRC_424
_PART_02 = [
 # 18 / p22: chapter 3; flat satellites spill from a fairing
 dict(bg='satellites_deploy', cam=SLOW, chapter=(3, CH_TITLES[3]), steps=[
   [kin('WHAT DOES IT CARRY?', 0.15), src(_p02_424, 0.15)],
   [tag('FIRST STARLINK LAUNCH', '2019', 1250, 230, frac=0.1), stamp('BEAMS INTERNET DOWN', 'red', x=1150, y=640, r=-3, frac=0.6)]]),
 # 19 / p23: sky filling with satellites
 dict(bg='sky_satellites', cam=SLOW, steps=[
   [tag('CUSTOMER SERVICE ON', '2020', 110, 700), src('Source: SpaceX 424B4 (11 Jun 2026), Business')],
   [quote('"the largest LEO constellation in existence"', "SpaceX's own words, 424B4, Prospectus Summary", 0.1), stamp('WITHIN 3 YEARS OF FIRST LAUNCH', 'ink', x=620, y=800, r=-3, frac=0.62)]]),
 # 20 / p24: dish on a farmhouse roof; subscribers; four customer kinds
 dict(bg='dish_rooftops_v2', cam=SLOW, steps=[
   [tag('SUBSCRIBERS, 31 MAR 2026', 'ABOUT 10.3 MILLION', 110, 90, frac=0.05), note('ABOUT 9,600 SATELLITES, 164 COUNTRIES AND MARKETS', big=True, frac=0.3),
    stamp('A SUBSCRIPTION PAYS EVERY MONTH', 'red', x=110, y=790, r=-2, frac=0.6), src('Source: SpaceX 424B4 (11 Jun 2026), Business, Connectivity')],
   [note(' ', big=False), tag('STARLINK SELLS TO', 'HOMES', 110, 330), tag('E.G. UNITED AIRLINES, CARNIVAL, MAERSK', 'AIRLINES, SHIPS', 650, 330, frac=0.25),
    tag('ALSO', 'GOVERNMENTS', 110, 560, frac=0.5), tag('THROUGH CARRIERS SUCH AS T-MOBILE', 'PHONES', 800, 560, frac=0.75)]]),
 # 21 / p25: the growth chart begins
 dict(bg=CH('starlink_sales', 0), cam=NOCAM, steps=[
   [stamp('GROWING FAST', 'ink', x=110, y=300, r=-3), src('Source: SpaceX 424B4 (11 Jun 2026); our sum')],
   [CV('starlink_sales', 1, 0.45), CV('starlink_sales', 2, 0.82)]]),
 # 22 / p26: profit bars, then the rocket business's sales beside them
 dict(bg=CH('starlink_profit', 0), cam=NOCAM, steps=[
   [stamp('FASTER THAN SALES', 'ink', x=1180, y=250, r=-3, frac=0.05), stamp('STARLINK SALES 2.9x,<br>OUR ARITHMETIC', 'red', x=1070, y=352, r=-3, frac=0.1), card('STARLINK, 2025', 'MADE $4.4 BILLION', 420, 700, frac=0.55), src(_p02_424)],
   [CV('starlink_profit', 1, 0.1), stamp('MORE THAN ALL ROCKET SALES', 'red', x=1000, y=860, r=-2, frac=0.5)]]),
 # 23 / p27: world map, launch arcs
 dict(bg='world_map_arcs', cam=SLOW, steps=[
   [tag("SPACEX'S OWN COUNT, 2025", '170 MISSIONS', 110, 330, frac=0.12), kin('MEASURED BY WEIGHT', 0.45),
    stamp("OVER 80% OF THE WORLD'S MASS TO ORBIT", 'red', x=600, y=800, r=-3, frac=0.7), src('Source: SpaceX 424B4 (11 Jun 2026), Business')]]),
 # 24 / p28: rocket sales grew slowly; Starship research
 dict(bg=CH('rocket_sales', 0), cam=NOCAM, steps=[
   [stamp('GROWING SLOWLY', 'ink', x=330, y=225, r=-3, frac=0.1), src(_p02_424)],
   [card('STARSHIP RESEARCH, 2025', '$3 BILLION', 1180, 215)],
   [CV('rocket_sales', 1), card('STARSHIP RESEARCH, 2025', '$3 BILLION', 1180, 215, frac=0.12), stamp('NO REVENUE MISSION YET', 'red', x=1130, y=450, r=-2, frac=0.6)]]),
 # 25 / p29: Starlink against the rockets in 2025
 dict(bg=CH('two2025', 0), cam=NOCAM, steps=[
   [stamp('A ROCKET COMPANY?', 'ink', x=900, y=400, r=-3, frac=0.1), src(_p02_424)],
   [card('OUR READING', 'SATELLITE INTERNET', 900, 180, frac=0.1)],
   [CV('two2025', 1), card('OUR READING', 'SATELLITE INTERNET', 900, 180, frac=0.12), stamp('IN 2025, THE ROCKETS LOST MONEY', 'red', x=900, y=520, r=-2, frac=0.45)]]),
 # 26 / p30: chapter 4; the prospectus lands; a third block
 dict(bg=P, cam=NOCAM, chapter=(4, CH_TITLES[4]), steps=[
   [CV('doc', 3, 0.12), card('PUBLISHED, JUNE 2026', 'PROSPECTUS', 1330, 90, frac=0.15), src(SRC_424, 0.15), stamp('FILED BEFORE SELLING SHARES', 'ink', x=900, y=470, r=-3, frac=0.5),
    *DROP(0.66), blocks(['ROCKETS', 'STARLINK'], 0.72)],
   [*DROP(0.02), blocks(['ROCKETS', 'STARLINK', 'AI']), stamp('A THIRD BUSINESS', 'red', x=1260, y=860, r=-3, frac=0.5)]]),
 # 27 / p31: the merger
 dict(bg=CH('p31_note1', 0), cam=NOCAM, steps=[
   [tag('MERGER', '2 FEB 2026', 110, 80, frac=0.05), split2('SPACEX', 'XAI', 0.3), stamp('ALSO OWNED THE SOCIAL NETWORK X', 'red', x=420, y=720, r=-3, frac=0.68),
    src('Source: SpaceX 424B4 (11 Jun 2026), Note 1')]]),
 # 28 / p32: the past years are redrawn
 dict(bg=P, cam=NOCAM, steps=[
   [quote('"retrospectively recast for all periods presented"', 'SpaceX 424B4, Basis of Presentation', 0.2), src('Source: SpaceX 424B4 (11 Jun 2026), Basis of Presentation')],
   [card('THEN', 'SPACEX ALONE', 110, 660, frac=0.05), card('NOW', 'WITH XAI AND X', 1000, 660, frac=0.45)],
   [stamp('EVERY FIGURE FOR SPACEX AS A WHOLE INCLUDES XAI AND X', 'red', x=110, y=900, r=-2, frac=0.15, big=False)]]),
 # 29 / p33: the group line joins the chart
 dict(bg=CH('group_sales', 0), cam=NOCAM, steps=[
   [tag('IN TWO YEARS, OUR ARITHMETIC', '1.8x', 1130, 250, frac=0.1), tag('ABOUT, OUR ARITHMETIC', '34% A YEAR', 1130, 520, red=True, frac=0.55), src('Source: SpaceX 424B4 (11 Jun 2026); our sums')],
   [CV('group_sales', 1, 0.05), stamp('THE GROUP LOST MONEY', 'red', x=1250, y=420, r=-3, frac=0.5)]]),
 # 30 / p34: the AI business
 dict(bg=CH('ai_vs_starlink', 0), cam=NOCAM, steps=[
   [stamp('THE AI BUSINESS', 'red', x=1250, y=470, r=-3, frac=0.1), src(_p02_424)],
   [card('SALES CAME FROM', 'ADS ON X', 110, 430, frac=0.05), card('AND FROM', 'SUBSCRIPTIONS', 110, 650, frac=0.35), card('AND FROM', 'DATA DEALS, GROK', 800, 540, frac=0.65)],
   [CV('ai_vs_starlink', 1, 0.1), CV('ai_vs_starlink', 2, 0.55), stamp("MORE THAN STARLINK'S WHOLE PROFIT", 'red', x=700, y=800, r=-2, frac=0.62)]]),
 # 31 / p35: the share sale
 dict(bg='exchange_hall', cam=SLOW, steps=[
   [tag('SOLD DAYS AFTER THE PROSPECTUS', '$135 A SHARE', 1000, 620, frac=0.2), CV('ipo', 0, 0.7), src('Source: SpaceX 424B4 (11 Jun 2026) cover; 8-K of 15 Jun 2026; Q3 2026 release; our sums')],
   [CV('ipo', 1, 0.05)],
   [card('CLOSED', '15 JUNE 2026', 1180, 400, frac=0.05), CV('ipo', 2, 0.55)]]),
 # 32 / p36: what the money is for
 dict(bg='prospectus_page', cam=SLOW, steps=[
   [kin('WHAT THE MONEY IS FOR', 0.1), tag('NO AMOUNT GIVEN', 'FOR EACH USE', 1150, 200, frac=0.55), src('Source: SpaceX 424B4 (11 Jun 2026), Use of Proceeds')],
   [card('FIRST IN ITS LIST', 'AI COMPUTING', 60, 330), card('THEN', 'LAUNCH', 60, 550, frac=0.35), card('THEN', 'SATELLITES', 60, 770, frac=0.65),
    stamp('AND GENERAL PURPOSES', 'ink', x=900, y=830, r=-3, frac=0.5)]]),
]

# ---- part 03_ch5_ch6.py: body indexes 33-45 (script paragraphs 37-49)
# Part 3: Chapter 5 (body 33-40 = script paragraphs 37-44) and Chapter 6 (body 41-45 = script paragraphs 45-49). Art-director builder, 19 Dec 2026.
# Overlay order in the engine: tags under cards (covers hide tags), stamps/kin/src/note on top of covers; so tags only where no cover follows.
_RANGE_03 = (33, 45)
_p03_Q3 = 'Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Note 3'
_PART_03 = [
 # 33 = p37 "So SpaceX went into the summer with that cash in hand, and eleven days after..." (2 sentences)
 dict(bg='vault_door', cam=SLOW, chapter=(5, CH_TITLES[5]), steps=[
   [src('Source: SpaceX 8-Ks of 23 and 26 Jun 2026; 10-Q Q3 2026'),
    card('THE SHARE SALE CLOSED', '15 JUN 2026', x=70, y=170, frac=0.15),
    stamp('11 DAYS AFTER THE CLOSE', 'red', x=1180, y=250, r=-3, frac=0.55),
    card('SOLD', '$25B OF BONDS', x=70, y=400, frac=0.8)],
   [card('BRIDGE LOAN ($20B)', 'REPAID IN FULL', x=70, y=740, frac=0.25),
    note('THE REST: FEES AND GENERAL PURPOSES', big=True, frac=0.7)],
 ]),
 # 34 = p38 "Third-quarter sales were far higher than a year earlier, and the AI business grew fastest." (2 sentences)
 dict(bg=CH('q3', 0), cam=NOCAM, steps=[
   [src('Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Note 3'),
    CV('q3', 1, 0.1),
    stamp('AI GREW FASTEST', 'red', x=1360, y=240, r=-3, frac=0.6)],
   [CV('q3seg', 0, 0.02),
    CV('q3seg', 2, 0.04),
    CV('q3seg', 3, 0.3),
    CV('q3seg', 4, 0.68),
    src('Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Note 3. The two Starlink lines together include $0.77B of dish kits (not split)')],
 ]),
 # 35 = p39 "SpaceX gives three main reasons." / "New contracts renting computing power ... Cursor ..." (2 sentences)
 dict(bg=P, cam=NOCAM, steps=[
   [src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026), Business; 8-K 14 Aug 2026'),
    tag('SPACEX GIVES', 'THREE REASONS', 520, 380, frac=0.1)],
   [CV('reasons', 0),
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
 # 38 = p42 "Building was a different matter, ..." / "By our arithmetic, its spending on building ran about 10 billion ahead ..." (3 sentences)
 dict(bg='data_centre_hall', cam=SLOW, steps=[
   [src('Source: SpaceX 10-Qs for Q2 and Q3 2026; Q3 2026 release; our sums'),
    tag('THE THIRD QUARTER', 'ON ITS OWN', 300, 330, frac=0.15)],
   [CV('gap', 1, 0.04),
    stamp('OUR ARITHMETIC', 'red', x=130, y=300, r=-2, frac=0.3),
    stamp('ABOUT $10B AHEAD', 'ink', x=130, y=410, r=-2, frac=0.52)],
   [CV('gap', 2, 0.3)],
 ]),
 # 39 = p43 "During those same three months, its cash and the investments ... fell by about as much." / "Already, the pile ... was shrinking."
 dict(bg=CH('cash', 0), cam=NOCAM, steps=[
   [src('Source: SpaceX 10-Qs for Q2 and Q3 2026; our sum'),
    tag('JULY TO SEPTEMBER', 'SAME 3 MONTHS', 1050, 380, frac=0.3),
    CV('cash', 1, 0.72)],
   [stamp('THE PILE WAS SHRINKING', 'red', x=1000, y=250, r=-2, frac=0.1)],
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
   [stamp('ALMOST DOUBLED: +97%', 'red', x=130, y=400, r=-2, frac=0.47),
    CV('nine', 1, 0.45)],
   [CV('nine', 2)],
 ]),
 # 42 = p46 "SpaceX's filings also show work lined up ahead." / "That is work customers have signed up for ..." / "SpaceX calls this its backlog." / "This backlog grew from 28.4 ... to 63 ..."
 dict(bg=P, cam=NOCAM, steps=[
   [src('Source: SpaceX 10-Q Q3 2026; 424B4 (11 Jun 2026); Q2 and Q3 2026 releases; our sum'),
    card("IN SPACEX'S FILINGS", 'WORK AHEAD', x=110, y=280, frac=0.1)],
   [card('CUSTOMERS SIGNED UP', 'NOT YET DONE', x=110, y=560, frac=0.15),
    stamp('SOME ALREADY PAID FOR', 'ink', x=1000, y=480, r=-3, frac=0.5),
    card('Q2 2026 CONTRACTS', 'CLOUD $14.1B, STARSHIELD OVER $6B', x=880, y=130, frac=0.55)],
   [stamp('BACKLOG', 'red', x=1150, y=620, r=-4, big=True)],
   [stamp('', 'ink', 3000, 3000), stamp('', 'ink', 3010, 3000),   # clear the stamps of steps 1-2 (the facts panel needs that corner)
    CV('backlog', 0, 0.1),
    CV('backlog', 1, 0.45),
    CV('backlog', 2, 0.75)],
   [    CV('backlog', 3, 0.3),
    CV('backlog', 4, 0.5),
    src('Source: SpaceX Q3 2026 release (8-K, 20 Oct 2026); 10-Q Q3 2026; 424B4 (11 Jun 2026); Q2 and Q3 2026 releases; our sum')],
 ]),
 # 43 = p47 "For the rockets, the filings point to Starship ..." / "Starship made its first orbital flight ..." / "According to SpaceX, that was also Starship's first mission to bring in revenue."
 dict(bg='starship_launch_v2', cam=SLOW, steps=[
   [src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)'),
    kin('STARSHIP: 2025 RESEARCH BILL', 0.12)],
   [kin('STARSHIP, THIRD QUARTER OF 2026', 0.05), stamp('FIRST ORBITAL FLIGHT', 'red', x=110, y=300, r=-2, frac=0.12),
    tag('STARLINK V3 ON BOARD', '26 SATELLITES', 1150, 300, frac=0.6), note('STARLINK V3 (PLAN): UP TO 60 PER STARSHIP LAUNCH', frac=0.5)],
   [stamp('SPACEX SAYS: FIRST REVENUE MISSION', 'ink', x=110, y=430, r=-2),
    note('STARSHIP V3 (PLAN): 100 TONNES TO ORBIT, FULLY REUSABLE', frac=0.4)],
 ]),
 # 44 = p48 "Beyond Starship itself, SpaceX plans a new spaceport in Louisiana ... first launch targeted for 2029."
 dict(bg='spaceport_coast', cam=SLOW, steps=[
   [src('Source: SpaceX Q3 2026 release'),
    kin('STARBASE, LOUISIANA', 0.1),
    stamp('DESIGNED FOR THOUSANDS OF FLIGHTS A YEAR', 'ink', x=520, y=300, r=-2, frac=0.45),
    tag('FIRST LAUNCH TARGETED', '2029', 1250, 640, frac=0.72)],
 ]),
 # 45 = p49 (5 sentences; the third is Terafab) "For AI, much of the money goes into computing power on the ground ... 1.7 gigawatts" / "Further out, ... satellites" / "In the words of its prospectus ..." (chapter 6 last)
 dict(bg='data_centre_hall', cam=SLOW, steps=[
   [src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)'),
    kin('COMPUTING POWER ON THE GROUND', 0.1),
    card('NAMEPLATE COMPUTE, 30 SEP 2026', '1.7 GIGAWATTS', 110, 330, frac=0.55), note("SPACEX'S COUNT; UP FROM 0.6 GW A YEAR EARLIER", frac=0.6)],
   [note(' ', big=False), CV('compute', 1, 0.05),
    stamp('THE LESSOR BUYS,<br>SPACEX LEASES', 'red', x=1010, y=700, r=-3, frac=0.5),
    src('Source: SpaceX 8-K 1 Dec 2026 (filed 4 Dec 2026); Q3 2026 release')],
   [*DROP(0.02), stamp('', 'ink', 3000, 3000), stamp('', 'ink', 3010, 3000), kin('TERAFAB: A CHIP PLAN WITH TESLA AND INTEL, JUN 2026', 0.05),
    stamp('NO PROJECTS DECIDED (JUN 2026)', 'ink', x=130, y=700, r=-2, frac=0.65),
    src('Source: SpaceX 424B4 (11 Jun 2026)')],
   [stamp('', 'ink', 3000, 3000), stamp('', 'ink', 3010, 3000), BG('orbit_satellite_v2'), kin('IN ORBIT: A PLAN', 0.05),
    stamp('FURTHER OUT', 'ink', x=130, y=760, r=-2, frac=0.05)],
   [quote('"We expect to begin deploying our orbital AI compute satellites as early as 2028"', 'SpaceX prospectus (424B4)', 0.1), stamp("SPACEX'S OWN WORDS", 'ink', x=130, y=880, r=-2, frac=0.5), CV('orbit_plan', 0, 0.62), stamp('AS EARLY AS 2028', 'red', x=130, y=700, r=-2, frac=0.8)],
 ]),
]

# ---- part 04_ch7_payoff_close.py: body indexes 46-57 (script paragraphs 50-61)
# Part 4: Chapter 7 (WHAT COULD GO WRONG), the Payoff and the Close (end card)
_RANGE_04 = (46, 57)
_PART_04 = [
 # 46 = script p50 "There is good news in the same filings, too." / "Starlink's profit ..." / "And in that quarter on its own, the AI business ..."
 dict(bg=P, cam=NOCAM, chapter=(7, CH_TITLES[7]), steps=[
   [CV('good', 0, 0.15), stamp('IN THE SAME FILINGS', 'ink', 1130, 200, -3, frac=0.7), src(SRC_Q3, 0.15)],
   [CV('good', 1), src(SRC_Q3)],
   [CV('good', 2), src(SRC_Q3)],
 ]),
 # 47 = p51 "They also set out what could go wrong." / "One customer of the AI business accounted for 34.5 percent of SpaceX's revenue in that quarter." (Customer B, c152)
 dict(bg=CH('doc', 4), cam=NOCAM, steps=[
   [stamp('WHAT COULD GO WRONG', 'red', 130, 700, -3, True, frac=0.3), src('Source: SpaceX 10-Q Q3 2026, Concentration of risk')],
   [stamp('', 'ink', 3000, 3000), stamp('', 'ink', 3010, 3000),
    CV('customer_b', 0, 0.2), face('worried', 0.5), src('Source: SpaceX 10-Q Q3 2026, Concentration of risk')],
 ]),
 # 48 = p52 "At the share sale, Musk was ... chief executive ..." / "The prospectus said ... 82.3 percent of the votes." / "Elsewhere it lists ... dependence ... as a risk."
 dict(bg=P, cam=SLOW, steps=[
   [CV('doc', 1, 0.02), name('ELON MUSK, AT THE SHARE SALE (JUNE 2026)', 'CEO, CHIEF TECHNICAL OFFICER, CHAIRMAN'), src(SRC_424)],
   [CV('vote_pie', 0, 0.02), src(SRC_424)],
   [CV('lead_risk', 0), src(SRC_424)],
 ]),
 # 49 = p53 "Two softer spots ..." / "SpaceX made 35 launches ..., down from 44 ..." / "And while Starlink kept adding consumer subscribers, each one paid less ..."
 dict(bg=CH('launches', 0), cam=NOCAM, steps=[
   [stamp('TWO SOFTER SPOTS', 'red', 1000, 220, -3, frac=0.15), src(SRC_Q3)],
   [CV('launches', 1, 0.1), CV('launches', 2, 0.6), src(SRC_Q3)],
   [CV('revsub', 0), CV('revsub', 2, 0.55), src(SRC_Q3)],
 ]),
 # 50 = p54 "Then, on 20 October 2026, ... special committee to look at combining with Tesla."
 dict(bg=CH('doc', 5), cam=NOCAM, steps=[
   [kin('20 OCTOBER 2026', 0.1), tag('SPECIAL COMMITTEE', 'SPACEX + TESLA?', 120, 640, frac=0.45), stamp('A POSSIBLE COMBINATION', 'ink', 1000, 560, -3, frac=0.75), src('Source: SpaceX 10-Q, Q3 2026')],
 ]),
 # 51 = p55 "On 7 December 2026, ... 'unable to reach agreement ...'" / "Afterwards its board dissolved the committee ..."
 dict(bg=P, cam=SLOW, steps=[
   [quote('the parties were unable to reach agreement on price and other terms', 'SpaceX 8-K, 7 Dec 2026'), kin('7 DECEMBER 2026', 0.1), src('Source: SpaceX 8-K, 7 Dec 2026')],
   [stamp('COMMITTEE DISSOLVED', 'red', 130, 650, -3), card('SPACEX SAYS', 'STAND-ALONE STRATEGY CONTINUES', 130, 790, frac=0.5), face('skeptical', 0.5), src('Source: SpaceX 8-K, 7 Dec 2026')],
 ]),
 # 52 = p56 "The filings leave three questions open." / "They don't say who that one customer is, how the money ..., or which terms ..."
 dict(bg='stepping_stones', cam=SLOW, steps=[
   [kin('THREE QUESTIONS THE FILINGS LEAVE OPEN', 0.15), src('Source: SpaceX 10-Q Q3 2026; 424B4 (11 Jun 2026); 8-K 7 Dec 2026')],
   [card('QUESTION 1', 'WHO IS CUSTOMER B?', 110, 250, frac=0.1), card('QUESTION 2', 'HOW IS THE SHARE-SALE MONEY SPLIT?', 110, 465, frac=0.45), card('QUESTION 3', 'WHICH TERMS, BEYOND PRICE, STOPPED A TESLA COMBINATION?', 110, 725, frac=0.75), src('Source: SpaceX 10-Q Q3 2026; 424B4 (11 Jun 2026); 8-K 7 Dec 2026')],
 ]),
 # 53 = p57 (PAYOFF) "So who has paid for SpaceX?" / founder + private / "After that came the millions paying for Starlink." / "Since June 2026 ... shareholders ... bonds." / "With building now running ahead ..."
 dict(bg=P, cam=NOCAM, chapter=(0, 'THE PAYOFF'), steps=[
   [CV('payers', 0, 0.35), kin('SO WHO HAS PAID FOR SPACEX?', 0.7), src('Source: SEC filing index; NASA SP-2014-617; SpaceX Q3 2026 release; 10-Qs for Q2 and Q3 2026; 8-K 26 Jun 2026; our sums')],
   [stamp('PRIVATE MONEY, THEN NASA', 'ink', 900, 200, -2, frac=0.2), CV('payers', 1, 0.55)],
   [CV('payers', 2)],
   [CV('payers', 3, 0.1), stamp('BONDS: $25B, 26 JUN 2026', 'ink', 130, 235, -2, frac=0.75)],
   [CV('payers', 4, 0.1), stamp('BUILDING RAN AHEAD OF CASH FROM THE BUSINESS', 'ink', 700, 800, -2, frac=0.1), stamp('OUR READING: THE SHARE SALE PAYS THE DIFFERENCE', 'red', 640, 935, -2, frac=0.45), src('Source: SpaceX Q3 2026 release; 10-Qs for Q2 and Q3 2026; our sums')],
 ]),
 # 54 = p58 "Four things come next." / "SpaceX's next quarterly results come first, ... date." / "After those, in the first half of 2027, ... airwaves ..."
 dict(bg=CH('calendar', 0), cam=NOCAM, steps=[
   [kin('FOUR THINGS COME NEXT', 0.1), src(SRC_Q3)],
   [card('NEXT QUARTERLY RESULTS', 'DATE NOT YET ANNOUNCED', 110, 250), stamp('COMES FIRST', 'ink', 1100, 300, -3, frac=0.5), src(SRC_Q3)],
   [card('FIRST HALF OF 2027', 'AIRWAVES DEAL FOR STARLINK MOBILE', 110, 560, frac=0.3), stamp('EXPECTED TO CLOSE', 'red', 1100, 700, -3, frac=0.7), src(SRC_Q3)],
 ]),
 # 55 = p59 "On 12 June 2027, the lock-up on Musk's own shares ... comes to an end."
 dict(bg='padlocked_certificates', cam=SLOW, steps=[
   [card('12 JUNE 2027', "MUSK'S SHARES LEAVE THE LOCK-UP", 130, 250, frac=0.1), stamp('LOCK-UP ENDS', 'red', 130, 560, -3, True, frac=0.85), src(SRC_424)],
 ]),
 # 56 = p60 "Last, SpaceX assumes ... end of November that year ... EchoStar, paid for mostly in its own shares."
 dict(bg='radio_tower_field', cam=SLOW, steps=[
   [card('BY 30 NOV 2027 (SPACEX\'S ASSUMPTION)', 'ECHOSTAR AIRWAVES PURCHASE', 110, 250, frac=0.1), tag('ECHOSTAR DEBT PAID OFF', 'UP TO $8.5B', 120, 500, frac=0.45), tag('IN SPACEX SHARES', 'ABOUT $11.1B', 120, 740, frac=0.65), src('Source: SpaceX 10-Q Q3 2026, Spectrum Transaction')],
 ]),
 # 57 = p61 (CLOSE) "Every figure ... dated source ..." / "Which turn ... surprised you most ...?" / "This video is for education only ..." (3 steps: the words card, then the end card)
 dict(bg=P, cam=SLOW, steps=[
   [CV('words', 1, 0.08), src('Source: NASA SP-2014-617, chapter 5 (2014); SpaceX 424B4, Use of Proceeds (11 Jun 2026)')],
   DROP() + [endcard(NO_NEXT, 'calm'), card('YOUR TURN', 'WHICH TURN SURPRISED YOU MOST?', 130, 520, frac=0.3), src(' ')],
   [stamp('THANKS FOR WATCHING', 'ink', 130, 840, -2)],
 ]),
]

SPEC = _PART_01 + _PART_02 + _PART_03 + _PART_04
