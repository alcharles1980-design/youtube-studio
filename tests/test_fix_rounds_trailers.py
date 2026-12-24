"""A "Fixes:" trailer may list ids separated by spaces as well as commas (23 Dec 2026: commit b00dfef5 on ops/rules-kb wrote
"Fixes: ruleskb_review1:T1 ruleskb_review1:T2 ..." and fix_rounds.check read it as one unknown id, so ship refused a branch whose
findings were all logged)."""
import os, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'scripts'))
import fix_rounds as fr

with tempfile.TemporaryDirectory() as d:
    run = lambda *a: subprocess.run(['git', *a], cwd=d, check=True, capture_output=True, text=True)
    run('init', '-q'); run('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty',
                          '-m', 'x\n\nFixes: a:T1 a:T2, a:T3\nArea: cloud-render')
    sha = run('rev-parse', 'HEAD').stdout.strip()
    fr.ROOT = pathlib.Path(d)
    got = fr.trailers(sha, 'Fixes'); area = fr.trailers(sha, 'Area')
assert got == ['a:T1', 'a:T2', 'a:T3'], got
assert area == ['cloud-render'], area
print('fix_rounds trailers: space- and comma-separated ids both read')
