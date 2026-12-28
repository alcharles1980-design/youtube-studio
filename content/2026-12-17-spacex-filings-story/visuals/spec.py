# SpaceX v5 screen plan (render-engineer, 28 Dec 2026). Script draft 5d; pictures and their order: visuals/imagery_plan.json (art-director).
# One flat list per script paragraph, in time order. 'at' = the spoken words that the item comes on (visuals/v5/build.py finds them in the voice's word timings,
# or estimates them before the voice exists). An item without 'at' comes on with the item before it. S() = a new picture (hard cut), D() = a dark coloured scene.
# Every number and word on screen is the script's or the ledger's (claims.yaml); the source line is the script note's "Source:".
# No 3D depth, no white card, no white panel. Page: visuals/v5/page.html (overlay kinds are defined there).
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
BUILDER = 'visuals/v5/build.py'      # pipeline/render/engine/build.py hands the body page to this file
HOOK_PARAGRAPHS = 4

def _d(k, at=None, **kw):
    d = dict(k=k, **{n: v for n, v in kw.items() if v is not None})
    if at: d['at'] = at
    return d
def S(img, mv='push', at=None, **kw): return _d('bgm', at, img=img, mv=mv, **kw)
def D(tone, at=None, **kw): return _d('scene', at, tone=tone, **kw)
def big(t, s=None, pos='bl', at=None, c='yellow', **kw): kw.setdefault('scrim', pos if pos in ('bl', 'br', 'tl', 'tr', 'l', 'r') else 'b' if pos == 'bc' else 't' if pos == 'tc' else 'all'); return _d('big', at, t=t, s=s, pos=pos, c=c, **kw)
def label(t, s=None, pos='tl', at=None, c='yellow', **kw): return _d('label', at, t=t, s=s, pos=pos, c=c, **kw)
def src(t, top=None, at=None): return _d('src', at, t=t, top=top)
def illus(t=None, at=None): return _d('illus', at, t=t)
def plan(t='PLAN', at=None, **kw): return _d('plan', at, t=t, **kw)
def count(to, at=None, **kw): kw.setdefault('pos', 'bl'); kw.setdefault('scrim', kw['pos'] if kw['pos'] in ('bl', 'br', 'tl', 'tr', 'l', 'r') else 'all'); return _d('count', at, to=to, **kw)
def ribbon(pts, on=None, at=None, **kw): return _d('ribbon', at, pts=pts, on=on, **kw)
def units(groups, at=None, **kw): return _d('units', at, groups=groups, **kw)
def stacks(items, at=None, **kw): return _d('stacks', at, items=items, **kw)
def cols(items, at=None, **kw): return _d('cols', at, items=items, **kw)
def line(items, at=None, **kw): return _d('line', at, items=items, **kw)
def gauge(v, max_, txt, at=None, **kw): return _d('gauge', at, v=v, max=max_, txt=txt, **kw)
def pin(px, py, t, s=None, at=None, **kw): return _d('pin', at, px=px, py=py, t=t, s=s, **kw)
def quote(q, s, pos='l', at=None, c='yellow', **kw): kw.setdefault('scrim', pos if pos in ('l', 'r', 'bl', 'br') else 'all'); return _d('quote', at, q=q, s=s, pos=pos, c=c, **kw)
def split(a, b, at=None, **kw): return _d('split', at, a=a, b=b, **kw)
def call(px, py, tx, ty, t, s=None, at=None, **kw): return _d('call', at, px=px, py=py, tx=tx, ty=ty, t=t, s=s, **kw)
def chap(n, t, at=None): return _d('chap', at, n=n, t=t)
def K(k, at=None, **kw): return _d(k, at, **kw)
def half(t, s, c='yellow', img=None, tone=None, size=None):
    d = dict(t=t, s=s, c=c)
    if img: d['img'] = img
    if tone: d['tone'] = tone
    if size: d['size'] = size
    return d

SRC_Q3 = 'Source: SpaceX Q3 2026 results release, 20 Oct 2026'
SRC_424 = 'Source: SpaceX prospectus (424B4), 11 Jun 2026'
SRC_10Q = 'Source: SpaceX 10-Q, Q3 2026'
SRC_NASA = 'Source: NASA SP-2014-617'
SRC_FAA = 'Source: FAA launch reports'
ARITH = 'OUR ARITHMETIC'
P = {}
# ---------------- Hook ----------------
P[0] = [S('v5_p00_01', 'push'), count(19.6, pre='$', suf='BILLION', dec=1, k2='JULY TO SEPTEMBER 2026', s='SPENT ON BUILDING', c='orange', size=250), src(SRC_Q3, top=1),
        S('v5_p00_02', 'panR', at='building data centres'), big('DATA CENTRES', k2='SPENT ON BUILDING: $19.6 BILLION', size=150, c='cyan'),
        S('v5_p00_03', 'push', at='rockets and satellites'), big('ROCKETS AND SATELLITES', k2='SPENT ON BUILDING: $19.6 BILLION', size=130, c='cyan'),
        S('v5_p00_04', 'pull', at='That was more than'), count(14.6, pre='$', suf='BILLION', dec=1, k2='SAME THREE MONTHS', s='OF SALES', c='yellow', size=250),
        S('v5_p00_05', 'panL', at='so some of the money'), big('SPENT MORE THAN IT SOLD', k2='JULY TO SEPTEMBER 2026', size=130, c='orange'),
        D('navy', at='had to come from somewhere'), cols([['SPENT ON BUILDING', 19.6, '$19.6B', 'orange', 0.0], ['OF SALES', 14.6, '$14.6B', 'yellow', 0.35]], iw=340, gap=260, H=520, base=840, vsize=130),
        label('SOME OF THE MONEY CAME FROM ELSEWHERE', pos='tc', c='orange', size=52, at='somewhere else'), src(SRC_Q3 + '; to scale')]
P[1] = [S('v5_p8c_pad', 'up'), big('MARCH 2006', k2="SPACEX'S FIRST ROCKET", pos='bl'), src(SRC_FAA, top=1),
        S('v5_p01_03', 'push', at='on a Pacific atoll'), label('KWAJALEIN ATOLL', 'PACIFIC OCEAN', pos='tl', c='cyan', size=60),
        S('v5_p01_04', 'drift', at='its first rocket'), big('IT FAILED', pos='tl', c='red', size=170),
        S('v5_p8a_launch', 'push', at='about 30 seconds'), count(30, suf='SECONDS', pre='', k2='AFTER LIFT-OFF', s='ABOUT', c='orange', size=230), illus('ILLUSTRATION')]
P[2] = [S('v5_p02_01', 'panR'), big('ITS OWN FILINGS', pos='bl', size=150, c='cyan'),
        S('v5_p02_02', 'push', at='with records from NASA'), big("NASA'S RECORDS", pos='tl', size=150, c='yellow'),
        S('v5_p02_03', 'panL', at='and from the FAA'), big('FAA RECORDS', 'THE US LAUNCH REGULATOR', pos='bl', size=150, c='orange'),
        S('v5_p02_04', 'pull', at='let us follow the money'), big('FOLLOW THE MONEY', pos='tl', size=150, c='lime')]
P[3] = [S('v5_p03_01', 'push', fx=78), big('WHO HAS PAID FOR SPACEX?', pos='l', size=140, w=900, c='yellow'),
        S('v5_p03_02', 'panR', at='at each step'), label('AT EACH STEP SINCE ITS FIRST DAYS', pos='tl', c='cyan', size=54),
        S('v5_p03_03', 'drift', at='and what is it building'), big('WHAT IS IT BUILDING', pos='bl', size=140, c='orange'),
        S('v5_p03_04', 'push', at='with all that money'), big('WITH ALL THAT MONEY?', pos='bl', size=140, c='lime')]
# ---------------- Promise ----------------
P[4] = [S('v5_p04_01', 'panR'), big('THREE BUSINESSES', k2='SPACEX TODAY', pos='tl', size=160), src(SRC_424 + '; Q3 2026 release'),
        S('v5_p04_02', 'push', at='its rockets'), big('ROCKETS', k2='1', pos='bl', size=190, c='orange'),
        S('v5_p04_03', 'push', at='the Starlink internet service'), big('STARLINK', 'INTERNET SERVICE', k2='2', pos='bl', size=190, c='cyan'),
        S('v5_p04_04', 'pull', at='newest of all'), big('ARTIFICIAL INTELLIGENCE', k2='3: THE NEWEST', pos='bl', size=140, c='pink')]
P[5] = [S('v5_p05_02', 'push'), big('ONE IN EIGHT', 'ROCKETS', k2='OF EVERY DOLLAR OF SALES, JULY TO SEPTEMBER 2026', pos='bl', c='orange', size=170), src(SRC_Q3 + '; ' + ARITH, top=1),
        S('v5_p05_01', 'panL', at='Starlink brought in'), big('MORE THAN A THIRD', 'STARLINK', pos='bl', c='cyan', size=170),
        S('v5_p05_03', 'push', at='and the AI business'), big('ABOUT HALF', 'THE AI BUSINESS', pos='br', c='pink', size=170),
        S('v5_p05_04', 'pull', at='The newest of the three'), big('THE NEWEST ALREADY SELLS THE MOST', pos='tl', c='yellow', size=110),
        D('plum', at='and that raises another question'),
        units([dict(n=8, lit=1, cols=4, c='orange', value='1 IN 8', label='ROCKETS'), dict(n=12, lit=4.3, cols=4, c='cyan', value='MORE THAN 1/3', label='STARLINK', delay=0.3), dict(n=8, lit=4, cols=4, c='pink', value='ABOUT HALF', label='AI', delay=0.6)], y=250, vsize=100),
        label('WHICH OF THE THREE PAYS FOR THE OTHERS?', pos='bc', c='yellow', size=60, at='which of the three'), src(SRC_Q3 + '; ' + ARITH, top=1)]
