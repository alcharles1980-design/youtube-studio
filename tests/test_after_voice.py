"""One command after the voice is joined (scripts/after_voice.sh, Albert 29 Dec 2026): the free gates first and a FAIL stops it before anything is bought; then the cloud listen
job and the cloud pictures job TOGETHER, adopted on a rerun and never bought twice; one table; exit 0 only when everything passed. Fake hub only, nothing is launched.
Run: python3 tests/test_after_voice.py"""
import atexit, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import test_cloud_checks as base

V = 'content/' + base.NAME
SHA = lambda b: hashlib.sha256(b).hexdigest()
# the fake hub of test_cloud_checks, taught the listen job: its reports name the sound media.json records
LISTEN = r'''
_plain_download, _plain_snapshot, _plain_job = hf_hub_download, snapshot_download, _job
def _job(j):
    got = _plain_job(j); got.status.stage = _word('stage_' + json.loads(j['env']['SPEC'])['mode'], got.status.stage); return got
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
    got = _plain_download(repo, path, repo_type=repo_type, local_dir=local_dir, **k)
    if top == 'runs' and s and s['mode'] == 'pictures' and name.endswith('.json') and _word('pack', 'sent') == 'sent':
        f = pathlib.Path(got); r = json.loads(f.read_text()); r['pack'] = ['pack/timings.txt']; f.write_text(json.dumps(r))
    return got
def snapshot_download(repo, repo_type=None, local_dir=None, allow_patterns=(), **k):
    if any('pack/timings.txt' in p for p in allow_patterns):
        f = pathlib.Path(local_dir) / next(p for p in allow_patterns if 'timings' in p); f.parent.mkdir(parents=True, exist_ok=True); f.write_text('stills 1 s'); return
    if _word('reports', 'sent') != 'sent': return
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
av.CHILD_WAIT = int(__import__('os').environ.get('CHILD_WAIT', av.CHILD_WAIT))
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


def run(R, *a, script='drive_av.py', **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'FAKE_', 'HF_'))}
    e.update(PYTHONPATH=str(R.d / 'fake'), FAKE_HUB=str(R.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(R.d / 'home'), **env)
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


def red_on_record(R, mode):
    """a red written down for the other job of this commit: every cloud_checks call on the commit exits 1"""
    sha = base.git(R.r, 'rev-parse', 'HEAD'); f = R.r / '.git/ys_gate_runs'; f.mkdir(exist_ok=True)
    (f / f'{sha}.reds').write_text(json.dumps({f'{mode}-{base.NAME}': [['x', 1, ['why']]]}))


def test_a_red_of_one_job_does_not_end_the_wait_for_the_other():
    import threading
    R = repo(); R.set('stage_listen', 'RUNNING'); red_on_record(R, 'pictures')
    t = threading.Timer(8, lambda: R.set('stage_listen', 'COMPLETED')); t.start()      # longer than one child call
    try: rc, out = run(R, '--wait', '60', CHILD_WAIT='2')
    finally: t.cancel()
    t_ = table(out)
    assert rc == 1 and t_['PICTURES'].startswith('FAIL') and t_['LISTEN'].startswith('PASS') and modes(R) == ['listen'], (rc, t_, out)
    R = repo(); R.set('stage_listen', 'RUNNING'); red_on_record(R, 'pictures'); rc, out = run(R, '--wait', '0'); t_ = table(out)
    assert t_['LISTEN'].startswith('NOT RUN') and 'still running' in out and modes(R) == ['listen'], ('out of time: still running, never a FAIL', rc, t_, out)


def test_green_beside_a_red_needs_the_reports_really_placed():
    for word, mine, other in (('reports', 'LISTEN', 'pictures'), ('pack', 'PICTURES', 'listen')):
        R = repo(); R.set(word, 'none'); red_on_record(R, other); rc, out = run(R); t = table(out)
        assert t[mine].startswith('NOT RUN') and t[other.upper()].startswith('FAIL') and rc == 1 and 'render_fg' not in out, (word, rc, t, out)
        R = repo(); R.set(word, 'none'); rc, out = run(R); t = table(out)
        assert rc == 2 and t[mine].startswith('NOT RUN') and 'render_fg' not in out, (word, rc, t, out)


def test_every_line_that_reads_the_same_jobs_names_the_commit():
    R = repo(); R.set('stage', 'RUNNING'); R.set('result', 'none'); sha = base.git(R.r, 'rev-parse', 'HEAD')
    rc, out = run(R, '--wait', '0'); nxt = out[out.rfind('NEXT:'):]
    assert rc == 3 and f'after_voice.sh {V} --commit {sha}' in nxt, nxt
    cloud = [l for l in out.splitlines() if l.startswith('[') and 'same command again' in l]
    assert cloud and f'--commit {sha}' in out[out.find('[listen]'):out.rfind('AFTER VOICE')], ('cloud_checks says which commit', cloud, out)
    (R.r / V / 'audits').mkdir(exist_ok=True); (R.r / V / 'audits/note.md').write_text('a record\n'); base.git(R.r, 'add', '-A'); base.git(R.r, 'commit', '-qm', 'records'); base.git(R.r, 'push', '-q', 'origin', 'main')
    R.set('stage', 'COMPLETED'); R.set('result', 'pass'); rc, out = run(R, '--commit', sha)
    assert rc == 0 and len(R.jobs()) == 2, ('the printed command buys nothing', rc, out)
    R = repo(); R.set('result', 'none'); R.set('stage', 'ERROR'); sha = base.git(R.r, 'rev-parse', 'HEAD'); rc, out = run(R); nxt = out[out.rfind('NEXT:'):]
    assert rc == 2 and f'after_voice.sh {V} --commit {sha}' in nxt and f'cloud_checks.py listen {V} --commit {sha} --again' in nxt, nxt


def test_an_exit_code_of_1_alone_is_never_a_pass():
    import after_voice as av
    for state in ('BROKEN', 'UNPROVEN', 'ABSENT', 'PENDING'):
        got = av.result_of('listen', 'x', 1, f'  listen-x: {state}\n  RED pictures-x: s: why\n')
        assert got[0] == 'NOT RUN', (state, got)
    assert av.result_of('listen', 'x', 1, 'no verdict\n')[0] == 'NOT RUN'
    assert av.result_of('listen', 'x', 1, '  listen-x: RED (t RED)\n')[0] == 'FAIL' and av.result_of('listen', 'x', 1, '  RED listen-x: s: why\n')[0] == 'FAIL'


def test_a_red_while_the_other_is_out_names_the_command_that_reads_it_first():
    R = repo(); R.set('stage_listen', 'RUNNING'); red_on_record(R, 'pictures'); sha = base.git(R.r, 'rev-parse', 'HEAD')
    rc, out = run(R, '--wait', '0'); nxt = out[out.rfind('NEXT:'):]
    assert rc == 1 and 0 <= nxt.find(f'after_voice.sh {V} --commit {sha}') < nxt.find('fix what'), nxt


def test_what_counts_as_placed():
    """each guard of placed(): the pack's commit, the sound summary's commit, the report naming its sound, and a pack the gates would not read"""
    import after_voice as av, listen_all, packs
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_placed_')); atexit.register(shutil.rmtree, d, True); v = d / 'content/x'; (v / 'audits').mkdir(parents=True)
    sha, other, snd = 'a' * 40, 'b' * 40, SHA(b'sound')
    (v / 'media.json').write_text(json.dumps(dict(files={'voice/body.wav': {'sha256': snd}})))
    pack = d / 'WORK' / f'pictures_cloud_x_{sha[:8]}'; pack.mkdir(parents=True); (pack / 'timings.txt').write_text('1 s')
    summary = v / 'audits/2026-01-01_listen_cloud.md'
    def reports(commit=sha, body=snd):
        for n in listen_all.NAMES: (v / f'audits/2026-01-01_{n}.md').write_text('sound sha256 ' + body)
        summary.write_text(f'# Sound checks in the cloud: commit {commit[:12]}, run t, 1.0 job minutes\n' + ''.join(f'- {n}: DONE (1 s): voice/body.wav sha256 {snd}: 2026-01-01_{n}.md: \n' for n in listen_all.NAMES))
    def mark(commit): (pack / 'cloud_pack.json').write_text(json.dumps(dict(commit=commit)))
    was, was_stale = av.ROOT, packs.stale; av.ROOT = d
    try:
        packs.stale = lambda *a: None
        reports(); mark(sha); assert av.placed('listen', 'x', sha) is None and av.placed('pictures', 'x', sha) is None, (av.placed('listen', 'x', sha), av.placed('pictures', 'x', sha))
        mark(other); assert av.placed('pictures', 'x', sha), 'the pack of another commit'
        mark(sha); packs.stale = lambda *a: 'files differ now'; assert 'files differ now' in (av.placed('pictures', 'x', sha) or ''), 'a pack the gates will not read'
        reports(commit=other); assert av.placed('listen', 'x', sha), 'the sound summary of another commit'
        reports(body='0' * 64); assert av.placed('listen', 'x', sha), 'a report that does not name its sound'
    finally: av.ROOT, packs.stale = was, was_stale


def test_a_file_git_does_not_track_refuses_the_film():
    R = repo(); (R.r / V / 'visuals/new.png').write_bytes(b'x')
    rc, out = run(R); assert rc == 2 and not R.jobs() and 'visuals/new.png' in out, (rc, out)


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
