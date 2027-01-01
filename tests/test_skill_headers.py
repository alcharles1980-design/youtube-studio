"""Every skill and agent card has a header a strict reader accepts (1 Jan 2027: `check` and `yt-video-research` had a colon in an unquoted description; to a strict reader they had none), and the
skills copied from outside match their fingerprints. python3 tests/test_skill_headers.py (exit 1 on a failure)."""
import pathlib, shutil, sys, tempfile
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import skills_lock as s
bad = []


def header(p, text=None):
    """-> what is wrong with this page's header, or None"""
    t = (text or p.read_text()).split('---\n')
    if len(t) < 3 or t[0]: return 'no header between two --- lines'
    try: h = yaml.safe_load(t[1])
    except yaml.YAMLError as e: return f'the header does not parse ({str(e).splitlines()[0]}): put the description in double quotes'
    name = p.parent.name if p.name == 'SKILL.md' else p.stem
    if not isinstance(h, dict) or h.get('name') != name: return f'name must be {name}'
    if not isinstance(h.get('description'), str) or len(h['description'].split()) < 10: return 'the description needs 10 words or more: what it does and when to use it'
    if len(h['description']) > 1024: return 'the description is over 1,024 characters'


for p in [*ROOT.glob('.claude/skills/*/SKILL.md'), *ROOT.glob('.claude/agents/*.md')]:
    w = header(p)
    if w: bad.append(f'{p.relative_to(ROOT)}: {w}')
x = ROOT / '.claude/skills/x/SKILL.md'
if not header(x, '---\nname: x\ndescription: Say "x": a hunt for flaws in all the recent changes of the day\n---\n'): bad.append('a colon in an unquoted description must be caught')
if header(x, '---\nname: x\ndescription: "Say x: a hunt for flaws in all the recent changes of the day"\n---\n'): bad.append('a quoted one is fine')
T = pathlib.Path(tempfile.mkdtemp())
try:      # the published test vectors of the fingerprint
    for n, (files, want) in enumerate([({}, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'), ({'SKILL.md': '# hi\n'}, '93c36952d8843b33e68ae970ebabcc03e1687c9bb0dd1ecaf357060318952f55'), ({'SKILL.md': 'a\n', 'docs/b.md': 'b\n'}, 'b22c4d22aa319d2924312fa18fcbfedc88fa89c74dbd8f298c683e1caf7b7f24')]):
        d = T / str(n); d.mkdir()
        for f, t in files.items(): (d / f).parent.mkdir(exist_ok=True); (d / f).write_text(t)
        if s.fingerprint(d) != want: bad.append(f'fingerprint vector {n + 1} differs')
    (T / '2/SKILL.md').write_text('a changed\n')
    if s.fingerprint(T / '2') == want: bad.append('a changed file must change the fingerprint')
finally: shutil.rmtree(T, ignore_errors=True)
bad += s.check()
if bad: print('skill headers fail:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('skill headers: all good')
