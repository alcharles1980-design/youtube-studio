"""The cloud pictures run of a scene-style video (29 Dec 2026: the first real run on SpaceX v6 filmed nothing: no embeddings, note_screen judged the old spec.py, and nothing could
have built the page). The job must be able to build the page, say what it did not check, and bring the results to where contract_check reads them.
pipeline/cloudjobs/run_check.py, pipeline/cloud_checks.py, pipeline/qa/pictures_pack.py, pipeline/imagery/media_sync.py. Nothing is launched and no model is loaded.
Run: python3 tests/test_cloud_pictures.py"""
import atexit, hashlib, io, json, pathlib, shutil, sys, tarfile, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('tests', 'pipeline', 'pipeline/qa', 'pipeline/imagery', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / d))
import test_cloud_checks as base
import cloud_checks, contract_check, media_sync, packs, pictures_pack as pack

LINES = ('PACE', 'INFO', 'FRAME', 'VARIETY', 'UNIQUE', 'ARCHIVE', 'MOTION', 'LAYOUT', 'TEXTFIT', 'COUNT', 'NEARCOPY', 'SCENES', 'SHOTS', 'OCR', 'NOTEMATCH', 'LEGIBILITY')
PIN = "REVISION = '6b7c523703ae26e39be4b03774966f8571c7f523'\n"
TOOLS = dict(note_screen=base.CHECK, ocr_check=base.CHECK, note_match=PIN + base.CHECK, legibility='')


def tmp():
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_cpics_')); atexit.register(shutil.rmtree, d, True); return d


def patched(obj, name, value):
    old = getattr(obj, name); setattr(obj, name, value); return lambda: setattr(obj, name, old)


def pack_stub(lines, extra=''):
    return (base.CHECK + extra + "o = pathlib.Path(sys.argv[2]); o.mkdir(parents=True)\n(o / 'map.md').write_text(" + repr('# map\n' + ''.join(l + '\n' for l in lines)) + ")\n")


def ALL(**change): return [change.get(n, f'{n} PASS (ok)') for n in LINES if change.get(n, '') is not None]


def job(files, scene=False, media=None):
    """the runner's pictures mode on a stand-in commit -> (result, every command it ran or would have run)"""
    m = base.runner(); d = tmp(); src = d / 'src'; (src / 'pipeline/qa').mkdir(parents=True); (src / 'pipeline/imagery').mkdir()
    (src / 'pipeline/imagery/media_sync.py').write_text("import os, sys\nassert os.environ['HF_TOKEN']\n")
    for name, body in files.items(): (src / f'pipeline/qa/{name}.py').write_text(body)
    if media is not None: (src / 'content/x').mkdir(parents=True); (src / 'content/x/media.json').write_text(json.dumps({'files': {k: {'sha256': 'a'} for k in media}}))
    base.git(src, 'init', '-q', '-b', 'main'); base.git(src, 'add', '-A'); base.git(src, 'commit', '-qm', 'x')
    real = m.Run.must; ran = []
    def must(self, cmd, **kv):
        ran.append(cmd if isinstance(cmd, str) else ' '.join(cmd))
        return real(self, cmd, **kv) if cmd[0] == 'git' or 'media_sync' in ran[-1] else ''
    m.Run.must = must; m.versions = lambda run: {}; m.put = lambda *a: None; got = {}
    def upload(spec, work, token):
        got['res'] = json.loads((work / 'result.json').read_text())
        if (work / 'pack/cache.tar.gz').exists():
            with tarfile.open(work / 'pack/cache.tar.gz') as t: got['cache'] = t.getnames()
    m.upload = upload
    spec = dict(tag='t', key='k', commit=base.git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='pictures-x', mode='pictures', video='x', image='i', dataset='D',
                timeout=900, work=str(d / 'w'), **({'scene_film': True} if scene else {}))
    import os
    old = dict(os.environ)
    try: os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return got['res'], ran, got.get('cache')


def test_a_scene_film_skips_note_screen_and_fetches_its_narration():
    res, ran, _ = job(dict(TOOLS, pictures_pack=pack_stub(ALL())), scene=True)
    assert [s['name'] for s in res['steps']] == ['pictures_pack', 'ocr_check', 'note_match'] and res['ok'], res
    assert any('note_screen NOT RUN' in x and 'SCENES.yaml' in x for x in res['skipped']), res
    assert any(c.endswith('media_sync.py narration content/x') for c in ran), ran
    res, ran, _ = job(dict(TOOLS, pictures_pack=pack_stub(ALL())))      # any other film: as before
    assert [s['name'] for s in res['steps']] == ['pictures_pack', 'note_screen', 'ocr_check', 'note_match'] and not res['skipped'], res
    assert not any('narration' in c for c in ran), ran


