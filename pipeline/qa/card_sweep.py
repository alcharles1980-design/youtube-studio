#!/usr/bin/env python3
"""card_sweep.py: the on-screen texts of a scene plan that a machine can question, listed for the early card read (30 Dec 2026).

  python3 pipeline/qa/card_sweep.py content/<folder> [--all]     reads visuals/SCENES.yaml and claims.yaml; --all also lists every on-screen text

Advice and preparation: no check or gate calls it. FAIL (exit 1) only where the machine is sure; WARN is a question for a reader; exit 2: the plan or the ledger cannot be read, or holds nothing.
  PERIOD     FAIL  the card names months ("July to September") and its sentence names other months ("first nine months"); WARN when either says "fiscal"
  FRAGMENT   FAIL  a headline or card ending on "the", "and"... ("Series A" is whole); WARN ending on "of" or "to"
  QUOTE      FAIL  a quote card whose words are not one unbroken part of any ledger quote or of the spoken words; WARN only a row it does not cite has them
  TWOFORMS   WARN  money figures close enough to be one figure rounded two ways ($901BN and $900 billion), on one screen or two
  WALL       WARN  more words than can be read in the picture's time
  ABSENT     WARN  "not given / not named / unknown / blacked out": open the source and check it is really absent
It cannot judge meaning. A clean list is not a fact read (pipeline/qa/early_card_read_prompt.md)."""
import pathlib, re, sys, yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_check

SAME = 0.005        # two money figures closer than this are one figure rounded two ways ($901bn/$900bn yes; $121bn/$120bn no)
WPS, LONG, MANY = 5.0, 12, 30      # WALL: over WPS words a second when there are LONG words or more, or over MANY words at any length
MONTH = dict(jan=1, feb=2, mar=3, apr=4, may=5, jun=6, jul=7, aug=8, sep=9, oct=10, nov=11, dec=12)
M = r'(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b'
COUNT = dict(three=3, six=6, nine=9)
ORDINAL = dict(first=1, second=2, third=3, fourth=4)
CUT = re.compile(r'\b(a|an|the|and|or|its|their|our|than|because)$', re.I)
LETTERED = re.compile(r'\b(series|class|grade|plan|type|tier) a$', re.I)      # "Series A" is a name, not a cut
ABSENT = re.compile(r'\b(not (?:been )?(?:given|published|named|known|stated|disclosed|said|shown)|unnamed|unknown|undisclosed|withheld|blacked[- ]out|redacted|nobody knows|no one knows)\b', re.I)
MONEY = re.compile(r'\$\s?(\d[\d,]*(?:\.\d+)?)(?:\s?(trillion|billion|million|tn|bn|m)\b)?', re.I)
SCALE = {'trillion': 1e12, 'tn': 1e12, 'billion': 1e9, 'bn': 1e9, 'million': 1e6, 'm': 1e6, None: 1}
# the keys of a graphic that are drawn as words or figures (a row id, a colour or an arrival cue is not)
DRAWN = ('title', 'label', 'shown', 'big', 'small', 'text', 'words', 'by', 'bars', 'rings', 'terms', 'lines', 'items', 'points', 'steps')


def drawn(x):
    if isinstance(x, dict): return [s for k, v in x.items() if k in DRAWN for s in drawn(v)]
    if isinstance(x, list): return [s for v in x for s in drawn(v)]
    return [str(x)] if x not in (None, '') else []


def norm(s):
    return ' '.join(re.sub(r'[^a-z0-9$% ]', ' ', re.sub(r"['’]", '', str(s).lower())).split())


