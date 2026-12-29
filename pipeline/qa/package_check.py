"""Packaging check (gate 11, channel/PACKAGING.md): checks a video's title, thumbnails, description, tags, hashtags and
chapters against YouTube's limits and our rules before Albert approves the package.
usage: python3 pipeline/qa/package_check.py content/<folder> [--length 16:44]
Reads metadata.json, UPLOAD.md, script.md, packaging.md and thumbnail/. Prints PASS / FAIL / WARN lines. Exits 1 on any FAIL.
--length (or the length in UPLOAD.md's "File:" line) is used to check the last chapter is inside the video."""
import json, re, subprocess, sys, pathlib
from PIL import Image

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'pipeline/qa'))
TITLE_PY = REPO / '.claude/skills/yt-package/title.py'
SUBJECT_TAGS = {'#Investing', '#Business', '#Finance', '#Economy', '#Stocks'}
FIXED = ['Not investment advice', 'synthetic voice']


def secs(t):
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(':'))))


def lint(title, thumb):
    r = subprocess.run([sys.executable, str(TITLE_PY), '--title', title, '--thumb', thumb, '--json'], capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except json.JSONDecodeError: return None
    return d[0] if isinstance(d, list) else d


def photo_lines(v, desc):
    """29 Dec 2026 (INBOX i635, i637): a scene film's photographs against the package. A photo credit in the description that belongs to no photo of the film (v6 credited a
    photographer whose picture was gone), a shown photo whose credit is missing, and the photos that carry no "Photo:" mark on screen, so the description's sentence is written from the list."""
    import scene_plan
    if not scene_plan.has(v): return []
    rows = scene_plan._source_rows(v); stem = lambda f: pathlib.PurePosixPath(str(f)).stem
    pics = [(f'{sc.get("scene")}.{i}', str(p.get('file')), p.get('layout') in (None, 'photo') and str(p.get('credit') or '').startswith('Photo:')) for sc, i, p, _ in scene_plan.pictures(v)]
    pics += [(f'small picture "{k}"', str(row[0]), False) for k, row in (scene_plan._graphics_file(v).get('payer_pictures') or {}).items()]
    photos = [(k, f, m) for k, f, m in pics if 'visuals/archive/' in f]; out = []; flat = lambda t: re.sub(r'\W+', ' ', str(t)).strip().lower()
    held = {flat((rows.get(stem(f)) or {}).get('credit_line')) for _, f, _ in photos} - {''}
    named = [c.strip() for c in re.findall(r'Image: [^\u00b7\n]+', desc)]
    extra = [c for c in named if not any(flat(c).startswith(h) or h.startswith(flat(c)) for h in held if len(h.split()) > 1)]
    gone = [h for h in held if h not in flat(desc)]
    for c in extra: out.append(('WARN', f'photo credit "{c}" in the description belongs to no photograph the film shows'))
    for h in gone: out.append(('WARN', f'a photograph in the film has the credit "{h}", which the description does not give'))
    if photos and not extra and not gone: out.append(('PASS', f'photo credits: the description names the credits of the {len(photos)} photographs the film shows'))
    bare = [k for k, _, m in photos if not m]
    if bare: out.append(('WARN', f'{len(bare)} photographs carry no "Photo:" mark on screen: {", ".join(bare[:12])}. What the description says about photographs must hold for these too'))
    return out


def main(v, length=None):
    v = pathlib.Path(v); out = []
    add = lambda lvl, msg: out.append((lvl, msg))
    m = json.load(open(v / 'metadata.json'))
    up = (v / 'UPLOAD.md').read_text() if (v / 'UPLOAD.md').exists() else ''
    script = (v / 'script.md').read_text() if (v / 'script.md').exists() else ''
    title, desc = m.get('title', ''), m.get('description', '')
    # title
    if not title: add('FAIL', 'no title in metadata.json')
    elif len(title) > 100: add('FAIL', f'title is {len(title)} characters (YouTube max 100)')
    else: add('PASS' if len(title) <= 60 else 'WARN', f'title {len(title)} characters (about 60 show in desktop search)')
    for n in re.findall(r'\$?\d[\d,.]*\s*(?:billion|million|trillion|[BMK])?', title):
        core = re.sub(r'[^\d.]', '', n)
        if core and core not in re.sub(r'[,$]', '', script): add('FAIL', f'number "{n.strip()}" in the title is not in script.md (check its Sources)')
    # thumbnails and their words. Each thumbnail is linted against the title it is shown with in the A/B test
    # (metadata.json "ab_test"; default A with title A, B with title B). The person's name must be on both (Albert,
    # 13 Dec 2026: metadata.json "name_in_thumbnails"); it is the one word allowed to repeat the title.
    name = m.get('name_in_thumbnails', '').upper()
    pairs = m.get('ab_test') or {'pair_1': {'title': 'title', 'thumbnail': 'thumbnail'}, 'pair_2': {'title': 'title_b', 'thumbnail': 'thumbnail_b'}}
    if not name: add('FAIL', 'metadata.json "name_in_thumbnails" empty: the person\'s name goes on both thumbnails')
    for key, img, label in (('thumbnail_text', 'thumbnail.png', 'A'), ('thumbnail_b_text', 'thumbnail-b.png', 'B')):
        p = v / 'thumbnail' / img
        if not p.exists(): add('FAIL', f'thumbnail {label} missing (thumbnail/{img})'); continue
        im = Image.open(p); kb = p.stat().st_size // 1024
        add('PASS' if im.size == (1280, 720) and kb < 2048 else 'FAIL', f'thumbnail {label}: {im.size[0]}x{im.size[1]}, {kb} KB (needs 1280x720, under 2 MB)')
        words = m.get(key, '').replace(' / ', ' ').replace('|', ' ')
        if not words: add('FAIL', f'metadata.json "{key}" empty (the words on thumbnail {label})'); continue
        if name and name not in words.upper(): add('FAIL', f'thumbnail {label} words "{words}" do not include the name {name}')
        paired = next((pp['title'] for pp in pairs.values() if pp['thumbnail'] == key.replace('_text', '')), 'title')
        ptitle = m.get(paired, '') or title
        rest = re.sub(rf"\b{re.escape(name)}'?S?\b", '', words.upper()).strip() if name else words
        r = lint(ptitle, rest)
        if r is None: add('WARN', f'title.py could not lint thumbnail {label}'); continue
        names = {f[0] if isinstance(f, (list, tuple)) else str(f).split()[0] for f in r.get('issues', [])}
        bad = names & {'duplicate'}
        nwords = len(words.split())
        if not 2 <= nwords <= 4: bad = bad | {f'{nwords} words (2-4)'}
        add('FAIL' if bad else 'PASS', f'thumbnail {label} "{words}" shown with {paired.replace("_", " ")} "{ptitle}": ' + (', '.join(sorted(bad)) if bad else 'no repeat beyond the name, 2-4 words'))
    # what each A/B pair says when read as one line: on 28 Dec 2026 "$19.6 billion" in a title beside MUSK'S AI BILL read as the AI bill, which was $16.4 billion (P104)
    for k, pp in pairs.items():
        t = m.get(pp['title'], ''); w = m.get(pp['thumbnail'] + '_text', '').replace(' / ', ' ').replace('|', ' ')
        if not t or not w: continue
        mt, mw = (set(re.findall(r'[$€£]\s?\d[\d,.]*', x)) for x in (t, w))
        lone = 'title' if mt - mw else 'thumbnail' if mw - mt else ''
        add('WARN' if lone else 'PASS', f'{k} read as one line: "{w}" + "{t}"' + (f'. The money figure of the {lone} is not in the other half: would a viewer take it for the amount of what the other half names?' if lone else ''))
    if m.get('title_b'):
        tb = lint(m['title_b'], '')
        if tb: add('PASS' if tb.get('score', 0) >= 85 else 'WARN', f"title B score {tb.get('score')}/100")
    tl = lint(title, '')
    if tl: add('PASS' if tl.get('score', 0) >= 85 else 'WARN', f"title score {tl.get('score')}/100 (title.py; aim 85+)")
    # description
    first2 = ' '.join(desc.strip().split('\n')[:2])
    add('PASS' if len(first2) >= 60 else 'WARN', f'description opening: {len(first2)} characters before "...more"')
    for f in FIXED: add('PASS' if f.lower() in desc.lower() else 'FAIL', f'description has "{f}"')
    if len(desc) > 5000: add('FAIL', f'description {len(desc)} characters (max 5000)')
    if 'Sources' not in desc: add('FAIL', 'description has no Sources section')
    try: out += photo_lines(v, desc)
    except Exception as e: add('WARN', f'the photographs of the scene file could not be read ({type(e).__name__}: {str(e)[:80]})')
    # searches (from UPLOAD.md "The three searches")
    s3 = re.findall(r'^\d\.\s*"([^"]+)"', up, re.M)
    if len(s3) < 3: add('WARN', 'UPLOAD.md lists fewer than 3 searches the video should win')
    for q in s3:
        words = [w for w in re.findall(r"[a-z']+", q.lower()) if len(w) > 3]
        hit = sum(w in (title + ' ' + first2).lower() for w in words)
        add('PASS' if words and hit / len(words) >= 0.6 else 'WARN', f'search "{q}": {hit}/{len(words)} key words in the title or first two lines')
    # hashtags
    tags_h = re.findall(r'(?<!\w)#\w+', desc)
    tail = re.findall(r'(?<!\w)#\w+', desc.strip().split('\n')[-1])
    add('PASS' if len(tags_h) == 3 and tail == tags_h else 'FAIL', f'hashtags: {len(tags_h)} ({" ".join(tags_h)}); rule: exactly 3, on the last line')
    if tags_h and tags_h[-1] not in SUBJECT_TAGS: add('WARN', f'third hashtag {tags_h[-1]} is not one of {sorted(SUBJECT_TAGS)}')
    # tags
    tags = m.get('tags', []); chars = len(','.join(tags))
    add('PASS' if 8 <= len(tags) <= 15 and chars <= 500 else 'FAIL', f'tags: {len(tags)}, {chars} characters (rule: 8-15, under 500)')
    # chapters
    ch = m.get('chapters', [])
    L = secs(length) if length else (secs(mm.group(1)) if (mm := re.search(r'(\d+:\d\d)\)', up)) else None)
    ts = [secs(c['time']) for c in ch]
    ok = len(ch) >= 3 and ts and ts[0] == 0 and all(b - a >= 10 for a, b in zip(ts, ts[1:])) and (L is None or ts[-1] <= L - 10)
    add('PASS' if ok else 'FAIL', f'chapters: {len(ch)}, first {ch[0]["time"] if ch else "-"}, ascending and 10 s+ apart' + (f', last inside {length or "the video"}' if L else ''))
    for c in ch:
        if f"{c['time']} {c['title']}" not in desc: add('FAIL', f'chapter "{c["time"]} {c["title"]}" missing from the description')
    # packaging worksheet
    if not (v / 'packaging.md').exists(): add('WARN', 'no packaging.md (the evidence and candidates behind the choices)')
    if re.search(r'\b(buy|sell) (this|now|the stock)\b', title + ' ' + desc, re.I): add('FAIL', 'wording that reads as advice')
    for lvl, msg in out: print(f'{lvl:4}  {msg}')
    fails = sum(l == 'FAIL' for l, _ in out)
    print(f'\n{fails} FAIL, {sum(l == "WARN" for l, _ in out)} WARN')
    return fails


if __name__ == '__main__':
    a = sys.argv[1:]
    sys.exit(1 if main(a[0], a[a.index('--length') + 1] if '--length' in a else None) else 0)
