"""NUM: every number the narration says is followed, in the same or the next sentence, by what it means in plain terms.

Albert, 19 Dec 2026 18:01 ET: "We need to always summarize when explaining financial numbers / What this means and why its
important - explained / Make this a standing rule for all videos" (channel/RULES.md R16). 22 Dec 2026 22:49 ET: "we must
make sure that when we do present numbers, we also explain what they mean in literal terms" (memory/CORRECTIONS.md).

ADVICE, NOT A GATE (29 Dec 2026): no other check runs it. On the SpaceX v6 script it lists 28 of 41 numbers, many of them fine to the ear (a contract's size, a
launch count); the writer reads the list and explains the ones a listener would stop at (R16 stands).

usage: python3 pipeline/qa/number_meaning.py content/<folder> [--script FILE] [--json] [--judge FILE]
exit 0 = no FAIL; 1 = a number with no meaning (or a bad numbers.yaml row); 2 = the check could not run (never read as a pass).
Strict (FAIL) for videos dated STRICT_FROM or later, and for a folder with no date; older published videos get WARN lines only.

A meaning is a marker WITH something to compare against: "4.6 times what it sold", "one in every eight", "for every dollar",
"up from 0.6", "about as much as ...", "that means ...". A marker after the figure in its own sentence counts, or one that runs
into the figure ("more than the 14.6 billion"), or one anywhere in the next sentence of the same section. "After the figure"
means in the same clause: at most eight words on, with no and / but / while / because ... or ; : between (our choice, 24 Dec 2026). "more than 16 billion"
is a hedge, not a comparison, and "15 billion a year" is the same amount said again: neither counts.
Ignored: dates, years, lengths of time, names with digits (Falcon 9, H100, 10-K), ordinals, list counts of ten or less with no
money or unit. A rare unit or term (gigawatt, basis point, bond, securities) is explained where it first appears.

The pattern cannot judge sense ("That is more than any pizza." has a marker and a comparator). So a pass is never final:
every number that passed, on a pattern or on the writer's row, is printed as a JUDGE line with its sentences, and --judge FILE
writes that list for whoever judges them.
Known limits, all listed for the reviewer: a marker about something else in the same clause or anywhere in the next sentence;
"for every dollar" counts for every figure of its sentence; "in 2000 homes" is read as a year.

Every figure is already in claims.yaml with its source (pipeline/qa/contract_check.py FAILs a figure in digits with no row),
so numbers.yaml holds only what this check cannot see. contract_check only WARNs on an amount written in words, so here one
that is in neither file is a FAIL (our choice, 24 Dec 2026).

content/<folder>/numbers.yaml is where the writer answers:
  meanings:   # a meaning said in words this check does not know
    - {sentence: "<words of the figure's sentence>", figure: "278 million dollars", meaning: "<the whole meaning sentence, same or next>",
       type: ratio|per|change|everyday|consequence, claim: c10}      # claim: the ledger row; needed when the meaning holds a number
  accept:     # a number that is let stand, with the reason
    - {sentence: "<words of the sentence>", figure: "300 kilometres", reason: "<why, at least 20 characters>"}
A row whose sentence or figure is no longer in the script is a FAIL (stale)."""
import json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from safety_check import read_script, sentences

