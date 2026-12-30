#!/usr/bin/env python3
"""The checks of what happens at a join judge a scene film, or say they do not (30 Dec 2026). A scene page marks no paragraph as a chapter, so
seam_stills and final_check had no chapter breaks and could never find a hold into one; the spec.py checks passed on a film they never read.
Synthetic pages and small made films; no browser."""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
QA = ROOT / 'pipeline/qa'
sys.path.insert(0, str(QA)); sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
sys.dont_write_bytecode = True
import final_check, scene_seams, seam_stills
fails = []


def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok: fails.append(name); print('     ' + str(detail)[-900:])


def beat(i, t0, dur, para, tr='dis', kick=None):
    add = [dict(k='bgm', img=f'i{i}', t0=t0, tr=tr)] + ([dict(k='head', t='H', kick=kick, t0=t0, t1=t0 + dur)] if kick else [])
    return dict(t0=t0, dur=dur, para=para, id=f'p{para:02d}.1.{i}', add=add)


def page(path, beats, paras, total=80.0):
    path.write_text(f'const BEATS={json.dumps(beats)}, PARAS={json.dumps(paras)}, FACE={{}};\nwindow.TOTAL={total};\n')


def paras(times, marks=()):
    return [dict(t0=t, t1=(times + [80.0])[i + 1], chapter=[1, 'Old chapter'] if i in marks else None) for i, t in enumerate(times)]


td = pathlib.Path(tempfile.mkdtemp())
os.environ['YS_HEAVY_LOCK'] = str(td / 'heavy.lock')      # final_check on a made 80 s film never takes the machine's real lock
# 5 frames a second, 80 s of 64x36: new picture every second to 10 s, still 10-20, new to 30, still 30-37 (inside), new to the end
rng = np.random.default_rng(1); still = None; frames = []
for n in range(400):
    t = n / 5
    moving = not (10 <= t < 20 or 30 <= t < 37)
    if still is None or (moving and n % 5 == 0): still = rng.integers(0, 255, (36, 64), np.uint8)
    frames.append(still)
raw = b''.join(f.tobytes() for f in frames)
probe = td / 'probe_5fps.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', '64x36', '-r', '5', '-i', '-', '-pix_fmt', 'yuv420p', probe], input=raw, check=True)
BEATS = [beat(0, 0.0, 20.0, 0, 'cut'), beat(1, 20.0, 25.0, 1, 'fade', 'Chapter 1: Paid &amp; step'), beat(2, 45.0, 35.0, 2)]
page(td / 'page.html', BEATS, paras([0.0, 20.0, 45.0]))
(td / 'meta.json').write_text(json.dumps(dict(T0=7.0)))


def seams(folder):
    r = subprocess.run([sys.executable, str(QA / 'seam_stills.py'), str(folder), str(folder / 'out'), '--no-stills', '--reuse-probe'], capture_output=True, text=True, timeout=300)
    md = folder / 'out/seams.md'
    return r, md.read_text() if md.exists() else r.stderr


r, md = seams(td)
check('a scene page: its chapter break is found', '1 chapter breaks' in md, md)
check('a hold into it is HIGH, named by its picture, on the film clock', '1 HIGH' in md and '| HIGH | 0:1' in md and 'p00.1.0' in md, md)
check('  and it is advice: exit 0, and said so', r.returncode == 0 and 'blocks nothing' in md, (r.returncode, md))
check('a still stretch away from a chapter is not HIGH', md.count('| HIGH |') == 1 and '| LOW |' in md, md)
check('the chapter name is read as the screen shows it', scene_seams.chapters(BEATS)[0]['name'] == 'Chapter 1: Paid & step', scene_seams.chapters(BEATS))
check('a chapter with a fade and no name counts; the first picture never does',
      [c['id'] for c in scene_seams.chapters([beat(0, 0, 5, 0, 'fade', 'Ch 0'), beat(1, 5, 5, 1, 'fade'), beat(2, 10, 5, 2)])] == ['p01.1.1'])

page(td / 'page.html', [beat(0, 0.0, 20.0, 0, 'cut'), beat(1, 20.0, 60.0, 1)], paras([0.0, 20.0]))
r, md = seams(td)
check('a scene page with no chapter opening says NOT JUDGED, never "0 HIGH"', 'NOT JUDGED' in md and '0 HIGH' not in md, md)

