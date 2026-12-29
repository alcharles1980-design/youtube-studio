"""Facts-unchanged check after a rewrite (13 Dec 2026, from the ChatGPT-prompt review, item 1).

A flow rewrite must change HOW a thing is said, never WHAT is claimed. This lists every number, year, money amount,
percentage, date, name and quote that appears in one version of the spoken script but not the other, with the
sentence it sits in, so a person (or the fact reviewer) can confirm each change was intended.

usage:  python fact_diff.py OLD NEW [--screens FOLDER]   (also: python fact_diff.py selftest)
        (added 14 Dec 2026, setup review) The last section lists text drawn on screen (visuals/spec.py, visuals/hook_page.py of FOLDER; default:
        the folder of NEW when NEW is content/<folder>/script.md) that still holds words or figures the script no longer says: a screen card left behind
        after a rewrite (INBOX i006; pilot lesson 31). It is a list to read, not a verdict, and it counts toward the exit code.
        OLD / NEW = a script.md path, or git:REV:path (e.g. git:HEAD~3:content/x/script.md)
Exit code 1 if anything changed (so it can gate a pipeline); 0 if the facts are identical.
"""
import re, subprocess, sys
from collections import Counter

MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
SKIP_NAMES = {'The', 'A', 'An', 'And', 'But', 'So', 'In', 'On', 'At', 'It', 'He', 'She', 'They', 'We', 'You', 'That',
              'This', 'What', 'When', 'Why', 'How', 'If', 'Then', 'Even', 'Our', 'His', 'Its', 'One', 'First', 'Second',
              'Third', 'Last', 'By', 'From', 'For', 'With', 'As', 'Most', 'Some', 'No', 'Nobody', 'There', 'Years',
              'Picking', 'Imagine', 'Every', 'Let', 'Over', 'Insurers', 'Here', 'To', 'Much', 'Then', 'Looking', 'Strip', 'Know',
              'Decades', 'Instead', 'Because', 'After', 'Before', 'Once', 'Both', 'Each', 'Many', 'Plenty', 'Big', 'Calm', 'Academics'}


def read(spec):
    if spec.startswith('git:'):
        _, rev, path = spec.split(':', 2)
        return subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, text=True, check=True).stdout
    return open(spec).read()


def spoken(md):
    """Only the narration: lines of the form '[visual note] spoken text', before the Sources section."""
    md = md.split('\n## Sources')[0].split('\n## Changes')[0]
    out = []
    for line in md.splitlines():
        m = re.match(r'^\[[^\]]*\]\s*(.+)$', line)
        if m:
            out.append(m.group(1))
    return out


def sentences(lines):
    s = []
    for l in lines:
        s += [x.strip() for x in re.split(r'(?<=[.?!])\s+(?=[A-Z0-9"])', l) if x.strip()]
    return s


def facts(sent):
    f = []
    t = sent.replace(',', '')
    for m in re.finditer(r'\$?\d+(?:\.\d+)?\s*(?:percent|percentage points|%|billion|million|thousand|cents|dollars)?', t):
        f.append(('number', re.sub(r'\s+', ' ', m.group(0)).strip()))
    for m in re.finditer(rf'\b(?:{MONTHS})\s+\d+(?:st|nd|rd|th)?\b', sent):
        f.append(('date', m.group(0)))
    for m in re.finditer(r'"([^"]{3,})"', sent):
        f.append(('quote', m.group(1)))
    words = re.findall(r"\b[A-Z][a-zA-Z'’\-]+(?:\s+[A-Z][a-zA-Z'’\-]+)*", sent)
    for i, w in enumerate(words):
        first = sent.lstrip('"').startswith(w)
        parts = [re.sub(r"['’]s$", '', p) for p in w.split() if p not in SKIP_NAMES]
        if not parts or (first and len(w.split()) == 1):
            continue
        f.append(('name', ' '.join(parts)))
    for m in re.finditer(r'\b(?:never|always|every|all|none|no one|only|first|largest|best|worst)\b', sent, re.I):
        f.append(('absolute', m.group(0).lower()))
    return f


def index(lines):
    c, where = Counter(), {}
    for s in sentences(lines):
        for k in facts(s):
            c[k] += 1
            where.setdefault(k, s)
    return c, where


def sources(md):
    s = md.split('\n## Changes')[0].split('\n## Sources', 1)      # a change log quotes old words on purpose (INBOX i105)
    return [l for l in s[1].splitlines() if l.strip()] if len(s) > 1 else []


INTRO = re.compile(r'(?:\b(?:said|spoken|spoke|voiced|read|reads|says|said now|now said|now reads|now says|now|spoken now)\s+as|\bnow(?: reads| says| said)?|\bspoken:)\s*[:,]?\s*$', re.I)


