#!/usr/bin/env python3
"""The three measurements every opening test must pass BEFORE Albert sees it (process audit rows 2 and 14, 14 Dec 2026):
pace (pipeline/qa/pace_check.py --opening: 25+ visible changes a minute, no 4 s stretch), loudness (-16 LUFS +/- 1,
ffmpeg ebur128) and a contact sheet of stills, one every second, to look at. render_video.py --opening calls this on
the opening it just made; scripts/pre_albert.py uses the same loudness function.

  python3 pipeline/qa/opening_check.py VIDEO [--sheet OUT.jpg]
Prints the three results; exit 1 if pace fails or the loudness is outside -16 +/- 1 (or cannot be measured)."""
import pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
TARGET, TOL = -16.0, 1.0


def loudness(path):
    """Integrated loudness in LUFS (ffmpeg ebur128, the last summary value), or None when the file has no audio."""
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, timeout=900).stderr
    m = re.findall(r'\bI:\s+(-?[\d.]+) LUFS', err)
    return float(m[-1]) if m else None


def contact_sheet(path, out, cols=6, width=320):
    """One JPEG with a still every second, each labelled with its second. Row by row, left to right."""
    out = pathlib.Path(out)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True, timeout=120).stdout)
    rows = -(-int(dur + .999) // cols)
    label = "drawtext=text='%{eif\\:t\\:d}s':x=6:y=6:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6"
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(path), '-vf', f'fps=1,scale={width}:-2,{label},tile={cols}x{rows}', '-frames:v', '1', '-q:v', '3', str(out)], capture_output=True, text=True, timeout=900)
    if r.returncode:        # no usable font: the same sheet without the labels
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(path), '-vf', f'fps=1,scale={width}:-2,tile={cols}x{rows}', '-frames:v', '1', '-q:v', '3', str(out)], check=True, timeout=900)
    return out


def main(video, sheet=None):
    sheet = sheet or pathlib.Path(video).with_name(pathlib.Path(video).stem + '-contact.jpg')
    p = subprocess.run([sys.executable, str(HERE / 'pace_check.py'), str(video), '--opening'], capture_output=True, text=True, timeout=900)
    print('\n'.join(x for x in (p.stdout.strip(), p.stderr.strip()) if x))
    lufs = loudness(video)
    loud_ok = lufs is not None and abs(lufs - TARGET) <= TOL
    print(f'LOUDNESS: {lufs} LUFS (target {TARGET:g} +/- {TOL:g}): ' + ('PASS' if loud_ok else 'FAIL'))
    contact_sheet(video, sheet)
    print(f'CONTACT SHEET (a still every second; look at every one): {sheet}')
    ok = p.returncode == 0 and loud_ok
    print('OPENING CHECK: ' + ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    sys.exit(main(a[0], a[a.index('--sheet') + 1] if '--sheet' in a else None))
