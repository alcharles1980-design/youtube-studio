#!/usr/bin/env python3
"""SELFCHECK: what a machine can find before a pictures review is asked for (Albert, 2 Jan 2027: "learn and implement straight away"; ours, from the first pictures reviews of three films).

  python3 pipeline/qa/screen_selfcheck.py content/<folder> [--work WORK] [--quiet]

Scene films (visuals/SCENES.yaml) dated SINCE or later; others are not judged. --work: a pictures pack or its _work folder (default: the newest pack of the video).
  FAIL source-line     an item of a screen's "Facts:" line contradicts the rows that screen uses: another date or kind of document for the same publisher, or another company's
                       document named as this one.  WARN: an item it cannot match
  FAIL own-words       a highlighted line of a document card is not word for word in the quote of its claims row (found only in the saved source file: WARN)
  FAIL short-label     a label or card is up for under 1.0 s on the built page
  FAIL mirrored-copy   two pictures shown sharp are the same picture, one of them flipped (near_copy.mirrored_findings).  NOTE: both only in a pinned opening
  FAIL number-voice    a picture draws figures, the voice in its time says a figure of the same unit, and none of the drawn ones is said in or around it
  FAIL card-run        two one-line word cards in a row.  WARN: more than three full-screen graphics in a row; a list row that only dates the row before it
  FAIL edge            a line of a label (a "tag") is outside the frame, or more than half a line into the bottom 8% (the player bar), by the measured boxes (textfit.json).
                       WARN: a line that only dips into it, and chart or card texts there (axis labels sit there by design)
  WARN bare-month      "MAY 2025" alone, where the picture's claims row covers a year or a quarter
  WARN vague-owner     a label that begins with he / she / it / they / its
  WARN person-near-name  a picture with a person in its note, in a scene whose voice or screen holds a real name
Left alone: the source line itself (edge), and the opening. textfit.json measures the body page only; the opening's source lines do not start "Facts:"; findings on
hook pictures are WARN when the opening is pinned (opening_pin.gate).
No built page or no text measurement: short-label, number-voice and edge FAIL as not measured.
A finding read and found fine: visuals/screen_selfcheck_ok.yaml, a list of {check: <name>, where: <as printed>, text: "<the message as printed>", reason: "<15+ characters>"};
it then prints as a WARN. Changed words, another partner or a changed picture bring the FAIL back; "not measured" is never excused."""
import hashlib, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pic_common as pc, scene_plan

SINCE = '2026-12-30'
SHORT_S, BOTTOM = 1.0, 0.92 * 1080
INTO = 25      # half a small label line: a line whose box only dips into the zone by less is still read, and is a WARN


def judged(video):
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', pc.name_of(video))
    return bool(m) and m.group(1) >= SINCE and scene_plan.has(video)


def flat(s):
    """words, figures, % and $ only; possessives and thousands commas dropped."""
    s = re.sub(r"[’']s\b", '', str(s).lower().replace('’', "'"))
    s = re.sub(r'(?<=\d),(?=\d{3})', '', s)
    return re.sub(r'(\d) %', r'\1%', ' '.join(re.sub(r'(?<!\d)\.|\.(?!\d)', ' ', re.sub(r'[^a-z0-9.%$]+', ' ', s)).split()))


# ---------- 1. source lines ----------
MONTHS = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
KINDS = {'10-K': (r'10-k\b|annual report', r'10-k\b'), '10-Q': (r'10-qs?\b|quarterly report', r'10-q\b'), '8-K': (r'8-k', r'8-k'),
         'prospectus': (r'prospectus', r'prospectus|424b'), 'proxy': (r'proxy', r'proxy|def 14a'), 'call': (r'\bcalls?\b', r'\bcall\b|webcast'),
         'conference': (r'conference|fireside', r'conference|fireside|summit|communacopia'), 'release': (r'releases?\b|results', r'release|results|exhibit 99'),
         'website': (r'website|web page|\bblog\b', r'website|web page|\bblog\b|\bpage\b')}
