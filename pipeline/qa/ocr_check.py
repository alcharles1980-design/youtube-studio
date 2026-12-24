#!/usr/bin/env python3
"""OCR-PICTURES: no AI-generated picture carries lettering nobody asked for (MASTER_PLAN phase 3; audit B2; SpaceX v4 showed "BONIK", "CONRT", "I-LET", "HAREK").

  python3 pipeline/qa/ocr_check.py content/<folder> [--out DIR] [--quiet]     read every picture (Tesseract, CPU), write DIR/ocr_report.md + DIR/ocr_crops/, then judge

How a picture is read (one pass misses most drawn lettering: of the four SpaceX words only BONIK is read at all by a plain pass, and only at half size):
  1. the whole picture twice (half size, one block; full size, sparse text);
  2. rows of letter-shaped dark blobs are found, each row is straightened by its own slope and read as one line in VARIANTS ways.
A spot counts as legible lettering only when two different passes read about the same word at confidence 70 or more (one sure reading alone is
mostly grass, coin edges or girders: with it, SpaceX went from 37 flagged pictures to 14, of which 10 carry real lettering; 3 faintly lettered pictures were dropped with the noise). It is then:
  invented  the word is not in the English dictionary (/usr/share/dict/american-english)
  unasked   a real word of 4+ letters that the picture's note did not ask for (words in "quotes" in the note, or its `text:` / `allow_text:` key)
FAIL for videos dated 2026-12-23 or later, else WARN. A reviewed false alarm goes in visuals/picture_checks_ok.yaml (pic_common.py).
Limits (measured on SpaceX): about 3 flags in 10 are not lettering, so look at the crop; a word only one pass can read is missed; lettering under about 14 px high, curved, heavily tilted or drawn in outline is not found; a misread letter may show (HAREK reads WAREK).
contract_check reads the cache only (.cache/ocr_pictures/<sha256>.json); a picture never read is reported, never passed. A reading a cloud run sent back (pack/ocr_cache/) counts as cached.
Workers: env YS_OCR_WORKERS, else every CPU the process may use."""
import csv, difflib, io, json, math, os, pathlib, re, shutil, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pic_common as pc

VERSION = 1
CACHE = pc.CACHE / 'ocr_pictures'
DICTS = ('/usr/share/dict/american-english', '/usr/share/dict/british-english')
MAX_ROWS = 30
VARIANTS = ((0, 32, .25, True), (0, 48, .25, False), (-3, 32, .25, False), (3, 32, .25, False), (0, 32, .5, False))      # (extra tilt, letter height, padding, black and white)


def words_of_dictionary():
    out = set()
    for f in DICTS:
        if os.path.exists(f): out.update(w.strip().lower() for w in open(f, errors='replace'))
    if not out: raise RuntimeError('no English dictionary: apt-get install wamerican')
    return out


def tesseract(im, psm):
    """-> [(word, conf, left, top, width, height)]"""
    b = io.BytesIO(); im.save(b, 'PNG')
    r = subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', str(psm), 'tsv'], input=b.getvalue(), capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT='1'), timeout=120)
    if r.returncode: raise RuntimeError(f'tesseract failed: {r.stderr.decode(errors="replace")[:200]}')
    rows = csv.DictReader(io.StringIO(r.stdout.decode(errors='replace')), delimiter='\t', quoting=csv.QUOTE_NONE)
    return [(x['text'].strip(), float(x['conf']), int(x['left']), int(x['top']), int(x['width']), int(x['height'])) for x in rows if (x.get('text') or '').strip()]


def letters(word):
    """'I-LET' -> 'ILET'; '' when the reading is not one word of 3+ letters in a normal case (noise from textures is mostly mixed case or symbols)."""
    w = re.sub(r"[-.,'’:]", '', word.strip().strip('.,;:!?()[]{}|\\/"“”‘’_*~=+<>'))
    if len(w) < 3 or not (w.isascii() and w.isalpha()) or not (w.isupper() or w.islower() or w.istitle()): return ''
    if set(w.lower()) <= set('ilftj') or len(set(w.lower())) == 1: return ''      # fences, bars and hatching read as "iil", "ill"
    return w


