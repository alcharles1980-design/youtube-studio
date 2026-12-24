"""The cloud pictures run must film, say what it did not check, use one model runtime, and be quick (23 Dec 2026: the first SpaceX run on Hugging Face filmed nothing
and read `missing: []`). pipeline/cloudjobs/run_check.py, pipeline/qa/pictures_pack.py, ocr_check.py, note_match.py. Nothing is launched and no model is loaded.
Run: python3 tests/test_cloud_pictures.py"""
import atexit, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('tests', 'pipeline/qa', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / d))
import test_cloud_checks as base
import note_match, ocr_check, pictures_pack as pack, pic_common

LINES = ('PACE', 'INFO', 'FRAME', 'VARIETY', 'UNIQUE', 'ARCHIVE', 'MOTION', 'LAYOUT', 'TEXTFIT', 'COUNT', 'NEARCOPY', 'SCENES', 'SHOTS', 'OCR', 'NOTEMATCH', 'LEGIBILITY')
TOOLS = dict(note_screen=base.CHECK, ocr_check=base.CHECK, note_match="REVISION = '6b7c523703ae26e39be4b03774966f8571c7f523'\n" + base.CHECK, legibility='')


def tmp():
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_cpics_')); atexit.register(shutil.rmtree, d, True); return d


def pack_stub(lines, extra=''):
    return base.CHECK + extra + "pathlib.Path(sys.argv[2]).mkdir(parents=True)\n(pathlib.Path(sys.argv[2]) / 'map.md').write_text(" + repr('# map\n' + ''.join(l + '\n' for l in lines)) + ")\n"


def ALL(**change): return [change.get(n, f'{n} PASS (ok)') for n in LINES if change.get(n, '') is not None]


def test_the_job_can_film_and_has_all_the_cpus_of_the_job():
    probe = "assert os.environ['YS_RENDER_PYTHON'] and pathlib.Path(os.environ['YS_RENDER_PYTHON']).samefile(sys.executable), 'the engine has no render python'\nassert int(os.environ['YS_OCR_WORKERS']) >= 1\n"
    res, _ = base.pictures_job(dict(TOOLS, pictures_pack=pack_stub(ALL(), probe)))
    assert res['ok'] and res['steps'][0]['ok'], res['steps']


def test_a_check_that_did_not_run_fails_the_cloud_verdict():
    res, _ = base.pictures_job(dict(TOOLS, pictures_pack=pack_stub(ALL(PACE='PACE NOT RUN (heavy lock)', SCENES=None, LEGIBILITY=None))))
    said = res['steps'][0]['failing']
    assert not res['ok'] and not res['steps'][0]['ok'], res
    for n in ('PACE', 'SCENES', 'LEGIBILITY'): assert any(l.startswith(f'{n} NOT RUN') for l in said), (n, said)
    res, _ = base.pictures_job(dict(TOOLS, pictures_pack='import sys\nsys.exit(1)\n'))      # the pack stopped before map.md
    assert [n for n in LINES if not any(l.startswith(f'{n} NOT RUN') for l in res['steps'][0]['failing'])] == [], res['steps'][0]
    res, _ = base.pictures_job(dict(pictures_pack=pack_stub(ALL()), note_screen=base.CHECK))      # a tool the commit does not have
    assert not res['ok'] and any('ocr_check.py NOT RUN' in l for l in res['steps'][0]['failing']), res


def test_map_failures_reads_not_run():
    m = base.runner()
    assert m.map_failures('# map\nPACE NOT RUN (heavy lock or disk floor)\nINFO PASS (ok)\n') == ['PACE NOT RUN (heavy lock or disk floor)']


def mapfile(d):
    out = d / 'out'; out.mkdir(); (out / 'map.md').write_text('# map\nrest\n'); return out


def video(d, name='2026-12-25-t'):
    v = d / name; (v / 'visuals').mkdir(parents=True); (v / 'voice').mkdir(); return v


def patched(obj, name, value):
    old = getattr(obj, name); setattr(obj, name, value); return lambda: setattr(obj, name, old)