def test_a_scene_film_at_the_opening_stage_still_has_its_pictures_read():
    res, ran, _ = job(dict(TOOLS, pictures_pack='import sys\nsys.exit(1)\n'), scene=True, media=['voice/v3/final/hook_mix.wav'])
    steps = {s['name']: s for s in res['steps']}
    assert not any('narration' in c for c in ran), ran
    assert steps['ocr_check']['ok'] and steps['note_match']['ok'], res
    assert steps['pictures_pack']['none'] and not res['ok'], ('the pack did not run: no pass', res)
    res, ran, _ = job(dict(TOOLS, pictures_pack=pack_stub(ALL())), scene=True, media=['voice/v3/final/hook_mix.wav', 'voice/v3/final/body.wav'])
    assert any(c.endswith('media_sync.py narration content/x') for c in ran) and res['ok'], (ran, res)


def test_the_job_can_film_and_puts_the_pack_where_the_checks_look():
    probe = ("assert os.environ['YS_RENDER_PYTHON'] and pathlib.Path(os.environ['YS_RENDER_PYTHON']).samefile(sys.executable), 'the engine has no render python'\n"
             "assert int(os.environ['YS_OCR_WORKERS']) >= 1\n"
             "assert pathlib.Path(sys.argv[2]).parent.name == 'WORK' and pathlib.Path(sys.argv[2]).name == 'pictures_cloud_x', sys.argv\n"
             "c = pathlib.Path('.cache/note_match'); c.mkdir(parents=True); (c / 'abc123.json').write_text('{}')\n")
    res, _, cache = job(dict(TOOLS, pictures_pack=pack_stub(ALL(), probe)))
    assert res['ok'], res['steps']
    assert 'pack/map.md' in res['pack'] and 'pack/cache.tar.gz' in res['pack'] and cache == ['note_match/abc123.json'], (res['pack'], cache)
    assert res['timings'] and res['timings'][0][0] == 'media fetch', res


def test_a_check_that_did_not_run_fails_the_cloud_verdict():
    res, _, _ = job(dict(TOOLS, pictures_pack=pack_stub(ALL(PACE='PACE NOT RUN (heavy lock)', SCENES=None, LEGIBILITY=None))))
    said = res['steps'][0]['failing']
    assert not res['ok'] and not res['steps'][0]['ok'], res
    for n in ('PACE', 'SCENES', 'LEGIBILITY'): assert any(l.startswith(f'{n} NOT RUN') for l in said), (n, said)
    res, _, _ = job(dict(TOOLS, pictures_pack='import sys\nsys.exit(1)\n'))      # the pack stopped before map.md
    assert [n for n in LINES if not any(l.startswith(f'{n} NOT RUN') for l in res['steps'][0]['failing'])] == [], res['steps'][0]


def test_the_same_scene_check_gets_its_embeddings_before_the_pack():
    scene = "import sys\n# ed25f3a31f01632728cabb09d1542f84ab7b0056\nif '--embed' in sys.argv: open('embedded', 'w').write('x')\n"
    res, ran, _ = job(dict(TOOLS, scene_similarity=scene, pictures_pack=pack_stub(ALL(), "assert pathlib.Path('embedded').exists(), 'the pack ran before the embeddings'\n")))
    assert res['ok'] and any('torch==' in c for c in ran) and any('facebook/dinov2-small ed25f3a3' in c for c in ran), (res['steps'], ran)
    import scene_similarity
    assert base.runner().SCENES_REV == scene_similarity.REVISION
    last = [c for c in ran if 'pip install' in c and 'transformers==' in c]
    assert len(last) == 1 and all(p in last[0] for p in base.runner().CLIP_PIP), ('a later install could move the note-match runtime', ran)
    res, _, _ = job(dict(TOOLS, scene_similarity=scene + "if '--embed' in sys.argv: raise RuntimeError('no model')\n", pictures_pack=pack_stub(ALL())))
    assert res['error'] and 'embedded' in res['error'] and not res['steps'], 'a failed embed is no verdict, not a red'


