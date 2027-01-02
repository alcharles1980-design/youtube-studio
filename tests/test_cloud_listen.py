"""The cloud listen-back of a finished directed narration (29 Dec 2026: the v6 listen-back took 90 minutes on the 2-core workstation). Every report names the sha256 of the
sound it judged, a check that did not run reads NOT RUN and never passes, and only scrap_check's own FAIL is a red.
pipeline/qa/listen_all.py, pipeline/qa/quote_join_check.py, pipeline/cloudjobs/run_check.py, pipeline/cloud_checks.py. Nothing is launched and no model is loaded.
Run: python3 tests/test_cloud_listen.py"""
import atexit, hashlib, json, pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('tests', 'pipeline', 'pipeline/qa', 'pipeline/voice', 'pipeline/imagery'): sys.path.insert(0, str(ROOT / d))
import test_cloud_checks as base
import cloud_checks, listen_all, listen_check, media_sync, quote_join_check as qj

SOUNDS = ('hook_mix.wav', 'body.wav', 'narration.wav')
sha = lambda b: hashlib.sha256(b).hexdigest()


def tmp():
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_clisten_')); atexit.register(shutil.rmtree, d, True); return d


def film(root, sounds=SOUNDS, direction=True):
    """content/x of a directed narration v6, with an older v5 cut still recorded"""
    v = root / 'content/x'; (v / 'voice').mkdir(parents=True)
    files = {f'voice/{n}': {'sha256': '0' * 64} for n in sounds}
    for n in sounds:
        (v / 'voice' / n).write_bytes(n.encode())
        files[f'voice/v5/final/{n}'] = {'sha256': '5' * 64}; files[f'voice/v6/final/{n}'] = {'sha256': sha(n.encode())}
    (v / 'media.json').write_text(json.dumps(dict(repo_id='d', folder='x/', files=files)))
    for n in ('body_sentences.json', 'hook_sentences.json', 'sentences.json'): (v / 'voice' / n).write_text('[]')
    if direction: (v / 'voice/v6_direction.json').write_text('{}')
    return v


def test_every_sound_check_is_in_the_plan_and_names_the_newest_cut():
    plan = listen_all.plan(film(tmp()), '/o', '2026-12-29')
    assert [c['name'] for c in plan] == listen_all.NAMES and len(plan) == 7 and not any(c['why_not'] for c in plan), plan
    by = {c['name']: c for c in plan}
    assert by['listen_body']['sha'] == sha(b'body.wav') and by['listen_body']['report'] == '/o/2026-12-29_listen_body.md', by['listen_body']
    assert by['listen_close']['cmd'][-1] == '--close' and by['quotes_joins']['cmd'][4].endswith('v6_direction.json') and by['scrap_check']['report'].endswith('_v6_scrap_check.md'), by


def test_a_missing_input_is_listed_as_not_run_not_dropped():
    plan = listen_all.plan(film(tmp(), sounds=('body.wav',), direction=False), '/o', '2026-12-29')
    why = {c['name']: c['why_not'] for c in plan}
    assert len(why) == 7 and not why['listen_body'] and 'narration.wav' in why['scrap_check'] and 'hook_mix.wav' in why['listen_hook'], why


def test_only_a_report_that_names_the_sound_counts():
    d = tmp(); c = dict(name='listen_body', sound='body.wav', sha='a' * 64, report=str(d / 'r.md'))
    assert listen_all.judge(c, 0, 'a' * 64)[0] == 'NOT RUN'                       # no report
    (d / 'r.md').write_text('a report that names no sound\n'); assert listen_all.judge(c, 0, 'a' * 64)[0] == 'NOT RUN'
    (d / 'r.md').write_text('# x\nsound body.wav sha256 ' + 'a' * 64 + '\n'); assert listen_all.judge(c, 0, 'a' * 64)[0] == 'DONE'
    for rc, heard in ((None, 'a' * 64), (1, 'a' * 64), (-9, 'a' * 64), (0, 'b' * 64)): assert listen_all.judge(c, rc, heard)[0] == 'NOT RUN', (rc, heard)
    s = dict(c, name='scrap_check')
    assert listen_all.judge(s, 1, 'a' * 64)[0] == 'NOT RUN', 'a crash of scrap_check is no finding'
    (d / 'r.md').write_text('SCRAP CHECK: FAIL: 2 scraps\nStamp: sound body.wav sha256 ' + 'a' * 64 + '\n'); assert listen_all.judge(s, 1, 'a' * 64)[0] == 'FOUND'
    m = dict(c, name='monotony')
    assert listen_all.judge(m, 1, 'a' * 64)[0] == 'DONE' and listen_all.judge(m, 2, 'a' * 64)[0] == 'NOT RUN'


