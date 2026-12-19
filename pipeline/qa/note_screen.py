"""NOTE-SCREEN (PILOT_LESSONS 83; added 19 Dec 2026): the script's picture notes in [brackets] against what the picture plan puts on screen.

The viewer test reads script.md only, so a paragraph's picture note is the viewer's only view of the screens. In viewer round 8 two R14 contracts
(c96 cloud $14.1bn, c149 Starshield over $6bn) had been on screen for days, but the p46 note still said "not drawn", and the viewer failed them.
Picture notes lag the screens because a notes-only edit rule (row 72) keeps them out of the script until the next scored draft.

usage: python3 pipeline/qa/note_screen.py content/<folder> [--quiet]        (exit 1 on any FAIL)

Per body paragraph (script paragraph p = visuals/spec.py SPEC[p - HOOK_PARAGRAPHS], the same mapping check_pictures in contract_check.py uses) it
reads the text the plan draws (tags, cards, stamps, kin, quotes, notes, bars, blocks, chapter titles; every overlay except the source line) and:
  FAIL  the note says an item is "not drawn" / "not shown" / "no longer drawn", but that item's number or claim id (cNN) is on screen in the paragraph
  FAIL  a number or money figure on screen is in neither the paragraph's note nor its spoken words (years, dates, document names and source lines left out)
  WARN  a number in the note (outside its Source: line and its "not drawn" clauses) is not on screen. Not run for a paragraph that shows a chart picture or
        a cover: the numbers drawn INSIDE those images (charts.py) are not in spec.py's text, so the check cannot see them.
Numbers are compared as values with their unit (1,767M = 1.77 billion; 14.1B = $14.1 billion; "eleven" = 11), to 1.5%. Single digits without a $, % or
decimal point are left out. Hook paragraphs are not read (visuals/hook_page.py draws them). What it cannot do: read pixels, so a number inside a chart
image or a drawn background goes unchecked; that is the pictures review's (and the stills') job.
"""
import pathlib, re, runpy, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from safety_check import read_script

