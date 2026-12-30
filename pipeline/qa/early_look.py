#!/usr/bin/env python3
"""early_look.py: see every picture of a scene film BEFORE the voice is made: the pages are built with a silent stand-in voice, one small still a picture (30 Dec 2026).

  python3 pipeline/qa/early_look.py content/<folder> OUT_DIR [--keep]
    OUT_DIR  gets sheet_NN.jpg (12 stills a sheet, numbered) and index.md (number, picture, headline, card, the words said); then a reader takes
             pipeline/qa/early_look_prompt.md. --keep also keeps the check copy and OUT_DIR_work (pages, stills; a few hundred MB).

Needs voice-free things only: script.md, visuals/SCENES.yaml, the video's builder (spec.py BUILDER) and the pictures. No network, no spend.
Advice and preparation: it closes no gate. It works in a git-ignored copy (content/zz-<folder>-early) and writes nothing into the video folder.
The stand-in says 2.7 words a second, so motion, sound and the real timings are NOT judged. It takes the heavy lock: run it when no film is running."""
import json, pathlib, shutil, subprocess, sys, wave
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import heavylock, pictures_pack, scene_plan, stills_prep

WPS = 2.7
BEFORE_END = 0.55      # seconds before a picture leaves: everything on it has arrived
PER_SHEET, W, H = 12, 480, 270


def silence(path, seconds):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\0\0' * int(round(seconds * 8000)))


def stand_in(copy):
    """timings and a silent narration for the copy: sentences.json, hook_durs.json, narration_words.json (video clock), hook and body .wav."""
    voice = copy / 'voice'
    stills_prep.timings(copy, wps=WPS, force=True)
    rows = json.loads((voice / 'sentences.json').read_text())
    hook_n = pictures_pack.hook_count(copy, rows=rows)
    hook_end = sum(json.loads((voice / 'hook_durs.json').read_text())['durs'])
    body_end = max((r['t0'] + r['dur'] for r in rows if r['p'] >= hook_n), default=0) + 0.3
    words = []
    for r in rows:
        said = r['text'].split(); base = r['t0'] + (0 if r['p'] < hook_n else hook_end)
        for k, word in enumerate(said):
            words.append([word, round(base + r['dur'] * k / len(said), 3), round(base + r['dur'] * (k + 1) / len(said), 3), r['p']])
    (voice / 'narration_words.json').write_text(json.dumps({'words': words}))
    for name in ('hook.wav', 'hook_mix.wav'): silence(voice / name, hook_end)
    silence(voice / 'body.wav', body_end)
    return hook_end, body_end


def make_copy(video):
    copy = video.parent / f'zz-{video.name}-early'
    pictures_pack.make_copy(dict(video=video, copy=copy))
    lines = copy / 'voice/lines.json'
    if not lines.exists() or pictures_pack.lines_stale(copy, json.loads(lines.read_text())):
        run([ROOT / 'pipeline/voice/prep_lines.py', copy / 'script.md', lines])
    return copy


def run(args):
    r = subprocess.run([sys.executable] + [str(a) for a in args], capture_output=True, text=True)
    if r.returncode: sys.exit(f'EARLY LOOK: {pathlib.Path(str(args[0])).name} failed (exit {r.returncode}):\n' + (r.stdout + r.stderr)[-3000:])


def shots(work, page):
    """[(picture's time on the page, beat)] from the built page's meta file."""
    meta = work / ('hook_meta.json' if page == 'hook.html' else 'meta.json')
    beats = json.loads(meta.read_text()).get('beats') or []
    if not beats or not all('id' in b for b in beats): sys.exit(f'EARLY LOOK: {meta.name} lists no pictures: this reads scene films (visuals/SCENES.yaml with a builder)')
    return [(round(max(b['t0'], b['t0'] + b['dur'] - BEFORE_END), 2), b) for b in beats]