def letter_rows(gray):
    """-> [(x0, y0, x1, y1, letter height, slope in degrees)] rows of 3+ similar letter-shaped dark blobs."""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(gray).astype(float)
    m = (ndimage.uniform_filter(a, 31) - a) > 40
    lab, _ = ndimage.label(m); glyph = np.zeros_like(m)
    for i, s in enumerate(ndimage.find_objects(lab)):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if 8 <= h <= 130 and 2 <= w <= 150: glyph[s][lab[s] == i + 1] = True
    boxes = sorted((s[1].start, s[0].start, s[1].stop, s[0].stop) for s in ndimage.find_objects(ndimage.label(glyph)[0]))
    chains = []
    for x0, y0, x1, y1 in boxes:
        h = y1 - y0; best = None
        for c in chains:
            _, py0, px1, py1 = c[-1]; ph = py1 - py0; gap = x0 - px1
            if -.4 * ph <= gap <= .9 * ph and .65 < h / ph < 1.55 and abs((y0 + y1) / 2 - (py0 + py1) / 2) < .5 * ph and (best is None or gap < best[0]): best = (gap, c)
        if best: best[1].append((x0, y0, x1, y1))
        else: chains.append([(x0, y0, x1, y1)])
    out = []
    for c in chains:
        if len(c) < 3: continue
        slope = float(np.degrees(np.arctan(np.polyfit([(q[0] + q[2]) / 2 for q in c], [(q[1] + q[3]) / 2 for q in c], 1)[0])))
        h = float(np.median([q[3] - q[1] for q in c]))
        if abs(slope) <= 25: out.append((min(q[0] for q in c), min(q[1] for q in c), max(q[2] for q in c), max(q[3] for q in c), h, slope, len(c)))
    out.sort(key=lambda r: -r[4] * min(r[6], 12))
    return [r[:6] for r in out[:MAX_ROWS]]


