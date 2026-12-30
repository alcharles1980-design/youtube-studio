"""pipeline/qa/early_look.py (30 Dec 2026): the stand-in voice covers every word on the video clock, one still a picture is taken 0.55 s before it leaves,
the heavy lock comes first, the video folder is not written and nothing is left behind. The page build and the browser are faked (no film, no chromium).
Run: python3 tests/test_early_look.py"""
import json, pathlib, sys, tempfile, wave
import yaml
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import early_look as el
fails = []
def expect(c, m):
    if not c: fails.append(m)
def seconds(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()

calls, real_run = [], el.run
el.heavylock.acquire = lambda name: calls.append('lock')
def fake_run(args):
    tool = pathlib.Path(str(args[0])).name; calls.append(tool)
    if tool == 'prep_lines.py': return real_run(args)
    if tool == 'build.py':
        copy, work = pathlib.Path(args[1]), pathlib.Path(args[2]); work.mkdir(parents=True, exist_ok=True)
        words = json.loads((copy / 'voice/narration_words.json').read_text())['words']
        said = sum(len(r['text'].split()) for r in json.loads((copy / 'voice/lines.json').read_text()))
        hook = seconds(copy / 'voice/hook_mix.wav')
        expect(len(words) == said, f'{len(words)} stand-in words for {said} said')
        expect(all(a[2] <= b[1] + 0.001 for a, b in zip(words, words[1:])), 'the words run backwards: the body is not after the hook')
        expect(all(w[1] >= hook - 0.001 for w in words if w[3] >= 1) and words[-1][2] <= hook + seconds(copy / 'voice/body.wav'), 'body words off the video clock')
        (work / 'page.html').write_text('page')
        (work / 'meta.json').write_text(json.dumps({'beats': [{'id': 's1.0', 't0': 0.0, 'dur': 4.0}, {'id': 's1.1', 't0': 4.0, 'dur': 0.3}]}))
    if tool == 'shoot.py':
        folder = pathlib.Path(args[2]); folder.mkdir(parents=True); times = args[4:]
        expect(times == [3.45, 4.0], f'stills at {times}, not 0.55 s before each picture leaves (never before it starts)')
        for t in times: Image.new('RGB', (1920, 1080), 'gray').save(folder / f'still_{t}.jpg')
el.run = fake_run

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); v = d / 'content/demo'; (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'voice').mkdir()
    (v / 'script.md').write_text('# Demo\n\n## Hook\n\n[a picture] First words of the hook.\n\n## One\n\n[a picture] Then the body says this much.\n')
    (v / 'visuals/spec.py').write_text("HOOK_PARAGRAPHS = 1\nSPEC = []\nBUILDER = 'visuals/build_scenes.py'\n")
    (v / 'visuals/build_scenes.py').write_text("# reads SCENES.yaml\n")
    pics = [dict(file=f'visuals/backgrounds/{n}.jpg', words='w', seconds=2, text={'words': f'Card {n}'}) for n in ('aa', 'bb')]
    (v / 'visuals/SCENES.yaml').write_text(yaml.safe_dump({'scenes': [dict(scene='s1', headline='Head', pictures=pics)]}))
    before = {str(f): f.read_bytes() for f in v.rglob('*') if f.is_file()}
    out = d / 'WORK/look'
    made = el.look(v, out)
    expect(calls[0] == 'lock', f'the heavy lock is not first: {calls}')
    expect([p.name for p in made] == ['sheet_01.jpg'] and Image.open(made[0]).size == (1440, 1080), f'sheets: {made}')
    index = (out / 'index.md').read_text()
    expect('1 | aa |' in index and '2 | bb |' in index and 'card: Card bb' in index, f'index: {index}')
    expect({str(f): f.read_bytes() for f in v.rglob('*') if f.is_file()} == before, 'the video folder changed')
    expect(not (d / 'content/zz-demo-early').exists() and not (d / 'WORK/look_work').exists(), 'the check copy or the work folder was left behind')
    try: el.look(v, v / 'inside'); fails.append('OUT_DIR inside the video folder was accepted')
    except SystemExit as e: expect('outside' in str(e), str(e))

print('\n'.join(fails) or 'test_early_look: all passed'); sys.exit(1 if fails else 0)