old = td / 'old'; old.mkdir(); shutil.copy(probe, old)
(old / 'voice').mkdir(); (old / 'voice/hook_durs.json').write_text('{"durs": [7.0]}')
plain = [dict(t0=t, dur=20.0, para=i, add=[dict(k='stamp', t0=t)]) for i, t in enumerate([0.0, 20.0])]
page(old / 'page.html', plain, paras([0.0, 20.0], marks=(1,)))
r, md = seams(old)
check('an older-style page is judged as before: HIGH, spec index, exit 1', r.returncode == 1 and '1 HIGH' in md and 'spec index' in md and 'blocks nothing' not in md, (r.returncode, md))

# the chapter times the finished-file check is given
page(td / 'page.html', BEATS, paras([0.0, 20.0, 45.0]))
got = scene_seams.film_chapters(td / 'page.html', 7.001)
check('the finished-file check gets the scene chapters, marked as advice', got == ([7.0, 27.0], True), got)
check('  an older page gets what it got before', scene_seams.film_chapters(old / 'page.html', 7.001) == ([7.0, 27.0], False), scene_seams.film_chapters(old / 'page.html', 7.001))
src = (ROOT / 'pipeline/render/engine/render_tail.py').read_text()
check('render_tail takes its chapters from there and passes the advice flag', 'scene_seams.film_chapters(' in src and "'--advice-after-first'] if scene" in src)
film = td / 'film.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', probe, '-f', 'lavfi', '-i', 'sine=duration=80', '-shortest', '-r', '30', '-c:a', 'aac', film], check=True)
into = lambda **k: [i['level'] for i in final_check.run(str(film), expect_size='', **k)['items'] if i['kind'] == 'HELD PICTURE INTO CHAPTER']
check('final_check: a hold into an advisory chapter is MEDIUM, not HIGH', into(chapters=[1.0, 20.0], advice=[20.0]) == ['MEDIUM'])
check('final_check: a hold into any other chapter stays HIGH', into(chapters=[1.0, 20.0]) == ['HIGH'] and into(chapters=[20.0, 60.0], advice=[60.0]) == ['HIGH'])
(td / 'chapters.json').write_text('[1.0, 20.0]')
run = lambda *a: subprocess.run([sys.executable, str(QA / 'final_check.py'), str(film), str(td / 'fc'), '--expect-size', '', '--chapters', str(td / 'chapters.json'), *a], capture_output=True, text=True, timeout=600)
check('  the same on the command line: exit 1 without the flag, 0 with it', (run().returncode, run('--advice-after-first').returncode) == (1, 0))

# the checks that read spec.py say NOT JUDGED on a scene film, and only there
v = td / 'vid'; (v / 'visuals').mkdir(parents=True)
(v / 'visuals/spec.py').write_text("BUILDER = 'visuals/b.py'\n"); (v / 'visuals/b.py').write_text('# reads SCENES.yaml\n'); (v / 'visuals/SCENES.yaml').write_text('scenes: []\n')
for name in ('chart_complete', 'card_overlap', 'border_check', 'overlay_overlap'):
    r = subprocess.run([sys.executable, str(QA / f'{name}.py'), str(v)], capture_output=True, text=True, timeout=120)
    check(f'{name}: NOT JUDGED (exit 3) on a scene film, never PASS', r.returncode == 3 and 'NOT JUDGED' in r.stdout and 'PASS:' not in r.stdout, r.stdout + r.stderr)
(v / 'visuals/spec.py').write_text('SPEC = []\n')
check('a SCENES.yaml beside a film that is not built from it changes nothing', scene_seams.not_judged(v, 'X') is None)

# mutations of the reading of a scene page
text = (QA / 'scene_seams.py').read_text()
for name, a, b in (('the fade is not read', "o.get('tr') == 'fade'", 'False'), ('the chapter name is not read', "n and (kick or", 'n and ('),
                   ('a scene page is taken for an old one', "o.get('k') == 'bgm' for b in beats", 'False for b in beats')):
    assert a in text, name
    (td / 'm.py').write_text(text.replace(a, b))
    spec = importlib.util.spec_from_file_location('m', td / 'm.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    two = [beat(0, 0, 5, 0, 'cut'), beat(1, 5, 5, 1, 'fade'), beat(2, 10, 5, 2, 'dis', 'Ch 2')]
    check(f'mutation caught: {name}', not (m.is_scene_page(two) and [c['t0'] for c in m.chapters(two)] == [5.0, 10.0]))
shutil.rmtree(td)
print('\n'.join(fails) if fails else 'scene seams ok'); sys.exit(1 if fails else 0)