def test_the_listen_reports_stamp_the_sound():
    d = tmp(); (d / 's.json').write_text('[]'); (d / 'a.wav').write_bytes(b'sound')
    s = listen_check.stamp(str(d / 's.json'), 'small.en', 'full', str(d / 'a.wav'))
    assert sha(b'sound') in s and listen_check.read_stamp('# t\n' + s + '\n')['mode'] == 'full', s
    src = (ROOT / 'pipeline/qa/listen_check.py').read_text()
    assert "'close', wav)" in src and "'full', wav)" in src


def test_quotes_and_every_join_are_heard():
    rows = [dict(p=0, s=0, passage=0, t0=0.0, dur=2.0, say='he said'), dict(p=0, s=1, passage=1, t0=2.5, dur=2.0, say='come hell or high water'),
            dict(p=1, s=0, passage=2, t0=0.0, dur=2.0, say='the body starts')]      # the body's times start again at 0
    d = dict(paragraphs=[dict(sentences=[dict(tone='plain'), dict(tone='the quote, dry')]), dict(sentences=[dict(tone='plain')])])
    quotes, joins = qj.targets(rows, d)
    assert [q[4] for q in quotes] == ['come hell or high water'] and [j[1] for j in joins] == ['0 -> 1', '1 -> 2'] and joins[1][0] == 4.5, (quotes, joins)
    out = qj.report(rows, d, lambda a, b: 'something else', str.split)
    assert out[0] == '## quotes: 1 of 1 under 1.00' and '## joins: 2 of 2 under 1.00' in out and any('heard:  something else' in l for l in out), out


def test_the_job_runs_every_check_and_a_check_that_did_not_run_never_passes():
    m = base.runner(); d = tmp(); repo = d / 'repo'; film(repo, sounds=('hook_mix.wav', 'body.wav', 'narration.wav'))
    work = d / 'w'; work.mkdir(); run = m.Run(work, __import__('time').time() + 600, {}); run.tag = 't'
    marked = []; run.mark = lambda: marked.append(1)
    def sh(cmd, **kv):
        text = ' '.join(cmd)
        if 'media_sync' in text or cmd[1] == '-c': return 0, ''
        out = pathlib.Path(cmd[cmd.index('--out') + 1] if '--out' in cmd else [a for a in cmd if a.endswith('.md')][0])
        wav = next(a for a in cmd if a.endswith('.wav'))
        if 'quote_join' in text: return 1, 'Traceback'                                      # a crash
        if 'scrap' in text: out.write_text('SCRAP CHECK: FAIL: 1 scraps\n' + sha(pathlib.Path(wav).read_bytes())); return 1, 'found'
        out.write_text('# r\n' + sha(pathlib.Path(wav).read_bytes())); return 0, 'ok'
    run.sh = sh; run.must = lambda cmd, **kv: ''
    saved = list(sys.path)
    try: m.run_listen(run, repo, dict(video='x', date='2026-12-29'), 'tok', work)
    finally: sys.path[:] = saved
    steps = {s['name']: s for s in run.steps}
    assert sorted(steps) == sorted(listen_all.NAMES) and marked == [1], steps
    assert steps['quotes_joins']['none'].startswith('NOT RUN') and not steps['quotes_joins']['ok'], 'a crash is no red and no pass'
    assert not steps['scrap_check']['ok'] and not steps['scrap_check'].get('none') and steps['listen_body']['ok'], steps
    status = {r['name']: r for r in json.loads((work / 'pack/listen/status.json').read_text())}
    assert status['quotes_joins']['state'] == 'NOT RUN' and status['quotes_joins']['report'] is None and status['scrap_check']['state'] == 'FOUND', status


