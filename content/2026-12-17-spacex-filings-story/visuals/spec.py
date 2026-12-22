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
PUSH = (1.09, 1.22, 0, 0); PULL = (1.22, 1.09, 0, 0); PANR = (1.12, 1.24, 1.0, 0); PANL = (1.12, 1.24, -1.0, 0); RISE_C = (1.1, 1.22, 0, -1.0); TILT_C = (1.1, 1.22, 0, 1.0)   # R17 motion variety (20 Dec 2026)
CAMS = [PUSH, PANR, PULL, PANL, RISE_C, TILT_C, SLOW]
# ---- charts.py: what each chart picture is (name -> stages). Drawn to scale, labelled, >= 90 px inside the frame.
#   cots(2) starlink_sales(3) starlink_profit(2) rocket_sales(2) twotwentyfive(2) group_sales(2) ai_vs_starlink(3) ipo(3) qthree(2) qthreeseg(5) opsnine(2) gap(2) cash(2)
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
NO_NEXT = '<div style="position:absolute;inset:-44px;background:#F7F5F0;overflow:hidden"><img src="bg/boardroom_empty.jpg" style="width:100%;height:100%;object-fit:cover;opacity:.55"></div>'
# ---- chapter titles for the band (kept short enough for one line)
CH_TITLES = {1: 'PAID STEP BY STEP', 2: 'A CUSTOMER, THEN A ROCKET THAT COMES BACK', 3: 'THE DISH PAYS', 4: 'A THIRD BUSINESS, AND A SHARE SALE',
             5: 'THE THIRD QUARTER OF 2026', 6: 'WHAT SPACEX SAYS IT IS BUILDING', 7: 'GOOD NEWS, THEN WHAT COULD GO WRONG'}

# ==== BODY PICTURE PLAN: joined by scripts/spec_join.py on 2026-12-19 from visuals/parts/ (4 parts, 59 entries). Edit this file from now on;
#      the part files are in git history (git log --diff-filter=D -- visuals/parts/). ====

# ---- v2b (19 Dec 2026, art-director; Albert's v1 notes, R15, R16; script draft 3w, 16 minutes): ALL 58 body paragraphs rebuilt. Every step carries an information
# panel (visuals/panels.py) or a chart (charts.py) or a scene WITH a card/tag at once; a new full picture lands every 2.5-4 s; no document page without its real words.
# `means=` lines (R16) sit inside the panels; on the older charts the MEANS line is the top stamp M(). Words come only from script.md's own lines and notes.
def PN(name, stage, frac=None):   # an information panel as a cover (same as CV; named for what it is)
    return CV(name, stage, frac)
def M(t, frac=None):              # R16 "what it means" line for a chart picture: a red stamp in the clear band above the chart's title
    return stamp('MEANS: ' + t, 'red', 130, 32, -0.1, frac=frac)
