"""Tests for the opening-test measurements and the sfx re-level (process audit rows 2, 14; 14 Dec 2026). Run: python3 tests/test_opening_check.py
Makes 12 s synthetic videos (160x90, flat colour sources) with ffmpeg: a colour cut every 1.5 s and a loudness of -16 LUFS must pass; cuts every 8 s must fail the pace;
-25 LUFS must fail the loudness; a contact sheet of one still a second must be written; sfx.mix must end at -16 LUFS +/- 0.5.
Without pipeline/qa/opening_check.py and sfx.normalise this file fails on import."""
import pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/audio'))
import opening_check as oc, sfx
import numpy as np, soundfile as sf

fails = []
def ff(*a): subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *map(str, a)], check=True, timeout=120)
def video(path, every, lufs):
    geq = f"geq=r='mod(floor(T/{every})*97,256)':g='mod(floor(T/{every})*53+80,256)':b='mod(floor(T/{every})*29,256)'"
    raw = pathlib.Path(str(path) + '.raw.wav'); ff('-f', 'lavfi', '-i', 'sine=f=300:d=12', '-ar', 48000, raw)
    gain = lufs - oc.loudness(raw)                                       # calibrate the tone to the loudness wanted
    ff('-f', 'lavfi', '-i', 'color=c=gray:s=160x90:r=15:d=12', '-i', raw, '-vf', geq, '-af', f'volume={gain}dB', '-shortest', '-c:a', 'aac', path)

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    good, slow, quiet = d / 'good.mp4', d / 'slow.mp4', d / 'quiet.mp4'
    video(good, 1.5, -16.0); video(slow, 8, -16.0); video(quiet, 1.5, -25.0)
    for name, vid, want in (('fast and at -16', good, 0), ('slow cuts', slow, 1), ('quiet', quiet, 1)):
        sheet = d / f'{name[:4]}.jpg'
        got = oc.main(vid, sheet)
        if got != want: fails.append(f'opening_check on {name}: exit {got}, wanted {want}')
        if not sheet.exists() or sheet.stat().st_size < 5000: fails.append(f'no contact sheet for {name}')
    # sfx: a quiet voice with two effects comes out at -16 LUFS, and the plain sum does not
    sr = sfx.SR; t = np.arange(sr * 12) / sr
    voice = (np.sin(2 * np.pi * 220 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t)) * 0.12)
    sf.write(d / 'v.wav', np.stack([voice, voice], 1), sr)
    ev = [{'t': 2.0, 'k': 'hit'}, {'t': 6.0, 'k': 'whoosh'}]
    sfx.mix(ev, d / 'v.wav', d / 'raw.wav', norm=False); sfx.mix(ev, d / 'v.wav', d / 'norm.wav')
    raw, nrm = oc.loudness(d / 'raw.wav'), oc.loudness(d / 'norm.wav')
    print(f'sfx.mix: plain sum {raw} LUFS, normalised {nrm} LUFS')
    if abs(nrm + 16) > 0.5: fails.append(f'sfx.mix ends at {nrm} LUFS, not -16')
    if abs(raw + 16) <= 0.5: fails.append('the test voice is already at -16: it cannot show the re-level')
    # a hook page with BOTH a 3-field and a 4-field hold, through the same path the command line uses (join 12, 15 Dec 2026: the 4-field entry crashed check_holds)
    cut3 = d / 'cut3.mp4'; video(cut3, 3, -16.0)                          # a full colour cut at 3, 6, 9 s
    vd = d / 'vid'; (vd / 'visuals').mkdir(parents=True)
    (vd / 'visuals/hook_page.py').write_text("NUMBER_HOLDS = [(0.2, 5.0, 'a', {'same_figure': 'TEST ONLY same figure big'}), (6.1, 8.9, 'b')]\n")
    ok, lines = oc.check_holds(cut3, vd)
    if not ok or not any('NOTE' in l and 'TEST ONLY same figure big' in l for l in lines): fails.append(f'a mixed 3- and 4-field NUMBER_HOLDS list did not give PASS plus a NOTE: {lines}')
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/opening_check.py'), str(cut3), '--holds-only', '--video-dir', str(vd)], capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or 'Traceback' in r.stderr or 'NOTE' not in r.stdout: fails.append(f'the command line with a 4-field hold failed: {r.stdout}{r.stderr[-300:]}')
print('\n'.join(fails) if fails else 'opening_check and sfx tests: all good')
sys.exit(1 if fails else 0)
