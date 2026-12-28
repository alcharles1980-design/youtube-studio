# SpaceX v5 screen plan (render-engineer, 28 Dec 2026). Script draft 5d. The cuts come from the art-director's PHRASE plan (visuals/imagery_plan.json: one step
# per phrase, 'words' = the words the picture is cut on, hard); this file turns each step into page items. Albert, 28 Dec: relevant pictures, punchy cuts, no
# constant push or pan, at most one short line on a picture. Every number and word on screen is the script's or the ledger's. Page: visuals/v5/page.html.
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
BUILDER = 'visuals/v5/build.py'      # pipeline/render/engine/build.py hands the body page to this file
HOOK_PARAGRAPHS = 4

def _d(k, **kw): return dict(k=k, **{n: v for n, v in kw.items() if v is not None})
def S(img, mv='pop', **kw): return _d('bgm', img=img, mv=mv, **kw)
def D(tone, **kw): return _d('scene', tone=tone, **kw)
def big(t, s=None, pos='c', c='yellow', **kw): return _d('big', t=t, s=s, pos=pos, c=c, **kw)
def label(t, s=None, pos='bl', c='yellow', size=60, **kw): return _d('label', t=t, s=s, pos=pos, c=c, size=size, **kw)
def src(t, **kw): return _d('src', t=t, **kw)
def illus(t=None): return _d('illus', t=t)
def count(to, **kw): kw.setdefault('pos', 'c'); return _d('count', to=to, **kw)
def cols(items, **kw): return _d('cols', items=items, **kw)
def stacks(items, **kw): return _d('stacks', items=items, **kw)
def units(groups, **kw): return _d('units', groups=groups, **kw)
def gauge(v, max_, txt, **kw): return _d('gauge', v=v, max=max_, txt=txt, **kw)
def pin(px, py, t, s=None, **kw): return _d('pin', px=px, py=py, t=t, s=s, **kw)
def half(t, s, c, tone, size=200): return dict(t=t, s=s, c=c, tone=tone, size=size)
def split(a, b, **kw): return _d('split', a=a, b=b, **kw)
def K(k, **kw): return _d(k, **kw)

FAA_2Q = 'Source: FAA launch reports: 2Q 2006'
P424_B = 'Source: SpaceX prospectus (424B4), 11 Jun 2026'
Q3 = 'Source: SpaceX Q3 2026 results release, 20 Oct 2026'
P424 = 'Source: SpaceX prospectus (424B4), 11 Jun 2026'
Q10 = 'Source: SpaceX 10-Q, Q3 2026'
NASA = 'Source: NASA SP-2014-617'
FAA = 'Source: FAA launch reports'
OUR = 'OUR ARITHMETIC'
SRC = {0: Q3, 1: FAA, 4: P424, 5: Q3 + '; ' + OUR, 6: P424, 7: 'Source: SEC EDGAR, SpaceX filing index', 8: FAA + ': 2Q 2006', 9: NASA, 10: NASA, 11: NASA + '; ' + OUR,
       12: NASA + ', chapter 5', 13: FAA + ': 2Q 2007; ' + P424, 14: NASA + '; FAA 2008 Year in Review', 15: 'Source: FAA 2008 Year in Review', 16: NASA, 17: NASA + ', chapter 6',
       18: NASA, 19: P424, 20: P424 + ', Summary', 21: P424, 22: P424, 23: P424, 24: P424, 25: P424 + '; ' + OUR, 26: P424, 27: P424 + ", SpaceX's own count", 28: P424 + '; ' + OUR,
       29: P424, 30: P424, 31: P424 + ', Note 1', 32: P424 + ', Basis of Presentation', 33: P424 + '; ' + OUR, 34: P424, 35: P424 + '; 8-K, 15 Jun 2026',
       36: P424 + ', Use of Proceeds', 37: 'Source: SpaceX 8-Ks of 23 and 26 Jun 2026; 10-Q Q2 2026', 38: Q3 + '; 10-Q', 39: Q3 + '; 10-Q Q3 2026', 40: Q3 + '; ' + OUR,
       41: Q10 + '; 424B4', 42: Q10 + '; ' + OUR, 43: 'Source: SpaceX 10-Qs, Q2 and Q3 2026; ' + OUR, 44: Q3 + '; ' + OUR, 45: Q10 + '; ' + OUR, 46: Q3 + '; 10-Q; 424B4', 47: Q3 + '; 424B4',
       48: Q3 + '; 424B4', 49: Q3 + '; 424B4; 8-K, 1 Dec 2026', 50: Q3 + '; 10-Q', 51: Q10 + ', Concentration of risk', 52: P424, 53: Q3 + '; 10-Q', 54: Q10 + ', MD&A',
       55: 'Source: SpaceX 8-K, 7 Dec 2026', 56: Q10 + '; 424B4', 57: 'Source: SEC filing index; NASA SP-2014-617; Q3 2026 release; 10-Qs', 58: Q3, 59: P424, 60: Q3 + '; 10-Q'}