_RANGE_01 = (0, 17)
_PART_01 = [
 # 0 / P4 (1 sentence): the three businesses, one added every ~2.5 s
 dict(bg='filings_desk', cam=CAMS[0], steps=[
   [PN('three', 0), PN('three', 1, 0.33), PN('three', 2, 0.66), src('Source: SpaceX 424B4, 11 Jun 2026; Q3 2026 release')],
 ]),
 # 1 / P5 (3): the sales split builds one bar per phrase, then the question
 dict(bg='blueprints_desk', cam=CAMS[1], steps=[
   [PN('salesthree', 0), src('Source: SpaceX Q3 2026 release; our sums'), stamp('ONE DOLLAR IN EVERY EIGHT', 'red', 130, 918, -1, frac=0.5)],
   [PN('salesthree', 1), PN('salesthree', 2, 0.55)],
   [PN('salesthree', 3, 0.1), PN('whopays', 0, 0.55), stamp('OUR ARITHMETIC', 'ink', 1300, 918, -1, frac=0.8)],
 ]),
 # 2 / P6 (1): chapter 1 opens: the filing's own words, then who and when
 dict(bg='blueprints_desk', cam=CAMS[2], chapter=(1, CH_TITLES[1]), steps=[
   [PN('founded', 0, 0.09), src('Source: SpaceX 424B4 (11 Jun 2026), Corporate Information'), PN('start', 0, 0.55), PN('start', 1, 0.78)],
 ]),
 # 3 / P7 (2): private money first, then the SEC notice with its words
 dict(bg='deal_table', cam=CAMS[3], steps=[
   [card('BEFORE ANY NASA MONEY', 'PRIVATE MONEY', 110, 300), tag('PRIVATE MONEY FIRST', 'BEFORE ANY NASA MONEY', 700, 620, frac=0.3)],
   [PN('sec', 0), PN('regd', 0, 0.55), src('Source: SEC EDGAR, SpaceX filing index (Regulation D notices)'), stamp('NO AMOUNT SHOWN ONLINE', 'red', 130, 918, -1, frac=0.7), tag('SEC', 'THE US MARKETS REGULATOR', 700, 120, frac=0.2)],
 ]),
 # 4 / P8 (2): the first rocket and its first failure
 dict(bg='atoll_rocket_dusk_v4', cam=(1.09, 1.17, 0.2, 0), steps=[
   [tag('FALCON 1', 'ATTEMPT 1', 110, 330, red=True), PN('fonea', 0, 0.3), PN('fonea', 1, 0.65), src('Source: FAA, 2Q 2006 launch report')],
   [PN('fonea', 2, 0.0), stamp('FIRST ROCKET, FIRST FAILURE', 'red', 900, 918, -1, frac=0.55), tag('FAA', 'LICENSES US LAUNCHES', 110, 120, frac=0.2)],
 ]),
 # 5 / P9 (3): the NASA agreement in three boxes, what it was for, the gap in 2006
 dict(bg='nasa_table', cam=CAMS[5], steps=[
   [card('NASA + SPACEX', '18 AUG 2006', 110, 300), PN('nasasix', 0, 0.2), PN('nasasix', 1, 0.45), PN('nasasix', 2, 0.72), src('Source: NASA SP-2014-617, chapters 3 and 5')],
   [PN('purpose', 0), PN('purpose', 1, 0.55)],
   [PN('tlsix', 0, 0.02), PN('tlsix', 1, 0.45)],
 ]),
 # 6 / P10 (1): the milestone words, then what the milestones were
 dict(bg='stepping_stones', cam=CAMS[6], steps=[
   [PN('incr', 0, 0.02), src('Source: NASA SP-2014-617, chapter 5'), PN('steps', 0, 0.4), PN('steps', 1, 0.7)],
 ]),
 # 7 / P11 (1): the coin stacks and the share, then who carried the cost
 dict(bg=CH('cots', 0), cam=NOCAM, steps=[
   [src('Source: NASA SP-2014-617, chapters 5 and 6; our sum'), CV('cots', 1, 0.3), PN('carried', 0, 0.55), PN('carried', 1, 0.8)],
 ]),
 # 8 / P12 (3): hard to raise; Shotwell and her hardest job; her words
 dict(bg='open_book_desk', cam=CAMS[0], steps=[
   [card('RAISING IT', 'WAS HARD', 110, 300), tag('NASA SP-2014-617', 'CHAPTER 5', 110, 560, frac=0.2), src('Source: NASA SP-2014-617, chapter 5')],
   [PN('who', 0, 0.02), PN('hardest', 0, 0.35), PN('hardest', 1, 0.7)],
   [PN('shotwell', 0, 0.02), PN('shotq', 0, 0.45), stamp('IN HER OWN WORDS', 'red', 130, 918, -1, frac=0.6)],
 ]),
 # 9 / P13 (2): the failures, then attempt 2
 dict(bg=CH('attempts', 0), cam=NOCAM, steps=[
   [tag('MEANWHILE', 'THE ROCKETS KEPT FAILING', 130, 780), src('Source: FAA, 2Q 2007 launch report; 2008 Year in Review')],
   [PN('trytwo', 0), PN('trytwo', 1, 0.2), PN('trytwo', 2, 0.4), PN('trythree', 0, 0.58), PN('trythree', 1, 0.8)],
 ]),
 # 10 / P14 (1): the fourth try reached orbit
 dict(bg=CH('attempts', 0), cam=NOCAM, steps=[
   [tag('FALCON 1', 'FOUR TRIES', 130, 800, red=True, frac=0.05), CV('attempts', 1, 0.4), stamp('AT THE FOURTH TRY', 'red', 130, 918, -1, frac=0.6), src('Source: NASA SP-2014-617; FAA, 2008 Year in Review')],
 ]),
 # 11 / P15 (1): orbit at last; the FAA's words and the score
 dict(bg=CH('attempts', 1), cam=NOCAM, steps=[
   [stamp('28 SEPTEMBER 2008', 'ink', 1250, 918, -1, frac=0.2), PN('pfaa', 0, 0.1), PN('priv', 0, 0.42), CV('attempts', 1, 0.72), stamp('AT THE FOURTH TRY', 'red', 130, 918, -1, frac=0.8), src('Source: NASA SP-2014-617; FAA, 2008 Year in Review')],
 ]),
 # 12 / P16 (2): chapter 2 opens: wages and work
 dict(bg='ledger_stack', cam=CAMS[1], chapter=(2, CH_TITLES[2]), steps=[
   [PN('wages', 0, 0.25), src('Source: NASA SP-2014-617, chapter 6')],
   [PN('wages', 1), PN('wages', 2, 0.5)],
 ]),
 # 13 / P17 (1): the cargo contract
 dict(bg='dragon_a', cam=CAMS[2], steps=[
   [card('NASA CONTRACT, 23 DEC 2008', '$1.6 BILLION', 110, 300), PN('cargo', 0, 0.3), PN('cargo', 1, 0.55), PN('cargo', 2, 0.78), src('Source: NASA SP-2014-617, chapter 6')],
 ]),
 # 14 / P18 (2): two ways of being paid; steady income
 dict(bg='nasa_table', cam=(1.09, 1.17, 0.4, 0), steps=[
   [split2('2006: PAID PER MILESTONE', '2008: PAID PER DELIVERY'), PN('payhow', 0, 0.3), PN('payhow', 1, 0.65), src('Source: NASA SP-2014-617, chapters 5 and 6')],
   [PN('steady', 0, 0.02), PN('steady', 1, 0.35), PN('steady', 2, 0.65)],
 ]),
 # 15 / P19 (2): two vehicles; Dragon at the station
 dict(bg='falcon9_pad_day_v2', cam=CAMS[4], steps=[
   [card('ROCKET', 'FALCON 9', 110, 300), card('CAPSULE', 'DRAGON', 110, 560, frac=0.15), PN('two_veh', 0, 0.3), PN('two_veh', 1, 0.5), PN('two_veh', 2, 0.75), src('Source: NASA SP-2014-617; SpaceX 424B4 (11 Jun 2026)')],
   [BG('dragon_b'), card('AT THE STATION', 'DRAGON', 110, 640), PN('berth', 0, 0.35), PN('berth', 1, 0.7)],
 ]),
 # 16 / P20 (1): a different kind of success; the landing
 dict(bg='booster_landing', cam=CAMS[5], steps=[
   [card('A DIFFERENT KIND OF SUCCESS', 'LANDED UPRIGHT', 110, 600), tag('DECEMBER 2015', 'THE LANDING', 110, 820, frac=0.15), PN('landing', 0, 0.3), PN('landed', 0, 0.55), PN('landed', 1, 0.78), src('Source: SpaceX 424B4 (11 Jun 2026), Prospectus Summary')],
 ]),
 # 17 / P21 (2): land it, fly it again; 34 flights
 dict(bg='booster_landing', cam=(1.09, 1.17, 0.3, 0), steps=[
   [card('A ROCKET THAT LANDS', 'CAN FLY AGAIN', 110, 600), PN('reuse_how', 0, 0.2), PN('reuse_how', 1, 0.45), PN('reuse_how', 2, 0.7), src("Source: SpaceX 424B4 (11 Jun 2026), Business (SpaceX's own account)")],
   [CV('reuse', 1, frac=0.05), stamp('ONE BOOSTER, REFLOWN 34 TIMES', 'red', 1000, 520, -2, frac=0.5)],
 ]),
]