def test_the_host_expects_no_note_screen_of_a_scene_film():
    r = tmp(); base.git(r, 'init', '-q', '-b', 'main')
    for name, builder in (('2026-12-25-s', True), ('2026-12-25-o', False)):
        v = r / 'content' / name / 'visuals'; (v / 'v5').mkdir(parents=True); (v / 'media_manifest.json').write_text('{}')
        (v / 'SCENES.yaml').write_text('scenes: []\n'); (v / 'v5/build.py').write_text("DOC = 'SCENES.yaml'\n")
        (v / 'spec.py').write_text("SPEC = []\n" + ("BUILDER = 'visuals/v5/build.py'\n" if builder else ''))
    base.git(r, 'add', '-A'); base.git(r, 'commit', '-qm', 'x'); sha = base.git(r, 'rev-parse', 'HEAD')
    undo = patched(cloud_checks, 'ROOT', r)
    try:
        steps = {}
        for name in ('2026-12-25-s', '2026-12-25-o'):
            o = types.SimpleNamespace(mode='pictures', shards=0, targets=[f'content/{name}'], timeout=0, flavor='cpu-upgrade')
            steps[name] = cloud_checks.slots_of(o, sha, 'src')[0]
    finally: undo()
    assert steps['2026-12-25-s']['steps'] == ['pictures_pack', 'ocr_check', 'note_match'] and steps['2026-12-25-s']['spec']['scene_film'], steps
    assert steps['2026-12-25-o']['steps'] == cloud_checks.PICTURE_STEPS and 'scene_film' not in steps['2026-12-25-o']['spec'], steps


def test_ocr_readings_are_kept_between_jobs():
    m = base.runner(); d = tmp(); repo = d / 'repo'; work = d / 'w'; work.mkdir(); (repo / 'pipeline/qa').mkdir(parents=True); (repo / 'pipeline/qa/ocr_check.py').write_text('VERSION = 7\n')
    hub = d / 'hub'; prefix = 'cache/ocr_pictures/v7-tesseract-5.3.4'; (hub / prefix).mkdir(parents=True); (hub / prefix / 'aa.v7.json').write_text('[]')
    fake = types.ModuleType('huggingface_hub'); sent = []
    fake.snapshot_download = lambda repo_id, local_dir=None, **k: shutil.copytree(hub, local_dir, dirs_exist_ok=True)
    old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    undo = [patched(m.shutil, 'which', lambda n: '/usr/bin/' + n), patched(m.subprocess, 'run', lambda *a, **k: types.SimpleNamespace(stdout='tesseract 5.3.4\n', stderr='')), patched(m, 'put', lambda spec, token, files, msg: sent.extend(p for p, _ in files))]
    try:
        run = m.Run(work, 2e9, {}); spec = dict(dataset='d', dir='checks/c/p', tag='t', mode='pictures')
        had = m.ocr_cache_fetch(run, repo, spec, 'tok', work)
        assert had == {'aa.v7.json'}, had
        (repo / '.cache/ocr_pictures/bb.v7.json').write_text('[]')      # read by this job
        m.ocr_cache_keep(repo, work, had); m.upload(spec, work, 'tok')
        assert [p for p in sent if p.startswith('cache/')] == [f'{prefix}/bb.v7.json'], sent
    finally:
        for u in undo: u()
        if old: sys.modules['huggingface_hub'] = old
        else: sys.modules.pop('huggingface_hub', None)


def got_pack(d, name, finished=True, files=(), commit='a' * 40, tag='t1', error=None):
    """what a collected run leaves: the result dict and the folder it came down into"""
    f = d / 'got' / tag; p = f / 'pack'; (p / 'pages').mkdir(parents=True)
    (p / 'map.md').write_text('# map\nPACE PASS (ok)\n'); (p / 'frame_fill.txt').write_text(f'video: {name}\n')
    (p / 'pages/page.html').write_text('const BEATS=[{"id":"1.0","t0":0,"dur":1,"add":[]}]'); (p / 'pages/meta.json').write_text('{}')
    with tarfile.open(p / 'cache.tar.gz', 'w:gz') as t:
        for n in ('note_match/abc123.json', 'ocr_pictures/def.v1.json', 'r19_embeddings/0a.npy', '../evil.json', 'note_match/../../evil.json'):
            i = tarfile.TarInfo(n); i.size = 2; t.addfile(i, io.BytesIO(b'{}'))
    if finished: (p / 'timings.txt').write_text('1 s x\n')
    listed = [x.relative_to(f).as_posix() for x in p.rglob('*') if x.is_file()]
    return dict(check=f'pictures-{name}', commit=commit, tag=tag, error=error, pack=listed + list(files)), f