def months(text):
    """every stretch of months the text names, as (first month, last month)."""
    # lower-case "may" and "march" are verbs, not months
    t = re.sub(r'\b(may|march)\b', '_', str(text)).lower(); found = set()
    for a, b in re.findall(rf'\b{M}(?: 20\d\d)? (?:to|and|-|through) {M}', t): found.add((MONTH[a[:3]], MONTH[b[:3]]))
    for n, end in re.findall(rf'\b(three|six|nine) months (?:to|ended|ending)(?: \d+)? {M}', t): found.add(((MONTH[end[:3]] - COUNT[n]) % 12 + 1, MONTH[end[:3]]))      # three months to January start in November
    for n in re.findall(r'\bfirst (three|six|nine) months\b', t): found.add((1, COUNT[n]))
    for q in re.findall(r'\b(first|second|third|fourth) quarter\b', t): found.add((3 * ORDINAL[q] - 2, 3 * ORDINAL[q]))
    return found


def sentences_of(spoken, span):
    """the spoken sentences the picture's own words come from (the words themselves when they are not found)."""
    spoken, span = str(spoken or ''), str(span or '')
    i = spoken.find(span) if span else -1
    if i < 0: return span or spoken
    out = [m[0] for m in re.finditer(r'.+?(?:[.!?](?=\s|$)|$)', spoken, re.S) if m.start() < i + len(span) and m.end() > i]
    return ' '.join(out)


def money(text):
    """[(value, the form as written)] of every money figure; "billion" and "bn" are one form."""
    out = []
    for m in MONEY.finditer(str(text)):
        unit = (m[2] or '').lower() or None
        tag = {'billion': 'bn', 'million': 'm', 'trillion': 'tn'}.get(unit, unit or '')
        out.append((float(m[1].replace(',', '')) * SCALE[unit], f'${m[1]}{tag}'))
    return out


def card_of(p):
    """-> (every text of the picture, the words a viewer has to read)."""
    t = p.get('text') or {}; g = p.get('graphic') or {}
    hidden = drawn(g)
    extra = [str(t[k]) for k in ('small', 'who', 'when', 'where') if t.get(k)]
    every = [str(t.get('words', ''))] + extra + hidden
    # a drawn chart or sum replaces the plan's words (they are hidden when they repeat it), and a quote is heard as it shows
    read = ([] if g else [str(t.get('words', ''))]) + [str(t.get('small', ''))] + hidden
    return every, ' '.join(read).split()


def quote_parts(words):
    m = re.search(r'["“](.+)["”]', words, re.S)
    return [norm(x) for x in re.split(r'\.\.\.|…|\[[^\]]*\]', m[1] if m else words) if norm(x)]


