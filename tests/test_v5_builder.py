"""The SpaceX v5 page builder (28 Dec 2026): (1) pipeline/render/engine/build.py hands a spec with BUILDER to that file; (2) a picture that is missing FAILS
the build: a placeholder reached a sample ("Picture to come" behind AUGUST 2002); --draft is the only way to see one."""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
V5 = ROOT / 'content/2026-12-17-spacex-filings-story/visuals/v5'

def run(*a): return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)

with tempfile.TemporaryDirectory() as d:
    video = pathlib.Path(d) / 'content/v'; (video / 'visuals').mkdir(parents=True); (video / 'voice').mkdir()
    (video / 'visuals/spec.py').write_text("BUILDER = 'visuals/b.py'\nSPEC = []\n")
    (video / 'visuals/b.py').write_text("import sys, pathlib; pathlib.Path(sys.argv[2], 'mine').write_text(sys.argv[1])\n")
    r = run(ROOT / 'pipeline/render/engine/build.py', video, pathlib.Path(d) / 'work')
    assert r.returncode == 0 and (pathlib.Path(d) / 'work/mine').exists(), r.stdout + r.stderr
    if V5.exists():
        (pathlib.Path(d) / 'pipeline').symlink_to(ROOT / 'pipeline')
        step = [dict(k='bgm', img='nowhere', mv='pop')]
        (video / 'visuals/spec.py').write_text(f"HOOK_PARAGRAPHS = 0\nHOOK = []\nSPEC = [dict(bg='paper', p=0, items={step}, steps=[{step}])]\n")
        (video / 'voice/lines.json').write_text(json.dumps([dict(p=0, s=0, text='One line.')])); (video / 'script.md').write_text('[1] One line.\n')
        r = run(V5 / 'build.py', video, pathlib.Path(d) / 'w2')
        assert r.returncode != 0 and 'V5 BUILD FAIL' in r.stderr and 'nowhere' in r.stderr, r.stdout + r.stderr
print('test_v5_builder: OK')
