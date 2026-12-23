#!/usr/bin/env python3
"""Shared by the three picture checks (MASTER_PLAN phase 3, 22 Dec 2026): ocr_check.py, note_match.py, legibility.py.
OCR and picture-against-note: FAIL for videos dated STRICT_FROM or later, WARN for older ones (the quote_ground pattern: an in-work video is not re-judged).
Legibility: WARN for EVERY video (WARN_ONLY) until its thresholds are calibrated on Albert's phone and the page template meets them (memory/DECISIONS.md, 22 Dec 2026).
Numbers: pipeline/qa/picture_targets.json. Reviewed exceptions: <video>/visuals/picture_checks_ok.yaml
  ocr:        {<picture id>: {words: [WORD, ...], reason: "why it is fine (15+ characters)"}}
  note_match: {<picture id>: {reason: "..."}}
  legibility: {"<key>": {reason: "..."}}    key, as written in legibility.md: the small text; "no headline: <biggest text on that screen>";
                                            the new words of a rushed screen; or the name of a drawn picture whose words could not be read (cv_x_0)
An exception without a reason of 15+ characters is ignored."""
import hashlib, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
STRICT_FROM = '2026-12-23'
WARN_ONLY = ('legibility',)      # uncalibrated thresholds never fail a video: making them a gate is Albert's rule to set
CACHE = ROOT / '.cache'
EXCEPTIONS = 'visuals/picture_checks_ok.yaml'


def name_of(video):
    """the video's folder name; the pictures pack's check copy zz-<folder>-pics counts as <folder>."""
    n = pathlib.Path(video).resolve().name
    return n[3:-5] if n.startswith('zz-') and n.endswith('-pics') else n


def strict(video):
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', name_of(video))
    return bool(m) and m.group(1) >= STRICT_FROM


def bad(video, check=''):
    """the severity of a finding of `check` (a module name) on this video."""
    return 'FAIL' if check not in WARN_ONLY and strict(video) else 'WARN'


def targets(): return json.loads((ROOT / 'pipeline/qa/picture_targets.json').read_text())


def load_yaml(path):
    import yaml
    p = pathlib.Path(path)
    return (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}


def notes(video):
    """-> {picture id: its entry} from visuals/image_notes.yaml."""
    return load_yaml(pathlib.Path(video) / 'visuals/image_notes.yaml').get('images') or {}


def pictures(video):
    """-> {id: path} every AI-generated picture: visuals/backgrounds and visuals/images, without the drawn chart pictures (ch_, cv_) and depth layers.
    visuals/archive (real photographs) is not read."""
    out = {}
    for d in ('visuals/backgrounds', 'visuals/images', 'visuals/pictures'):
        for f in sorted((pathlib.Path(video) / d).glob('*')):
            if f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp') and not f.stem.startswith(('ch_', 'cv_')) and not f.stem.endswith(('_far', '_mid', '_near')):
                out.setdefault(f.stem, f)
    return out


def missing_pictures(video):
    """ids named by the notes with no local file."""
    have = pictures(video)
    return [i for i in notes(video) if i not in have]


def sha(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def exceptions(video, kind):
    d = load_yaml(pathlib.Path(video) / EXCEPTIONS).get(kind) or {}
    return {str(k): v for k, v in d.items() if isinstance(v, dict) and len(str(v.get('reason', '')).strip()) >= 15}


def cli(run, check, argv):
    """`python3 pipeline/qa/<name>.py content/<folder> [--out DIR] [--quiet]`: run() does the slow work, check() judges. exit 1 on a FAIL."""
    out = None
    if '--out' in argv:
        i = argv.index('--out'); out = pathlib.Path(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    pos = [a for a in argv if not a.startswith('--')]
    if len(pos) != 1: raise SystemExit('usage: python3 pipeline/qa/<check>.py content/<folder> [--out DIR] [--quiet]')
    video = pathlib.Path(pos[0]).resolve()
    if run: run(video, out)
    res = check(video)
    for s, m in res:
        if not ('--quiet' in argv and s != 'FAIL'): print(f'{s:4}  {m}')
    f = sum(s == 'FAIL' for s, _ in res); w = sum(s == 'WARN' for s, _ in res)
    print(f'{video.name}: {f} FAIL, {w} WARN')
    return 1 if f else 0
