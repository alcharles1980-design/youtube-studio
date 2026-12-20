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

# ---- v2b (19 Dec 2026, art-director; Albert's v1 notes, R15, R16; script draft 3w, 16 minutes): ALL 58 body paragraphs rebuilt. Every step carries an information
# panel (visuals/panels.py) or a chart (charts.py) or a scene WITH a card/tag at once; a new full picture lands every 2.5-4 s; no document page without its real words.
# `means=` lines (R16) sit inside the panels; on the older charts the MEANS line is the top stamp M(). Words come only from script.md's own lines and notes.
def PN(name, stage, frac=None):   # an information panel as a cover (same as CV; named for what it is)
    return CV(name, stage, frac)
def M(t, frac=None):              # R16 "what it means" line for a chart picture: a red stamp in the clear band above the chart's title
    return stamp('MEANS: ' + t, 'red', 130, 32, 0, frac=frac)
_RANGE_01 = (0, 17)
_PART_01 = [
 # 0 / P4 (1 sentence): the three businesses, one added every ~2.5 s
 dict(bg=P, cam=NOCAM, steps=[
   [PN('three', 0), PN('three', 1, 0.33), PN('three', 2, 0.66), src('Source: SpaceX 424B4, 11 Jun 2026; Q3 2026 release')],
 ]),
 # 1 / P5 (3): the sales split builds one bar per phrase, then the question
 dict(bg=P, cam=NOCAM, steps=[
   [PN('sales3', 0), src('Source: SpaceX Q3 2026 release; our sums'), stamp('ONE DOLLAR IN EVERY EIGHT', 'red', 130, 930, -1, frac=0.5)],
   [PN('sales3', 1), PN('sales3', 2, 0.55)],
   [PN('sales3', 3, 0.1), PN('whopays', 0, 0.55), stamp('OUR ARITHMETIC', 'ink', 1300, 930, -1, frac=0.8)],
 ]),
 # 2 / P6 (1): chapter 1 opens: the filing's own words, then who and when
 dict(bg=P, cam=NOCAM, chapter=(1, CH_TITLES[1]), steps=[
   [PN('founded', 0, 0.0), src('Source: SpaceX 424B4 (11 Jun 2026), Corporate Information'), PN('start', 0, 0.45), PN('start', 1, 0.72)],
 ]),
 # 3 / P7 (2): private money first, then the SEC notice with its words
 dict(bg='piggy_bank_table', cam=SLOW, steps=[
   [card('BEFORE ANY NASA MONEY', 'PRIVATE MONEY', 110, 300), tag('PRIVATE MONEY FIRST', 'BEFORE ANY NASA MONEY', 700, 620, frac=0.3)],
   [PN('sec', 0), PN('regd', 0, 0.55), src('Source: SEC EDGAR, SpaceX filing index (Regulation D notices)'), stamp('NO AMOUNT SHOWN ONLINE', 'red', 130, 930, -1, frac=0.7), tag('SEC', 'THE US MARKETS REGULATOR', 700, 120, frac=0.2)],
 ]),
 # 4 / P8 (2): the first rocket and its first failure
 dict(bg='atoll_rocket_dusk_v4', cam=(1.09, 1.17, 0.2, 0), steps=[
   [tag('FALCON 1', 'ATTEMPT 1', 110, 330, red=True), PN('f1a', 0, 0.3), PN('f1a', 1, 0.65), src('Source: FAA, 2Q 2006 launch report')],
   [PN('f1a', 2, 0.0), stamp('FIRST ROCKET, FIRST FAILURE', 'red', 900, 930, -1, frac=0.55), tag('FAA', 'LICENSES US LAUNCHES', 110, 120, frac=0.2)],
 ]),
 # 5 / P9 (3): the NASA agreement in three boxes, what it was for, the gap in 2006
 dict(bg='nasa_table', cam=SLOW, steps=[
   [card('NASA + SPACEX', '18 AUG 2006', 110, 300), PN('nasa06', 0, 0.2), PN('nasa06', 1, 0.45), PN('nasa06', 2, 0.72), src('Source: NASA SP-2014-617, chapters 3 and 5')],
   [PN('purpose', 0), PN('purpose', 1, 0.55)],
   [PN('tl06', 0, 0.02), PN('tl06', 1, 0.45)],
 ]),
 # 6 / P10 (1): the milestone words, then what the milestones were
 dict(bg='stepping_stones', cam=SLOW, steps=[
   [PN('incr', 0, 0.02), src('Source: NASA SP-2014-617, chapter 5'), PN('steps', 0, 0.4), PN('steps', 1, 0.7)],
 ]),
 # 7 / P11 (1): the coin stacks and the share, then who carried the cost
 dict(bg=CH('cots', 0), cam=NOCAM, steps=[
   [src('Source: NASA SP-2014-617, chapters 5 and 6; our sum'), CV('cots', 1, 0.3), PN('carried', 0, 0.55), PN('carried', 1, 0.8)],
 ]),
 # 8 / P12 (3): hard to raise; Shotwell and her hardest job; her words
 dict(bg='open_book_desk', cam=SLOW, steps=[
   [card('RAISING IT', 'WAS HARD', 110, 300), tag('NASA SP-2014-617', 'CHAPTER 5', 110, 560, frac=0.2), src('Source: NASA SP-2014-617, chapter 5')],
   [PN('who', 0, 0.02), PN('hardest', 0, 0.45), stamp('NASA INTERVIEW, 15 JAN 2013', 'ink', 130, 930, -1, frac=0.6)],
   [PN('shotwell', 0, 0.02), PN('shotq', 0, 0.45), stamp('IN HER OWN WORDS', 'red', 130, 930, -1, frac=0.6)],
 ]),
 # 9 / P13 (2): the failures, then attempt 2
 dict(bg=CH('attempts', 0), cam=NOCAM, steps=[
   [tag('MEANWHILE', 'THE ROCKETS KEPT FAILING', 130, 780), src('Source: FAA, 2Q 2007 launch report; 2008 Year in Review')],
   [PN('try2', 0), PN('try2', 1, 0.35), PN('try2', 2, 0.7)],
 ]),
 # 10 / P14 (1): attempt 3
 dict(bg='stages_separate_v2', cam=SLOW, steps=[
   [tag('FALCON 1', 'ATTEMPT 3', 110, 330, red=True), tag('A THIRD TRY', 'AUGUST 2008', 1100, 700, frac=0.2), PN('try3', 0, 0.35), PN('try3', 1, 0.65), src('Source: FAA, 2008 Year in Review')],
 ]),
 # 11 / P15 (1): orbit at last; the FAA's words and the score
 dict(bg=CH('attempts', 0), cam=NOCAM, steps=[
   [CV('attempts', 1, 0.08), stamp('AT THE FOURTH TRY', 'red', 130, 930, -1, frac=0.3), stamp('28 SEPTEMBER 2008', 'ink', 1250, 930, -1, frac=0.45), PN('p01_faa', 0, 0.5), PN('tally', 0, 0.68), PN('tally', 1, 0.8), PN('tally', 2, 0.92), src('Source: NASA SP-2014-617; FAA, 2008 Year in Review')],
 ]),
 # 12 / P16 (2): chapter 2 opens: wages and work
 dict(bg=P, cam=NOCAM, chapter=(2, CH_TITLES[2]), steps=[
   [PN('wages', 0), src('Source: NASA SP-2014-617, chapter 6')],
   [PN('wages', 1), PN('wages', 2, 0.5)],
 ]),
 # 13 / P17 (1): the cargo contract
 dict(bg='dragon_a', cam=SLOW, steps=[
   [card('NASA CONTRACT, 23 DEC 2008', '$1.6 BILLION', 110, 300), PN('cargo', 0, 0.3), PN('cargo', 1, 0.55), PN('cargo', 2, 0.78), src('Source: NASA SP-2014-617, chapter 6')],
 ]),
 # 14 / P18 (2): two ways of being paid; steady income
 dict(bg='nasa_table', cam=(1.09, 1.17, 0.4, 0), steps=[
   [split2('2006: PAID PER MILESTONE', '2008: PAID PER DELIVERY'), PN('payhow', 0, 0.3), PN('payhow', 1, 0.65), src('Source: NASA SP-2014-617, chapters 5 and 6')],
   [PN('steady', 0, 0.02), PN('steady', 1, 0.35), PN('steady', 2, 0.65)],
 ]),
 # 15 / P19 (2): two vehicles; Dragon at the station
 dict(bg='falcon9_pad_day_v2', cam=SLOW, steps=[
   [card('ROCKET', 'FALCON 9', 110, 300), card('CAPSULE', 'DRAGON', 110, 560, frac=0.15), PN('two_veh', 0, 0.3), PN('two_veh', 1, 0.5), PN('two_veh', 2, 0.75), src('Source: NASA SP-2014-617; SpaceX 424B4 (11 Jun 2026)')],
   [BG('dragon_b'), card('AT THE STATION', 'DRAGON', 110, 640), PN('berth', 0, 0.35), PN('berth', 1, 0.7)],
 ]),
 # 16 / P20 (1): a different kind of success; the landing
 dict(bg='booster_landing', cam=SLOW, steps=[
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
 dict(bg='satellites_deploy', cam=SLOW, chapter=(3, CH_TITLES[3]), steps=[
   [tag('WHAT DOES IT CARRY?', 'CHAPTER 3', 110, 560), PN('carry', 0, 0.1), PN('carry', 1, 0.5), src(_p02_424, 0.1)],
   [tag('FIRST STARLINK LAUNCH', '2019', 1250, 230), PN('starlink_what', 0, 0.2), PN('starlink_what', 1, 0.45), PN('starlink_what', 2, 0.75)],
 ]),
 # 19 / P23 (1): 2020, the claim
 dict(bg='sky_satellites', cam=SLOW, steps=[
   [PN('tl_starlink', 0, 0.0), PN('tl_starlink', 1, 0.3), PN('constellation', 0, 0.5), PN('lead3', 0, 0.66), PN('lead3', 1, 0.78), PN('lead3', 2, 0.9), src('Source: SpaceX 424B4 (11 Jun 2026), Business')],
 ]),
 # 20 / P24 (3): subscribers and why a subscription is different; who buys; Starshield
 dict(bg='dish_rooftops_v2', cam=SLOW, steps=[
   [tag('SUBSCRIBERS, 31 MAR 2026', 'ABOUT 10.3 MILLION', 110, 90), PN('sub_vs_launch', 0, 0.3), PN('sub_vs_launch', 1, 0.6), src('Source: SpaceX 424B4 (11 Jun 2026), Business, Connectivity')],
   [PN('customers', 0), PN('customers', 1, 0.25), PN('customers', 2, 0.5), PN('customers', 3, 0.75)],
   [PN('starshield', 0, 0.1)],
 ]),
 # 21 / P25 (1): the growth chart builds; almost tripled
 dict(bg=CH('starlink_sales', 0), cam=NOCAM, steps=[
   [tag('GROWING FAST', 'STARLINK SALES', 130, 300), CV('starlink_sales', 1, 0.25), CV('starlink_sales', 2, 0.5), PN('growth', 0, 0.68), PN('growth', 1, 0.82), PN('growth', 2, 0.93), src('Source: SpaceX 424B4 (11 Jun 2026); our sum')],
 ]),
 # 22 / P26 (3): profit step by step; against the rocket business; the part that pays
 dict(bg=CH('starlink_profit', 0), cam=NOCAM, steps=[
   [tag('FASTER THAN SALES', 'STARLINK SALES 2.9x, OUR ARITHMETIC', 700, 700, frac=0.05), PN('opdef', 0, 0.3), PN('opdef', 1, 0.5), PN('opdef', 2, 0.72), src(_p02_424)],
   [CV('starlink_profit', 1, 0.05), stamp('MORE THAN ALL ROCKET SALES', 'red', 1000, 860, -2, frac=0.5)],
   [PN('payrest', 0, 0.05)],
 ]),
 # 23 / P27 (1): launches by weight
 dict(bg='world_map_arcs', cam=SLOW, steps=[
   [tag("SPACEX'S OWN COUNT, 2025", '170 MISSIONS', 110, 330, frac=0.0), PN('launch_share', 0, 0.12), PN('launch_share', 1, 0.42), PN('launch_share', 2, 0.7), src('Source: SpaceX 424B4 (11 Jun 2026), Business')],
 ]),
 # 24 / P28 (3): slow rocket sales; the Starship research bill; no revenue yet
 dict(bg=CH('rocket_sales', 0), cam=NOCAM, steps=[
   [tag('GROWING SLOWLY', 'THE ROCKET BUSINESS', 330, 225, frac=0.05), src(_p02_424)],
   [PN('starship', 0), PN('starship', 1, 0.45), stamp('$3B IS ABOUT 74% OF $4.1B ROCKET SALES: OUR ARITHMETIC', 'ink', 130, 930, -1, frac=0.7)],
   [CV('rocket_sales', 1, 0.0), stamp('NO REVENUE MISSION YET', 'red', 1130, 450, -2, frac=0.5), M('MONEY SPENT BEFORE ANY REVENUE', 0.2)],
 ]),
 # 25 / P29 (2): our reading; the rockets lose money
 dict(bg=CH('two2025', 0), cam=NOCAM, steps=[
   [tag('A ROCKET COMPANY?', 'OR SOMETHING ELSE?', 900, 400, frac=0.1), src(_p02_424), PN('reading', 0, 0.35), PN('reading', 1, 0.65)],
   [CV('two2025', 1, 0.02), stamp('IN 2025, THE ROCKETS LOST MONEY', 'red', 900, 520, -2, frac=0.45), M('THE ROCKETS WERE THE PART LOSING MONEY', 0.1)],
 ]),
 # 26 / P30 (2): chapter 4 opens: the prospectus defined; the third business
 dict(bg=P, cam=NOCAM, chapter=(4, CH_TITLES[4]), steps=[
   [PN('prospectus', 0, 0.03), src(SRC_424, 0.1), PN('prosp_flow', 0, 0.4), PN('prosp_flow', 1, 0.6), PN('prosp_flow', 2, 0.8)],
   [PN('three', 2, 0.02)],
 ]),
 # 27 / P31 (1): the merger builds in three boxes
 dict(bg=P, cam=NOCAM, steps=[
   [tag('MERGER', '2 FEB 2026', 110, 80, frac=0.0), PN('merge', 0, 0.05), PN('merge', 1, 0.33), PN('merge', 2, 0.66), src('Source: SpaceX 424B4 (11 Jun 2026), Note 1')],
 ]),
 # 28 / P32 (2): the filing's words, then and now, from here on
 dict(bg=P, cam=NOCAM, steps=[
   [PN('recast', 0, 0.02), src('Source: SpaceX 424B4 (11 Jun 2026), Basis of Presentation'), PN('thennow', 0, 0.4), PN('thennow', 1, 0.65), stamp('BOTH UNDER THE SAME OWNER: COMMON CONTROL', 'ink', 130, 930, -1, frac=0.85)],
   [PN('fromhere', 0, 0.1)],
 ]),
 # 29 / P33 (3): the group chart; three boxes for the growth; the loss; sales are not profit
 dict(bg=CH('group_sales', 0), cam=NOCAM, steps=[
   [PN('cagr', 0, 0.3), PN('cagr', 1, 0.5), PN('cagr', 2, 0.72), src('Source: SpaceX 424B4 (11 Jun 2026); our sums')],
   [CV('group_sales', 1, 0.05)],
   [PN('notsame', 0, 0.02), PN('notsame', 1, 0.5)],
 ]),
 # 30 / P34 (4): the AI business: sources, loss, the group
 dict(bg=CH('ai_vs_starlink', 0), cam=NOCAM, steps=[
   [stamp('THE AI BUSINESS', 'red', 1250, 470, -3, frac=0.1), src(_p02_424)],
   [PN('ai_sources', 0), PN('ai_sources', 1, 0.25), PN('ai_sources', 2, 0.5), PN('ai_sources', 3, 0.75)],
   [CV('ai_vs_starlink', 1, 0.05), CV('ai_vs_starlink', 2, 0.5), M("AI'S LOSS WAS MORE THAN STARLINK'S WHOLE PROFIT", 0.2)],
   [PN('aisank', 0, 0.02), PN('aisank', 1, 0.5)],
 ]),
 # 31 / P35 (3): what a share sale is; the cash; far more than the business brings in
 dict(bg='exchange_hall', cam=SLOW, steps=[
   [tag('SOLD DAYS AFTER THE PROSPECTUS', '$135 A SHARE', 1000, 620, frac=0.0), PN('shares', 0, 0.2), PN('shares', 1, 0.45), PN('shares', 2, 0.7), src('Source: SpaceX 424B4 (11 Jun 2026) cover; 8-K of 15 Jun 2026; Q3 2026 release; our sums')],
   [CV('ipo', 0, 0.05), CV('ipo', 1, 0.35), CV('ipo', 2, 0.65)],
   [PN('cash_more', 0, 0.05), PN('times46', 0, 0.5), stamp('$85.7B IS ABOUT 4.6x 2025 GROUP SALES ($18.7B): OUR ARITHMETIC', 'ink', 130, 930, -1, frac=0.6)],
 ]),
 # 32 / P36 (2): what the money is for
 dict(bg='prospectus_page', cam=SLOW, steps=[
   [tag('WHAT THE MONEY IS FOR', 'THE SHARE SALE CASH', 110, 560), PN('use_of', 0, 0.15), src('Source: SpaceX 424B4 (11 Jun 2026), Use of Proceeds')],
   [PN('use_of', 1, 0.0), PN('use_of', 2, 0.33), PN('use_of', 3, 0.66)],
 ]),
]

# ---- chapters 5-6 (script draft 3w)
_p03_Q3 = 'Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Note 3'
_RANGE_03 = (33, 45)
_PART_03 = [
 # 33 / P37 (5): chapter 5 opens: bonds, the bridge loan, the pile, the question
 dict(bg='vault_door', cam=SLOW, chapter=(5, CH_TITLES[5]), steps=[
   [src('Source: SpaceX 8-Ks of 23 and 26 Jun 2026; Q2 2026 release; 10-Q Q2 2026'), card('THE SHARE SALE CLOSED', '15 JUN 2026', 70, 170), PN('bonds', 0, 0.3), PN('bonds', 1, 0.6)],
   [PN('bridge', 0, 0.02), PN('bridge', 1, 0.35), PN('bridge', 2, 0.68)],
   [CV('cash', 0, 0.05), PN('pile', 0, 0.5)],
   [PN('pile', 1, 0.1)],
   [PN('ask', 0, 0.1), PN('ask', 1, 0.55)],
 ]),
 # 34 / P38 (3): sales a year apart; the table's first row
 dict(bg=CH('q3', 0), cam=NOCAM, steps=[
   [tag('FIRST', 'THE MONEY COMING IN', 700, 300, frac=0.05), src(_p03_Q3)],
   [CV('q3', 1, 0.05), PN('tbl', 0, 0.6)],
   [CV('q3seg', 3, 0.1), CV('q3seg', 4, 0.55)],
 ]),
 # 35 / P39 (6): three reasons, Anthropic, rented out
 dict(bg='data_centre_hall', cam=SLOW, steps=[
   [tag('SPACEX GIVES', 'THREE REASONS', 520, 380), PN('three_reasons', 0, 0.35), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026), Business; 8-K 14 Aug 2026')],
   [PN('three_reasons', 1, 0.3)],
   [PN('three_reasons', 2, 0.3)],
   [PN('anthropic', 0, 0.05), PN('anthropic', 1, 0.5), stamp('EITHER SIDE MAY END IT AFTER 3 MONTHS', 'ink', 130, 930, -1, frac=0.7)],
   [PN('half3', 0, 0.05), PN('half3', 1, 0.4), PN('half3', 2, 0.75), stamp('OUR ARITHMETIC', 'red', 1250, 930, -1, frac=0.7)],
   [PN('rentout', 0, 0.02), PN('rentout', 1, 0.33), PN('rentout', 2, 0.66)],
 ]),
 # 36 / P40 (3): operating results: the group, the balance, what was left, only Starlink
 dict(bg=CH('ops9', 0), cam=NOCAM, steps=[
   [PN('tbl', 1, 0.3), stamp("SPACEX'S OWN FIGURES", 'ink', 130, 930, -1, frac=0.6), src('Source: SpaceX Q3 2026 release; our sum')],
   [PN('balance', 0, 0.02), PN('balance', 1, 0.3), CV('ops9', 1, 0.55), stamp('OUR ARITHMETIC', 'red', 1250, 930, -1, frac=0.6)],
   [PN('onlystar', 0, 0.05)],
 ]),
 # 37 / P41 (3): what building means; the table's third row
 dict(bg='factory_cranes', cam=SLOW, steps=[
   [card('PROFIT LEAVES SOMETHING OUT', 'BUILDING', 110, 300), PN('build_def', 0, 0.35), src('Source: SpaceX 10-Q Q3 2026 (MD&A, cash flows); 424B4, Risk Factors; Q3 2026 release; our sum')],
   [PN('build_def', 1, 0.25), PN('build_def', 2, 0.55)],
   [PN('tbl', 2, 0.1)],
 ]),
 # 38 / P42 (5): cash in against building out; cash is not profit; cannot cover
 dict(bg='data_centre_hall', cam=SLOW, steps=[
   [card('JULY TO SEPTEMBER 2026', 'BUILDING: $19.6B', 70, 300), CV('gap', 0, 0.3), tag('THE NUMBER', 'WE STARTED WITH', 110, 200, frac=0.7), src('Source: SpaceX 10-Qs for Q2 and Q3 2026; Q3 2026 release; our sums')],
   [CV('gap', 1, 0.1), tag('CASH IN', 'AFTER PAYING RUNNING COSTS', 700, 160, frac=0.5)],
   [CV('gap', 2, 0.05), stamp('OUR ARITHMETIC', 'red', 130, 930, -1, frac=0.3), stamp('ABOUT $10B AHEAD', 'ink', 1100, 930, -1, frac=0.55)],
   [PN('cashnote', 0, 0.05), PN('cashnote', 1, 0.55)],
   [PN('cantcover', 0, 0.1)],
 ]),
 # 39 / P43 (3): the pile fell by about the gap; what it is made of; shrinking
 dict(bg=CH('cash', 0), cam=NOCAM, steps=[
   [tag('INSTEAD', 'THE DIFFERENCE CAME OUT OF THE PILE', 700, 300, frac=0.1), src('Source: SpaceX 10-Qs for Q2 and Q3 2026 (Note 7); our sum')],
   [CV('cash', 1, 0.1), stamp('ABOUT THE SAME SIZE AS THE GAP', 'red', 1000, 930, -1, frac=0.5), PN('bondsheld', 0, 0.7)],
   [PN('bondsheld', 1, 0.05), PN('shrink', 0, 0.5)],
 ]),
 # 40 / P44 (4): building per dollar of sales
 dict(bg=CH('gap', 1), cam=NOCAM, steps=[
   [tag('NOW', 'BUILDING AGAINST WHAT EACH SELLS', 600, 300, frac=0.1), src('Source: SpaceX Q3 2026 release; our sums')],
   [PN('tbl', 3, 0.05), CV('perdollar', 2, 0.55), stamp('EVERY $1 OF AI SALES', 'ink', 1200, 930, -1, frac=0.8)],
   [CV('perdollar', 0, 0.03), PN('cents', 0, 0.3), PN('cents', 1, 0.65)],
   [PN('twice', 0, 0.05), CV('perdollar', 2, 0.55), M('AI BUILDS MORE THAN TWICE WHAT IT SELLS', 0.2), stamp('THE OTHER TWO SPENT LESS THAN THEY SOLD', 'ink', 130, 930, -1, frac=0.7)],
 ]),
 # 41 / P45 (3): chapter 6 opens: not one quarter; sales and building across nine months
 dict(bg='factory_cranes', cam=SLOW, chapter=(6, CH_TITLES[6]), steps=[
   [card('NOT ONE UNUSUAL QUARTER', 'JAN-SEP 2026', 70, 170), src('Source: SpaceX Q3 2026 10-Q and release; our sums')],
   [CV('nine', 0, 0.05), PN('sales2', 0, 0.4), CV('nine', 1, 0.75), stamp('ALMOST DOUBLED: +97%', 'red', 1000, 930, -1, frac=0.8)],
   [CV('nine', 2, 0.05), stamp('ABOUT 3.5x', 'red', 130, 930, -1, frac=0.3), PN('pulling', 0, 0.5), PN('pulling', 1, 0.75)],
 ]),
 # 42 / P46 (6): the backlog
 dict(bg=P, cam=NOCAM, steps=[
   [tag('SALES', 'ALREADY LINED UP', 110, 300, frac=0.1), PN('backlog_def', 0, 0.4), src('Source: SpaceX Q3 2026 release (8-K, 20 Oct 2026); 10-Q Q3 2026; 424B4 (11 Jun 2026); our sums')],
   [PN('backlog_def', 0, 0.05), CV('backlog', 0, 0.55)],
   [CV('backlog', 1, 0.05), CV('backlog', 2, 0.55), stamp('OUR ARITHMETIC', 'red', 1250, 930, -1, frac=0.6)],
   [PN('quarters', 1, 0.1), CV('backlog', 3, 0.5)],
   [PN('quarters', 0, 0.1), stamp("MUCH OF NEXT YEAR'S SALES ALREADY SIGNED", 'red', 130, 930, -1, frac=0.3)],
   [CV('backlog', 4, 0.1)],
 ]),
 # 43 / P47 (3): what each business is building; Starship
 dict(bg='starship_launch_v2', cam=SLOW, steps=[
   [tag('WHAT IS BEING BUILT', 'ROCKETS', 110, 300), PN('three_builds', 0, 0.3), PN('starship', 0, 0.6), PN('starship', 1, 0.8), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)')],
   [PN('flight', 0, 0.05), PN('flight', 1, 0.5)],
   [PN('flight', 2, 0.05), note('STARSHIP V3 (PLAN): 100 TONNES TO ORBIT, FULLY REUSABLE', frac=0.5)],
 ]),
 # 44 / P48 (3): Louisiana; Starlink's building
 dict(bg='spaceport_coast', cam=SLOW, steps=[
   [tag('STARBASE, LOUISIANA', '(PLAN)', 110, 300), PN('louisiana', 0, 0.15), PN('louisiana', 1, 0.4), PN('louisiana', 2, 0.65), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026)')],
   [PN('v3', 0, 0.1)],
   [PN('v3', 1, 0.1)],
 ]),
 # 45 / P49 (11): the AI building
 dict(bg='data_centre_hall', cam=SLOW, steps=[
   [card('WHAT IS BEING BUILT', 'AI', 110, 300), src('Source: SpaceX Q3 2026 release; 424B4 (11 Jun 2026); 8-K 1 Dec 2026 (filed 4 Dec 2026)')],
   [PN('gw', 0, 0.05), PN('gw', 1, 0.5)],
   [CV('compute', 1, 0.05), stamp('NEARLY TRIPLED IN A YEAR: OUR ARITHMETIC', 'red', 130, 930, -1, frac=0.4)],
   [PN('appol', 0, 0.1), PN('appol', 1, 0.6)],
   [PN('lease', 0, 0.1)],
   [PN('lease', 1, 0.05), PN('lease', 2, 0.45), stamp('NOT ALL PAID AT ONCE', 'red', 130, 930, -1, frac=0.5), M('RENT, NOT ALL THE CASH AT ONCE', 0.35)],
   [PN('terafab', 0, 0.05)],
   [PN('terafab', 1, 0.05), PN('tx', 0, 0.55)],
   [CV('orbit_plan', 0, 0.05)],
   [PN('orbitq', 0, 0.05), CV('orbit_plan', 0, 0.55), stamp("SPACEX'S OWN WORDS", 'ink', 1250, 930, -1, frac=0.3)],
   [PN('tbl', 2, 0.05), M('MOST OF THE MONEY GOES TO AI', 0.4), stamp('AI TAKES BY FAR THE MOST', 'red', 130, 930, -1, frac=0.7)],
 ]),
]

# ---- chapter 7, payoff, close
_PART_04 = [
 # 46 / P50 (4): chapter 7 opens: good news
 dict(bg=P, cam=NOCAM, chapter=(7, CH_TITLES[7]), steps=[
   [CV('good', 0, 0.3), stamp('IN THE SAME FILINGS', 'ink', 130, 930, -1, frac=0.7), src(SRC_Q3, 0.15)],
   [CV('good', 1, 0.05), src(SRC_Q3)],
   [CV('good', 2, 0.05), PN('aifirst', 0, 0.5), src(SRC_Q3)],
   [PN('pays4', 0, 0.05), PN('pays4', 1, 0.5)],
 ]),
 # 47 / P51 (3): what could go wrong: one customer
 dict(bg=CH('doc', 4), cam=NOCAM, steps=[
   [stamp('WHAT COULD GO WRONG', 'red', 130, 930, -1, frac=0.3), src('Source: SpaceX 10-Q Q3 2026, Concentration of risk')],
   [CV('customer_b', 0, 0.1), PN('custb', 0, 0.55), face('worried', 0.5)],
   [PN('onethird', 0, 0.05)],
 ]),
 # 48 / P52 (2): Musk's votes
 dict(bg=P, cam=SLOW, steps=[
   [CV('vote_pie', 0, 0.05), name('ELON MUSK, AT THE SHARE SALE (JUNE 2026)', 'CEO, CHIEF TECHNICAL OFFICER, CHAIRMAN', 0.2), PN('alone', 0, 0.6), src(SRC_424)],
   [CV('lead_risk', 0, 0.05), CV('doc', 1, 0.5)],
 ]),
 # 49 / P53 (3): two softer spots
 dict(bg=CH('launches', 0), cam=NOCAM, steps=[
   [tag('TWO SOFTER SPOTS', 'IN THE LATEST RESULTS', 700, 300, frac=0.15), src(SRC_Q3)],
   [CV('launches', 1, 0.1), CV('launches', 2, 0.6)],
   [CV('revsub', 0, 0.02), CV('revsub', 2, 0.55), M('EACH SUBSCRIBER PAID LESS ON AVERAGE', 0.3)],
 ]),
 # 50 / P54 (2): the Tesla committee
 dict(bg=CH('doc', 5), cam=NOCAM, steps=[
   [tag('20 OCTOBER 2026', 'SPECIAL COMMITTEE', 120, 300, frac=0.0), PN('committee', 0, 0.3), PN('committee', 1, 0.65), src('Source: SpaceX 10-Q, Q3 2026')],
   [PN('committee', 2, 0.05), tag('TESLA', 'ELECTRIC CARS; MUSK IS ALSO ITS CHIEF EXECUTIVE', 120, 760, frac=0.3)],
 ]),
 # 51 / P55 (2): dissolved
 dict(bg=P, cam=SLOW, steps=[
   [quote('the parties were unable to reach agreement on price and other terms', 'SpaceX 8-K, 7 Dec 2026'), PN('dissolved', 0, 0.35), PN('dissolved', 1, 0.7), src('Source: SpaceX 8-K, 7 Dec 2026')],
   [PN('dissolved', 2, 0.1)],
 ]),
 # 52 / P56 (3): three questions
 dict(bg='stepping_stones', cam=SLOW, steps=[
   [tag('THREE QUESTIONS', 'THE FILINGS LEAVE OPEN', 110, 300), src('Source: SpaceX 10-Q Q3 2026; 424B4 (11 Jun 2026); 8-K 7 Dec 2026')],
   [PN('three_q', 0, 0.05), PN('three_q', 1, 0.55)],
   [PN('three_q', 2, 0.05), stamp('THE FILINGS DO NOT SAY', 'red', 130, 930, -1, frac=0.5)],
 ]),
 # 53 / P57 (6): the payoff staircase
 dict(bg=P, cam=NOCAM, chapter=(0, 'THE PAYOFF'), steps=[
   [CV('payers', 0, 0.35), kin('SO WHO HAS PAID FOR SPACEX?', 0.7), src('Source: SEC filing index; NASA SP-2014-617; SpaceX Q3 2026 release; 10-Qs for Q2 and Q3 2026; 8-K 26 Jun 2026; our sums')],
   [CV('payers', 0, 0.05), PN('founders', 0, 0.2), PN('founders', 1, 0.55), CV('payers', 1, 0.85), stamp('PRIVATE MONEY, THEN NASA', 'ink', 900, 200, -2, frac=0.2), stamp('NASA: MILESTONE BY MILESTONE, THEN DELIVERY BY DELIVERY', 'red', 130, 930, -1, frac=0.8)],
   [PN('starl', 0, 0.05), CV('payers', 2, 0.6)],
   [CV('payers', 3, 0.05), PN('buyers', 0, 0.4), PN('buyers', 1, 0.7), stamp('BONDS: $25B, 26 JUN 2026', 'ink', 130, 235, -2, frac=0.75)],
   [PN('appol', 0, 0.1), PN('appol', 1, 0.55)],
   [CV('payers', 4, 0.05), PN('gap10', 0, 0.4), PN('gap10', 1, 0.7), stamp('BUILDING RAN AHEAD OF CASH FROM THE BUSINESS', 'ink', 700, 800, -2, frac=0.1), stamp('OUR READING: THE SHARE SALE PAYS THE DIFFERENCE', 'red', 640, 935, -2, frac=0.45), src('Source: SpaceX Q3 2026 release; 10-Qs for Q2 and Q3 2026; our sums')],
 ]),
 # 54 / P58 (2): three things to watch
 dict(bg=CH('calendar', 0), cam=NOCAM, steps=[
   [tag('THREE THINGS', 'TO WATCH', 110, 250, frac=0.1), src(SRC_Q3)],
   [PN('watch3', 0, 0.1), stamp('IS THE PILE STILL SHRINKING?', 'red', 130, 930, -1, frac=0.6), M('WATCH THE PILE', 0.3)],
 ]),
 # 55 / P59 (2): the lock-up ends
 dict(bg='padlocked_certificates', cam=SLOW, steps=[
   [card('12 JUNE 2027', "MUSK'S SHARES LEAVE THE LOCK-UP", 130, 250, frac=0.0), PN('lockup', 0, 0.4), stamp('LOCK-UP ENDS', 'red', 130, 930, -1, frac=0.85), src(SRC_424)],
   [PN('lockup', 1, 0.1)],
 ]),
 # 56 / P60 (3): the airwaves purchases
 dict(bg='radio_tower_field', cam=SLOW, steps=[
   [card('AIRWAVES', 'RADIO FREQUENCIES TO REACH PHONES', 110, 250, frac=0.0), PN('air2', 0, 0.45), src('Source: SpaceX Q3 2026 release; 10-Q Q3 2026, Spectrum Transaction')],
   [PN('air2', 1, 0.1)],
   [PN('whonext', 0, 0.05), card('WHO PAYS NEXT?', 'EACH ONE WILL SHOW', 130, 520, frac=0.5)],
 ]),
 # 57 / P61 (3): the closing words, then the end card
 dict(bg=P, cam=SLOW, steps=[
   [CV('words', 0, 0.03), CV('words', 1, 0.5), src('Source: NASA SP-2014-617, chapter 5 (2014); SpaceX 424B4, Use of Proceeds (11 Jun 2026)')],
   [PN('edu', 0, 0.03)],
   DROP() + [endcard(NO_NEXT, 'calm'), card('YOUR TURN', 'WHICH TURN SURPRISED YOU MOST?', 130, 520, frac=0.3), stamp('THANKS FOR WATCHING', 'ink', 130, 840, -2, frac=0.6), src(' ')],
 ]),
]

SPEC = _PART_01 + _PART_02 + _PART_03 + _PART_04
