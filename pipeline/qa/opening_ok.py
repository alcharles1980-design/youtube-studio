#!/usr/bin/env python3
"""The opening Albert approved (1 Jan 2027). The opening has its own gate (its checks, its fresh review, his word), so when he said yes to an opening FILM and that
opening has not changed since, the whole-film picture checks print their findings about the hook pictures alone as a NOTE, not a FAIL: the push-in of MOTION, UNIQUE,
and the v5 rules of SHOTS. Nothing else changes, and no limit changes. Page: docs/PICTURE_CHECKS.md.

His yes: a row of memory/APPROVALS.md on the box "Albert approved the opening", answered yes, written by `approve.py record` (a topic-message yes does not count: no
film existed), still in force, and on the video's status.md. The film: approve.py adds a second row (yes/no column "opening") holding the film's sha256 and a hash of
the opening it shows. Anything missing, changed or unreadable means no exception.

The hash covers: the hook scenes of visuals/SCENES.yaml, the bytes of their picture files, the hook's voice timings, visuals/hook_page.py and the video's own hook
layout files. It does NOT cover builder code (hook_build.py, build_scenes.py) or visuals/scene.yaml: body work changes those."""
import datetime, hashlib, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
for _d in ('scripts', 'pipeline/voice', 'pipeline/qa'):
    if str(ROOT / _d) not in sys.path: sys.path.append(str(ROOT / _d))
MARK = 'opening approved by Albert'
BOX = 'approved the opening'
VERSION_BOX = 'Opening film version (not a yes to any box)'      # must not share a start with the approval box's label (approve.same_box)
VOICE = ('voice/hook_words.json', 'voice/hook_durs.json')      # must exist
LAYOUT = ('visuals/hook_page.py', 'visuals/v5/hook_graphics.yaml', 'visuals/v5/hook_page2.html')      # counted when present
PICTURE = re.compile(r'visuals/[^\s\'",\]\}\)]+\.(?:jpe?g|png|webp|gif|svg|mp4|mov|webm)', re.I)


def sha(data): return hashlib.sha256(data).hexdigest()


def real(video):
    """A check copy (zz-<folder>-pics / -prefilm) is judged as the video beside it that it copies (as scene_plan.advisory does)."""
    v = pathlib.Path(video).resolve(); m = re.fullmatch(r'zz-(.+)-(?:pics|prefilm)', v.name)
    return v.parent / m[1] if m and (v.parent / m[1]).is_dir() else v


def hook_scenes(video, text):
    import yaml
    from hookcount import hook_count
    n = hook_count(video)
    scenes = [s for s in yaml.safe_load(text)['scenes'] if s['paragraph'] < n]
    if not n or not scenes: raise ValueError('no hook scene')
    return n, scenes


def pictures_of(video, scenes):
    text = json.dumps(scenes, default=str) + ''.join((video / n).read_text() for n in LAYOUT if (video / n).is_file())
    return sorted(set(PICTURE.findall(text)))


def version(video):
    """-> 16 hex naming the opening as the files are now. Raises when a part cannot be read."""
    v = pathlib.Path(video); _, scenes = hook_scenes(v, (v / 'visuals/SCENES.yaml').read_text())
    parts = [json.dumps(scenes, sort_keys=True, default=str)]
    parts += [f'{n} {sha((v / n).read_bytes())}' for n in (*pictures_of(v, scenes), *VOICE)]
    parts += [f'{n} {sha((v / n).read_bytes()) if (v / n).is_file() else "absent"}' for n in LAYOUT]
    return sha('\n'.join(parts).encode())[:16]


def his_yes(name):
    """-> (place in the ledger, row) of his standing yes to this video's opening FILM, else None."""
    import approve
    rows = approve.ledger_rows()
    mine = [r for r in approve.in_force(rows) if r['video'] == name and r['yn'] == 'yes' and BOX in r['box'] and not r['source'].startswith(approve.TOPIC_SOURCE)]
    if not mine or approve.row_problem(mine[-1]): return None      # a row typed into the ledger alone is not on the page
    return max(i for i, r in enumerate(rows) if r == mine[-1]), mine[-1]


class Gate:
    def __init__(self, video, date, film):
        from hookcount import hook_count
        self.paras = hook_count(video)
        _, scenes = hook_scenes(video, (video / 'visuals/SCENES.yaml').read_text())
        self.scenes = {str(s['scene']) for s in scenes}
        self.end = float(sum(json.loads((video / 'voice/hook_durs.json').read_text())['durs']))
        self.said = f'{MARK} {date}, film {film[:12]}'

    def hook(self, ids): return bool(ids) and all(str(i).rsplit('.', 1)[0] in self.scenes for i in ids)

    def note(self, finding): return f'NOTE {self.said}: {finding}'