def test_the_pack_writes_not_run_never_pass():
    import imagery_plan, scene_similarity, motion_check, frame_fill
    d = tmp(); v = video(d); out = mapfile(d); work = d / 'work'; work.mkdir()
    missing = 'SCENES: 3 of 3 pictures have no embedding yet (e.g. a, b, c); run --embed'
    def crash(*a, **k): raise KeyError('boom')
    undo = [patched(scene_similarity, 'run', lambda v: ([missing], [], 'SCENES: 0 of 3 pictures embedded')), patched(motion_check, 'run', crash), patched(imagery_plan, 'r19_video', lambda v: False)]
    try:
        pack.r18_into_map(v, work, out); pack.r19_into_map(v, out)
        (v / 'visuals/image_notes.yaml').write_text('images: {a: {note: a rocket}}\n'); pack.picture_checks_into_map(v, work, out)
        undo.append(patched(frame_fill, 'run', lambda *a: (0, 0, 0, [])))
        pack.frame_into_map(v, work, out); pack.info_into_map(v, out)      # no stills; no spec.py to read
        pack.pace_into_map(work, out)                                      # no page, no probe film
    finally:
        for u in undo: u()
    t = (out / 'map.md').read_text()
    for n in ('SCENES', 'MOTION', 'TEXTFIT', 'LEGIBILITY', 'OCR', 'NOTEMATCH', 'FRAME', 'INFO', 'PACE'):
        line = next((l for l in t.split('\n') if l.split(' ')[0] == n), '')
        assert line.startswith(f'{n} NOT RUN ('), (n, line, t)


def test_pictures_without_notes_are_not_run_from_the_strict_date_and_not_applicable_before():
    for name, say in (('2026-12-25-t', 'NOT RUN'), ('2026-12-01-t', 'N/A')):
        d = tmp(); out = mapfile(d); pack.picture_checks_into_map(video(d, name), d, out)
        assert f'OCR {say}' in (out / 'map.md').read_text() and 'OCR PASS' not in (out / 'map.md').read_text()


def test_one_onnxruntime_for_local_and_cloud():
    m = base.runner(); want = note_match.pins()
    assert m.CLIP_PIP == [f'{k}=={v}' for k, v in want.items()] and set(want) == {'onnxruntime', 'tokenizers'}, (m.CLIP_PIP, want)
    import importlib.metadata as md
    undo = patched(md, 'version', lambda n: '9.9.9')
    try:
        try: note_match.clip_embedders(); raise AssertionError('another runtime was used')
        except RuntimeError as e: assert 'requirements-picture-checks.txt' in str(e) and '9.9.9' in str(e), e
    finally: undo()
    d = tmp(); v = video(d); (v / 'visuals/image_notes.yaml').write_text('images: {}\n'); before = note_match.key(v)[0]
    undo = patched(note_match, 'pins', lambda: {'onnxruntime': '9.9.9'})
    try: assert note_match.key(v)[0] != before, 'scores of another runtime would be read as current'
    finally: undo()