TONES = ['navy', 'teal', 'plum', 'ember', 'forest', 'indigo', 'wine', 'slate']
INK = ['yellow', 'cyan', 'lime', 'orange', 'pink']

def _rock(n, cols_, lit, c, value, lab): return units([dict(n=n, lit=lit, cols=cols_, c=c, value=value, label=lab)], shape='coin', x=420, w=1080, y=230, hh=420, vsize=170)
# ---- the drawn graphics: true to scale, from the ledger's numbers ----
G = {
 'v5g_p00_chart': [cols([['SPENT ON BUILDING', 19.6, '$19.6B', 'orange', 0.0], ['OF SALES', 14.6, '$14.6B', 'yellow', 0.25]], iw=340, gap=260, H=520, base=840, vsize=130)],
 'v5g_p04_chart': [units([dict(n=1, lit=1, cols=1, c='orange', value='ROCKETS', label='1'), dict(n=1, lit=1, cols=1, c='cyan', value='STARLINK', label='2', delay=0.15), dict(n=1, lit=1, cols=1, c='pink', value='AI', label='3', delay=0.3)], shape='block', y=270, hh=300, vsize=130)],
 'v5g_p04_document': [units([dict(n=1, lit=1, cols=1, c='orange', value='?', label='ROCKETS'), dict(n=1, lit=1, cols=1, c='cyan', value='?', label='STARLINK', delay=0.15), dict(n=1, lit=1, cols=1, c='pink', value='?', label='AI', delay=0.3)], shape='coin', y=270, hh=300, vsize=170)],
 'v5g_p05_chart': [units([dict(n=8, lit=1, cols=4, c='orange', value='?', label='ROCKETS'), dict(n=8, lit=3, cols=4, c='cyan', value='?', label='STARLINK', delay=0.15), dict(n=8, lit=4, cols=4, c='pink', value='?', label='AI', delay=0.3)], y=250, vsize=110)],
 'v5g_p05_c01': [_rock(8, 4, 1, 'orange', '1 IN 8', 'ROCKETS')],
 'v5g_p05_c02': [_rock(12, 4, 4.3, 'cyan', 'MORE THAN 1/3', 'STARLINK')],
 'v5g_p05_c03': [_rock(8, 4, 4, 'pink', 'ABOUT HALF', 'AI: THE BIGGEST SELLER')],
 'v5g_p07_document': [K('filing', head='SEC EDGAR: SPACEX FILING INDEX', words='Space Exploration Technologies &nbsp;&bull;&nbsp; August 2002', hl=['August 2002'], c='cyan', size=92)],
 'v5g_p11_chart': [stacks([dict(v=396, txt='$396M', label='NASA', c='cyan'), dict(v=454, txt='$454M', label='SPACEX: 53%', c='orange', delay=0.3)], shape='container', H=500, base=860, iw=380, gap=300)],
 'v5g_p13_chart': [big('THE ROCKETS KEPT FAILING', pos='c', size=170, c='red')],
 'v5g_p14_rocket': [K('climb', c='orange'), big('THE FOURTH TRY', k2='FALCON 1', pos='tl', size=160)],
 'v5g_p17_chart': [units([dict(n=12, lit=12, cols=6, c='yellow', value='$1.6 BILLION', label='12 CARGO FLIGHTS')], shape='crate', x=260, w=1400, y=200, hh=480, vsize=170)],
 'v5g_p21_chart': [K('tally', n=34, x=830, y=300, c='yellow', s2=72, cols=4), count(34, k2='ONE BOOSTER', s='REFLIGHTS', c='yellow', pos='l', size=260, run=0.6)],
 'v5g_p25_chart': [stacks([dict(v=3.9, txt='$3.9B', label='2023', c='orange'), dict(v=7.6, txt='$7.6B', label='2024', c='yellow', delay=0.15), dict(v=11.4, txt='$11.4B', label='2025', c='lime', delay=0.3)], shape='coin', H=560, base=900, iw=300, gap=240)],
 'v5g_p26_chart': [cols([['STARLINK PROFIT, 2025', 4.4, '$4.4B', 'lime', 0.0], ['ALL ROCKET SALES, 2025', 4.1, '$4.1B', 'orange', 0.2]], iw=360, gap=300, H=540, base=870, vsize=120)],
 'v5g_p28_chart': [cols([['STARSHIP RESEARCH, 2025', 3.0, '$3.0B', 'orange', 0.0], ['ALL ROCKET SALES, 2025', 4.1, '$4.1B', 'cyan', 0.2]], iw=360, gap=300, H=520, base=860, vsize=130)],
 'v5g_p29_chart': [split(half('+$4.4B', 'STARLINK, 2025', 'lime', 'forest', 190), half('-$657M', 'ROCKETS, 2025: LOSING MONEY', 'red', 'wine', 190), base=420, db=0.25)],
 'v5g_p33_chart': [K('line', items=[['SALES 2023', 10.4, '$10.4B'], ['SALES 2024', 14.0, '$14.0B'], ['SALES 2025', 18.7, '$18.7B']], c='orange', H=480, base=840, x0=360, x1=1560, max=20)],
 'v5g_p34_chart': [gauge(6.4, 6.4, '-$6.4B', label='AI, OPERATING LOSS, 2025', x=700, y=170, w=380, h=720, c='red', tx=1190, ty=420, tw=640, vsize=200, run=0.6)],
 'v5g_p35_chart': [count(85.7, dec=1, pre='$', suf='BILLION', k2='NEW CASH, AFTER COSTS', s='15 JUNE 2026', c='lime', size=300, run=0.5)],
 'v5g_p37_document': [count(25, pre='$', suf='BILLION', k2='BONDS BOUGHT BY INVESTORS', s='A LOAN, PAID BACK LATER WITH INTEREST', c='cyan', size=300, run=0.5)],
 'v5g_p37_chart': [gauge(100, 110, '~$100B', label='CASH + MONEY LENT TO GOVERNMENTS', x=760, y=170, w=400, h=720, c='yellow', marks=[[93.5, 'CASH: $93.5B', 'cyan', 0.6]], tx=110, ty=330, tw=560, vsize=180, mw=640, run=0.8)],
 'v5g_p38_chart': [cols([['JUL-SEP 2025', 5.6, '$5.6B', 'cyan', 0.0], ['JUL-SEP 2026', 14.6, '$14.6B', 'lime', 0.25]], iw=360, gap=300, H=540, base=870, vsize=130)],
 'v5g_p40_chart': [stacks([dict(v=5.2, txt='+$5.2B', label='STARLINK', c='lime'), dict(v=1.2, txt='-$1.2B', label='ROCKETS: LOSS', c='red', delay=0.2), dict(v=3.3, txt='-$3.3B', label='AI: LOSS', c='pink', delay=0.4)], shape='block', H=520, base=880, iw=300, gap=230)],
 'v5g_p42_chart': [count(19.6, dec=1, pre='$', suf='BILLION', s='SPENT ON BUILDING', c='orange', size=340, run=0.5)],
 'v5g_p44_chart': [units([dict(n=3, lit=2.18, cols=3, c='pink', value='$2.18', label='AI'), dict(n=1, lit=0.91, cols=1, c='orange', value='$0.91', label='ROCKETS', delay=0.2), dict(n=1, lit=0.29, cols=1, c='cyan', value='$0.29', label='STARLINK', delay=0.4)], shape='coin', y=250, hh=300, vsize=150)],
 'v5g_p45_chart': [cols([['SALES 9M 2025', 13.7, '$13.7B', 'cyan', 0.0], ['SALES 9M 2026', 27.1, '$27.1B', 'cyan', 0.2]], iw=360, gap=300, H=540, base=880, max=27.1, vsize=130)],
 'v5g_p45_c04': [cols([['SALES 9M 2025', 13.7, '$13.7B', 'cyan', 0.0], ['SALES 9M 2026', 27.1, '$27.1B', 'cyan', 0.1], ['BUILDING 9M 2025', 13.8, '$13.8B', 'orange', 0.2], ['BUILDING 9M 2026', 48.1, '$48.1B', 'red', 0.3]], iw=280, gap=110, H=540, base=880, max=48.1, vsize=88)],
 'v5g_p46_chart': [stacks([dict(v=28.4, txt='$28.4B', label='31 DEC 2025', c='orange')], shape='container', H=250, base=860, iw=420, gap=300)],
 'v5g_p47_starship': [K('deploy', n=26, c='yellow'), label('26 SATELLITES. DRAWING, NOT TO SCALE', pos='bc', size=44)],
 'v5g_p49_chart': [gauge(1.7, 2.0, '1.7 GW', kind='meter', label='COMPUTING POWER, 30 SEPTEMBER 2026', c='pink', marks=[[0.6, '0.6 GW A YEAR EARLIER', 'white', 0.4]], R=470, cy=730, run=0.8)],
 'v5g_p50_chart': [cols([['STARLINK Q3 2025', 1.2, '$1.2B', 'cyan', 0.0], ['STARLINK Q3 2026', 2.4, '$2.4B', 'lime', 0.2]], iw=360, gap=300, H=540, base=860, max=2.4, vsize=130)],
 'v5g_p51_chart': [units([dict(n=100, lit=34.5, cols=10, c='orange', value='34.5%', label='ONE UNNAMED CUSTOMER')], shape='dot', x=560, w=800, y=170, hh=540, vsize=140)],
 'v5g_p53_chart': [split(half('35', 'LAUNCHES, Q3 2026', 'orange', 'ember', 300), half('44', 'LAUNCHES, Q3 2025', 'cyan', 'teal', 300), base=360, db=0.3)],
}
MAPS = {'v5g_p08_map': [pin(873, 552, 'MARCH 2006', 'KWAJALEIN ATOLL', side='l'), src('Map: Natural Earth')],
        'v5g_p27_map': [K('ring', share=0.8, c='yellow', R=340, cx=960, cy=540), big('OVER 80%', 'OF THE MASS SENT TO ORBIT, 2025', size=200), src("SpaceX's own count, its prospectus. Map: Natural Earth")],
        'v5g_p48_map': [pin(881, 600, 'LOUISIANA', 'FIRST LAUNCH TARGETED: 2029', side='r', c='pink'), label('A PLAN', pos='tr', c='pink'), src(Q3 + '. Map: Natural Earth')],
        'v5g_p60_map': [pin(960, 600, '2027', 'TWO AIRWAVE PURCHASES PLANNED', side='r', c='cyan'), src(Q10 + '. Map: Natural Earth')]}