def committed(root):
    base.git(root, 'init', '-q', '-b', 'main'); base.git(root, 'add', '-A'); base.git(root, 'commit', '-qm', 'x'); return base.git(root, 'rev-parse', 'HEAD')


def sent(folder, video, rows, commit):
    (folder / 'pack/listen').mkdir(parents=True, exist_ok=True)
    (folder / 'pack/listen/status.json').write_text(json.dumps([dict(dict(seconds=1, why='w', sound='body.wav', sha=sha(b'body.wav'), key='k'), **r) for r in rows]))
    return dict(check='listen-x', commit=commit, tag='t', seconds=60)


def test_only_reports_of_the_recorded_sound_are_placed_and_nothing_is_written_over():
    d = tmp(); v = film(d / 'r'); folder = d / 'job'; rep = folder / 'pack/listen'; rep.mkdir(parents=True)
    (rep / '2026-12-29_listen_body.md').write_text('new ' + sha(b'body.wav')); (v / 'audits').mkdir(); (v / 'audits/2026-12-29_listen_body.md').write_text('older')
    (rep / '2026-12-29_listen_close.md').write_text('other sound')
    head = committed(d / 'r'); res = sent(folder, v, [dict(name='listen_body', state='DONE', report='2026-12-29_listen_body.md'), dict(name='listen_close', state='DONE', report='2026-12-29_listen_close.md'),
                           dict(name='listen_hook', state='NOT RUN', report=None)], head)
    cloud_checks.place_listen(res, folder, root=d / 'r'); cloud_checks.place_listen(res, folder, root=d / 'r')
    assert (v / 'audits/2026-12-29_listen_body.md').read_text() == 'older' and not (v / 'audits/2026-12-29_listen_close.md').exists()
    new = [f.name for f in v.glob('audits/*_listen_body.md')]
    assert len(new) == 2 and sorted(new)[-1].endswith('b_listen_body.md'), new
    summary = sorted(v.glob('audits/*_listen_cloud.md'))[-1].read_text()
    for n in listen_all.NAMES: assert n in summary, (n, summary)
    assert 'listen_close: NOT RUN' in summary and 'listen_hook: NOT RUN' in summary and 'scrap_check: NOT RUN: the job did not report it' in summary, summary


def test_reports_of_an_older_commit_are_not_placed():
    d = tmp(); v = film(d / 'r'); head = committed(d / 'r'); folder = d / 'job'; rep = folder / 'pack/listen'; rep.mkdir(parents=True)
    (rep / '2026-12-29_listen_body.md').write_text('older pass ' + sha(b'body.wav'))
    (v / 'voice/body_sentences.json').write_text('[1]')      # the timings were changed after that commit
    cloud_checks.place_listen(sent(folder, v, [dict(name='listen_body', state='DONE', report='2026-12-29_listen_body.md')], head), folder, root=d / 'r')
    assert not list(v.glob('audits/*_listen_body.md')) and 'listen_body: NOT RUN' in next(v.glob('audits/*_listen_cloud.md')).read_text()


def test_listing_the_film_or_changing_a_gate_does_not_refuse_the_reports():
    d = tmp(); v = film(d / 'r'); head = committed(d / 'r'); m = json.loads((v / 'media.json').read_text())
    m['files']['renders/full.mp4'] = {'sha256': 'f' * 64}; (v / 'media.json').write_text(json.dumps(m)); (v / 'status.md').write_text('x')
    assert cloud_checks.changed_since(d / 'r', head, v) is None
    m['files']['voice/v6/final/body.wav'] = {'sha256': 'f' * 64}; (v / 'media.json').write_text(json.dumps(m))
    assert 'media.json' in cloud_checks.changed_since(d / 'r', head, v)


def test_only_the_newest_jobs_reports_are_placed():
    import types
    got = []; old = cloud_checks.place_listen; cloud_checks.place_listen = lambda res, folder: got.append(res['tag'])
    try: cloud_checks.listen_report('s', 'c', {'c': types.SimpleNamespace(jobs=[types.SimpleNamespace(res=dict(tag=t)) for t in ('older', 'newer')])})
    finally: cloud_checks.place_listen = old
    assert got == ['newer'], got