STRICT_FROM = '2026-12-17'      # the first video judged by R16 before it shipped (SpaceX); Buffett and NVIDIA are published
MONTH = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
ONES = 'one|two|three|four|five|six|seven|eight|nine'
TEENS = 'ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen'
TENS = 'twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety'
SCALE = 'hundred|thousand|million|billion|trillion'
BIG = set(f'{TEENS}|{TENS}|{SCALE}|dozen'.split('|')) - {'ten'}      # word numbers over ten
WORDNUM = rf'(?:{ONES}|{TEENS}|{TENS}|dozen|{SCALE})'
TIME = r'(?:seconds?|minutes?|hours?|days?|weeks?|months?|quarters?|years?)'
MONEY = r'(?:dollars?|cents?|pounds|euros|yuan|yen)'
UNIT = rf'(?:percentage points|percent|per cent|%|{MONEY}|kilometres?|kilometers?|km|miles?|metres?|tonnes?|tons?|kilograms?|kg|gigawatts?|megawatts?|terawatts?|basis points?|times|{TIME})'
MASKS = [rf'\b\d{{1,2}}(?:st|nd|rd|th)? (?:of )?{MONTH}(?: \d{{4}})?', rf'\b{MONTH} \d{{1,2}}(?:st|nd|rd|th)?(?:,? \d{{4}})?\b', rf'\b{MONTH} \d{{4}}\b',
         r'\b\d+(?:st|nd|rd|th)\b', r'\b[A-Za-z]+-?\d+[A-Za-z0-9]*\b', r'\b\d+-?[A-Z]+[A-Za-z0-9]*\b', r'\b[Cc]hapter \d{1,2}\b', r'\b(?:[Aa]t(?: age)?|[Aa]ged) \d{1,2}(?=,? (?:his|her)\b)',
         # a year: after a date word, at the start of the sentence, or closing its clause; "hired 2000 people" is a count
         rf'(?:(?<=^)|(?<=\b[Ii]n )|(?<=\b[Oo]f )|(?<=\b[Bb]y )|(?<=\b[Ss]ince )|(?<=\b[Ff]rom )|(?<=\bto )|(?<=\b[Uu]ntil )|(?<=\b[Dd]uring )|(?<=\byear )|(?<=\blate )|(?<=\bearly )|(?<=\bmid )|(?<=\band )|(?<=\bor )|(?<=\b[Bb]efore )|(?<=\b[Aa]fter )|(?<=\bearly as )|(?<=\blate as ))(?:19|20)\d\d\b(?![.,]\d)(?!\s(?:{UNIT}|{SCALE})\b)',
         rf'(?<![$£€\d.,])\b(?:19|20)\d\d\b(?=\s*(?:[,.;:)?!"”]|$))(?![.,]\d)']
DIGIT = re.compile(rf'(?<![\w.])[$£€]?\d(?:[\d,]*\d)?(?:\.\d+)?(?:bn|m|k|x)?(?![\w])(?:\s?(?:{SCALE})\b)?(?:\s?(?:{UNIT})(?![a-z]))?(?: and \d+ cents?\b)?')
WORDS = re.compile(rf'\b(?:(?:a|an) )?{WORDNUM}(?:(?:[ -]| and ){WORDNUM})*(?:\s(?:{UNIT})(?![a-z]))?(?![a-z-])', re.I)
VAGUE = re.compile(r'\b(?:millions|billions|trillions|thousands|hundreds|dozens|tens of thousands) of\b', re.I)

N = rf'(?:\d[\d,.]*|{ONES}|{TEENS}|{TENS})'
HEDGED = r'(?:about|more than|over|nearly|almost|close to|roughly|around|under|less than|just)'
SPAN = r'(?:[^.;]|\.(?=\d))'      # the rest of a clause, decimals included
PART = r'(?:half|a third|a quarter|a fifth|a tenth|two thirds|two fifths|three quarters|nine tenths|nearly all|almost all)'
CUES = {
    'ratio': [rf'\b{N} times (?:what|as|the|its|that|more|bigger|larger|higher|over)\b', rf'\b(?:grew|rose|jumped|multiplied) (?:by )?(?:{HEDGED} )?{N} times\b',
              r'\b(?:twice|double|triple) (?:what|the|as|its|that|a)\b', rf'\b{PART} (?:of|what|the|as)\b', rf'\b{HEDGED} {PART}\b',
              r'\bas (?:much|many|big|large) as \w+', r'\babout as much\b', r'\bthe size of \w+', r'\bcompared (?:with|to) \w+', r'\bagainst (?:\d|the )',
              r'\b(?:more|less|bigger|smaller|larger|higher|lower|greater|longer|faster) than (?:the|all|what|any|that|its|even|every|in |\w+[\'’]s|(?-i:[A-Z])\w+)',
              r'\b(?:ahead of|above|below|beyond) (?:that|the|what|its)\b', r'\bpercent of (?:all|everything|every)\b'],
    'per': [r'\b(?:for|in|of|out of) every \w+', rf'\b(?:one|\d+) (?:\w+ )?in (?:every )?(?:{ONES}|ten)\b', r'\bper (?:person|day|flight|launch|share|head|customer|household|second|dollar)\b',
            rf'\b(?:{MONEY}) (?:a|an|each|per) (?:flight|launch|person|customer|household|satellite|day)\b'],
    'change': [rf'\b(?:grew|rose|fell|dropped|climbed|jumped|shrank|slipped|increased|decreased|went|up|down|doubled|tripled|halved|quadrupled)\b{SPAN}{{0,40}}?\bfrom\s+(?!(?:19|20)\d\d\b)(?=[$£€]?\d|{WORDNUM}\b){SPAN}{{0,60}}?\bto\b',
               r'\b(?:up|down) from (?!(?:19|20)\d\d\b)', r'\b(?:doubled|tripled|halved|quadrupled)\b', rf'\b(?:fell|rose|grew|cut) by (?:{HEDGED} )?{PART}\b', r'\b(?:up|down) on a year earlier\b'],
    'everyday': [r'\benough (?:to|for) \w+', r'\bthe same as \w+', r'\broughly the (?:cost|price|size|value) of\b', r'\blike (?:paying|buying|having|giving)\b'],
    'consequence': [r'\b(?:that|which|this) means\b', r'\bmeaning that\b', r'\bin other words\b', r'\bput another way\b'],
}
CUE = re.compile('|'.join(c for v in CUES.values() for c in v), re.I)
PER_DOLLAR = re.compile(r'\b(?:for|of) every (?:one )?dollar\b', re.I)      # frames every figure of its sentence, before or after
BREAK = re.compile(r'[;:]|\b(?:and|but|while|though|although|because|before|after|when|whereas|as|until|since|so|yet)\b', re.I)
RARE_UNIT = r'(gigawatt|megawatt|terawatt|basis point|petaflop|exaflop)'
TERM = r'(bonds?|securities)'
TYPES = set(CUES)


