"""Rebuild a script's "## Sources" section from its spoken words and claims.yaml (PILOT_LESSONS 95; scriptwriter, draft 3y, 19 Dec 2026).

usage: python3 build_sources.py SCRIPT.md CLAIMS.yaml > sources.md
Every spoken sentence is listed under its section. Each row whose `says` holds words of that sentence is cited with its
source and a short piece of its quote; own sums show their calc. A sentence with no row is marked "our words: no figure,
date, name or quote" so a reviewer sees at once what rests on the ledger and what is narration. Nothing is hand-kept, so
the section cannot fall behind the spoken text.
29 Dec 2026: evidence no row's `says` or `quote` carries (a second excerpt from a saved source, a row for a paraphrase) lives
in EXTRA below, not in the script: hand-corrected lines were lost on every rebuild, so the section was not rebuilt and c204 and
c205 stayed unnamed. An EXTRA whose sentence is no longer spoken, whose row is gone or whose excerpt is not in the saved file
stops the build."""
import os, re, sys, yaml

script, claims = sys.argv[1], sys.argv[2]
text = open(script).read().split('## Sources')[0]
rows = yaml.safe_load(open(claims))['claims']
says = [(r, s) for r in rows for s in (r.get('says') or [])]
NUM = re.compile(r'\d')
SRC = 'research/sources/'
# start of the spoken sentence -> rows to add, (saved file, excerpt) to add, or the whole note in our words
EXTRA = {
    "SpaceX's story starts with a greenhouse": {'also': ('cbs-2019-07-21-musk-extended-transcript-excerpt.txt', 'to land a small greenhouse on the surface of Mars')},
    'American rockets cost too much, he later said': {'also': ('cbs-2019-07-21-musk-extended-transcript-excerpt.txt', "I couldn't afford the American rockets. They were too expensive.")},
    'Its first rocket was Falcon 1': {'rows': ['c06']},
    'Musk said he felt much more relief than joy': {'also': ('spaceflightnow-2008-09-28-falcon1-flight4-excerpt.txt', 'The emotion I feel is much more relief than elation.')},
    'Musk had run outside to watch': {'also': ('spaceflightnow-2015-12-22-musk-landing-qa-excerpt.txt', 'I ran out on the causeway to just sort of watch the landing.')},
    'But the bang was a sonic boom': {'also': ('spaceflightnow-2015-12-22-musk-landing-qa-excerpt.txt', 'there was this amazing view of the rocket still standing there on the landing zone')},
    'In that same Seattle talk of 2015': {'also': ('geekwire-2015-01-musk-seattle-transcript-excerpt.txt', 'when we\u2019re doing regular flights to Mars, that might be a good time to go public. But not before then')},
    'All the while, the pile was shrinking': {'rows': ['c82']},
    'Then, in December 2026, SpaceX launched a Starship': {'also': ('spacepolicyonline-2026-12-22-flight16-excerpt.txt', 'it was caught by the Mechazilla arms')},
    'By November 2026, Anthropic had agreed it would pay': {'rows': ['c238']},
    'From early 2027, either side may cancel': {'rows': ['c240']},
    'In October 2026, Bloomberg, citing one anonymous source': {'rows': ['c245']},
    'Will SpaceX itself name that one customer?': {'rows': ['c152']},
    'On our reading of the figures, that new money': {'note': "our reading of c38 (share sale proceeds), c45 (bonds), c122 (building less the business's own cash, = {c122}) and c82 (the pile's fall, = {c82}); no filing traces the cash"},
}
byid = {r['id']: r for r in rows}
root = os.path.dirname(os.path.abspath(claims))
used = set()
for start, x in EXTRA.items():
    for i in x.get('rows', []) + re.findall(r'\bc\d+\b', x.get('note', '')):
        if i not in byid:
            sys.exit(f'EXTRA "{start}": no row {i}')
    if 'also' in x:
        f, q = x['also']
        flat = lambda s: ' '.join(s.replace('\u2019', "'").split())
        if flat(q) not in flat(open(os.path.join(root, SRC, f)).read()):
            sys.exit(f'EXTRA "{start}": excerpt not in {f}')

def cite(r):
    if r.get('kind') == 'own':
        return f"{r['id']} (ours: {r.get('calc', '')}, = {r.get('value')})"
    src = (r.get('source') or '').split(';')[0][:90]
    q = (r.get('quote') or '').replace('\n', ' ')
    q = (q[:110] + '...') if len(q) > 110 else q
    return f"{r['id']} ({src}" + (f': "{q}"' if q else '') + ')'

out = ['## Sources',
       'Rebuilt from the spoken words and claims.yaml by drafts/build_sources.py (PILOT_LESSONS 95): every spoken sentence, '
       'the rows whose `says` hold its words, each row\'s source and a piece of its quote; own sums show their calc. '
       '"Narration" = a line with no figure, date, name or quote of its own; glosses rest on the rows named (PILOT_LESSONS 94).', '']
for block in re.split(r'\n(?=## )', text):
    lines = block.split('\n')
    if not lines[0].startswith('## '):
        continue
    out.append(f"- **{lines[0][3:]}**")
    for l in lines[1:]:
        if not (l.startswith('[') and '] ' in l):
            continue
        sp = l[l.index('] ') + 2:]
        for s in re.split(r'(?<=[.?!"])\s+', sp):
            if not s.strip():
                continue
            hit = []
            for r, ph in says:
                if ph.lower() in s.lower() or (len(ph) > 25 and s.lower().rstrip('."') in ph.lower()):
                    if r['id'] not in [h['id'] for h in hit]:
                        hit.append(r)
            x = {}
            for start in EXTRA:
                if s.startswith(start):
                    used.add(start)
                    x = EXTRA[start]
            hit += [byid[i] for i in x.get('rows', []) if i not in [h['id'] for h in hit]]
            also = f'; also in {SRC}{x["also"][0]}: "{x["also"][1]}"' if 'also' in x else ''
            if 'note' in x:
                out.append(f'  - "{s}" <- ' + x['note'].format(**{i: r.get('value') for i, r in byid.items()}))
            elif hit:
                out.append(f'  - "{s}" <- ' + '; '.join(cite(r) for r in hit) + also)
            else:
                flag = ' **CHECK: has a digit but no row**' if NUM.search(s) else ''
                out.append(f'  - "{s}" <- narration or our reading, with no figure, date, name or quote of its own{flag}')
if set(EXTRA) - used:
    sys.exit(f'EXTRA for sentences no longer spoken: {sorted(set(EXTRA) - used)}')
print('\n'.join(out))
