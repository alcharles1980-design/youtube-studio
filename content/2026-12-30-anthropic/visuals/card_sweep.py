#!/usr/bin/env python3
"""card_sweep.py: the five card faults of 30 Dec 2026, listed for a reader to judge (it never fails a build).
  python3 content/2026-12-30-anthropic/visuals/card_sweep.py [content/<folder>]
PERIOD  a money or percent figure with no period on the card, in the picture's own words or in its headline
FRAGMENT a headline or card that ends on a joining word
QUOTE   a quote card that is not word for word inside the quote of a row it names
TWOFORMS two money figures within 1% of each other written differently
WALL    more than 4.5 words a second, or a card with its small print over 24 words (times are SCENES.yaml's estimates)"""
import pathlib, re, sys, yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'pipeline/qa')); import scene_check
V = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
rows = {str(r['id']): r for r in yaml.safe_load((V / 'claims.yaml').read_text())['claims']}
norm = lambda s: ' '.join(re.sub(r'[^a-z0-9$% ]', ' ', str(s).lower().replace('’', '').replace("'", '')).split())
PERIOD = re.compile(r'\b(20[2-4]\d|january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|apr|jun|jul|aug|sep|oct|nov|dec|quarter|months?|years?)\b', re.I)
FIG = re.compile(r'\$\s?\d[\d,]*(?:\.\d+)?\s?(?:bn|billion|m\b|million)?|\b\d+(?:\.\d+)?%|\d+(?:\.\d+)?¢')
def drawn(x):
    if isinstance(x, dict): return [s for k, v in x.items() if k in ('title', 'label', 'shown', 'big', 'small', 'text', 'bars', 'rings', 'terms', 'lines', 'items') for s in drawn(v)]
    if isinstance(x, list): return [s for v in x if not isinstance(v, str) or len(v) > 8 or '$' in v for s in drawn(v)]
    return [str(x)]
out, money, n = [], {}, 0
for sc in scene_check.load_scenes(V / 'visuals/SCENES.yaml')[0]:      # ledger designs arrive as drawn figures
    for p in sc['pictures']:
        n += 1; t = p['text']; g = p.get('graphic') or {}; pid = pathlib.Path(p['file']).stem
        card = [t['words'], t.get('small', ''), t.get('when', ''), t.get('where', '')] + drawn(g)
        blob = ' '.join(map(str, card))
        if FIG.search(blob) and not PERIOD.search(' '.join((blob, p['words'], sc['headline']))): out.append(('PERIOD', pid, t['words']))
        for s in (sc['headline'], t['words']):
            if re.search(r'\b(to|of|and|the|a|was|is|are|for|with|that|its|by)[.…]?"?$', s): out.append(('FRAGMENT', pid, s))
        if t.get('who'):
            m = re.match(r'^[^"]*"(.+)"[^"]*$', t['words']); q = norm(m[1] if m else t['words'])
            cited = [rows[r] for r in p.get('rows', []) if r in rows]
            if not any(q in norm(r.get('quote')) for r in cited): out.append(('QUOTE', pid, t['words']))
        for s in card:
            for f in FIG.findall(str(s)):
                m = re.match(r'\$\s?([\d,.]+)\s?(bn|billion|m|million)?', f)
                if m: money.setdefault((float(m[1].replace(',', '')) * {'bn': 1e9, 'billion': 1e9, 'm': 1e6, 'million': 1e6, None: 1}[m[2]]), set()).add((f.strip().replace(' billion', 'bn'), pid))
        hidden = ' '.join(map(str, drawn(g)))
        words = len(f"{'' if g else t['words']} {t.get('small', '')} {hidden}".split())
        if (not t.get('who') and words / p['seconds'] > 4.5) or words > 24: out.append(('WALL', pid, f'{words} words in {p["seconds"]} s: {t["words"]}'))
vals = sorted(money)
for a, b in zip(vals, vals[1:]):
    if a and b / a < 1.01: out.append(('TWOFORMS', '', f'{sorted(money[a])} / {sorted(money[b])}'))
for a in vals:
    if len({f for f, _ in money[a]}) > 1: out.append(('TWOFORMS', '', f'{sorted(money[a])}'))
for k, pid, s in out: print(f'{k:8} {pid:14} {s}')
print(f'card_sweep: {n} cards, {len(out)} to read')
