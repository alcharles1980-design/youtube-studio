"""PILOT_LESSONS 108 (20 Dec 2026): full renders run in the foreground through scripts/render_fg.sh, which resumes from the chunk cache.
Checks: the wrapper exists, slices with timeout, clears the lock, exits 3 on a used-up slice; the render-engineer card names it;
and no agent card, skill or channel page tells anyone to start render_video.py in the background (nohup / setsid / trailing &)."""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import pathlib, re, subprocess
R = pathlib.Path(__file__).resolve().parents[1]

def test_wrapper():
    s = (R / 'scripts/render_fg.sh').read_text()
    assert 'SLICE' in s and 'watchdog.py run render' in s and '--stop "$W"' not in s and 'exit 3' in s and '--chunks' in s and 'kill -0' in s
    assert subprocess.run(['bash', '-n', str(R / 'scripts/render_fg.sh')]).returncode == 0

def test_card_names_it():
    assert 'render_fg.sh' in (R / '.claude/agents/render-engineer.md').read_text()

def test_no_background_render_advice():
    bad = []
    for f in list((R / '.claude').rglob('*.md')) + list((R / 'channel').glob('*.md')):
        for n, l in enumerate(f.read_text(errors='ignore').splitlines(), 1):
            if 'render_video.py' in l and re.search(r'\bnohup\b|\bsetsid\b|&\s*$', l): bad.append(f'{f.relative_to(R)}:{n}')
    assert not bad, bad

if __name__ == '__main__':
    test_wrapper(); test_card_names_it(); test_no_background_render_advice(); print('render_fg test: all good')
