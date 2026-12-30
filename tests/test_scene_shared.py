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
            f'  - {{f: "{word}", on: "{word}", t: "{word}", k: label, at: BL, s: a bowl, set: room{i}, sh: {"w i g p w" if i == 0 else "c o a i c"}}}\n')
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
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import scene_plan, versions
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
    print('test_scene_shared: OK')
