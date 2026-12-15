#!/usr/bin/env python3
"""The gate before anything reaches Albert (added 14 Dec 2026, after the NVIDIA opening tests v1 and v2 reached him with
faults our own checks should have caught: a date said twice, a bar off the screen, -13.4 LUFS, 3 visible changes in 25 s).

  python3 scripts/pre_albert.py content/<folder> --opening WORK/opening-test.mp4
  python3 scripts/pre_albert.py content/<folder> --render WORK/final.mp4

Runs, in order, and stops the send on any FAIL:
  1. freshness: script.md must not be newer than voice/lines.json, voice/sentences.json, visuals/spec.py, the video file
     (stale files were reviewed as current on 14 Dec 2026);
  2. ai_tells.py: the KNOWN-WRONG list empty (repeated dates F29 and every other known-wrong wording);
  3. contract_check.py (full): 0 FAIL;
  4. pace_check.py on the video: opening 25+ visible changes a minute, no 4 s stretch; full render 15+, no 8 s stretch (P26);
  5. loudness of the video: -16 LUFS +/- 1 (BENCHMARK: -17 to -12 allowed for the full render, aim -16).
What no script can judge is listed at the end: the showrunner looks at stills every 1-2 s and listens before sending.
Exit 0 only when every check passes.
"""
import os, re, subprocess, sys

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

def main():
    a = sys.argv[1:]
    if not a or ('--opening' not in a and '--render' not in a):
        sys.exit(__doc__)
    folder = a[0]
    mode = '--opening' if '--opening' in a else '--render'
    video = a[a.index(mode) + 1]
    bad = []
    # 1. freshness
    script = os.path.join(folder, 'script.md')
    st = os.path.getmtime(script)
    for f in ['voice/lines.json', 'voice/sentences.json', 'visuals/spec.py', video]:
        path = f if os.path.isabs(f) else os.path.join(folder, f)
        if not os.path.exists(path):
            bad.append(f'FRESH: {f} missing'); continue
        if os.path.getmtime(path) + 1 < st:
            bad.append(f'FRESH: {f} is older than script.md (rebuild it from the current script)')
    # 2. known-wrong wordings
    code, out = run([sys.executable, 'pipeline/qa/ai_tells.py', script])
    kw = out.split('KNOWN-WRONG')[1].split('\n\n')[0] if 'KNOWN-WRONG' in out else ''
    if re.search(r'^\s+\[', kw, re.M):
        bad.append('WORDING: ai_tells KNOWN-WRONG list is not empty')
    # 3. contract check
    code, out = run([sys.executable, 'pipeline/qa/contract_check.py', folder])
    last = out.strip().splitlines()[-1] if out.strip() else ''
    if not last.startswith('0 FAIL'):
        bad.append(f'CONTRACT: {last}')
    # 4. pace
    cmd = [sys.executable, 'pipeline/qa/pace_check.py', video] + (['--opening'] if mode == '--opening' else [])
    code, out = run(cmd)
    print(out.strip())
    if code: bad.append('PACE: FAIL (see above)')
    # 5. loudness
    code, out = run(['ffmpeg', '-hide_banner', '-i', video, '-af', 'ebur128', '-f', 'null', '-'])
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', out)
    if not m:
        bad.append('LOUDNESS: not measured')
    else:
        lufs = float(m[-1]); print(f'loudness {lufs} LUFS')
        if abs(lufs + 16) > 1: bad.append(f'LOUDNESS: {lufs} LUFS (aim -16 +/- 1)')
    print()
    for b in bad: print('FAIL', b)
    print('Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,')
    print('nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).')
    print('PRE-ALBERT: PASS' if not bad else 'PRE-ALBERT: FAIL - do not send')
    sys.exit(0 if not bad else 1)

if __name__ == '__main__':
    main()