def norm(t):
    return ' '.join(str(t).replace('’', "'").replace('“', '"').replace('”', '"').split()).lower()


def mask(s):
    for p in MASKS: s = re.sub(p, lambda m: '_' * len(m.group(0)), s)
    return s


def figures(sent):
    """-> [(start, end, text)] of the numbers in one sentence that need a meaning."""
    m, out = mask(sent), []
    for x in DIGIT.finditer(m):
        t = x.group(0)
        money = bool(re.search(rf'[$£€]|\b{MONEY}\b', t)); unit = re.search(rf'(?:{UNIT})$', t); scale = re.search(rf'(?:{SCALE})\b|(?:bn|m|k)$', t)
        if unit and re.fullmatch(TIME, unit.group(0)) and not (money or scale): continue
        if unit and unit.group(0) == 'times' and CUE.search(m[max(0, x.start() - 30):x.end() + 12]): continue
        if not (money or unit or scale or '%' in t or '.' in t):
            share = re.match(rf' and \d+(?:\.\d+)?\s?(?:%|percent)', m[x.end():])      # "63 and 31 percent": both are shares
            before = re.search(r'(\S+) $', m[:x.start()]); plural = re.match(r' [a-z-]+s\b', m[x.end():])
            name = (before and before.group(1)[0].isupper() and not plural and not re.match(r' (?:people|staff|men|women|children)\b', m[x.end():])
                    and re.search(r'\b(?:[Tt]he|[Ii]ts|[Aa]n?|[Tt]heir|[Hh]is|[Hh]er|[Oo]ur|[Tt]hat|[Tt]his) $', m[:before.start()]))      # "the GeForce 256", never "In Texas 500"
            if not share and (name or float(t.replace(',', '')) <= 10): continue
        out.append((x.start(), x.end(), sent[x.start():x.end()]))
    for x in WORDS.finditer(m):
        t = x.group(0).lower()
        if any(a < x.end() and x.start() < b for a, b, _ in out): continue
        core = re.sub(r'^(?:a|an) ', '', t); parts = re.split(r'[ -]', core)
        money = re.search(rf'\b{MONEY}$', t); unit = re.search(rf'\s({UNIT})$', t)
        if re.match(rf'[ -](?:thirds?|quarters|fifths?|tenths?)\b', m[x.end():]): continue       # "three quarters": already plain
        if unit and re.fullmatch(TIME, unit.group(1)) and not re.search(SCALE, core): continue
        big = any(p in BIG for p in parts)
        if core.split()[0] in ('hundred', 'thousand', 'million', 'billion', 'trillion') and not t.startswith(('a ', 'an ')): continue
        if not (money or unit or big): continue
        if unit and unit.group(1) == 'times' and CUE.search(m[max(0, x.start() - 30):x.end() + 12]): continue
        out.append((x.start(), x.end(), sent[x.start():x.end()]))
    return sorted(out)


