#!/usr/bin/env python3
"""CLAIM-WORDS: a spoken claim beside the words of its own ledger row (evals/INBOX.md i075, i110, i577, i578, i580; built 29 Dec 2026). WARN only: a list for the
fact-checker to read, never a verdict. A row's `scope_ok: "<why>"` answers its lines (the reason is written there, 10 letters or more).

  python3 pipeline/qa/claim_words.py content/<folder>      contract_check.py --stage script runs it too

  SCOPE   the row's quote limits the claim ("approximately", "up to", "expected", "adjusted" ...) within NEAR letters of its figure, and the paragraph says no such limit
  CASH    "paid", "took in" or "received" is spoken on a row whose fact or source line is revenue, not cash
  SUM     a row that adds other rows names two or more parts and never says together, combined, total, both or added
  SPAN    "within N years" follows another year in the paragraph than the one the source counts from

A scene film (visuals/SCENES.yaml) also has its screen words read (29 Dec 2026; i088, i631; fact reviews 6c r2 and 3d):
  SCREEN  the headline or picture text repeats a word the voice limits ("help fund", "some of his friends", "mostly in", "operating profit", "revenue") without the
          limit. A quotation, a question and a quote card are not judged. A scene's `scope_ok: "<why>"` answers it.
  PEOPLE  a made picture of one person (image_notes.yaml `people: true`) in a scene with a card that names who is speaking: a viewer takes him for that person.
          A scene's `people_ok: "<why>"` answers it."""
import pathlib, re, sys

NEAR = 60
# the source's limiting word -> what the narration may say for it
SCOPE = [(r'approximately|roughly|estimated?', r'\b(about|around|roughly|nearly|almost|approximately|some|estimate\w*|more than|over|just|under)\b'),
         (r'up to|maximum of', r'\b(up to|as much as|at most|maximum|no more than|could)\b'),
         (r'expect(?:s|ed)?|anticipates?|intends?|planned|target(?:s|ed)?', r'\b(expect\w*|plan\w*|aim\w*|intend\w*|target\w*|hop(?:e|es|ing)|would|will|could|may|might|forecast\w*|says? it|want\w*)\b'),
         (r'adjusted', r'\b(adjusted|own measure|leav\w+ out|before)\b'), (r'nameplate', r'\b(nameplate|on paper|rated|capacity)\b'),
         (r'weighted[- ]average', r'\baverage\b'), (r'revenue[- ]generating', r'\b(revenue|sales|earn\w*)\b')]
FIGURE = (SCOPE[0][0], SCOPE[1][0])      # these two limit a number: a phrase with no number is not asked
CASH = re.compile(r'\b(paid|took in|taken in|received)\b', re.I)
REVENUE = re.compile(r'\b(revenues?|net sales)\b', re.I)
CASHY = re.compile(r'\b(cash|payments?|paid|received|proceeds|award\w*)\b', re.I)
TOGETHER = re.compile(r'\b(together|combined|total|in all|all three|both|add(?:ed|ing)?|sum)\b', re.I)
SPAN = re.compile(r'\bwithin (?:\w+|\d+) (?:years?|months?)\b(?! of\b)', re.I)      # "within three years of that launch" names its own start


def near_figure(quote, val):
    """the parts of the quote within NEAR letters of the row's own figure (the whole quote when it is not written there)."""
    import quote_ground as qg
    if not isinstance(val, (int, float)) or isinstance(val, bool): return quote
    at = [m.start() for f in qg.value_forms(val) for m in re.finditer(r'(?<![\d.,])' + re.escape(f) + r'(?![\d]|[.,]\d)', quote)]
    return ' '.join(quote[max(0, a - NEAR):a + NEAR] for a in at) if at else quote


def look(rows, paragraphs):
    """rows: the ledger's; paragraphs: the spoken ones -> [line]."""
    out = []; flat = lambda t: re.sub(r'\s+', ' ', str(t or '')).lower().replace('\u2019', "'")
    for c in rows:
        if len(str(c.get('scope_ok') or '')) >= 10: continue
        q, about = flat(c.get('quote')), flat(f"{c.get('fact')} {c.get('quote')}")
        for s in c.get('says') or []:
            para = next((flat(p) for p in paragraphs if flat(s) in flat(p)), '')
            if not para: continue      # contract_check CLAIMS says it
            add = lambda kind, m: out.append(f'{kind}: {c.get("id")} "{str(s)[:70]}": {m}')
            said = near_figure(q, c.get('value'))
            for word, ok in SCOPE:
                m = re.search(rf'\b(?:{word})\b', said)
                if m and (re.search(r'\d', s) or word not in FIGURE) and not re.search(ok, para): add('SCOPE', f'its source says "{m.group(0)}", the paragraph does not')
            m = CASH.search(s)
            if m and REVENUE.search(about) and not CASHY.search(about): add('CASH', f'"{m.group(0)}" is spoken, the row is revenue (sales), not cash')
            if '+' in str(c.get('calc') or '') and re.search(r'\w and (?:the |its )?\w', s) and not TOGETHER.search(para): add('SUM', f'the row adds {c["calc"]}: say that the parts are taken together')
            m = SPAN.search(s)
            if m and q:
                there = re.search(r'\bwithin \w+ (?:years?|months?)\b.{0,60}?\b((?:19|20)\d\d)\b', q); year = there and there.group(1)
                before = re.findall(r'\b(?:19|20)\d\d\b', para[:para.find(m.group(0).lower())])
                if not there or not before or before[-1] != year: add('SPAN', f'"{m.group(0)}" follows {before[-1] if before else "no year"}; the source counts from {year or "a date it does not give here"}')
    return list(dict.fromkeys(out))


