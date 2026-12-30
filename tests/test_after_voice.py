"""One command after the voice is joined (scripts/after_voice.sh, Albert 29 Dec 2026): the free gates first and a FAIL stops it before anything is bought; then the cloud listen
job and the cloud pictures job TOGETHER, adopted on a rerun and never bought twice; one table; exit 0 only when everything passed. Fake hub only, nothing is launched.
Run: python3 tests/test_after_voice.py"""
import atexit, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import test_cloud_checks as base

V = 'content/' + base.NAME
SHA = lambda b: hashlib.sha256(b).hexdigest()
# the fake hub of test_cloud_checks, taught the listen job: its reports name the sound media.json records
LISTEN = r'''
_plain_download, _plain_snapshot = hf_hub_download, snapshot_download
def _spec(): return [json.loads(j['env']['SPEC']) for j in _load('jobs.json', [])]
def hf_hub_download(repo, path, repo_type=None, local_dir=None, **k):
    top, _, name = path.partition('/'); s = next((s for s in _spec() if s['tag'] == name.split('.')[0]), None)
    if top == 'runs' and s and s['mode'] == 'listen' and _word('result', 'pass') == 'pass':
        if not name.endswith('.json'):
            out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text('the log'); return str(out)
        import listen_all
        steps = [dict(name=n, rc=0, ok=True, seconds=1.0, failing=[]) for n in listen_all.NAMES]
        res = dict(tag=s['tag'], key=s['key'], commit=s['commit'], check=s['check'], ok=True, reds=0, open=0, error=None, steps=steps, missing=[], seconds=60.0, shard='', durations={},
                   pack=['pack/listen/status.json'] + ['pack/listen/2026-01-01_%s.md' % n for n in listen_all.NAMES])
        out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(res)); return str(out)
    return _plain_download(repo, path, repo_type=repo_type, local_dir=local_dir, **k)
def snapshot_download(repo, repo_type=None, local_dir=None, allow_patterns=(), **k):
    if not any('pack/listen/' in p for p in allow_patterns): return _plain_snapshot(repo, repo_type=repo_type, local_dir=local_dir, allow_patterns=allow_patterns, **k)
    import listen_all, hashlib
    d = next(s for s in _spec() if s['mode'] == 'listen')['dir'] + '/pack/listen/'; sha = hashlib.sha256(b'sound').hexdigest(); base = pathlib.Path(local_dir) / d; base.mkdir(parents=True, exist_ok=True)
    (base / 'status.json').write_text(json.dumps([dict(name=n, state='DONE', why='', seconds=1, sound='body.wav', sha=sha, report='2026-01-01_%s.md' % n) for n in listen_all.NAMES]))
    for n in listen_all.NAMES: (base / ('2026-01-01_%s.md' % n)).write_text('sound sha256 ' + sha)
'''
DRIVER = '''import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import after_voice as av
rows = [(n, 'PASS', '', []) for n in av.GATES]
av.free_gates = lambda v: rows
av.POLL = 0.1
sys.exit(av.main(sys.argv[1:]))
'''


def repo(scene=True):
    R = base.Repo(); v = R.r / V; fake = R.d / 'fake/huggingface_hub/__init__.py'; fake.write_text(fake.read_text() + LISTEN)
    if scene:
        (v / 'visuals/SCENES.yaml').write_text('scenes: []\n')
        (v / 'media.json').write_text(json.dumps(dict(repo_id='d', folder='x/', files={'voice/body.wav': {'sha256': SHA(b'sound')}})))
        (v / 'script.md').write_text('[x] words\n')
    (R.r / 'scripts/drive_av.py').write_text(DRIVER)
    base.git(R.r, 'add', '-A'); base.git(R.r, 'commit', '-qm', 'film'); base.git(R.r, 'push', '-q', 'origin', 'main')
    return R


