#!/usr/bin/env python3
"""QUOTE-GROUND (PILOT_LESSONS 217; anti-hallucination H3, 21 Dec 2026): every quote is word for word in its saved source. Text only, no network.

  python3 pipeline/qa/quote_ground.py content/<folder> [--quiet]

Checked:
  1. every claims.yaml row's `quote`: each part between "..." gaps is in the row's `saved` file (whole words; case, spacing, curly quotes, dashes, table bars and
     dot leaders ignored). A row with a quote and no saved copy, or whose words sit in ANOTHER saved file than the one it names, is reported.
     A row's `value` whose digits (also in thousands, millions, billions; percent) are not in its own quote is a WARN: read that row by eye.
  2. every spoken quotation of 3+ words (script.md) is in a saved source.
  3. every on-screen quotation: quote cards and quoted strings in visuals/spec.py, document-page cards and quoted strings in visuals/panels.py.
Not read: the drawn JavaScript of hook pages, and words inside pictures.
Strict (FAIL, exit 1) for videos dated 2026-12-21 or later; older videos get WARN lines only (PL183 pattern: a published or in-work video is not re-judged)."""
import html, pathlib, re, runpy, sys, unicodedata

HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import docpage_quotes

STRICT_FROM = '2026-12-21'
QUOTED = re.compile(r'["“]([^"”]+)["”]|‘([^‘’]{12,})’')
MAX_LINES = 40


def strict(video):
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', pathlib.Path(video).resolve().name)
    return bool(m) and m.group(1) >= STRICT_FROM


BLOCK = re.compile(r'(?i)<\s*(?:br|/p|/div|/td|/th|/tr|/li|/h\d)\b[^<>]*>')
TAGS = re.compile(r'</?[A-Za-z!?][^<>]*>')


def untag(t):
    """the visible words of a marked-up string: line and cell ends become a space, other tags vanish (a span inside a word does not split it)."""
    return html.unescape(TAGS.sub('', BLOCK.sub(' ', str(t))))


def norm(t):
    t = re.sub(r'\.{3,}', ' ', unicodedata.normalize('NFKC', str(t)).replace('|', ' '))      # NFKC: a PDF's "ﬁve" is "five"
    return re.sub(r'(?<=[a-z]-) (?=[a-z])', '', re.sub(r'\$ (?=\d)', '$', docpage_quotes.norm(t)))      # "high-<line end>speed" in a saved filing is "high-speed" (INBOX i112)


def read_source(f):
    t = f.read_text(errors='replace')
    return norm(untag(t) if f.suffix.lower() in ('.htm', '.html') else t)


def parts(quote):
    """the pieces of a quote between ellipses, normalised, outer punctuation off."""
    out = [norm(p).strip(' .,;:"\'') for p in re.split(r'\s*(?:\.\.\.|…|\[\.\.\.\])\s*', str(quote))]
    return [p for p in out if p]


def holds(text, part):
    """word for word: the part is in the (normalised) text and does not start or end inside a word or a number."""
    head = r'(?<!\w)(?<!\d[.,])' if part[:1].isdigit() else r'(?<![^\W\d])' if part[:1].isalpha() else ''
    tail = r'(?!\w)(?![.,]\d)' if part[-1:].isdigit() else r'(?![^\W\d])' if part[-1:].isalpha() else ''      # a footnote number may follow a word ("ahead.242")
    return re.search(head + re.escape(part) + tail, text) is not None


def rows_of(video):
    f = pathlib.Path(video) / 'claims.yaml'
    if not f.exists(): return []
    import yaml
    doc = yaml.safe_load(f.read_text()) or {}
    return [c for c in ((doc.get('claims') if isinstance(doc, dict) else None) or []) if isinstance(c, dict)]


def saved_file(video, row):
    """-> the row's saved file when it is a real file inside the video folder, else None."""
    sv = row.get('saved')
    if not sv: return None
    v = pathlib.Path(video).resolve(); f = (v / str(sv)).resolve()
    return f if f.is_file() and v in f.parents else None