def gate(video):
    """-> Gate when his yes to this opening film stands and the opening is still that one, else None."""
    try:
        import approve
        video = pathlib.Path(video).resolve(); name = real(video).name
        yes = his_yes(name)
        if yes is None: return None
        at, y = yes
        rows = [r for r in approve.ledger_rows()[at + 1:] if r['video'] == name and r['yn'] == 'opening' and r['date'] == y['date'] and approve.norm(r['words']) == approve.norm(y['words'])]
        m = re.match(r'film ([0-9a-f]{64}), hook ([0-9a-f]{16})\b', rows[-1]['source']) if rows else None
        if not m or m[2] != version(video): return None
        return Gate(video, y['date'], m[1])
    except Exception: return None      # fail closed: unreadable means no exception


def at_git(video, rel, want):
    """-> the bytes of video/rel whose sha256 is `want`: the file now, or a version of it that git holds, else None."""
    f = video / rel
    if f.is_file() and sha(f.read_bytes()) == want: return f.read_bytes()
    import versions
    env = versions.git_env(); run = lambda *a: subprocess.run(['git', *a], cwd=video, capture_output=True, env=env, timeout=60)
    top = run('rev-parse', '--show-toplevel').stdout.decode().strip()
    if not top: return None
    path = str(f.relative_to(pathlib.Path(top).resolve()))
    for c in run('log', '--all', '--format=%H', '--', str(f)).stdout.decode().split():
        b = run('show', f'{c}:{path}')
        if b.returncode == 0 and sha(b.stdout) == want: return b.stdout
    return None


def film_of(video, y):
    """-> (film sha256, None) when the opening as the files are now is the one in the film he answered about, else (None, why). The film is the one the video's newest
    PASS record of `pre_albert.py --opening` made before his answer names; that record holds the sha256 of what the film was made from."""
    import approve
    day = approve.day_of(y['date']); clock_ = re.search(r'\b(\d{1,2}):(\d\d) ET\b', y['source'])
    before = f'{day.isoformat()} {int(clock_[1]):02d}:{clock_[2]}' if clock_ else f'{day.isoformat()} 99'
    found = []
    for f in (video / 'audits').glob('*_pre_albert_opening.md'):
        t = f.read_text(); head = re.match(r'# pre_albert opening: PASS \((\d{4}-\d\d-\d\d \d\d:\d\d) ET\)', t)
        if head and head[1] <= before: found.append((head[1], t))
    if not found: return None, 'no PASS record of pre_albert --opening from before his answer in audits/, so no film can be tied to it'
    t = max(found)[1]
    film = re.search(r'^- sha256: ([0-9a-f]{64})$', t, re.M)
    had = dict(re.findall(r'^- input (\S+): ([0-9a-f]{64})$', t, re.M))
    if not film or 'visuals/SCENES.yaml' not in had: return None, 'that record does not name the film and its scene file'
    for n in VOICE + LAYOUT:
        now = sha((video / n).read_bytes()) if (video / n).is_file() else None
        if now != had.get(n): return None, f'{n} is not what the film was made from'
    old = at_git(video, 'visuals/SCENES.yaml', had['visuals/SCENES.yaml'])
    if old is None: return None, 'the scene file the film was made from is not in git'
    _, scenes = hook_scenes(video, (video / 'visuals/SCENES.yaml').read_text())
    if hook_scenes(video, old)[1] != scenes: return None, 'the hook scenes of visuals/SCENES.yaml changed since the film'
    manifest = at_git(video, 'visuals/media_manifest.json', had.get('visuals/media_manifest.json', ''))
    listed = {r['path']: r['sha256'] for r in json.loads(manifest)['files']} if manifest else {}
    for n in pictures_of(video, scenes):
        if not (video / n).is_file() or listed.get(n) != sha((video / n).read_bytes()): return None, f'{n} is not shown to be the picture the film was made with (visuals/media_manifest.json of that time)'
    return film[1], None


def record_version(video):
    """Write the film row beside his standing yes. -> (True, what was written) or (False, why there is no exception). approve.py calls it."""
    import approve
    try:
        video = pathlib.Path(video).resolve()
        yes = his_yes(video.name)
        if yes is None: return False, 'no standing yes of his on the opening from `approve.py record` (a topic-message yes does not count)'
        y = yes[1]
        if gate(video): return True, 'the film of his yes is already on record for the opening as it is now'
        film, why = film_of(video, y)
        if film is None: return False, why
        ver = version(video)
        approve.ledger_add(y['date'], video.name, VERSION_BOX, y['words'], f'film {film}, hook {ver} (written by approve.py)', 'opening', again=True)
        return True, f'film {film[:12]} and opening {ver} recorded beside his yes of {y["date"]}'
    except Exception as e: return False, f'could not be worked out ({type(e).__name__}: {str(e)[:120]})'


def notes(warns): return [w for w in warns if MARK in w]