def explained(sent, a, b, nxt):
    """-> (the marker, "this" or "next" sentence) that explains the figure at sent[a:b], or None."""
    m = PER_DOLLAR.search(sent)
    if m: return m.group(0), 'this'
    for c in CUE.finditer(sent):
        if c.start() < b and c.end() > a: return c.group(0), 'this'                    # around the figure
        if c.end() <= a and len(sent[c.end():a].split()) <= 1: return c.group(0), 'this'      # runs into it: "against 26.2", "more than the 14.6"
        if c.start() >= b:                                                             # after it, in the same clause
            gap = re.sub(r'\band [$£€]?\d[\d.,]*', '', sent[b:c.start()])                 # "63 and 31 percent of everything"
            if len(gap.split()) <= 8 and not BREAK.search(gap): return c.group(0), 'this'
    m = nxt and CUE.search(nxt)
    return (m.group(0), 'next') if m else None


def units(sent, nxt, seen):
    """A rare unit or term is explained where it first appears. -> [(word, explained)]; `seen` collects what has appeared."""
    out = []
    both = f'{sent} {nxt or ""}'
    for x in re.finditer(RARE_UNIT, sent, re.I):
        u = x.group(1).lower()
        if u in seen: continue
        seen.add(u)
        out.append((u, bool(re.search(rf'\b(?:a|one) {u} (?:is|can|could|would|powers|runs)\b|\benough (?:electricity |power )?(?:to|for) \w+', both, re.I))))
    for x in re.finditer(rf'\b{TERM}\b', sent, re.I):
        u = 'bond' if x.group(1).lower().startswith('bond') else 'securities'
        if u in seen: continue
        seen.add(u)
        out.append((u, bool(re.search(rf'\b{TERM}\b(?:, | (?:is|are|means|meaning) | \()', both, re.I))))
    return out


