#!/usr/bin/env python3
"""A scene film's pictures on large sheets, looked at by ourselves before the fresh picture review (2 Jan 2027: Credo's seventh review failed
with 9 REAL faults and a first large look at Oracle and Marvell found 15 and 14; a reviewer opening 200+ pictures at full size ran out of memory).

  python3 pipeline/qa/review_sheets.py content/<folder> [OUT]          sheets of six (760 px wide each) in film order, and sheets.json
                                                                       (OUT: WORK/review_sheets/<folder>/)
  python3 pipeline/qa/review_sheets.py content/<folder> --template      the sheets, and the empty record audits/sheets_selfcheck.md
  python3 pipeline/qa/review_sheets.py content/<folder> --check         exit 1 until the record covers the pictures as they are now
  python3 pipeline/qa/review_sheets.py content/<folder> --seen ID ...   after looking at changed pictures again: record them (no ID: the header only)

`scripts/review.py launch pictures` runs --check and refuses until it passes."""
import hashlib, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import versions  # noqa: E402

PER, W, H, CAP = 6, 760, 428, 56
IMAGES = ('.jpg', '.png', '.jpeg', '.webp')
RECORD = 'audits/sheets_selfcheck.md'
SHOWN = '## Pictures shown (kept by the tool; do not edit)'
COLUMNS = '| id | words | what a viewer sees | serious or small | fixed (yes, or no: why) |'
PICTURE_LINE = re.compile(r'- ([0-9a-f]{12}) ([0-9a-f]{12}) ([^|]+?)\s*')      # picture sha, sha of the words it runs under, file


class Problem(Exception):
    pass


def plan(folder):
    """-> [dict(id, file, sha256, words_sha, scene, words, also, sheet)] in film order, each picture file once."""
    import yaml
    f = folder / 'visuals/SCENES.yaml'
    if not f.is_file(): raise Problem(f'{folder.name} has no visuals/SCENES.yaml: sheets are for scene films only, so there is nothing to do here.')
    items, first = [], {}

    def add(file, scene, words):
        words = ' '.join(str(words).split())
        if file not in first: first[file] = dict(file=file, scene=str(scene), words=words, also=[]); items.append(first[file])
        elif (str(scene), words) != (first[file]['scene'], first[file]['words']): first[file]['also'].append((str(scene), words))

    def walk(x, scene='', listed=False):
        if isinstance(x, dict):
            scene = x.get('scene', scene)
            pics = x.get('pictures')
            if isinstance(pics, list):      # the words a picture runs under: from its from_words to the next picture's
                said = str(x.get('spoken') or ''); low = said.lower(); at, cur = [], 0
                for p in pics:
                    w = str((p or {}).get('from_words') or '').lower(); i = low.find(w, cur) if w else -1
                    at.append(i); cur = i + 1 if i >= 0 else cur
                for n, p in enumerate(pics):
                    end = next((i for i in at[n + 1:] if i >= 0), len(said))
                    if isinstance(p, dict) and str(p.get('file', '')).lower().endswith(IMAGES):
                        add(p['file'], scene, said[at[n]:end] if at[n] >= 0 else p.get('from_words') or said)
            if not listed and str(x.get('file', '')).lower().endswith(IMAGES): add(x['file'], scene, x.get('words') or x.get('from_words') or '')
            for k, v in x.items():
                if k == 'pictures' and isinstance(v, list):
                    for p in v: walk(p, scene, True)      # added above, with the words it runs under
                else: walk(v, scene)
        elif isinstance(x, list):
            for v in x: walk(v, scene)

    walk(yaml.safe_load(f.read_text()))
    if not items: raise Problem(f'{folder.name}: visuals/SCENES.yaml names no picture')
    missing = [i['file'] for i in items if not (folder / i['file']).is_file()]
    if missing: raise Problem(f'{len(missing)} picture(s) named in SCENES.yaml are missing: ' + ', '.join(missing[:6]) + (' ...' if len(missing) > 6 else '') + f' (fetch the media: python3 pipeline/imagery/media_sync.py fetch content/{folder.name})')
    stems = [pathlib.Path(i['file']).stem for i in items]
    for n, (i, stem) in enumerate(zip(items, stems)):
        i['id'] = stem if stems.count(stem) == 1 else i['file']
        i['sha256'] = hashlib.sha256((folder / i['file']).read_bytes()).hexdigest()
        i['words_sha'] = hashlib.sha256('\n'.join([i['words']] + [w for _, w in i['also']]).encode()).hexdigest()[:12]
        i['sheet'] = n // PER + 1
    return items


def sheet_count(items): return items[-1]['sheet']