_RANGE_02 = (18, 32)
_p02_424 = SRC_424
_PART_02 = [
 # 18 / P22 (2): chapter 3 opens
 dict(bg='dish_roof_close', cam=CAMS[0], chapter=(3, CH_TITLES[3]), steps=[
   [PN('carry', 0, 0.14), PN('carry', 1, 0.6), tag('WHAT DOES IT CARRY?', 'CHAPTER 3', 110, 560, frac=0.2), src(_p02_424, 0.1)],
   [tag('FIRST STARLINK LAUNCH', '2019', 1250, 230), PN('starlink_what', 0, 0.2), PN('starlink_what', 1, 0.45), PN('starlink_what', 2, 0.75)],
 ]),
 # 19 / P23 (1): 2020, the claim
 dict(bg='sky_satellites', cam=CAMS[1], steps=[
   [PN('tl_starlink', 0, 0.0), PN('tl_starlink', 1, 0.3), PN('constellation', 0, 0.5), PN('leadthree', 0, 0.66), PN('leadthree', 1, 0.78), PN('leadthree', 2, 0.9), src('Source: SpaceX 424B4 (11 Jun 2026), Business')],
 ]),
 # 20 / P24 (3): subscribers and why a subscription is different; who buys; Starshield
 dict(bg='dish_rooftops_v2', cam=CAMS[2], steps=[
   [tag('SUBSCRIBERS, 31 MAR 2026', 'ABOUT 10.3 MILLION', 110, 90), PN('sub_vs_launch', 0, 0.3), PN('sub_vs_launch', 1, 0.6), src('Source: SpaceX 424B4 (11 Jun 2026), Business, Connectivity')],
   [PN('customers', 0), PN('customers', 1, 0.25), PN('customers', 2, 0.5), PN('customers', 3, 0.75)],
   [PN('starshield', 0, 0.1)],
 ]),
 # 21 / P25 (1): the growth chart builds; almost tripled
 dict(bg=CH('starlink_sales', 0), cam=NOCAM, steps=[
   [tag('GROWING FAST', 'STARLINK SALES', 130, 300), CV('starlink_sales', 1, 0.25), CV('starlink_sales', 2, 0.5), PN('growth', 0, 0.68), PN('growth', 1, 0.82), PN('growth', 2, 0.93), src('Source: SpaceX 424B4 (11 Jun 2026); our sum')],
 ]),
 # 22 / P26 (3): profit step by step; against the rocket business; the part that pays
 dict(bg='ledger_stack', cam=CAMS[3], steps=[
   [tag('PROFIT GREW FASTER THAN SALES', 'SALES GREW 2.9x, OUR ARITHMETIC', 700, 700, frac=0.05), PN('opdef', 0, 0.3), PN('opdef', 1, 0.5), PN('opdef', 2, 0.72), src('Source: SpaceX 424B4, 11 Jun 2026; our arithmetic')],
   [CV('starlink_profit', 1, 0.05)],
   [PN('payrest', 0, 0.05)],
 ]),
 # 23 / P27 (1): launches by weight
 dict(bg='world_map_arcs', cam=CAMS[4], steps=[
   [tag("SPACEX'S OWN COUNT, 2025", '170 MISSIONS', 110, 330, frac=0.0), PN('launch_share', 0, 0.12), PN('launch_share', 1, 0.42), PN('launch_share', 2, 0.7), src('Source: SpaceX 424B4 (11 Jun 2026), Business')],
 ]),
 # 24 / P28 (3): slow rocket sales; the Starship research bill; no revenue yet
 dict(bg='blueprints_desk', cam=CAMS[5], steps=[
   [CV('rocket_sales', 0, 0.4), tag('GROWING SLOWLY', 'THE ROCKET BUSINESS', 330, 225, frac=0.05), src(_p02_424)],
   [PN('starship', 0), PN('starship', 1, 0.45), stamp('$3B IS ABOUT 74% OF $4.1B: OUR ARITHMETIC', 'ink', 130, 918, -1, frac=0.7)],
   [CV('rocket_sales', 1, 0.0), stamp('NO REVENUE MISSION YET', 'red', 1130, 450, -2, frac=0.5)],
 ]),
 # 25 / P29 (2): our reading; the rockets lose money
 dict(bg=CH('twotwentyfive', 0), cam=NOCAM, steps=[
   [tag('A ROCKET COMPANY?', 'OR SOMETHING ELSE?', 900, 400, frac=0.1), src(_p02_424), PN('reading', 0, 0.35), PN('reading', 1, 0.65)],
   [CV('twotwentyfive', 1, 0.02), stamp('IN 2025, THE ROCKETS LOST MONEY', 'red', 900, 520, -2, frac=0.45)],
 ]),
 # 26 / P30 (2): chapter 4 opens: the prospectus defined; the third business
 dict(bg='prospectus_page', cam=CAMS[6], chapter=(4, CH_TITLES[4]), steps=[
   [PN('prospectus', 0, 0.09), src(SRC_424, 0.1), PN('prosp_flow', 0, 0.5), PN('prosp_flow', 1, 0.68), PN('prosp_flow', 2, 0.85)],
   [PN('three', 2, 0.02)],
 ]),
 # 27 / P31 (1): the merger builds in three boxes
 dict(bg='deal_table', cam=CAMS[0], steps=[
   [tag('MERGER', '2 FEB 2026', 110, 80, frac=0.0), PN('merge', 0, 0.05), PN('merge', 1, 0.33), PN('merge', 2, 0.66), src('Source: SpaceX 424B4 (11 Jun 2026), Note 1')],
 ]),
 # 28 / P32 (2): the filing's words, then and now, from here on
 dict(bg='boardroom_empty', cam=CAMS[1], steps=[
   [PN('recast', 0, 0.02), src('Source: SpaceX 424B4 (11 Jun 2026), Basis of Presentation'), PN('thennow', 0, 0.4), PN('thennow', 1, 0.65), stamp('BOTH UNDER THE SAME OWNER: COMMON CONTROL', 'ink', 130, 918, -1, frac=0.85)],
   [PN('fromhere', 0, 0.1)],
 ]),
 # 29 / P33 (3): the group chart; three boxes for the growth; the loss; sales are not profit
 dict(bg=CH('group_sales', 0), cam=NOCAM, steps=[
   [PN('cagr', 0, 0.3), PN('cagr', 1, 0.5), PN('cagr', 2, 0.72), src('Source: SpaceX 424B4 (11 Jun 2026); our sums')],
   [CV('group_sales', 1, 0.05)],
   [PN('notsame', 0, 0.02), PN('notsame', 1, 0.5)],
 ]),
 # 30 / P34 (4): the AI business: sources, loss, the group
 dict(bg='hourglass_coins', cam=CAMS[2], steps=[
   [CV('ai_vs_starlink', 0, 0.4), tag('THE AI BUSINESS', '2025', 900, 300, frac=0.1), src(_p02_424)],
   [PN('ai_sources', 0), PN('ai_sources', 1, 0.25), PN('ai_sources', 2, 0.5), PN('ai_sources', 3, 0.75)],
   [CV('ai_vs_starlink', 1, 0.05), CV('ai_vs_starlink', 2, 0.5)],
   [PN('aisank', 0, 0.02), PN('aisank', 1, 0.5)],
 ]),
 # 31 / P35 (3): what a share sale is; the cash; far more than the business brings in
 dict(bg='exchange_hall', cam=CAMS[3], steps=[
   [tag('SOLD DAYS AFTER THE PROSPECTUS', '$135 A SHARE', 1000, 620, frac=0.0), PN('shares', 0, 0.2), PN('shares', 1, 0.45), PN('shares', 2, 0.7), src('Source: SpaceX 424B4 (11 Jun 2026) cover; 8-K of 15 Jun 2026; Q3 2026 release; our sums')],
   [CV('ipo', 0, 0.05), CV('ipo', 1, 0.35), CV('ipo', 2, 0.65)],
   [PN('cash_more', 0, 0.05), PN('timesfoursix', 0, 0.5), stamp('$85.7B IS ABOUT 4.6x 2025 GROUP SALES ($18.7B): OUR ARITHMETIC', 'ink', 130, 918, -1, frac=0.6)],
 ]),
 # 32 / P36 (2): what the money is for
 dict(bg='prospectus_page', cam=CAMS[4], steps=[
   [tag('WHAT THE MONEY IS FOR', 'THE SHARE SALE CASH', 110, 560), PN('use_of', 0, 0.15), src('Source: SpaceX 424B4 (11 Jun 2026), Use of Proceeds')],
   [PN('use_of', 1, 0.0), PN('use_of', 2, 0.33), PN('use_of', 3, 0.66)],
 ]),
]

