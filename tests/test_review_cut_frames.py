"""scripts/review.py cut_frames (19 Dec 2026): the launcher takes stills of the opening cut every 0.5 s and puts them on labelled sheets of 12,
so the reviewer (who has no shell) sees the whole cut. A 7-second test clip gives 14 stills on 2 sheets; a file that is not a video stops the launch."""
import importlib.util, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
sp = importlib.util.spec_from_file_location('review', ROOT / 'scripts/review.py'); rv = importlib.util.module_from_spec(sp); sp.loader.exec_module(rv)
fails = []
d = pathlib.Path(tempfile.mkdtemp()); clip = d / 'cut.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=duration=7:size=320x180:rate=30', '-pix_fmt', 'yuv420p', str(clip)], check=True, timeout=120)
sheets = rv.cut_frames(clip, d / 'frames')
stills = sorted((d / 'frames').glob('f_*.jpg'))
if len(stills) != 14: fails.append(f'a 7 s clip should give 14 stills at 0.5 s, got {len(stills)}')
if len(sheets) != 2 or not all(pathlib.Path(s).is_file() and 'cut_every_0.5s' in s for s in sheets): fails.append(f'14 stills should make 2 sheets of 12: {sheets}')
bad = d / 'not_a_video.mp4'; bad.write_text('x')
try: rv.cut_frames(bad, d / 'frames2'); fails.append('a file that is not a video must stop the launch')
except SystemExit: pass
if fails: print('cut frames test fails:'); [print('  ' + f) for f in fails]; sys.exit(1)
print('cut frames test: all good')