def unread_by_us(folder, script):
    """-> the paragraphs the voice would speak (pipeline/voice/prep_lines.py, its own parser) that read_script does not give
    this check: narration under a heading like "## Notes ..." must not escape it."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'voice'))
    import prep_lines
    prep_lines.load_pron(folder / 'voice/pronounce.json')
    voiced = {}
    for r in prep_lines.prep(script.read_text()): voiced.setdefault(r['p'], []).append(r['text'])
    ours = norm(' '.join(t for _, _, t in read_script(script)[0]))
    return [' '.join(x) for x in voiced.values() if norm(x[0]) not in ours]


def script_rows(script):
    """-> [(line number, section, sentence)] for the narration, the lines read_script reads."""
    spoken, _, raw = read_script(script)
    lines, at, out = raw.splitlines(), 0, []
    for sec, _, text in spoken:
        while text not in lines[at]: at += 1
        out += [(at + 1, sec, s) for s in sentences(text)]
        at += 1
    return out


class Cannot(Exception):
    pass


def load_answers(folder):
    f = folder / 'numbers.yaml'
    if not f.exists(): return [], []
    try:
        import yaml
        doc = yaml.safe_load(f.read_text())
    except Exception as e: raise Cannot(f'numbers.yaml cannot be read: {type(e).__name__}: {str(e)[:120]}')
    if doc is None: return [], []
    if not isinstance(doc, dict) or set(doc) - {'meanings', 'accept'} or any(not isinstance(doc.get(k) or [], list) or any(not isinstance(r, dict) for r in doc.get(k) or []) for k in doc):
        raise Cannot('numbers.yaml holds only "meanings:" and "accept:", each a list of rows (top of pipeline/qa/number_meaning.py)')
    return doc.get('meanings') or [], doc.get('accept') or []


def ledger(folder):
    """-> (row ids, every row's "says" phrases) of claims.yaml."""
    f = folder / 'claims.yaml'
    if not f.exists(): return set(), []
    try:
        import yaml
        rows = [c for c in (yaml.safe_load(f.read_text()) or {}).get('claims') or [] if isinstance(c, dict)]
        return {str(c.get('id')) for c in rows}, [norm(s) for c in rows for s in c.get('says') or [] if norm(s)]
    except Exception as e: raise Cannot(f'claims.yaml cannot be read: {type(e).__name__}: {str(e)[:120]}')


def in_ledger(sent, a, b, says):
    """True when some row's words cover sent[a:b]."""
    before, upto = len(norm(sent[:a])), len(norm(sent[:b]))
    return any(x.start() <= before + 1 and x.end() >= upto for p in says for x in re.finditer(re.escape(p), norm(sent)))


def check(folder, script=None):
    """-> (findings [(level, message)], n figures). level FAIL / WARN / JUDGE."""
    folder = pathlib.Path(folder); script = pathlib.Path(script) if script else folder / 'script.md'
    if not script.is_file(): raise Cannot(f'no script at {script}')
    try: rows = script_rows(script)
    except (OSError, UnicodeError) as e: raise Cannot(f'{script} cannot be read: {e}')
    if not rows: raise Cannot(f'{script} has no spoken paragraphs ("[picture note] spoken words" lines)')
    lost = unread_by_us(folder, script)
    if lost: raise Cannot(f'the voice would speak {len(lost)} paragraph(s) this check does not read (a heading starting "Notes", "Changes" or "Sources"?), e.g. "{lost[0][:80]}"')
    meanings, accept = load_answers(folder); ids, says = ledger(folder)
    out, used, seen, count, decimals = [], set(), set(), 0, []

    def judge(i, what):
        line, sec, sent = rows[i]
        nxt = rows[i + 1][2] if i + 1 < len(rows) and rows[i + 1][1] == sec else None
        out.append(('JUDGE', f'line {line}: {what}: reviewer must judge | {sent}' + (f' | next: {nxt}' if nxt else '')))

    def answer(i, fig):
        """-> the numbers.yaml row that answers this figure, checked, or None."""
        line, sec, sent = rows[i]
        nxt = rows[i + 1][2] if i + 1 < len(rows) and rows[i + 1][1] == sec else None
        for kind, table in (('accept', accept), ('meanings', meanings)):
            for n, r in enumerate(table):
                part = norm(r.get('sentence', ''))
                if norm(r.get('figure', '')) != norm(fig) or part not in norm(sent) or not (len(part) >= 20 or part == norm(sent)): continue
                used.add((kind, n)); where = f'numbers.yaml {kind} row {n + 1} (line {line}, "{fig}")'
                if kind == 'accept':
                    why = str(r.get('reason') or '').strip()
                    if len(why) < 20: out.append(('FAIL', f'{where}: an accepted number needs a written reason of 20 characters or more')); return None
                    judge(i, f'"{fig}" ACCEPTED by {where}, reason: {why}'); return r
                said = norm(r.get('meaning', ''))
                here = [norm(x) for x in (sent, nxt) if x]
                if str(r.get('type')) not in TYPES: out.append(('FAIL', f'{where}: type is one of {", ".join(sorted(TYPES))}')); return None
                if said not in here: out.append(('FAIL', f'{where}: the meaning must be the whole sentence that holds the figure or the whole next sentence, as the script says it')); return None
                if said != norm(sent) and figures(nxt) and str(r.get('claim')) not in ids: out.append(('FAIL', f'{where}: the meaning holds a number of its own, so name its claims.yaml row (claim: cNN; our own arithmetic has a calc there)')); return None
                judge(i, f'"{fig}" DECLARED by {where} as {r["type"]}: "{r["meaning"]}"'); return r
        return None

    for i, (line, sec, sent) in enumerate(rows):
        nxt = rows[i + 1][2] if i + 1 < len(rows) and rows[i + 1][1] == sec else None
        figs = figures(sent); count += len(figs)
        for a, b, fig in figs:
            how = explained(sent, a, b, nxt)
            row = None if how else answer(i, fig)
            if how: judge(i, f'"{fig}" passed on the pattern "{how[0]}" in {how[1]} sentence')
            elif row is None: out.append(('FAIL', f'line {line}: no plain meaning for "{fig}" in this sentence or the next: {sent}'))
            if not re.search(r'\d', fig) and row is None and not in_ledger(sent, a, b, says) and not any(norm(r.get('figure', '')) == norm(fig) for r in accept + meanings):
                if how and answer(i, fig) is not None: continue
                out.append(('FAIL', f'line {line}: the number in words "{fig}" is in neither claims.yaml (with its source) nor numbers.yaml: {sent}'))
        for u, glossed in units(sent, nxt, seen):
            if glossed: judge(i, f'"{u}" counted as explained on a pattern')
            elif answer(i, u) is None: out.append(('FAIL', f'line {line}: "{u}" is used before it is explained (what it is, or what it is enough for): {sent}'))
        if len(figs) >= 3: out.append(('WARN', f'line {line}: {len(figs)} numbers in one sentence: {sent}'))
        decimals += [f'"{fig}" (line {line})' for _, _, fig in figs if re.search(r'\d\.\d', fig)]
        for x in VAGUE.finditer(sent): out.append(('WARN', f'line {line}: "{x.group(0)}": how many, or compared with what? {sent}'))
        if re.search(r'\b(?:large|small|huge|massive|tiny|enormous)\b', sent, re.I) and figs and not CUE.search(f'{sent} {nxt or ""}'):
            out.append(('WARN', f'line {line}: "large/small" beside a number with nothing to compare it with: {sent}'))
    if decimals: out.append(('WARN', f'{len(decimals)} figures said with decimals (say "about ...", keep the exact one on screen): ' + ', '.join(decimals)))
    for kind, table in (('accept', accept), ('meanings', meanings)):
        for n, r in enumerate(table):
            if (kind, n) in used: continue
            fig, part = norm(r.get('figure', '')), norm(r.get('sentence', ''))
            if not any(part and part in norm(s) and fig and fig in norm(s) for _, _, s in rows):
                out.append(('FAIL', f'numbers.yaml {kind} row {n + 1} is stale: no sentence of the script holds its words and "{r.get("figure")}"'))
            else: out.append(('WARN', f'numbers.yaml {kind} row {n + 1} answers nothing (the number passes without it, or "figure" is not written as the FAIL line writes it): remove it'))
    return out, count


def strict(folder):
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', pathlib.Path(folder).resolve().name)
    return not m or m.group(1) >= STRICT_FROM


def write_judge(path, folder, script, found):
    """The list the cold reviewer must judge, stamped with the script it was made from; written whole or not at all."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import versions
    lines = [m for l, m in found if l == 'JUDGE']
    head = f'Numbers to judge for {folder.name}. Script sha: {versions.sha(script)}\nLines: {len(lines)}\n'
    tmp = path.with_name(path.name + '.tmp'); path.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(head + ''.join(f'{n}. {m}\n' for n, m in enumerate(lines, 1))); tmp.replace(path)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='Every spoken number is explained in plain terms.', epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder'); ap.add_argument('--script', help='check this file instead of <folder>/script.md'); ap.add_argument('--json', action='store_true'); ap.add_argument('--judge', help='write the list the reviewer must judge to this file')
    o = ap.parse_args(argv)
    try:
        if o.judge: pathlib.Path(o.judge).unlink(missing_ok=True)      # never leave the list of an earlier script behind
        if not pathlib.Path(o.folder).is_dir(): raise Cannot(f'no such video folder: {o.folder}')
        found, count = check(o.folder, o.script)
        if o.judge: write_judge(pathlib.Path(o.judge), pathlib.Path(o.folder).resolve(), pathlib.Path(o.script or pathlib.Path(o.folder) / 'script.md'), found)
    except (Exception, SystemExit) as e:      # prep_lines stops with sys.exit on a bad pronounce.json
        print(f'FAIL  NUMBER-MEANING could not run: {e if isinstance(e, Cannot) else f"{type(e).__name__}: {e}"}'); return 2
    if not strict(o.folder): found = [('WARN', f'(published before the rule was checked) {m}') if l == 'FAIL' else (l, m) for l, m in found]
    fails = sum(l == 'FAIL' for l, _ in found); warns = sum(l == 'WARN' for l, _ in found); judged = len(found) - fails - warns
    if o.json: print(json.dumps(dict(figures=count, fails=fails, warns=warns, lines=found), indent=1))
    else:
        for l, m in found: print(f'{l:4}  {m}')
        print(f'{"FAIL" if fails else "PASS"}  NUMBER-MEANING: {count} numbers spoken, {fails} FAIL, {warns} WARN, {judged} passes the reviewer must judge')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
