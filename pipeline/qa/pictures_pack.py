"""Build the whole pictures-review pack in one command, and print the exact launch line (19 Dec 2026).
Before this, the pack was assembled by hand for each round (SpaceX rounds 1 and 2), and round 2's pack was built on
word-count estimates although the body voice was recorded (a 924 s body against the real 834.7 s), so every hold read
~10% long. This tool picks the timings itself and says which it used.

usage:
  python3 pipeline/qa/pictures_pack.py content/<folder> OUT_DIR [--work WORK_DIR] [--keep-copy] [--plan]
    OUT_DIR   e.g. WORK/pictures_review_r3: map.md, seams/seams.md, hook.jpg, hook_every_0.5s_NN.jpg, break_N.jpg,
              early_NN.jpg, late_NN.jpg (the names pipeline/qa/visual_review_prompt.md and scripts/review.py expect)
    --work    the render work folder for the stills (default OUT_DIR + '_work')
    --plan    print what it would do (copy, timings choice, steps) and stop: no copy, no render
Steps (each an existing tool):
  1. a check copy content/zz-<folder>-pics (git-ignored; text files, voice/*.json, visuals/*.py, backgrounds linked;
     never status.md, approvals or media)
  2. timings: the recorded voice's when the body is voiced (stills_prep.recorded); otherwise stills_prep.py timings
     (estimates), keeping the recorded hook timings when the hook is voiced
  3. render_video.py COPY WORK --stills     4. stills_prep.py sheets COPY WORK OUT (map.md says which timings)
  5. the hook every 0.5 s (shoot.py) on sheets of 12     6. seam_stills.py WORK OUT/seams; break_N.jpg copies
  7. the check copy is removed (--keep-copy keeps it), and the launch line is printed"""
import json, pathlib, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/voice'))
from stills_prep import recorded
from hookcount import hook_count

COPY_FILES = ('script.md', 'claims.yaml', 'metadata.json')

def plan(video):
    """-> dict: the check copy's path, the timings choice and why, the hook count."""
    video = pathlib.Path(video).resolve(); voice = video / 'voice'
    rows = json.load(open(voice / 'lines.json'))
    H = hook_count(video, rows=rows)
    why = recorded(voice, H)
    hook_real = (voice / 'hook_durs.json').exists() and any((voice / n).exists() for n in ('hook.wav', 'hook_mix.wav'))
    copy = video.parent / f'zz-{video.name}-pics'
    return dict(video=video, copy=copy, hook=H, timings='recorded' if why else 'estimates', why=why, hook_real=hook_real)

def attach_list(out):
    """The files a pictures review attaches, in a fixed order; every one must exist."""
    out = pathlib.Path(out)
    names = ['map.md', 'seams/seams.md', 'hook.jpg'] + sorted(p.name for p in out.glob('hook_every_0.5s_*.jpg'))
    names += sorted((p.name for p in out.glob('break_*.jpg')), key=lambda n: int(n[6:-4]))
    names += sorted(p.name for p in out.glob('early_*.jpg')) + sorted(p.name for p in out.glob('late_*.jpg'))
    return [out / n for n in names]

def make_copy(p):
    video, copy = p['video'], p['copy']
    if copy.exists(): shutil.rmtree(copy)
    (copy / 'voice').mkdir(parents=True); (copy / 'visuals').mkdir()
    for f in COPY_FILES:
        if (video / f).exists(): shutil.copy(video / f, copy / f)
    for f in (video / 'voice').glob('*.json'): shutil.copy(f, copy / 'voice' / f.name)
    for f in (video / 'visuals').glob('*.py'): shutil.copy(f, copy / 'visuals' / f.name)
    (copy / 'visuals/backgrounds').symlink_to(video / 'visuals/backgrounds')
    for f in ('status.md', 'media.json'): assert not (copy / f).exists(), f'{f} in a check copy'

def run(args, log=None):
    print('>', ' '.join(map(str, args))[:200], flush=True)
    if log:
        with open(log, 'w') as fh: r = subprocess.run(list(map(str, args)), stdout=fh, stderr=subprocess.STDOUT)
    else: r = subprocess.run(list(map(str, args)))
    if r.returncode: sys.exit(f'PICTURES PACK: step failed (exit {r.returncode}): {" ".join(map(str, args))[:200]}' + (f'; log {log}' if log else ''))

