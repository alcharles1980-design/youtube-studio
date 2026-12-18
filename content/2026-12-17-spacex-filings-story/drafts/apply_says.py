"""Apply drafts/says_proposed_draft1.yaml to a claims.yaml (for the source-researcher or showrunner; the scriptwriter
never runs it on the real ledger). usage: python3 apply_says.py PROPOSED.yaml CLAIMS.yaml OUT.yaml
Writes OUT.yaml: each listed row gets its says (used_in: [outline] becomes [script]); new_rows are appended without
their 'why'. c77's says move to c122 when c122 is added (the spoken gap is a positive number)."""
import sys, yaml
prop = yaml.safe_load(open(sys.argv[1])); doc = yaml.safe_load(open(sys.argv[2]))
says = dict(prop.get('says') or {}); new = prop.get('new_rows') or []
if any(r['id'] == 'c122' for r in new) and 'c77' in says: says['c122'] = says.pop('c77')
rows = {c['id']: c for c in doc['claims']}
for cid, s in says.items():
    if cid in rows: rows[cid]['says'] = s; rows[cid]['used_in'] = ['script']
for r in new:
    r = {k: v for k, v in r.items() if k != 'why'}
    if r['id'] in says: r['says'] = says[r['id']]
    r.setdefault('used_in', ['script']); doc['claims'].append(r)
yaml.safe_dump(doc, open(sys.argv[3], 'w'), sort_keys=False, allow_unicode=True, width=1000)
