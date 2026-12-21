"""Every quote in claims.yaml is found in the text of its saved source (source-researcher, 17 Dec 2026).
Reads the saved .txt extract in research/sources/ (originals on Hugging Face, media.json); compares after norm().
Run: python3 -I research/tools/check_quotes.py content/<folder>  (exit 1 on any miss)."""
import sys, pathlib, yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from norm import norm
v = pathlib.Path(sys.argv[1]); bad = 0; n = 0
for c in yaml.safe_load(open(v / 'claims.yaml'))['claims']:
    q, sv = c.get('quote'), c.get('saved')
    if not q or not sv: continue
    t = v / sv
    if not t.exists(): print('NO TEXT', c['id'], t); bad += 1; continue
    n += 1
    body = norm(t.read_text(errors='replace'))
    if norm(str(q)) not in body:
        bad += 1; print('MISS', c['id'], str(q)[:90])
print(f'{n} quotes checked, {bad} missing'); sys.exit(1 if bad else 0)
