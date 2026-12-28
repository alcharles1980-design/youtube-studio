#!/usr/bin/env python3
"""MEDIA-LISTED: every picture file a video's pages and drawing code load is in visuals/media_manifest.json (so it is on Hugging Face and any tree can restore it).

  python3 pipeline/qa/media_listed.py content/<folder>     exit 1 on any FAIL; a video with no visuals/media_manifest.json is not on this storage scheme (PASS, said so)

Why (21 Dec 2026, SpaceX v4): backgrounds/incorporation_desk.jpg was only in an old worktree's git history; a fresh tree crashed on it and the manifest had never listed it,
because media_sync pushed only the pictures named in image_notes.yaml.
Used = names in spec.py (backgrounds and overlays; trial_ch6.py and r18_body.py run inside it), names in hook_page.py, every scene scenes.py can draw a chart or panel on
(SCENE_MAP, scene_plan.json, NEUTRAL), files opened while spec.py runs, and the depth map of each moving background. A file committed in git needs no manifest row."""
import hashlib, json, pathlib, re, subprocess, sys

EXT = ('.jpg', '.jpeg', '.png', '.webp', '.mp4', '.ttf', '.otf', '.woff2')
_TRACE = r'''
import sys, json, runpy, pathlib
vis = pathlib.Path(sys.argv[1]).resolve(); opened = set(); sys.path.insert(0, str(vis))
def hook(ev, args):
    if ev == 'open' and isinstance(args[0], str) and args[0].startswith(str(vis)): opened.add(args[0])
sys.addaudithook(hook)
out = {'names': [], 'bgm': [], 'files': []}
if (vis / 'spec.py').exists():
    SPEC = runpy.run_path(str(vis / 'spec.py'))['SPEC']
    names = {e['bg'] for e in SPEC if e.get('bg') not in (None, 'paper')} | set(__import__('re').findall(r'bg/(\w+)\.jpg', json.dumps(SPEC, default=str)))
    for o in (o for e in SPEC for st in e['steps'] for o in st):
        if o.get('img'): names.add(o['img'])
        names.update(o.get('imgs', [])); names.update(x['img'] for x in (o.get('a'), o.get('b')) if isinstance(x, dict) and x.get('img'))
        if o.get('k') == 'bgm': out['bgm'].append(o['img'])
    out['names'] += sorted(names)
if (vis / 'scenes.py').exists():
    import scenes
    drawn = set(getattr(scenes, 'SCENE_MAP', {}).values()) | set(getattr(scenes, 'NEUTRAL', []))
    for key in ('img', 'main', 'pool'):
        for v in getattr(scenes, 'PLAN', {}).get(key, {}).values(): drawn.update([v] if isinstance(v, str) else v)
    out['names'] += sorted(x for x in drawn if isinstance(x, str))
out['files'] = sorted(opened)
print('@@' + json.dumps(out))
'''


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def manifest(video):
    f = pathlib.Path(video) / 'visuals/media_manifest.json'
    return {r['path']: r for r in json.loads(f.read_text())['files']} if f.exists() else None


def used(video):
    """-> sorted relative paths (visuals/...) of the media the video's pages and drawing code load."""
    video = pathlib.Path(video).resolve(); vis = video / 'visuals'; have = manifest(video) or {}
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
    if scene_plan.has(video):      # the film is built from the scene file: these are the pictures it loads; spec.py's are another film's
        return sorted({str(pic.get('file')) for _, _, pic, _ in scene_plan.pictures(video)})
    r = subprocess.run([sys.executable, '-B', '-c', _TRACE, str(vis)], cwd=vis, capture_output=True, text=True, timeout=240)
    line = next((l for l in r.stdout.splitlines() if l.startswith('@@')), None)
    if not line: raise RuntimeError('the trace of spec.py / scenes.py failed: ' + (r.stderr.strip().splitlines() or ['no output'])[-1][:200])
    d = json.loads(line[2:]); names = set(d['names'])
    hp = vis / 'hook_page.py'
    if hp.exists():
        t = hp.read_text()
        names |= set(re.findall(r"""\b(?:bg|WASH)\(\s*['"](\w+)['"]""", t)) | set(re.findall(r'bg/(\w+)\.jpg', t))
        known = {pathlib.Path(p).stem for p in have} | {f.stem for k in ('backgrounds', 'archive') for f in (vis / k).glob('*.jpg')}
        names |= known & set(re.findall(r"""['"](\w+)['"]""", t))

    def rel_of(name):
        for k in ('archive', 'backgrounds'):
            rel = f'visuals/{k}/{name}.jpg'
            if (video / rel).exists() or rel in have: return rel
        return f'visuals/backgrounds/{name}.jpg'
    out = {rel_of(n) for n in names}
    out |= {f'visuals/depth/{n}.png' for n in d['bgm'] if (vis / 'depth' / f'{n}.png').exists() or f'visuals/depth/{n}.png' in have}
    out |= {str(pathlib.Path(f).relative_to(video)) for f in d['files'] if f.lower().endswith(EXT)}
    return sorted(out)


def run(video):
    """-> (fails, info)."""
    video = pathlib.Path(video).resolve(); have = manifest(video)
    if have is None: return [], 'MEDIA-LISTED: no visuals/media_manifest.json (this video does not use the Hugging Face store)'
    rels = used(video)
    g = subprocess.run(['git', 'ls-files', '-z', '--', 'visuals'], cwd=video, capture_output=True, text=True)
    tracked = set(g.stdout.split('\0')) if g.returncode == 0 else set()
    fails = []
    for rel in rels:
        if rel in tracked: continue
        f = video / rel; row = have.get(rel)
        if row is None: fails.append(f'{rel} is loaded by the video but is not in visuals/media_manifest.json' + ('' if f.exists() else ' and is not on this disk'))
        elif not f.exists(): fails.append(f'{rel} is in the manifest but not on this disk (python3 pipeline/imagery/media_sync.py fetch content/<folder>)')
        elif sha(f) != row['sha256']: fails.append(f'{rel} differs from the manifest sha256 (media_sync.py push content/<folder>)')
    return fails, f'MEDIA-LISTED: {len(rels)} media file(s) loaded, {len(fails)} not listed or missing'


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    fails, info = run(sys.argv[1])
    for m in fails[:40]: print('FAIL MEDIA-LISTED: ' + m)
    print(info); sys.exit(1 if fails else 0)