# ---------------- Chapter 1 ----------------
P[6] = [S('v5_p6c_engine', 'slam'),
        D('ember', at='14 March'), big('14 MARCH 2002', pos='c', size=270, c='yellow', scrim=None),
        S('v5_p6b_coast', 'whipL', at='Space Exploration'), label('SPACE EXPLORATION TECHNOLOGIES', pos='bl', c='cyan', size=56),
        S('v5_p6d_polish', 'pop', at="SpaceX's full name"),
        S('v5_p6a_street', 'whipR', at='was incorporated'), label('INCORPORATED IN DELAWARE', pos='bl', c='yellow', size=56), src(SRC_424),
        S('v5_p6e_musk_painting', 'slam', at='Elon Musk'), big('ELON MUSK', 'FOUNDER', pos='bl', size=130, w=700, c='orange'), illus('PAINTED PORTRAIT')]
P[7] = [D('navy'), big('BEFORE ANY NASA MONEY', pos='c', size=130, c='cyan', scrim=None),
        S('v5_p7c_handshake', 'pop', at='private money'), big('PRIVATE MONEY', pos='bl', size=150, c='lime'),
        S('v5_p7c_handshake', 'punch', at='some of it', fx=45, fy=55), label("SOME OF IT MUSK'S OWN", pos='bl', c='orange', size=60),
        D('plum', at='In August 2002'), K('ribbon', pts=[['14 MAR 2002', 'INCORPORATED'], ['AUGUST 2002', 'PRIVATE SHARE SALE']], on=1, y=640, big=120), src('Source: SEC EDGAR, SpaceX filing index'),
        D('teal', at='told the SEC'), big('SEC', 'THE US MARKETS REGULATOR', pos='c', size=380, c='cyan', scrim=None),
        S('v5_p7a_vault', 'slam', at='markets regulator'),
        S('v5_p7a_vault', 'punch', at='that it was raising', fx=40, fy=55), label('RAISING MONEY PRIVATELY', pos='bl', c='yellow', size=60),
        S('v5_p07_05', 'rise', at='from investors'),
        S('v5_p07_05', 'punch', at='rather than', fx=50, fy=75), label('NOT FROM THE PUBLIC', pos='bl', c='yellow', size=60)]
P[8] = [D('ember'), big('FALCON 1', k2='ITS FIRST ROCKET', pos='c', size=330, c='orange', scrim=None),
        S('v5_p08_02', 'slam', at='Falcon 1'), big('FAILED', pos='tl', size=190, c='red', at='that failed'),
        S('v5g_p08_map', 'still', at='in March 2006'), pin(873, 552, 'MARCH 2006', 'KWAJALEIN ATOLL', side='l', c='yellow'), src('Map: Natural Earth'),
        S('v5_p08_03', 'whipL', at='The FAA thought'), label('THE FAA, THE US REGULATOR', pos='tl', c='cyan', size=56), src(SRC_FAA + ': 2Q 2006'),
        S('v5_p08_01', 'slam', at='had been caused'), big('A FUEL LEAK', 'THE FAA THOUGHT', pos='bl', size=170, c='orange', at='a fuel leak')]
P[9] = [D('navy'), ribbon([['MARCH 2006', 'FAILED LAUNCH', 'x', 0.0], ['18 AUG 2006', 'NASA AGREEMENT', None, 0.15]], on=1, y=640, big=120), src(SRC_NASA + ', chapters 3 and 5'),
        S('nasa_0700860', 'slow', at='NASA signed'), label('NASA PHOTO, 2006', pos='tr', c='cyan', size=30),
        D('teal', at='worth'), count(278, pre='$', suf='MILLION', s='NASA AGREEMENT WITH SPACEX', pos='c', c='cyan', size=360, scrim=None, run=0.3), src(SRC_NASA),
        S('v5_p9c_test_stand', 'slam', at='This was meant'),
        S('v5_p9b_clean_room', 'whipR', at='a commercial way'),
        S('v5_p09_04', 'pop', at='carrying cargo'), label('A WAY TO CARRY CARGO', pos='bl', c='lime', size=60),
        S('v5_p09_05', 'whipL', at="NASA's money"), big('NASA MONEY', pos='bl', size=170, c='lime'),
        S('v5r_p07_04', 'rise', at='next rockets'), label("FOR SPACEX'S NEXT ROCKETS", pos='bl', c='yellow', size=60)]
P[10] = [S('v5_p10_01', 'push'), big('PAID AT EACH MILESTONE', k2='NASA PAID AS EACH STEP WAS DONE', size=120), src(SRC_NASA + ', chapter 5', top=1),
         S('v5_p10_02', 'push', at='as each agreed milestone'), quote('to be paid in increments upon successful milestone completion', SRC_NASA.upper().replace('SOURCE: ', ''), pos='r', c='yellow', size=62, w=800),
         S('v5_p10_03', 'panL', at='and some of them were proof'), big('PROOF SPACEX COULD RAISE ITS SHARE', k2='SOME OF THE MILESTONES', pos='bl', size=100, c='cyan', w=1000),
         S('v5_p10_04', 'push', at='could raise its own part'), label('EARLY STEPS: FINANCE', 'OTHERS: DESIGN REVIEWS, TESTS', pos='tl', c='lime', size=54)]
P[11] = [S('v5_p11_01', 'push'), big('NASA LATER ADDED MORE', k2='THE DEAL GREW', size=130, c='cyan'), src(SRC_NASA + ', chapters 5 and 6', top=1),
         S('v5_p11_02', 'panR', at='but in the end'), label('PAYING FOR THE DEVELOPMENT', '2006 AGREEMENT', pos='tl', c='yellow', size=56),
         S('v5_p11_03', 'pull', at='SpaceX put in over half'), big('SPACEX PUT IN OVER HALF', k2=ARITH, pos='bl', size=120, c='orange'),
         S('v5_p11_04', 'push', at='which is why raising money'), label('THAT IS WHY RAISING MONEY MATTERED', pos='bl', c='orange', size=56),
         D('teal', at='mattered so much'), stacks([dict(v=396, txt='$396M', label='NASA', c='cyan', delay=0.1), dict(v=454, txt='$454M', label='SPACEX: 53%', c='orange', delay=0.5)], shape='container', H=500, base=860, iw=380, gap=300), label('NASA: $278M + $118M ADDED', pos='tl', c='cyan', size=44), src(SRC_NASA + '; ' + ARITH + '; to scale')]
P[12] = [S('v5_shotwell', 'push'), big('GWYNNE SHOTWELL', "SPACEX'S PRESIDENT", pos='bl', size=110, w=800, c='cyan'), illus('PAINTED PORTRAIT'),
         S('v5_p12_02', 'pull', at='later told a NASA interviewer'), label('A NASA INTERVIEW', '15 JANUARY 2013', pos='tl', c='yellow', size=54), src(SRC_NASA + ', chapter 5', top=None),
         S('v5_p12_03', 'push', at='finding investors'), big('FINDING INVESTORS', k2='HER HARDEST JOB', pos='bc', size=130),
         S('v5_p12_04', 'panR', at='and persuading customers'), big('PERSUADING CUSTOMERS', k2='TO BUY LAUNCHES BEFORE THE ROCKETS HAD PROVED THEMSELVES', pos='br', size=96, c='orange', w=1000),
         S('v5_p12_05', 'push', at='In her words'), quote('I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it', 'GWYNNE SHOTWELL, NASA INTERVIEW, 2013', pos='c', c='cyan', w=1500, size=72, run=6)]
P[13] = [S('nasa_iss023e057948', 'panR'), big('THE ROCKETS KEPT FAILING', size=130, c='red'), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5_p13_02', 'push', at='A second try'), big('ATTEMPT 2', 'MARCH 2007', pos='bl', size=180, c='yellow'), src(SRC_FAA + ': 2Q 2007', top=1), illus(),
         S('v5_p13_03', 'up', at='climbed to about 300'), gauge(300, 360, '~300 KM', label='ABOUT 300 KILOMETRES UP', x=1300, y=150, w=200, h=780, c='cyan', marks=[[300, 'FALCON 1', 'cyan']], tx=110, ty=200, tw=700, vsize=170, scrim='all', mw=300), src(SRC_FAA + ': 2Q 2007'),
         S('v5_p13_04', 'push', at='but still missed orbit'), big('NO ORBIT', 'ATTEMPT 3, AUGUST 2008: FAILED TOO', pos='bl', size=190, c='red')]
P[14] = [S('v5_p14_01', 'up'), big('THE FOURTH TRY', k2='FALCON 1', pos='tl', size=160), illus(),
         S('v5_p14_04', 'panR', at='On 28 September'), label('THREE FAILED TRIES BEFORE IT', pos='bl', c='red', size=56),
         D('navy', at='September 2008'), ribbon([['MAR 2006', 'ATTEMPT 1', 'x', 0.1], ['MAR 2007', 'ATTEMPT 2', 'x', 0.35], ['AUG 2008', 'ATTEMPT 3', 'x', 0.6], ['28 SEP 2008', 'ATTEMPT 4: ORBIT', 'ok', 1.1]], on=3, y=640, big=86), big('FALCON 1: FOUR TRIES', pos='tc', size=110, scrim=None), src('Source: NASA SP-2014-617; FAA 2008 Year in Review'),
         S('v5_p14_02', 'push', at='Falcon 1 reached orbit'), big('ORBIT', '28 SEPTEMBER 2008', pos='tc', size=240, c='lime'),
         S('v5_p14_03', 'push', at='reached orbit', wait=1.2), label('AT THE FOURTH TRY', pos='bl', c='lime', size=60)]