STOP = set('form forms 10-k 10-q 8-k 10-ks 10-qs 8-ks call calls conference transcript release releases results prospectus proxy website blog web glossary podcast keynote '
           'investor judgments judgment earnings joint press statement filing filings video annual quarterly fiscal read filed list first second third fourth history histories quoting'.split())
SOFT = ('release', 'website')
ALIAS = {'spacex': 'space exploration', 'sec': 'securities and exchange'}


def dates(text):
    """-> {(year, month, day or None)}; "12 and 23 Nov and 9 Dec 2026" shares the month and year that follow."""
    toks = re.findall(r'(?<![\w.-])(?:\d{4}|\d{1,2})(?![\w%-]|\.\d)|[A-Za-z]+', text)
    out, year, month, used = set(), None, None, True
    for t in reversed(toks):
        low = t.lower()
        if t.isdigit() and len(t) == 4:
            if not used and month: out.add((year, month, None))
            year, month, used = int(t), None, True
        elif low[:3] in MONTHS and (len(low) == 3 or low in ('sept', 'january', 'february', 'march', 'april', 'june', 'july', 'august', 'september', 'october', 'november', 'december')):
            if not used and month: out.add((year, month, None))
            month, used = MONTHS[low[:3]], False
        elif t.isdigit():
            if year and month and 1 <= int(t) <= 31: out.add((year, month, int(t))); used = True
        elif low not in ('and', 'filed', 'read'):
            if not used and month and year: out.add((year, month, None))
            used = True
    if not used and month and year: out.add((year, month, None))
    return {d for d in out if d[0]}


def row_dates(r):
    src = str(r.get('source') or '')
    out = dates(src) | {tuple(map(int, m)) for m in re.findall(r'(?<!\d)(20\d\d|19\d\d)-(\d\d)-(\d\d)(?!\d)', src)}
    for k in ('as_of', 'happened_on'):
        m = re.match(r'(\d{4})-(\d\d)-(\d\d)', str(r.get(k) or ''))
        if m: out.add(tuple(map(int, m.groups())))
    return out


def same_date(want, have):
    return any(h[:2] == want[:2] and (want[2] is None or h[2] in (None, want[2])) for h in have)


def items_of(line):
    """-> [(item text, [publisher words], {kinds}, {dates})] of a "Facts:" line."""
    out = []
    for item in re.sub(r'^\s*Facts:\s*', '', line).rstrip('. ').split(';'):
        item = item.strip()
        if not item or re.match(r'our (own )?(sums?|arithmetic|reading|view|estimate|calculation|count)\b', item, re.I): continue
        low = item.lower(); who = []
        for w in re.findall(r"[^\s,()]+", item):
            w = re.sub(r"[’']s$", '', w).lower().strip('.')
            if w in STOP or (w[:1].isdigit()): break
            if w != 'and': who.append(w)
            if ',' in item and item.split(',')[0].lower().endswith(w): break
        kinds = {k for k, (a, _) in KINDS.items() if re.search(a, low)}
        out.append((item, who, kinds, dates(re.sub(r'\([^()]*\)', ' ', item))))
    return out


def publisher_of(r, who, some=False):
    """the row's source holds every publisher word of the item (some: any of them)."""
    src = flat(r.get('source'))
    held = [any(re.search(r'\b' + re.escape(flat(x)) + r'\b', src) for x in (w, ALIAS.get(w, w))) for w in who]
    return any(held) if some else all(held)


def names_kind(r, k):
    """the row's source says it is this kind of document."""
    src = str(r.get('source') or '')
    if k == 'release' and re.search(r'\blist of\b', src, re.I): return False      # a list of releases is not a release (a "release" of 31 Dec that never was)
    return bool(re.search(KINDS[k][1], src, re.I))