# ---- chapters 5-6 (script draft 3w)
_p03_Q3 = 'Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Note 3; our sums'
_RANGE_03 = (33, 45)
_PART_03 = [
 # 33 / P37 (6): chapter 5 opens: bonds, the bridge loan, the pile, the question
 dict(bg='bond_certificates', cam=CAMS[5], chapter=(5, CH_TITLES[5]), steps=[
   [src('Source: SpaceX 8-Ks of 23 and 26 Jun 2026; Q2 2026 release; 10-Q Q2 2026; our arithmetic'), card('THE SHARE SALE CLOSED', '15 JUN 2026', 70, 170, frac=0.1), PN('bonds', 0, 0.5), PN('bonds', 1, 0.75)],
   [PN('bridge', 0, 0.02), PN('bridge', 1, 0.35), PN('bridge', 2, 0.68)],
   [CV('cash', 0, 0.05), PN('pile', 0, 0.5)],
   [PN('pile', 1, 0.05), PN('pile', 2, 0.55)],
   [PN('bothcash', 0, 0.1)],
   [PN('ask', 0, 0.1), PN('ask', 1, 0.55)],
 ]),
 # 34 / P38 (3): sales a year apart; the table's first row
 dict(bg='mission_control', cam=CAMS[6], steps=[
   [CV('qthree', 0, 0.4), tag('FIRST', 'THE MONEY COMING IN', 700, 300, frac=0.05), src(_p03_Q3)],
   [CV('qthree', 1, 0.05), PN('tbl', 0, 0.6)],
   [CV('qthreeseg', 3, 0.1), CV('qthreeseg', 4, 0.55)],
 ]),
 # 35 / P39 (6): three reasons, Anthropic, rented out
 dict(bg='ledger_stack', cam=CAMS[0], steps=[
   [tag('SPACEX GIVES', 'THREE REASONS', 520, 380), PN('three_reasons', 0, 0.35), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026), Business; 8-K 14 Aug 2026')],
   [PN('three_reasons', 1, 0.3)],
   [PN('three_reasons', 2, 0.3)],
   [PN('anthropic', 0, 0.05), src('Source: SpaceX 424B4 prospectus (11 Jun 2026), Business'), PN('anthropic', 1, 0.5), stamp('EITHER SIDE MAY END IT AFTER 3 MONTHS', 'ink', 130, 918, -1, frac=0.7)],
   [PN('yearly', 0, 0.05), PN('yearly', 1, 0.6)],
   [PN('rentout', 0, 0.02), PN('rentout', 1, 0.33), PN('rentout', 2, 0.66)],
 ]),
 # 36 / P40 (3): operating results: the group, the balance, what was left, only Starlink
 dict(bg=CH('opsnine', 0), cam=NOCAM, steps=[
   [PN('tbl', 1, 0.3), stamp("SPACEX'S OWN FIGURES", 'ink', 130, 918, -1, frac=0.6), src('Source: SpaceX Q3 2026 release; our sum')],
   [PN('balance', 0, 0.02), PN('balance', 1, 0.3), CV('opsnine', 1, 0.55), stamp('OUR ARITHMETIC', 'red', 1250, 918, -1, frac=0.6)],
   [PN('onlystar', 0, 0.05)],
 ]),
 # 37 / P41 (3): what building means; the table's third row
 dict(bg='blueprints_desk', cam=CAMS[1], steps=[
   [card('PROFIT LEAVES SOMETHING OUT', 'BUILDING', 110, 300), PN('build_def', 0, 0.35), src('Source: SpaceX 10-Q Q3 2026 (MD&A, cash flows); 424B4, Risk Factors; Q3 2026 release; our sum')],
   [PN('build_def', 1, 0.25), PN('build_def', 2, 0.55)],
   [PN('tbl', 2, 0.1)],
 ]),
 # 38 / P42 (5): cash in against building out; cash is not profit; cannot cover
 dict(bg='ledger_stack', cam=CAMS[2], steps=[
   [card('JULY TO SEPTEMBER 2026', 'BUILDING: $19.6B', 70, 300), CV('gap', 0, 0.3), tag('THE NUMBER', 'WE STARTED WITH', 110, 200, frac=0.7), src('Source: SpaceX 10-Qs for Q2 and Q3 2026; Q3 2026 release; our sums')],
   [PN('cashin', 0, 0.05), CV('gap', 1, 0.5)],
   [PN('aheadten', 0, 0.05), CV('gap', 2, 0.5)],
   [PN('cashnote', 0, 0.05), PN('cashnote', 1, 0.55)],
   [PN('cantcover', 0, 0.1)],
 ]),
 # 39 / P43 (3): the pile fell by about the gap; what it is made of; shrinking
 dict(bg='vault_door', cam=CAMS[3], steps=[
   [CV('cash', 0, 0.4), tag('INSTEAD', 'THE DIFFERENCE CAME OUT OF THE PILE', 700, 300, frac=0.1), src('Source: SpaceX Q2 2026 release (8-K); 10-Qs for Q2 and Q3 2026 (Note 7); our sum')],
   [CV('cash', 1, 0.1), stamp('ABOUT THE SAME SIZE AS THE GAP', 'red', 1000, 918, -1, frac=0.5), PN('bondsheld', 0, 0.7)],
   [PN('bondsheld', 1, 0.05), PN('shrink', 0, 0.5)],
 ]),
 # 40 / P44 (4): building per dollar of sales
 dict(bg='hourglass_coins', cam=CAMS[4], steps=[
   [tag('NOW', 'BUILDING AGAINST WHAT EACH SELLS', 600, 300, frac=0.1), src('Source: SpaceX Q3 2026 release; our sums')],
   [PN('tbl', 3, 0.05), dict(BG('cash_stacks'), frac=0.3), CV('perdollar', 2, 0.55), stamp('EVERY $1 OF AI SALES', 'ink', 1200, 918, -1, frac=0.8)],
   [CV('perdollar', 0, 0.03), PN('cents', 0, 0.3), PN('cents', 1, 0.65)],
   [PN('twice', 0, 0.05), CV('perdollar', 2, 0.55), stamp('THE OTHER TWO SPENT LESS THAN THEY SOLD', 'ink', 130, 918, -1, frac=0.7)],
 ]),
 # 41 / P45 (3): chapter 6 opens: not one quarter; sales and building across nine months
 dict(bg='hourglass_coins', cam=CAMS[5], chapter=(6, CH_TITLES[6]), steps=[
   [card('NOT ONE UNUSUAL QUARTER', 'JAN-SEP 2026', 70, 170, frac=0.15), src('Source: SpaceX Q3 2026 10-Q and release; our sums')],
   [CV('nine', 1, 0.03), PN('salestwo', 0, 0.4), CV('nine', 1, 0.75)],
   [PN('pulling', 0, 0.05), PN('pulling', 1, 0.35), CV('nine', 2, 0.6)],
 ]),
 # 42 / P46 (6): the backlog
 dict(bg='cash_stacks', cam=CAMS[6], steps=[
   [tag('SALES', 'ALREADY LINED UP', 110, 300, frac=0.1), PN('backlog_def', 0, 0.4), src('Source: SpaceX Q3 2026 release (8-K, 20 Oct 2026); 10-Q Q3 2026; 424B4 (11 Jun 2026); our sums')],
   [PN('backlog_def', 0, 0.05), CV('backlog', 0, 0.55)],
   [CV('backlog', 1, 0.05), PN('grew', 0, 0.35), CV('backlog', 2, 0.7)],
   [PN('quarters', 1, 0.1), CV('backlog', 3, 0.5)],
   [PN('quarters', 0, 0.1), PN('quarters', 1, 0.6)],
   [CV('backlog', 4, 0.1)],
 ]),
 # 43 / P47 (3): what each business is building; Starship
 dict(bg='starship_launch_v2', cam=CAMS[0], steps=[
   [tag('WHAT IS BEING BUILT', 'ROCKETS', 110, 300), PN('three_builds', 0, 0.3), PN('three_builds', 1, 0.55), PN('three_builds', 2, 0.8), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)')],
   [PN('flight', 0, 0.05), PN('flight', 1, 0.5)],
   [PN('flight', 2, 0.05)],
 ]),
 # 44 / P48 (3): Louisiana; Starlink's building
 dict(bg='blueprints_desk', cam=CAMS[1], steps=[
   [tag('STARBASE, LOUISIANA', '(PLAN)', 110, 300), PN('louisiana', 0, 0.15), PN('louisiana', 1, 0.4), PN('louisiana', 2, 0.65), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)')],
   [PN('vthree', 0, 0.1)],
   [PN('vthree', 1, 0.1)],
 ]),
 # 45 / P49 (11): the AI building
 dict(bg='ledger_stack', cam=CAMS[2], steps=[
   [card('WHAT IS BEING BUILT', 'AI', 110, 300), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026); 8-K 1 Dec 2026 (filed 4 Dec 2026)')],
   [PN('gw', 0, 0.05), PN('gw', 1, 0.5)],
   [CV('compute', 1, 0.05)],
   [PN('appol', 0, 0.1), PN('appol', 1, 0.6)],
   [PN('lease', 0, 0.1)],
   [PN('lease', 1, 0.05), PN('lease', 2, 0.45)],
   [PN('terafab', 0, 0.05)],
   [PN('terafab', 1, 0.05), PN('tx', 0, 0.55)],
   [CV('orbit_plan', 0, 0.05)],
   [PN('orbitq', 0, 0.05), CV('orbit_plan', 0, 0.55)],
   [PN('tbl', 2, 0.05), dict(BG('balance_scale'), frac=0.3), stamp('MEANS: MOST OF THE MONEY GOES TO AI', 'red', 700, 918, -1, frac=0.5)],
 ]),
]