P[15] = [S('v5_p15_02', 'panL'), label('THE FAA, 2008 YEAR IN REVIEW', pos='tl', c='yellow', size=48), illus(),
         S('nasa_iss028e007274', 'push', at='it was the first successful'), K('arcq', lines=['&ldquo;first successful orbital flight of a', 'privately-developed and operated', 'liquid-fueled rocket&rdquo;'], s='FAA, 2008 YEAR IN REVIEW. NASA PHOTO', y=430, lh=130, size=66, c='cyan', scrim='dim'), src('Source: FAA 2008 Year in Review', top=1),
         S('v5_p15_03', 'pull', at='liquid-fuelled rocket'), big('A PRIVATE FIRST', pos='bl', size=150, c='yellow')]
P[16] = [S('v5_p16_01', 'panR'), big("ORBIT DOESN'T PAY WAGES", pos='bl', size=120),
         S('v5_p16_02', 'push', at="doesn't pay anyone's wages"), big('PAY DAY', pos='tl', size=150, c='orange'), src(SRC_NASA + ', chapter 6', top=1),
         S('v5_p16_03', 'panL', at='Regular work does'), big('REGULAR WORK PAYS', pos='bl', size=140, c='lime'),
         S('v5_p16_04', 'push', at='NASA offered some'), big('NASA OFFERED SOME', k2='ONLY MONTHS LATER', pos='bl', size=130, c='cyan')]
P[17] = [S('nasa_iss047e050792', 'push'), count(1.6, pre='$', suf='BILLION', dec=1, k2='NASA CONTRACT, 23 DECEMBER 2008', s='CARGO TO THE SPACE STATION', c='cyan', size=240), label('NASA PHOTO', pos='tr', c='cyan', size=30), src(SRC_NASA + ', chapter 6', top=None),
         S('v5_p17_02', 'panR', at='for 12 cargo flights'), big('12 CARGO FLIGHTS', pos='bl', size=150, c='yellow'),
         S('v5_p17_03', 'push', at='to the space station'), label('TO THE SPACE STATION', pos='tl', c='cyan', size=60),
         S('v5_p17_04', 'pull', at='using Dragon'), big('DRAGON', "THE COMPANY'S CAPSULE", pos='bl', size=170, c='orange'), illus(),
         D('forest', at="company's capsule"), units([dict(n=12, lit=12, cols=6, c='yellow', value='12 FLIGHTS', label='$1.6 BILLION CONTRACT')], shape='crate', x=260, w=1400, y=200, hh=480, vsize=150), src(SRC_NASA + ', chapter 6'),
         label('CARGO FLIGHTS ON DRAGON', pos='bc', c='cyan', size=52, wait=1.2, at="company's capsule")]
P[18] = [S('v5_p18_01', 'panR'), big('PAID FOR DELIVERIES', k2='UNLIKE THE MILESTONE PAYMENTS', size=130), src(SRC_NASA + ', chapters 5 and 6', top=1),
         S('v5_p18_02', 'push', at='so it depended on flying'), big('FLY AGAIN AND AGAIN', pos='bl', size=130, c='cyan'),
         S('v5_p18_03', 'panL', at='As long as the rockets worked'), big('IF THE ROCKETS WORK', pos='tl', size=130, c='orange'),
         S('nasa_iss073e0735314', 'push', at='that meant steady income'), big('STEADY INCOME', k2='WHAT IT MEANS', pos='br', size=140, c='lime'), label('NASA PHOTO', pos='tr', c='cyan', size=30)]
P[19] = [S('nasa_ksc_2012_5707', 'up', oy=35), ribbon([['4 JUNE 2010', 'FALCON 9 FIRST FLIGHT'], ['25 MAY 2012', 'DRAGON AT THE STATION']], on=0, scrim='b'), label('NASA PHOTO', pos='tr', c='cyan', size=30), label('MILESTONE MONEY HELPED PAY', pos='tl', c='yellow', size=52),
         S('nasa_ksc_2010_5801', 'push', at='Falcon 9 rocket'), big('FALCON 9', 'FIRST FLIGHT, 4 JUNE 2010', pos='bl', size=170), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5_p19_03', 'panR', at='and the Dragon capsule'), big('AND DRAGON', 'BOTH WERE FLYING WITHIN A FEW YEARS', pos='tl', size=150, c='cyan'), illus(),
         S('v5_p19_04', 'push', at="by SpaceX's count"), label('CAPE CANAVERAL, FLORIDA', pos='bl', c='lime', size=52),
         S('v5_p19_05', 'pull', at='the first commercial spacecraft'), big('FIRST COMMERCIAL SPACECRAFT', k2="SPACEX'S COUNT", pos='bl', size=104, c='yellow', w=1500), src(SRC_424),
         S('v5_p19_06', 'push', at='and bring cargo back'), big('TO THE STATION AND BACK', '25 MAY 2012: BERTHED AT THE STATION', pos='bl', size=104, c='cyan', w=1500), src(SRC_424)]
P[20] = [S('v5_p20_01', 'up'), big('DECEMBER 2015', k2='A DIFFERENT KIND OF SUCCESS', pos='tl', size=190), src(SRC_424 + ', Summary', top=None), illus(),
         S('v5_p20_02', 'push', at='many had deemed impossible'), quote('what many deemed impossible', "SPACEX'S OWN WORDS, PROSPECTUS", pos='l', c='orange', size=96, w=800),
         S('v5_p20_03', 'panR', at='It launched a rocket'), big('UP TO SPACE', pos='bl', size=170, c='cyan'), illus(),
         S('v5_p20_04', 'pull', at='and landed its first stage'), big('AND LANDED IT BACK', 'THE FIRST STAGE, ON EARTH', pos='tl', size=130, c='lime'), illus()]
P[21] = [S('v5_p21_02', 'push'), big('A ROCKET THAT LANDS CAN FLY AGAIN', pos='bl', size=96, c='yellow', w=1500), illus(),
         S('v5_p21_03', 'panL', at='By 2017'), big('REUSED ROUTINELY', 'BY 2017', pos='bl', size=150, c='cyan'), src(SRC_424),
         S('nasa_ksc_20171215_ph_kls01_0093', 'pull', at='which it says brought', oy=62), label('SPACEX SAYS: REUSE CUT THE COST OF REACHING SPACE', pos='bl', c='orange', size=48), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5_p21_04', 'push', at='As of March 2026'), label('AS OF MARCH 2026', pos='tl', c='yellow', size=60), src(SRC_424),
         S('v5_p21_05', 'drift', at='one had been reflown'), big('ONE BOOSTER', 'REFLOWN 34 TIMES', pos='bl', size=170),
         D('slate', at='34 times'), K('tally', n=34, x=830, y=300, c='yellow', s2=72, cols=4), count(34, k2='ONE BOOSTER', s='REFLIGHTS', c='yellow', pos='l', size=260, scrim=None, run=1.6), src(SRC_424 + ', as of March 2026')]
P[22] = [S('v5_p22_01', 'push'), big('WHAT DOES IT CARRY?', pos='tl', size=130), illus(),
         S('v5_p22_02', 'panR', at='Starting in 2019'), ribbon([['2019', 'FIRST STARLINK LAUNCH'], ['2020', 'SERVICE SWITCHED ON']], on=0, scrim='b'), src(SRC_424, top=1), illus(),
         S('v5_p22_03', 'push', at='the first Starlink satellites'), big('STARLINK', "SPACEX'S OWN CARGO", pos='bl', size=190, c='cyan'), illus(),
         S('v5_p22_04', 'pull', at='which beam internet down'), big('INTERNET FROM SPACE', pos='bl', size=130, c='lime')]
P[23] = [S('nasa_iss052e004998', 'panR'), big('2020', 'CUSTOMER SERVICE SWITCHED ON', pos='bl', size=280), label('NASA PHOTO', pos='tr', c='cyan', size=30), src(SRC_424 + ', Business', top=None),
         S('nasa_iss072e159172', 'push', at='Within three years'), big('WITHIN THREE YEARS', 'OF THE FIRST SATELLITE LAUNCH', pos='tl', size=140, c='cyan'), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5_p23_03', 'panL', at='SpaceX says'), quote('the largest LEO constellation in existence', 'SPACEX PROSPECTUS. LEO = LOW EARTH ORBIT', pos='bl', c='yellow', size=68, w=1200), illus(),
         S('v5_p23_04', 'push', at='the largest group'), label('THE LARGEST GROUP OF ITS KIND', pos='tl', c='yellow', size=56),
         S('v5_p23_05', 'up', at='in low orbit'), big('IN LOW ORBIT', pos='bl', size=150, c='lime')]
P[24] = [S('nasa_iss069e032998', 'push'), big('MILLIONS OF SUBSCRIBERS', k2='STARLINK', pos='bl', size=120), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('nasa_iss062e082060', 'panR', at='A launch is paid for once'), big('A SUBSCRIPTION PAYS EVERY MONTH', k2='A LAUNCH IS PAID FOR ONCE', pos='bl', size=96, c='lime', w=1600), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         D('navy', at='brings money in every month'), count(10.3, dec=1, suf='MILLION', k2='ABOUT', s='SUBSCRIBERS, 31 MARCH 2026', pos='bc', size=260, c='cyan', scrim=None), src(SRC_424 + ', Business'),
         S('v5_p24_03', 'push', at='Besides homes'), big('HOMES', pos='bl', size=170),
         S('v5_p24_04', 'panL', at='it sells to airlines'), big('AIRLINES', pos='bl', size=170, c='pink'),
         S('v5_p24_05', 'panR', at='shipping firms'), big('SHIPPING FIRMS', pos='tl', size=150, c='cyan'),
         S('v5_p24_06', 'push', at='other businesses and governments'), big('BUSINESSES AND GOVERNMENTS', pos='tl', size=110, c='lime'),
         S('v5_p24_07', 'push', at='and reaches ordinary phones', ox=60), big('ORDINARY PHONES', 'THROUGH CARRIERS SUCH AS T-MOBILE', pos='l', size=110, w=900, c='orange'),
         S('v5_p24_08', 'pull', at='even a secure version'), big('STARSHIELD', 'A SECURE VERSION FOR US NATIONAL SECURITY', pos='tl', size=150, c='yellow'), src(SRC_424)]