def sources(video):
    """-> {relative name: normalised text} of every saved text source (research/sources, research/data)."""
    v = pathlib.Path(video); out = {}
    for d in ('research/sources', 'research/data'):
        for f in sorted((v / d).glob('*')) if (v / d).is_dir() else []:
            if f.is_file() and f.suffix.lower() in ('.txt', '.md', '.csv', '.json', '.htm', '.html') and not f.name.endswith('.manifest.json'):
                out[f'{d}/{f.name}'] = read_source(f)
    return out


def value_forms(val):
    """the ways a ledger value can stand in a source's own words."""
    out = set()
    for scale in (1, 1e3, 1e6, 1e9, 1e12, 0.01):
        x = abs(val) / scale
        if x < 0.05 or x >= 1e13: continue
        for d in (0, 1, 2, 3):
            s = f'{x:,.{d}f}'
            if abs(float(s.replace(',', '')) - x) <= 1e-9 * max(x, 1): out |= {s, s.replace(',', '')}
    return out


def value_in(val, quote):
    q = norm(quote)
    if any(re.search(r'(?<![\d.,])' + re.escape(f) + r'(?![\d]|[.,]\d)', q) for f in value_forms(val)): return True
    words = 'zero one two three four five six seven eight nine ten eleven twelve'.split()
    return val == int(val) and 0 <= val < len(words) and re.search(rf'\b{words[int(val)]}\b', q) is not None


def walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values(): yield from walk(v)
    elif isinstance(x, (list, tuple)):
        for v in x: yield from walk(v)
    elif isinstance(x, str): yield x


def quoted_in(text):
    for m in QUOTED.finditer(text):
        q = m.group(1) or m.group(2)
        if len(q.split()) >= 3: yield q


def screen_quotes(video):
    """-> ([(where, words)], [what could not be read])."""
    v = pathlib.Path(video); got, unread = [], []
    vis = v / 'visuals'
    spec_f, panels_f = vis / 'spec.py', vis / 'panels.py'
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
    if scene_plan.has(v):      # the film's quotations are in the scene file
        try:
            for where, text in scene_plan.screen_texts(v): got += [(f'scene {where}', q) for q in quoted_in(untag(text))]
            got += [(f'scene {sc.get("scene")} quote card', re.sub(r'^[^"\u201c]{1,40}: (?=["\u201c])', '', str(pic['text']['words'])).strip('"\u201c\u201d\u2018\u2019')) for sc, _, pic, _ in scene_plan.pictures(v) if (pic.get('text') or {}).get('type') == 'quote']
        except Exception as e: unread.append(f'visuals/SCENES.yaml: {type(e).__name__}: {str(e)[:80]}')
        return list(dict.fromkeys(got)), unread
    if spec_f.exists():
        sys.path.insert(0, str(vis))
        try:
            spec = runpy.run_path(str(spec_f))
            hook = spec.get('HOOK_PARAGRAPHS', 0)
            for i, e in enumerate(spec.get('SPEC', [])):
                where = f'spec.py paragraph {i + hook}'
                for o in walk(e):
                    if isinstance(o, dict):
                        pair = o.get('quote') if isinstance(o.get('quote'), (list, tuple)) else None
                        card, who = (o.get('q'), o.get('s')) if o.get('k') == 'quote' else (pair[0], pair[-1]) if pair else (None, None)
                        card = untag(card).strip() if card else ''
                        # a card is a quotation when it wears quotation marks or names a source; a card signed "OUR ..." is our own words
                        if card and (card[:1] in '"“‘' or not str(who or '').upper().startswith('OUR ')): got.append((where + ' quote card', card.strip('"“”‘’')))
                    elif isinstance(o, str): got += [(where, q) for q in quoted_in(untag(o))]
        except Exception as e: unread.append(f'visuals/spec.py: {type(e).__name__}: {str(e)[:80]}')
        finally: sys.path.remove(str(vis))
    if panels_f.exists():
        path_before = list(sys.path)
        for name in ('panels', 'charts'): sys.modules.pop(name, None)      # never another video's modules
        try:
            for where, label, quote in docpage_quotes.doc_cards(v):
                if quote: got.append((f'document card {where}', untag(quote)))
        except FileNotFoundError: pass                  # a chart page draws on a background picture that is not on this disk: the panels below are still read
        except Exception as e: unread.append(f'visuals/panels.py document cards: {type(e).__name__}: {str(e)[:80]}')
        try:
            sys.path.insert(0, str(vis)); import panels
            panels.load_content()
            for n, row in panels.PANELS.items():
                if row[0] == 'doc' and row[1].get('quote'): got.append((f'document card panel {n}', untag(row[1]['quote'])))
                for o in walk(row):
                    if isinstance(o, str): got += [(f'panel {n}', q) for q in quoted_in(untag(o))]
        except Exception as e: unread.append(f'visuals/panels.py: {type(e).__name__}: {str(e)[:80]}')
        finally: sys.path[:] = path_before      # docpage_quotes.doc_cards and the import above each add visuals/
    return list(dict.fromkeys(got)), unread


