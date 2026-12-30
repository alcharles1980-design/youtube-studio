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
    "The shop could close, and the owners": {'also': ('techcrunch-2026-11-19-circular-financing-excerpt.txt', 'still going to come from a data center managed by Amazon, Google, and Microsoft')},
    'Suppose, he said, he ordered a trillion': {'also': ('dwarkesh-2026-02-13-amodei-excerpt.txt', "If my revenue is not $1 trillion dollars, if it's even $800 billion")},
    'That was his reason for holding back': {'also': ('dwarkesh-2026-02-13-amodei-excerpt.txt', "if you're off by only a year, you destroy yourselves. That's the balance.")},
    'In December 2020, he left': {'rows': ['c219', 'c266', 'c229']},
    'He leaned towards the other': {'rows': ['c243']},
    'As for the fee those cloud stores keep': {'rows': ['c76', 'c55', 'c212', 'c215']},
    'In the first nine months of 2026, by our sum, the stores': {'rows': ['c174']},
    'Anthropic gives no reason for the rise': {'rows': ['c79', 'c242']},
    "It also doesn't say the cloud companies": {'rows': ['c213']},
    'So do Google and Microsoft': {'rows': ['c57', 'c212']},
    'Google rents out cloud computers': {'rows': ['c88']},
    'Investors such as Amazon held notes': {'rows': ['c132', 'c135', 'c68']},
    'As the company was judged to be worth more': {'rows': ['c68', 'c135']},
    'What the company raised went into the till': {'rows': ['c235', 'c239']},
    "It's a pace, not a forecast": {'rows': ['c47', 'c48']},
    'So on our reading, the investors': {'note': "our reading of c240 (paid in by investors, = {c240}) and c238 (on hand, = {c238}): two totals, not a trace of the same dollars (c261)"},
    'Google has put in far more since': {'rows': ['c115']},
    'Whoever puts the money in': {'note': "our reading of c168 (computers, {c168} cents of each dollar of sales) and c81 (promises, nearly all for computers, = {c81})"},
    'An investor': {'rows': ['c238', 'c239']},
    'For some critics, the deeper problem': {'rows': ['c220'], 'also': ('roosevelt-2026-12-03-circular-financing-excerpt.txt', 'the circularity is the only thing keeping the ecosystem upright')},
    'Revenue just means sales': {'rows': ['c43', 'c44', 'c45', 'c48']},
    'At the back door are the people': {'rows': ['c81']},
    'In the public copy of that letter': {'rows': ['c216']},
    'One of its backers came up': {'rows': ['c13']},
    'WIRED magazine got hold': {'rows': ['c22']},
    'Sales were climbing every quarter': {'rows': ['c289', 'c268']},
    'Anthropic went to court under two': {'rows': ['c160', 'c161']},
    'It signed.': {'rows': ['c206', 'c211']},
    'Other customers could walk out': {'rows': ['c53']},
    'An analyst, Gil Luria': {'rows': ['c152']},
    "In a cloud company's store, the store takes": {'rows': ['c57', 'c212']},
    'And some of the new shareholders': {'rows': ['c182', 'c183']},
    '"If you\'re off by a couple': {'rows': ['c29']},
    'The new owners won': {'rows': ['c127', 'c128']},
    "That's slightly more than it sold": {'rows': ['c172', 'c62']},
    'So the money came in at the side door': {'rows': ['c14', 'c15']},
    'If he orders too few': {'rows': ['c29']},
    'If he orders too many': {'rows': ['c29']},
    'The customer pays for today': {'rows': ['c255', 'c275']},
    'Not every dollar paid': {'rows': ['c182']},
    'Amodei had named the downside': {'rows': ['c23', 'c250', 'c251']},
    'So the ones who bring money in': {'rows': ['c89', 'c88', 'c87']},
    'But in the same interview he also said': {'rows': ['c30']},
    'One very powerful user was ordered': {'rows': ['c264']},
    'But one critic, Matt Scherer': {'rows': ['c149']},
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
