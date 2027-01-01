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
    'On his view, the shop could close': {'rows': ['c153'], 'also': ('techcrunch-2026-11-19-circular-financing-excerpt.txt', 'still going to come from a data center managed by Amazon, Google, and Microsoft')},
    'If sales came to only': {'also': ('dwarkesh-2026-02-13-amodei-excerpt.txt', "If my revenue is not $1 trillion dollars, if it's even $800 billion")},
    "Back in February 2026, Amodei told": {'rows': ['c28'], 'also': ('dwarkesh-2026-02-13-amodei-excerpt.txt', "if you're off by only a year, you destroy yourselves. That's the balance.")},
    'He had left the AI company': {'rows': ['c219', 'c266', 'c229']},
    'He leaned towards the other': {'rows': ['c243']},
    "Anthropic doesn't publish the stores' fee": {'rows': ['c76', 'c55', 'c212', 'c215']},
    'So do Google and Microsoft': {'rows': ['c57', 'c212']},
    'Google rents out cloud computers': {'rows': ['c88']},
    'Investors such as Amazon held notes': {'rows': ['c132', 'c135', 'c68'], 'also': ('anthropic-2026-11-19-424b4.txt', 'In January 2026, in connection with the initial closing of the Series G-1 financing, the third tranche of notes issued under Google 2023 NPA converted in full')},
    "It's a pace, not a forecast": {'rows': ['c47', 'c48']},
    'So on our reading, much of': {'note': "our reading of c240 (paid in by investors, = {c240}) and c238 (on hand, = {c238}): two totals, not a trace of the same dollars (c261)"},
    'Google has put in far more since': {'rows': ['c115']},
    'Whoever puts the money in': {'note': "our reading of c168 (computers, {c168} cents of each dollar of sales) and c81 (promises, nearly all for computers, = {c81})"},
    'Revenue just means sales': {'rows': ['c43', 'c44', 'c45', 'c48']},
    'At the back door are the people': {'rows': ['c81']},
    "The letter doesn't name them": {'rows': ['c216']},
    'WIRED magazine got hold': {'rows': ['c22']},
    'Sales were climbing every quarter': {'rows': ['c289', 'c268']},
    'Anthropic went to court under two': {'rows': ['c160', 'c161']},
    'Another analyst, Gil Luria': {'rows': ['c152']},
    'And some of the new shareholders': {'rows': ['c182', 'c183']},
    '"If you\'re off by a couple': {'rows': ['c29']},
    'The new owners don': {'rows': ['c127', 'c128']},
    'So its money came in at the side door': {'rows': ['c14', 'c15']},
    "So that's where a customer's dollar": {'rows': ['c255', 'c275']},
    'Not all the money from share sales': {'rows': ['c182']},
    'Amodei had named the downside': {'rows': ['c23', 'c250', 'c251']},
    'The ones who bring money in': {'rows': ['c89', 'c88', 'c87']},
    'But running the business day to day': {'rows': ['c48', 'c58', 'c59', 'c60', 'c61']},
    'Investors put in even more': {'rows': ['c109', 'c240', 'c48']},
    'With a private sale and the founders': {'rows': ['c111', 'c182'], 'also': ('anthropic-2026-11-25-8k-closing.txt', 'at a price per share equal to the IPO Price')},
    'By the end, you': {'note': 'what the film answers, no figure: the customer\'s dollar (c168, c256), the investor\'s dollar (c259), who could be left with the bill (c149, one critic\'s view; c153)'},
    'One very powerful user': {'rows': ['c264']},
    'One big funding round': {'rows': ['c199']},
    'MGX, which WIRED': {'rows': ['c251']},
    'Whether customers stay or leave': {'rows': ['c149', 'c83', 'c176']},
    'Amazon could, and it started': {'rows': ['c132']},
    'For every dollar of sales': {'rows': ['c71', 'c46', 'c69', 'c168', 'c256']},
    'So even at the listing': {'rows': ['c115', 'c88', 'c87', 'c94']},
    'The sale raised about': {'also': ('anthropic-2026-11-25-8k-closing.txt', 'to Advanced Micro Devices, Inc., Broadcom Inc., Google LLC, Micron Technology, Inc., Microsoft Corporation, NVIDIA Corporation, and TSMC Partners, Ltd.')},
    'Two things are still unknown': {'rows': ['c216', 'c290']},
    'Not all of that was cash': {'rows': ['c62']},
    'Three times, founders': {'rows': ['c227', 'c265', 'c112']},
    'The government had its reasons': {'rows': ['c248']},
    'But who could write': {'rows': ['c132']},
    'Their aim was': {'rows': ['c39']},
    'But part of that is': {'rows': ['c241']},
    'But bigger AI needs': {'rows': ['c08']},
    'One answer came out': {'rows': ['c13']},
    "An investor's dollar": {'rows': ['c238', 'c239', 'c259']},
    'By our sum, about a third of each': {'rows': ['c173', 'c174', 'c175']},
    'Some may have gone to other': {'rows': ['c213']},
    "Claude's own behaviour is": {'rows': ['c165']},
    'After its day-to-day bills': {'rows': ['c315', 'c338']},
    'In 2026, those decisions turned': {'rows': ['c206', 'c210', 'c88', 'c89']},
    'It was far more than Anthropic would': {'rows': ['c15', 'c43']},
    'A California court ruled': {'rows': ['c339']},
    'It signed lease after': {'rows': ['c206', 'c211']},
    'He also says Anthropic and six': {'rows': ['c220'], 'also': ('roosevelt-2026-12-03-circular-financing-excerpt.txt', 'Six of the eleven companies ahead of it (Alphabet, Amazon, Broadcom, Microsoft, Nvidia, and SpaceX) are Anthropic suppliers')},
    "Anthropic's letter to the regulator": {'rows': ['c216', 'c217']},
    'On 13 November 2026, Jamie Dimon': {'rows': ['c314', 'c341']},
    'In Washington, an appeals court': {'rows': ['c222', 'c340']},
    'About half of its computer bill': {'rows': ['c63', 'c309']},
    'About half of the 900 billion': {'rows': ['c225', 'c209', 'c85']},
    'Anthropic disputes the claims': {'rows': ['c322', 'c323']},
    'The other is how much those': {'rows': ['c320']},
    'The company says it disputes any wrongdoing': {'rows': ['c155']},
    'Senator Josh Hawley said': {'rows': ['c312']},
    'One critic, Matt Scherer': {'rows': ['c150']},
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
                if ph.lower() in s.lower() or (len(ph) > 25 and len(s) > 12 and s.lower().rstrip('."') in ph.lower()):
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