def run(R, *a, script='drive_av.py'):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'FAKE_', 'HF_'))}
    e.update(PYTHONPATH=str(R.d / 'fake'), FAKE_HUB=str(R.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(R.d / 'home'))
    p = subprocess.run([sys.executable, str(R.r / 'scripts' / script), V, *a], capture_output=True, text=True, timeout=90, cwd=R.r, env=e)
    return p.returncode, p.stdout + p.stderr


def modes(R): return sorted(json.loads(j['env']['SPEC'])['mode'] for j in R.jobs())


def table(out): return {l.split()[0]: ' '.join(l.split()[1:3]) for l in out[out.rfind('AFTER VOICE'):].splitlines()[1:] if l[:1].isupper() and not l.startswith('NEXT')}


def test_both_jobs_are_bought_together_and_the_table_names_the_film_command():
    R = repo(); rc, out = run(R)
    t = table(out)
    assert rc == 0 and modes(R) == ['listen', 'pictures'] and t['LISTEN'].startswith('PASS') and t['PICTURES'].startswith('PASS') and t['NUMBERS'].startswith('PASS'), (rc, out)
    assert f'NEXT: bash scripts/render_fg.sh {V} WORK/{base.NAME}' in out, out
    rc, out = run(R); assert rc == 0 and len(R.jobs()) == 2, ('a second run reads the jobs, it buys nothing', rc, out)
    assert sum(' ESTIMATE' in r['what'] for r in R.rows()) == 2 and sum(' ACTUAL' in r['what'] for r in R.rows()) == 2, R.rows()


def test_jobs_still_running_are_adopted_by_the_next_run():
    R = repo(); R.set('stage', 'RUNNING'); R.set('result', 'none')
    rc, out = run(R, '--wait', '0')
    assert rc == 3 and modes(R) == ['listen', 'pictures'] and 'after_voice:' in out and 'run the same command again' in out.lower(), ('both are out before either has ended', rc, out)
    R.set('stage', 'COMPLETED'); R.set('result', 'pass'); rc, out = run(R)
    assert rc == 0 and len(R.jobs()) == 2, (rc, out)


def test_a_job_with_no_verdict_is_not_run_and_is_not_bought_again():
    R = repo(); R.set('result', 'none'); R.set('stage', 'ERROR')
    rc, out = run(R); t = table(out)
    assert rc == 2 and t['LISTEN'].startswith('NOT RUN') and t['PICTURES'].startswith('NOT RUN') and '--again' in out and 'render_fg' not in out, (rc, out)
    rc, out = run(R); assert rc == 2 and len(R.jobs()) == 2, (rc, out)


def test_a_failing_free_gate_stops_before_anything_is_bought():
    R = repo()
    (R.r / 'scripts/drive_av.py').write_text(DRIVER.replace("av.free_gates = lambda v: rows", "rows[3] = ('NUMBERS', 'FAIL', '9999 is drawn on screen', ['9999 is drawn on screen']); av.free_gates = lambda v: rows"))
    rc, out = run(R); t = table(out)
    assert rc == 1 and not R.jobs() and not R.rows() and t['NUMBERS'].startswith('FAIL') and t['LISTEN'].startswith('NOT RUN') and '9999' in out and 'render_fg' not in out, (rc, out)


def test_an_uncommitted_or_unpushed_film_is_refused():
    R = repo(); (R.r / V / 'script.md').write_text('[x] other words\n')
    rc, out = run(R); assert rc == 2 and not R.jobs() and 'script.md' in out and 'commit' in out, (rc, out)
    base.git(R.r, 'commit', '-qam', 'local only'); rc, out = run(R); assert rc == 2 and not R.jobs() and 'push' in out, (rc, out)


def test_a_film_that_is_not_a_scene_film_is_refused():
    R = repo(scene=False); rc, out = run(R, script='after_voice.py')
    assert rc == 2 and 'SCENES.yaml' in out and not R.jobs(), (rc, out)


def test_the_free_gates_judge_a_scene_film():
    """the real gates, on a small film here: a number on screen that nothing holds fails NUMBERS; a picture that the manifest lists but this disk does not hold is not a fault"""
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_av_')); atexit.register(shutil.rmtree, d, True); v = d / '2026-01-01-gates'; (v / 'visuals').mkdir(parents=True)
    (v / 'script.md').write_text('[x] The words say 12 things.\n'); (v / 'visuals/media_manifest.json').write_text(json.dumps(dict(files=[dict(path='visuals/archive/a.jpg')])))
    (v / 'visuals/SCENES.yaml').write_text('scenes:\n- scene: p00.1\n  paragraph: 0\n  headline: There are 9,999 of them\n  t0: 0\n  dur: 3\n  pictures:\n  - file: visuals/archive/a.jpg\n  - file: visuals/archive/b.jpg\n')
    sys.path.insert(0, str(ROOT / 'scripts'))
    import after_voice as av
    rows = {r[0]: r for r in av.free_gates(v)}
    assert list(rows) == list(av.GATES), rows
    assert rows['NUMBERS'][1] == 'FAIL' and '9999' in ' '.join(rows['NUMBERS'][3]).replace(',', ''), rows['NUMBERS']
    said = ' '.join(rows['SCENE-PLAN'][3])
    assert rows['SCENE-PLAN'][1] == 'FAIL' and 'b.jpg' in said and 'picture file is missing (visuals/archive/a.jpg)' not in said, rows['SCENE-PLAN']
    assert rows['SCENE-VOICE'][1] == 'NOT RUN', ('no voice to judge against: never a pass', rows['SCENE-VOICE'])


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    print('\n'.join(fails) if fails else 'after_voice test: all good'); sys.exit(1 if fails else 0)
