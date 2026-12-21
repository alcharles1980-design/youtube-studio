#!/usr/bin/env python3
"""Document-page cards: the highlighted text must be the filing's own words (PILOT_LESSONS 106, from 104; fact review r33, 20 Dec 2026).
A card styled as a filing page (panels kind 'doc': a label such as "SPACEX 424B4 PROSPECTUS", a heading and highlighted text) tells the viewer
"this is what the document says". If the highlighted text is OUR words (a summary), the viewer is misled. So every highlighted quote (each part
between "..." gaps) must appear word for word, whitespace, case and curly/straight quotes ignored, in a saved file under VIDEO/research/sources/.
usage: python3 pipeline/qa/docpage_quotes.py content/<folder>      exit 1 on any FAIL.
Fix: show the real text, or move the card out of the document style (a plain card headed "IN PLAIN WORDS" / "OUR SUMMARY")."""
import pathlib, re, sys

def norm(t):
    t = t.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\u2013', '-').replace('\u2014', '-').replace('\u00a0', ' ')
    t = re.sub(r'\s+%', '%', t)
    return re.sub(r'\s+', ' ', t).strip().lower()

def segments(quote):
    return [norm(s).strip(' .,;:"\'') for s in re.split(r'\s*(?:\.\.\.|\u2026)\s*', quote) if len(norm(s).strip(' .,;:"\'')) >= 12]

def sources_text(video):
    d = pathlib.Path(video) / 'research/sources'
    return norm(' '.join(p.read_text(errors='ignore') for p in sorted(d.glob('*.txt')))) if d.exists() else ''

def doc_cards(video):
    """-> [(where, label, quote)] from every doc panel and every chart that draws a doc page (it calls panels.doc)."""
    sys.path.insert(0, str(pathlib.Path(video) / 'visuals'))
    import panels, charts
    panels.load_content(); seen = []
    for n, (k, sp, st) in panels.PANELS.items():
        if k == 'doc': seen.append((f'panel {n}', sp.get('kick', ''), sp.get('quote', '')))
    orig = panels.doc
    def grab(spec, n): seen.append(('chart doc', spec.get('kick', ''), spec.get('quote', ''))); return orig(spec, n)
    panels.doc = grab
    try:
        for s in range(8):
            try: charts.doc(s)
            except IndexError: break
    finally: panels.doc = orig
    return seen

def check(video):
    src = sources_text(video); out = []
    if not src: return [('FAIL', 'DOCPAGE: no saved sources in research/sources/')]
    cards = doc_cards(video)
    for where, label, quote in cards:
        miss = [s for s in segments(quote) if s not in src]
        if miss: out.append(('FAIL', f'DOCPAGE: {where} ({label}) highlights text that is not in any saved source: "{miss[0][:90]}"'))
    if not out: out.append(('PASS', f'DOCPAGE: all {len(cards)} document-page cards highlight the source\'s own words'))
    return out

if __name__ == '__main__':
    r = check(sys.argv[1]); [print(f'{s}  {m}') for s, m in r]
    n = sum(s == 'FAIL' for s, m in r); print(f'DOCPAGE-QUOTES: {n} FAIL'); sys.exit(1 if n else 0)