# the voice's limiting word (heard) -> what the screen may show for it
HEARD = [('help', r'help\w*'), ('some', r'some'), ('mainly', r'mainly|mostly|largely|partly|in part'), ('typically', r'typically|usually'), ('operating', r'operating')]
FILLER = set('the a an to of and or for in on at its his her their it is was be been that this with by from as had has have than more over not yet one now'.split())
PAID = re.compile(r'\b(?:paid|paying) (?:mission|flight|launch)', re.I)
ONE_PERSON = re.compile(r'\b(?:a|one|a lone|a single)\s+(?:[\w-]+\s+){0,2}?(?:man|woman|person|figure|founder|engineer)\b', re.I)


def words(t): return re.findall(r'[a-z]+|\d[\d,.]*', str(t).lower())


def stem(w):
    if w in ('pay', 'pays', 'paying', 'paid', 'fund', 'funds', 'funding', 'funded'): return 'pay'      # "help fund" said, "pay for" shown
    return re.sub(r'(ing|ed|es|s)$', '', w) if len(w) > 4 else w.rstrip('s')


def dropped(said, shown):
    """the limits of the spoken words `said` that the screen words `shown` leave out -> [(limit, the words around it)]."""
    have = {stem(w) for w in words(shown)}; out = []
    for name, eq in HEARD:
        if re.search(rf'\b(?:{eq})\b', shown, re.I): continue
        for m in re.finditer(rf'\b(?:{eq})\b', said, re.I):
            nxt = next((w for w in words(said[m.end():]) if w not in FILLER), None)
            if nxt and stem(nxt) in have: out.append((m.group(0).lower(), said[max(0, m.start() - 30):m.end() + 40].strip())); break
    if PAID.search(shown) and re.search(r'\brevenue\b', said, re.I) and not re.search(r'\brevenue\b', shown, re.I): out.append(('revenue', said.strip()[:90]))
    return out


def screen(video, rows):
    """visuals/SCENES.yaml -> [line]; [] for a video with no scene file."""
    import yaml, scene_plan, contract_check as cc
    v = pathlib.Path(video)
    if not scene_plan.has(v): return []
    shown = {}; made = {}; named = set()
    f = v / 'visuals/image_notes.yaml'; notes = ((yaml.safe_load(f.read_text()) or {}).get('images') or {}) if f.exists() else {}
    for sc, _, p, extra in scene_plan.pictures(v):
        sid = str(sc.get('scene')); t = p.get('text') or {}
        if t.get('who'): named.add(sid)
        if str(p.get('file', '')).startswith('visuals/backgrounds'):
            n = notes.get(pathlib.PurePosixPath(str(p.get('file'))).stem) or {}
            if n.get('people') and ONE_PERSON.search(str(n.get('note'))): made.setdefault(sid, []).append(pathlib.PurePosixPath(str(p.get('file'))).name)
        if t.get('type') != 'quote' and not t.get('who'): shown.setdefault(sid, []).extend(scene_plan.shown_text(p, extra))
    out = []
    for sc in scene_plan.scenes(v):
        sid = str(sc.get('scene')); said = str(sc.get('spoken') or ''); h = cc.norm(said)
        ids = [str(c.get('id')) for c in rows if any(cc.norm(x) in h or h in cc.norm(x) for x in c.get('says') or [] if h)]
        row = 'row ' + ', '.join(ids[:3]) if ids else 'no row'
        if len(str(sc.get('scope_ok') or '')) < 10:
            for t in dict.fromkeys([str(sc.get('headline') or '')] + shown.get(sid, [])):
                if not t.strip() or t.strip().endswith('?') or t.strip()[0] in '"\u201c': continue
                for word, around in dropped(said, t): out.append(f'SCREEN: {sid} ({row}) "{t[:70]}": the voice says "{word}" ("{around}"), the screen does not')
        if sid in named and sid in made and len(str(sc.get('people_ok') or '')) < 10:
            out.append(f'PEOPLE: {sid} ({row}) "{str(sc.get("headline"))[:60]}": {", ".join(made[sid])} shows one made-up person beside a named speaker')
    return out


def check(video):
    """-> [line], the screen's first (a short exact list), then the spoken ones."""
    import contract_check, quote_ground
    v = pathlib.Path(video); f = v / 'script.md'; rows = quote_ground.rows_of(v)
    return screen(v, rows) + (look(rows, [t for _, _, t in contract_check.read_script(f)[0]]) if f.exists() else [])


if __name__ == '__main__':
    if len(sys.argv) != 2 or not pathlib.Path(sys.argv[1]).is_dir(): sys.exit(__doc__)
    got = check(sys.argv[1]); print('\n'.join('WARN  CLAIM-WORDS ' + l for l in got) or 'PASS  CLAIM-WORDS: nothing to read'); print(f'CLAIM-WORDS: {len(got)} to read')