def build(folder, out=None):
    """Writes sheet_NN.jpg and sheets.json (written last) into out -> (out, items)."""
    from PIL import Image, ImageDraw, ImageFont
    items = plan(folder); out = pathlib.Path(out or ROOT / 'WORK/review_sheets' / folder.name); out.mkdir(parents=True, exist_ok=True)
    (out / 'sheets.json').unlink(missing_ok=True)      # a build that stops half way leaves no list that looks complete
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
    except OSError: font = ImageFont.load_default(size=18)
    for n in range(sheet_count(items)):
        img = Image.new('RGB', (W * 2, (H + CAP) * 3), 'white'); draw = ImageDraw.Draw(img)
        for k, it in enumerate(items[n * PER:(n + 1) * PER]):
            x, y = (k % 2) * W, (k // 2) * (H + CAP)
            try:
                with Image.open(folder / it['file']) as a:
                    a = a.convert('RGB'); a.thumbnail((W - 6, H)); img.paste(a, (x, y))
            except OSError as e: raise Problem(f'{it["file"]} cannot be read as a picture ({type(e).__name__})')
            draw.text((x + 4, y + H + 3), f'{it["id"]}  ({it["scene"]}' + (f'; also at {", ".join(s for s, _ in it["also"])}' if it['also'] else '') + f')\n{it["words"][:78]}', fill='black', font=font)
        img.save(out / f'sheet_{n + 1:02d}.jpg', quality=88)
    for old in out.glob('sheet_*.jpg'):      # sheets of an earlier, longer plan would be read as part of this one
        m = re.fullmatch(r'sheet_(\d+)\.jpg', old.name)
        if m and int(m.group(1)) > sheet_count(items): old.unlink()
    tmp = out / 'sheets.json.tmp'
    tmp.write_text(json.dumps(dict(screen_sha=versions.screen_sha(folder), sheets=sheet_count(items), pictures=items), indent=1))
    os.replace(tmp, out / 'sheets.json')
    return out, items


# ---------- the record ----------
def looked(i): return i['sha256'][:12], i['words_sha']


def shown_lines(items): return [' '.join(('-',) + looked(i) + (i['file'],)) for i in items]


def template(folder):
    f = folder / RECORD
    if f.exists(): raise Problem(f'{f} is there already and is not overwritten (it holds what was seen). Changed pictures: --seen ID ...')
    out, items = build(folder)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('\n'.join([
        f'Screen sha: {versions.screen_sha(folder)}', f'Pictures: {len(items)}', 'Sheets seen:', '',
        '# Sheets self-check (art-director)', '',
        f'Look at every sheet in {out} ({sheet_count(items)} sheets). Then write the sheets you looked at after "Sheets seen:" (like 1-{sheet_count(items)}),',
        'and one row per fault, in the table. A serious row stays open until its last column is exactly "yes" (fixed) or "no: <why>".', '',
        COLUMNS, '|---|---|---|---|---|', '', SHOWN, ''] + shown_lines(items)) + '\n')
    return f, out


def read_record(folder):
    """-> (text, head, shown {file: (picture sha, words sha)}, [numbers of the lines below the list's heading that are no picture line])."""
    f = folder / RECORD
    if not f.is_file(): return None, None, None, None
    text = f.read_text(errors='replace')
    head, _, tail = text.partition(SHOWN)
    shown, stray, first = {}, [], head.count('\n') + 1
    for n, line in enumerate(tail.split('\n'), first):
        m = PICTURE_LINE.fullmatch(line)
        if m: shown[m.group(3)] = (m.group(1), m.group(2))
        elif line.strip() and n > first: stray.append(n)
    return text, head, shown, stray


def stray_problem(stray):
    return f'line(s) {", ".join(map(str, stray[:8]))} below "{SHOWN}" are no picture line: move them above that heading (a fault row goes in the table)'


def row_problems(text):
    """A line with a bar is a fault row wherever it stands in the record, indented or not."""
    bad = []
    for n, line in enumerate(text.split('\n'), 1):
        line = line.strip()
        if '|' not in line or line == COLUMNS or not line.strip('|-: '): continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        level = cells[-2].lower().strip('* ') if len(cells) >= 5 else ''
        if level not in ('serious', 'small'): bad.append(f'line {n}: a fault row needs five columns with "serious" or "small" in the fourth: {line[:80]}')
        elif level == 'serious' and not re.fullmatch(r'yes|no:\s*\S.*', cells[-1], re.I): bad.append(f'line {n}: open serious fault: {cells[0]}: {cells[2][:60]}')
    return bad


def sheets_named(value):
    """'1-4, 7' -> {1,2,3,4,7}; None when it is not a list of sheet numbers."""
    got = set()
    for part in filter(None, re.split(r'\s*,\s*', value.strip())):
        m = re.fullmatch(r'(\d+)(?:\s*-\s*(\d+))?', part)
        if not m: return None
        got |= set(range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1))
    return got