# ---- chapter 7, payoff, close
_PART_04 = [
 # 46 / P50 (4): chapter 7 opens: good news
 dict(bg='open_book_desk', cam=CAMS[3], chapter=(7, CH_TITLES[7]), steps=[
   [CV('good', 0, 0.3), stamp('IN THE SAME FILINGS', 'ink', 130, 918, -1, frac=0.7), src(SRC_Q3, 0.15)],
   [CV('good', 1, 0.05), src(SRC_Q3)],
   [CV('good', 2, 0.05), PN('aifirst', 0, 0.3), src(SRC_Q3)],
   [PN('paysfour', 0, 0.05), PN('paysfour', 1, 0.5)],
 ]),
 # 47 / P51 (3): what could go wrong: one customer
 dict(bg=CH('doc', 4), cam=NOCAM, steps=[
   [stamp('WHAT COULD GO WRONG', 'red', 130, 918, -1, frac=0.3), src('Source: SpaceX 10-Q Q3 2026, Concentration of risk')],
   [CV('customer_b', 0, 0.1), PN('custb', 0, 0.55)],
   [PN('onethird', 0, 0.05)],
 ]),
 # 48 / P52 (2): Musk's votes
 dict(bg='bell_podium', cam=CAMS[4], steps=[
   [CV('vote_pie', 0, 0.05), card('ELON MUSK, AT THE SHARE SALE (JUNE 2026)', 'CEO, CHAIRMAN', 130, 740, frac=0.2), PN('alone', 0, 0.6), src(SRC_424 + '; our arithmetic')],
   [CV('lead_risk', 0, 0.05), CV('doc', 1, 0.5)],
 ]),
 # 49 / P53 (3): two softer spots
 dict(bg='mission_control', cam=CAMS[5], steps=[
   [tag('TWO SOFTER SPOTS', 'IN THE LATEST RESULTS', 700, 300, frac=0.15), src(SRC_Q3)],
   [CV('launches', 0), PN('lthirtyfive', 1, 0.42)],      # r13 findings 1-2: both bars and their quarters from the chart's first frame (the chart is the same in every stage, so no empty step); each picture holds 2.5 s or more
   [CV('revsub', 0), stamp('MEANS: EACH SUBSCRIBER PAID LESS ON AVERAGE', 'red', 560, 270, -1, frac=0.25)],      # all three bars with their quarters from the first frame
 ]),
 # 50 / P54 (2): the Tesla committee
 dict(bg='deal_table', cam=CAMS[6], steps=[
   [tag('20 OCTOBER 2026', 'SPECIAL COMMITTEE', 120, 300, frac=0.0), PN('committee', 0, 0.3), PN('committee', 1, 0.65), src('Source: SpaceX 10-Q, Q3 2026')],
   [PN('committee', 2, 0.05), tag('TESLA', 'ELECTRIC CARS; MUSK IS ALSO ITS CHIEF EXECUTIVE', 120, 760, frac=0.3)],
 ]),
 # 51 / P55 (2): dissolved
 dict(bg='boardroom_empty', cam=CAMS[0], steps=[
   [PN('dissq', 0, 0.02), PN('dissolved', 0, 0.4), PN('dissolved', 1, 0.72), src('Source: SpaceX 8-K, 7 Dec 2026')],
   [PN('dissolved', 2, 0.1)],
 ]),
 # 52 / P56 (3): three questions
 dict(bg='stepping_stones', cam=CAMS[1], steps=[
   [tag('THREE QUESTIONS', 'THE FILINGS LEAVE OPEN', 110, 300), src('Source: SpaceX 10-Q Q3 2026; 424B4 (11 Jun 2026); 8-K 7 Dec 2026')],
   [PN('three_q', 0, 0.05), PN('three_q', 1, 0.55)],
   [PN('three_q', 2, 0.05), stamp('THE FILINGS DO NOT SAY', 'red', 130, 918, -1, frac=0.5)],
 ]),
 # 53 / P57 (6): the payoff staircase
 dict(bg='milestone_path', cam=CAMS[2], chapter=(0, 'THE PAYOFF'), steps=[
   [kin('SO WHO HAS PAID FOR SPACEX?', 0.7), PN('founders', 0, 0.35), src('Source: SEC filing index; NASA SP-2014-617; SpaceX Q3 2026 release; 10-Qs for Q2 and Q3 2026; 8-K 26 Jun 2026; our sums')],
   [PN('founders', 0, 0.2), PN('founders', 1, 0.55), CV('payers', 1, 0.85)],
   [PN('starl', 0, 0.05), CV('payers', 2, 0.6)],
   [CV('payers', 3, 0.05), PN('buyers', 0, 0.4), PN('buyers', 1, 0.7)],
   [PN('appol', 0, 0.1), PN('appol', 1, 0.55)],
   [CV('payers', 4, 0.05), PN('gapten', 0, 0.4), PN('gapten', 1, 0.7), src('Source: SpaceX Q3 2026 release; 10-Qs for Q2 and Q3 2026; our sums')],
 ]),
 # 54 / P58 (2): three things to watch
 dict(bg='calendar_desk', cam=CAMS[3], steps=[
   [CV('calendar', 0, 0.4), tag('THREE THINGS', 'TO WATCH', 110, 250, frac=0.1), src(SRC_Q3)],
   [PN('watchthree', 0, 0.1), stamp('MEANS: WATCH THE PILE', 'red', 130, 918, -1, frac=0.5)],
 ]),
 # 55 / P59 (2): the lock-up ends
 dict(bg='padlocked_certificates', cam=CAMS[4], steps=[
   [card('12 JUNE 2027', "MUSK'S SHARES LEAVE THE LOCK-UP", 130, 250, frac=0.0), PN('lockup', 0, 0.4), stamp('LOCK-UP ENDS', 'red', 130, 918, -1, frac=0.85), src(SRC_424)],
   [PN('lockup', 1, 0.1)],
 ]),
 # 56 / P60 (3): the airwaves purchases
 dict(bg='radio_tower_field', cam=CAMS[5], steps=[
   [card('AIRWAVES', 'RADIO FREQUENCIES TO REACH PHONES', 110, 250, frac=0.0), PN('airtwo', 0, 0.45), src('Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Spectrum Transaction')],
   [PN('airtwo', 1, 0.1)],
   [PN('whonext', 0, 0.05), card('WHO PAYS NEXT?', 'EACH ONE WILL SHOW', 130, 520, frac=0.5)],
 ]),
 # 57 / P61 (3): the closing words, then the end card
 dict(bg='open_book_desk', cam=CAMS[6], steps=[
   [CV('words', 0, 0.03), CV('words', 1, 0.5), src('Source: NASA SP-2014-617, chapter 5 (2014); SpaceX 424B4, Use of Proceeds (11 Jun 2026)')],
   [PN('edu', 0, 0.03)],
   DROP() + [endcard(NO_NEXT, 'calm'), card('YOUR TURN', "WHO PAYS FOR SPACEX'S NEXT STEP?", 130, 520, frac=0.3), stamp('THANKS FOR WATCHING', 'ink', 130, 840, -2, frac=0.6), src(' ')],
 ]),
]