def _words(s):
    return re.sub(r"[^a-z0-9$%' ]+", ' ', s.lower().replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')).split()


def sources_quotes_not_spoken(md, min_words=4):
    """15 Dec 2026. Double-quoted fragments of min_words+ words in the Sources section that the note introduces as SPOKEN ("said as",
    "spoken as", "now reads", "now ...", "spoken:" just before the opening quote) and that do not occur in the spoken text: a Sources
    note that quotes narration the script no longer says (a rewrite that left the note behind). Quotes of filings and speeches carry no such
    introduction and are left alone (the 6+ word quotes of this video's Sources were 127; 33 of them are filing wording, so a plain
    length rule floods). Compared as lower-case words with punctuation dropped; a fragment with "..." is checked piece by piece.
    -> list of (fragment, Sources line)."""
    spk = ' ' + ' '.join(_words(' '.join(spoken(md)))) + ' '
    out = []
    for line in sources(md):
        for m in re.finditer(r'"([^"]+)"', line):
            if not INTRO.search(line[max(0, m.start() - 40):m.start()]): continue
            for piece in re.split(r'\.{2,}|\u2026', m.group(1)):
                w = _words(piece)
                if len(w) >= min_words and ' ' + ' '.join(w) + ' ' not in spk: out.append((piece.strip(), line))
    return out


def _content_words(t):
    STOP = {'the', 'a', 'an', 'of', 'to', 'and', 'in', 'on', 'at', 'it', 'that', 'is', 'was', 'for', 'by', 'with', 'as', 'he', 'his', 'they', 'their', 'its', 'be', 'had', 'have',
            'from', 'this', 'what', 'you', 'but', 'so', 'or', 'not', 'are', 'were', 'than', 'then', 'there', 'which', 'who', 'one', 'out', 'up', 'all'}
    return [w for w in _words(t) if w not in STOP]


def deleted_phrases(old_md, new_md, n=3):
    """-> (phrases, figures): word groups of n content words and figures (22.5, 31x, $6.9) the OLD spoken text has and the NEW one does not."""
    oldt, newt = ' '.join(spoken(old_md)), ' '.join(spoken(new_md))
    grams = lambda t: {' '.join(w[i:i + n]) for w in [_words(t)] for i in range(len(w) - n + 1)}
    whole = ' ' + ' '.join(_words(new_md)) + ' '            # deleted from the script entirely (its Sources notes still hold it: then it is not "gone")
    gone = {g for g in grams(oldt) - grams(newt) if len(_content_words(g)) >= 2 and f' {g} ' not in whole}
    figs = lambda t: set(re.findall(r'(?<![\w.-])\d[\d,]*(?:\.\d+)?(?![\w-])', t.replace('$', ' ')))
    allnew = figs(new_md)
    return gone, {f for f in figs(oldt) - allnew if len(f.replace(',', '').replace('.', '')) >= 3 or '.' in f}


def screen_leftovers(old_md, new_md, folder):
    """On-screen text of FOLDER's spec.py / hook_page.py (its string literals) that holds a phrase or a figure the script deleted since OLD.
    A literal that is still in the NEW spoken text word for word is not listed. -> [(file, line number, literal, why)]."""
    import pathlib
    gone, figs = deleted_phrases(old_md, new_md)
    now = ' ' + ' '.join(_words(' '.join(spoken(new_md)))) + ' '
    out = []

    def judge(name, no, lit):
        w = ' '.join(_words(lit))
        if not w or w.replace(' ', '').isdigit() or ' * ' in lit or lit.lower().startswith('source'): return
        hit = next((g for g in sorted(gone) if f' {g} ' in f' {w} ' and f' {g} ' not in now), None)
        why = f'holds the deleted words "{hit}"' if hit else None
        if not why:
            fg = next((x for x in sorted(figs) if re.search(rf'(?<![\w.-]){re.escape(x)}(?![\w-])', lit)), None)
            if fg: why = f'holds the figure {fg}, which the script no longer says'
        if why: out.append((name, no, lit[:90], why))
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
    if scene_plan.has(folder):      # the film's words are in the scene file and the graphics file; spec.py's are another film's
        for where, text in scene_plan.screen_texts(folder):
            if len(text) >= 6: judge('SCENES.yaml', where, text)
        return out
    for name in ('spec.py', 'hook_page.py'):
        f = pathlib.Path(folder) / 'visuals' / name
        if not f.is_file(): continue
        for no, line in enumerate(f.read_text(errors='ignore').splitlines(), 1):
            for m in re.finditer(r"'([^'\n]{6,})'|\"([^\"\n]{6,})\"", line): judge(name, no, m.group(1) or m.group(2))
    return out


def main(old, new, screens=None):
    O, N = read(old), read(new)
    so, sn = set(sources(O)), set(sources(N))
    src_changed = sorted(so ^ sn)
    co, wo = index(spoken(O))
    cn, wn = index(spoken(N))
    gone = co - cn
    added = cn - co
    rep = [f'# Fact diff: {old} -> {new}', '',
           f'{sum(gone.values())} fact mentions gone, {sum(added.values())} new. '
           'Each must be an intended change; numbers, dates, names and quotes may only change if the source says so.', '']
    for title, c, w in (('Gone (in the old version, not the new)', gone, wo), ('New (in the new version, not the old)', added, wn)):
        rep.append(f'## {title}')
        order = {'number': 0, 'date': 1, 'quote': 2, 'name': 3, 'absolute': 4}
        for (kind, val), n in sorted(c.items(), key=lambda x: (order[x[0][0]], x[0][1])):
            rep.append(f'- **{kind}** `{val}`{" x" + str(n) if n > 1 else ""}: {w[(kind, val)][:160]}')
        rep.append('')
    rep.append('## Sources lines changed (a Sources note edited to match a rewrite is a warning sign: re-read the source, N12)')
    for l in src_changed:
        rep.append(('- removed: ' if l in so else '- added: ') + l[:200])
    rep.append('')
    rep.append('## SOURCES QUOTES NOT IN THE SCRIPT (WARN: a Sources note introduced as spoken ("said as", "now", "spoken") whose quoted words the narration does not say)')
    sq = sources_quotes_not_spoken(N)
    for frag, line in sq: rep.append(f'- WARN "{frag[:120]}": in `{line[:100]}`')
    if not sq: rep.append('- none')
    rep.append('')
    rep.append('## ON-SCREEN TEXT HOLDING WORDS THE SCRIPT NO LONGER SAYS (spec.py / hook_page.py; a card left behind after a rewrite, i006: read each, fix or answer)')
    import pathlib
    folder = screens or (str(pathlib.Path(new).parent) if not new.startswith('git:') and pathlib.Path(new).parent.joinpath('visuals').is_dir() else None)
    left = screen_leftovers(O, N, folder) if folder else []
    for name, no, lit, why in left: rep.append(f'- {name}:{no} "{lit}": {why}')
    if not folder: rep.append('- not checked: no folder with visuals/ (give --screens FOLDER)')
    elif not left: rep.append('- none')
    rep.append('')
    rep.append('Note: a number can keep its value but change what it refers to ("$10,000 of savings" vs "$10,000 invested");')
    rep.append('this tool cannot see that. The reviewer reads every changed sentence that holds a number against Sources.')
    print('\n'.join(rep))
    return 1 if (gone or added or src_changed or left) else 0


def selftest():
    base = '# t\n\n## Hook\n[note] It sold more than it ever had before. Huang spoke for the company.\n\n## Sources\n'
    ok = lambda src: sources_quotes_not_spoken(base + src)
    bad = []
    if ok('- Hook: said as "It sold more than it ever had" (c1)\n'): bad.append('a spoken quote that is in the script was flagged')
    if [f for f, _ in ok('- Hook: said as "It sold less than it ever had" (c1)\n')] != ['It sold less than it ever had']: bad.append('a said-as quote the script does not say was not flagged')
    if not ok('- Hook: now "Huang spoke for the whole company" (c1)\n'): bad.append('"now" intro not flagged')
    if ok('- Hook: the 10-K says "which it sold less than it ever had before" (c1)\n'): bad.append('a filing quote with no spoken intro was flagged')
    if ok('- Hook: narration\n\n## Changes\n- said as "It sold less than it ever had"\n'): bad.append('an old wording in the change log was flagged as a stale Sources note')
    if ok('- Hook: said as "It sold" (c1)\n'): bad.append('a fragment under 4 words was flagged')
    if ok('- Hook: said as "It sold more ... Huang spoke for the company" (c1)\n'): bad.append('an ellipsis fragment with both pieces spoken was flagged')
    if ok('- Hook: said as "It sold more than it ever had before" and not "sold nothing at all today" (c1)\n'): bad.append('a later quote with no intro was flagged')
    # on-screen text left behind (setup review, 14 Dec 2026)
    import tempfile, pathlib
    old_md = '# t\n\n## Hook\n[n] The chip was the very first GPU the world had seen in 1999.\n[n] It sold 215.9 billion dollars.\n'
    new_md = '# t\n\n## Hook\n[n] The chip was a GPU.\n[n] It sold 215.9 billion dollars.\n'
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / 'visuals').mkdir(); (pathlib.Path(d) / 'visuals/spec.py').write_text("CARD = 'THE VERY FIRST GPU THE WORLD HAD SEEN'\nOK = 'It sold 215.9 billion dollars.'\nFIG = 'IN 1999'\n")
        got = screen_leftovers(old_md, new_md, d)
        if not any('very first gpu' in w.lower() or 'first gpu' in w.lower() for _, _, _, w in got): bad.append('a screen card with deleted words was not listed')
        if any(l == 'OK' or 'It sold' in lit for _, l, lit, _ in got): bad.append('a screen card the script still says was listed')
        if not any('1999' in w for _, _, _, w in got): bad.append('a screen card with a deleted figure was not listed')
        if screen_leftovers(old_md, old_md, d): bad.append('nothing deleted, yet a card was listed')
    print('fact_diff selftest:', 'PASS' if not bad else 'FAIL ' + '; '.join(bad)); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['selftest']: sys.exit(selftest())
    scr = None
    if '--screens' in a: i = a.index('--screens'); scr = a[i + 1]; a = a[:i] + a[i + 2:]
    if len(a) != 2: sys.exit(__doc__)
    sys.exit(main(a[0], a[1], scr))