def sweep(video):
    """-> ([(level, rule, where, message)], [(where, text)]). ValueError when the plan cannot be read."""
    video = pathlib.Path(video).resolve()
    scenes, why = scene_check.load_scenes(video / 'visuals/SCENES.yaml')
    if scenes is None: raise ValueError(why)
    try:
        d = yaml.safe_load((video / 'claims.yaml').read_text())
        rows = {str(r['id']): r for r in (d.get('claims') if isinstance(d, dict) else d) or []}
    except (OSError, yaml.YAMLError, KeyError, TypeError) as e: raise ValueError(f'claims.yaml cannot be read ({type(e).__name__})')
    if not rows: raise ValueError('claims.yaml has no rows')
    if not any(sc.get('pictures') for sc in scenes): raise ValueError('visuals/SCENES.yaml has no pictures')
    out, texts, figures = [], [], []
    add = lambda *a: out.append(a) if a not in out else None

    def fragment(where, s):
        bare = re.sub(r'[\s.,:;…"”’\']+$', '', str(s))
        if CUT.search(bare) and not LETTERED.search(bare): add('FAIL', 'FRAGMENT', where, f'ends on "{bare.split()[-1]}": {s}')
        elif re.search(r'\b(to|of)$', bare, re.I): add('WARN', 'FRAGMENT', where, f'ends on "{bare.split()[-1]}", cut off? {s}')

    for sc in scenes:
        name = str(sc.get('scene', '')); head = str(sc.get('headline', '')); source = str(sc.get('source_line', ''))
        if head:
            texts.append((name, head)); fragment(name, head)
            for m in ABSENT.finditer(head): add('WARN', 'ABSENT', name, f'"{m[0]}": {head}')
        for p in sc.get('pictures') or []:
            t = p.get('text') or {}; pid = pathlib.PurePosixPath(str(p.get('file', ''))).stem; words = str(t.get('words', ''))
            every, read = card_of(p); blob = ' · '.join(every)
            texts += [(pid, s) for s in every if s]
            for s in (words, str(t.get('small', ''))):
                if s and not t.get('who') and t.get('type') != 'quote': fragment(pid, s)
            for m in ABSENT.finditer(blob): add('WARN', 'ABSENT', pid, f'"{m[0]}": {words}')

            said = sentences_of(sc.get('spoken'), p.get('words'))
            shows = ' · '.join([words] + drawn(p.get('graphic') or {}))
            mine, theirs = months(shows), months(said)
            if mine and theirs and not mine & theirs:
                # a fiscal quarter or year need not start in January: the machine is not sure then
                add('WARN' if 'fiscal' in (shows + said).lower() else 'FAIL', 'PERIOD', pid, f'the card says months {sorted(mine)}, the sentence says {sorted(theirs)}: {words} / {said}')

            cited = [rows[str(r)] for r in p.get('rows') or [] if str(r) in rows]
            if (t.get('who') or t.get('type') == 'quote') and words:
                parts = quote_parts(words)
                inside = lambda hay: any(all(f' {x} ' in f' {norm(h)} ' for x in parts) for h in hay)      # whole words
                if not inside([r.get('quote') or '' for r in cited]):
                    if inside([r.get('quote') or '' for r in rows.values()] + [sc.get('spoken') or '']):
                        # a plan whose pictures name no rows cannot be held to "a cited row"
                        if cited: add('WARN', 'QUOTE', pid, f'the words are not in the quote of a row the picture cites: {words}')
                    else: add('FAIL', 'QUOTE', pid, f'not one unbroken part of a ledger quote or of the spoken words: {words}')

            secs = scene_check.number(p.get('seconds'))
            n = len(read)
            if not t.get('who') and secs and ((n >= LONG and n / secs > WPS) or n > MANY):
                add('WARN', 'WALL', pid, f'{n} words in {secs:g} s: {words}')

            here = money(' · '.join([head, words, str(t.get('small', ''))] + drawn(p.get('graphic') or {})))
            figures += [(v, f, pid) for v, f in here]
            for v, f in here:
                for w, g in here:
                    if w < v <= w * (1 + SAME): add('WARN', 'TWOFORMS', pid, f'{g} and {f} on one screen: {words}')

    seen = {}
    for v, f, pid in figures: seen.setdefault(v, {}).setdefault(f, pid)
    chains = []
    for v in sorted(seen):
        if chains and v <= chains[-1][-1] * (1 + SAME): chains[-1].append(v)
        else: chains.append([v])
    for c in chains:
        if len(c) > 1:
            add('WARN', 'TWOFORMS', '', ' and '.join(f'{f} ({pid})' for v in c for f, pid in seen[v].items()) + ': one figure rounded two ways?')
    return out, texts


def main(argv):
    args = [a for a in argv if a != '--all']
    if len(args) != 1: print(__doc__); return 2
    try: found, texts = sweep(args[0])
    except ValueError as e: print(f'card_sweep: NOT READ: {e}'); return 2
    if '--all' in argv:
        for where, s in texts: print(f'TEXT  {where:14} {s}')
    for level, rule, where, msg in sorted(found, key=lambda x: x[0]): print(f'{level:5} {rule:9} {where:14} {msg}')
    fails = sum(f[0] == 'FAIL' for f in found)
    v = pathlib.Path(args[0])
    d = yaml.safe_load((v / 'claims.yaml').read_text())
    pictures = sum(len(sc.get('pictures') or []) for sc in scene_check.load_scenes(v / 'visuals/SCENES.yaml')[0])
    print(f'card_sweep: read {pictures} picture(s) and {len(d.get("claims") if isinstance(d, dict) else d)} ledger row(s)')
    print(f'card_sweep: {len(texts)} on-screen texts, {fails} FAIL, {len(found) - fails} WARN')
    return 1 if fails else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
