"""Apply drafts/says_proposed_draftN.yaml to a claims.yaml (for the source-researcher or showrunner; the scriptwriter never runs it on
the real ledger). usage: python3 apply_says.py PROPOSED.yaml CLAIMS.yaml OUT.yaml
Each listed row gets its says and used_in [script]; every other row is left as it is; new_rows are appended (stops if an id is taken)."""
import sys, yaml
prop = yaml.safe_load(open(sys.argv[1])); text = open(sys.argv[2]).read(); doc = yaml.safe_load(text)
rows = {c['id']: c for c in doc['claims']}
for cid, s in (prop.get('says') or {}).items():
    if cid not in rows: sys.exit(f'no row {cid}')
    rows[cid]['says'] = s; rows[cid]['used_in'] = ['script' if s else 'outline'] + [u for u in rows[cid].get('used_in') or [] if str(u).startswith('screen')]
for r in prop.get('new_rows') or []:
    if r['id'] in rows: sys.exit(f"{r['id']} is taken: renumber the new rows")
    doc['claims'].append(r)
head = ''.join(l for l in text.splitlines(True)[:next(i for i, l in enumerate(text.splitlines()) if not l.startswith('#'))])
open(sys.argv[3], 'w').write(head + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=1000))