def film_repo(d, name, day=1):
    """a git checkout with one video, committed on a given day -> (video folder, commit)"""
    v = d / 'content' / name; (v / 'visuals').mkdir(parents=True, exist_ok=True)
    if not (d / '.git').exists(): base.git(d, 'init', '-q', '-b', 'main')
    return v, commit(d, v, 'first', day)


def commit(d, v, text, day):
    import os
    (v / 'visuals/SCENES.yaml').write_text(f'scenes: []  # {text}\n'); base.git(d, 'add', 'content')
    old = dict(os.environ)
    try: os.environ.update(GIT_COMMITTER_DATE=f'2026-12-{day:02d}T12:00:00Z'); base.git(d, 'commit', '-qm', text)
    finally: os.environ.clear(); os.environ.update(old)
    return base.git(d, 'rev-parse', 'HEAD')


def pace_pack(d, name, sha, verdict):
    res, folder = got_pack(d, name, commit=sha, tag=sha[:8] + verdict)
    (folder / 'pack/map.md').write_text(f'# map\nPACE {verdict} ({sha[:8]})\n'); (folder / 'pack/textfit.json').write_text(json.dumps(dict(video=name, steps=[])))
    (folder / 'pack/legibility.json').write_text(json.dumps(dict(video=name)))
    res['pack'] += ['pack/textfit.json', 'pack/legibility.json']
    return res, folder


def test_an_older_commits_pack_never_gets_in_front_of_the_current_one():
    """cloudpics_review1:F1: current commit red, then an older green job collected: the gates read the older one"""
    import scene_plan, text_fit, legibility
    d = tmp(); name = '2026-12-25-t'; v, a = film_repo(d, name, day=1); b = commit(d, v, 'second', 2)
    undo = [patched(cloud_checks, 'ROOT', d), patched(contract_check, 'WORK_DIR', d / 'WORK'), patched(scene_plan, 'WORK', d / 'WORK'), patched(contract_check, 'r17_video', lambda v: True)]
    def pace():
        got = []; contract_check.check_pace_overlap(v, lambda s, m: got.append((s, m))); return [g for g in got if g[1].startswith('PACE')][0]
    try:
        cloud_checks.place_pack(*pace_pack(d, name, b, 'FAIL'))
        assert pace()[0] == 'FAIL' and b[:8] in pace()[1], pace()
        old = pace_pack(d, name, a, 'PASS'); cloud_checks.place_pack(*old)
        assert pace()[0] == 'FAIL' and b[:8] in pace()[1], ('a red became a pass', pace())
        mine = d / f'WORK/pictures_cloud_{name}_{b[:8]}'
        assert contract_check.newest_pack(v) == mine and scene_plan.built_pages(v)[0][0].parent.name == mine.name + '_work'
        for f, _ in (text_fit.newest_measure(v, d / 'WORK'), legibility.newest(v, d / 'WORK')): assert f.parent == mine, f
        shutil.rmtree(mine)      # only the older commit's pack is left
        assert contract_check.newest_pack(v) is None and pace()[0] == 'FAIL' and scene_plan.built_pages(v) == [], pace()
        assert text_fit.newest_measure(v, d / 'WORK') == (None, None) and legibility.newest(v, d / 'WORK') == (None, None)
    finally:
        for u in undo: u()


def test_a_cloud_pack_is_not_read_after_its_inputs_change_and_nothing_older_takes_its_place():
    d = tmp(); name = '2026-12-25-t'; v, a = film_repo(d, name)
    undo = [patched(cloud_checks, 'ROOT', d), patched(contract_check, 'WORK_DIR', d / 'WORK')]
    try:
        local = d / 'WORK/pictures_local'; local.mkdir(parents=True); (local / 'frame_fill.txt').write_text(f'video: {name}\n')
        import os; os.utime(local / 'frame_fill.txt', (10, 10))
        out = cloud_checks.place_pack(*got_pack(d, name, commit=a)); assert contract_check.newest_pack(v) == out
        (v / 'visuals/picture_checks_ok.yaml').write_text('{}'); assert contract_check.newest_pack(v) == out, 'a reviewed exception is read at judging time'
        (v / 'visuals/SCENES.yaml').write_text('scenes: []  # edited\n')
        assert contract_check.newest_pack(v) is None, 'a stale pack, or the older local one, was read'
    finally:
        for u in undo: u()