def test_ocr_workers_and_two_equal_pictures_at_once():
    old = os.environ.pop('YS_OCR_WORKERS', None)
    try:
        undo = patched(ocr_check, 'cgroup_cpus', lambda: None)
        try: assert ocr_check.workers() == len(os.sched_getaffinity(0))
        finally: undo()
        undo = patched(ocr_check, 'cgroup_cpus', lambda: 1)
        try: assert ocr_check.workers() == 1
        finally: undo()
        os.environ['YS_OCR_WORKERS'] = '7'
        d = tmp(); v = video(d); pics = v / 'visuals/backgrounds'; pics.mkdir(); (pics / 'a.jpg').write_bytes(b'x')
        seen = []
        class Pool:
            def __init__(self, n): seen.append(n)
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def map(self, f, xs): return [f(x) for x in xs]
        undo = [patched(ocr_check, 'ThreadPoolExecutor', Pool), patched(ocr_check, 'read_spots', lambda p: []), patched(ocr_check, 'CACHE', d / 'cache'), patched(ocr_check.shutil, 'which', lambda n: '/x')]
        try: ocr_check.findings(v, read=True)
        finally:
            for u in undo: u()
        assert seen == [7], seen
        code = ("import sys, threading, time, pathlib; sys.path.insert(0, sys.argv[1]); import ocr_check as c\n"
                "c.CACHE = pathlib.Path(sys.argv[2]); b = threading.Barrier(2)\n"
                "c.read_spots = lambda p: (b.wait(), [])[1]\n"
                "real = c.os.replace\nc.os.replace = lambda a, z: (b.wait(), real(a, z))[1]\n"
                "bad = []\n"
                "def go():\n    try: c.spots_of(sys.argv[3], True)\n    except Exception as e: bad.append(e)\n"
                "t = [threading.Thread(target=go) for _ in range(2)]; [x.start() for x in t]; [x.join() for x in t]; assert not bad, bad\n")
        r = subprocess.run([sys.executable, '-c', code, str(ROOT / 'pipeline/qa'), str(d / 'c2'), str(pics / 'a.jpg')], capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, r.stderr[-500:]
    finally:
        os.environ.pop('YS_OCR_WORKERS', None)
        if old: os.environ['YS_OCR_WORKERS'] = old


def test_ocr_readings_are_kept_between_jobs_by_picture_sha():
    m = base.runner(); d = tmp(); repo = d / 'repo'; work = d / 'w'; work.mkdir()
    (repo / 'pipeline/qa').mkdir(parents=True); shutil.copy(ROOT / 'pipeline/qa/ocr_check.py', repo / 'pipeline/qa/ocr_check.py')
    pics = repo / 'content/x/visuals/backgrounds'; pics.mkdir(parents=True); (pics / 'a.jpg').write_bytes(b'aa'); (pics / 'b.jpg').write_bytes(b'bb')
    name = lambda b: f'{hashlib.sha256(b).hexdigest()}.v{ocr_check.VERSION}.json'
    hub = d / 'hub'; prefix = f'cache/ocr_pictures/v{ocr_check.VERSION}-tesseract-5.3.4'
    (hub / prefix).mkdir(parents=True); (hub / prefix / name(b'aa')).write_text('[]'); (hub / prefix / name(b'another video')).write_text('[]')
    fake = types.ModuleType('huggingface_hub'); sent = []
    fake.snapshot_download = lambda repo_id, local_dir=None, **k: shutil.copytree(hub, local_dir, dirs_exist_ok=True)
    fake.CommitOperationAdd = lambda path_in_repo, path_or_fileobj: path_in_repo
    fake.HfApi = lambda **k: types.SimpleNamespace(create_commit=lambda ds, ops, **kv: sent.extend(ops))
    old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    undo = [patched(m.shutil, 'which', lambda n: '/usr/bin/' + n), patched(m.subprocess, 'run', lambda *a, **k: types.SimpleNamespace(stdout='tesseract 5.3.4\n', stderr=''))]
    try:
        run = m.Run(work, 2e9, dict(os.environ)); spec = dict(dataset='d', dir='checks/c/p', tag='t')
        had = m.ocr_cache_fetch(run, repo, spec, 'tok', work)
        assert name(b'aa') in had, had
        (repo / '.cache/ocr_pictures' / name(b'bb')).write_text('[]')      # read by this job
        m.ocr_cache_keep(run, repo, spec, work, 'content/x', had)
        assert sorted(p.name for p in (work / 'pack/ocr_cache').iterdir()) == sorted([name(b'aa'), name(b'bb')]), 'this video\'s readings only'
        (work / 'result.json').write_text('{}'); m.upload(spec, work, 'tok')
        assert [p for p in sent if p.startswith('cache/')] == [f'{prefix}/{name(b"bb")}'], sent
    finally:
        for u in undo: u()
        if old: sys.modules['huggingface_hub'] = old
        else: sys.modules.pop('huggingface_hub', None)
    # contract_check, here, reads what the cloud run sent back
    got = d / 'here/WORK/cloud_checks/checks/c/pictures-x/pack/ocr_cache'; got.mkdir(parents=True); (got / name(b'aa')).write_text('[{"box": [0, 0, 1, 1], "readings": []}]')
    undo = [patched(pic_common, 'ROOT', d / 'here'), patched(ocr_check, 'CACHE', d / 'here/.cache')]
    try: assert ocr_check.spots_of(pics / 'a.jpg') and ocr_check.spots_of(pics / 'b.jpg') is None
    finally:
        for u in undo: u()


def test_the_same_scene_check_gets_its_embeddings_in_the_job():
    scene = "import sys\n# ed25f3a31f01632728cabb09d1542f84ab7b0056\nif '--embed' in sys.argv: open('embedded', 'w').write('x')\n"
    probe = "assert pathlib.Path('embedded').exists(), 'the pack ran before the embeddings'\n"
    res, ran = base.pictures_job(dict(TOOLS, scene_similarity=scene, pictures_pack=pack_stub(ALL(), probe)))
    assert res['ok'] and any('torch==' in c for c in ran) and any('facebook/dinov2-small ed25f3a3' in c for c in ran), (res['steps'], ran)
    import scene_similarity
    assert base.runner().SCENES_REV == scene_similarity.REVISION
    last = [c for c in ran if 'pip install' in c and 'transformers==' in c]
    assert len(last) == 1 and all(p in last[0] for p in base.runner().CLIP_PIP), ('a later install could move the note-match runtime', ran)


def test_the_check_copy_has_every_media_folder_so_nothing_is_fetched_while_filming():
    sys.path.insert(0, str(ROOT / 'pipeline/imagery'))
    import media_sync
    d = tmp(); v = video(d); files = []
    for rel in ('visuals/backgrounds/a.jpg', 'visuals/depth/a.png', 'visuals/archive/r.jpg'):
        f = v / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(rel.encode())
        files.append(dict(path=rel, sha256=hashlib.sha256(rel.encode()).hexdigest(), hf_path=rel))
    (v / 'visuals/media_manifest.json').write_text(json.dumps(dict(repo='r', files=files)))
    copy = d / f'zz-{v.name}-pics'; pack.make_copy(dict(video=v, copy=copy))
    fake = types.ModuleType('huggingface_hub')
    def offline(*a, **k): raise OSError(f'the job is offline, and build.py asked for {a[1]}')
    fake.hf_hub_download = offline; old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try: assert media_sync.fetch(copy) == 0
    finally:
        if old: sys.modules['huggingface_hub'] = old
        else: sys.modules.pop('huggingface_hub', None)


def test_the_probe_film_is_split_without_a_gap_or_an_overlap():
    import pace_probe, heavylock
    d = tmp(); (d / 'page.html').write_text('<script>const x=1; window.TOTAL=100.5;</script>')
    films, joined = [], []
    class Film:
        def __init__(self, cmd, **k): a = int(cmd[-2]); z = int(cmd[-1]); films.append((a, z)); pathlib.Path(cmd[3]).write_bytes(b'x')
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


def test_motion_reads_the_packs_own_text_measurement_wherever_the_pack_is():
    import motion_check, text_fit
    d = tmp(); box = [0, 0, 1920, 1080]; (d / 'textfit.json').write_text(json.dumps(dict(video='x', steps=[dict(p=1, t=1.0, boxes=[dict(container=[0, 0, 960, 540], box=box)])])))
    pl = dict(steps=[dict(p=1, t0=0.0, dur=5.0)])
    undo = patched(text_fit, 'newest_measure', lambda *a, **k: (None, None))      # nothing under WORK/pictures_*: the cloud job, whose pack is /w/pack
    try:
        assert motion_check.panel_masks(d, pl, textfit=d / 'textfit.json') == [(0.0, 5.0, [(0, 0, 80, 45)])]
        out = mapfile(d); shutil.copy(d / 'textfit.json', out / 'textfit.json'); seen = []
        more = patched(motion_check, 'run', lambda v, probe=None, **k: (seen.append(k.get('textfit')), ([], [], 'ok'))[1])
        try: pack.r18_into_map(video(d), d / 'work', out)
        finally: more()
        assert seen == [out / 'textfit.json'], seen
    finally: undo()


def test_a_collected_cloud_pack_goes_where_the_gates_read_packs():
    sys.path.insert(0, str(ROOT / 'pipeline'))
    import cloud_checks
    d = tmp(); got = d / 'got/pack'; got.mkdir(parents=True); (got / 'map.md').write_text('# map'); (got / 'ocr_cache').mkdir()
    undo = patched(cloud_checks, 'ROOT', d)
    try:
        out = cloud_checks.place_pack(dict(check='pictures-2026-12-25-t', commit='a' * 40), d / 'got')
        assert out == d / 'WORK/pictures_cloud_2026-12-25-t_aaaaaaaa' and (out / 'map.md').read_text() == '# map' and not (out / 'ocr_cache').exists()
        assert cloud_checks.place_pack(dict(check='suite', commit='a' * 40), d / 'got') is None
    finally: undo()


if __name__ == '__main__':
    bad = 0
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except Exception as e: bad += 1; print(f'FAIL {n}: {type(e).__name__}: {str(e)[:600]}')
    print(f'{bad} failure(s)' if bad else 'cloud pictures test: all good'); sys.exit(1 if bad else 0)
