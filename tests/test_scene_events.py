"""pipeline/qa/scene_events.py (PILOT_LESSONS 111; 20 Dec 2026): an event scene appears only where the spoken words name that event; an untagged scene is a WARN
(video has SCENE_TAGS) or a FAIL (r17 video with none). Run: python3 tests/test_scene_events.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import scene_events as se
fails = []
def expect(c, m):
    if not c: fails.append(m)
SCRIPT = """# T

## Hook
[a] Hook one. Hook two. Hook three. Hook four.

## Body
[b] In March 2006 the first Falcon 1 rocket failed over the sea.
[c] Within a few years both were flying and the money built two working vehicles.
[d] The next rocket is called Starship.
"""
SCENES = """SCENE_MAP = {'attempts': 'wreck_scene', 'two_veh': 'wreck_scene', 'desk': 'desk_scene'}
def scene_for(name): return SCENE_MAP.get(name, 'desk_scene')
STAGE = [0]; VAR = [0]
{tags}
"""
TAGS = "SCENE_TAGS = {'wreck_scene': {'kind': 'event', 'event': 'Falcon 1 wreck', 'words': ['falcon 1', 'failed']}, 'desk_scene': {'kind': 'neutral'}}"
SPEC = """HOOK_PARAGRAPHS = 1
def CV(n, s): return {'k': 'card', 'big': '<img src="bg/cv_%s_%d.jpg">' % (n, s)}
SPEC = [dict(bg='paper', steps=[[CV('attempts', 0)]]), dict(bg='paper', steps=[[CV('two_veh', 0)]]), dict(bg='desk_scene', steps=[[]])]
"""
def run(tags, date='2026-12-21', scenes=True, script=SCRIPT, py=True):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / f'{date}-t'; (v / 'visuals').mkdir(parents=True)
        (v / 'script.md').write_text(script); (v / 'visuals/spec.py').write_text(SPEC)
        if scenes: (v / 'visuals/scenes.py').write_text(SCENES.replace('{tags}', tags + ('\nPARA_YEARS = {1: 2006, 2: 2010, 3: 2020}' if py is True else (f'\nPARA_YEARS = {py}' if py else ''))))
        return se.run(v)
f, lines = run(TAGS)
# 1. paragraph 1 names the failure: pass; paragraph 2 ("both were flying") shows the wreck: FAIL
expect(len(f) == 1 and 'paragraph 2' in f[0] and 'wreck_scene' in f[0], f'event off its event should fail once: {f}')
# 2. the same scene, words present everywhere: PASS
f, _ = run(TAGS, script=SCRIPT.replace('both were flying', 'a failed rocket was forgotten')); expect(not f, f'words present should pass: {f}')
# 3. the scene is tagged neutral: PASS
f, _ = run(TAGS.replace("'kind': 'event'", "'kind': 'neutral'")); expect(not f, f'neutral should pass: {f}')
# 4. an untagged scene is a WARN, not a FAIL, when the video has SCENE_TAGS
f, lines = run("SCENE_TAGS = {'wreck_scene': {'kind': 'neutral'}}"); expect(not f and any(l.startswith('WARN') and 'desk_scene' in l for l in lines), f'untagged should warn: {f} {lines}')
# 5. an r17 video with no SCENE_TAGS fails and lists the event-looking names; an older video does not
f, lines = run(''); expect(len(f) == 1 and 'SCENE_TAGS' in f[0], f'r17 with no tags should fail: {f}')
f, lines = run('', date='2026-12-01'); expect(not f, f'older video with no tags: {f}')
# 7. PL114 (a) anachronism: scene from 2008 in a 2006 paragraph fails
T2 = TAGS.replace("'kind': 'event',", "'kind': 'event', 'from': 2008, 'state': 'done',")
f, _ = run(T2, script=SCRIPT.replace('both were flying', 'a failed rocket was forgotten')); expect(len(f) == 1 and 'paragraph 1' in f[0] and 'anachronism' in f[0], f'anachronism: {f}')
f, _ = run(T2, script=SCRIPT.replace('both were flying', 'a failed rocket was forgotten'), py={1: 2008, 2: 2010, 3: 2020}); expect(not f, f'year ok should pass: {f}')
# 8. (b) a done scene under plan words fails; a plan-state scene passes
PS = SCRIPT.replace('first Falcon 1 rocket failed', 'Falcon 1 failed and the firm will build').replace('both were flying', 'it has not agreed; a failed plan')
f, _ = run(T2.replace('2008', '2006'), script=PS); expect(len(f) == 2 and all('plan' in x for x in f), f'done under plan words: {f}')
f, _ = run(T2.replace('2008', '2006').replace("'done'", "'plan'"), script=PS); expect(not f, f'plan state passes: {f}')
f, _ = run(T2.replace('2008', '2006'), script=SCRIPT.replace('both were flying', 'unable to reach agreement, failed')); expect(any('unable to reach agreement' in x for x in f), f'multiword plan: {f}')
# 9. (c) r17: no PARA_YEARS fails; subject scene without from warns (older video: neither)
f, lines = run(TAGS, py=False); expect(any('PARA_YEARS' in x for x in f), f'r17 no PARA_YEARS: {f}')
f, lines = run(TAGS, date='2026-12-01', py=False); expect(not any('PARA_YEARS' in x for x in f), f'older video no PARA_YEARS: {f}')
f, lines = run(TAGS.replace("'words'", "'from': 2006, 'words'")); expect(not any('from' in l and l.startswith('WARN') for l in lines), f'from present, no warn: {lines}')
f, lines = run(TAGS); expect(any(l.startswith('WARN') and 'no "from"' in l and 'wreck_scene' in l for l in lines), f'missing from warns: {lines}')
# 6. no spec.py: silent
with tempfile.TemporaryDirectory() as d: expect(se.run(pathlib.Path(d)) == ([], []), 'no spec.py must be silent')
print('\n'.join(fails) if fails else 'scene_events test: all good'); sys.exit(1 if fails else 0)