P[25] = [S('v5_p25_01', 'panR'), big('SALES ALMOST TRIPLED', k2='STARLINK, 2023 TO 2025', size=130), src(SRC_424 + '; ' + ARITH, top=1),
         S('v5_p25_02', 'push', at='in two years'), label('IN TWO YEARS', pos='tl', c='lime', size=64),
         S('v5_p25_03', 'pull', at='from 3.9 billion'), big('$3.9 BILLION', 'STARLINK SALES, 2023', pos='bl', size=170, c='orange'),
         S('v5_p25_04', 'push', at='to 11.4 billion'), big('$11.4 BILLION', 'STARLINK SALES, 2025', pos='tl', size=170, c='lime'),
         D('ember', at='in 2025', wait=0.6), stacks([dict(v=3.9, txt='$3.9B', label='2023', c='orange', delay=0.0), dict(v=7.6, txt='$7.6B', label='2024', c='yellow', delay=0.3), dict(v=11.4, txt='$11.4B', label='2025', c='lime', delay=0.6)], shape='coin', H=560, base=900, iw=300, gap=240), label('STARLINK SALES: 2.9x IN TWO YEARS', ARITH, pos='tl', c='lime', size=44), src(SRC_424 + '; to scale')]
P[26] = [S('v5_p26_03', 'panR'), big('$4.4 BILLION', 'STARLINK PROFIT, 2025', k2='AFTER PAYING ITS OWN RUNNING COSTS', pos='bl', size=190, c='lime'), src(SRC_424, top=1),
         S('v5_p26_01', 'push', at='That profit alone'), big('MORE THAN ALL ROCKET SALES', k2='THAT PROFIT ALONE', pos='tl', size=110, c='yellow', w=1500),
         S('v5_p26_02', 'pull', at='from all of its sales'), label('ROCKET BUSINESS SALES, 2025: $4.1 BILLION', pos='bl', c='orange', size=52), src(SRC_424),
         S('v5_p26_04', 'panL', at='Here was the part'), big('THE PART THAT COULD PAY', k2='STARLINK', pos='bl', size=120, c='cyan'),
         D('forest', at='could pay for the rest'), cols([['STARLINK PROFIT, 2025', 4.4, '$4.4B', 'lime', 0.0], ['ALL ROCKET SALES, 2025', 4.1, '$4.1B', 'orange', 0.3]], iw=360, gap=300, H=540, base=870, vsize=120), label('PROFIT = SALES MINUS RUNNING COSTS', pos='tc', c='lime', size=44), src(SRC_424 + '; to scale')]