SPEC = _PART_01 + _PART_02 + _PART_03 + _PART_04

# ---- R17 pace (Albert, 20 Dec 2026 04:46: no still over 5 s; a change must move 25% of the frame): when a gap between two full-picture changes
# would run past GAP_S, a full cover of the same panel or chart on its second scene (stage + stage count; regen.py draws it) is swapped in, then the first again.
import json as _json, math as _math, pathlib as _pl, re as _re
GAP_S = 3.6
# weak_pairs.json (made by weak_pairs.py from the drawn pictures): consecutive covers whose frames differ in under 25% of the pixels. They are real pictures
# but not a pace change, so the gap is measured between STRONG changes only, and a gap over GAP_S gets a cutaway of one of the paragraph's own scenes
# (BG: the drawn scene full frame, a different picture from any chart), alternating the scene behind the paragraph and its second scene.
try: _WEAK = set(_json.load(open(_pl.Path(__file__).resolve().parent / 'weak_pairs.json')))
except Exception: _WEAK = set()
_FRAMED = {'sea_debris_dark_v2', 'dish_rooftops_v2', 'data_centre_hall', 'stepping_stones', 'open_book_desk', 'catch_tower', 'spacex_pad_dawn', 'incorporation_desk', 'calendar_desk', 'exchange_hall', 'vault_door', 'sky_satellites'}   # (the last two: flat sky or wall, frame_fill fails them bare)
_X = None; _Y = None   # drawn with a frame line: border_check fails them as a fixed-crop cover
_IMC = {}
def _strong(nm, a, b):
    """True when cover cv_<nm>_<b> differs from cv_<nm>_<a> in 25% or more of the pixels (pace_check's rule): a chart on a solid paper panel hides its scene, so swapping its scene is no pace change."""
    try:
        import numpy as _np
        from PIL import Image as _Im
        def g(n):
            if (nm, n) not in _IMC: _IMC[(nm, n)] = _np.asarray(_Im.open(_pl.Path(__file__).resolve().parent / 'backgrounds' / f'cv_{nm}_{n}.jpg').convert('RGB').resize((160, 90))).astype(int)
            return _IMC[(nm, n)]
        return float((_np.abs(g(a) - g(b)).max(axis=2) > 30).mean()) >= 0.25
    except Exception: return False
