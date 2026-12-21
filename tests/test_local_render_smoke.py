"""Review 7 rows 1 and 3 (21 Dec 2026): the local render's real code runs. A real hook page (Buffett) is built by its own hook_page.py and FILMED by shoot.py
for a few frames and one still (before: ReferenceError preloadFor, every hook film died); the hook key follows its pictures, fonts and noise."""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')
import subprocess, sys, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent; ENG = ROOT / 'pipeline/render/engine'
sys.path.insert(0, str(ENG)); import fingerprint, fonts
VIDEO = ROOT / 'content/2026-12-12-buffett-real-engine'

def _hook_work():
    w = pathlib.Path(_tf.mkdtemp(prefix='hooksmoke')); fonts.install(w)
    r = subprocess.run([sys.executable, str(VIDEO / 'visuals/hook_page.py'), str(VIDEO), str(w)], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-400:]
    return w

def test_every_hook_page_film_runs():
    py = fingerprint.render_python()
    if not py: print('skip: no render python (bash scripts/setup_render_env.sh)'); return
    w = _hook_work()
    try:
        r = subprocess.run([py, str(ENG / 'shoot.py'), str(w / 'hook.html'), str(w / 'h.mp4'), '--range', '0', '3'], capture_output=True, text=True)
        assert r.returncode == 0 and (w / 'h.mp4').exists(), 'hook film: ' + r.stderr[-500:]
        n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', str(w / 'h.mp4')], capture_output=True, text=True).stdout.strip()
        assert n == '3', n
        r = subprocess.run([py, str(ENG / 'shoot.py'), str(w / 'hook.html'), str(w / 'st'), '--stills', '2'], capture_output=True, text=True)
        assert r.returncode == 0 and list((w / 'st').glob('still_*.jpg')), 'hook still: ' + r.stderr[-500:]
    finally: shutil.rmtree(w, ignore_errors=True)

def test_hook_key_follows_its_inputs():
    w = _hook_work()
    try:
        k0 = fingerprint.hook_fingerprint(w); assert k0 == fingerprint.hook_fingerprint(w)
        pic = sorted(w.glob('bg/*.jpg'))[0]; named = [n for n in __import__('re').findall(r'bg/(\w+\.jpg)', (w / 'hook.html').read_text()) if (w / 'bg' / n).exists()][0]
        (w / 'bg' / named).write_bytes((w / 'bg' / named).read_bytes() + b'x'); k1 = fingerprint.hook_fingerprint(w); assert k1 != k0, 'a changed hook picture must re-film the hook'
        (w / 'noise.png').write_bytes(b'other'); assert fingerprint.hook_fingerprint(w) != k1, 'noise.png is an input'
        f = next((w / 'fonts').glob('*.ttf'), None) or next((w / 'fonts').glob('*'))
        k2 = fingerprint.hook_fingerprint(w); f.write_bytes(f.read_bytes() + b'x'); assert fingerprint.hook_fingerprint(w) != k2, 'a font is an input'
    finally: shutil.rmtree(w, ignore_errors=True)

if __name__ == '__main__':
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'local render smoke test: all good'); sys.exit(1 if fails else 0)