def hook_sheets(work, out):
    from PIL import Image, ImageDraw, ImageFont
    fs = sorted((work / 'hook05').glob('still_*.jpg'), key=lambda f: float(f.stem[6:]))
    font = ImageFont.load_default(size=30)
    for n in range(0, len(fs), 12):
        img = Image.new('RGB', (480 * 4, 270 * 3), 'white')
        for k, f in enumerate(fs[n:n + 12]):
            img.paste(Image.open(f).resize((480, 270)), ((k % 4) * 480, (k // 4) * 270))
            ImageDraw.Draw(img).text(((k % 4) * 480 + 8, (k // 4) * 270 + 6), f'hook {f.stem[6:]} s', fill='red', font=font, stroke_width=3, stroke_fill='white')
        img.save(out / f'hook_every_0.5s_{n // 12:02d}.jpg', quality=88)
    return len(fs)

def main(a):
    flags = {x for x in a if x.startswith('--') and x != '--work'}
    work = None
    if '--work' in a: i = a.index('--work'); work = a[i + 1]; a = a[:i] + a[i + 2:]
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 2: sys.exit(__doc__)
    p = plan(pos[0]); out = pathlib.Path(pos[1]).resolve(); work = pathlib.Path(work).resolve() if work else out.parent / (out.name + '_work')
    print(f"pictures pack for {p['video'].name}: hook paragraphs {p['hook']}; timings: "
          + (f"the RECORDED voice ({', '.join(p['why'])})" if p['timings'] == 'recorded'
             else 'word-count ESTIMATES (no body voice yet)' + ('; the hook keeps its recorded timings' if p['hook_real'] else '')))
    print(f"check copy {p['copy']}; work {work}; out {out}")
    if '--plan' in flags: return p
    make_copy(p)
    if p['timings'] == 'estimates':
        real_hook = (p['video'] / 'voice/hook_durs.json').read_text() if p['hook_real'] else None
        run([sys.executable, ROOT / 'pipeline/qa/stills_prep.py', 'timings', p['copy']])
        if real_hook: (p['copy'] / 'voice/hook_durs.json').write_text(real_hook)
    for d in (work, out):
        if d.exists(): shutil.rmtree(d)
    out.mkdir(parents=True)
    run([sys.executable, ROOT / 'pipeline/render/engine/render_video.py', p['copy'], work, '--stills'], log=out / 'render_stills.log')
    run([sys.executable, ROOT / 'pipeline/qa/stills_prep.py', 'sheets', p['copy'], work, out])
    hd = sum(json.load(open(p['copy'] / 'voice/hook_durs.json'))['durs'])
    ts = [str(round(x * 0.5, 2)) for x in range(1, int(hd / 0.5) + 1)]
    run([sys.executable, ROOT / 'pipeline/render/engine/shoot.py', work / 'hook.html', work / 'hook05', '--stills', *ts], log=work / 'hook05.log')
    print(hook_sheets(work, out), 'hook stills every 0.5 s')
    run([sys.executable, ROOT / 'pipeline/qa/seam_stills.py', work, out / 'seams', f"--video={p['copy']}"], log=out / 'seams.log')
    for f in sorted((out / 'seams').glob('seam_*.jpg')): shutil.copy(f, out / f"break_{f.stem[5:]}.jpg")
    if '--keep-copy' not in flags: shutil.rmtree(p['copy'])
    att = attach_list(out); missing = [str(x) for x in att if not x.exists()]
    if missing: sys.exit(f'PICTURES PACK: missing {missing}')
    rel = p['video'].relative_to(ROOT) if p['video'].is_relative_to(ROOT) else p['video']
    print('\nlaunch (add --draft <draft>):\n  python3 scripts/review.py launch pictures ' + str(rel) + ' ' + ' '.join(f'--attach {x}' for x in att))
    return p

if __name__ == '__main__': main(sys.argv[1:])