def spoken_quotes(video):
    import contract_check
    f = pathlib.Path(video) / 'script.md'
    if not f.exists(): return []
    spoken, _, _ = contract_check.read_script(f)
    return [(f'spoken, {sec}', q) for sec, _, text in spoken for q in quoted_in(re.sub(r'<[^<>]*>', ' ', text))]


def check(video):
    """-> [(FAIL|WARN|PASS, message)]."""
    v = pathlib.Path(video).resolve(); bad = 'FAIL' if strict(v) else 'WARN'; out = []
    src = sources(v); rows = rows_of(v); n = 0
    for c in rows:
        q = c.get('quote')
        if not q: continue
        n += 1; cid = c.get('id', '?'); f = saved_file(v, c); ps = parts(q)
        if f is None:
            out.append((bad, f'QUOTE-GROUND: {cid} has a quote but no saved copy on disk to read it in: "{str(q)[:80]}"'))
        else:
            text = read_source(f)
            miss = [p for p in ps if not holds(text, p)]
            if miss:
                other = [k for k, t in src.items() if all(holds(t, p) for p in ps)]
                out.append((bad, f'QUOTE-GROUND: {cid} quote is not word for word in {c.get("saved")}' + (f' (it is in {other[0]}: fix `saved`)' if other else '') + f': "{miss[0][:80]}"'))
        val = c.get('value')
        if isinstance(val, (int, float)) and not isinstance(val, bool) and c.get('kind') in ('primary', 'secondary') and not value_in(val, q):
            out.append(('WARN', f'QUOTE-GROUND: {cid} value {val:,} is not written in its own quote: "{str(q)[:80]}"'))
    spoken = spoken_quotes(v); screen, unread = screen_quotes(v)
    for where, words in spoken + screen:
        ps = parts(words)
        if ps and not any(all(holds(t, p) for p in ps) for t in src.values()):
            out.append((bad, f'QUOTE-GROUND: quotation in {where} is not word for word in any saved source: "{words[:80]}"'))
    out += [(bad, f'QUOTE-GROUND: could not read the on-screen quotes of {u}') for u in unread]
    if not any(s == bad for s, _ in out):
        out.append(('PASS', f'QUOTE-GROUND: {n} ledger quote(s), {len(spoken)} spoken and {len(screen)} on-screen quotation(s) read against {len(src)} saved source file(s)'))
    return out


def report(results, name, quiet=False):
    """print the lines (at most MAX_LINES a severity) and -> the exit code."""
    for sev in ('FAIL', 'WARN', 'PASS'):
        lines = [m for s, m in results if s == sev]
        if quiet and sev == 'WARN': continue
        for m in lines[:MAX_LINES]: print(f'{sev}  {m}')
        if len(lines) > MAX_LINES: print(f'{sev}  ... and {len(lines) - MAX_LINES} more')
    f = sum(s == 'FAIL' for s, _ in results); w = sum(s == 'WARN' for s, _ in results)
    print(f'{name}: {f} FAIL, {w} WARN'); return 1 if f else 0


if __name__ == '__main__':
    a = sys.argv[1:]; pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1 or not pathlib.Path(pos[0]).is_dir(): print(__doc__); sys.exit(2)
    sys.exit(report(check(pos[0]), 'QUOTE-GROUND', '--quiet' in a))

# Holds PILOT_LESSONS PL217 (channel/PILOT_LESSONS.md row 217; rule R20y, 21 Dec 2026): this file is that lesson's check.