SCREEN_KEYS = {'t', 'big', 'kick', 'q', 's', 'n', 'r', 'title', 'a', 'b', 'v', 'label', 'good', 'bad', 'note', 'journal', 'authors', 'next', 'items', 'txt', 'rest'}
MONTHS = r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*'
WORDS = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
WORDS.update({'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100})
SCALE = {'b': 1e9, 'bn': 1e9, 'billion': 1e9, 'm': 1e6, 'million': 1e6, 'k': 1e3, 'thousand': 1e3, 'trillion': 1e12}
NUMRE = re.compile(r'(?<![A-Za-z\d.])(\$)?(\d(?:[\d,]*\d)?(?:\.\d+)?)(?:\s?(%|percent|per cent|billion|million|thousand|trillion)\b|(bn|b|m|k|x)(?![A-Za-z\d]))?', re.I)
NEG = re.compile(r'\b(?:no \w+ on the card|not on the card|not drawn|not shown|no longer drawn|no longer shown|not on screen|never shown)\b(?:\s+(?:now|here|yet|since [^;,.)]*))?', re.I)


def clean(text):
    t = re.sub(r'<[^>]*>', ' ', str(text))
    t = re.sub(r'\b\d+[A-Za-z]\d+\b', ' ', t)            # 424B4
    t = re.sub(r'\b(?:10|8|S|F)-[A-Z0-9]{1,2}\b', ' ', t)  # 10-Q, 8-K, S-1
    t = re.sub(r'\bAnalyst \d+\b', ' ', t)                  # our character's picture number
    t = re.sub(r'\b\d+(?:\s?-\s?\d+)?\s?s\b', ' ', t)         # a hold in seconds ("Held 15-20 s")
    t = re.sub(r'\b(\d+) dollars? and (\d+) cents?\b', lambda m: f'${m.group(1)}.{int(m.group(2)):02d}', t)   # spoken "2 dollars and 50 cents"
    return t


def numbers(text, spoken=False):
    """-> list of (raw, scaled, token, significant). Years, dates and single digits without a sign of money / percent / decimals are marked not significant."""
    t = clean(text); out = []
    for m in NUMRE.finditer(t):
        dollar, digits, unit1, unit2 = m.group(1), m.group(2), m.group(3), m.group(4)
        unit = (unit1 or unit2 or '').lower()
        try: raw = float(digits.replace(',', ''))
        except ValueError: continue
        scaled = raw * SCALE.get(unit, 1)
        near = t[max(0, m.start() - 9):m.start()] + '\x00' + t[m.end():m.end() + 9]
        before, after = near.split('\x00')
        date = re.search(MONTHS + r'\W*$', before, re.I) or re.match(r'\s*(?:st|nd|rd|th)?\s*' + MONTHS + r'\b', after, re.I)
        year = (not dollar and not unit and '.' not in digits and ',' not in digits and 1900 <= raw <= 2099)
        sig = bool(((dollar or unit) and (unit or len(digits.replace(',', '')) >= 2 or '.' in digits)) or '.' in digits or len(digits.replace(',', '')) >= 2) and not year and not date
        out.append((raw, scaled, m.group(0).strip(), sig))
    if spoken:
        toks = re.findall(r"[a-z]+", t.lower()); i = 0
        while i < len(toks):
            w = toks[i]
            if w in WORDS:
                v = WORDS[w]
                if w in ('twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety') and i + 1 < len(toks) and toks[i + 1] in WORDS and 0 < WORDS[toks[i + 1]] < 10:
                    v += WORDS[toks[i + 1]]; i += 1
                sc = 1
                if i + 1 < len(toks) and toks[i + 1] in SCALE: sc = SCALE[toks[i + 1]]
                out.append((float(v), v * sc, w, True))
            i += 1
    return out


def same(a, b):
    """Equal; a figure written in another unit (1,767M against 1.77 billion) may differ by rounding, 1.5%, but only from a million up (99 is not 100)."""
    if max(abs(a), abs(b)) >= 1e6: return abs(a - b) <= 0.015 * max(abs(a), abs(b))
    return abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1)


def covers(pool, n):
    return any(same(n[0], p[0]) or same(n[1], p[1]) or same(n[0], p[1]) or same(n[1], p[0]) for p in pool)


def screen_texts(entry):
    """-> [(overlay kind, text)] for every overlay of a plan entry, source lines left out."""
    out = []
    def walk(x, key=None):
        if isinstance(x, str):
            if key in SCREEN_KEYS: yield x
        elif isinstance(x, dict):
            for k, val in x.items(): yield from walk(val, k)
        elif isinstance(x, (list, tuple)):
            for val in x: yield from walk(val, key)
    for st in entry.get('steps', []):
        for o in st:
            if not isinstance(o, dict) or o.get('k') == 'src': continue
            for s in walk(o): out.append((o.get('k', '?'), re.sub(r'<[^>]*>', ' ', s).strip()))
    return [(k, s) for k, s in out if s]


def has_chart(entry):
    for st in entry.get('steps', []):
        for o in st:
            if isinstance(o, dict) and 'cv_' in str(o.get('big', '')): return True
    return str(entry.get('bg', '')).startswith('ch_') or any(str(o.get('bg', '')).startswith('ch_') for st in entry.get('steps', []) for o in st if isinstance(o, dict))


def neg_regions(note):
    """The text each 'not drawn' phrase speaks of. At the start of a sentence or parenthesis ("Not drawn now, kept here ...: items") it runs to the next
    "Source:" or the end; after a subject ("the 99% cost aim is not drawn") it is the clause before it, back to the last ; ( or sentence start."""
    body = re.split(r'\bSource:', note)[0]
    regs = []
    for m in NEG.finditer(body):
        pre = body[:m.start()]
        if pre.count('(') > pre.count(')') and re.search(r'\(\s*$', pre):          # "(no total on the card: ...)": to the closing bracket
            rest, depth, end = body[m.end():], 1, 0
            for end, ch in enumerate(rest):
                depth += (ch == '(') - (ch == ')')
                if depth == 0: break
            regs.append(rest[:end])
        elif re.search(r'(?:^|[.(;\]]\s*)$', pre) or not pre.strip():
            regs.append(body[m.end():])
        else:
            cut = max(pre.rfind('('), pre.rfind(';'), pre.rfind('. '), pre.rfind(': '), -1)
            regs.append(pre[cut + 1:])
    return regs


def analyse(spoken, spec, hook):
    S = spec.get('SPEC', [])
    res = []
    if len(spoken) - hook != len(S):
        return [('WARN', None, f'the script has {len(spoken) - hook} paragraphs after the hook but the plan {len(S)} entries: not compared (contract_check PICTURES says it)')]
    for i, e in enumerate(S):
        p = i + hook; sec, note, say = spoken[p]
        texts = screen_texts(e); screen = ' | '.join(s for _, s in texts)
        scr = [n for n in numbers(screen)]
        regs = neg_regions(note)
        # 1. "not drawn" items that are drawn
        for reg in regs:
            ids = set(re.findall(r'\bc\d{2,3}\b', reg)); seen = set()
            for n in numbers(reg):
                if not n[3]: continue
                hit = [s for s in scr if (same(s[0], n[0]) or same(s[1], n[1])) and s[3]]
                if hit and n[2] not in seen:
                    seen.add(n[2])
                    ctx = next((s for k, s in texts if hit[0][2] in s), screen)
                    res.append(('FAIL', p, f'the note says "not drawn" for a clause with {n[2]} ("{reg.strip(' ,:;')[:50]}...") but {n[2]} is on screen: "{ctx[:80]}"'))
            for cid in ids:
                if re.search(r'\b' + cid + r'\b', screen): res.append(('FAIL', p, f'the note says {cid} is not drawn but {cid} is on screen'))
        # 2. on-screen numbers the viewer cannot find in the note or the words
        notebody = re.split(r'\bSource:', note)[0]
        pool = numbers(note, True) + numbers(say, True)
        flagged = set()
        for k, s in texts:
            for n in numbers(s):
                if n[3] and not covers(pool, n) and n[2] not in flagged:
                    flagged.add(n[2]); res.append(('FAIL', p, f'{n[2]} is on screen ("{s[:60]}") but is in neither the note nor the spoken words'))
        # 3. note numbers not on screen
        if not has_chart(e):
            keep = notebody
            for reg in regs: keep = keep.replace(reg, ' ')
            shown = scr + numbers(say, True)[:0]
            flagged = set()
            for n in numbers(keep):
                if n[3] and not covers(scr, n) and n[2] not in flagged:
                    flagged.add(n[2]); res.append(('WARN', p, f'{n[2]} is in the note but not on screen (note: "{keep.strip()[:60]}...")'))
    return res


def main(folder, quiet=False):
    v = pathlib.Path(folder).resolve()
    f = v / 'visuals/spec.py'
    if not f.exists(): print('NOTE-SCREEN: no visuals/spec.py yet: nothing to compare'); return 0
    spoken, _, _ = read_script(v / 'script.md')
    spec = runpy.run_path(str(f))
    res = analyse(spoken, spec, spec.get('HOOK_PARAGRAPHS', 0))
    for lvl, p, msg in res:
        tag = f'p{p} ({spoken[p][0][:28]})' if p is not None else ''
        print(f'{lvl:4}  NOTE-SCREEN: {tag}: {msg}'.replace(': : ', ': '))
    fails = sum(l == 'FAIL' for l, _, _ in res); warns = sum(l == 'WARN' for l, _, _ in res)
    if not quiet or fails: print(f'NOTE-SCREEN: {fails} FAIL, {warns} WARN ({len(spoken) - spec.get("HOOK_PARAGRAPHS", 0)} body paragraphs read)')
    return fails


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a: print(__doc__); sys.exit(2)
    sys.exit(1 if main(a[0], '--quiet' in sys.argv) else 0)