def test_a_narration_that_must_be_fetched_is_the_recorded_cut_not_the_plain_old_file():
    """29 Dec 2026: with no sound on the disk, the MONOTONY stage fetched the hub's plain voice/body.wav (969 s, an older cut) for a v6 film of 992 s"""
    import types, voice_check
    d = tmp(); v = film(d / 'r'); (v / 'voice/body.wav').unlink(); asked = []
    def get(repo, path, **kw):
        asked.append(path); f = d / 'dl.wav'; f.write_bytes(b'body.wav' if '/v6/' in path else b'old'); return str(f)
    fake = types.ModuleType('huggingface_hub'); fake.hf_hub_download = get; old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try: voice_check.pick_narration(v, d / 'work', 'body')
    finally:
        if old: sys.modules['huggingface_hub'] = old
        else: sys.modules.pop('huggingface_hub', None)
    assert asked == ['x/voice/v6/final/body.wav'], asked


def test_a_sound_whose_fetch_was_refused_is_not_listened_to():
    """listen_review1:L1: media_sync refused (another cut's timing files), the wav was already in voice/, and all 7 checks ran on it and passed"""
    m = base.runner(); d = tmp(); repo = d / 'repo'; film(repo); work = d / 'w'; work.mkdir(); run = m.Run(work, __import__('time').time() + 600, {}); run.tag = 't'; run.mark = None; ran = []
    def must(cmd, **kv):
        if 'media_sync.py' in ' '.join(cmd): raise RuntimeError('refused')
        return ''
    def sh(cmd, **kv): ran.append(cmd); return 0, ''
    run.sh = sh; run.must = must; saved = list(sys.path)
    try: m.run_listen(run, repo, dict(video='x'), 'tok', work)
    finally: sys.path[:] = saved
    assert not ran and all(s.get('none') and not s['ok'] for s in run.steps) and len(run.steps) == 7, (ran, run.steps)


def test_a_refused_narration_leaves_no_new_sound_behind():
    """listen_review1:L1, the same kind in media_sync: every refusal comes before the first file is written"""
    import types
    d = tmp(); v = film(d / 'r'); (v / 'voice/body.wav').unlink(); (v / 'voice/sentences.json').write_text('new timings')
    m = json.loads((v / 'media.json').read_text()); m['files']['voice/v6/final/sentences.json'] = {'sha256': sha(b'old timings')}; (v / 'media.json').write_text(json.dumps(m))
    def get(repo, path, **kw): f = d / 'dl'; f.write_bytes(b'body.wav'); return str(f)
    fake = types.ModuleType('huggingface_hub'); fake.hf_hub_download = get; old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try:
        try: media_sync.narration(v, ('body.wav',)); raise AssertionError('not refused')
        except SystemExit as e: assert 'sentences.json' in str(e), e
        assert not (v / 'voice/body.wav').exists()
        fake.hf_hub_download = lambda repo, path, **kw: (d / 'bad').write_bytes(b'bad') and str(d / 'bad')
        (v / 'visuals').mkdir(exist_ok=True); (v / 'visuals/media_manifest.json').write_text(json.dumps(dict(repo='d', files=[dict(path='visuals/p.jpg', hf_path='p', sha256=sha(b'good'))])))
        try: media_sync.fetch(v); raise AssertionError('not refused')
        except SystemExit: pass
        assert not (v / 'visuals/p.jpg').exists(), 'a wrong picture was left in place'
    finally:
        if old: sys.modules['huggingface_hub'] = old
        else: sys.modules.pop('huggingface_hub', None)


def test_the_summary_says_each_checks_own_result():
    """listen_review1:L2"""
    d = tmp(); c = dict(name='monotony', sound='body.wav', sha='a' * 64, report=str(d / 'r.md'))
    (d / 'r.md').write_text('Stamp: wav=' + 'a' * 64 + '\nResult: FLAT\n'); assert 'FLAT' in listen_all.judge(c, 1, 'a' * 64)[1]
    (d / 'r.md').write_text('# Quotes and joins (medium.en)\nStamp: sound x sha256 ' + 'a' * 64 + '\n## quotes: 0 of 11 under 1.00\n1:00.0 1.00\n## joins: 5 of 86 under 1.00\n')
    why = listen_all.judge(dict(c, name='quotes_joins'), 0, 'a' * 64)[1]
    assert '5 of 86 under 1.00' in why and '0 of 11' in why, why