V1_CAP = 5; _V1 = [0]      # at most this many panels swap to a NEUTRAL second scene where a subject scene was shown (scene variety allows 25% generic steps and 3 uses of a scene: variety_check)
def _speed(spec):
    try:
        import sys as _sys; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent)); import charts as _ch, scenes as _sc
        rows = _json.load(open(_pl.Path(__file__).resolve().parent.parent / 'voice' / 'sentences.json'))
        plan = _json.load(open(_pl.Path(__file__).resolve().parent / 'scene_plan.json'))
    except Exception: return spec
    body = sorted({r['p'] for r in rows if r['p'] >= HOOK_PARAGRAPHS})
    rx = _re.compile(r'bg/cv_(\w+?)_(\d+)\.jpg')
    for e, p in zip(spec, body):
        sents = [r for r in rows if r['p'] == p]; steps = e.get('steps', [])
        if not sents: continue
        t0 = sents[0]['t0']; ev = [(0.0, None)]
        last = None; base = None; wk = []; shown = []
        for i, st in enumerate(steps):
            if i >= len(sents): break
            a = sents[i]['t0'] - t0; d = sents[i]['dur']
            for o in list(st):
                m = rx.search(o.get('big', '')) if isinstance(o, dict) else None
                if m:
                    c = (m.group(1), int(m.group(2)))
                    if c == last: st.remove(o); continue         # the same picture drawn again is no change (and would hide a swapped-in scene)
                    weak = last is not None and f'cv_{last[0]}_{last[1]}>cv_{c[0]}_{c[1]}' in _WEAK
                    last = c; base = c; shown.append((a + (o.get('frac') or 0.0) * d, c))
                    if not weak: ev.append((a + (o.get('frac') or 0.0) * d, c))
                    else: wk.append(a + (o.get('frac') or 0.0) * d)
        end = sents[-1]['t0'] + sents[-1]['dur'] - t0
        ev.sort(key=lambda x: x[0]); ev.append((end, None)); add = []; flip = 0
        bgscene = e['bg'] if isinstance(e.get('bg'), str) and not e['bg'].startswith('ch_') else None
        own = []; cnt = 0
        for st in steps:
            for o in st:
                m = rx.search(o.get('big', '')) if isinstance(o, dict) else None
                if m:
                    nm, ix = m.group(1), int(m.group(2)); K = _ch.CH[nm][1] if nm in _ch.CH else ix + 1
                    for v in (0, 1, 2):
                        sc0 = plan.get('img', {}).get(f'{nm}|{ix % K}|{v}')
                        if sc0 and sc0 not in own: own.append(sc0)
        for (ta, ca), (tb, cb) in zip(ev, ev[1:]):
            if tb - ta <= GAP_S: continue
            n = _math.ceil((tb - ta) / GAP_S) - 1
            pool = [x for x in [bgscene] + own if x and x not in _FRAMED]
            for j in range(1, n + 1):
                sc = pool[(cnt + j - 1) % len(pool)] if pool else None
                tt = ta + (tb - ta) * j / (n + 1)
                for w in sorted(wk):          # a weak cover right after the cutaway would hide it at once: put the cutaway just after that cover
                    if tt - 0.3 < w < tt + 1.5 and w + 0.6 < tb: tt = w + 0.6      # 0.6 s (was 0.15): the completing stage of a chart stays up long enough to be read (chart_complete.py)
                add.append((tt, sc))
            cnt += n
        for t, sc in add:
            cur = [c for (tv, c) in sorted(shown) if tv <= t + 1e-6]      # every cover on screen, weak ones too: the variant must show the stage that is up
            c0 = cur[-1] if cur else base; d = None
            if c0:     # 20 Dec 2026 (pictures review r13 finding 6, card blink): while a chart or panel is up, the gap is filled by the SAME chart or panel on its third scene (it carries its own words), when that scene is a planned subject scene (scene_plan.json, variant 2); a bare scene cutaway took every card away for 1.5-2.5 s
                nm, stg = c0; K = _ch.CH[nm][1] if nm in _ch.CH else stg + 1
                v2 = f'{nm}|{stg % K}|2'
                if plan.get('img', {}).get(v2) and _strong(nm, stg % K, stg % K + 2 * K): d = CV(nm, stg % K + 2 * K)
                elif ((sc and _sc.SCENE_TAGS.get(sc, {}).get('kind') == 'neutral') or _V1[0] < V1_CAP) and _strong(nm, stg % K, stg % K + K):
                    _V1[0] += not (sc and _sc.SCENE_TAGS.get(sc, {}).get('kind') == 'neutral'); d = CV(nm, stg % K + K)      # the cutaway scene was a neutral one anyway: the same panel on its (neutral) second scene costs nothing in scene variety and keeps its words up
            if d is None:
                if not sc: continue
                d = BG(sc)
            for i, r in enumerate(sents[:len(steps)]):
                a = r['t0'] - t0
                if a <= t < a + r['dur'] + 1e-6 or i == len(steps) - 1 or i == len(sents) - 1:
                    d['frac'] = round(min(0.97, max(0.03, (t - a) / r['dur'])), 3); steps[i] = list(steps[i]) + [d]; break
    return spec
