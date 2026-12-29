"""R18 body (Albert, 20 Dec 2026, 20:44 ET: "I like this look ... keep the rocket motif"): every script paragraph outside the trial (45-53) rebuilt the way visuals/trial_ch6.py was:
unique GPU pictures (house style, small rocket motif kept), depth-parallax motion (bgm), and a named layout for every sentence (card, chart, timeline, document-zoom, split-screen, photo-wall,
quote, map, full-bleed photo). Loaded by spec.py after the trial (NOBODY=1 skips it). Words come only from script.md's own lines and notes; sources are script.md's own Source lines.
Run `python3 visuals/r18_body.py notes` to (re)write the new rows of visuals/image_notes.yaml (existing rows are kept).
Helpers (card, tag, stamp, kin, src, note, quote, CH_TITLES, _f) come from spec.py (or are defined here when run on its own)."""
import json as _json, pathlib as _pl, re as _re, sys as _sys
_H = _pl.Path(__file__).resolve().parent if '__file__' in globals() else _pl.Path('.')
SLOW_ = (1.09, 1.15, 0, 0)
try: SLOW
except NameError: SLOW = SLOW_
def _fr(d, frac):
    if frac: d['frac'] = frac
    return d
def BGM(img, mv='lr', fx='', frac=None): return _fr({'k': 'bgm', 'img': img, 'mv': mv, 'fx': fx}, frac)
def CLR(frac=None): return _fr({'k': 'clear'}, frac)
def CHART(title, items, mx, note='', lastred=True, frac=None): return _fr({'k': 'chart2', 'kind': 'bars', 'title': title, 'items': items, 'max': mx, 'note': note, 'lastred': lastred}, frac)
def TL(title, items, frac=None): return _fr({'k': 'tl', 'title': title, 'items': items}, frac)
def DOCZ(title, hl, src_, frac=None): return _fr({'k': 'docz', 'title': title, 'hl': hl, 'src': src_}, frac)
def SPLIT(a, b, frac=None): return _fr({'k': 'split', 'a': a, 'b': b}, frac)
def WALL(imgs, t, frac=None): return _fr({'k': 'wall', 'imgs': imgs, 't': t}, frac)
def MAP(img, pins, frac=None): return _fr({'k': 'map', 'img': img, 'pins': pins, 'fx': 0.0, 'fy': 0.5}, frac)

def card(kick, big, x=110, y=300, frac=None):       # a big figure line of 96 px needs more room under its kicker (text_fit: the font box of Anton spills upward)
    d = {'k': 'card', 'kick': kick, 'big': big, 'x': x, 'y': y, 'gap': 36 if len(big) > 18 else 64}
    return _fr(d, frac)
def tag(a, v, x, y, red=False, frac=None):
    d = {'k': 'tag', 'a': a, 'v': v, 'x': x, 'y': y, 'gap': 64}
    if red: d['red'] = True
    return _fr(d, frac)
def name(n, r, frac=None): return _fr({'k': 'name', 'n': n, 'r': r, 'gap': 18}, frac)

# ---- the picture registry: I(p, note) names a new unique picture of paragraph p and remembers its note (image_notes.yaml is written from it)
NOTES = {}; _cnt = {}; _mvi = [0]
PREFIX = 'A richly painted full-bleed scene: textured watercolour sky, ground and surroundings filling every corner of the frame, no blank white paper, many small details. '
PREFIX2 = 'A fully coloured scene: painted coloured sky or wall behind the subject in rich colour, strong colour contrast between the objects and the background, never a blank cream paper ground, detailed floor or landscape to every edge. '
BUSY2 = ['p7b', 'p14b', 'p17c', 'p26e', 'p35c', 'p37d', 'p40c', 'p41i', 'p42f', 'p60b', 'hkopen', 'p20z']     # still bare after the first busy prefix (pictures pack v6)
BUSY = ["hkopen", "hktaken", "p10c", "p11a", "p11b", "p13a", "p13b", "p13c", "p13d", "p14a", "p14b", "p17b", "p17c", "p18c", "p18d", "p20b", "p21c", "p24b", "p24j", "p26b", "p26e", "p27a", "p27b", "p28a", "p28e", "p30c", "p31b", "p32c", "p33e", "p34k", "p34l", "p34m", "p35c", "p36a", "p36b", "p37d", "p37f", "p37g", "p37h", "p39j", "p40c", "p40d", "p40e", "p40f", "p41i", "p42c", "p42d", "p42e", "p42f", "p43d", "p44a", "p44b", "p44c", "p44d", "p44e", "p45d", "p45l", "p45r", "p46g", "p48e", "p50c", "p50e", "p54c", "p54d", "p55a", "p55b", "p56e", "p58c", "p59c", "p5d", "p60b", "p7b", "p8a", "p8b"]     # pictures the first pictures pack flagged (bare background, slow stretches): made again with the busy prefix