P[27] = [S('nasa_iss070e062746', 'panR'), big('BY WEIGHT', k2='SPACEX SAYS, 2025', pos='bl', size=170), label('NASA PHOTO', pos='tr', c='cyan', size=30), src(SRC_424 + ', Business', top=None),
         S('v5_p27_03', 'push', at='SpaceX says it launched'), big('MOST OF THE WORLD&rsquo;S CARGO TO ORBIT', k2='2025', pos='bl', size=104, c='cyan', w=1400),
         S('nasa_iss059e104771', 'drift', at='what the world sent'), label("SPACEX'S OWN COUNT, 2025", '170 MISSIONS', pos='bl', c='yellow', size=56), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5g_p27_map', 'still', at='to orbit that year'), K('ring', share=0.8, c='yellow', R=340, cx=960, cy=540), big('OVER 80%', 'OF THE MASS SENT TO ORBIT, 2025', pos='c', size=200, scrim=None), src("Source: SpaceX prospectus, SpaceX's own count. Map: Natural Earth")]
P[28] = [S('v5_p28_01', 'up'), big('STARSHIP WAS THE EXPENSIVE PART', k2='ROCKET SALES GREW SLOWLY', pos='bl', size=100, c='orange', w=1500), illus(), src(SRC_424, top=1),
         S('v5_p28_02', 'panR', at='Research on this next-generation'), big('$3 BILLION', 'STARSHIP RESEARCH, 2025', pos='bl', size=200, c='orange'), src(SRC_424),
         S('v5_p28_03', 'push', at='close to three quarters'), big('CLOSE TO THREE QUARTERS', 'OF WHAT THE WHOLE ROCKET BUSINESS SOLD THAT YEAR', pos='tl', size=104, c='yellow'),
         S('v5_p28_04', 'pull', at='It had not yet flown'), big('NOT YET A PAYING MISSION', k2='STARSHIP, IN 2025', pos='bl', size=110, c='red'),
         S('v5_p28_05', 'still', at='that brought in revenue'), call(960, 330, 1250, 190, '74%', 'OF ROCKET SALES, ' + ARITH, c='yellow', size=150), label('STARSHIP RESEARCH $3.0B vs ROCKET SALES $4.1B', pos='bl', c='orange', size=48), src(SRC_424)]
P[29] = [S('v5_p29_01', 'push'), big('A ROCKET COMPANY?', pos='tl', size=150), src(SRC_424, top=None),
         S('v5_p29_02', 'panL', at='But by 2025'), big('A SATELLITE-INTERNET BUSINESS', k2='OUR READING, BY 2025', pos='tl', size=104, c='cyan', w=1500),
         S('v5_p29_03', 'push', at='that builds its own rockets'), big('THAT BUILDS ITS OWN ROCKETS', pos='bl', size=104, c='yellow', w=1500),
         S('v5_p29_04', 'pull', at='Of those two'), big('OF THOSE TWO', pos='tl', size=150, c='lime'),
         D('slate', at='the rockets were the part'), split(half('+$4.4B', 'STARLINK, 2025', 'lime', tone='forest', size=190), half('-$657M', 'ROCKETS, 2025: LOSING MONEY', 'red', tone='wine', size=190), base=420), src(SRC_424)]
P[30] = [S('v5_p30_01', 'panR'), ribbon([['2 FEB 2026', 'SPACEX BUYS XAI'], ['JUNE 2026', 'PROSPECTUS PUBLISHED']], on=1, scrim='b'), src(SRC_424, top=1),
         S('v5_p30_02', 'push', at='SpaceX published its prospectus'), big('THE PROSPECTUS', 'JUNE 2026', pos='tl', size=150),
         S('v5_p30_03', 'panL', at='the document a company files'), label('FILED BEFORE SELLING SHARES TO THE PUBLIC', pos='bl', c='cyan', size=52),
         S('v5_p30_04', 'push', at='Inside it was'), big('THE THIRD BUSINESS', k2='INSIDE IT', pos='tl', size=140, c='pink'),
         D('plum', at='AI', wait=0.0), K('filing', head='INSIDE THE PROSPECTUS OF 11 JUNE 2026', words='ROCKETS &nbsp;&bull;&nbsp; STARLINK &nbsp;&bull;&nbsp; AI', hl=['AI'], c='pink', size=130), src(SRC_424)]
P[31] = [S('v5_p31_02', 'panR'), big('2 FEBRUARY 2026', 'SPACEX BOUGHT XAI', k2='MONTHS EARLIER', pos='bl', size=170), src(SRC_424 + ', Note 1', top=1),
         S('v5_p31_03', 'push', at='SpaceX had bought xAI'), big('SPACEX + XAI', pos='tl', size=170, c='cyan'),
         S('v5_p31_01', 'push', at='an artificial intelligence company'), big('XAI', 'AN ARTIFICIAL INTELLIGENCE COMPANY', pos='br', size=220, c='pink'),
         S('v5_p31_04', 'pull', at='that also owned'), big('IT ALSO OWNED X', 'THE SOCIAL NETWORK', pos='tl', size=140, c='yellow')]
P[32] = [S('v5_musk2', 'push'), big('MUSK CONTROLLED BOTH', 'SPACEX AND XAI', pos='bl', size=100, w=850, c='cyan'), illus('PAINTED PORTRAIT'), src(SRC_424 + ', Basis of Presentation', top=1),
         S('v5_p32_02', 'pull', at='so SpaceX rewrote'), quote('retrospectively recast for all periods presented', 'SPACEX PROSPECTUS, BASIS OF PRESENTATION', pos='l', c='yellow', size=76, w=900),
         S('v5_p32_01', 'push', at='as if xAI and X'), big('AS IF XAI AND X HAD ALWAYS BEEN PART', pos='bl', size=100, c='orange', w=1300),
         S('v5_p32_03', 'panR', at='From here on'), big('FROM HERE ON', k2='SPACEX AS A WHOLE', pos='tl', size=150),
         S('v5_p32_04', 'push', at='includes them'), big('XAI AND X INCLUDED', 'IN EVERY FIGURE FOR SPACEX AS A WHOLE', pos='bl', size=120, c='lime'), src(SRC_424)]
P[33] = [S('v5_p33_01', 'push'), big('ABOUT 34% A YEAR', 'SPACEX SALES GROWTH, 2023 TO 2025', k2=ARITH, pos='bl', size=150, c='lime'), src(SRC_424 + '; ' + ARITH, top=1),
         S('v5_p33_02', 'up', at='You might take that'), big('A HEALTHY COMPANY?', pos='tl', size=150),
         S('v5_p33_03', 'push', at='But in 2025'), big('RUNNING IT COST MORE THAN IT BROUGHT IN', k2='2025', pos='bl', size=90, c='orange', w=1400), label('OPERATING RESULT: -$2.6B', pos='tl', c='red', size=50),
         S('v5_p33_04', 'pull', at='Add interest on its debt'), big('+ INTEREST ON ITS DEBT + TAX', pos='bl', size=110, c='yellow', w=1500),
         S('v5_p33_05', 'push', at='about 4.9 billion dollars more'), big('$4.9 BILLION', 'NET LOSS, 2025', pos='tr', size=200, c='red'), src(SRC_424),
         D('navy', at='Accountants call that'), line([['SALES 2023', 10.4, '$10.4B'], ['SALES 2024', 14.0, '$14.0B'], ['SALES 2025', 18.7, '$18.7B']], c='orange', H=480, base=840, x0=300, x1=1350, max=20,
             trail=[[120, 1040], [200, 700], [380, 440], [640, 280], [950, 200], [1300, 190]]), big('-$4.9B', 'NET LOSS, 2025', pos='tr', c='red', size=170, scrim=None), label('SALES UP, BUT A LOSS IN 2025', pos='bc', c='red', size=44), src(SRC_424 + '; to scale', top=1)]
P[34] = [S('v5_p34_02', 'push'), big('THE AI BUSINESS', k2='MOST OF THE TROUBLE', pos='bl', size=160, c='pink'), src(SRC_424, top=1),
         S('v5_p34_01', 'panL', at='Ads on X'), big('ADS ON X', 'SALES CAME FROM', pos='tl', size=150, c='cyan'),
         S('v5_p34_03', 'push', at='and so did subscriptions'), big('SUBSCRIPTIONS, DATA DEALS', pos='bl', size=110, c='cyan', w=1500),
         S('v5_p34_04', 'pull', at='access to its Grok'), big('GROK', 'ACCESS TO ITS AI MODELS', pos='tl', size=200, c='pink'),
         S('v5_p34_05', 'push', at='Still, it lost'), big('-$6.4 BILLION', 'AI, OPERATING LOSS, 2025', pos='tr', size=170, c='red'),
         D('indigo', at="Starlink's whole profit"), gauge(4.4, 6.4, '$4.4B', label="STARLINK'S WHOLE PROFIT, 2025", x=700, y=170, w=380, h=720, c='lime', marks=[[6.4, "AI'S LOSS: $6.4B", 'red', 0.8]], tx=1190, ty=520, tw=640, vsize=190), label("STARLINK'S PROFIT COULDN'T COVER IT", pos='bl', c='red', size=48, at="couldn't cover"), src(SRC_424 + '; to scale')]
P[35] = [S('v5_p35_01', 'push'), big('A SHARE SALE', k2='DAYS AFTER THE PROSPECTUS', pos='bl', size=150), src(SRC_424 + '; 8-K, 15 Jun 2026', top=1),
         S('v5_p35_02', 'panR', at='to outside investors'), big('$135 A SHARE', 'SOLD TO OUTSIDE INVESTORS', pos='bl', size=180, c='yellow'),
         S('v5_p35_03', 'up', at='When the sale closed'), label('SALE CLOSED 15 JUNE 2026', pos='tl', c='cyan', size=60),
         S('v5_p35_04', 'push', at='about 85.7 billion'), count(85.7, dec=1, pre='$', suf='BILLION', k2='NEW CASH, AFTER COSTS', s='15 JUNE 2026', pos='bl', c='lime', size=260),
         S('v5_p35_05', 'pull', at='That was about 4.6 years'), big('ABOUT 4.6 YEARS', 'OF SALES, AT THE 2025 PACE', k2=ARITH, pos='br', size=150, c='orange', w=900),
         D('navy', at='at its 2025 pace'), count(4.6, dec=1, suf='YEARS', k2='$85.7B NEW CASH = ABOUT', s='OF 2025 SALES ($18.7B A YEAR)', pos='c', size=300, c='orange', scrim=None), src(SRC_424 + '; ' + ARITH)]
P[36] = [S('v5_p36_01', 'push'), big('WHAT WAS THE MONEY FOR?', k2='GROWTH', pos='bl', size=120), src(SRC_424 + ', Use of Proceeds', top=1),
         S('v5_p36_02', 'panL', at='First on its list'), big('AI COMPUTING', 'FIRST ON ITS LIST', pos='bl', size=170, c='pink'),
         S('v5_p36_03', 'push', at='then launch'), big('THEN LAUNCH', pos='tl', size=170, c='orange'),
         S('v5_p36_04', 'pull', at='and satellites'), big('AND SATELLITES', 'NO AMOUNT GIVEN FOR EACH USE', pos='bl', size=150, c='cyan')]
P[37] = [S('v5_p37_01', 'push'), big('BACK FOR MORE: TO BORROW', k2='11 DAYS AFTER THE SHARE SALE', pos='tl', size=110, w=1500), src('Source: SpaceX 8-Ks of 23 and 26 Jun 2026', top=1),
         S('v5_p37_02', 'panR', at='Investors bought 25 billion'), count(25, pre='$', suf='BILLION', k2='BONDS BOUGHT BY INVESTORS', s='A LOAN, PAID BACK LATER WITH INTEREST', pos='bl', c='cyan', size=230),
         S('v5_p37_03', 'push', at='which means they lend'), big('A LOAN WITH INTEREST', 'THAT IS WHAT A BOND IS', pos='bl', size=120, c='yellow'),
         S('v5_p37_04', 'up', at='Some of that cleared'), big('$20 BILLION BRIDGE LOAN', 'A STOP-GAP LOAN: REPAID IN FULL', pos='tl', size=100, c='orange', w=1500),
         S('v5_p37_05', 'push', at='By the end of June'), big('A PILE OF ABOUT $100 BILLION', k2='30 JUNE 2026', pos='bl', size=104, c='yellow', w=1600), src('Source: Q2 2026 release; 10-Q Q2 2026'),
         D('teal', at='most of it cash'), gauge(100, 110, '~$100B', label='CASH + MONEY LENT TO GOVERNMENTS, 30 JUNE 2026', x=760, y=170, w=400, h=720, c='yellow', marks=[[93.5, 'CASH: $93.5B', 'cyan', 0.9], [100, '+ GOVERNMENT SECURITIES: $6.5B', 'white', 1.4]], tx=110, ty=330, tw=560, vsize=180, mw=640), src('Source: 10-Q Q2 2026, Note 7'),
         D('indigo', at='Where is that pile going'), K('filing', head='TWO QUESTIONS', words='Where is that pile going?<br>Can the business pay its own way yet?', hl=['pile', 'pay its own way'], c='yellow', size=92), src('Source: SpaceX 8-Ks; 10-Q Q2 2026')]
P[38] = [S('v5_p38_01', 'push'), big('THE MONEY COMING IN', k2='START HERE', pos='bl', size=130, c='cyan'), src(SRC_Q3 + '; 10-Q', top=1),
         S('v5_p38_02', 'panL', at='Sales in the third quarter'), big('ABOUT 2.6x', 'SALES, Q3 2026 AGAINST A YEAR EARLIER', k2=ARITH, pos='bl', size=190, c='lime'),
         S('v5_p38_03', 'push', at='About 75 percent'), big('ABOUT 75%', 'OF THE RISE CAME FROM AI', k2=ARITH, pos='tl', size=190, c='pink'),
         S('v5_p38_04', 'panR', at='came from AI'), label('ROCKETS $1.77B &middot; STARLINK $5.25B &middot; AI $7.56B', 'SALES, Q3 2026', pos='bl', c='pink', size=46),
         D('plum', at='from AI', wait=1.3), cols([['JUL-SEP 2025', 5.6, '$5.6B', 'cyan', 0.0], ['JUL-SEP 2026', 14.6, '$14.6B', 'lime', 0.4]], iw=360, gap=300, H=540, base=870, vsize=130), label('SALES, THE SAME 3 MONTHS, A YEAR APART', pos='tc', c='lime', size=48), src(SRC_Q3 + '; to scale')]
P[39] = [S('v5_p39_01', 'push'), big('THREE REASONS', k2='SPACEX GIVES', pos='tl', size=160), src(SRC_Q3 + '; 8-K 14 Aug 2026', top=1),
         S('v5_p39_02', 'panR', at='It had started renting'), big('1. RENTING OUT COMPUTING', pos='bl', size=104, c='cyan', w=1500), label('CUSTOMERS SUCH AS ANTHROPIC', pos='tl', c='cyan', size=48),
         S('v5_p39_03', 'push', at='More people were using Grok'), big('2. MORE PEOPLE USING GROK', pos='bl', size=104, c='pink', w=1500),
         S('v5_p39_04', 'pull', at='Cursor helped too'), big('3. CURSOR', 'AN AI CODING COMPANY, BOUGHT AUGUST 2026', pos='tl', size=170, c='orange'),
         S('v5_p39_05', 'panL', at='Anthropic alone agreed'), count(1.25, dec=2, pre='$', suf='BILLION', k2='ANTHROPIC AGREED TO PAY', s='A MONTH', pos='bl', c='lime', size=240), src('Source: SpaceX 424B4, Business; 10-Q Q3 2026'),
         S('v5_p39_06', 'push', at='Over a full year'), count(15, pre='$', suf='BILLION', k2='12 x $1.25B = ABOUT', s='OVER A FULL YEAR, ' + ARITH, pos='bl', c='yellow', size=240, run=1.6),
         label('AFTER THE FIRST 3 MONTHS, EITHER SIDE MAY END IT', "ON 90 DAYS' NOTICE", pos='tl', c='orange', size=44, at='after the first three months'), src('Source: 10-Q Q3 2026')]
P[40] = [S('v5_p40_01', 'push'), big('WHICH ONE PAYS FOR THE OTHERS?', k2='WE ASKED EARLIER', pos='tl', size=104, w=1500), src(SRC_Q3 + '; our sum', top=1),
         S('v5_p40_02', 'panR', at='We added up'), label('WHAT EACH BUSINESS MADE OR LOST FROM RUNNING IT', 'JANUARY TO SEPTEMBER 2026', pos='bl', c='cyan', size=46),
         S('v5_p40_03', 'push', at="Starlink's profit was bigger"), big('STARLINK: +$5.2 BILLION', k2='OPERATING RESULT, JAN-SEPT 2026', pos='tl', size=110, c='lime', w=1500),
         S('v5_p40_04', 'push', at='than the losses'), big('ROCKETS -$1.2B &nbsp; AI -$3.3B', k2='THE LOSSES', pos='tl', size=110, c='red', w=1600),
         S('v5_p40_05', 'pull', at='which left a small operating profit'), count(705, pre='$', suf='MILLION', k2='LEFT OVER', s='OPERATING PROFIT, BEFORE INTEREST AND TAX', pos='bl', c='yellow', size=230),
         D('forest', at='Only Starlink was paying'), stacks([dict(v=5.2, txt='+$5.2B', label='STARLINK', c='lime', delay=0.0), dict(v=1.2, txt='-$1.2B', label='ROCKETS: LOSS', c='red', delay=0.3), dict(v=3.3, txt='-$3.3B', label='AI: LOSS', c='pink', delay=0.55)], shape='block', H=520, base=880, iw=300, gap=230), label('ONLY STARLINK PAID ITS OWN RUNNING COSTS', 'JAN-SEPT 2026. ' + ARITH + ': $705M LEFT', pos='tl', c='lime', size=44), src(SRC_Q3 + '; to scale')]
P[41] = [S('v5_p41_01', 'push'), big('PROFIT LEAVES SOMETHING OUT', pos='tl', size=110, w=1500), src(SRC_10Q + '; 424B4', top=1),
         S('v5_p41_02', 'panL', at='By building'), big('BUILDING', 'THINGS THAT LAST FOR YEARS', pos='bl', size=190, c='orange'),
         S('v5_p41_03', 'up', at='like data centres'), big('DATA CENTRES', 'FULL OF AI COMPUTERS', pos='bl', size=150, c='pink'),
         S('v5_p41_04', 'push', at='rockets and launch sites'), big('ROCKETS AND LAUNCH SITES', pos='tl', size=104, c='cyan', w=1500),
         S('v5_p41_05', 'pull', at='and Starlink satellites'), big('STARLINK SATELLITES', pos='bl', size=130, c='lime')]
P[42] = [S('v5_p42_01', 'push'), count(19.6, dec=1, pre='$', suf='BILLION', k2='THIRD QUARTER ALONE', s='SPENT ON BUILDING', pos='bl', c='orange', size=250), src(SRC_10Q + '; Q3 2026 release', top=1),
         S('v5_p42_02', 'panR', at="That's the number"), big('THE NUMBER WE STARTED WITH', pos='tl', size=104, c='yellow', w=1500),
         S('v5_p42_03', 'push', at='After paying its running costs'), count(9.6, dec=1, pre='$', suf='BILLION', k2='CASH IN FROM THE BUSINESS', s='AFTER PAYING RUNNING COSTS', pos='bl', c='cyan', size=230),
         S('v5_p42_04', 'push', at='Profit also takes off'), label('PROFIT ALSO TAKES OFF WEAR ON EQUIPMENT', pos='tl', c='cyan', size=48),
         S('v5_p42_05', 'pull', at='while cash includes money'), label('CASH INCLUDES MONEY PAID UP FRONT', pos='bl', c='cyan', size=52),
         D('navy', at='Even so'), split(half('$9.6B', 'CASH FROM THE BUSINESS', 'cyan', tone='teal', size=200), half('$19.6B', 'SPENT ON BUILDING', 'orange', tone='ember', size=200), base=420),
         label('ABOUT $10 BILLION SHORT', 'JULY TO SEPTEMBER 2026, ' + ARITH, pos='bc', c='red', size=58, at='about 10 billion dollars short'), src(SRC_10Q, top=1)]
P[43] = [S('v5_p43_01', 'push'), big('THE PILE WAS SHRINKING', pos='tl', size=130), src('Source: SpaceX 10-Qs for Q2 and Q3 2026', top=None),
         S('v5_p43_02', 'panL', at='Together'), label('CASH + MONEY LENT TO GOVERNMENTS', pos='tl', c='yellow', size=52),
         S('v5_p43_03', 'push', at='fell by about as much'), big('$100.0B &rarr; $89.9B', '30 JUNE TO 30 SEPTEMBER 2026', k2='THE PILE', pos='bl', size=150, c='yellow'), src('Source: 10-Qs, Note 7; our sum', top=1),
         S('v5_p43_04', 'pull', at='in just three months'), big('DOWN $10.15 BILLION', 'ABOUT THE SAME SIZE AS THE GAP', pos='bl', size=130, c='red'), src('Source: 10-Qs for Q2 and Q3 2026; our sum', top=1)]
P[44] = [S('v5_p44_01', 'push'), big('BUILDING, AGAINST SALES', k2='THIRD QUARTER 2026', pos='bl', size=120), src(SRC_Q3 + '; ' + ARITH, top=1),
         S('v5_p44_02', 'panR', at='For every dollar of AI sales'), big('AI: $2.18', 'SPENT ON BUILDING FOR EVERY $1 OF SALES', pos='bl', size=220, c='pink'),
         S('v5_p44_03', 'push', at='For the rockets'), big('ROCKETS: 91 CENTS', 'FOR EVERY $1 OF SALES', pos='tl', size=140, c='orange'),
         S('v5_p44_04', 'pull', at='and for Starlink'), big('STARLINK: 29 CENTS', 'FOR EVERY $1 OF SALES', pos='bl', size=140, c='cyan'),
         D('plum', at='AI took most'), units([dict(n=3, lit=2.18, cols=3, c='pink', value='$2.18', label='AI'), dict(n=1, lit=0.91, cols=1, c='orange', value='$0.91', label='ROCKETS', delay=0.3), dict(n=1, lit=0.29, cols=1, c='cyan', value='$0.29', label='STARLINK', delay=0.5)], shape='coin', y=250, hh=300, vsize=150), label('BUILDING SPENT PER $1 OF SALES', 'AI TOOK MOST OF THE BUILDING MONEY', pos='bc', c='pink', size=50), src(SRC_Q3 + '; ' + ARITH, top=1)]
P[45] = [S('v5_p45_02', 'push'), big('NOT A ONE-OFF', k2='JANUARY TO SEPTEMBER 2026', pos='tl', size=150), src(SRC_10Q + '; our sums', top=1),
         S('v5_p45_01', 'panR', at='sales almost doubled'), big('SALES ALMOST DOUBLED', k2='AGAINST A YEAR EARLIER', pos='bl', size=120, c='cyan'),
         S('v5_p45_03', 'push', at='to 27.1 billion'), count(27.1, dec=1, pre='$', suf='BILLION', k2='SALES, JAN-SEPT 2026', pos='bl', c='cyan', size=230),
         S('v5_p45_04', 'pull', at='Spending on building'), big('BUILDING MORE THAN TRIPLED', pos='tl', size=110, c='orange', w=1500),
         D('ember', at='more than tripled'), cols([['SALES 9M 2025', 13.7, '$13.7B', 'cyan', 0.0], ['SALES 9M 2026', 27.1, '$27.1B', 'cyan', 0.25], ['BUILDING 9M 2025', 13.8, '$13.8B', 'orange', 0.55], ['BUILDING 9M 2026', 48.1, '$48.1B', 'red', 0.8]], iw=280, gap=110, H=540, base=880, max=48.1, vsize=88), label('THE GAP WAS GETTING WIDER', pos='tl', c='orange', size=54, at='The gap was getting wider'), src(SRC_10Q + '; to scale', top=1)]
P[46] = [S('v5_p46_01', 'panR'), big('BACKLOG', 'WORK SIGNED BY CUSTOMERS, NOT YET DONE', pos='bl', size=220), src(SRC_Q3 + '; 10-Q; 424B4', top=1),
         S('v5_p46_02', 'push', at='Customers have signed up'), label('SIGNED, SOMETIMES ALREADY PAID, NOT YET DONE', pos='tl', c='yellow', size=50),
         S('v5_p46_03', 'push', at='At the end of 2025'), big('$28.4 BILLION', 'BACKLOG, END OF 2025', pos='tl', size=180, c='orange'),
         D('indigo', at='Nine months later'), stacks([dict(v=28.4, txt='$28.4B', label='31 DEC 2025', c='orange', delay=0.0), dict(v=63.0, txt='$63.0B', label='30 SEP 2026', c='lime', delay=0.4)], shape='container', H=540, base=880, iw=400, gap=300), src(SRC_Q3 + '; to scale', top=1),
         S('v5_p46_04', 'up', at='and SpaceX expects about two thirds'), big('ABOUT TWO THIRDS', 'EXPECTED AS SALES WITHIN A YEAR', pos='bl', size=150, c='cyan'), src(SRC_Q3),
         S('v5_p46_05', 'pull', at='One of the new orders'), big('A NEW ORDER: CARGO TO THE MOON', 'TO BE LANDED WITH STARSHIP', pos='bl', size=96, c='yellow', w=1500), plan('ORDER', x=1500, y=120)]
P[47] = [S('v5_p47_02', 'push'), big('THAT ROCKET IS STILL NEW', pos='tl', size=120), src(SRC_Q3 + '; 424B4', top=1), illus(),
         S('v5_p47_01', 'panL', at='Starship reached orbit'), big('FIRST TIME IN ORBIT', 'STARSHIP, THIRD QUARTER OF 2026', pos='bl', size=130, c='cyan'), illus(),
         S('v5_p47_03', 'still', at='carrying 26 Starlink'), call(960, 420, 1330, 300, '26', 'STARLINK SATELLITES OF A NEW GENERATION', c='yellow', size=200, w=520), illus(), src(SRC_Q3),
         S('v5_p47_04', 'push', at='SpaceX says it was also'), quote('our first revenue-generating Starship mission', 'SPACEX, Q3 2026 RESULTS RELEASE', pos='l', c='lime', size=80, w=1000)]
P[48] = [S('nasa_iss065e027390', 'panR'), big('HUGE PLANS', k2='THEY RIDE ON STARSHIP', pos='bl', size=170), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('nasa_iss070e129384', 'push', at='Thousands of flights'), big('THOUSANDS OF FLIGHTS A YEAR', k2='THE PLAN', pos='bl', size=100, c='yellow', w=1500), label('NASA PHOTO', pos='tr', c='cyan', size=30), plan(x=1500, y=130),
         S('v5_p48_03', 'push', at='a new spaceport in Louisiana'), label('A NEW SPACEPORT IN LOUISIANA', 'A PLAN', pos='tl', c='cyan', size=60), src(SRC_Q3 + '; 424B4'),
         S('v5g_p48_map', 'still', at='with the first launch'), pin(881, 600, 'LOUISIANA', 'FIRST LAUNCH TARGETED: 2029', side='r', c='pink'), plan(x=1500, y=120), src('Source: SpaceX Q3 2026 release. Map: Natural Earth'),
         S('v5_p48_04', 'panL', at='Starlink, meanwhile'), label('MORE OF THE NEW STARLINK SATELLITES', pos='bl', c='lime', size=52),
         S('v5_p48_05', 'push', at='those new satellites'), big('THE NEW GENERATION', pos='tl', size=110, c='cyan'),
         S('v5_p48_06', 'pull', at='and the ground stations'), big('AND GROUND STATIONS', 'THAT TALK TO THEM', pos='bl', size=130, c='lime'), illus()]
P[49] = [S('v5_p49_01', 'push'), big('THE BIGGEST BILL: AI', k2='WHAT IS BEING BUILT', pos='bl', size=140, c='pink'), src(SRC_Q3 + '; 424B4', top=1),
         S('v5_p49_02', 'panR', at='Think of data centres'), big('CHIPS', 'DATA CENTRES FULL OF THEM', pos='tl', size=190, c='cyan'),
         S('v5_p49_03', 'push', at='measured by the electricity'), big('MEASURED IN ELECTRICITY', pos='tl', size=104, c='yellow', w=1500),
         D('navy', at="SpaceX's computing capacity"), gauge(1.7, 2.0, '1.7 GW', kind='meter', label='COMPUTING POWER, 30 SEPTEMBER 2026', c='pink', marks=[[0.6, '0.6 GW A YEAR EARLIER', 'white', 0.9]], R=470, cy=730, run=2.2), label('NEARLY TRIPLED IN A YEAR', pos='tl', c='pink', size=48), src(SRC_Q3),
         S('v5_p49_04', 'pull', at='An investment vehicle'), label('AN ENTITY MANAGED BY APOLLO GLOBAL MANAGEMENT', 'AN INVESTMENT FIRM', pos='tl', c='cyan', size=46), src('Source: SpaceX 8-K, 1 Dec 2026'),
         S('v5_p49_05', 'push', at='has agreed to buy'), big('UP TO $51.3 BILLION', 'OF AI EQUIPMENT, FOR SPACEX', k2='IT HAS AGREED TO BUY', pos='bl', size=130, c='lime'), src('Source: SpaceX 8-K, 1 Dec 2026', top=1),
         S('v5_p49_06', 'panL', at='SpaceX will rent it'), big('SPACEX RENTS IT', 'OVER ABOUT FIVE YEARS, NOT ALL PAID AT ONCE', pos='bl', size=150, c='yellow'), src('Source: SpaceX 8-K, 1 Dec 2026', top=1),
         S('v5_p49_09', 'push', at='Two other plans'), big('TWO PLANS, LESS CERTAIN', pos='tl', size=110, w=1500), plan(x=1520, y=140),
         S('v5_p49_10', 'panR', at='One is Terafab'), big('TERAFAB', 'A CHIP PROJECT WITH TESLA AND INTEL', pos='bl', size=190, c='cyan'), src(SRC_424),
         S('v5_p49_11', 'push', at='whose first phase'), big('MORE THAN $16.8 BILLION', 'TERAFAB FIRST PHASE, PUT BY TEXAS', pos='tl', size=110, c='orange', w=1500), plan('STILL A PLAN', x=1300, y=720), src("Source: Texas Governor's release, 6 Aug 2026"),
         S('v5_musk3', 'push', at='Musk called it'), quote('the most epic chip-building effort', "ELON MUSK, TEXAS GOVERNOR'S RELEASE, 6 AUG 2026", pos='l', c='orange', size=74, w=820), illus('PAINTED PORTRAIT'),
         S('v5_p49_12', 'up', at="but SpaceX's own prospectus"), quote('may not be successful', 'THE PROSPECTUS WARNED, JUNE 2026', pos='bl', c='red', size=100, w=1100),
         S('v5_p49_08', 'pull', at='The other is to put'), big('AI COMPUTERS IN ORBIT', 'A PLAN', pos='bl', size=120, c='cyan'), plan(x=1500, y=120), illus(),
         D('indigo', at="In SpaceX's words"),
         quote('We expect to begin deploying our orbital AI compute satellites as early as 2028', "SPACEX'S OWN WORDS, PROSPECTUS", pos='c', c='cyan', size=72, w=1500, run=3.5), src(SRC_424)]
P[50] = [S('v5_p50_01', 'push'), big('GOOD NEWS, TOO', k2='IN THE SAME FILINGS', pos='tl', size=150, c='lime'), src(SRC_Q3 + '; 10-Q', top=1),
         S('v5_p50_02', 'panR', at="Starlink's operating profit"), big('ABOUT DOUBLE', "STARLINK'S OPERATING PROFIT, AGAINST A YEAR EARLIER", k2=ARITH, pos='bl', size=170, c='cyan'),
         S('v5_p50_03', 'push', at='And in that quarter'), big('AI MADE AN OPERATING PROFIT', k2='Q3 2026, ON ITS OWN', pos='tl', size=104, c='pink', w=1500),
         S('v5_p50_04', 'push', at='The biggest spender'), big('FOR ONE QUARTER', 'THE BIGGEST SPENDER COVERED ITS RUNNING COSTS', pos='bl', size=140, c='yellow'),
         D('forest', at='covered its own running costs'), cols([['STARLINK Q3 2025', 1.2, '$1.2B', 'cyan', 0.0], ['STARLINK Q3 2026', 2.4, '$2.4B', 'lime', 0.3], ['AI Q3 2026', 0.431, '+$431M', 'pink', 0.7]], iw=320, gap=210, H=540, base=860, max=2.4, vsize=110), label('OPERATING PROFIT, JULY TO SEPTEMBER', pos='tl', c='lime', size=48), src(SRC_Q3 + '; to scale', top=1)]
P[51] = [S('v5_p51_01', 'up'), big('WHAT COULD GO WRONG', k2='THE FILINGS SET IT OUT', pos='tl', size=130, c='orange'), src(SRC_10Q + ', Concentration of risk', top=1),
         S('v5_p51_02', 'panR', at='A single customer'), big('ONE CUSTOMER: 34.5%', "OF SPACEX'S SALES, JULY TO SEPTEMBER 2026", k2='OF THE AI BUSINESS', pos='bl', size=130, c='yellow'),
         S('nasa_iss063e025381', 'push', at="The filing doesn't name it"), big('NOT NAMED', 'THE FILING DOES NOT NAME IT', pos='bl', size=190, c='red'), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5_p51_04', 'pull', at='But if that one customer'), big('IF IT LEFT', 'ABOUT A THIRD OF SALES WOULD GO WITH IT', pos='tl', size=170, c='orange'),
         D('wine', at='about a third'), units([dict(n=100, lit=34.5, cols=10, c='orange', value='34.5%', label='ONE UNNAMED CUSTOMER')], shape='dot', x=560, w=800, y=170, hh=540, vsize=140), label('ALL OTHER SALES: 65.5%', ARITH, pos='l', c='white', size=44), src(SRC_10Q)]
P[52] = [S('v5_musk4', 'push'), big('MUSK IS ON THAT LIST', pos='bl', size=100, w=1000, c='orange'), illus('PAINTED PORTRAIT'), src(SRC_424 + ', cover page and Risk Factors', top=1),
         S('v5_p52_02', 'panL', at='Once the shares were sold'), big('ABOUT 82%', "OF SHAREHOLDER VOTES: MUSK'S, AFTER THE SHARE SALE", pos='bl', size=240, c='yellow'), src(SRC_424),
         S('v5_p52_03', 'push', at='enough to decide them'), big('ENOUGH TO DECIDE THEM ON HIS OWN', pos='tl', size=100, c='cyan', w=1500),
         S('v5_p52_04', 'push', at='Elsewhere'), big('DEPENDENCE ON HIM', 'SPACEX NAMES IT AS A RISK', pos='tl', size=130, c='red')]
P[53] = [S('v5_p53_01', 'panR'), big('NOT EVERY NUMBER IS GOING UP', pos='tl', size=104, w=1500), src(SRC_Q3 + '; 10-Q', top=None),
         D('slate', at='Launches fell'), split(half('35', 'LAUNCHES, Q3 2026', 'orange', tone='ember', size=300), half('44', 'LAUNCHES, Q3 2025', 'cyan', tone='teal', size=300), base=360, db=1.0), src(SRC_Q3, top=1),
         S('v5_p53_02', 'push', at='Starlink kept adding'), big('MORE CONSUMER SUBSCRIBERS', pos='bl', size=104, c='lime', w=1500),
         S('v5_p53_03', 'pull', at='but each one paid less'), big('EACH PAID LESS ON AVERAGE', pos='tl', size=104, c='orange', w=1500),
         S('v5_p53_04', 'panL', at='less on average'), label('A MONTH, PER CONSUMER SUBSCRIBER', pos='tl', c='cyan', size=46), big('$83 &rarr; $69', 'Q3 2025 TO Q3 2026', pos='bc', size=200, c='yellow'),
         S('v5_p53_05', 'push', at='than a year before'), label('$66 IN Q2 2026, $69 IN Q3 2026', pos='bl', c='yellow', size=52)]
P[54] = [S('v5_p54_02', 'push'), big('JOINING WITH TESLA?', k2='FOR A FEW WEEKS', pos='tl', size=130), src(SRC_10Q + ", MD&A", top=1),
         S('v5_p54_01', 'panR', at='the electric-car maker'), label('TESLA: ELECTRIC CARS', 'MUSK IS ALSO ITS CHIEF EXECUTIVE', pos='bl', c='red', size=56),
         S('v5_p54_03', 'push', at='Word came on'), ribbon([['20 OCT 2026', 'SPECIAL COMMITTEE ANNOUNCED'], ['?', 'A COMBINATION']], on=0, scrim='b'),
         S('v5_p54_04', 'pull', at='special committee'), big('A SPECIAL COMMITTEE', 'TO LOOK AT COMBINING THE TWO', pos='tl', size=130, c='cyan'),
         S('v5_musk5', 'push', at='combining the two'), label('ELON MUSK RUNS BOTH', pos='br', c='yellow', size=60), illus('PAINTED PORTRAIT')]
P[55] = [S('v5_p55_01', 'push'), big('NOTHING CAME OF IT', k2='7 DECEMBER 2026', pos='bl', size=150, c='orange'), src('Source: SpaceX 8-K, 7 Dec 2026', top=1),
         S('v5_p55_02', 'panL', at='SpaceX said the two sides'), quote('unable to reach agreement on price and other terms', 'SPACEX, 8-K FILING, 7 DECEMBER 2026', pos='l', c='yellow', size=72, w=900),
         S('v5_p55_03', 'push', at='It would carry on'), big('A SEPARATE COMPANY', 'SPACEX CARRIES ON ALONE', pos='tl', size=130, c='cyan'),
         S('v5_p55_04', 'pull', at='as a separate company'), big('COMMITTEE DISSOLVED', '7 DECEMBER 2026', pos='bl', size=130, c='red')]
P[56] = [S('v5_p56_01', 'push'), big('TWO BIG QUESTIONS', k2='THE FILINGS LEAVE OPEN', pos='tl', size=150), src(SRC_10Q + '; 424B4', top=None),
         S('v5_p56_02', 'push', at='Who is that one customer'), big('WHO IS THAT ONE CUSTOMER?', k2='QUESTION 1', pos='bl', size=110, c='cyan', w=1600),
         S('v5_p56_03', 'panR', at='How will the share-sale money'), big('HOW WILL THE MONEY BE SPLIT?', k2='QUESTION 2', pos='tl', size=104, c='orange', w=1600),
         S('v5_p56_04', 'push', at='between AI'), big('AI, LAUNCH, SATELLITES', 'THE SHARE-SALE MONEY', pos='bl', size=120, c='yellow')]
P[57] = [S('v5_p57_01', 'push'), big('SO WHO HAS PAID FOR SPACEX?', pos='tl', size=110, w=1500), src('Source: SEC filing index; NASA SP-2014-617; Q3 2026 release; 10-Qs', top=None),
         S('v5_p57_02', 'panR', at='First it was its founder'), big('ITS FOUNDER AND PRIVATE INVESTORS', k2='FIRST', pos='bl', size=96, c='yellow', w=1600),
         S('nasa_ksc_20180206_ph_kls02_0042', 'push', at='Next came NASA'), big('NASA', 'MILESTONE BY MILESTONE, THEN DELIVERY BY DELIVERY', k2='NEXT', pos='tl', size=190, c='cyan'), label('NASA PHOTO, 2018', pos='bl', c='cyan', size=30),
         S('nasa_iss067e014471', 'push', at='After that came'), big('MILLIONS PAYING FOR STARLINK', pos='bl', size=104, c='lime', w=1600), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('nasa_ksc_20230314_ph_kno07_0013', 'up', at='Since June 2026', oy=40), big('SHARE AND BOND BUYERS', 'SINCE JUNE 2026', pos='bl', size=120, c='orange'), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5_p57_06', 'push', at='Most of what it is building'), big('MOSTLY FOR AI: 84%', 'OF BUILDING SPEND, THIRD QUARTER 2026', pos='bl', size=130, c='pink'), src(SRC_Q3 + '; ' + ARITH, top=1),
         S('v5_p57_07', 'pull', at='and all that building now'), big('BUILDING COSTS MORE THAN THE BUSINESS BRINGS IN', pos='tl', size=88, c='red', w=1500),
         D('navy', at='On our reading'), cols([['SPENT ON BUILDING', 19.6, '$19.6B', 'orange', 0.0], ['CASH FROM THE BUSINESS', 9.6, '$9.6B', 'cyan', 0.3]], iw=360, gap=300, H=500, base=850, vsize=120), label('OUR READING: THE NEW MONEY PAYS THE DIFFERENCE', 'GAP ABOUT $10B, JULY TO SEPTEMBER 2026', pos='tc', c='yellow', size=44), src(SRC_10Q + '; to scale')]
P[58] = [S('v5_p58_01', 'push'), big('THREE THINGS TO WATCH', pos='tl', size=120), src(SRC_Q3, top=None),
         S('v5_p58_02', 'push', at="SpaceX's next quarterly"), big('NEXT QUARTERLY RESULTS', 'DATE NOT YET ANNOUNCED', k2='1', pos='bl', size=110, c='cyan', w=1500),
         S('nasa_iss067e302248', 'panR', at='will show whether'), big('IS THE PILE STILL SHRINKING?', pos='bl', size=110, c='yellow', w=1600), label('NASA PHOTO', pos='tr', c='cyan', size=30)]
P[59] = [S('v5_musk6', 'push'), ribbon([['JUNE 2026', 'SHARE SALE'], ['12 JUNE 2027', 'LOCK-UP ENDS']], on=1, scrim='b', big=80), illus('PAINTED PORTRAIT'), src(SRC_424 + ', Shares Eligible for Future Sale', top=1),
         S('v5_p59_02', 'push', at="the agreement that has kept"), big('THE LOCK-UP', "AN AGREEMENT THAT KEEPS MUSK'S SHARES FROM BEING SOLD", k2='2', pos='tl', size=140),
         S('v5_p59_03', 'pull', at='After that'), big('FREE TO SELL SOME', 'AFTER 12 JUNE 2027', pos='tl', size=130, c='lime'),
         S('v5_p59_04', 'push', at='though that money'), big('THAT MONEY GOES TO HIM', 'NOT TO SPACEX', pos='bl', size=110, c='orange', w=1500)]
P[60] = [S('v5_p60_01', 'up'), big('TWO AIRWAVE PURCHASES', k2='3: DURING 2027', pos='tl', size=110, w=1100), src(SRC_Q3 + '; 10-Q', top=None),
         S('v5_p60_02', 'push', at='the radio frequencies'), big('AIRWAVES', 'RADIO FREQUENCIES TO REACH ORDINARY PHONES', pos='bl', size=190, c='cyan'),
         S('v5_p60_03', 'panR', at='One will be paid for'), big('PAID MOSTLY IN NEW SHARES', k2='ONE OF THE TWO', pos='tl', size=104, c='yellow', w=1500),
         S('v5_p60_04', 'push', at='rather than cash', ox=60), label('SPACEX SHARES, NOT CASH', pos='bl', c='yellow', size=60),
         S('v5g_p60_map', 'still', at='Once again'), pin(960, 600, '2027', 'TWO AIRWAVE PURCHASES PLANNED', side='r', c='cyan'), label('ITS SHARES WOULD BE PAYING FOR THE NEXT STEP', pos='bc', c='lime', size=50), src('Source: 10-Q Q3 2026. Map: Natural Earth')]
P[61] = [S('v5_p61_01', 'push'), big('EVERY FIGURE: A DATED SOURCE', k2='SHOWN ON SCREEN', pos='bl', size=110, w=1500),
         S('v5_p61_02', 'push', at="most of them SpaceX's own filings"), big("MOSTLY SPACEX'S OWN FILINGS", pos='tl', size=104, c='cyan', w=1500),
         S('nasa_iss023e058455', 'panR', at='This video is for education'), big('FOR EDUCATION ONLY', 'NOT INVESTMENT ADVICE', pos='bl', size=150, c='yellow'), label('NASA PHOTO', pos='tr', c='cyan', size=30),
         S('v5_p61_04', 'pull', at='Who do you think'), K('end', t="WHO WILL PAY FOR SPACEX'S NEXT STEP?", s='THANKS FOR WATCHING', scrim='all', size=130)]

# ---------------- the steps-per-sentence form that the checks and the engine read ----------------
def _sentences():
    rows = json.load(open(HERE.parent / 'voice/lines.json'))
    out = {}
    for r in rows: out.setdefault(r['p'], []).append(r['text'])
    return out
_S = _sentences()
def _steps(p, items):
    text = ' '.join(_S[p]); low = text.lower(); ends = []; n = 0
    for s in _S[p]: n += len(s) + 1; ends.append(n)
    steps = [[] for _ in _S[p]]; pos = 0; cur = 0
    for o in items:
        if o.get('at'):
            i = low.find(o['at'].lower(), pos)
            if i < 0: i = low.find(o['at'].lower())
            if i < 0: raise ValueError(f'spec: paragraph {p}: the words "{o["at"]}" are not in the script')
            pos = i; cur = next(k for k, e in enumerate(ends) if i < e)
        steps[cur].append(o)
    return steps
SPEC = [dict(bg='paper', p=p, items=P[p], steps=_steps(p, P[p])) for p in sorted(P) if p >= HOOK_PARAGRAPHS]
HOOK = [dict(bg='paper', p=p, items=P[p], steps=_steps(p, P[p])) for p in sorted(P) if p < HOOK_PARAGRAPHS]
