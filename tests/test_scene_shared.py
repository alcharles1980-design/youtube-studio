"""The shared scene builder (pipeline/render/scene/, 30 Dec 2026): a made-up video goes from new_video.py through join_scenes.py and build_page.py to both
pages; a missing setting is named; and the four faults the Anthropic copy fixed each have a check. SCENE_OLD=<a video's visuals/v5 folder> runs the four checks
against an older builder instead, which must FAIL them (it did on SpaceX v7's copy, 30 Dec 2026)."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, wave
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCENE = ROOT / 'pipeline/render/scene'
OLD = os.environ.get('SCENE_OLD')      # an older builder's folder
CHECKED = pathlib.Path(OLD) if OLD else SCENE

def run(*a): return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)

def made_up(d):
    """a tiny video in a tiny repo: two paragraphs, the first is the hook. The folder starts as `engine.py start` makes it: a copy of content/_template"""
    from PIL import Image
    d = pathlib.Path(d); (d / 'pipeline').symlink_to(ROOT / 'pipeline'); video = d / 'content/2099-01-01-tiny'
    shutil.copytree(ROOT / 'content/_template', video, ignore=shutil.ignore_patterns('__pycache__')); (video / 'voice').mkdir(exist_ok=True)
    r = run(SCENE / 'new_video.py', video, '--hook-paragraphs', 1, '--prefix', 'tv', '--hook-title', 'A start')
    assert r.returncode == 0, r.stdout + r.stderr
    text = ['Apples cost money.', 'Pears cost more.']
    (video / 'script.md').write_text('# Tiny\n\nDraft.\n\n' + '\n\n'.join(f'[pic] {t}' for t in text) + '\n\n## Sources\n')
    (video / 'claims.yaml').write_text('claims: []\n')
    for i, (word, t) in enumerate(zip(('Apples', 'Pears'), text)):
        (video / f'visuals/parts/{i:02d}.yaml').write_text(f'chapter: C{i}\nparagraphs: [{i}, {i}]\nscenes:\n- p: {i}\n  id: s{i}\n  headline: Fruit {i}\n  src: "Facts: a shop"\n  pics:\n'
            f'  - {{f: "{word}", on: "{word}", t: "{word}", k: {"figure" if i == 0 else "label"}, at: BL, s: a bowl, set: room{i}, sh: {"w i g p w" if i == 0 else "c o a i c"}}}\n')
    (video / 'voice/lines.json').write_text(json.dumps([dict(p=i, s=0, sec='Hook' if i == 0 else 'Chapter 1: Pears', text=t) for i, t in enumerate(text)]))
    words = [[w, i * 4 + n * 0.4, i * 4 + n * 0.4 + 0.3] for i, t in enumerate(text) for n, w in enumerate(t.split())]
    (video / 'voice/narration_words.json').write_text(json.dumps(dict(words=words)))
    for n in ('hook_mix.wav', 'body.wav'):
        with wave.open(str(video / 'voice' / n), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(bytes(64000))
    r = run(SCENE / 'join_scenes.py', video); assert r.returncode == 0, r.stdout + r.stderr
    import random
    (video / 'visuals/backgrounds').mkdir(exist_ok=True)
    for i in range(2):
        rnd = random.Random(i)
        Image.frombytes('RGB', (32, 18), bytes(rnd.randrange(256) for _ in range(32 * 18 * 3))).resize((1920, 1080)).save(video / f'visuals/backgrounds/tv_p{i:02d}_01.jpg')
    return video

def test_tiny_video_builds_and_a_missing_setting_is_named():
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import opening_check, scene_plan, versions
    with tempfile.TemporaryDirectory() as d:
        video = made_up(d); work = pathlib.Path(d) / 'work'
        r = run(SCENE / 'build_page.py', video, work)
        assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
        if OLD:
            r = run(CHECKED / 'build_scenes.py', video, work, '--hook'); assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
        hook, body = (work / 'hook.html').read_text(), (work / 'page.html').read_text()
        # fault 1: a source line that already says "Facts:" says it once
        assert '"Facts: a shop"' in hook and 'Facts: Facts:' not in hook + body
        assert 'Apples' in hook and 'Pears' in body and 'Pears' not in hook.split('const BEATS=')[1].split('PARAS=')[0]
        assert scene_plan.filmed(video)
        r = run(video / 'visuals/spec.py'); assert r.returncode == 0, r.stderr
        r = run(SCENE / 'holds.py', video, work); assert r.returncode == 0, r.stdout + r.stderr
        held = opening_check.read_holds(video / 'visuals/hook_page.py'); assert held and all(a < b for a, b, *_ in held), ('the figure stretches come from the built page (INBOX i127)', held)
        (video / 'voice/sentences.json').write_text(json.dumps([dict(sec='Chapter 1: Pears', t0=0.0)])); (video / 'voice/hook_durs.json').write_text('{"durs": [4]}')
        (video / 'metadata.json').write_text('{}'); r = run(SCENE / 'chapters.py', video); assert r.returncode == 0, r.stderr
        assert json.loads((video / 'metadata.json').read_text())['chapters'] == [dict(time='0:00', title='A start'), dict(time='0:04', title='Pears')]
        assert 'visuals/scene.yaml' in versions.scene_screen_files(video) and versions.shared_screen_files(video)
        before = versions.screen_sha(video)
        (video / 'visuals/scene.yaml').write_text((video / 'visuals/scene.yaml').read_text() + '# a change\n')
        assert versions.screen_sha(video) != before
        (video / 'media.json').unlink(); r = run(SCENE / 'push_voice.py', video); assert r.returncode != 0 and 'media.json is missing' in r.stderr, r.stderr
        (video / 'media.json').write_text(json.dumps(dict(repo_id='x/y', folder='videos/<name>/', files={})))
        r = run(SCENE / 'push_voice.py', video); assert r.returncode != 0 and 'set folder to' in r.stderr, r.stderr
        r = run(SCENE / 'new_video.py', video, '--hook-paragraphs', 1, '--prefix', 'tv', '--hook-title', 'again')
        assert r.returncode != 0 and 'nothing written' in r.stderr
        settings = video / 'visuals/scene.yaml'
        settings.write_text(''.join(l for l in settings.read_text().splitlines(True) if not l.startswith(('hook_title', '  payers'))))
        r = run(SCENE / 'build_page.py', video, work)
        assert r.returncode != 0 and 'SCENE SETTINGS' in r.stderr and '"hook_title"' in r.stderr and '"colours.payers"' in r.stderr and 'Traceback' not in r.stderr, r.stderr
        settings.unlink(); r = run(SCENE / 'build_page.py', video, work)
        assert r.returncode != 0 and 'scene.yaml is missing' in r.stderr and 'new_video.py' in r.stderr, r.stderr

def test_new_video_keeps_a_file_somebody_wrote():
    """the template's own spec.py and hook_page.py are replaced; one that differs from the template is somebody's work: nothing is written"""
    with tempfile.TemporaryDirectory() as d:
        video = pathlib.Path(d) / 'v'; shutil.copytree(ROOT / 'content/_template/visuals', video / 'visuals')
        (video / 'visuals/hook_page.py').write_text('# mine\n')
        r = run(SCENE / 'new_video.py', video, '--hook-paragraphs', 1, '--prefix', 'tv', '--hook-title', 'A')
        assert r.returncode != 0 and 'visuals/hook_page.py' in r.stderr and 'visuals/spec.py' not in r.stderr, r.stderr
        assert not (video / 'visuals/scene.yaml').exists() and (video / 'visuals/hook_page.py').read_text() == '# mine\n'

def document_video(d, lines):
    """a document graphic: a note and `lines`"""
    return graphic_video(d, dict(title='What the filing says', note='Form S-1', lines=[dict(text=t, on='Pears') for t in lines]))

def graphic_video(d, g):
    """the made-up video with a graphic over its body picture, which also opens a chapter (kicker over the headline)"""
    video = made_up(d); f = video / 'visuals/parts/01.yaml'
    f.write_text(f.read_text().replace('set: room1,', f'set: room1, g: {json.dumps(g)},'))
    s = video / 'visuals/scene.yaml'; s.write_text(s.read_text().replace('tail_s: 8', 'tail_s: 0'))      # no end screen after a graphic
    r = run(SCENE / 'join_scenes.py', video); assert r.returncode == 0, r.stdout + r.stderr
    with wave.open(str(video / 'voice/body.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(bytes(480000))      # 30 s: time for any number of lines
    return video

def has_browser():
    try:
        from playwright.sync_api import sync_playwright
        if pathlib.Path('/opt/pw-browsers').is_dir(): os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
        with sync_playwright() as p: p.chromium.launch().close()
        return True
    except Exception as e:
        if isinstance(e, ImportError) or "Executable doesn" in str(e): return False
        raise

def outside_the_frame(work):
    """film's own page in a browser -> (lines of the document shown, those that end below or beside its frame)"""
    from playwright.sync_api import sync_playwright
    meta = json.loads((work / 'meta.json').read_text()); o = next(o for b in meta['beats'] for o in b['add'] if o['k'] == 'gdoc'); t = (o['t0'] + o['t1']) / 2
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=1920, height=1080)); pg.goto((work / 'page.html').as_uri())
        pg.evaluate(f'render({t})'); pg.evaluate('document.fonts.ready'); pg.evaluate(f'render({t})')
        got = pg.evaluate("""() => { const L = [...document.querySelectorAll('#fx div')].filter(e => e.style.display === 'table'), d = L[0].parentElement;
          return [L.length, [...d.children].filter(e => e.textContent.trim() && (e.offsetTop + e.offsetHeight > d.clientHeight || e.offsetLeft + e.offsetWidth > d.clientWidth)).map(e => e.textContent)]; }""")
        b.close()
    return got