MVS = ['zm', 'lr', 'up', 'rl', 'zo', 'dn']; FXS = ['dust', 'sweep', '', 'dust', '', 'sweep']
def I(p, note, w=1344, h=768, key=None):
    n = _cnt.get(p, 0)
    if key: i = f'p{p}{key}'
    else:
        _cnt[p] = n + 1; i = f'p{p}' + (chr(97 + n) if n < 26 else chr(97 + n // 26 - 1) + chr(97 + n % 26))
    if i in BUSY2: note = PREFIX2 + note
    elif i in BUSY or key == 'y': note = PREFIX + note
    NOTES[i] = dict(p=p, note=note, w=w, h=h); return i
def B(img, frac=None):                       # a moving picture: camera move and light effect cycle so no two neighbours look alike
    k = _mvi[0]; _mvi[0] += 1
    return BGM(img, MVS[k % 6], FXS[(k // 2 + k) % 6], frac)
def SP(p, a, b, ca, cb, na, nb):             # a split-screen of two new pictures: figures and captions
    return {'img': I(p, na), 'big': a, 'cap': ca}, {'img': I(p, nb), 'big': b, 'cap': cb}
def ARC(img, frac=None): return BGM(img, MVS[_mvi[0] % 6], 'dust', frac)

def _srcs():
    out = {}
    try:
        for x in _json.load(open(_H.parent / 'voice/sentences.json')):
            m = _re.findall(r'Sources?: ([^\]]*?)\.?\]?\s*$', x['vis'].strip())
            if m and x['p'] not in out: out[x['p']] = 'Source: ' + m[0]
    except Exception: pass
    return out
SRCS = _srcs()

def sent(p, pics=(), ov=(), first=False, cuts=None, lead=None):
    """One sentence = one step: clear, the pictures (cut evenly through the sentence unless cuts says where), then the overlays."""
    s = [CLR()]; n = len(pics)
    if lead: s.append(B(I(p, lead, key='z')))
    for k, nt in enumerate(pics):
        img = nt if (isinstance(nt, str) and (nt in NOTES or nt.startswith('nasa_'))) else (I(p, nt[6:], key=nt[4]) if nt.startswith('KEY:') else I(p, nt))
        fr = (cuts[k] if cuts else (round(k / n, 2) if k else None))
        s.append(B(img, fr))
    s += list(ov)
    if first and p in SRCS: s.append(src(SRCS[p], 0.12))
    return s

def para(p, steps, chapter=None, cam=SLOW):
    first = next((o['img'] for st in steps for o in st if o.get('k') == 'bgm'), None) or next((o['a']['img'] for st in steps for o in st if o.get('k') == 'split'), None)
    e = dict(bg=first, cam=cam, v4=True, steps=steps)
    _fm = ['lr', 'rl', 'up', 'dn', 'zo']; _k = len(ENT)
    for st in steps:                                   # the camera move that opens each paragraph rotates (variety_check: no move over 25% of the entries)
        o = next((o for o in st if o.get('k') == 'bgm' and not o.get('frac')), None)
        if o: o['mv'] = _fm[_k % 5]; break
    if chapter: e['chapter'] = chapter
    return p, e

def wallstep(p, notes, title, tail_note, tail_ov=(), first=False):
    """A photo wall over the first half of a long sentence, then a clear and one more moving picture."""
    ids = [I(p, n) for n in notes]
    s = [CLR(), B(I(p, tail_note) if False else ids[0]), WALL(ids, title, 0.05), CLR(0.55)]
    return s, ids

def SWAP(st, f, ov=()):
    """(21 Dec 2026, pace mismatch v4) a card that holds a whole sentence over pictures that change behind it is one still: pictures cut under it never count. This keeps the
    sentence's first picture and its card until fraction f, then CLEARS the card (a real change of the frame), shows the sentence's other pictures full-bleed and adds the overlays ov."""
    bg = [o for o in st if o.get('k') == 'bgm']; srcs = [o for o in st if o.get('k') == 'src']
    rest = [o for o in st if o.get('k') not in ('bgm', 'clear')]
    tail = bg[1:]; n = len(tail)      # every other picture of the sentence follows the clear, spread evenly from f to the end
    later = [dict(o, frac=round(f + (1 - f) * k / n, 2)) for k, o in enumerate(tail)]
    return [CLR(), bg[0]] + rest + [CLR(f)] + later + [dict(o, frac=round(f + 0.02, 2)) for o in srcs] + [dict(o, frac=round(f + 0.03, 2)) for o in ov]

ENT = {}
def _durs():
    out = {}
    try:
        for x in _json.load(open(_H.parent / 'voice/sentences.json')): out[(x['p'], x['s'])] = x['dur']
    except Exception: pass
    return out
DURS = _durs()
def add(p, steps, chapter=None):
    # a picture should not hold longer than 4.4 s (pace_check body gap is 5 s and a change needs 25%% of the pixels to move): cut one more picture into any longer stretch
    for j, st in enumerate(steps):
        d = DURS.get((p, j))
        if not d or any(o.get('k') in ('split', 'wall', 'map') for o in st): continue
        cuts = sorted([(o.get('frac') or 0.0, o) for o in st if o.get('k') == 'bgm'], key=lambda x: x[0])
        if not cuts: continue
        pts = [c[0] for c in cuts] + [1.0]
        seg = max(range(len(cuts)), key=lambda q: pts[q + 1] - pts[q])
        if (pts[seg + 1] - pts[seg]) * d > 4.4:
            mid = round((pts[seg] + pts[seg + 1]) / 2, 2); base = cuts[seg][1]['img']
            if base.startswith('nasa_'): continue
            nid = I(p, 'A close-up detail from the same scene: ' + NOTES.get(base, {}).get('note', '').replace(PREFIX, ''), key='y' + str(j))
            st.insert(1 + len([o for o in st if o.get('k') == 'bgm']), B(nid, mid))
    k, e = para(p, steps, chapter); ENT[k] = e

C_ = CH_TITLES
# ====================================================== promise and chapter 1
add(4, [sent(4, ['A tidy workshop table with three small model rocket parts in a row: a white rocket body, a round satellite dish and a glowing computer cabinet, soft morning light.',
                 'A small white rocket on a launch pad in the distance, beside a field of white satellite dishes pointing at a pale sky.',
                 'A cool dark data hall with rows of glowing blue computer cabinets and a thin small white rocket model standing on a table in front.'],
             [TL('SPACEX TODAY: THREE BUSINESSES', [['ROCKETS', 'LAUNCHES'], ['STARLINK', 'INTERNET'], ['AI', 'THE NEWEST']], 0.08)], first=True)])
add(5, [sent(5, ['A single gold coin standing on its edge on a wooden table next to a row of seven plain white paper cups, soft window light.'], [card('ROCKETS: ABOUT', '1 DOLLAR IN 8', 110, 260, frac=0.12)], first=True),
        sent(5, ['A wide hillside covered in white satellite dishes in the sun, a small white rocket far behind them.'], [CHART('SALES, JULY TO SEPTEMBER 2026', [['ROCKETS', 12, '12%  $1,767M'], ['STARLINK', 36, '36%  $5,248M'], ['AI', 52, '52%  $7,560M']], 60, 'SHARE OF SPACEX SALES (OUR ARITHMETIC)', True, 0.06)]),
        sent(5, ['A glowing blue data centre hall seen from above, rows of cabinets stretching far away, a small white rocket model on a shelf at the front.',
                 'A signpost at a crossroads with three plain arrows pointing three ways under a bright sky, a small white rocket in a field behind.'],
             [kin('THE NEWEST IS THE BIGGEST SELLER'), stamp('WHICH PAYS FOR THE OTHERS?', 'red', 130, 760, -1, frac=0.5)])])
add(6, [sent(6, ['An old brick office building front with a plain wooden door and a brass plate, a single paper flag on the roof, soft afternoon light.',
                 'A wooden desk with a thick closed ring-bound report, a pen and a mug, a small white model rocket standing beside it.',
                 'A paper calendar page pinned to a cork board, with one square circled in red ink and a tiny white rocket drawn beside it.'],
             [DOCZ('SPACEX 424B4 PROSPECTUS, CORPORATE INFORMATION', 'SPACE EXPLORATION TECHNOLOGIES', 'SOURCE: SPACEX 424B4 (11 JUN 2026)', 0.06), stamp('INCORPORATED 14 MARCH 2002', 'ink', 130, 780, -1, frac=0.55)], first=True)], (1, C_[1]))
add(7, [sent(7, ['A pink piggy bank on a wooden table beside a small stack of gold coins and a tiny white rocket model, warm window light.'], [kin('PRIVATE MONEY FIRST'), stamp("MUSK'S OWN MONEY, AMONG OTHERS", 'ink', 130, 800, -1, frac=0.4)], first=True),
        sent(7, ['A mailbox full of folded paper letters with a brass lamp beside it, warm office light.', 'A desk with an open paper ledger and a paper envelope, a small white rocket model leaning on the ledger.'],
             [card('SEC NOTICE: PRIVATE SHARE SALE', 'AUGUST 2002', 110, 260, frac=0.1), stamp('SEC: THE US MARKETS REGULATOR', 'ink', 130, 920, -1, frac=0.5)])])
add(8, [sent(8, ['A small plain white rocket lifting off a tiny Pacific atoll at dusk, a puff of fire low over a calm sea, palm trees in silhouette.'], [tag('FALCON 1', 'ATTEMPT 1', 110, 330, True, 0.1), stamp('FAILED: MARCH 2006', 'red', 130, 800, -1, frac=0.5)], first=True),
        sent(8, ['A tidy workbench with a small fuel pipe on it and a droplet of oil beside a small white rocket engine model, cool light.'], [quote('THOUGHT TO BE A FUEL LEAK', 'FAA, 2Q 2006 LAUNCH REPORT', 0.1)])])
add(9, [sent(9, ['A long wall calendar with two pages pulled forward, a small white rocket model stuck at the first page, warm light.', 'A tidy desk with a signed agreement, a brass pen and a small white rocket model, bright window.'],
             [TL('SAME YEAR, 2006', [['MAR 2006', 'FAILED LAUNCH'], ['18 AUG 2006', 'NASA AGREEMENT: $278M']], 0.08)], first=True),
        sent(9, ['A white cargo crate beside a small white rocket on a pad, a distant circle of earth above, a calm morning.'], [kin('A WAY TO CARRY CARGO TO ORBIT')]),
        sent(9, [], [SPLIT(*SP(9, '$278M', 'NEXT ROCKETS', 'NASA AGREEMENT, 2006', 'WHAT NASA MONEY HELPED PAY FOR',
                              'A neat stack of gold coins on a desk beside a brass desk lamp, calm warm light.', 'Two small white rocket models on a workshop bench with blueprints, warm light.'), 0.05)])])
add(10, [SWAP(sent(10, ['A row of wide stepping stones across a quiet stream, each stone flat and pale, a small white rocket model on the far bank.',
                   'A big paper checklist on a wall with several boxes ticked, a brass pen beside it, warm light.',
                   'A small tidy bank vault door ajar with a stack of gold coins inside and a tiny white rocket model on top.'],
               [DOCZ('NASA SP-2014-617, CHAPTER 5', '"TO BE PAID IN INCREMENTS UPON SUCCESSFUL MILESTONE COMPLETION"', 'SOURCE: NASA SP-2014-617, CHAPTER 5', 0.06)], first=True), 0.5, [stamp('PAID AS EACH STEP IS DONE', 'red', 130, 760, -1)])])
add(11, [sent(11, ['Two tall piles of gold coins on a wooden table, the right pile a little taller than the left, a small white rocket beside them.',
                   'A seesaw balanced in a bright field with a small white rocket model on one end and a bag of coins on the other.',
                   'A workshop corner with a half-built white rocket model on a stand, a coin jar beside it, warm light.'],
               [CHART('PAYING FOR THE DEVELOPMENT, 2006 AGREEMENT', [['NASA $278M + $118M ADDED', 396, '$396M'], ['SPACEX', 454, '$454M: ABOUT 53%']], 500, 'OUR ARITHMETIC; SPACEX PAID MOST OF IT ITSELF', True, 0.06)], first=True)])
add(12, [sent(12, ['A large old book lying open on a desk beside a brass lamp, a small white rocket model leaning on a stack of books.'], [kin('RAISING IT WAS HARD')], first=True),
         sent(12, ['A tired desk lamp lit over a pile of papers at night, a small white rocket model on the windowsill.', 'A telephone and a stack of letters on a wooden desk, evening window light.',
                   'An empty meeting room table with a few chairs and a small white rocket model on the table, grey morning.'],
              [name('GWYNNE SHOTWELL', 'PRESIDENT OF SPACEX', 0.05), stamp('FINDING INVESTORS', 'ink', 130, 520, -1, frac=0.45), stamp('PERSUADING CUSTOMERS', 'ink', 130, 660, 1, frac=0.7)]),
         sent(12, ['A lone lantern glowing in a dark workshop beside a small white rocket model, a quiet night.', 'A small dim workshop at dawn with tools on the wall and a half-built rocket model, a first ray of light on the floor.'],
              [quote('"I WAS FOCUSED ON KEEPING THE COMPANY ALIVE, KEEPING PEOPLE PAID WHILE WE WERE STRUGGLING AND GETTING THROUGH IT"', 'GWYNNE SHOTWELL, NASA INTERVIEW, 15 JAN 2013', 0.06)])])
add(13, [sent(13, ['A small plain white rocket tipping over in a sandy field with a small puff of smoke, a distant calm sea.'], [tag('MEANWHILE', 'THE ROCKETS KEPT FAILING', 110, 330, True, 0.1)], first=True),
         sent(13, ['A small plain white rocket high above the curve of the Earth, tilting sideways, deep blue sky.', 'A calm sea with scattered small pieces of white rocket floating on the water at dawn.',
                   'A second small white rocket on a Pacific atoll lifting off with a plume, evening light.'],
              [TL('FALCON 1: TWO MORE FAILURES', [['MARCH 2007', 'ATTEMPT 2: ABOUT 300 KM, NO ORBIT'], ['AUGUST 2008', 'ATTEMPT 3: FAILED TOO']], 0.08)])])
add(14, [sent(14, ['A small plain white rocket reaching a perfect circle of orbit above the curve of the Earth, glowing sunrise on the edge.', 'A calendar with a gold star pressed onto one square, a small white rocket model beside it.'],
              [card('FOURTH TRY', '28 SEPT 2008: ORBIT', 110, 260, frac=0.1)], first=True)])
add(15, [sent(15, ['A small white rocket drifting above a bright blue Earth, a thin ring of orbit drawn around it, calm.', 'A framed paper certificate on a wall with a gold ribbon, a small white rocket model on a shelf below.', 'A bright workshop with a small white rocket on a stand and tools hung on the wall, morning light.'],
               [quote('FIRST SUCCESSFUL ORBITAL FLIGHT OF A PRIVATELY DEVELOPED AND OPERATED LIQUID-FUELLED ROCKET', 'FAA, 2008 YEAR IN REVIEW', 0.06)], first=True)])
# ====================================================== chapter 2
add(16, [sent(16, ['A payslip-sized empty paper envelope on a wooden table beside a small white rocket model, sad grey light.'], [kin("REACHING ORBIT ONCE DOESN'T PAY WAGES")], first=True),
         sent(16, ['A bright letter being slid under a door, a small white rocket model on the doorstep, golden morning.'], [card('ONLY MONTHS LATER', 'NASA OFFERS WORK', 110, 260, frac=0.1)])], (2, C_[2]))
add(17, [sent(17, ['A big paper contract with a ribbon on a long desk, a small white rocket model and a small round capsule model beside it, warm light.', 'A round plain white capsule floating above a bright blue Earth, a thin line pointing to a distant station.',
                   'A long row of twelve small white cargo crates lined up like a train on a bright field, a small white rocket in the background.'],
               [card('CARGO TO THE SPACE STATION, 23 DEC 2008', '$1.6 BILLION', 110, 260, frac=0.1), tag('DRAGON CAPSULE', '12 FLIGHTS', 1000, 700, frac=0.55)], first=True)])
add(18, [sent(18, [], lead='A quiet launch field at dawn, a small white rocket on a pad and a cargo truck waiting beside it.', ov=[SPLIT(*SP(18, '2006', '2008', 'PAID PER MILESTONE', 'PAID PER DELIVERY',
                                'A single stepping stone in a stream with a gold coin on it, calm morning light.', 'A cargo crate being handed from a small white capsule to a table, a gold coin beside it, bright light.'), 0.05),
                      CLR(0.55), B(I(18, 'A bright morning on a quiet launch field with a small white rocket on a pad and a truck of cargo crates driving up.'), 0.55)], first=True),
         sent(18, ['A calendar with every square ticked off in a long steady row, a small white rocket model on top, golden light.'], [kin('STEADY INCOME, IF THE ROCKETS WORK')])])
add(19, [sent(19, ['nasa_ksc_2010_5801', 'A bright workbench with two white models side by side, a rocket body and a round capsule, tools hung on the wall.'],
              [TL('MILESTONE MONEY HELPED PAY FOR', [['FALCON 9', 'FIRST FLIGHT, 4 JUN 2010'], ['DRAGON', 'BERTHED AT THE STATION, 25 MAY 2012']], 0.08), note('DEC 2010 LAUNCH, NOT THE FIRST FLIGHT. IMAGE: NASA', False, 0.05)], first=True),
         sent(19, ['nasa_iss047e050792', 'nasa_ksc_2012_5707', 'nasa_iss067e014471'], [note('DRAGON CARGO CRAFT, 2016; FALCON 9 WITH DRAGON, OCT 2012; CREW DRAGON, 2022 (NOT THE FIRST CREW FLIGHT). IMAGE: NASA', True, 0.05),
              kin("FIRST COMMERCIAL SPACECRAFT TO DELIVER CARGO TO AND FROM THE STATION: SPACEX'S COUNT")], cuts=[None, 0.33, 0.66])])
add(20, [sent(20, ['A small plain white rocket booster standing upright on a landing pad at dusk, legs out, a plume of smoke clearing, calm sea behind.', 'KEY:z:A bright coloured scene of a small white rocket booster descending on a plume of fire toward a landing pad on a green coast, blue sky with big clouds.', 'A calm bright morning with a small white rocket booster standing on a barge at sea.'],
              [quote('"WHAT MANY DEEMED IMPOSSIBLE"', 'SPACEX 424B4, PROSPECTUS SUMMARY', 0.06)], first=True)])
add(21, [sent(21, ['A row of small white rocket boosters each carrying a small paper tag, lined up on a pale field at dawn.', 'A bright blue sky with a long arc drawn over it from a launch pad and back to a landing pad, small white rocket on the arc.'],
              [CHART("SPACEX'S OWN COUNT, TO 31 MARCH 2026", [['ORBITAL LAUNCHES', 650, 'ABOUT 650'], ['ON REUSED ROCKETS', 540, 'OVER 540']], 700, 'A ROCKET THAT LANDS CAN FLY AGAIN', True, 0.08)], first=True),
         sent(21, ['One small white rocket booster standing proudly alone on a landing pad, a tall paper garland of small flags rising behind it, golden dusk.'], [card('ONE BOOSTER', 'REFLOWN 34 TIMES', 110, 260, frac=0.1)])])
# ====================================================== chapter 3
add(22, [sent(22, ['An open rocket fairing like two halves of a shell with a neat stack of flat satellites inside, bright morning.'], [kin('WHAT DOES IT CARRY?')], first=True),
         sent(22, ['A stack of flat grey satellites spilling gently out of a rocket nose into a glowing blue sky.', 'A small white satellite with two broad panels beaming a soft yellow beam down at a green hill with a house.'],
              [TL('STARLINK', [['2019', 'FIRST STARLINK LAUNCH'], ['FROM SPACE', 'BEAMS INTERNET DOWN']], 0.08)])], (3, C_[3]))
add(23, [sent(23, ['A night sky filling with hundreds of tiny satellites in long neat lines above a quiet hill and a small white rocket on a pad.', 'A bright circle of Earth ringed by a thick glowing belt of small satellites, deep blue space.'],
               [quote('"THE LARGEST LEO CONSTELLATION IN EXISTENCE"', 'SPACEX 424B4, BUSINESS', 0.06), tag('CUSTOMER SERVICE ON', '2020', 110, 800, frac=0.1)], first=True)])
add(24, [sent(24, ['A rooftop with a small white satellite dish glowing under a morning sun, a village below.', 'A wall calendar with a monthly gold coin dropping onto each page, a small white rocket model at the bottom.'],
              [card('A SUBSCRIPTION PAYS', 'EVERY MONTH', 110, 260, frac=0.1), tag('SUBSCRIBERS, 31 MAR 2026', 'ABOUT 10.3 MILLION', 900, 700, True, 0.5)], first=True),
         (lambda ids: [CLR(), B(ids[0]), WALL(ids, 'HOMES, AIRLINES, SHIPS, FIRMS, GOVERNMENTS, PHONES', 0.05), CLR(0.58), B(I(24, 'A bright day over a calm green hill with a small white satellite dish on a pole and a phone-shaped cloud floating above it.'), 0.58)])(
             [I(24, n) for n in ['A cottage with a white dish on the roof, smoke from the chimney.', 'A passenger aeroplane flying above clouds with a small white dish bump on its back.', 'A cargo ship on a calm sea with a small white dish on its deck.',
                                 'A small office block with a white dish on its flat roof, tidy streets.', 'A grand building with pillars and a white dish on a tall pole, flags without any symbols.', 'A hand-sized smartphone shape glowing on a table beside a small white satellite model.']]),
         sent(24, ['A strongbox with a thick padlock and a small white satellite on top, steady blue light.'], [card('STARSHIELD', 'A SECURE NETWORK FOR US NATIONAL SECURITY', 110, 260, frac=0.1)])])
add(25, [sent(25, ['A short stack of gold coins on a wooden stool beside a sapling, soft light.', 'A taller stack of gold coins beside a small tree, a small white rocket in a field behind.', 'A very tall stack of gold coins towering over a bigger tree, bright golden light.'],
               [CHART('STARLINK SALES, BILLIONS OF DOLLARS', [['2023', 3.9, '$3.9B'], ['2024', 7.6, '$7.6B'], ['2025', 11.4, '$11.4B']], 12, 'ALMOST TRIPLED IN TWO YEARS: 2.9x (OUR ARITHMETIC)', True, 0.06)], first=True)])
add(26, [SWAP(sent(26, ['A small bar of green garden beds growing taller in three steps from left to right, bright light, a satellite dish at the end.', 'A neat green lawn with a watering can and three small white satellite dishes in a row.'],
              [TL('STARLINK OPERATING PROFIT', [['2023', '$0.47B'], ['2024', '$2.0B'], ['2025', '$4.4B']], 0.08)], first=True), 0.5, [card('STARLINK, 2025', 'MADE $4.4 BILLION', 110, 260)]),
         sent(26, [], [SPLIT(*SP(26, '$4.4B', '$4.1B', 'STARLINK PROFIT, 2025', 'ALL ROCKET SALES, 2025',
                                'A big pile of green banknote-coloured leaves under a satellite dish on a sunny hill.', 'A smaller pile of coins at the foot of a small white rocket on a pad, grey morning.'), 0.05)]),
         sent(26, ['A bright sun rising over a hill with a satellite dish and a small white rocket both lit golden, a sense of strength.'], [kin('THE PART OF SPACEX THAT COULD HELP PAY FOR THE REST')])])
add(27, [sent(27, [], lead='A bright blue sea seen from high above with a few white clouds and a thin arc of a small white rocket path.', ov=[MAP(I(27, 'A top-down illustrated world map of flat soft-coloured continents on a pale blue sea, no labels, no borders, a few small white rocket arcs drawn across it.', ), [{'x': 0.22, 'y': 0.42, 'l': '170 MISSIONS, 2025'}, {'x': 0.62, 'y': 0.36, 'l': 'OVER 80% BY WEIGHT'}], 0.02),
                      CLR(0.4), B(I(27, 'A huge pile of white shipping crates being weighed on a giant scale, a small white rocket beside it, bright day.'), 0.55)], first=True)])
add(28, [sent(28, ['A small white rocket on a pad with a short thin ladder of coins growing slowly beside it, calm morning.'], [kin('ROCKET SALES GREW SLOWLY')], first=True),
         sent(28, ['A giant towering pale rocket on a pad dwarfing a small pile of coins, grey sky.', 'A big construction site with giant cranes and half-built tall plain white rocket bodies lying in sheds, no people.', 'A stack of paper blueprints and a model of a very big white rocket on a table, lamplight.'],
              [CHART('STARSHIP RESEARCH VS ALL ROCKET SALES, 2025', [['ALL ROCKET SALES', 4.1, '$4.1B'], ['STARSHIP RESEARCH', 3.0, '$3B: ABOUT 74%']], 5, 'OUR ARITHMETIC', True, 0.06)]),
         sent(28, ['A huge plain white rocket standing on a pad under a dawn sky, quiet, no flame.'], [card('NO REVENUE MISSION YET', 'STARSHIP', 110, 260, frac=0.1)])])
add(29, [sent(29, [], lead='A bright morning view over a sunny hill with a satellite dish and a small white rocket together, a sense of change.', ov=[SPLIT(*SP(29, 'STARLINK', 'ROCKETS', 'OUR READING: THE BUSINESS IT HAD BECOME', 'WHAT IT ALSO BUILDS',
                                'A glowing white satellite dish field at sunrise, strong and steady.', 'A small white rocket on a launch pad in cooler light.'), 0.1),
                      SPLIT(*SP(29, 'STARLINK', 'ROCKETS', 'OUR READING: THE BUSINESS IT HAD BECOME', 'WHAT IT ALSO BUILDS',
                                'A sunny hill with rows of small white dishes and a house, bright.', 'A rocket workshop with a half-built white rocket on a stand, soft light.'), 0.58)], first=True),
         sent(29, ['A pair of weighing scales in a bright room, a green plant on one side and a small white rocket model on the other, the rocket side lower.'], [CHART('OPERATING RESULT, 2025', [['STARLINK', 4.4, '+$4.4B'], ['ROCKETS', 0.657, '-$657M']], 5, 'ONLY STARLINK MADE MONEY OF THE TWO', True, 0.08)])])
# ====================================================== chapter 4
add(30, [sent(30, ['A thick printed booklet with a plain cover lying on a polished desk, a brass lamp, a small white rocket model beside it.', 'A stack of printed booklets tied with string on a trolley in a bright hallway, a small white rocket model on top.'],
              [DOCZ('SPACEX 424B4 PROSPECTUS, 11 JUN 2026', 'PROSPECTUS SUMMARY', 'SOURCE: SPACEX 424B4 (11 JUN 2026)', 0.06), stamp('FILED BEFORE SELLING SHARES', 'ink', 130, 780, -1, frac=0.5)], first=True),
         sent(30, ['A third wooden door opening in a hallway of two shut doors, bright cool light spilling out, a small white rocket model by the door.'], [card('A THIRD BUSINESS', 'AI', 110, 260, frac=0.1)])], (4, C_[4]))
add(31, [sent(31, ['A calendar page being turned to a spring page, a small white rocket model on the desk beside a small glowing computer model.', 'Two small paper boats meeting on a quiet pond, one with a rocket-shaped sail, the other with a glowing computer, bright light.'],
              [TL('2 FEB 2026: MERGER', [['SPACEX', 'BOUGHT'], ['XAI', 'AN AI COMPANY THAT ALSO OWNED THE SOCIAL NETWORK X']], 0.08)], first=True)])
add(32, [sent(32, ['A tidy desk with an old ledger being rewritten in fresh ink, a pen, a small white rocket model and a glowing computer model beside it.', 'A shelf of old books being replaced by one big book, warm light.'],
              [quote('"RETROSPECTIVELY RECAST FOR ALL PERIODS PRESENTED"', 'SPACEX 424B4, BASIS OF PRESENTATION', 0.06)], first=True),
         sent(32, ['Three small paper houses drawn together into one big house on a hillside, bright light.'], [card('FROM HERE ON', 'EVERY FIGURE INCLUDES XAI AND X', 110, 260, frac=0.1)])])
add(33, [sent(33, ['Three coin stacks of growing height on a long table in sunlight, a small white rocket model at the end.', 'A rising green hillside path with three stone steps, a small white rocket at the top.'],
              [CHART('GROUP SALES, BILLIONS OF DOLLARS', [['2023', 10.4, '$10.4B'], ['2024', 14.0, '$14.0B'], ['2025', 18.7, '$18.7B']], 20, 'ABOUT 34% A YEAR, 1.8x IN TWO YEARS (OUR ARITHMETIC)', True, 0.06)], first=True),
         sent(33, ['A tall pile of coins with a hole in the bucket beneath it and coins dripping out, soft grey light.', 'A grey rainy window over a desk with a calculator and a small white rocket model.'],
              [card('SPACEX AS A WHOLE, 2025', 'OPERATING RESULT: -$2.6B', 110, 260, frac=0.1)]),
         sent(33, ['A scale with a tall stack of coins on one side and a thin heavy anchor on the other, level, grey light.'], [kin('GROWING SALES: NOT THE SAME AS MAKING MONEY')])])
add(34, [sent(34, ['A glowing blue computer cabinet in a dim hall with a small white rocket model glowing beside it.'], [kin('WHAT MADE THE DIFFERENCE: THE AI BUSINESS')], first=True),
         (lambda ids: [CLR(), B(ids[0]), WALL(ids, 'ADS ON X, SUBSCRIPTIONS, DATA DEALS, GROK', 0.05), CLR(0.58), B(I(34, 'A busy bright market stall of small glowing computer screens, a small white rocket model on the counter.'), 0.58)])(
             [I(34, n) for n in ['A giant plain billboard on a city street, a bright sunny day.', 'A paper subscription box on a doorstep with a ribbon.', 'A thick bundle of cables running between two glowing data cabinets.',
                                 'A speech bubble shape floating above a glowing laptop, calm blue room.', 'A rack of glowing computer chips in soft blue light.', 'A phone shape on a table showing a plain friendly chat bubble.']]),
         sent(34, [], [SPLIT(*SP(34, '-$6.4B', '+$4.4B', 'AI OPERATING LOSS, 2025', 'STARLINK PROFIT, 2025',
                                'A deep hole in a grey field with a few coins falling in, a glowing computer model on its edge.', 'A bright green hill with a small white satellite dish and a stack of coins.'), 0.05),
                       SPLIT(*SP(34, '-$6.4B', '+$4.4B', 'AI OPERATING LOSS, 2025', 'STARLINK PROFIT, 2025',
                                'A cloudy dark sea with a small boat tipping, coins sinking, grey light.', 'A small sunny garden with a dish and a watering can.'), 0.55)]),
         sent(34, ['One giant boulder blocking a bright road with a small white rocket model beside it, grey sky.'], [card('ONE LOSS THAT BIG', 'LEFT THE WHOLE GROUP LOSING MONEY', 110, 260, frac=0.1)])])
add(35, [sent(35, ['A bright grand stock exchange hall with tall pillars and empty benches, a small white rocket model on a stand in the centre, no people.', 'A glowing paper price tag on a string in the same hall, golden light.'],
              [TL('THE SHARE SALE', [['11 JUN 2026', 'PROSPECTUS PUBLISHED'], ['DAYS LATER', 'SHARES SOLD AT $135 A SHARE']], 0.08)], first=True),
         sent(35, ['A very tall mountain of gold coins being poured into a giant treasure chest at dawn, a small white rocket at its foot.', 'A wide wooden table covered with neat rows of gold coins in three sizes of heaps, bright light.'],
              [CHART('SHARE SALE, BILLIONS OF DOLLARS', [['BASE DEAL', 75.0, '$75.0B'], ['WITH THE EXTRA SHARES', 86.25, '$86.25B'], ['RECEIVED AFTER COSTS', 85.7, '$85.7B']], 95, 'CLOSED 15 JUNE 2026 (OUR SUM)', True, 0.06)]),
         sent(35, [], [SPLIT(*SP(35, '$85.7B', '$18.7B', 'NEW CASH, JUNE 2026', 'GROUP SALES, 2025', 'A giant mountain of gold coins at sunrise with a small white rocket at the foot.', 'A modest stack of coins on a stool, grey light.'), 0.05),
                       SPLIT(*SP(35, '$85.7B', '$18.7B', 'NEW CASH, JUNE 2026', 'GROUP SALES, 2025', 'A vault filled to the ceiling with coin sacks, a small white rocket model on top.', 'A coin jar on a wooden shelf, quiet light.'), 0.55),
                       stamp('ABOUT 4.6x (OUR ARITHMETIC)', 'red', 130, 955, -1, frac=0.3)])])
add(36, [sent(36, ['A plain paper prospectus page on a desk with a brass pen and a small white rocket model, soft light.'], [kin('WHAT THE MONEY IS FOR'), tag('NO AMOUNT GIVEN FOR EACH USE', '', 110, 800, frac=0.5)], first=True),
         sent(36, ['A glowing computer cabinet leading a short parade of a small white rocket and a small white satellite on a bright road.'], [TL("IN THE PROSPECTUS'S LIST", [['FIRST', 'AI COMPUTING'], ['THEN', 'LAUNCH'], ['THEN', 'SATELLITES']], 0.08)])])
# ====================================================== chapter 5
add(37, [sent(37, ['A big paper sign saying nothing, hung above a wide double door of a bright bank hall, a small white rocket model on the floor.', 'A wide paper scroll of bonds rolled out on a long table with a gold seal, warm light.'],
              [TL('AFTER THE SHARE SALE (15 JUN 2026)', [['11 DAYS LATER', 'BONDS SOLD: $25B BORROWED, PAID BACK LATER WITH INTEREST'], ['BRIDGE LOAN', '$20B']], 0.08)], first=True),
         sent(37, ['A narrow wooden bridge over a stream being lifted away by a crane, a small white rocket on the far bank, bright morning.', 'A bright green meadow after the bridge has gone, a clear stream, calm.'],
              [card('STOP-GAP (BRIDGE) LOAN: $20B', 'REPAID IN FULL', 110, 260, frac=0.1)]),
         sent(37, ['A giant gleaming vault door with a coin pile glowing behind, a small white rocket in front, golden light.'], [tag('BY 30 JUNE 2026', 'ABOUT $100 BILLION', 110, 330, True, 0.1)]),
         sent(37, ['A round glass fish bowl on a table filled almost to the brim with gold coins, a small white rocket beside it.', 'A small stack of paper government bonds tied with ribbon next to the fish bowl, bright window.', 'A wide bright bank hall with a pile of coins sorted in two heaps, no people.'],
              [CHART('THE PILE, 30 JUNE 2026, BILLIONS OF DOLLARS', [['CASH OR CLOSE TO IT', 93.5, '$93.5B'], ['SHORT-TERM SECURITIES', 6.5, '$6.5B']], 100, 'MONEY LENT TO GOVERNMENTS; ABOUT $100B IN ALL (OUR SUM)', True, 0.06)]),
         sent(37, ['Two bright coin sacks side by side, labelled by nothing, with a small white rocket model resting on one.'], [kin('BOTH ARE MAIN SOURCES OF CASH: 10-Q')]),
         sent(37, ['A coin-filled bowl on a signpost at a crossroads, a small white rocket on one path and a little ship on the other, bright day.', 'A treasure map on a table with a dotted path and a small white rocket model on it, warm light.'],
              [quote('WHERE IS THE MONEY GOING? CAN THE BUSINESS PAY ITS OWN WAY?', 'OUR QUESTIONS FOR THE REST OF THE VIDEO', 0.06)])], (5, C_[5]))
add(38, [sent(38, ['A bright cash register on a wooden counter with an open drawer of coins, a small white rocket model beside it.'], [kin('START WITH THE MONEY COMING IN')], first=True),
         sent(38, ['A small stack of coins and a very tall stack of coins side by side on a table, bright light.', 'A rising green mountain seen from a valley with a small white rocket on a ridge, sunlight.'],
              [CHART('SALES, JULY TO SEPTEMBER, BILLIONS OF DOLLARS', [['Q3 2025', 5.6, '$5.6B'], ['Q3 2026', 14.6, '$14.6B']], 16, '+161% (OUR ARITHMETIC)', True, 0.06)]),
         sent(38, ['A rocket launch pad with a small white rocket and a cargo crate beside it, bright day.', 'A sunny roof with a field of white satellite dishes, a small white rocket model on a post.'],
              [TL('WHERE THE SALES CAME FROM', [['ROCKETS', 'LAUNCHES + GOVERNMENT SPACE'], ['STARLINK', 'CONSUMERS, BUSINESSES, GOVERNMENTS'], ['AI', 'ADS ON X + AI SERVICES']], 0.08)])])
add(39, [sent(39, ['Three bright paper doors standing in an empty meadow, a small white rocket model beside the first one.'], [kin('SPACEX GIVES THREE REASONS')], first=True),
         sent(39, ['A glowing computer cabinet with a small padlock key in its lock and a small paper to-let sign, cool light.'], [card('RENTING OUT COMPUTING POWER', 'TO OTHER COMPANIES, SUCH AS ANTHROPIC', 110, 260, frac=0.1)]),
         sent(39, [], [SPLIT(*SP(39, 'GROK', 'CURSOR', 'MORE PEOPLE USING IT', 'AI CODING COMPANY, BOUGHT AUG 2026', 'A friendly glowing chat bubble above a laptop, calm blue room.', 'A neat desk with a laptop and lines of tidy coloured blocks on the screen, a mug, a small white rocket model.'), 0.05),
                       SPLIT(*SP(39, 'GROK', 'CURSOR', 'MORE PEOPLE USING IT', 'AI CODING COMPANY, BOUGHT AUG 2026', 'A queue of small paper people-shaped signs walking to a glowing doorway, bright light.', 'A rack of laptops in a tidy room with a small white rocket model on the table.'), 0.55)]),
         sent(39, ['A signed paper contract on a wooden table with a gold coin on it, a clock and a small white rocket model beside it.', 'A calendar with three months highlighted and a break clause drawn as a small door, warm light.'],
              [card('ANTHROPIC, AGREED MAY 2026', '$1.25B A MONTH', 110, 260, frac=0.1), stamp('EITHER SIDE MAY END IT AFTER 3 MONTHS', 'ink', 130, 780, -1, frac=0.5)]),
         sent(39, ['A tall stack of twelve neat coin piles in a row along a long table, bright light, a small white rocket at the end.'],
              [CHART('IF IT RAN ITS FULL COURSE, BILLIONS OF DOLLARS', [['A MONTH', 1.25, '$1.25B'], ['A YEAR (12 x $1.25B)', 15, 'ABOUT $15B']], 16, 'OUR ARITHMETIC', True, 0.08)]),
         sent(39, ['A tall glowing computer hall with a small paper to-let sign on the door and a small white rocket model on a shelf, cool light.'], [TL("WHAT IT BUILDS, IT ALSO RENTS OUT", [["SPACEX'S DATA CENTRES", 'BUILT FOR AI'], ['RENTED TO', 'OTHER AI COMPANIES']], 0.08)])])
add(40, [sent(40, ['A long bright accountant desk with three tidy ledgers, each with a small model on top: a rocket, a dish and a glowing computer.', 'A calculator and a stack of ledgers on a wooden table, soft light, a small white rocket model next to them.'],
              [kin('JAN-SEPT 2026: WHAT EACH BUSINESS MADE OR LOST FROM RUNNING IT')], first=True),
         sent(40, ['A green hill with a dish, much taller than two grey sinking boats beside it, bright morning.', 'A weighing scale tilted down on the green side, a small white rocket model on the lighter side, bright room.', 'A neat small coin pile of a modest size on a bright table, a small white rocket model beside it.'],
              [CHART('OPERATING RESULT, JAN-SEPT 2026, BILLIONS OF DOLLARS', [['ROCKETS', 1.2, '-$1.2B', 'red'], ['STARLINK', 5.2, '+$5.2B'], ['AI', 3.3, '-$3.3B', 'red']], 6, 'ALL THREE ADD UP TO +$705M: MATCHES SPACEX\'S OWN TOTAL (OUR SUM)', True, 0.06)]),
         sent(40, ['One green plant growing tall beside two bare pots in a bright window, a small white rocket model on the sill.'], [card('ONLY STARLINK', 'PAYS ITS RUNNING COSTS', 110, 260, frac=0.1)])])
add(41, [sent(41, ['A bright paper list with a coin missing from it and a small white rocket model resting on the page, soft light.'], [kin('PROFIT LEAVES SOMETHING OUT: BUILDING')], first=True),
         (lambda ids: [CLR(), B(ids[0]), WALL(ids, 'BUILDING: THINGS THAT LAST FOR YEARS', 0.05), CLR(0.58), B(I(41, 'A wide plain concrete foundation slab with steel bars, a crane far away and a small white rocket model on top of a barrel.'), 0.58)])(
             [I(41, n) for n in ['A huge glowing data hall seen from above, rows of cabinets, no people.', 'A tall hangar of white metal with a crane in front, bright sky.', 'A launch pad tower with a small white rocket under construction, scaffolds.',
                                 'A cooling system of big round fans on a roof, glowing blue.', 'A satellite factory floor with flat grey satellites in rows, bright light.', 'A line of satellites on a long assembly belt in a bright hall.']]),
         sent(41, ['A tall glowing computer cabinet dwarfing a tiny rocket and a tiny satellite beside it, cool blue light.'], [stamp('MOST OF IT WAS FOR AI: 84%', 'red', 130, 760, -1, frac=0.2)])])
add(42, [sent(42, ['A big giant crane lifting a bright glowing computer cabinet over a half-built hall at dawn, a small white rocket model in the corner.', 'A huge building site at dusk with lights on, cranes and steel, a small white rocket model on a pallet.'],
              [card('SPENT ON BUILDING, Q3 2026', '$19.6 BILLION', 110, 260, frac=0.1), tag('THE NUMBER WE STARTED WITH', '', 900, 800, True, 0.5)], first=True),
         sent(42, ['A sunny stall with a modest pile of coins and a cash box, a small white rocket model beside it.'],
              [CHART('JULY TO SEPTEMBER 2026, BILLIONS OF DOLLARS', [['CASH IN FROM THE BUSINESS', 9.6, '$9.6B'], ['BUILDING OUT', 19.6, '$19.6B']], 22, 'CASH IN IS AFTER PAYING RUNNING COSTS', True, 0.06)]),
         sent(42, ['A wide gap between two cliffs with a small bridge half-built, a small white rocket on the near side, bright light.'], [kin('A GAP OF ABOUT $10 BILLION'), stamp('OUR ARITHMETIC', 'ink', 130, 800, -1, frac=0.4)]),
         sent(42, ['A neat accountant desk with a calendar, an envelope of money marked with a bow, and a clock, soft light.'], [DOCZ('OUR NOTE, FROM THE 10-Q', 'CASH, NOT PROFIT: INCLUDES MONEY PAID UP FRONT', 'SOURCE: SPACEX 10-Q Q3 2026', 0.06)]),
         sent(42, ['A big crane with a heavy load and a thin small cart trying to follow it, a small white rocket model in the corner, grey light.'], [stamp('THE BUSINESS COULD NOT YET COVER ITS BUILDING', 'red', 130, 920, -1, frac=0.15)])])
add(43, [sent(43, ['A round glass bowl of gold coins with a small scoop taking some out, bright light.'], [kin('THE DIFFERENCE CAME OUT OF THE PILE')], first=True),
         sent(43, ['A full coin bowl and next to it the same bowl a little lower, bright morning, a small white rocket model on the shelf.', 'A bright bank hall with coin sacks, one pile visibly smaller than the other, no people.'],
              [TL('THE PILE: CASH + MONEY LENT TO GOVERNMENTS', [['30 JUN 2026', '$100.0B'], ['30 SEP 2026', '$89.9B: DOWN $10.15B']], 0.08)]),
         sent(43, ['A bright sunlit beach with a small white rocket model and a sand pile being slowly washed away by the tide.'], [card('THE PILE WAS SHRINKING', 'THE SHARE-SALE MONEY', 110, 260, frac=0.1)])])
add(44, [sent(44, ['A shop counter with a till of coins and a stack of steel girders beside it, a small white rocket model, bright light.'], [kin('NOW SET BUILDING AGAINST SALES')], first=True),
         sent(44, [], [SPLIT(*SP(44, '$2.18', '$1.00', 'BUILT FOR AI FOR EVERY $1 OF AI SALES', 'OF AI SALES', 'A huge pile of steel and glowing cabinets rising above a tiny coin, grey light.', 'A single gold coin on a table, bright light.'), 0.05),
                       SPLIT(*SP(44, '$2.18', '$1.00', 'BUILT FOR AI FOR EVERY $1 OF AI SALES', 'OF AI SALES', 'A crane lifting a glowing cabinet above a small cash box, dusk.', 'A single shining coin on a velvet cushion, bright light.'), 0.55)]),
         sent(44, ['A small cash box with a little stack of coins beside a small satellite model, bright morning.', 'A modest workshop with a rocket model on a stand and a coin jar, soft light.'],
              [CHART('BUILDING FOR EVERY $1 OF SALES, Q3 2026', [['ROCKETS', 0.91, '$0.91'], ['STARLINK', 0.29, '$0.29']], 1.0, 'OUR ARITHMETIC; THE AI FIGURE WAS $2.18', False, 0.06)]),
         sent(44, ['A dark water-slide of coins pouring down into one huge glowing data hall, a small white rocket on a hill nearby, dusk.', 'A big magnet shape pulling coins towards a glowing computer cabinet across a field.'],
              [quote('SO THE AI BUSINESS IS WHERE THE PILE IS GOING', 'OUR READING OF THE FILINGS', 0.06)])])
# ====================================================== chapter 7 (after the trial) and the payoff
add(54, [SWAP(sent(54, ['A quiet boardroom with a long empty table and a small white rocket model and a small toy electric car model facing each other, bright window.', 'A lamp and a paper agenda on the long table, a small white rocket model in the middle.', 'Two small white paper doors in a hallway, side by side, soft light.'],
              [TL('20 OCT 2026', [['20 OCT 2026', 'SPACEX ANNOUNCES A SPECIAL COMMITTEE'], ['TO LOOK AT', 'COMBINING WITH TESLA']], 0.08)], first=True), 0.4, [stamp('A POSSIBLE COMBINATION', 'red', 130, 760, -1)]),
         sent(54, ['A small plain toy electric car on a bright road beside a small white rocket model, sunny.'], [kin("TESLA: THE ELECTRIC-CAR MAKER MUSK ALSO RUNS")])])
add(55, [sent(55, ['Two empty chairs facing each other across a table with a paper left unsigned, quiet grey light.', 'A closed door with a thin paper note and a small white rocket model leaning against it, evening.'],
              [quote('"UNABLE TO REACH AGREEMENT ON PRICE AND OTHER TERMS"', 'SPACEX, 8-K, 7 DECEMBER 2026', 0.06)], first=True),
         sent(55, ['A small white rocket standing alone on its own pad under a clear sky, golden morning.'], [card('GOING FORWARD', 'A SEPARATE COMPANY', 110, 260, frac=0.1)])])
add(56, [sent(56, ['Three bright question-mark-shaped signposts on a hill, a small white rocket model on the path (no letters on the signs).'], [kin('THE FILINGS LEAVE THREE QUESTIONS OPEN')], first=True),
         sent(56, ['A closed grey envelope with no name on it on a desk, a small white rocket model beside it.', 'A locked folder with a small brass key beside a paper agreement, soft light.'],
              [TL('NOT SAID IN THE FILINGS', [['WHO', 'THE ONE CUSTOMER IS'], ['WHICH TERMS', 'BEYOND PRICE']], 0.08)]),
         sent(56, ['A pie of coins on a table divided into three pale slices with no labels, a small white rocket beside it.', 'A big treasure chest and three small paths leading from it, one to a computer, one to a rocket, one to a satellite.'],
              [card('ALSO NOT SAID', 'HOW THE SHARE-SALE MONEY IS SPLIT', 110, 260, frac=0.1)])])
add(57, [sent(57, ['A small white rocket on a bright road with a signpost at the start, golden morning.'], [kin('SO WHO HAS PAID FOR SPACEX?')], first=True),
         sent(57, ['A wooden piggy bank and a small purse beside a small white rocket model, warm light.', 'A big blue agreement book with a brass seal beside a small white capsule model, bright light.'],
              [TL('WHO PAID FIRST', [['PRIVATE MONEY', 'ITS FOUNDER AND PRIVATE INVESTORS'], ['NASA', 'MILESTONES, THEN DELIVERIES']], 0.08)]),
         sent(57, ['A rooftop of white satellite dishes at sunrise with a coin dropping into a jar, bright.'], [card('THEN', 'MILLIONS PAYING FOR STARLINK', 110, 260, frac=0.1)]),
         sent(57, [], [SPLIT(*SP(57, 'SHAREHOLDERS', 'BOND BUYERS', 'BOUGHT IN THE JUNE 2026 SHARE SALE', 'LENT MONEY, TO BE PAID BACK WITH INTEREST', 'A crowd of small paper shares on a wooden desk with a brass seal, bright light.', 'A rolled paper bond scroll tied with a red ribbon on a table.'), 0.05),
                       SPLIT(*SP(57, 'SHAREHOLDERS', 'BOND BUYERS', 'BOUGHT IN THE JUNE 2026 SHARE SALE', 'LENT MONEY, TO BE PAID BACK WITH INTEREST', 'A bright stock hall with a small white rocket model on a pedestal.', 'A little stack of coins being lent from one hand-shaped cloud to another, soft light.'), 0.55)]),
         sent(57, ['A glowing cabinet of AI computers being loaded onto a truck from a bright warehouse, no people.'], [kin('AI COMPUTERS: AN APOLLO-LINKED INVESTOR IS BUYING THE EQUIPMENT')]),
         sent(57, ['A wide tall pile of coins on a table, with a thinner pile beside it, bright light.', 'A pale lake with a big pile of coins sinking slightly into the water, small white rocket on the shore.'],
              [CHART('Q3 2026, BILLIONS OF DOLLARS', [['CASH FROM OPERATIONS', 9.6, '$9.6B'], ['BUILDING', 19.6, '$19.6B']], 22, "OUR READING: THE SHARE SALE'S CASH PAYS THE DIFFERENCE", True, 0.06)])], (0, 'THE PAYOFF'))
add(58, [sent(58, ['Three bright lamps in a row on a dark table, each lit in turn, a small white rocket model beside them.'], [kin('THREE THINGS WILL SHOW WHETHER THAT CAN LAST')], first=True),
         sent(58, ['A neat calendar with an unmarked square and a small white rocket model resting on it, bright window.', 'A round bowl of coins with a small measuring stick beside it, soft light.'],
              [card('NEXT QUARTERLY RESULTS', 'IS THE PILE STILL SHRINKING?', 110, 260, frac=0.1), tag('DATE NOT YET ANNOUNCED', '', 900, 800, frac=0.5)])])
add(59, [sent(59, ['A wooden strongbox with a big padlock on a table and a small white rocket model beside it, calm light.', 'A calendar with a ring around one date in June, a brass key lying next to it.'],
              [TL("MUSK'S OWN SHARES", [['12 JUN 2027', 'LOCK-UP ENDS'], ['LOCK-UP', 'KEPT THEM FROM BEING SOLD']], 0.08)], first=True),
         sent(59, ['A padlock open on a table with the key beside it, bright light, a small white rocket model next to it.'], [kin('AFTER THAT, HE IS FREE TO SELL SOME OF THEM')])])
add(60, [sent(60, ['A tall radio mast on a hill sending soft rings of light across a bright sky, a small white rocket in a field.', 'A phone shape glowing on a table next to a small satellite model, calm blue light.'],
              [card('AIRWAVES', 'RADIO FREQUENCIES TO REACH PHONES', 110, 260, frac=0.1), stamp('DURING 2027: TWO PURCHASES TO CLOSE', 'ink', 130, 780, -1, frac=0.5)], first=True),
         sent(60, ['A pile of gold paper share certificates on a counter beside a small coin, soft light.'], [stamp('ONE IS PAID MOSTLY IN SPACEX SHARES, NOT CASH', 'red', 130, 920, -1, frac=0.15)]),
         sent(60, ['A road splitting in two with a small white rocket on the fork and a bright sunrise ahead, calm.'], [quote('EACH OF THOSE WILL SHOW WHO IS PAYING FOR SPACEX NEXT', 'OUR READING', 0.06)])])
# (21 Dec 2026) end card: the question shows first over its own picture, the true end card lands at 0.4 (PACE); boardroom_empty.jpg is not in this video (it drew a broken-image icon)
add(61, [sent(61, ['A long shelf of neat paper folders with dated spines, a brass lamp and a small white rocket model, soft light.'],
              [DOCZ('SOURCES', 'EVERY FIGURE HAS A DATED SOURCE ON SCREEN, MOST OF THEM SPACEX\'S OWN FILINGS', 'SOURCE: SPACEX FILINGS', 0.06)], first=True),
         sent(61, ['A neat plain book with a bookmark and a small white rocket model on the cover, calm light.'], [card('FOR EDUCATION ONLY', 'NOT INVESTMENT ADVICE', 110, 260, frac=0.1)]),
         [CLR(), B(I(61, 'A bright open field at sunrise with a small white rocket on a distant pad, a path leading to it.')), card('YOUR TURN', "WHO PAYS FOR SPACEX'S NEXT STEP?", 130, 520),
          {'k': 'endcard', 'next': NO_NEXT.replace('boardroom_empty', 'p61c'), 'f': 'calm', 'frac': 0.4}, stamp('THANKS FOR WATCHING', 'ink', 130, 840, -2, frac=0.6), src(' ')]])


PREFIX3 = 'A close, richly coloured, densely filled scene painted edge to edge in saturated colour: deep blue sky with strong dark clouds, bold colour contrast, no cream or pale empty areas anywhere, the main subject large in the frame. '
# (21 Dec 2026, pictures pack v8) a chart, timeline or document page covers the whole frame, so the pictures that change under it are not seen: PACE found 8 s stretches
# with nothing new on screen. After 3 to 5 s the overlay is cleared and the hidden pictures come up full-frame, one cut each; the figures stay up for their number hold.
STRETCH = {(6, 0): 0.5, (22, 1): 0.5, (25, 0): 0.4, (30, 0): 0.5, (36, 1): 0.62, (40, 1): 0.4}
def _fix_stretches():
    for (p, j), m in STRETCH.items():
        st = ENT[p]['steps'][j]; d = DURS.get((p, j)) or 8.0
        hid = [o for o in st if isinstance(o, dict) and o.get('k') == 'bgm' and (o.get('frac') or 0) > 0.0]
        for o in hid: st.remove(o)
        pts = [m] if d <= 9 else [m, round(m + (1 - m) / 2, 2)]
        for o in st:                                     # a stamp that was to sit on the document moves with the first cut
            if isinstance(o, dict) and o.get('k') == 'stamp' and (o.get('frac') or 0) >= 0.5: o['frac'] = m
        st.append(CLR(m))
        for q, f in enumerate(pts):
            if q < len(hid):
                img = hid[q]['img']
            else:
                img = I(p, PREFIX3 + 'A different wide view of the same story: ' + NOTES[hid[0]['img']]['note'].split('. ')[-1] if hid else PREFIX3 + 'A wide view of the same story.', key='w' + str(j))
            st.append(B(img, f if q else m))
_fix_stretches()

# (21 Dec 2026, pictures pack v10, FRAME) two mid-sentence frames were over half bare: paragraph 26 takes a fuller picture of its own paragraph; paragraph 54 gets a card on its bare wall (the script's own words).
FRAME_SWAP = {(26, 0): ('p26b', 'p26e')}
for (_p, _j), (_old, _new) in FRAME_SWAP.items():
    for _o in ENT[_p]['steps'][_j]:
        if _o.get('k') == 'bgm' and _o['img'] == _old: _o['img'] = _new
ENT[54]['steps'][0][:] = [o for o in ENT[54]['steps'][0] if o.get('k') != 'stamp']      # the card says it
ENT[54]['steps'][0].append(card('SPECIAL COMMITTEE, ANNOUNCED 20 OCT 2026', 'A LOOK AT COMBINING WITH TESLA', 900, 80, frac=0.43))

def fix_trial(SPEC, hook=4):
    """The approved trial chapter keeps its look; three stretches of 5.4-6 s get one more cut."""
    for (p, j, f, note) in ((45, 2, 0.62, 'A wide painted view of two stacks of paper, one old and one new, on a long table in a bright archive hall'),
                            (46, 5, 0.6, 'A wide painted view of a small cargo capsule drifting beside a space station, Earth below'),
                            (48, 1, 0.55, 'A wide painted view of a ground station dish at sunrise with small trucks and a road')):
        st = SPEC[p - hook]['steps'][j]
        img = I(p, PREFIX3 + note + '.', key='x' + str(j))
        st.append(CLR(f)); st.append(B(img, f))


def _tones():
    """Each moving picture gets the next brightness grade of five (engine BR list) in plan order: neighbours always differ by 0.16 or more, so a cut between two pale pictures is still a visible change."""
    k = 0
    for p in sorted(ENT):
        for st in ENT[p]['steps']:
            for o in st:
                if isinstance(o, dict) and o.get('k') == 'bgm': o['tone'] = k % 5; k += 1
_tones()


def write_notes():
    import yaml
    f = _H / 'image_notes.yaml'; d = yaml.safe_load(f.read_text()) or {}; im = d.setdefault('images', {})
    n = 0
    for k, v in NOTES.items():
        if k not in im: im[k] = dict(v); n += 1      # never overwrite a row: regenerated pictures keep their newer notes (21 Dec 2026)
    for k in BUSY2:
        if k in im and k not in NOTES and not im[k]['note'].startswith(PREFIX2): im[k]['note'] = PREFIX2 + im[k]['note'].replace(PREFIX, ''); n += 1
    for k in BUSY:                                     # trial / hook pictures flagged too: same busy prefix
        if k in im and k not in NOTES and not im[k]['note'].startswith(PREFIX): im[k]['note'] = PREFIX + im[k]['note']; n += 1
    f.write_text(yaml.safe_dump(d, sort_keys=False, width=200)); print(f'{n} rows written to image_notes.yaml ({len(NOTES)} pictures in the body plan)')


def bodyentries(spec_len=58, hook=4):
    """-> {spec index: entry} for every paragraph the trial does not own."""
    return {p - hook: e for p, e in ENT.items()}


if __name__ == '__main__' or 'ENTRIES_ONLY' in globals() and False:
    pass