def test_a_run_whose_reports_were_not_placed_is_no_pass():
    """listen_review1:L3, and the same for a pictures pack"""
    import types
    d = tmp(); v = film(d / 'r'); head = committed(d / 'r'); folder = d / 'job'; rep = folder / 'pack/listen'; rep.mkdir(parents=True)
    for n in listen_all.NAMES: (rep / f'2026-12-29_{n}.md').write_text('x ' + sha(b'body.wav'))
    rows = [dict(name=n, state='DONE', report=f'2026-12-29_{n}.md') for n in listen_all.NAMES]
    assert cloud_checks.place_listen(sent(folder, v, rows, head), folder, root=d / 'r') == []
    assert cloud_checks.place_listen(sent(folder, v, rows[:3], head), folder, root=d / 'r'), 'a check the job did not report'
    (v / 'voice/body_sentences.json').write_text('[1]')
    assert len(cloud_checks.place_listen(sent(folder, v, rows, head), folder, root=d / 'r')) == 7
    seen = {'c': types.SimpleNamespace(jobs=[])}
    assert cloud_checks.listen_report('s', 'c', seen) is False and cloud_checks.pictures_report('s', 'c', seen) is False
    unfinished = types.SimpleNamespace(tag='t', res=dict(tag='t', check='pictures-x', commit=head, pack=['pack/timings.txt']))
    assert cloud_checks.pictures_report('s', 'c', {'c': types.SimpleNamespace(jobs=[unfinished])}) is False, 'a pack that was not placed'
    src = (ROOT / 'pipeline/cloud_checks.py').read_text()
    assert 'if not placed and code == 0: code = 2' in src


def test_an_earlier_jobs_files_are_not_left_under_a_later_jobs_tag():
    """listen_review1:L4"""
    import types
    d = tmp(); folder = d / 'WORK/cloud_checks/checks/s/c/pack'; folder.mkdir(parents=True); (folder / 'old').write_text('x')
    old = cloud_checks.ROOT, cloud_checks.download, cloud_checks.keep_reds
    cloud_checks.ROOT = d; cloud_checks.keep_reds = lambda *a: None
    try:
        j = types.SimpleNamespace(tag='t2', rec=None, hubjob=None, job_id=None, res=dict(pack=[]), printed=['log'], reds=[], notes=[], hub='ended')
        cloud_checks.book(None, dict(check='c'), 's', j)
    finally: cloud_checks.ROOT, cloud_checks.download, cloud_checks.keep_reds = old
    assert not folder.exists(), j.notes


def test_a_sound_check_gets_what_is_left_of_the_job_never_less_than_1500_s():
    """2 Jan 2027: Anthropic's quotes_joins was cut at a fixed 1500 s with most of the job's hour unused, so its listen job ended with no verdict"""
    import time
    for left, low, high in ((3420, 3300, 3420), (600, 1500, 1500)):      # 600: sh() itself still stops it at the job's deadline
        m = base.runner(); d = tmp(); repo = d / 'repo'; film(repo, sounds=('hook_mix.wav', 'body.wav', 'narration.wav'))
        work = d / 'w'; work.mkdir(); run = m.Run(work, time.time() + left, {}); run.tag = 't'; run.mark = None; limits = []
        def sh(cmd, **kv):
            if 'limit' in kv: limits.append(kv['limit'])
            return None, ''
        run.sh = sh; run.must = lambda cmd, **kv: ''; saved = list(sys.path)
        try: m.run_listen(run, repo, dict(video='x', date='2026-12-29'), 'tok', work)
        finally: sys.path[:] = saved
        assert len(limits) == 7 and all(low <= x <= high for x in limits), (left, limits)
        assert all(s['none'].startswith('NOT RUN') for s in run.steps), 'a check that is really cut still says NOT RUN'


def test_the_command_expects_every_check():
    src = (ROOT / 'pipeline/cloud_checks.py').read_text()
    assert "list(listen_all.NAMES)" in src and "'listen'" in src


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
