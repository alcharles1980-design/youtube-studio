"""Rebuild a script's "## Sources" section from its spoken words and claims.yaml (PILOT_LESSONS 95; scriptwriter, draft 3y, 19 Dec 2026).

usage: python3 build_sources.py SCRIPT.md CLAIMS.yaml > sources.md
Every spoken sentence is listed under its section. Each row whose `says` holds words of that sentence is cited with its
source and a short piece of its quote; own sums show their calc. A sentence with no row is marked "our words: no figure,
date, name or quote" so a reviewer sees at once what rests on the ledger and what is narration. Nothing is hand-kept, so
the section cannot fall behind the spoken text."""
import re, sys, yaml

script, claims = sys.argv[1], sys.argv[2]
text = open(script).read().split('## Sources')[0]
rows = yaml.safe_load(open(claims))['claims']
says = [(r, s) for r in rows for s in (r.get('says') or [])]
NUM = re.compile(r'\d')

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
            if hit:
                out.append(f'  - "{s}" <- ' + '; '.join(cite(r) for r in hit))
            else:
                flag = ' **CHECK: has a digit but no row**' if NUM.search(s) else ''
                out.append(f'  - "{s}" <- narration or our reading, with no figure, date, name or quote of its own{flag}')
print('\n'.join(out))
