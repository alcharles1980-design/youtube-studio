"""(PILOT_LESSONS 110, 20 Dec 2026: also the stricter count, a small card added to an unchanged frame does not count.)
pace_check gives the same answer for the same page at any frame rate or size (19 Dec 2026, SpaceX: 6.2 a minute at 1080p/30 vs 14.6 at 320 px/5 fps).
Builds a synthetic page: hard cuts every 6 s plus a slow 'bar growing' build in each scene, at 30 fps/640 px and at 5 fps/320 px.
Also tests the disk preflight and the pack's map.md header. Run: python3 tests/test_pace_invariant.py"""
import pathlib, subprocess, sys, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import pace_check, diskcheck

def make(path, fps, w, secs=30):
    # three 'pages' of 10 s: a flat colour with a bar growing across the whole 10 s (a slow build), hard cut between pages
    h = w * 9 // 16
    vf = (f"color=c=0xe8e4d8:s={w}x{h}:r={fps}:d=10[a];color=c=0x203040:s={w}x{h}:r={fps}:d=10[b];color=c=0xd8e8e0:s={w}x{h}:r={fps}:d=10[c];"
          f"[a][b][c]concat=n=3:v=1:a=0,drawbox=x=0:y=ih*0.4:w=iw*0.5*mod(t\\,10)/10:h=ih*0.2:color=red:t=fill:replace=0[o]")
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-filter_complex', vf, '-map', '[o]', '-pix_fmt', 'yuv420p', '-t', str(secs), str(path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-300:]

def test_same_answer_any_rate_and_size():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); res = []
        for fps, w in ((30, 640), (5, 320), (12, 480)):
            f = d / f'v{fps}.mp4'; make(f, fps, w)
            t = pace_check.scene_times(str(f), 0, 30)
            res.append(len(t))
        assert len(set(res)) == 1, f'changes differ by frame rate / size: {res}'
        assert res[0] >= 2, res      # the two hard cuts are always seen

def test_slow_build_counts_the_same():
    """the old per-frame score missed a build at 30 fps that it saw at 5 fps; now both agree on whether it is seen"""
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); res = []
        for fps in (30, 5):
            f = d / f'v{fps}.mp4'; make(f, fps, 480)
            res.append(len(pace_check.scene_times(str(f), 0, 30, 0.01, min_move=0)))
        assert res[0] == res[1], res

def test_small_card_does_not_count():
    """PILOT_LESSONS 110: a page with a small card appearing every 2 s on an unchanged frame is 0 changes; a full cut every 10 s still counts; --all-changes keeps the old count."""
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / 'cards.mp4'; w, h = 480, 270
        cards = ''.join(f",drawbox=x=20+{i * 110}:y=60:w=100:h=100:color=red:t=fill:enable='gte(t,{2 + i * 2})'" for i in range(4))      # four small cards (about 8% of the frame each)
        vf = f"color=c=0xe8e4d8:s={w}x{h}:r=10:d=10[a];color=c=0x203040:s={w}x{h}:r=10:d=10[b];[a][b]concat=n=2:v=1:a=0{cards}[o]"
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-filter_complex', vf, '-map', '[o]', '-pix_fmt', 'yuv420p', '-t', '20', str(f)], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-300:]
        old = pace_check.scene_times(str(f), 0, 20, min_move=0); new = pace_check.scene_times(str(f), 0, 20)
        assert len(old) >= 4, f'the small cards should be seen by the old count: {old}'
        assert len(new) == 1 and 9 < new[0] < 11, f'only the full cut at 10 s counts: {new}'
        p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(f)], capture_output=True, text=True)
        assert '1 visible changes' in p.stdout, p.stdout[:200]
        q = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(f), '--all-changes'], capture_output=True, text=True)
        assert f'{len(old)} visible changes (ALL' in q.stdout, q.stdout[:200]

def test_summarise():
    out = '234 visible changes in 890.6 s = 15.8 a minute (target 15+)\nlongest stretch without a change: 18.0 s (target <= 8 s)\n  SLOW: 8.4 s from 29.4 s\n  SLOW: 18.0 s from 807.2 s\nPACE: FAIL\n'
    r = pace_check.summarise(out, 1)
    assert r['fail'] and '15.8' in r['head'] and '18.0 s from 807.2 s' in r['slow'] and '2 stretches' in r['slow'], r

def test_disk_preflight():
    assert diskcheck.preflight('.', 'T', min_gb=0.001) > 0
    try: diskcheck.preflight('.', 'T', min_gb=1e9); raise AssertionError('should refuse')
    except SystemExit as e: assert 'free' in str(e) and 'largest in' in str(e), str(e)[:300]

def test_the_pace_band_is_his():
    # PILOT_LESSONS 91 (a target of 15 let a slow video pass); Albert, 20 Dec 2026 04:46 ET: "Yes raise the minimum to 30 / And tighten the 8 second limit down to 5"
    import json
    b = json.loads((ROOT / 'pipeline/qa/pace_targets.json').read_text())['body']
    assert b['min_changes_per_minute'] >= 30 and b['max_gap_s'] <= 5.0, f'the body pace band was loosened: {b}'

if __name__ == '__main__':
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f): f(); print('ok', n)
    print('PASS')