def test_listing_the_film_and_other_steps_before_the_send_leave_the_pack_read():
    """cloudpics_review2:F5: the pre-send check lists the film in media.json; that made the film's own pack unread. And every other normal step between the pack and the send"""
    d = tmp(); name = '2026-12-25-t'; v = d / 'content' / name; v.mkdir(parents=True)
    def put(rel, text): f = d / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
    media = lambda **files: json.dumps(dict(repo_id='r', folder='f/', files={k: dict(sha256=x) for k, x in files.items()}))
    for r in packs.PACK_ROOTS: put(r, "run('seam_stills.py')\n" if r.endswith('pictures_pack.py') else '')
    put('pipeline/qa/seam_stills.py', 'import build\n'); put('pipeline/render/engine/build.py', ''); put('pipeline/qa/pre_albert.py', ''); put('pipeline/render/cloud_render.py', '')
    put(f'content/{name}/media.json', media(**{'voice/v6/final/body.wav': 'a'}))
    for n in ('status.md', 'captions.srt', 'UPLOAD.md'): put(f'content/{name}/{n}', 'before')
    put('sessions/costs.csv', 'a\n'); put('content/BOARD.md', 'b\n')
    film_repo(d, name); base.git(d, 'add', '-A'); base.git(d, 'commit', '-qm', 'all'); head = base.git(d, 'rev-parse', 'HEAD')
    mark = d / 'WORK/p'; mark.mkdir(parents=True); (mark / 'cloud_pack.json').write_text(json.dumps(dict(commit=head)))
    assert packs.stale(mark, v) is None, packs.stale(mark, v)
    put(f'content/{name}/media.json', media(**{'voice/v6/final/body.wav': 'a', 'renders/full.mp4': 'b'}))
    for n in ('status.md', 'captions.srt', 'UPLOAD.md'): put(f'content/{name}/{n}', 'after')
    put('sessions/costs.csv', 'a\nb\n'); put('content/BOARD.md', 'c\n'); put('pipeline/qa/pre_albert.py', '# changed\n'); put('pipeline/render/cloud_render.py', '# changed\n')
    put('pipeline/qa/a_new_gate.py', ''); put('pipeline/qa/cold_review_prompt.md', 'x'); put('pipeline/voice/known_names.txt', 'x')
    assert packs.stale(mark, v) is None, packs.stale(mark, v)
    put(f'content/{name}/media.json', media(**{'voice/v6/final/body.wav': 'NEW'}))
    assert 'media.json' in packs.stale(mark, v)
    put(f'content/{name}/media.json', media(**{'voice/v6/final/body.wav': 'a'})); put('pipeline/render/engine/build.py', '# changed\n')
    assert 'build.py' in packs.stale(mark, v), 'a program the pack runs'
    real = {pathlib.PurePosixPath(f).name for f in packs.pack_code(ROOT, ROOT / 'content/2026-12-17-spacex-filings-story')}
    assert {'build.py', 'shoot.py', 'seam_stills.py', 'pace_check.py', 'motion_check.py', 'text_fit.py', 'legibility.py', 'scene_similarity.py', 'ocr_check.py', 'prep_lines.py'} <= real, real
    assert not {'pre_albert.py', 'cloud_render.py', 'scrap_check.py', 'directed.py', 'sound_check.py', 'listen_check.py'} & real, real


def test_motion_is_no_pass_without_a_probe_film():
    """cloudpics_review2:F6"""
    import motion_check
    d = tmp(); v = d / '2026-12-25-t'; (v / 'visuals').mkdir(parents=True); (v / 'visuals/spec.py').write_text('SPEC = []\n'); got = []
    undo = [patched(contract_check, 'r18_video', lambda v: True), patched(contract_check, 'newest_pack', lambda v: None), patched(contract_check, 'R18_CHECKS', [('MOTION', 'motion_check')]),
            patched(motion_check, 'run', lambda v, **k: ([], [], 'MOTION: 3 paragraph(s) read'))]
    try: contract_check.check_r18(v, lambda s, m: got.append((s, m)))
    finally:
        for u in undo: u()
    assert [s for s, _ in got] == ['WARN'] and 'NOT measured' in got[0][1], got


