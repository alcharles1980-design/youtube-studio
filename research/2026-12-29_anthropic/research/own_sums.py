"""OUR OWN sums for the Anthropic video (source-researcher, 30 Dec 2026). Works each kind: own row out again from the rows its calc names,
compares it with the row's value (tolerance: the row's own, else 2%), writes research/own_sums.csv. Exit 1 if any differs.
Replaces ../own_sums.py (gate 1). Run: python3 -I research/own_sums.py"""
import csv, pathlib, re, sys, yaml
here = pathlib.Path(__file__).resolve().parent.parent
rows = yaml.safe_load(open(here / 'claims.yaml'))['claims']; val = {c['id']: c['value'] for c in rows if 'value' in c}; by = {c['id']: c for c in rows}
def ev(e):
    if not re.fullmatch(r'[c\d\s+\-*/().]+', e): raise ValueError(e)
    return eval(re.sub(r'\bc\d+\b', lambda m: repr(val[m.group(0)]), e), {'__builtins__': {}})
out, bad = [], 0
for c in rows:
    if c['kind'] != 'own': continue
    got = ev(c['calc']); ok = abs(got - c['value']) <= c.get('tolerance', .02 * abs(c['value'])); bad += not ok
    ins = '; '.join(f'{i}={val[i]:.12g} ({by[i]["fact"]})' for i in dict.fromkeys(re.findall(r'\bc\d+\b', c['calc'])))
    out.append([c['id'], c['calc'], f'{got:.12g}', c['value'], c['unit'], 'OK' if ok else 'DIFFERS', c['fact'], ins])
with open(here / 'research/own_sums.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow('row calc worked_out ledger_value unit check what inputs'.split()); w.writerows(out)
for r in out: print(' | '.join(map(str, r[:7])))
print(f'{len(out)} sums, {bad} differ'); sys.exit(1 if bad else 0)
