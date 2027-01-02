"""pipeline/qa/review_sheets.py and its gate in scripts/review.py launch pictures (2 Jan 2027: picture faults kept reaching reviews because nobody
had seen the pictures large). Runs in a scratch repo with drawn pictures of its own."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from review_fixture import Scratch, sh
fails = []
def ok(c, m):
    if not c: fails.append(m)

T = Scratch(); S, c = T.S, T.c
try:
    from PIL import Image
    (S / '.gitignore').write_text('content/x/visuals/backgrounds/\n/WORK/\n')
    (c / 'visuals/backgrounds').mkdir()
    def draw(n, colour): Image.new('RGB', (320, 180), colour).save(c / f'visuals/backgrounds/p{n}.jpg')
    for n in range(8): draw(n, (30 * n, 100, 150))
    said = ' '.join(f'word{n}' for n in range(8))
    (c / 'visuals/SCENES.yaml').write_text('scenes:\n- scene: p00.1\n  spoken: ' + said + '\n  pictures:\n' +
        ''.join(f'  - {{file: visuals/backgrounds/p{n}.jpg, from_words: word{n}}}\n' for n in range(8)))
    hook, brk = T.tmp / 'hook.jpg', T.tmp / 'break_1.jpg'
    for f in (hook, brk): f.write_bytes(b'x')
    T.commit('scene film')
    tool = lambda *a: sh([sys.executable, 'pipeline/qa/review_sheets.py', 'content/x', *a], S)
    launch = lambda: T.rv('launch', 'pictures', 'content/x', '--draft', '1', '--attach', str(hook), '--attach', str(brk))
    rec = c / 'audits/sheets_selfcheck.md'
    def sub(a, b): rec.write_text(rec.read_text().replace(a, b, 1))

    # refused launch: no record; no round is counted
    r = launch()
    ok(r.returncode != 0 and 'review_sheets.py content/x --template' in r.stderr, 'launch without the record must be refused with the command: ' + (r.stdout + r.stderr)[-300:])
    ok(not T.rows(), 'a refused launch counts no round')

    # the sheets
    r = tool(); out = S / 'WORK/review_sheets/x'
    ok(r.returncode == 0 and (out / 'sheet_02.jpg').is_file(), 'sheets not built: ' + r.stdout + r.stderr)
    if (out / 'sheets.json').is_file():
        j = json.loads((out / 'sheets.json').read_text())
        ok(j['sheets'] == 2 and [p['id'] for p in j['pictures']] == [f'p{n}' for n in range(8)] and j['pictures'][6]['sheet'] == 2 and len(j['pictures'][0]['sha256']) == 64 and re.fullmatch('[0-9a-f]{12}', j['screen_sha']), 'sheets.json: ' + str(j)[:300])
        ok(j['pictures'][1]['words'] == 'word1', 'the words a picture runs under: ' + j['pictures'][1]['words'])
    else: ok(False, 'no sheets.json')
    (c / 'visuals/backgrounds/p3.jpg').rename(T.tmp / 'p3.jpg'); r = tool()
    ok(r.returncode != 0 and 'p3.jpg' in r.stdout and 'media_sync.py fetch content/x' in r.stdout, 'a missing picture must fail with the command that fetches it: ' + r.stdout)
    (T.tmp / 'p3.jpg').rename(c / 'visuals/backgrounds/p3.jpg')

    # the untouched template
    r = tool('--template'); ok(r.returncode == 0, '--template: ' + r.stdout + r.stderr)
    r = tool('--check'); ok(r.returncode == 1 and 'Sheets seen' in r.stdout, 'the untouched template must not pass: ' + r.stdout)
    ok(tool('--template').returncode != 0, 'the record is never overwritten')

    # a missing sheet
    sub('Sheets seen:', 'Sheets seen: 1')
    r = tool('--check'); ok(r.returncode == 1 and 'not named as seen: 2' in r.stdout, 'a missing sheet: ' + r.stdout)
    sub('Sheets seen: 1', 'Sheets seen: 1-2')
    r = tool('--check'); ok(r.returncode == 0, 'a filled record must pass: ' + r.stdout)

    # serious rows
    sub('|---|---|---|---|---|', '|---|---|---|---|---|\n| p2 | word2 | a bent hand | serious | fixed? not yet |\n| p4 | word4 | dull | small | no: fine on a phone |')
    r = tool('--check'); ok(r.returncode == 1 and 'open serious fault: p2' in r.stdout and 'p4' not in r.stdout, 'an open serious row: ' + r.stdout)
    for cell, closed in (('fixed', False), ('yes, nearly', False), ('no:', False), ('no', False), ('no: a reflection, seen full size', True), ('yes', True)):
        before = rec.read_text(); sub('fixed? not yet', cell); r = tool('--check')
        ok((r.returncode == 0) == closed, f'last column {cell!r} of a serious row: ' + r.stdout)
        if cell != 'yes': rec.write_text(before)

    # a row anywhere in the file counts: at the end (cat >>), indented, without its first bar; --seen writes nothing away
    clean = rec.read_text()
    for name, row in (('at the end', '| p6 | word6 | six fingers | serious | open |'), ('indented at the end', '  | p6 | word6 | six fingers | serious | open |'), ('with no first bar', 'p6 | word6 | six fingers | serious | open |')):
        rec.write_text(clean + row + '\n'); n = len(rec.read_text().splitlines())
        r = tool('--check'); ok(r.returncode == 1 and 'open serious fault: p6' in r.stdout and f'line(s) {n} below' in r.stdout, f'a row {name}: ' + r.stdout)
        before = rec.read_text(); r = tool('--seen', 'p6'); ok(r.returncode != 0 and str(n) in r.stdout and rec.read_text() == before, f'--seen with a row {name} must write nothing: ' + r.stdout)
    rec.write_text(clean + 'p6 has six fingers\n'); r = tool('--check'); ok(r.returncode == 1 and 'no picture line' in r.stdout, 'a stray sentence below the list: ' + r.stdout)
    rec.write_text(clean.replace('|---|---|---|---|---|', '|---|---|---|---|---|\n   | p6 | word6 | six fingers | serious | open |'))
    r = tool('--check'); ok(r.returncode == 1 and 'open serious fault: p6' in r.stdout, 'an indented row in the table: ' + r.stdout)
    rec.write_text(clean)

    # two pictures swapped under each other's words are asked for again, no picture file having changed
    plan = c / 'visuals/SCENES.yaml'; was = plan.read_text()
    plan.write_text(was.replace('p1.jpg', 'pX.jpg').replace('p6.jpg', 'p1.jpg').replace('pX.jpg', 'p6.jpg'))
    r = tool('--check'); ok(r.returncode == 1 and 'under other words since it was looked at: p6' in r.stdout and 'p1 (sheet' in r.stdout and 'p4 (sheet' not in r.stdout, 'swapped pictures: ' + r.stdout)
    plan.write_text(was)

    # a changed picture asks for that one only
    draw(5, (250, 250, 20))
    r = tool('--check')
    ok(r.returncode == 1 and 'p5 (sheet 01)' in r.stdout and '--seen p5' in r.stdout and 'p4 (sheet' not in r.stdout, 'a changed picture: ' + r.stdout)
    r = launch(); ok(r.returncode != 0 and 'p5' in r.stderr and not T.rows(), 'launch with a changed picture must be refused: ' + r.stderr[-300:])
    r = tool('--seen', 'p5'); ok(r.returncode == 0, '--seen: ' + r.stdout + r.stderr)
    r = tool('--check'); ok(r.returncode == 0, 'after looking again it passes: ' + r.stdout)

    # allowed launch
    T.commit('record')
    r = launch()
    ok(r.returncode == 0 and 'open full size only for suspects, at most 30' in r.stdout, 'launch with a good record: ' + (r.stdout + r.stderr)[-400:])
    if r.returncode == 0:
        k = T.rec('pictures'); sheets = pathlib.Path(k['sheets'])
        ok(str(sheets) in r.stdout and (sheets / 'sheet_02.jpg').is_file() and (sheets / 'sheets.json').is_file(), 'the brief names the built sheets')
        ok(not (pathlib.Path(k['frozen']) / 'audits/sheets_selfcheck.md').exists(), 'the reviewer must not get our faults list')

    # no SCENES.yaml
    (c / 'visuals/SCENES.yaml').unlink(); r = tool()
    ok(r.returncode != 0 and 'no visuals/SCENES.yaml' in r.stdout, 'a film without SCENES.yaml: ' + r.stdout)
finally:
    T.cleanup()
if fails: print('review sheets test fails:'); [print('  ' + f) for f in fails]; sys.exit(1)
print('review sheets test: all good')
