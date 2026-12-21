"""OUR OWN arithmetic for the SpaceX video (source-researcher, 17 Dec 2026). Every input is a sourced row of claims.yaml
(a filing figure); every output is a kind: own row whose calc names those rows. This script works each one out again
from the ledger, compares it with the row's value, and adds the side sums the notes mention. Writes research/own_sums.csv.
Run: python3 -I research/own_sums.py   (from the video folder; exit 1 if any own row disagrees by more than 2%)."""
import csv, pathlib, re, sys, yaml
here = pathlib.Path(__file__).resolve().parent.parent
rows = {c['id']: c for c in yaml.safe_load(open(here / 'claims.yaml'))['claims']}
val = {k: c['value'] for k, c in rows.items() if 'value' in c}
def ev(expr): return eval(re.sub(r'\b(c\d+)\b', lambda m: repr(val[m.group(1)]), expr), {'__builtins__': {}})
out, bad = [], 0
for k, c in rows.items():
    if c.get('kind') != 'own' or not c.get('calc'): continue
    got = ev(c['calc']); want = c['value']; ok = abs(got - want) <= 0.02 * abs(want)
    bad += not ok
    out.append([k, c['calc'], f'{got:.6g}', want, 'OK' if ok else 'DIFFERS', c['fact']])
# side sums named in the rows' notes (not rows of their own; ours, for the story-editor)
side = {
  'Space share of Q3 2026 revenue (1767/14575)': 1767 / 14575,
  'Starlink capex per $ of revenue, Q3 2026 (1543/5248)': 1543 / 5248,
  'Rockets capex per $ of revenue, Q3 2026 (1606/1767)': 1606 / 1767,
  'Group capex per $ of revenue, Q3 2026 (19593/14575)': 19593 / 14575,
  'Q3 2026 revenue vs Q3 2025 (14575/5576 - 1; company says 161%)': 14575 / 5576 - 1,
  'Nine-month revenue 2026 vs 2025 (27083/13714 - 1)': 27083 / 13714 - 1,
  'Q2 2026 own cash flow minus capex ((3466-1047) - 18369), $m': (3466 - 1047) - 18369,
  'Q1 2026 own cash flow minus capex (1047 - 10107), $m': 1047 - 10107,
  'AI share of nine-month 2026 capex (39995/48069)': 39995 / 48069,
  'AI share of 2025 capex (12727/20737)': 12727 / 20737,
  'Starlink consumer subscribers, 30 Sep 2026 vs a year earlier (13.6/7.2)': 13.6 / 7.2,
  'Years from founding (2002) to first orbit (2008)': 2008 - 2002,
  'Years from founding (2002) to the IPO (2026)': 2026 - 2002,
}
for k, v in side.items(): out.append(['side', k, f'{v:.6g}', '', 'ours', 'inputs quoted in claims rows c51-c86, c32, c33'])
w = csv.writer(open(here / 'research' / 'own_sums.csv', 'w', newline=''))
w.writerow(['row', 'calc', 'worked_out', 'ledger_value', 'check', 'what']); w.writerows(out)
for r in out: print(' | '.join(map(str, r[:5])))
print(f'{bad} own row(s) disagree'); sys.exit(1 if bad else 0)
