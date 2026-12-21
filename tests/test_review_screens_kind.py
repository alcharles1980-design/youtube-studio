"""scripts/review.py save (19 Dec 2026): the screens count only for the reviews that read them. A viewer test (it reads the script and the brief)
is saved when the pictures were fixed beside it; a fact review (it reads the screen text) is rejected. On 19 Dec a SpaceX viewer test was thrown
away, and a round used, because the art-director's fixes moved the Screen sha while it ran."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from review_fixture import Scratch
fails = []
def ok(c, m):
    if not c: fails.append(m)
T = Scratch(); S, c = T.S, T.c
try:
    r = T.rv('launch', 'viewer', 'content/x', '--draft', '1'); ok(r.returncode == 0, 'launch viewer: ' + r.stderr[-200:])
    rec = T.rec('viewer'); rep = S / rec['report']
    heads = ['The three promises', 'What is theirs', 'What I would tell a friend', 'Still fuzzy', 'Could not use or check', 'Table']
    text = '\n'.join(T.stamp_lines(r.stdout)) + '\n\n' + ''.join(f'## {h}\nx\n\n' for h in heads) + 'Viewer test: PASS\nSuggestion: none\n'
    sp = c / 'visuals/spec.py'; sp.write_text(sp.read_text() + '\n# the pictures were fixed beside the viewer test\n'); T.commit('screens moved')
    rep.write_text(text); r = T.rv('save', 'viewer', 'content/x')
    ok(r.returncode == 0 and 'PASS' in r.stdout, 'a viewer test must be saved when only the screens moved beside it: ' + (r.stdout + r.stderr)[-300:])
finally:
    T.cleanup()
if fails: print('review screens-by-kind test fails:'); [print('  ' + f) for f in fails]; sys.exit(1)
print('review screens-by-kind test: all good')