def row_images(gray, row):
    import numpy as np
    from PIL import Image, ImageOps
    x0, y0, x1, y1, h, slope = row
    for tilt, target, pad, binary in VARIANTS:
        p = int(h * pad) + 2
        c = gray.crop((max(0, x0 - p), max(0, y0 - p), x1 + p, y1 + p)); fill = int(np.median(np.asarray(c)))
        c = c.rotate(slope + tilt, resample=Image.BICUBIC, expand=True, fillcolor=fill)
        k = target / h; c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
        t = int((h + p / 2) * k); c = c.crop((0, max(0, (c.height - t) // 2 - 4), c.width, min(c.height, (c.height + t) // 2 + 4)))
        if binary:
            a = np.asarray(c); c = Image.fromarray(np.where(a < (np.percentile(a, 5) + np.percentile(a, 80)) / 2, 0, 255).astype('uint8')); fill = 255
        yield ImageOps.expand(c, 20, fill=fill)


def read_spots(path):
    """-> [{'box': [x0,y0,x1,y1], 'readings': [[word letters, raw, conf, pass]]}] every place something word-like was read."""
    from PIL import Image
    g = Image.open(path).convert('L'); spots = []

    def add(box, word, conf, how):
        w = letters(word)
        if not w or conf < 45 or box[3] - box[1] < 14: return
        for s in spots:
            a = s['box']
            ix, iy = min(a[2], box[2]) - max(a[0], box[0]), min(a[3], box[3]) - max(a[1], box[1])
            if ix > 0 and iy > 0 and ix * iy >= .4 * min((a[2] - a[0]) * (a[3] - a[1]), (box[2] - box[0]) * (box[3] - box[1])):
                s['readings'].append([w, word, round(conf), how]); return
        spots.append({'box': [int(v) for v in box], 'readings': [[w, word, round(conf), how]]})

    for scale, psm in ((.5, 6), (1, 11)):
        im = g if scale == 1 else g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
        for word, conf, l, t, w, h in tesseract(im, psm): add([l / scale, t / scale, (l + w) / scale, (t + h) / scale], word, conf, f'full{scale}')
    for row in letter_rows(g):
        for n, im in enumerate(row_images(g, row)):
            for word, conf, *_ in tesseract(im, 7): add(list(row[:4]), word, conf, f'row{n}')
    return spots


def legible(spot):
    """-> (word, best confidence, number of agreeing passes) when the readings of this spot are sure enough, else None."""
    groups = {}
    for w, _, conf, how in spot['readings']:
        k = w.upper()
        g = next((x for x in groups if x == k or (len(k) >= 4 and difflib.SequenceMatcher(None, x, k).ratio() >= .75)), k)
        groups.setdefault(g, []).append((w, conf, how))
    best = None
    for rows in groups.values():
        top = max(rows, key=lambda r: r[1]); n = len({how for _, c, how in rows if c >= 70})
        if n >= 2:
            cand = (top[0], top[1], n)
            if best is None or (cand[2], cand[1]) > (best[2], best[1]): best = cand
    return best


def allowed_words(entry):
    entry = entry or {}
    texts = [m for q in re.findall(r'"([^"]+)"|“([^”]+)”|(?<![A-Za-z])\'([^\']+)\'(?![A-Za-z])', str(entry.get('note', ''))) for m in q if m]
    for k in ('text', 'allow_text'):
        v = entry.get(k)
        texts += [str(x) for x in v] if isinstance(v, list) else [str(v)] if v else []
    out = set()
    for t in texts:
        for w in t.split(): out.add(re.sub(r'[^A-Za-z]', '', w).upper())
    return out


def judge(spots, entry, dictionary):
    """-> [{'word', 'kind': 'invented'|'unasked', 'conf', 'agree', 'box'}]"""
    ok = allowed_words(entry); out = []
    for s in spots:
        got = legible(s)
        if not got: continue
        word, conf, n = got
        if word.upper() in ok: continue
        real = word.lower() in dictionary
        # a real word needs firmer evidence: textures make short real words ("ill", "ant")
        if real and not (len(word) >= 4 and (conf >= 85 or (n >= 3 and conf >= 70))): continue
        out.append({'word': word, 'kind': 'unasked' if real else 'invented', 'conf': conf, 'agree': n, 'box': s['box']})
    return out


def cache_file(path): return CACHE / f'{pc.sha(path)}.v{VERSION}.json'


def cloud_copy(name):
    """a reading a cloud pictures run sent back with its pack (pipeline/cloud_checks.py pictures), newest first; None when there is none"""
    found = sorted((pc.ROOT / 'WORK/cloud_checks/checks').glob(f'*/pictures-*/pack/ocr_cache/{name}'), key=lambda f: f.stat().st_mtime, reverse=True)
    return found[0] if found else None


def cgroup_cpus():
    """the CPUs a container is allowed by its quota (a Hugging Face job sees all 64 of the host and may use 8); None without a quota"""
    try:
        quota, period = pathlib.Path('/sys/fs/cgroup/cpu.max').read_text().split()
    except (OSError, ValueError):
        try: quota, period = (pathlib.Path(f'/sys/fs/cgroup/cpu/cpu.cfs_{n}_us').read_text() for n in ('quota', 'period'))
        except OSError: return None
    try: return math.ceil(int(quota) / int(period)) if int(quota) > 0 else None
    except ValueError: return None


def workers():
    """tesseract runs at once: env YS_OCR_WORKERS, else every CPU this process may use"""
    if os.environ.get('YS_OCR_WORKERS'): return max(1, int(os.environ['YS_OCR_WORKERS']))
    n = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else (os.cpu_count() or 1)
    return max(1, min(n, cgroup_cpus() or n))


def spots_of(path, read=False):
    f = cache_file(path)
    for g in (f, None):
        g = g or cloud_copy(f.name)
        if g and g.exists():
            try: return json.loads(g.read_text())
            except ValueError: pass
    if not read: return None
    s = read_spots(path); CACHE.mkdir(parents=True, exist_ok=True)
    t = f.with_suffix(f'.{os.getpid()}-{threading.get_ident()}.tmp'); t.write_text(json.dumps(s)); os.replace(t, f)
    return s


def findings(video, read=False):
    """-> ({picture id: [finding]}, [ids never read])"""
    pics = pc.pictures(video); entries = pc.notes(video); ok = pc.exceptions(video, 'ocr')
    if read:
        if not shutil.which('tesseract'): raise RuntimeError('tesseract is not installed: apt-get install tesseract-ocr')
        with ThreadPoolExecutor(workers()) as ex: list(ex.map(lambda p: spots_of(p, True), pics.values()))
    out, unread = {}, []
    dictionary = words_of_dictionary() if pics else set()
    for i, p in pics.items():
        s = spots_of(p)
        if s is None: unread.append(i); continue
        skip = {str(w).upper() for w in (ok.get(i) or {}).get('words', [])}
        f = [x for x in judge(s, entries.get(i), dictionary) if x['word'].upper() not in skip]
        if f: out[i] = f
    return out, unread


def report(video, out):
    """OUT/ocr_report.md and a crop of every finding."""
    from PIL import Image
    out = pathlib.Path(out); (out / 'ocr_crops').mkdir(parents=True, exist_ok=True)
    found, unread = findings(video); pics = pc.pictures(video)
    lines = [f'# Lettering found in AI pictures of {pc.name_of(video)}', '', f'{len(pics)} pictures, {len(found)} with lettering, {len(unread)} never read.', '',
             '| picture | read as | kind | confidence | crop |', '|---|---|---|---|---|']
    for i, fs in sorted(found.items()):
        im = Image.open(pics[i]).convert('RGB')
        for k, x in enumerate(fs):
            x0, y0, x1, y1 = x['box']; crop = out / 'ocr_crops' / f'{i}_{k}.jpg'
            im.crop((max(0, x0 - 20), max(0, y0 - 20), min(im.width, x1 + 20), min(im.height, y1 + 20))).save(crop, quality=90)
            lines.append(f'| {i} | {x["word"]} | {x["kind"]} | {x["conf"]} | ocr_crops/{crop.name} |')
    (out / 'ocr_report.md').write_text('\n'.join(lines) + '\n')


def check(video):
    """-> [(FAIL|WARN|PASS, message)] from the cache."""
    video = pathlib.Path(video); sev = pc.bad(video); pics = pc.pictures(video); gone = pc.missing_pictures(video)
    if not pics and not gone: return []
    found, unread = findings(video); res = []
    cmd = f'python3 pipeline/qa/ocr_check.py content/{pc.name_of(video)}'
    if gone: res.append((sev, f'OCR-PICTURES: {len(gone)} noted pictures are not on this machine (e.g. {", ".join(gone[:3])}): python3 pipeline/imagery/media_sync.py fetch content/{pc.name_of(video)}'))
    if unread: res.append((sev, f'OCR-PICTURES: {len(unread)} of {len(pics)} pictures never read for lettering (e.g. {", ".join(unread[:3])}): {cmd}'))
    for i, fs in sorted(found.items()):
        res.append((sev, f'OCR-PICTURES: {i} has lettering nobody asked for: ' + ', '.join(f'"{x["word"]}" ({x["kind"]}, {x["conf"]})' for x in fs[:5])))
    if not res: res.append(('PASS', f'OCR-PICTURES: no unasked lettering read in {len(pics)} pictures'))
    return res


def run(video, out=None):
    findings(video, read=True)
    if out: report(video, out)


if __name__ == '__main__':
    sys.exit(pc.cli(run, check, sys.argv[1:]))