def _card(text, n, over):
    """a drawn line: the words the script says, on a full-strength picture, to one side (Albert's editor, 28 Dec: a title card is not a relevant picture)"""
    ink = INK[n % len(INK)]
    base = [S(over, 'punch', fx=(30, 70, 50)[n % 3], fy=40)]
    t = text.replace('SPACE EXPLORATION TECHNOLOGIES CORP. / INCORPORATED 14 MARCH 2002', 'SPACE EXPLORATION TECHNOLOGIES CORP.')
    if t.startswith('"'):
        return base + [K('quote', q=t.strip('"').split('" (')[0], s='', pos='l', c=ink, size=88 if len(t) < 60 else 72, w=1000, run=0.9, scrim='l')]
    L = len(t); size = 220 if L <= 10 else 160 if L <= 18 else 124 if L <= 30 else 96 if L <= 48 else 80
    return base + [big(t, pos='bl', c=ink, size=size, w=1300, scrim='bl')]

# single rows the render does its own way (all told to the art-director)
OVR = {
    (6, 'the day Space Exploration Technologies,'): [S('v5_p6a_street', 'whipR'), big('SPACE EXPLORATION TECHNOLOGIES CORP.', pos='bl', c='cyan', size=96, w=1300, scrim='bl'), src(P424_B)],
    (7, 'SpaceX told the SEC,'): [S('v5p_p07_03', 'whipL'), label('TOLD THE SEC, AUGUST 2002', c='cyan'), src('Source: SEC EDGAR, SpaceX filing index')],
    (7, 'that it was raising money privately,'): [S('v5_p7a_vault', 'slam'), label('RAISING MONEY PRIVATELY')],
    (8, 'the one that failed in March 2006.'): [S('v5_p08_02', 'slam'), big('FAILED', pos='tl', size=190, c='red'),
        S('v5g_p08_map', 'still', at='March 2006'), pin(873, 552, 'MARCH 2006', 'KWAJALEIN ATOLL', side='l'), src('Map: Natural Earth')],
    (8, 'that first failure'): [],
    (8, 'had been caused by a fuel leak.'): [S('v5_p08_01', 'slam'), big('A FUEL LEAK', 'THE FAA THOUGHT', pos='bl', size=170, c='orange', scrim='bl'), src(FAA_2Q)],
    (9, 'Later that year, on 18 August,'): [D('navy'), K('ribbon', pts=[['MARCH 2006', 'FAILED LAUNCH', 'x', 0.0], ['18 AUG 2006', 'NASA AGREEMENT', '', 0.15]], on=1, y=640, big=120), src('Source: NASA SP-2014-617, chapters 3 and 5')],
    (9, 'of carrying cargo into orbit.'): [S('nasa_iss059e043274', 'pop')],
}

