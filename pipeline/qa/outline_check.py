#!/usr/bin/env python3
"""The outline's static check, before the fresh outline read and before any script sentence (30 Dec 2026; Credo's outline had 18 faults at its
first fresh read and 13 at the second, and the story-editor has no shell).

usage: python3 pipeline/qa/outline_check.py content/<folder>     (the same as: python3 scripts/precheck.py content/<folder> --stage outline)
FAIL lines, exit 1 on any:
  FIGURES   a line (a table row) with a figure names no ledger row (cNN); a row id that claims.yaml does not have
  OURS      a line with a figure that cites our own sum, example or inference (kind own / example, or a fact starting "OUR") without the marker OURS,
            "our sum", "our reading", "our joining", "our matching" or "our arithmetic"
  CHAPTERS  a chapter in the chapters table with no turn ("from -> to"), or one that never names the lead person
  PLANT     no plant is named ("PLANT" in the opening, or the ending's "planted in the first third" line), or the ending does not come back to it
  PROMISE   the ending holds almost nothing of the "Package promise" line
  TABLE     no lead person, or one that differs from metadata.json; a turning point with an empty cell, no quote row, a quote row with no quote
            in the ledger, no recording status (WRITTEN / REPORTED / CONFIRMED / NOT CONFIRMED / NOT YET HEARD), or CONFIRMED against the ledger
  LEFT-IN   a placeholder (TBD, TODO, ??, <...>)
What it cannot judge: whether a number is said with its base or scope, whether a joining of two facts is marked as ours, whether a turn turns,
whether the film is boring or claims more than its sources. Those are for the fresh read (pipeline/qa/outline_read_prompt.md)."""
import json, pathlib, re, sys

SKIP = re.compile(r'^$|what changed|type and structure|word budget|checks before writing|row requests|verdict on|codebook', re.I)      # the outline's own bookkeeping
MARK = re.compile(r'\bOURS\b|(?i:\bour (?:own )?(?:sum|reading|joining|matching|arithmetic|study)\b)')
ID = re.compile(r'\bc\d+\b')
MONTH = r'(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)'
NOT_A_FIGURE = [      # taken out of a line before it is searched for figures
    r'\bc\d+(?:\s?[-–]\s?c?\d+)?\b', r'`[^`]*`', r'\b\d{1,2}:\d\d(?:\s?[-–]\s?\d{1,2}:\d\d)?\b',
    rf'\b\d{{1,2}} {MONTH}\b\.?(?:,? (?:19|20)\d\d)?', rf'\b{MONTH}\b\.? \d{{1,2}}\b(?:,? (?:19|20)\d\d)?', rf'\b{MONTH}\b,? (?:19|20)\d\d\b',
    r'\b(?:19|20)\d\d-\d\d-\d\d\b', r'\b(?:fiscal |FY ?)?(?:19|20)\d\d\b(?!\s?(?:million|billion|percent|%|dollars))',
    r'(?i)\b(?:chapters?|ch\.|points?|requests?|findings?|beats?|revision|version|gate|step|section)\s+\d+(?:\s?(?:-|–|and|,|to)\s?\d+)*',
    r'\b[RPMFVN]\d+\b|\bPL\d+\b', r'(?i)\b(?:about |roughly )?\d[\d,]*\s+(?:spoken )?words\b', r'(?i)\bwords?\s+\d[\d,]*', r'\(\s?~?\d[\d,]*\s?\)',
    r'^\s*(?:\|\s*)?(?:[-*]\s+)?\d+\.?\s*(?=\||\*\*|\.\.\.|"|[A-Z])', r'\b\d\s*->', r'\b\d+-(?=[A-Za-z])',      # list numbers; "7-metre" is a name r'\|\s*\d+\s*(?=\|)', r'(?i)\b(?:about )?\d+:\d+ of \d+:\d+\s*=\s*\d+\s?%|\b\d+:\d+ \(\d+%\)|=\s*\d+\s?%',
]
FIGURE = re.compile(r'(?<![A-Za-z_\d.])\$?\d[\d,]*(?:\.\d+)?(?:\s?(?:%|percent|per cent|million|billion|trillion|thousand|bn\b|m\b))?')
STOP = set("""about after again against also because been before being from have here into just like more most only over same
some such than that their them then there these they this those through very were what when where which while will with would your does
ending callback planted plant first third point picture voice card line says said chapter opening video film viewer credit
thing itself most hold shown screen camera""".split())


def words(t):
    return {w[:6] for w in re.findall(r'[a-z][a-z\-]{3,}', re.sub(r'\bc\d+\b', ' ', t.lower())) if w not in STOP}


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def sections(text):
    """-> [(heading, [(line number, line)])] by "## " headings; "### " headings stay inside their section."""
    out = [('', [])]
    for n, l in enumerate(text.splitlines(), 1):
        if l.startswith('## '): out.append((l[3:].strip(), []))
        else: out[-1][1].append((n, l))
    return out