FOUR = ['Cash left after day-to-day bills from January to September: $6.6 billion', 'Timing inside it: unpaid bills up, money customers still owed down',
        'Its warning: significant cash will be used for the foreseeable future', 'And the company says it may never make a profit on a yearly basis']

def test_a_document_is_measured():
    """every line of a document graphic is inside its frame on the built page, or the build stops (the sizes used to come from a leftover loop counter)"""
    if not has_browser(): print('test_a_document_is_measured: NOT RUN, no browser on this machine (the build itself refuses there: test_a_document_needs_a_browser)'); return
    with tempfile.TemporaryDirectory() as d:
        video = document_video(d, FOUR); work = pathlib.Path(d) / 'work'
        r = run(SCENE / 'build_page.py', video, work); assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
        n, out = outside_the_frame(work); assert n == 4 and not out, (n, out)
    with tempfile.TemporaryDirectory() as d:
        video = document_video(d, [' '.join([t] * 2) for t in FOUR * 3]); work = pathlib.Path(d) / 'work'
        r = run(SCENE / 'build_page.py', video, work)
        assert r.returncode != 0 and 'does not fit' in r.stderr and 's1.0' in r.stderr, r.stdout[-2000:] + r.stderr[-2000:]
        assert not (work / 'page.html').exists()

