"""pipeline/qa/variety_check.py (R17, PILOT_LESSONS 109, 110 and 113; 20 Dec 2026): a plan that repeats one layout fails (more than twice in a row, or over a quarter of the video;
the same for one camera move); a varied plan passes; a video with no spec.py has nothing to check. Run: python3 tests/test_variety_check.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import variety_check as vc
fails = []
def expect(c, m):
    if not c: fails.append(m)
def cover(name): return {'k': 'card', 'kick': '', 'big': f'<img src="bg/cv_{name}_0.jpg">'}
def panel(name, cam=(1.0, 1.0, 0, 0)): return dict(bg='paper', cam=cam, steps=[[cover(name)]])
def scene(bg, ov, cam): return dict(bg=bg, cam=cam, steps=[[{'k': ov}]])
KINDS = {'a': 'cols', 'b': 'rows', 'c': 'doc', 'd': 'flow'}
SCENES = {'s1', 's2', 's3'}
# 1. the same panel layout five times in a row: FAIL (run and share)
rows, fails_, sh = vc.analyse([panel('a')] * 5 + [panel('b'), panel('c'), panel('d'), panel('b')], KINDS, SCENES)
expect(any('RUN: panel:cols runs 5' in f for f in fails_) and any('SHARE: layout panel:cols' in f for f in fails_), f'repeat: {fails_}')
# 2. exactly twice in a row is allowed
rows, fails_, _ = vc.analyse([panel('a'), panel('a'), panel('b'), panel('c'), panel('d'), scene('s1', 'card', (1, 1.1, 0, 0)), scene('s2', 'tag', (1.1, 1, 0, 0)), scene('s3', 'quote', (1, 1.2, 0.1, 0))], KINDS, SCENES)
expect(not any(f.startswith('RUN') for f in fails_), f'twice is allowed: {fails_}')
# 3. a varied plan: eight kinds of layout and several camera moves: PASS
spec = [panel('a'), scene('s1', 'card', (1.0, 1.1, 0, 0)), panel('b', (1.0, 1.0, 0.2, 0)), scene('s2', 'quote', (1.2, 1.0, 0, 0)), panel('c'), scene('s3', 'tag', (1.0, 1.25, 0, 0.2)),
        panel('d', (1.0, 1.06, 0, 0)), dict(bg='ch_x_0', cam=(1, 1, 0, 0), steps=[[]]), scene('s1', 'stamp', (1.0, 1.02, 0, 0)), scene('s2', 'bars', (1.0, 1.0, -0.2, 0)),
        scene('s3', 'name', (1.0, 1.17, -0.1, 0.0)), scene('s1', 'kin', (1.3, 1.0, 0, 0)), panel('a', (1.0, 1.04, 0, 0)), scene('s2', 'pie', (1.1, 1.1, 0, -0.2)), scene('s3', 'note', (1.0, 1.1, 0, 0))]
rows, fails_, sh = vc.analyse(spec, KINDS, SCENES); expect(not fails_, f'varied plan should pass: {fails_} {sh}')
# 4. one camera move on most entries: FAIL on motion although layouts differ
spec = [scene('s1', k, (1.0, 1.1, 0, 0)) for k in ('card', 'quote', 'tag', 'stamp', 'bars', 'name', 'kin', 'pie')] + [panel('a')]
rows, fails_, _ = vc.analyse(spec, KINDS, SCENES); expect(any('SHARE: motion' in f for f in fails_), f'motion share: {fails_}')
# 5. a short plan (under 8 entries) gets no share verdict, only the run rule
rows, fails_, _ = vc.analyse([panel('a'), panel('b'), panel('c')], KINDS, SCENES); expect(not fails_, f'short plan: {fails_}')
# 6. the plain paper page with only overlays is its own (bare) layout; off-screen card pushers (x >= 3000) are not an overlay
e = dict(bg='paper', cam=(1, 1, 0, 0), steps=[[{'k': 'card', 'x': 3000, 'big': ''}, {'k': 'src'}]]); expect(vc.layout(e, KINDS, SCENES) == 'paper', f'paper: {vc.layout(e, KINDS, SCENES)}')
# 7. run() on a folder: reads SPEC from visuals/spec.py and panel kinds from panels.py; no spec.py = nothing to check
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / 'v'; (v / 'visuals').mkdir(parents=True)
    expect(vc.run(v) == ([], []), 'no spec.py must be silent')
    (v / 'visuals/panels.py').write_text("add('a', 'cols', [1])\nadd('b', 'rows', [1])\n")
    cov = "{'k': 'card', 'big': '<img src=\"bg/cv_a_0.jpg\">'}"
    (v / 'visuals/spec.py').write_text(f"SPEC = [dict(bg='paper', cam=(1.0, 1.0, 0, 0), steps=[[{cov}]])] * 4\n")
    f, lines = vc.run(v); expect(f and any('panel:cols' in l for l in lines) and lines[-1].startswith('VARIETY: FAIL'), f'run(): {lines}')
# 8. scenes (PILOT_LESSONS 113): generic share, one scene over 3 entries, family field, transitions
TAGS = {'o': {'kind': 'neutral'}, 'g': {'kind': 'event'}, 'h': {'kind': 'event'}, 'f': {'kind': 'event', 'family': 'generic'}, 'i': {'kind': 'event'}, 'j': {'kind': 'event'}}
many = lambda sc, k: [(i, 0, sc) for i in range(k)]
f_, info = vc.scene_analyse(many('o', 10), TAGS); expect(any(x.startswith('GENERIC') for x in f_) and any(x.startswith('SCENE: o appears in 10') for x in f_), f'all one office: {f_}')
ok = [(0, 0, 'o'), (1, 0, 'g'), (2, 0, 'h'), (3, 0, 'i'), (4, 0, 'j'), (5, 0, 'g'), (6, 0, 'h'), (7, 0, 'i')]
f_, info = vc.scene_analyse(ok, TAGS); expect(not f_, f'varied scenes pass: {f_}')
f_, _ = vc.scene_analyse([(i, 0, 'g') for i in range(4)] + [(i, 0, 'h') for i in range(4, 8)], TAGS); expect(any(x.startswith('SCENE: g appears in 4') for x in f_), f'over 3 uses: {f_}')
f_, _ = vc.scene_analyse([(i, 0, 'f') for i in range(2)] + [(i, 0, s) for i, s in enumerate('ghijghij', 2)], TAGS); expect(any(x.startswith('GENERIC') for x in f_) is False, 'family field: 2 of 10 generic is fine')
f_, _ = vc.scene_analyse([(i, 0, 'f') for i in range(4)] + [(i, 0, s) for i, s in enumerate('ghij', 4)], TAGS); expect(any(x.startswith('GENERIC') for x in f_), f'family=generic counts as generic: {f_}')
f_, _ = vc.scene_analyse([(i, 0, 'z') for i in range(8)], {}, neutral={'z'}); expect(any(x.startswith('GENERIC') for x in f_), 'NEUTRAL list counts')
sp = [dict(trans='fade')] * 5 + [dict(trans='cut')] * 3; f_, kinds = vc.transition_analyse(sp); expect(f_ and kinds == {'fade': 5, 'cut': 3}, f'transitions: {f_}')
f_, kinds = vc.transition_analyse([dict(bg='x')] * 8); expect(f_ == [] and kinds is None, 'no transitions encoded: skipped')
# 9. run() with scenes.py: tags read, scene rules applied, neutral-only video FAILs
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / 'v'; (v / 'visuals').mkdir(parents=True)
    (v / 'script.md').write_text('# t\n')
    (v / 'visuals/scenes.py').write_text("SCENE_TAGS = {'o': {'kind': 'neutral'}}\nNEUTRAL = ['o']\n")
    (v / 'visuals/spec.py').write_text("HOOK_PARAGRAPHS = 0\nSPEC = [dict(bg='o', cam=(1.0, 1.0, 0, 0), steps=[[{'k': 'tag'}]])] * 9\n")
    f, lines = vc.run(v); expect(any('GENERIC' in l for l in lines) and any('SCENE: o' in l for l in lines) and any('transitions: skipped' in l for l in lines), f'run scenes: {lines}')
print('\n'.join(fails) if fails else 'variety_check test: all good'); sys.exit(1 if fails else 0)