def section(secs, pat):
    return [x for h, ls in secs if re.search(pat, h, re.I) for x in ls]


def table(lines, *need):
    """-> (header cells, [(line number, cells)]) of the first table whose header holds every word in `need`."""
    head, rows = None, []
    for n, l in lines:
        if not l.lstrip().startswith('|'):
            if head: break
            continue
        c = cells(l)
        if head is None:
            if all(any(w in x.lower() for x in c) for w in need): head = c
        elif not all(set(x) <= set('-: ') for x in c): rows.append((n, c))
    return head, rows


def figures(line):
    t = line
    for pat in NOT_A_FIGURE: t = re.sub(pat, ' ', t)
    return [m.group(0).strip(' ,.') for m in FIGURE.finditer(t)]


def cited(line):
    out = ID.findall(line)
    for a, b in re.findall(r'\bc(\d+)\s?[-–]\s?c(\d+)\b', line): out += [f'c{k:0{len(a)}d}' for k in range(int(a), min(int(b), int(a) + 500) + 1)]
    return list(dict.fromkeys(out))


def check(v, add):
    import yaml
    v = pathlib.Path(v); o = v / 'outline.md'
    if not o.is_file(): add('FAIL', 'OUTLINE: there is no outline.md'); return
    text = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), o.read_text(), flags=re.S); secs = sections(text)
    try: rows = {str(r.get('id')): r for r in (yaml.safe_load((v / 'claims.yaml').read_text()) or {}).get('claims') or [] if isinstance(r, dict)}
    except (OSError, yaml.YAMLError, AttributeError): add('FAIL', 'OUTLINE: claims.yaml is missing or does not parse'); return
    ours = {i for i, r in rows.items() if r.get('kind') in ('own', 'example') or str(r.get('fact') or '').startswith('OUR')}

    seen = 0
    for head, lines in secs:
        if SKIP.search(head): continue
        lists = re.match(r'money, plans|left out', head, re.I)      # an inventory of rows (R14 has its own check), not a use of them
        for n, l in lines:
            ids = cited(l)
            for i in ids:
                if i not in rows: add('FAIL', f'FIGURES: line {n} cites {i}, which claims.yaml does not have')
            if lists: continue
            got = figures(l)
            if l.startswith('#') or re.match(r'\s*\|?\s*(?:Spoken figures|Total)\b', l, re.I): continue
            if got: seen += 1
            if got and not ids: add('FAIL', f'FIGURES: line {n} has {", ".join(dict.fromkeys(got[:4]))} and names no ledger row: "{l.strip()[:80]}"')
            mine = [i for i in ids if i in ours]
            if mine and got and not MARK.search(l): add('FAIL', f'OURS: line {n} cites {", ".join(mine[:4])} (our own sum or inference) without OURS or "our sum / our reading": "{l.strip()[:80]}"')

    meta_lead = ''
    try: meta_lead = str(json.loads((v / 'metadata.json').read_text()).get('lead') or '').strip()
    except (OSError, ValueError, AttributeError): pass
    person = section(secs, r'person the story is told through')
    body = '\n'.join(l for _, l in person)
    m = re.search(r'(?mi)^[\s*-]*\**Lead person[^:\n]*?(?:\([^)\n]*\))?\**:[ \t]*([^<\n(]{3,})', body)
    lead = (m.group(1).strip(' *.') if m else '')
    no_words = re.search(r'(?m)^[\s>*-]*No usable words:[ \t]*[^<\n]{10,}$', text) and re.search(r'(?m)^[\s>*-]*Speaks instead:[ \t]*[^<\n]{3,}$', text)
    if not lead: add('FAIL', 'TABLE: "The person the story is told through" has no "Lead person: <name>" line')
    elif meta_lead and meta_lead.lower() != lead.lower(): add('FAIL', f'TABLE: the lead is "{lead}" in outline.md and "{meta_lead}" in metadata.json')

    head, chapters = table(section(secs, r'^chapters\b(?!.*detail)'), 'chapter', 'turn')
    turn = next((k for k, c in enumerate(head or []) if c.lower().startswith('turn')), None)
    numbered = [(n, c) for n, c in chapters if c and c[0].strip('*').isdigit()]
    if not numbered or turn is None: add('FAIL', 'CHAPTERS: no chapters table with "Chapter" and "Turn" columns and numbered rows')
    for n, c in numbered:
        num = c[0].strip('*')
        if len(c) <= turn or not re.search(r'->|→', c[turn]): add('FAIL', f'CHAPTERS: chapter {num} (line {n}) has no turn written "from -> to"')
        if not lead: continue
        detail = re.search(rf'(?ms)^### Chapter {num}\b.*?(?=^##|\Z)', text)
        if not re.search(rf'\b{re.escape(lead.split()[-1])}\b', ' | '.join(c) + (detail.group(0) if detail else '')): add('FAIL', f'CHAPTERS: chapter {num} never names {lead}')

    ending = [l for _, l in section(secs, r'^ending\b')] + [l for _, l in section(secs, r'^chapters\b') if re.match(r'\|[^|]*\|\s*\**Ending', l)]
    end_text = '\n'.join(ending)
    if not words(end_text): add('FAIL', 'PLANT: there is no Ending section')
    opening = [l for _, l in section(secs, r'^opening\b')]
    plant = [l.split('PLANT', 1)[1] for l in opening if 'PLANT' in l]
    said = re.search(r'(?mi)^.*planted in the first third\)?[^:\n]*:[ \t]*(.*)$', end_text)
    if words(end_text):
        if plant:
            both = words(' '.join(plant)) & words(end_text)
            if len(both) < 2: add('FAIL', f'PLANT: the ending does not come back to what the opening plants ("{plant[0].strip(" *.|")[:80]}"): {len(both)} of its words are there')
        elif said and words(said.group(1)):
            both = words(said.group(1)) & words('\n'.join(opening))
            if len(both) < 2: add('FAIL', f'PLANT: the ending\'s planted thing ("{said.group(1)[:80]}") is not in the opening')
        else: add('FAIL', 'PLANT: nothing is named as planted: write PLANT in the opening row, or fill the ending\'s "planted in the first third" line')
        promise = re.search(r'(?mi)^.*Package promise[^:\n]*:[ \t]*(.+)$', text)
        if not promise or not words(promise.group(1)): add('FAIL', 'PROMISE: no "Package promise" line')
        elif len(words(promise.group(1)) & words(end_text)) < 2: add('FAIL', f'PROMISE: the ending holds almost nothing of the promise "{promise.group(1)[:90]}"')

    head, turns = table(person, 'turning point', 'quote')
    if not turns and not no_words: add('FAIL', 'TABLE: no turning-points table (and no "No usable words:" with "Speaks instead:")')
    for n, c in turns:
        name = c[0][:40] or f'line {n}'
        if len(c) < len(head) or any(not x or x in ('-', '—') for x in c): add('FAIL', f'TABLE: turning point "{name}" has an empty cell'); continue
        if no_words: continue
        q = c[next(k for k, x in enumerate(head) if 'quote' in x.lower())]
        ids = cited(q)
        if not ids: add('FAIL', f'TABLE: turning point "{name}" names no quote row'); continue
        for i in ids:
            if i in rows and not rows[i].get('quote'): add('FAIL', f'TABLE: turning point "{name}": {i} has no quote in the ledger')
        if not re.search(r'\b(?:WRITTEN|REPORTED|CONFIRMED|NOT YET HEARD|HEARD)\b', q): add('FAIL', f'TABLE: turning point "{name}" does not say the quote\'s recording status (WRITTEN, REPORTED, CONFIRMED, NOT CONFIRMED, NOT YET HEARD)')
        if re.search(r'(?<!NOT )\bCONFIRMED\b', q):
            for i in ids:
                r = str(rows.get(i, {}).get('recording_check') or '').upper()
                if r and not r.startswith('CONFIRMED'): add('FAIL', f'TABLE: turning point "{name}" says CONFIRMED; the ledger has {i} as not confirmed')

    for n, l in enumerate(text.splitlines(), 1):
        m = re.search(r'\bTBD\b|\bTODO\b|\bTKTK\b|\bXXX\b|\?\?|<(?![-=!\s])[^<>\n]{2,60}(?<![-=\s])>', l)
        if m: add('FAIL', f'LEFT-IN: line {n} still holds "{m.group(0)}"')
    add('PASS', f'OUTLINE: {seen} lines with figures, {len(numbered)} chapters, {len(turns)} turning points read')


def main(folder):
    out = []; check(folder, lambda lvl, msg: out.append((lvl, msg)))
    out = list(dict.fromkeys(out)); fails = sum(l == 'FAIL' for l, _ in out)
    for lvl, msg in out:
        if lvl == 'FAIL' or not fails: print(f'{lvl:4}  {msg}')
    print(f'\n{fails} FAIL  (outline)' + ('' if fails else '. Next: one fresh outline read, pipeline/qa/outline_read_prompt.md'))
    return 1 if fails else 0


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'): print(__doc__); sys.exit(0 if sys.argv[1:] in (['-h'], ['--help']) else 2)
    sys.exit(main(sys.argv[1]))