import os as _os, json as _js
if not _os.environ.get('NOPLAN') and (_pl.Path(__file__).resolve().parent / 'scene_plan.json').exists():
    for _k, _v in _js.load(open(_pl.Path(__file__).resolve().parent / 'scene_plan.json'))['bg'].items(): SPEC[int(_k)]['bg'] = _v      # the scene behind each entry: assign_scenes.py (the story's own subjects)
if not _os.environ.get('NOSPEED'): SPEC = _speed(SPEC)
# R18 trial chapter (20 Dec 2026): script paragraphs 45-53 rebuilt with unique moving pictures and the new layouts (visuals/trial_ch6.py); NOTRIAL=1 keeps the v3 pictures
if not _os.environ.get('NOTRIAL') and (_pl.Path(__file__).resolve().parent / 'trial_ch6.py').exists():
    _tr = _pl.Path(__file__).resolve().parent / 'trial_ch6.py'
    _ns = dict(globals()); exec(compile(_tr.read_text(), str(_tr), 'exec'), _ns); SPEC[41:50] = _ns['ENTRIES']

# R18 body (20 Dec 2026): every other paragraph rebuilt the trial's way (visuals/r18_body.py; NOBODY=1 keeps the v3 pictures)
if not _os.environ.get('NOBODY') and (_pl.Path(__file__).resolve().parent / 'r18_body.py').exists():
    _bd = _pl.Path(__file__).resolve().parent / 'r18_body.py'
    _ns2 = dict(globals()); _ns2['__file__'] = str(_bd); exec(compile(_bd.read_text(), str(_bd), 'exec'), _ns2)
    for _p, _e in _ns2['ENT'].items(): SPEC[_p - HOOK_PARAGRAPHS] = _e
    _ns2['fix_trial'](SPEC)
    R18 = _ns2
