"""versions.screen_sha covers every file that holds on-screen text (21 Dec 2026). Run: python3 tests/test_screen_sha.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import versions

fails = []
with tempfile.TemporaryDirectory() as t:
    for name, covered in (('2026-12-17-new', True), ('2026-12-12-old', False)):
        v = pathlib.Path(t) / name / 'visuals'; v.mkdir(parents=True)
        for f in ('spec.py', 'hook_page.py', 'r18_body.py', 'trial_ch6.py', 'panels.py', 'charts.py'): (v / f).write_text('A')
        for f in ('r18_body.py', 'trial_ch6.py', 'panels.py', 'charts.py'):
            a = versions.screen_sha(v.parent); (v / f).write_text('CARD TEXT EDIT')
            if (versions.screen_sha(v.parent) != a) != covered: fails.append(f'{name}: an edit in {f} must {"" if covered else "not "}change the screen sha')
print('\n'.join(fails) if fails else 'screen sha test: all good'); sys.exit(1 if fails else 0)
