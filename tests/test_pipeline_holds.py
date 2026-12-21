"""P27 number holds (14 Dec 2026): a number stretch cut after 1.3 s must FAIL, one held 3 s must PASS; a hook that shows digits and declares
no NUMBER_HOLDS must FAIL; pace_check --scenes lists the scenes. Synthetic 160x90 clips from ffmpeg lavfi, no network.
Run: python3 tests/test_pipeline_holds.py"""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def expect(c, m):
    if not c: fails.append(m)
def clip(path, colors, secs):
    """A clip of solid colours, each shown `secs[i]` seconds (hard cuts)."""
    inputs = []; fl = ''
    for i, (c, d) in enumerate(zip(colors, secs)): inputs += ['-f', 'lavfi', '-i', f'color=c={c}:s=160x90:r=15:d={d}']; fl += f'[{i}:v]'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fl + f'concat=n={len(colors)}:v=1:a=0[v]', '-map', '[v]', '-pix_fmt', 'yuv420p', str(path)], check=True, timeout=120)
def video_dir(d, holds_src, lines_text='It sold 31 times more.'):
    v = d / 'v'; (v / 'visuals').mkdir(parents=True, exist_ok=True); (v / 'voice').mkdir(exist_ok=True)
    (v / 'visuals/hook_page.py').write_text(holds_src); (v / 'voice/lines.json').write_text(json.dumps([dict(p=0, s=0, sec='Hook', text=lines_text, say='x')]))
    return v
def holds(video, vdir):
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/opening_check.py'), str(video), '--holds-only', '--video-dir', str(vdir)], capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout + p.stderr
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    fast = d / 'fast.mp4'; slow = d / 'slow.mp4'
    clip(fast, ['red', 'blue', 'green', 'white', 'black'], [1.0, 1.3, 1.3, 1.3, 1.0])     # the number stretch 1.0-5.6 s is cut every 1.3 s
    clip(slow, ['red', 'blue', 'green'], [1.0, 3.0, 1.0])                                  # one picture 1.0-4.0 s
    v = video_dir(d, "NUMBER_HOLDS = [(1.0, 5.6, 'the number')]\n")
    rc, out = holds(fast, v); expect(rc == 1 and 'full scene change' in out, f'a number stretch cut every 1.3 s did not FAIL:\n{out}')
    v = video_dir(d, "NUMBER_HOLDS = [(1.0, 4.0, 'the number')]\n")
    rc, out = holds(slow, v); expect(rc == 0 and 'PASS' in out, f'a number held 3 s did not PASS:\n{out}')
    v = video_dir(d, "NUMBER_HOLDS = [(1.0, 2.8, 'too short')]\n")
    rc, out = holds(slow, v); expect(rc == 1 and 'under 2.5' in out, f'a hold declared shorter than 2.5 s did not FAIL:\n{out}')
    v = video_dir(d, "x = 1\n")
    rc, out = holds(slow, v); expect(rc == 1 and 'declares no NUMBER_HOLDS' in out, f'a hook with digits and no declaration did not FAIL:\n{out}')
    v = video_dir(d, "NUMBER_HOLDS = []\n")
    rc, out = holds(slow, v); expect(rc == 1 and 'declares no NUMBER_HOLDS' in out, f'an empty declaration on a hook with digits did not FAIL:\n{out}')
    v = video_dir(d, "x = 1\n", 'It never rose at all.')
    rc, out = holds(slow, v); expect(rc == 0, f'a hook with no digits and no holds should pass:\n{out}')
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(slow), '--scenes'], capture_output=True, text=True, timeout=300)
    expect(p.returncode == 0 and p.stdout.count('scene ') == 3 and '3.00 s' in p.stdout, f'pace_check --scenes output wrong:\n{p.stdout}{p.stderr}')
print('\n'.join(fails) if fails else 'number holds test: all good'); sys.exit(1 if fails else 0)
