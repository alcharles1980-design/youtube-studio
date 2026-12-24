"""spend.py is the one way of adding up money (PILOT_LESSONS 203): estimates yield to actuals, a duplicated union row counts once, tooling never counts to a video,
and no other file sums costs.csv. Run: python3 tests/test_spend_one_source.py"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
import os, tempfile; os.environ.setdefault('YS_HEAVY_LOCK', tempfile.mkdtemp(prefix='ys_heavy_') + '/heavy.lock')      # fake launches never take the machine's real heavy lock
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/imagery'))
import spend as S, jobids

def R(utc, branch, what, est='', act='', who=''): return dict(utc=utc, branch=branch, project='youtube-studio', service='hf', what=what, est_usd=est, actual_usd=act, approved_by=who)

ROWS = [R('2026-12-20T01:00:00Z', 'video/spacex-filings-story', 'jobA ESTIMATE (cloud)', est='1.00'),
        R('2026-12-20T01:10:00Z', 'video/spacex-filings-story', 'jobA ACTUAL (COMPLETED, job 6b286b481ba84414f2881673)', act='0.40'),
        R('2026-12-20T02:00:00Z', 'video/spacex-filings-story', 'jobB ESTIMATE (gpu)', est='2.00'),
        R('2026-12-21T01:00:00Z', 'ops/hf-phase1', 'tooling: smoke', est='0.02', act='0.02')]

def test_estimate_yields_to_actual():
    assert S.spend(video='2026-12-17-spacex-filings-story', rows=ROWS[:3]) == 2.40      # 0.40 (the actual) + 2.00; the estimate of jobA is dropped
    assert S.spend(branch='video/spacex-filings-story', rows=ROWS) == 2.40

def test_duplicate_union_row_counts_once():
    assert S.spend(branch='video/spacex-filings-story', rows=ROWS + [dict(ROWS[2]), dict(ROWS[1])]) == 2.40

def test_two_actual_rows_of_one_job_count_once():
    d = R('2026-12-20T01:11:00Z', 'video/spacex-filings-story', 'jobA ACTUAL (COMPLETED, job 6b286b481ba84414f2881673)', act='0.40')
    assert S.spend(branch='video/spacex-filings-story', rows=ROWS + [d]) == 2.40

def test_tooling_never_counts_to_a_video_but_to_tooling_and_month():
    rows = ROWS + [R('2026-12-21T02:00:00Z', 'ops/hf-phase1', 'tooling: 2026-12-17-spacex-filings-story parity', act='0.05')]
    assert S.spend(video='2026-12-17-spacex-filings-story', rows=rows) == 2.40
    assert S.spend(kind='tooling', rows=rows) == 0.07 and S.spend(month='2026-12', rows=rows) == 2.47

def test_tooling_estimate_yields_to_tooling_actual():
    rows = [R('2026-12-21T03:00:00Z', 'ops/hf-phase1', 'tooling: tagx_0 ESTIMATE (smoke)', est='0.05'), R('2026-12-21T03:10:00Z', 'ops/hf-phase1', 'tooling: tagx_0 ACTUAL (COMPLETED, 3 min)', act='0.01')]
    assert S.spend(kind='tooling', rows=rows) == 0.01

def test_video_name_is_a_whole_word():
    rows = [R('2026-12-20T00:00:00Z', 'video/other', 'x', act='1')]; assert S.spend(video='vid', rows=rows) == 0.0 and S.spend(video='2026-12-17-other', rows=rows) == 1.0

FIXTURE = ROOT / 'tests/fixtures/costs_spacex_2026-12-21.csv'      # sessions/costs.csv of the SpaceX publish branch, 21 Dec 2026, as it was

def test_two_jobs_under_one_tag_both_count():
    rows = [R('2026-12-21T01:00:00Z', 'video/x', 't1 ESTIMATE (batch)', est='0.41'), R('2026-12-21T01:00:01Z', 'video/x', 't1 ESTIMATE (batch 2)', est='0.55'),
            R('2026-12-21T02:00:00Z', 'video/x', 't1 ACTUAL (COMPLETED, job 6b28874e1ba84414f288259e)', act='0.25'),
            R('2026-12-21T02:00:00Z', 'video/x', 't1 ACTUAL (COMPLETED, job 6b28876bb24e6835cb5cc832)', act='0.23')]
    assert S.spend(branch='video/x', rows=rows) == 0.48

def test_spacex_real_rows_give_4_14():
    assert S.spend(video='2026-12-17-spacex-filings-story', costs=FIXTURE) == 4.14

def test_no_minute_tag_is_left_in_pipeline_or_scripts():
    bad = [str(f.relative_to(ROOT)) for base in ('pipeline', 'scripts') for f in (ROOT / base).rglob('*.py') if '%m%d%H%M' in f.read_text()]
    assert not bad, f'minute-stamped job tags collide: use jobids.new_tag ({bad})'
    for name in ('gpu_images.py', 'depth_motion.py'):
        assert 'paidjob.start(' in (ROOT / 'pipeline/imagery' / name).read_text() + (ROOT / 'pipeline/imagery/gpu_images.py').read_text() and 'jobids.new_tag(' in (ROOT / 'pipeline/paidjob.py').read_text()

def test_image_and_depth_rows_name_the_branch_and_video_in_use():
    # 22 Dec 2026: gpu_images.costs_row wrote 'video/spacex-filings-story' on every row, so another video's pictures counted as SpaceX spend
    import os, shutil, tempfile, types, _hfjob as hj, gpu_images as gi, depth_motion as dm, paidjob
    root = pathlib.Path(tempfile.mkdtemp()); v = root / 'content/2026-12-22-other-story'; (v / 'visuals/archive').mkdir(parents=True); (v / 'visuals/backgrounds').mkdir(); (root / 'sessions').mkdir()
    (v / 'visuals/image_notes.yaml').write_text('images: {p1a: {p: 1, note: "a crane"}}\n'); (v / 'visuals/archive/a.jpg').write_bytes(b'x')
    def fetch(tag, dest):
        out = pathlib.Path(dest) / 'out'
        for d, ext in (('img', 'jpg'), ('depth', 'png')): (out / d).mkdir(parents=True, exist_ok=True); (out / d / f'p1a.{ext}').write_bytes(b'x')
        return out
    ids = iter(['6b286b481ba84414f2881673', '6b28876bb24e6835cb5cc832'])
    api = types.SimpleNamespace(list_jobs=lambda **k: [], inspect_job=lambda job_id: types.SimpleNamespace(status=types.SimpleNamespace(stage='COMPLETED'), durations=types.SimpleNamespace(running_secs=120)))
    fake = dict(api=api, upload=lambda *a, **k: None, create=lambda *a, **k: types.SimpleNamespace(id=next(ids)), wait=lambda *a, **k: 'COMPLETED', fetch=fetch)
    old = {k: getattr(hj, k) for k in fake}; roots = (gi.ROOT, paidjob.ROOT); old_fns = (paidjob.state_dir, paidjob.guard, paidjob.off_reason); old_env = os.environ.get('YS_COST_BRANCH')
    left = lambda: set((ROOT / 'WORK').glob('gpu_otherstory*')); before = left()
    try:
        for k, f in fake.items(): setattr(hj, k, f)
        (root / 'runs').mkdir()
        gi.ROOT = paidjob.ROOT = root; paidjob.state_dir = lambda: root / 'runs'; paidjob.guard = lambda *a, **k: 'money (not this test)'; paidjob.off_reason = lambda: None      # money and the switch: tests/test_paid_jobs.py
        os.environ['YS_COST_BRANCH'] = 'fix/some-branch'
        gi.main(['run', str(v), '--jobs', '1']); dm.depth_job(v, ['visuals/archive/a.jpg'])
        d = S.read(root=root)
        assert len(d) == 4 and {r['branch'] for r in d} == {'fix/some-branch'}, [r['branch'] for r in d]
        assert left() == before, f'the test left folders in the real WORK/: {sorted(p.name for p in left() - before)}'
        assert len(S.detail(video=v.name, rows=d)) == 2 and not S.detail(video='2026-12-17-spacex-filings-story', rows=d), [r['what'] for r in d]
    finally:
        for k, f in old.items(): setattr(hj, k, f)
        gi.ROOT, paidjob.ROOT = roots; paidjob.state_dir, paidjob.guard, paidjob.off_reason = old_fns
        if old_env is None: os.environ.pop('YS_COST_BRANCH', None)
        else: os.environ['YS_COST_BRANCH'] = old_env
        shutil.rmtree(root, ignore_errors=True)

def test_branch_of_reads_the_status_page_as_it_is_really_written():
    import os, shutil, tempfile
    sys.path.insert(0, str(ROOT / 'pipeline/render')); import cloud_render as cr
    v = pathlib.Path(tempfile.mkdtemp()); old = os.environ.pop('YS_COST_BRANCH', None); here = cr.git('rev-parse', '--abbrev-ref', 'HEAD')
    try:
        for text, want in (('- [x] Branch and session per change\n- [x] Branch `video/some-story` made and pushed (the push is the claim)\n', 'video/some-story'),
                           ('Branch: `video/old-form`\n', 'video/old-form'),
                           ('- [ ] Branch `video/<slug>` made and pushed\n', here), ('- [ ] Branch `video/not-made` made and pushed\n', here)):
            (v / 'status.md').write_text(text); assert cr.branch_of(v) == want, (text, cr.branch_of(v))
    finally:
        if old is not None: os.environ['YS_COST_BRANCH'] = old
        shutil.rmtree(v, ignore_errors=True)

def test_tags_unique_in_one_second():
    tags = {jobids.new_tag('spacex-filings-story', 'film') for _ in range(1000)}; assert len(tags) == 1000

def test_intent_saved_before_launch_survives(tmp=None):
    import tempfile; p = tempfile.mkdtemp() + '/runs.json'; tag = jobids.new_tag('v', 'film'); jobids.save_intent(p, tag, {'chunks': [1, 2]})
    assert jobids.intents(p)[tag]['chunks'] == [1, 2]; jobids.update_intent(p, tag, job_id='abc'); assert jobids.intents(p)[tag]['job_id'] == 'abc'

def test_no_second_spend_sum_anywhere():
    bad = []
    for base in ('scripts', 'pipeline'):
        for f in (ROOT / base).rglob('*.py'):
            if f.name in ('spend.py',): continue
            t = f.read_text()
            if re.search(r'sum\((?:dollars|money)\(r\)', t) or re.search(r"sum\(float\(r\[?['\"]?(?:actual_usd|est_usd)", t): bad.append(str(f.relative_to(ROOT)))
    assert not bad, f'a second spend sum in: {bad}; call pipeline/qa/spend.py spend() instead'

def test_no_other_file_opens_the_cost_files():
    """the rows are read through spend.read() and written through scripts/records.py: a second reader would miss other work copies' rows"""
    import ast
    names = {'sessions/costs.csv', 'costs.csv'}; bad = []
    for base in ('scripts', 'pipeline'):
        for f in (ROOT / base).rglob('*.py'):
            if f.name in ('spend.py', 'records.py', 'agents.py', 'merge_main.py'): continue      # the last two list it as a record path, they read no row
            for n in ast.walk(ast.parse(f.read_text())):
                if isinstance(n, ast.Constant) and n.value in names: bad.append(f'{f.relative_to(ROOT)}:{n.lineno}')
    assert not bad, f'the cost file is named as a path in: {bad}; read with spend.read(), write with records.write_cost()'

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'spend one-source test: all good'); sys.exit(1 if fails else 0)
