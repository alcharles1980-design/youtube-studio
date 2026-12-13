"""Facts-unchanged check after a rewrite (13 Dec 2026, from the ChatGPT-prompt review, item 1).

A flow rewrite must change HOW a thing is said, never WHAT is claimed. This lists every number, year, money amount,
percentage, date, name and quote that appears in one version of the spoken script but not the other, with the
sentence it sits in, so a person (or the fact reviewer) can confirm each change was intended.

usage:  python fact_diff.py OLD NEW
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
    s = md.split('\n## Sources', 1)
    return [l for l in s[1].splitlines() if l.strip()] if len(s) > 1 else []


def main(old, new):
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
    rep.append('Note: a number can keep its value but change what it refers to ("$10,000 of savings" vs "$10,000 invested");')
    rep.append('this tool cannot see that. The reviewer reads every changed sentence that holds a number against Sources.')
    print('\n'.join(rep))
    return 1 if (gone or added or src_changed) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