# pictures of the plan that the render does not use, each with what goes in instead (told to the art-director)
SWAP = {'v5p_p07_01': 'v5_p7c_handshake'}      # a rocket model wearing a red flag: not this company's story

def _plan():
    d = json.load(open(HERE / 'imagery_plan.json'))
    rows = json.load(open(HERE.parent / 'voice/lines.json'))
    sent = {}
    for r in rows: sent.setdefault(r['p'], []).append(r['text'])
    out = {p: [] for p in sent}; cursor = {p: 0 for p in sent}; n = 0; last = 'v5_p00_01'
    for st in d['steps']:
        p, words, img = st['p'], st['words'], st['images'][0]
        text = ' '.join(sent[p]); low = text.lower()
        i = low.find(words.lower(), cursor[p])
        if i < 0: raise ValueError(f'spec: passage {p}: "{words}" is not in the script')
        cursor[p] = i + 1
        acc = 0
        for si, s in enumerate(sent[p]):
            if i < acc + len(s) + 1: break
            acc += len(s) + 1
        at, ci = sent[p][si][i - acc:][:len(words)], i - acc
        img = SWAP.get(img, img)
        gtext = (st.get('graphic') or {}).get('text') if isinstance(st.get('graphic'), dict) else None
        over = st.get('over'); over = over if over and not str(over).startswith('v5g_') else None
        ov = OVR.get((p, words))
        if ov is not None:
            items = [dict(x) for x in ov]
            for x in items[1:]:
                if x.get('at'): x['ci'] = sent[p][si].lower().find(x['at'].lower())
        elif img in MAPS: items = [S(img, 'still')] + [dict(x) for x in MAPS[img]]
        elif img in G:
            items = [D(TONES[n % len(TONES)])] + [dict(x) for x in G[img]] + ([src(SRC[p], top=1)] if p in SRC else [])
        elif img.startswith('v5g_'):
            items = _card(gtext or st.get('text') or words.strip(' ,.').upper(), n, over or last)
            if re.search(r'\d', gtext or '') and p in SRC: items.append(src(SRC[p]))
        else:
            items = [S(img, 'pop')]
            t = st.get('text')
            if st.get('name_card') or 'shotwell' in img:
                items += [big('GWYNNE SHOTWELL', 'PRESIDENT OF SPACEX', pos='bl', size=110, w=800, c='cyan'), illus('PAINTED PORTRAIT')]
            else:
                if t:
                    num = bool(re.search(r'\d', t))
                    items.append(big(t, pos='bl', size=170 if len(t) <= 16 else 120, w=1500, c=INK[n % len(INK)], scrim='bl') if num or len(t) <= 16 else label(t, c=INK[n % len(INK)]))
                    if num and p in SRC: items.append(src(SRC[p]))
                if 'musk' in img: items.append(illus('PAINTED PORTRAIT'))
        if not items: continue
        for x in items:
            if x['k'] == 'bgm' and not x['img'].startswith('v5g_'): last = x['img']
        items[0]['at'] = at; items[0]['ci'] = ci
        tu = st.get('text_until')
        if tu:      # a number stays up long enough to be read, across the next cut
            for x in items[1:]:
                if x['k'] in ('big', 'label'): x['keep'] = round(tu - st['t0'], 2)
        out[p].append((si, items)); n += 1
    return sent, out

_SENT, _P = _plan()
P = {p: [x for _, items in _P[p] for x in items] for p in _P}
def _steps(p):
    steps = [[] for _ in _SENT[p]]
    for si, items in _P[p]: steps[si] += [dict(x) for x in items]
    return steps
SPEC = [dict(bg='paper', p=p, items=P[p], steps=_steps(p)) for p in sorted(P) if p >= HOOK_PARAGRAPHS]
HOOK = [dict(bg='paper', p=p, items=P[p], steps=_steps(p)) for p in sorted(P) if p < HOOK_PARAGRAPHS]