def test_only_the_newest_job_of_a_commit_is_placed():
    """cloudpics_review1:F3"""
    placed = []
    jobs = [types.SimpleNamespace(tag=t, res=dict(tag=t)) for t in ('older', 'newer')] + [types.SimpleNamespace(tag='newest-no-result', res=None)]
    undo = patched(cloud_checks, 'place_pack', lambda res, folder: placed.append(res['tag']))
    try: cloud_checks.pictures_report('s', 'c', {'c': types.SimpleNamespace(jobs=jobs)})
    finally: undo()
    assert placed == ['newer'], placed


def test_a_pack_is_not_filmed_with_a_voice_that_does_not_belong_to_the_timings():
    """cloudpics_review1:F2"""
    import voice_check, wave
    d = tmp(); v = d / 'x'; (v / 'voice').mkdir(parents=True)
    def wav(name, s):
        with wave.open(str(v / 'voice' / name), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(100); w.writeframes(b'\0\0' * int(100 * s))
    for part, name in (('hook', 'hook_mix.wav'), ('body', 'body.wav')):
        (v / f'voice/{part}_sentences.json').write_text(json.dumps([dict(t0=0, dur=10, text='x')])); wav(name, 10)
    assert voice_check.length_faults(v) == []
    wav('body.wav', 7); bad = voice_check.length_faults(v)
    assert len(bad) == 1 and 'body' in bad[0], bad
    films = []
    undo = [patched(pack, 'plan', lambda x: dict(video=v, hook=0, timings='x', why=[], hook_real=False, copy=d / 'c')), patched(pack, 'guard_accepted', lambda *a: films.append('went on'))]
    try:
        try: pack.main([str(v), str(d / 'out')]); raise AssertionError('not refused')
        except SystemExit as e: assert 'does not belong' in str(e), e
    finally:
        for u in undo: u()
    assert not films


def test_the_fetched_narration_is_refused_when_the_timing_files_are_of_another_cut():
    """cloudpics_review1:F2: a new voice's timing files with media.json still listing the old voice"""
    d = tmp(); v = d / 'v'; (v / 'voice').mkdir(parents=True); h = lambda b: hashlib.sha256(b).hexdigest()
    (v / 'voice/body.wav').write_bytes(b'w'); (v / 'voice/sentences.json').write_text('new timings')
    files = {'voice/v5/final/body.wav': {'sha256': h(b'w')}, 'voice/v5/final/sentences.json': {'sha256': h(b'old timings')}}
    (v / 'media.json').write_text(json.dumps(dict(repo_id='d', folder='v/', files=files)))
    fake = types.ModuleType('huggingface_hub'); fake.hf_hub_download = None; old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try:
        try: media_sync.narration(v, ('body.wav',)); raise AssertionError('not refused')
        except SystemExit as e: assert 'sentences.json' in str(e), e
    finally:
        if old: sys.modules['huggingface_hub'] = old
        else: sys.modules.pop('huggingface_hub', None)


def test_ocr_reads_only_the_pictures_the_film_shows():
    import pic_common, scene_plan
    d = tmp(); (d / 'visuals/backgrounds').mkdir(parents=True)
    for n in ('used', 'onhook', 'old'): (d / f'visuals/backgrounds/{n}.jpg').write_text(n)
    (d / 'visuals/hook_page.py').write_text("bg('onhook')\n"); (d / 'visuals/image_notes.yaml').write_text('images: {old: {note: x}, gone: {note: y}}\n')
    scenes = [(None, 0, {'file': f'visuals/backgrounds/{n}.jpg'}, None) for n in ('used', 'lost')] + [(None, 0, {'file': 'visuals/archive/photo.jpg'}, None)]
    undo = [patched(scene_plan, 'filmed', lambda v: True), patched(scene_plan, 'pictures', lambda v: scenes)]
    try:
        have, gone = pic_common.film_pictures(d); assert sorted(have) == ['onhook', 'used'] and gone == ['lost'], (have, gone)
        undo.append(patched(scene_plan, 'pictures', lambda v: [])); assert sorted(pic_common.film_pictures(d)[0]) == ['old', 'onhook', 'used'], 'no list: read them all'
    finally:
        for u in reversed(undo): u()
    undo = patched(scene_plan, 'filmed', lambda v: False)
    try: assert sorted(pic_common.film_pictures(d)[0]) == ['old', 'onhook', 'used'] and pic_common.film_pictures(d)[1] == ['gone']
    finally: undo()
    assert 'film_pictures' in (ROOT / 'pipeline/qa/ocr_check.py').read_text()


def test_a_changed_reader_does_not_take_another_readers_readings():
    """cloudpics_review1:F4"""
    import ocr_check
    d = tmp(); (d / 'p.jpg').write_text('x'); before = ocr_check.cache_file(d / 'p.jpg').name
    assert ocr_check.reader() in before
    undo = patched(ocr_check, 'MAX_ROWS', 7)
    try: assert ocr_check.cache_file(d / 'p.jpg').name != before
    finally: undo()
    import re
    assert re.fullmatch(r'[0-9a-f]+(\.v\d+(-[0-9a-f]+)?)?\.json', before), before


def test_a_collected_pack_lands_where_contract_check_reads_it():
    import scene_plan
    d = tmp(); name = '2026-12-25-t'; v, head = film_repo(d, name)
    undo = [patched(cloud_checks, 'ROOT', d), patched(contract_check, 'WORK_DIR', d / 'WORK'), patched(scene_plan, 'WORK', d / 'WORK')]
    try:
        for kw in (dict(finished=False, tag='a'), dict(error='RuntimeError: apt', tag='b'), dict(files=['pack/gone.jpg'], tag='c')):
            res, folder = got_pack(d, name, commit=head, **kw)
            assert cloud_checks.place_pack(res, folder) is None and contract_check.newest_pack(v) is None, kw
        res, folder = got_pack(d, name, commit=head); out = cloud_checks.place_pack(res, folder)
        assert out == d / f'WORK/pictures_cloud_{name}_{head[:8]}' and contract_check.newest_pack(v) == out and (out / 'cloud_pack.json').is_file()
        assert [f.name for f, _, _ in scene_plan.built_pages(v)] == ['page.html'] and not (out / 'pages').exists()
        for n in ('note_match/abc123.json', 'ocr_pictures/def.v1.json', 'r19_embeddings/0a.npy'): assert (d / '.cache' / n).is_file(), n
        assert not list(d.parent.glob('evil.json')) and not list(d.glob('**/evil.json'))
        (out / 'kept').write_text('x')
        assert cloud_checks.place_pack(res, folder) == out and (out / 'kept').is_file() and (out / 'frame_fill.txt').stat().st_mtime == packs.made_at(d, head), 'collect twice changes nothing'
    finally:
        for u in undo: u()


def mapfile(d):
    out = d / 'out'; out.mkdir(); (out / 'map.md').write_text('# map\nrest\n'); return out


def test_the_pack_writes_not_run_never_pass():
    import imagery_plan, scene_similarity, motion_check
    d = tmp(); v = d / '2026-12-25-t'; (v / 'visuals').mkdir(parents=True); out = mapfile(d); work = d / 'work'; work.mkdir()
    missing = 'SCENES: 3 of 3 pictures have no embedding yet (e.g. a, b, c); run --embed'
    def crash(*a, **k): raise KeyError('boom')
    undo = [patched(scene_similarity, 'run', lambda v: ([missing], [], 'SCENES: 0 of 3 pictures embedded')), patched(motion_check, 'run', crash), patched(imagery_plan, 'r19_video', lambda v: False)]
    try:
        pack.r18_into_map(v, work, out); pack.r19_into_map(v, out)
        (v / 'visuals/image_notes.yaml').write_text('images: {a: {note: a rocket}}\n'); pack.picture_checks_into_map(v, work, out)
    finally:
        for u in undo: u()
    t = (out / 'map.md').read_text()
    for n in ('SCENES', 'MOTION', 'TEXTFIT', 'LEGIBILITY', 'OCR', 'NOTEMATCH'):
        line = next((l for l in t.split('\n') if l.split(' ')[0] == n), '')
        assert line.startswith(f'{n} NOT RUN ('), (n, line, t)


def test_the_info_line_of_a_scene_film_is_judged_from_the_scene_file():
    import scene_plan
    d = tmp(); v = d / '2026-12-25-t'; (v / 'visuals').mkdir(parents=True); (v / 'voice').mkdir()
    (v / 'visuals/spec.py').write_text("SPEC = []\nHOOK_PARAGRAPHS = 0\n"); (v / 'voice/sentences.json').write_text('[]'); (v / 'visuals/SCENES.yaml').write_text('scenes: []\n'); out = mapfile(d)
    undo = [patched(scene_plan, 'filmed', lambda v: True), patched(scene_plan, 'pictures', lambda v: [({'scene': 's1'}, 0, {'text': {}}, None)])]
    try: pack.info_into_map(v, out)
    finally:
        for u in undo: u()
    assert 'INFO FAIL' in (out / 'map.md').read_text() and 's1.0' in (out / 'map.md').read_text(), (out / 'map.md').read_text()


def test_the_narration_fetched_is_the_recorded_version_never_an_older_cut():
    d = tmp(); v = d / '2026-12-25-t'; v.mkdir(); hub = d / 'hub'; files = {}
    for key, data in (('voice/v5/final/body.wav', b'v5'), ('voice/v6/final/body.wav', b'v6'), ('voice/v6/final/hook_mix.wav', b'h6'), ('voice/body.wav', b'old')):
        (hub / key).parent.mkdir(parents=True, exist_ok=True); (hub / key).write_bytes(data); files[key] = dict(sha256=hashlib.sha256(data).hexdigest())
    del files['voice/body.wav']
    (v / 'media.json').write_text(json.dumps(dict(repo_id='r', folder='videos/t/', files=files)))
    fake = types.ModuleType('huggingface_hub'); fake.hf_hub_download = lambda repo, path, **k: str(hub / path.removeprefix('videos/t/'))
    old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try:
        assert media_sync.narration(v) == ['voice/v6/final/hook_mix.wav', 'voice/v6/final/body.wav']
        assert (v / 'voice/body.wav').read_bytes() == b'v6'
        (v / 'voice/body.wav').unlink(); (hub / 'voice/v6/final/body.wav').write_bytes(b'changed')
        try: media_sync.narration(v); raise AssertionError('a file that is not the recorded one was taken')
        except SystemExit as e: assert 'not the file media.json records' in str(e), e
    finally:
        if old: sys.modules['huggingface_hub'] = old
        else: sys.modules.pop('huggingface_hub', None)


def test_the_probe_film_is_split_without_a_gap_or_an_overlap():
    import pace_probe, heavylock
    d = tmp(); (d / 'page.html').write_text('<script>window.TOTAL=100.5;</script>')
    films, joined = [], []
    class Film:
        def __init__(self, cmd, **k): a, z = int(cmd[-2]), int(cmd[-1]); films.append((a, z)); pathlib.Path(cmd[3]).write_bytes(b'x')
        def wait(self): return 0
    def join(cmd, **k):
        joined.append([l.split("'")[1].rsplit('_', 1)[1] for l in pathlib.Path(cmd[cmd.index('-i') + 1]).read_text().split('\n') if l]); pathlib.Path(cmd[-1]).write_bytes(b'whole')
    undo = [patched(pace_probe.subprocess, 'Popen', Film), patched(pace_probe.subprocess, 'run', join), patched(heavylock, 'acquire', lambda *a: None)]
    try: pace_probe.film_probe(d / 'page.html', d / 'probe_5fps.mp4', 4)
    finally:
        for u in undo: u()
    frames = [f for a, z in films for f in range(a, z, 6)]
    assert len(films) == 4 and frames == list(range(0, 3015, 6)), (films, len(frames))
    assert joined == [['part0.mp4', 'part1.mp4', 'part2.mp4', 'part3.mp4']] and (d / 'probe_5fps.mp4').read_bytes() == b'whole', joined
    src = (ROOT / 'pipeline/qa/pictures_pack.py').read_text()
    assert src.index('pace_probe.fresh_probe') < src.index("'--reuse-probe'"), 'the probe is filmed once, before the seams'


if __name__ == '__main__':
    bad = 0
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except Exception as e: bad += 1; print(f'FAIL {n}: {type(e).__name__}: {str(e)[:900]}')
    print(f'{bad} failure(s)' if bad else 'cloud pictures test: all good'); sys.exit(1 if bad else 0)