def cards(video):
    """{'<scene>.<n>': (picture id, headline, card words, words said)}, the ids the builder gives its beats."""
    import scene_check
    scenes, why = scene_check.load_scenes(video / 'visuals/SCENES.yaml')
    if scenes is None: sys.exit(f'EARLY LOOK: {why}')
    return {f"{s.get('scene')}.{i}": (pathlib.PurePosixPath(str(p.get('file'))).stem, s.get('headline', ''), (p.get('text') or {}).get('words', ''), p.get('words') or p.get('from_words', ''))
            for s in scenes for i, p in enumerate(s.get('pictures') or [])}


def sheets(stills, out):
    """stills: [(number, label, file)] -> sheet_NN.jpg, PER_SHEET a sheet."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=20); made = []
    for n in range(0, len(stills), PER_SHEET):
        sheet = Image.new('RGB', (W * 3, H * (PER_SHEET // 3)), 'white')
        for k, (number, label, f) in enumerate(stills[n:n + PER_SHEET]):
            x, y = (k % 3) * W, (k // 3) * H
            with Image.open(f) as im: sheet.paste(im.resize((W, H)), (x, y))
            ImageDraw.Draw(sheet).text((x + W - 6, y + 4), f'{number}  {label}', anchor='ra', fill='red', font=font, stroke_width=3, stroke_fill='white')
        made.append(out / f'sheet_{n // PER_SHEET + 1:02d}.jpg'); sheet.save(made[-1], quality=80)
    return made


def look(video, out, keep=False):
    video, out = pathlib.Path(video).resolve(), pathlib.Path(out).resolve()
    if not scene_plan.filmed(video): sys.exit(f'EARLY LOOK: {video.name} is not filmed from visuals/SCENES.yaml (spec.py BUILDER)')
    if out == video or video in out.parents: sys.exit('EARLY LOOK: OUT_DIR must be outside the video folder')
    heavylock.acquire('early_look')
    work = out.parent / (out.name + '_work'); copy = None
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('sheet_*.jpg'): old.unlink()
    (out / 'index.md').unlink(missing_ok=True)
    if work.exists(): shutil.rmtree(work)
    try:
        copy = make_copy(video); stand_in(copy)
        if (copy / 'visuals/hook_page.py').exists(): run([copy / 'visuals/hook_page.py', copy, work])
        run([ROOT / 'pipeline/render/engine/build.py', copy, work])
        card = cards(copy); stills, index, number = [], [], 0
        for page in ('hook.html', 'page.html'):
            if not (work / page).exists(): continue
            timed = shots(work, page); folder = work / f'early_{page[:-5]}'
            run([ROOT / 'pipeline/render/engine/shoot.py', work / page, folder, '--stills'] + [t for t, _ in timed])
            got = {float(f.stem[6:]): f for f in folder.glob('still_*.jpg')}
            for t, beat in timed:
                if t not in got: sys.exit(f'EARLY LOOK: no still at {t} s of {page} ({beat["id"]})')
                number += 1; pid, head, words, said = card.get(beat['id'], (beat['id'], '', '', ''))
                stills.append((number, pid, got[t]))
                index.append(f'{number} | {pid} | {beat["dur"]:.1f} s | headline: {head} | card: {words} | said: {said}')
        if len(stills) != len(card): sys.exit(f'EARLY LOOK: {len(stills)} stills for {len(card)} pictures in SCENES.yaml')
        made = sheets(stills, out)
        (out / 'index.md').write_text(f'# Early look: {video.name}: {len(stills)} pictures, stand-in voice at {WPS} words a second\n' + '\n'.join(index) + '\n')
    finally:
        if not keep:
            if copy and copy.exists(): shutil.rmtree(copy)
            if work.exists(): shutil.rmtree(work)
    print(f'early look: {len(stills)} pictures on {len(made)} sheets in {out}. Next: give pipeline/qa/early_look_prompt.md, the sheets and index.md to a fresh reader.')
    return made


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--keep']
    if len(a) != 2: sys.exit(__doc__)
    look(a[0], a[1], keep='--keep' in sys.argv)