def kind_of(r, kinds):
    """a filing, call or conference must say so in the row's source; a "release" or "website" may also be a company's page that names no kind."""
    return not kinds or any(names_kind(r, k) or (k in SOFT and not any(names_kind(r, h) for h in KINDS) and not re.search(r'\blist of\b', str(r.get('source') or ''), re.I)) for k in kinds)


def claim_ids(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ('claim', 'id') and isinstance(v, str) and re.fullmatch(r'c\d+\w?', v): yield v
            else: yield from claim_ids(v)
    elif isinstance(x, list):
        for v in x: yield from claim_ids(v)


def scene_rows(scene, by_id):
    ids = set()
    for p in scene.get('pictures') or []: ids |= {str(i) for i in p.get('rows') or []} | set(claim_ids(p.get('graphic')))
    for _ in range(3):      # our own sums point at the rows they were worked from
        ids |= {c for i in list(ids) for c in re.findall(r'\bc\d+\b', str(by_id.get(i, {}).get('calc') or ''))}
    return [by_id[i] for i in sorted(ids) if i in by_id]


def contradiction(item, who, kinds, ds, mine, items, leading):
    """-> why the item contradicts the rows this screen uses, else None. Only three readings count, each against a row whose source says clearly what it is:
    the same publisher and kind with another date; the same publisher and date as another kind of filing; another company's document of that kind and date.
    A spelling, an acronym or a word this cannot place is no contradiction."""
    if not kinds or not ds or re.search(r'\band (earlier|later)\b', item): return None
    dated = lambda r, want: any(same_date(d, row_dates(r)) for d in want)
    ours = [r for r in mine if publisher_of(r, who)]
    if any(publisher_of(r, who, some=True) and kind_of(r, kinds) and dated(r, ds) for r in mine) and all(any(dated(r, [d]) for r in mine) for d in ds): return None
    same = [r for r in ours if any(names_kind(r, k) for k in kinds)]
    spare = [r for r in same if row_dates(r) and not any(publisher_of(r, w) and kind_of(r, k) and dated(r, d) for _, w, k, d in items)]
    if spare and any(not dated_by(same, d) for d in ds): return f'the row this screen uses, {spare[0]["id"]}, is "{str(spare[0].get("source"))[:110]}"'
    at = [r for r in ours if dated(r, ds)]
    if 'release' in kinds and who and at and all(re.search(r'\blist of\b[^,;]*releases', str(r.get('source') or ''), re.I) for r in at):
        return f'no release of that date: row {at[0]["id"]} is a list of releases, "{str(at[0].get("source"))[:110]}"'
    hard = [k for k in kinds if k not in SOFT]
    other_kind = [r for r in ours if who and dated(r, ds) and any(names_kind(r, k) for k in KINDS)]
    if hard and other_kind and not any(kind_of(r, kinds) for r in ours if dated(r, ds)): return f'the row this screen uses, {other_kind[0]["id"]}, is another kind of document: "{str(other_kind[0].get("source"))[:110]}"'
    if set(who) & leading:
        theirs = [r for r in mine if named(r) and not publisher_of(r, who, some=True) and any(names_kind(r, k) for k in kinds) and dated(r, ds)]
        if theirs and not any(kind_of(r, kinds) and dated(r, ds) for r in mine if publisher_of(r, who, some=True)): return f'that document on this screen is row {theirs[0]["id"]}, another company\'s: "{str(theirs[0].get("source"))[:110]}"'
    return None


def named(r):
    """the row's source begins with a name ("Broadcom Inc.,"), so whose document it is can be read; "Founder letter signed by all seven founders, ..." cannot."""
    head = str(r.get('source') or '').split(',')[0].split()
    return 0 < len(head) <= 6 and all(w[:1].isupper() or w.lower() in ('and', 'of', '&') for w in head)


def dated_by(rows, d): return any(same_date(d, row_dates(r)) for r in rows)


def source_lines(video, rows):
    by_id = {str(r.get('id')): r for r in rows}; out = []
    docs = [r for r in rows if r.get('source') and r.get('kind') != 'own']
    leading = {(flat(r.get('source')).split() or [''])[0] for r in docs} - {'', 'us', 'the', 'a', 'our'}      # the names sources begin with: the companies this ledger knows
    for sc in scene_plan.scenes(video):
        line = str(sc.get('source_line') or ''); sid = str(sc.get('scene'))
        if not line.startswith('Facts:'): continue
        mine = [r for r in scene_rows(sc, by_id) if r in docs]; items = items_of(line)
        for item, who, kinds, ds in items:
            if not who and not kinds: continue
            fits = lambda r: publisher_of(r, who) and kind_of(r, kinds)
            if all(any(fits(r) and (d is None or same_date(d, row_dates(r))) for r in mine) for d in (ds or [None])): continue
            why = contradiction(item, who, kinds, ds, mine, items, leading)
            if why: out.append(('FAIL', 'source-line', sid, f'"{item}": {why}'))
            elif all(any(fits(r) and (d is None or same_date(d, row_dates(r))) for r in docs) for d in (ds or [None])):
                out.append(('WARN', 'source-line', sid, f'"{item}": the document is in claims.yaml, but no row this screen uses is from it'))
            else: out.append(('WARN', 'source-line', sid, f'"{item}": not matched to a row of claims.yaml (publisher, kind and date): read it'))
    return out


# ---------- 2. highlighted words ----------
def own_words(video, rows):
    by_id = {str(r.get('id')): r for r in rows}; out = []
    for sc, i, p, _ in scene_plan.pictures(video):
        g = p.get('graphic'); where = f'{sc.get("scene")}.{i}'
        if p.get('layout') in (None, 'photo') or not isinstance(g, dict): continue
        for ln in g.get('lines') or []:
            text = str(ln.get('text') or '')
            ids = [str(ln['claim'])] if ln.get('claim') else [str(x) for x in p.get('rows') or []] or [str(r['id']) for r in scene_rows(sc, by_id)]
            mine = [by_id[x] for x in ids if x in by_id]
            parts = [flat(x) for x in re.split(r'\.\.\.|…', text) if flat(x)]
            inside = lambda hay: all(f' {x} ' in f' {flat(hay)} ' for x in parts)
            if not parts or any(inside(r.get('quote') or '') for r in mine): continue
            saved = [pathlib.Path(video) / str(r['saved']) for r in mine if r.get('saved')]
            if any(f.is_file() and inside(f.read_text(errors='replace')) for f in saved):
                out.append(('WARN', 'own-words', where, f'highlighted "{text}": not in the quote of {", ".join(ids[:3])}, but in its saved source file'))
            else: out.append(('FAIL', 'own-words', where, f'highlighted "{text}" stands in no quote of {", ".join(ids[:3]) or "any row"}: highlight only the source\'s own words, or put ours outside the card'))
    return out


# ---------- the built pages ----------
def elements(pages):
    """-> [(beat id, element, up at, gone at, beat start, beat end)] on the video clock."""
    out = []
    for _, beats, meta in pages:
        off = float(meta.get('T0', 0.0))
        for b in beats:
            a = off + float(b['t0']); z = a + float(b['dur'])
            for el in b.get('add', []):
                t0 = off + float(el.get('t0', b['t0'])); t1 = off + float(el['t1']) if 't1' in el else z
                out.append((str(b.get('id')), el, t0, t1, a, z))
    return out


def text_of(el):
    if el.get('k') == 'tag': return ' '.join(re.sub(r'<[^>]+>', ' ', str(el[k])) for k in ('k2', 't', 's2') if el.get(k))      # "ns" and the like are kinds, not words
    return ' '.join([' '.join(str(w[0]) for w in el['words'])] if el.get('k') == 'say' else scene_plan.drawn_texts(el))


LABEL = lambda el: el.get('k') not in ('bgm', 'src', 'illus') and text_of(el).strip()


def short_labels(els):
    spans = {}
    for bid, el, t0, t1, _, _ in els:
        if not LABEL(el): continue
        key = (el.get('k'), text_of(el)); got = spans.setdefault(key, [])
        if got and t0 <= got[-1][1] + 0.1: got[-1][1] = max(got[-1][1], t1)
        else: got.append([t0, t1, bid])
    return [('FAIL', 'short-label', bid, f'"{key[1][:70]}" is up for {t1 - t0:.2f} s (under {SHORT_S} s): bring it in earlier or drop it')
            for key, got in spans.items() for t0, t1, bid in got if t1 - t0 < SHORT_S - 0.005]


# ---------- 5. number and voice ----------
FIGURE = re.compile(r'(\$)?\s?(?<![\w.])(\d+(?:\.\d+)?)\s?(%|percent\b|(?:million|billion|trillion|bn|m|b)\b)?(\s+dollars\b)?', re.I)
SCALE = {'million': 1e6, 'm': 1e6, 'billion': 1e9, 'bn': 1e9, 'b': 1e9, 'trillion': 1e12}


def figures(text):
    """-> [(position, unit '$' or '%', value, size of the last digit shown)]"""
    text = re.sub(r'(?<=\d)\s?,(?=\d{3})', '', text); out = []
    for m in FIGURE.finditer(text):
        unit = (m.group(3) or '').lower(); step = 10.0 ** -len(m.group(2).partition('.')[2])
        if unit in ('%', 'percent'): out.append((m.start(2), '%', float(m.group(2)), step))
        elif unit or m.group(1) or m.group(4):
            k = SCALE.get(unit, 1); out.append((m.start(2), '$', float(m.group(2)) * k, step * k))
    return out


def same(a, b, step=0.0): return abs(a - b) <= max(0.025 * max(abs(a), abs(b)), 0.5 * step)


def told(drawn, voice):
    """a drawn figure, the drawn figures added up, or the gap between two of them, is what the voice says (voice: (value, size of its last digit))."""
    made = [*drawn, sum(drawn), *(abs(a - b) for i, a in enumerate(drawn) for b in drawn[i + 1:]), *(a + b for i, a in enumerate(drawn) for b in drawn[i + 1:])]
    return any(same(d, v, step) for d in made for v, step in voice)


def spoken(video):
    f = pathlib.Path(video) / 'voice/narration_words.json'
    if not f.is_file(): return None
    w = json.loads(f.read_text()); w = w['words'] if isinstance(w, dict) else w
    text, starts = '', []
    for word in w:
        starts.append((len(text), float(word[1]))); text += str(word[0]) + ' '
    text = re.sub(r'(?<=\d) (?=[.,]\d)', '', text)      # the transcriber splits "$1 ,200" and "8 .19"
    at = lambda pos: max((s for s in starts if s[0] <= pos + 1), default=(0, 0.0))[1]
    return [(at(pos), unit, v, step) for pos, unit, v, step in figures(text)]


def number_voice(els, said):
    beats = {}
    for bid, el, _, _, a, z in els:
        if el.get('k') != 'head' and LABEL(el): beats.setdefault((bid, a, z), []).extend(figures(text_of(el)))
    out = []
    for (bid, a, z), drawn in beats.items():
        for unit, name in (('$', 'money'), ('%', 'percentage')):
            mine = [d[2] for d in drawn if d[1] == unit]
            now = [v for t, u, v, _ in said if u == unit and a <= t < z]
            if not mine or not now or told(mine, [(v, step) for t, u, v, step in said if u == unit and a - 2.0 <= t < z + 1.5]): continue
            show = lambda v: f'{v:g}%' if unit == '%' else f'${v / 1e9:g}bn' if v >= 1e9 else f'${v / 1e6:g}m' if v >= 1e6 else f'${v:g}'
            out.append(('FAIL', 'number-voice', bid, f'the screen shows {", ".join(dict.fromkeys(map(show, mine)))} while the voice says {", ".join(dict.fromkeys(map(show, now)))} and never a {name} figure on screen'))
    return out


# ---------- 6. cards ----------
def full(p): return p.get('layout') not in (None, 'photo')


def word_card(p):
    g = p.get('graphic') if full(p) else None
    if not isinstance(g, dict): return False
    for key, main in (('list', 'text'), ('terms', 'big')):
        if key in g: return len(g[key]) == 1 and not re.search(r'\d', str(g[key][0].get(main, '')))
    return False


def card_runs(video, opening):
    pics = [(f'{sc.get("scene")}.{i}', p) for sc, i, p, _ in scene_plan.pictures(video)]
    out = []

    def runs(test):
        run = []
        for key, p in [*pics, ('', {})]:
            if key and key not in opening and test(p): run.append(key); continue
            if run: yield run
            run = []
    for r in runs(word_card):
        if len(r) >= 2: out.append(('FAIL', 'card-run', r[0], f'{len(r)} one-line word cards in a row ({", ".join(r)}): give all but one a sharp picture with the words as a label'))
    for r in runs(full):
        if len(r) > 3: out.append(('WARN', 'card-run', r[0], f'{len(r)} full-screen graphics over blurred pictures in a row ({r[0]} to {r[-1]})'))
    for key, p in pics:
        g = p.get('graphic') if full(p) else None
        for n, row in enumerate((g or {}).get('list') or [] if isinstance(g, dict) else []):
            if n and re.match(r'\s*(as of|as at|since|until|and|or|but)\b', str(row.get('text') or ''), re.I):
                out.append(('WARN', 'card-run', key, f'list row "{row.get("text")}" only finishes the row before it: one fact, one row'))
    return out


# ---------- 7. edge ----------
def measured(video, work):
    """-> textfit.json's steps for this build, else None."""
    import text_fit
    if work:
        f = work / 'textfit.json' if (work / 'textfit.json').is_file() else work.parent / re.sub(r'_work$', '', work.name) / 'textfit.json'
        d = json.loads(f.read_text()) if f.is_file() else None
    else: _, d = text_fit.newest_measure(video)
    return d.get('steps') if d else None


def edge(els, steps):
    tags, sources = [], set()
    for bid, el, t0, t1, _, _ in els:
        if el.get('k') == 'tag': tags.append((bid, t0, t1, flat(text_of(el))))
        if el.get('k') in ('src', 'illus'): sources.add(flat(el.get('t', ''))[:60])
    out, seen, other, touch = [], set(), {}, {}
    for s in steps:
        for b in s.get('boxes', []):
            x0, y0, x1, y1 = b['box']; words = flat(b['text'])
            if not words or b.get('slide') or words[:60] in sources: continue
            off = x0 < -2 or y0 < -2 or x1 > 1922 or y1 > 1082
            if not (off or y1 > BOTTOM): continue
            tag = next((t for t in tags if t[1] - 0.05 <= s['t'] <= t[2] + 0.05 and f' {words} ' in f' {t[3]} '), None)
            if tag is None: other[b['text']] = y1; continue
            if not off and y1 <= BOTTOM + INTO: touch[(tag[0], b['text'])] = y1; continue
            if (tag[0], words) in seen: continue
            seen.add((tag[0], words))
            out.append(('FAIL', 'edge', tag[0], f'label line "{b["text"]}" ' + ('is outside the frame' if off else f'reaches {y1} px, inside the bottom 8% ({BOTTOM:.0f} px on), where the player bar covers it') + ': move the label up'))
    out += [('WARN', 'edge', w, f'label line "{t}" dips into the bottom 8% (to {y} px of 1080): lift it if it is easy') for (w, t), y in touch.items() if (w, flat(t)) not in seen]
    if other: out.append(('WARN', 'edge', 'charts', f'{len(other)} chart or card texts reach into the bottom 8% (e.g. "{next(iter(other))}"): read them on the stills'))
    return out


# ---------- 8, 9, 10 ----------
MONTH_ONLY = re.compile(r'\s*(January|February|March|April|May|June|July|August|September|October|November|December) (19|20)\d\d\s*\.?', re.I)


def wording(video, rows):
    by_id = {str(r.get('id')): r for r in rows}; out = []
    for sc, i, p, extra in scene_plan.pictures(video):
        where = f'{sc.get("scene")}.{i}'; shown = scene_plan.shown_text(p, extra)
        period = [r for r in (by_id.get(str(x)) for x in p.get('rows') or []) if r and re.search(r'\b(year to|year ended|financial year|quarter|fiscal|months to)\b', str(r.get('fact')), re.I)]
        for t in shown:
            if MONTH_ONLY.fullmatch(t) and period: out.append(('WARN', 'bare-month', where, f'"{t}" stands alone, but row {period[0]["id"]} covers a period ("{str(period[0].get("fact"))[:80]}"): say so'))
        words = str((p.get('text') or {}).get('words') or '')
        if re.match(r'\W*(he|she|it|they|its)\b', words, re.I): out.append(('WARN', 'vague-owner', where, f'label "{words}" begins with a pronoun: name the owner if the picture alone does not say who'))
    return out


PERSON = re.compile(r'\b(man|woman|men|women|person|people|worker|workers|engineer|engineers|technician|technicians|executive|executives|founder|founders|employee|employees|boss|colleague|colleagues|crowd|audience)\b', re.I)
NOBODY = re.compile(r'\b(no|without|nobody|not a)\b[^.,;]{0,25}?\b(man|woman|men|women|person|people|workers?|faces?|one)\b|\bnobody\b', re.I)


def person_near_name(video, rows, opening):
    names = {str(r['speaker']) for r in rows if r.get('speaker') and len(str(r['speaker']).split()) >= 2}
    try:
        import imagery_plan as ip
        names |= set(ip.targets()['archive'].get('real_people', []))
    except Exception: pass
    keys = {n: re.compile(r'\b' + re.escape(n.split()[-1]) + r'\b') for n in names}
    notes = pc.notes(video); out = []
    for sc in scene_plan.scenes(video):
        text = ' '.join([str(sc.get('spoken') or ''), str(sc.get('headline') or '')] + [' '.join(scene_plan.shown_text(p, None)) for p in sc.get('pictures') or []])
        named = [n for n, rx in keys.items() if rx.search(text)]
        if not named: continue
        for i, p in enumerate(sc.get('pictures') or []):
            note = notes.get(pathlib.PurePosixPath(str(p.get('file'))).stem) or {}
            words = NOBODY.sub(' ', f'{note.get("note") or ""} {note.get("prompt") or ""}')
            m = PERSON.search(words); where = f'{sc.get("scene")}.{i}'
            if m and where not in opening: out.append(('WARN', 'person-near-name', where, f'the picture note has "{m.group(0).lower()}" and this scene names {named[0]}: nobody may read as that person'))
    return out


# ---------- 4. mirrored ----------
def mirrored(video):
    import near_copy
    return [(level, 'mirrored-copy', a, m) for level, a, m in near_copy.mirrored_findings(video)]


def excused(video, found):
    """a FAIL read and found fine: the entry holds that finding's exact text (a mirrored pair's text names both pictures' fingerprints). Never a "not measured"."""
    import near_copy
    fine = near_copy.reviewed(video)
    return [('WARN', c, w, f'(reviewed exception) {m}') if s == 'FAIL' and (c, w, m) in fine else (s, c, w, m) for s, c, w, m in found]


def run(video, work=None):
    """-> [(level, check, where, message)]"""
    import opening_pin, yaml
    video = pathlib.Path(video).resolve()
    if work:
        work = pathlib.Path(work).resolve()
        if not (work / 'page.html').is_file(): work_pages = work.parent / (work.name + '_work')
        else: work_pages = work
    else: work_pages = None
    cf = video / 'claims.yaml'
    rows = (yaml.safe_load(cf.read_text()) or {}).get('claims') or [] if cf.is_file() else []
    pages = scene_plan.built_pages(video, work_pages)
    hook = {str(b.get('id')) for f, beats, _ in pages if f.name == 'hook.html' for b in beats} or {f'{sc.get("scene")}.{i}' for sc, i, _, _ in scene_plan.pictures(video) if str(sc.get('scene')).startswith('h')}
    pinned = opening_pin.gate(video) is not None
    found = []

    def part(name, fn):
        try: found.extend(fn())
        except Exception as e: found.append(('FAIL', name, '-', f'could not be checked: {type(e).__name__}: {str(e)[:150]}'))
    if not rows: found.append(('FAIL', 'source-line', '-', 'no claims.yaml rows: source lines and highlights cannot be checked'))
    else:
        part('source-line', lambda: source_lines(video, rows)); part('own-words', lambda: own_words(video, rows))
    els = elements(pages); said = spoken(video)
    if not any(f.name == 'page.html' for f, _, _ in pages):
        found += [('FAIL', n, '-', 'not measured: no built page (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>, or --work)') for n in ('short-label', 'number-voice', 'edge')]
    else:
        part('short-label', lambda: short_labels(els))
        if said is None: found.append(('FAIL', 'number-voice', '-', 'not measured: no voice/narration_words.json'))
        else: part('number-voice', lambda: number_voice(els, said))
        steps = measured(video, work)
        if steps is None: found.append(('FAIL', 'edge', '-', 'not measured: no textfit.json for this video (the pictures pack measures it)'))
        else: part('edge', lambda: edge([e for f, b, m in pages if f.name == 'page.html' for e in elements([(f, b, m)])], steps))
    part('mirrored-copy', lambda: mirrored(video))
    part('card-run', lambda: card_runs(video, hook))
    part('wording', lambda: wording(video, rows))
    part('person-near-name', lambda: person_near_name(video, rows, hook if pinned else set()))
    if pinned:
        opening = hook | {k.split('.')[0] for k in hook}
        found = [('WARN', c, w, f'(approved opening) {m}') if s == 'FAIL' and w in opening else (s, c, w, m) for s, c, w, m in found]
    return excused(video, found)


def main(a):
    a_in = list(a); work = None
    if '--work' in a and a.index('--work') + 1 < len(a):
        i = a.index('--work'); work = a[i + 1]; a = a[:i] + a[i + 2:]
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: print(__doc__); return 2
    video = pathlib.Path(pos[0]).resolve()
    if not video.is_dir(): print(f'screen_selfcheck: {pos[0]} is not a video folder'); return 2
    if not judged(video): print(f'SELFCHECK: not judged (scene films dated {SINCE} or later)'); return 0
    found = run(video, work)
    for f, _, _ in scene_plan.built_pages(video, None if work is None else (pathlib.Path(work) if (pathlib.Path(work) / 'page.html').is_file() else pathlib.Path(str(work).rstrip('/') + '_work'))):
        if f.name == 'page.html' and '--quiet' not in a_in: print(f'SELFCHECK: page read: {f}')
    for s, c, w, m in sorted(found, key=lambda x: x[0] != 'FAIL'):
        if s == 'FAIL' or '--quiet' not in a: print(f'{s} SELFCHECK {c} {w}: {m}')
    f = sum(x[0] == 'FAIL' for x in found); w = sum(x[0] == 'WARN' for x in found)
    print(f'SELFCHECK: {"FAIL" if f else "PASS"}: {f} FAIL, {w} WARN')
    return 1 if f else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