def test_a_document_needs_a_browser():
    """a page that cannot be measured is not built"""
    with tempfile.TemporaryDirectory() as d:
        video = document_video(d, FOUR[:2]); (pathlib.Path(d) / 'no/playwright').mkdir(parents=True)
        (pathlib.Path(d) / 'no/playwright/__init__.py').write_text("raise ImportError('none here')\n")
        r = subprocess.run([sys.executable, str(SCENE / 'build_page.py'), str(video), str(pathlib.Path(d) / 'work')], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=str(pathlib.Path(d) / 'no')))
        assert r.returncode != 0 and 'has to be measured in a browser' in r.stderr, r.stdout[-2000:] + r.stderr[-2000:]

def test_push_voice_records_only_a_narration_that_passes():
    """upload stubbed. Refused: a stale hook_mix.wav beside a new hook.wav, bytes that are no wav, another video's folder, a version not above the recorded one"""
    with tempfile.TemporaryDirectory() as d:
        video = made_up(d); d = pathlib.Path(d); v = video / 'voice'; log = d / 'uploaded'
        (d / 'stub/huggingface_hub').mkdir(parents=True)
        (d / 'stub/huggingface_hub/__init__.py').write_text(f'class CommitOperationAdd:\n    def __init__(s, **k): s.k = k\nclass HfApi:\n    def create_commit(s, repo, ops, **k):\n        open({str(log)!r}, "a").write(" ".join(o.k["path_in_repo"] for o in ops) + "\\n")\n')
        (video / 'script.md').write_text('# Tiny\n\nDraft.\n\n## Hook\n\n[pic] Apples cost money.\n\n## Chapter 1: Pears\n\n[pic] Pears cost more.\n\n## Sources\n')
        for part, p, text in (('hook', 0, 'Apples cost money.'), ('body', 1, 'Pears cost more.')):
            (v / f'{part}_sentences.json').write_text(json.dumps([dict(p=p, text=text, t0=0, dur=4)]))
        (v / 'sentences.json').write_text('[]'); (v / 'hook_durs.json').write_text('{"durs": [4]}')
        def media(folder=f'videos/{video.name}/', files={}): (video / 'media.json').write_text(json.dumps(dict(repo_id='x/y', folder=folder, files=files)))
        def push(*a): return subprocess.run([sys.executable, str(SCENE / 'push_voice.py'), str(video), *a], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=str(d / 'stub')))
        def refused(words, *a):
            before = (video / 'media.json').read_text(); r = push(*a)
            assert r.returncode != 0 and words in r.stderr and 'Traceback' not in r.stderr and not log.exists() and (video / 'media.json').read_text() == before, (words, r.returncode, r.stderr[-1500:])
        good = (v / 'hook_mix.wav').read_bytes()
        media('videos/2099-01-01-other/'); refused(f'videos/{video.name}/')
        media(files={'voice/v3/final/body.wav': {}}); refused('not above v3', 'v2'); refused('not above v3', 'v3'); refused('not above v3')
        media()
        with wave.open(str(v / 'hook_mix.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(bytes(152000))
        (v / 'hook.wav').write_bytes(good); refused('FAIL hook: narration 9.50 s')
        (v / 'hook_mix.wav').write_bytes(b'not a sound'); refused('could not read')
        (v / 'hook_mix.wav').write_bytes(good); r = push(); assert r.returncode == 0, r.stdout + r.stderr
        files = json.loads((video / 'media.json').read_text())['files']
        assert sorted(files) == ['voice/body.wav', 'voice/hook_mix.wav'] and files['voice/body.wav']['size'] == (v / 'body.wav').stat().st_size and log.read_text().count(f'videos/{video.name}/') == 2
        r = push('v2'); assert r.returncode == 0, r.stdout + r.stderr
        assert 'voice/v2/final/narration_words.json' in json.loads((video / 'media.json').read_text())['files']

def test_a_place_outside_the_shared_map_is_refused():
    """the shared outline covers the Pacific and the Americas: a pin or view elsewhere would sit on empty sea (a video's own worldmap.json is its own business)"""
    assert 'world = (-400, -200, 3600, 1900)' in (SCENE / 'worldmap.py').read_text() and 'MAP_BOX = (-400, -200, 3600, 1900)' in (SCENE / 'build_scenes.py').read_text()
    pin = lambda name, lat, lon: dict(title='Where', places=[dict(name=name, lat=lat, lon=lon, state='new', on='Pears')])
    for place, view, words in ((pin('London', 51.5, -0.1), [2500, 606, 2], 'London'), (pin('Houston', 29.7, -95.4), [4400, 170, 2], 'view'), (pin('Houston', 29.7, -95.4), [2500, 606, 2], None),
                               (pin('London', 51.5, -0.1), [2500, 606, 2], 'own map')):
        with tempfile.TemporaryDirectory() as d:
            video = graphic_video(d, place)
            (video / 'visuals/v5/graphics.yaml').write_text(f'views: {{s1.0: {{from: [2500, 606, 1], to: {view}}}}}\n')
            if words == 'own map': (video / 'visuals/v5/worldmap.json').write_text('{"land":"","states":"","reefs":""}'); words = None
            r = run(SCENE / 'build_page.py', video, pathlib.Path(d) / 'work')
            if words: assert r.returncode != 0 and 'outside the shared map' in r.stderr and words in r.stderr and 'worldmap.json' in r.stderr and 'Traceback' not in r.stderr, r.stderr[-1500:]
            else: assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]

def test_the_checks_follow_the_shared_builder():
    """a shared screen file is part of the screen's sha, scene.yaml is an input of the pace probe, and scene_plan finds the shared builder's takeaway rule"""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import pace_probe, scene_plan, versions
    with tempfile.TemporaryDirectory() as d:
        video = made_up(d); work = pathlib.Path(d) / 'work'
        r = run(SCENE / 'build_page.py', video, work); assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
        assert 'visuals/scene.yaml' in pace_probe.scene_inputs(video, work)[0]
        assert callable(scene_plan._takeaway(video))
        before, keep = versions.screen_sha(video), versions.SHARED_SCREEN
        try: versions.SHARED_SCREEN = keep[1:]; assert versions.screen_sha(video) != before
        finally: versions.SHARED_SCREEN = keep

# The page's renderers are plain functions that return HTML: run them in node, the page's few browser objects stubbed.
HARNESS = r'''
const fs = require('fs'); const [page, calls] = process.argv.slice(2);
let js = fs.readFileSync(page, 'utf8'); js = js.slice(js.indexOf('<script>') + 8, js.lastIndexOf('</script>'));
for (const [a, b] of Object.entries({__BEATS__: '[]', __PARAS__: '[]', __MAP__: '{"land":"","states":"","reefs":""}', __FACES__: '{}', __LOGO__: '""', __TOTAL__: '10'})) js = js.split(a).join(b);
const any = () => new Proxy(function () {}, {get: (t, k) => k === Symbol.toPrimitive ? () => 0 : k === 'length' ? 0 : any(), apply: () => any(), construct: () => any()});
const O = new Function('window', 'document', 'Image', js + '\nreturn O;')({}, any(), any());
process.stdout.write(JSON.stringify(JSON.parse(calls).map(([k, o]) => O[k](o, 5))));
'''

def render(page, calls):
    with tempfile.TemporaryDirectory() as d:
        h = pathlib.Path(d) / 'h.js'; h.write_text(HARNESS)
        r = subprocess.run(['node', str(h), str(page), json.dumps(calls)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-2000:]
        return json.loads(r.stdout)

def faults(page):
    """-> the layout faults this page has, of the three that live in its renderers"""
    import re
    figure = '$123,456,789'
    one, sums, say = render(page, [
        ['gsum', dict(box=[120, 232, 1680, 700], items=[[figure, 'w', 'white', 0, '', None]])],
        ['gsum', dict(box=[120, 232, 1680, 700], items=[['$1,000,000,000', 'first', 'white', 0, '', None], ['$2,000,000,000', 'second', 'white', 0, '+', None]])],
        ['say', dict(design='side', side='left', who='A', when='B', where='C', words=[[f'word{i:02d}', 0] for i in range(18)])]])
    size = lambda html, text: float(re.search(r'font-size:([\d.]+)px[^<>]*>(?:<[^<>]*>)*' + re.escape(text), html)[1])
    out = []
    style = re.search(r'<div class="a" style="([^"]*)">' + re.escape(figure), one)[1]
    if 'white-space:nowrap' not in style or size(one, figure) * len(figure) > 1680 * 1.9 + 1: out.append('a long figure wraps off the page')
    if size(sums, '$1,000,000,000') > 1000 * 1.9 / len('$1,000,000,000') + 0.01: out.append('a sum figure runs over its label')
    if float(re.search(r'class="a sh" data-fit="1" style="font-size:([\d.]+)px', say)[1]) > 58: out.append('a long quotation runs over the source line')
    return out

def test_the_three_renderer_faults():
    assert shutil.which('node'), 'node is needed to run the page renderers (CI has it)'
    assert faults(CHECKED / 'page2.html') == [], faults(CHECKED / 'page2.html')

if __name__ == '__main__':
    test_tiny_video_builds_and_a_missing_setting_is_named(); test_new_video_keeps_a_file_somebody_wrote(); test_the_three_renderer_faults()
    test_a_document_is_measured(); test_a_document_needs_a_browser(); test_push_voice_records_only_a_narration_that_passes()
    test_a_place_outside_the_shared_map_is_refused(); test_the_checks_follow_the_shared_builder()
    print('test_scene_shared: OK')

def test_a_video_may_switch_off_the_empty_places():
    """visuals/scene.yaml `empty_places: false` (Marvell, 1 Jan 2027): no dashed place and no "?" before a part lands; without it the page is as before"""
    with tempfile.TemporaryDirectory() as d:
        video = made_up(d); work = pathlib.Path(d) / 'w'
        r = run(SCENE / 'build_page.py', video, work); assert "const hole=(x,y,w,h" in (work / 'page.html').read_text(), r.stdout + r.stderr
        with open(video / 'visuals/scene.yaml', 'a') as f: f.write('\nempty_places: false\n')
        r = run(SCENE / 'build_page.py', video, work); page = (work / 'page.html').read_text()
        assert "const hole=()=>'';" in page and 'const GH=a=>0;' in page and "const hole=(x,y,w,h" not in page, r.stdout + r.stderr
