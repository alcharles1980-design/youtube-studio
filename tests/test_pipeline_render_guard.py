"""Stopping and re-running a render safely (PILOT_LESSONS 70; 16 Dec 2026). On video 2's full cut only render_video.py was killed; its
children kept writing, a second run wrote the same chunk files and two chunks broke (one with zero frames passed a duration test).
Checks: a second render on the same work folder refuses while the pid in WORK/.render.lock runs (a fake running pid: a sleep);
a stale lock is cleared; render_video.py --stop ends the whole tree under the locked pid and clears the lock; chunks.film_chunk films
to a temp name unique to the process and caches only a chunk with exactly n frames; fit() refuses a 0-frame cache file.
No browser, no network. Run: python3 tests/test_pipeline_render_guard.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import json, os, pathlib, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENG = ROOT / 'pipeline/render/engine'
sys.path.insert(0, str(ENG))
import render_lock, chunks
fails = []
def expect(c, m):
    if not c: fails.append(m)
def write_lock(work, pid): (work / '.render.lock').write_text(json.dumps(dict(pid=pid, pgid=pid, started='test')))

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); work = d / 'work'; work.mkdir(); video = d / 'video'; video.mkdir()
    # 1. a live lock: render_video.py refuses before it builds anything
    sl = subprocess.Popen(['sleep', '60'])
    try:
        write_lock(work, sl.pid)
        p = subprocess.run([sys.executable, str(ENG / 'render_video.py'), str(video), str(work)], capture_output=True, text=True, timeout=60)
        expect(p.returncode != 0 and 'another render is running' in p.stderr and str(sl.pid) in p.stderr and '--stop' in p.stderr,
               f'a second render on a locked work folder did not refuse:\n{p.stdout}{p.stderr}')
        expect(not (work / 'hook.html').exists(), 'the refused render still built pages')
        expect(json.loads((work / '.render.lock').read_text())['pid'] == sl.pid, 'the refused render overwrote the running render\'s lock')
    finally:
        sl.kill(); sl.wait()
    # 2. a stale lock (that pid is gone) is cleared and taken
    write_lock(work, sl.pid)
    code = f'import sys; sys.path.insert(0, {str(ENG)!r}); import render_lock, json; l = render_lock.acquire({str(work)!r}); print("PID", l["pid"])'
    p = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=60)
    expect(p.returncode == 0 and 'stale lock' in p.stdout and 'PID' in p.stdout, f'a stale lock was not cleared:\n{p.stdout}{p.stderr}')
    # 3. --stop ends the render and everything below it (a child and a grandchild), then clears the lock
    tree = subprocess.Popen(['bash', '-c', 'sleep 120 & bash -c "sleep 120" & wait'])
    time.sleep(0.5)
    below = render_lock.descendants(tree.pid)
    expect(len(below) >= 2, f'descendants() did not find the children of the fake render: {below}')
    write_lock(work, tree.pid)
    p = subprocess.run([sys.executable, str(ENG / 'render_video.py'), '--stop', str(work)], capture_output=True, text=True, timeout=60)
    tree.wait(timeout=10)
    time.sleep(0.3)
    expect(p.returncode == 0 and not any(render_lock.alive(x) for x in below), f'--stop left children running: {[x for x in below if render_lock.alive(x)]}\n{p.stdout}{p.stderr}')
    expect(not (work / '.render.lock').exists(), '--stop did not clear the lock')
    # 4. film_chunk: a unique temp name per process, and only an exact frame count is cached
    cache = d / 'chunks'; cache.mkdir(); c = dict(i=3, key='k' * 20, a=0, z=30, n=30); seen = []
    def shoot(page, out, a, z): seen.append(str(out)); pathlib.Path(out).write_bytes(b'x')
    try: chunks.film_chunk('page.html', cache, c, shoot=shoot, count=lambda f: 0, check=lambda f: None); ok = False
    except RuntimeError as e: ok = 'filmed 0 frames' in str(e)
    expect(ok, 'a chunk with 0 frames was not refused')
    expect(not (cache / f"{c['key']}.mp4").exists() and not list(cache.glob('*.part.mp4')), f'a refused chunk left files: {list(cache.iterdir())}')
    expect(seen and str(os.getpid()) in pathlib.Path(seen[0]).name and pathlib.Path(seen[0]).name != f"{c['key']}.mp4", f'the chunk was not filmed to a temp name unique to the process: {seen}')
    f = chunks.film_chunk('page.html', cache, c, shoot=shoot, count=lambda f: 30, check=lambda f: None)
    expect(f == cache / f"{c['key']}.mp4" and f.exists(), 'a chunk with the right frame count was not cached under its key')
    # 5. fit() refuses (and deletes) a cached chunk with 0 frames instead of padding nothing into a paragraph
    bad = cache / 'broken.mp4'; bad.write_bytes(b'')
    try: chunks.fit(bad, 30, d / 'fit.mp4'); ok = False
    except RuntimeError: ok = True
    expect(ok and not bad.exists(), 'fit() accepted a 0-frame cache file')
print('\n'.join(fails) if fails else 'render guard test: all good'); sys.exit(1 if fails else 0)