def check(folder):
    """-> (problems, the next command). [] = the record covers the pictures as they are now. Raises Problem when the pictures cannot be read."""
    items = plan(folder); cmd = f'python3 pipeline/qa/review_sheets.py content/{folder.name}'
    text, head, shown, stray = read_record(folder)
    if text is None: return [f'there is no {RECORD}: nobody has looked at the pictures large'], f'{cmd} --template   (then the art-director looks at every sheet and fills it)'
    bad, M = [], sheet_count(items)
    if not re.match(r'Screen sha: [0-9a-f]{12}\s*\n', text): bad.append('line 1 is not "Screen sha: X"')
    n = re.search(r'^Pictures:[ \t]*(\d+)[ \t]*$', head, re.M)
    if not n or int(n.group(1)) != len(items): bad.append(f'"Pictures: {n.group(1) if n else "?"}" but the film has {len(items)}')
    s = re.search(r'^Sheets seen:(.*)$', head, re.M); named = sheets_named(s.group(1)) if s else None
    if not named: bad.append(f'"Sheets seen:" names no sheet (write like 1-{M}, after looking)')
    elif set(range(1, M + 1)) - named: bad.append('sheets not named as seen: ' + ', '.join(map(str, sorted(set(range(1, M + 1)) - named)[:12])))
    if stray: bad.append(stray_problem(stray))
    bad += row_problems(text)      # before the changed pictures: the caller shows the first few
    changed = [i for i in items if shown.get(i['file']) != looked(i)]
    for i in changed[:12]:
        was = shown.get(i['file'])
        what = 'new' if not was else 'changed' if was[0] != i['sha256'][:12] else 'under other words'
        bad.append(f'{what} since it was looked at: {i["id"]} (sheet {i["sheet"]:02d})')
    if len(changed) > 12: bad.append(f'... and {len(changed) - 12} more changed or new pictures')
    if not bad: return [], None
    if changed: return bad, f'{cmd}   (look at the sheets named above, then: {cmd} --seen ' + ' '.join(i['id'] for i in changed[:12]) + ')'
    return bad, f'fill or mend content/{folder.name}/{RECORD}, then {cmd} --check' + (f'   (header only: {cmd} --seen)' if not n or int(n.group(1)) != len(items) else '')


def seen(folder, ids):
    text, head, shown, stray = read_record(folder)
    if text is None: raise Problem(f'there is no {RECORD}: start with --template')
    if stray: raise Problem(stray_problem(stray) + '. Nothing was written.')
    items = build(folder)[1]; by = {i['id']: i for i in items}
    unknown = [i for i in ids if i not in by]
    if unknown: raise Problem('no such picture: ' + ', '.join(unknown))
    for i in ids: shown[by[i]['file']] = looked(by[i])
    head = re.sub(r'\AScreen sha:.*', f'Screen sha: {versions.screen_sha(folder)}', head)
    head = re.sub(r'^Pictures:.*$', f'Pictures: {len(items)}', head, count=1, flags=re.M)
    tmp = folder / (RECORD + '.tmp')
    order = [i['file'] for i in items if i['file'] in shown]
    order += [x for x in shown if x not in order]      # no line is dropped, not even a removed picture's
    tmp.write_text(head + SHOWN + '\n\n' + ''.join(' '.join(('-',) + shown[x] + (x,)) + '\n' for x in order))
    os.replace(tmp, folder / RECORD)


def main(argv):
    flags = [a for a in argv if a.startswith('--')]; pos = [a for a in argv if not a.startswith('--')]
    if not pos or len(flags) > 1 or set(flags) - {'--template', '--check', '--seen'}: print(__doc__); return 2
    folder = pathlib.Path(pos[0])
    folder = (folder if folder.is_dir() else ROOT / folder).resolve()
    if not folder.is_dir(): print(f'review_sheets: {pos[0]} is not a folder'); return 2
    try:
        if flags == ['--check']:
            bad, cmd = check(folder)
            if bad: print('SHEETS CHECK FAIL\n' + '\n'.join('  ' + b for b in bad) + f'\nnext: {cmd}'); return 1
            print('SHEETS CHECK PASS: every picture as it is now is recorded as seen, no serious fault open')
        elif flags == ['--template']:
            f, out = template(folder); print(f'sheets: {out}\nrecord to fill: {f}')
        elif flags == ['--seen']: seen(folder, pos[1:]); print(f'recorded as seen: {len(pos) - 1} picture(s)')
        else:
            out, items = build(folder, pos[1] if len(pos) > 1 else None)
            print(f'{len(items)} pictures on {sheet_count(items)} sheets: {out}')
    except Problem as e: print(f'review_sheets: {e}'); return 2
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
