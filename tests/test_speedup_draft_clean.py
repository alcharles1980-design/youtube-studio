"""Speed-up items 3 and 4 (20 Dec 2026, PILOT_LESSONS 117 and 119): a draft has its own chunk keys and its own folder and film mode; the final stays 1080p;
media_prune.py clean deletes only what is verified on Hugging Face, never a chunk cache, a locked folder or an unverified file, and does nothing without --apply."""
import hashlib, json, os, pathlib, subprocess, sys, tempfile, time
R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'scripts')); sys.path.insert(0, str(R / 'pipeline/render/engine')); sys.path.insert(0, str(R / 'tests'))
import media_prune as mp, chunks
from test_chunks_key import paras, keys

def test_draft_chunk_keys_differ_and_default_unchanged():
    B, P = paras(); os.environ.pop('YS_DRAFT', None); k0 = keys(B, P)
    os.environ['YS_DRAFT'] = 'dsf'
    try: k1 = keys(B, P)
    finally: os.environ.pop('YS_DRAFT')
    assert all(a != b for a, b in zip(k0, k1)), 'a draft must never share a chunk key with the 1080p cache'
    assert keys(B, P) == k0

def test_render_video_wiring():
    s = (R / 'pipeline/render/engine/render_video.py').read_text()
    assert "'draft720'" in s and "YS_DRAFT" in s and 'draft-720p.mp4' in s and "draft=DRAFT" in s
    t = (R / 'pipeline/render/engine/render_tail.py').read_text(); i = t.index("if draft:\n        mux('draft-720p.mp4'")      # the draft stops BEFORE the 1080p master is written
    assert 'return 0' in t[i:t.index("mux('master-1080p.mp4'")] and i < t.index("mux('master-1080p.mp4'") and 'if DRAFT: sys.exit(rc)' in s
    assert 'scale=1280' in (R / 'pipeline/render/engine/shoot.py').read_text() and 'device_scale_factor' in (R / 'pipeline/render/engine/shoot.py').read_text()
    r = subprocess.run([sys.executable, str(R / 'pipeline/render/engine/shoot.py'), 'p.html', 'o.mp4', '--draft', 'bogus'], capture_output=True, text=True)
    assert r.returncode != 0 and 'dsf' in (r.stderr + r.stdout)

def test_draft_refuses_opening_and_stills():
    for flag in ('--opening', '--stills'):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(R / 'pipeline/render/engine/render_video.py'), str(R / 'content/_template'), d, '--draft', flag], capture_output=True, text=True)
            assert r.returncode != 0 and '--draft is for the full render only' in r.stderr, r.stderr[-200:]

def mkfile(p, data):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data); return p

def test_clean_only_verified():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); W = d / 'WORK'
        good = mkfile(W / 'full_v3/master-1080p.mp4', b'good' * 100); odd = mkfile(W / 'full_v3/upload-1080p.mp4', b'not uploaded' * 50)
        wrong = mkfile(W / 'full_v3/phone-720p.mp4', b'x' * 400)                     # same size as the listed file, other bytes
        chunk = mkfile(W / 'full_v3/chunks/aaa.mp4', b'good' * 100)                  # identical bytes to a verified file: still never touched
        live = mkfile(W / 'running/master-1080p.mp4', b'good' * 100); (W / 'running/.render.lock').write_text(json.dumps(dict(pid=os.getpid())))
        prev = mkfile(W / 'opening-test.mp4', b'prev' * 10)
        p_old = mkfile(W / 'pictures_review_r3/map.md', b'old'); p_new = mkfile(W / 'pictures_review_r4/map.md', b'new'); p_old2 = mkfile(W / 'pictures_review_r2/a.jpg', b'zz')
        idx = {hashlib.sha256(b'good' * 100).hexdigest(): [('repo', 'videos/v/final/master-1080p.mp4', 400)],
               hashlib.sha256(b'prev' * 10).hexdigest(): [('repo', 'videos/v/previews/opening-v1.mp4', 40)],
               hashlib.sha256(b'old').hexdigest(): [('repo', 'videos/v/packs/map.md', 3)], hashlib.sha256(b'q' * 400).hexdigest(): [('repo', 'videos/v/final/phone.mp4', 400)]}
        onhf = {'videos/v/final/master-1080p.mp4': 400, 'videos/v/previews/opening-v1.mp4': 40, 'videos/v/packs/map.md': 3}
        hf = lambda repo, paths: {p: onhf[p] for p in paths if p in onhf}
        out = []
        total, n = mp.clean(W, apply=False, idx=idx, hf=hf, out=out.append)
        assert good.exists() and prev.exists() and p_old.exists(), 'a dry run deletes nothing'
        assert n == 3 and total == 400 + 40 + 3, (n, total, out)                    # master, preview, pictures_review_r3 (all its files verified)
        total, n = mp.clean(W, apply=True, idx=idx, hf=hf, out=out.append)
        assert not good.exists() and not prev.exists() and not p_old.parent.exists()
        for f in (odd, wrong, chunk, live, p_new, p_old2): assert f.exists(), f'{f.name} must be kept'
        # Hugging Face does not hold it (listed but missing or smaller): kept
        again = mkfile(W / 'full_v4/master-1080p.mp4', b'good' * 100)
        t, n = mp.clean(W, apply=True, idx=idx, hf=lambda repo, paths: {}, out=out.append); assert n == 0 and again.exists()

def test_hooks_named():
    assert 'media_prune.py clean' in (R / 'pipeline/render/engine/diskcheck.py').read_text()
    assert 'media_prune' in (R / 'scripts/deliver.py').read_text()
    r = subprocess.run([sys.executable, str(R / 'scripts/media_prune.py'), 'clean', '--root', '/nonexistent'], capture_output=True, text=True)
    assert r.returncode == 0 and 'dry run' in r.stdout

if __name__ == '__main__':
    import pytest; sys.exit(pytest.main([__file__, '-q']))
