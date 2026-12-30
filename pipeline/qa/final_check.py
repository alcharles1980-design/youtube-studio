"""Final-file check: run on every rendered video before Albert sees it (gate 10b in channel/QUALITY_STANDARD.md).
One ffmpeg pass over the finished file (picture decoded at reduced size, so it takes a few minutes), modelled on the
open-source vidlint and qc-video checks (ideas only; nothing of theirs is installed). It finds what a viewer notices
in the file itself, not in the script:
  - HELD PICTURE while the voice goes on: nothing new on screen for 5 s or more (only the slow camera drift), measured as
    the change over 1 s on a 64x36 grey copy, word pulses smoothed out. HIGH when the hold runs into a chapter start
    (the v5 10:16-10:21 hold before 'What the researchers found' is the worked example, notes M19 / P20 / P21)
  - FROZEN PICTURE while the voice goes on (freezedetect: not even the camera moves)
  - BLACK frames (blackdetect) outside the very start and end
  - DEAD AIR: silence longer than the allowed pause (silencedetect)
  - LOUDNESS (integrated LUFS, true peak) and CLIPPING (astats)
  - FORMAT: duration, size, frame rate, audio/video length mismatch, audio sample rate
usage: python pipeline/qa/final_check.py VIDEO.mp4 [OUT_PREFIX] [--expect-fps 30] [--expect-size 1920x1080] [--meta metadata.json]
  --advice-after-first  only the first --chapters time (the hook's end) can make a HIGH; a hold into a later one is MEDIUM advice (a scene film)
  --meta  the video's metadata.json: its chapter times raise a hold that runs into a chapter start to HIGH
  --chapters WORK/chapters.json (seconds; render_video.py writes it from the page): wins over --meta, which can be stale
Writes OUT_PREFIX.json and OUT_PREFIX.md (default: next to the video). Exit 1 when anything CRITICAL or HIGH is found.
Thresholds are calibrated on v5 (13 Dec 2026): it must flag 10:15-10:21 and little else."""
import json, re, subprocess, sys, pathlib
import numpy as np

FREEZE_NOISE = 0.0015      # picture difference below this counts as 'not moving' (on the 480-wide copy)
FREEZE_MIN = 4.0           # seconds of still picture before it is reported
VOICE_SHARE = 0.5          # ...while the voice is on for at least half that time
BLACK_MIN = 0.4            # seconds of black outside the first/last second
SILENCE_DB, SILENCE_MIN = -45, 2.0   # dead air: quieter than -45 dB for 2 s or more
LUFS_RANGE = (-17.0, -12.0)          # YouTube normalises to about -14 LUFS
TRUE_PEAK_MAX = -1.0                 # dBTP
AV_MISMATCH = 0.25                   # seconds
HOLD_CHANGE, HOLD_MIN = 1.5, 5.0     # (LOW 5-8 s, MEDIUM 8 s+, HIGH into a chapter) mean grey change over 1 s (0-255) below which nothing new is happening; seconds
HOLD_SEAM = 1.5                      # a hold ending within this many seconds of a chapter start is HIGH
SEV = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
END_SKIP = 30.0                      # the end card is meant to hold: ignore the last 30 s for holds


def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', f], capture_output=True, text=True, timeout=300)
    if r.returncode != 0: raise SystemExit(f'FINAL CHECK: ffprobe could not read {f}: {r.stderr.strip()[:200]}')
    return json.loads(r.stdout)


def mmss(t):
    t = max(0.0, t); return f'{int(t // 60)}:{t % 60:04.1f}'


def overlap(a0, a1, spans):
    return sum(max(0.0, min(a1, b1) - max(a0, b0)) for b0, b1 in spans)


def run(video, expect_fps=30.0, expect_size='1920x1080', chapters=(), advice=()):
    info = probe(video)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    dur = float(info['format']['duration'])
    flt = (f'[0:v]split[v1][v2];[v2]fps=5,scale=64:36,format=gray[g];[v1]scale=480:-2,blackdetect=d={BLACK_MIN}:pix_th=0.08,freezedetect=n={FREEZE_NOISE}:d={FREEZE_MIN}[vo];'
           f'[0:a]silencedetect=n={SILENCE_DB}dB:d=0.35,astats=metadata=0:reset=0,ebur128=peak=true[ao]')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-filter_complex', flt, '-map', '[vo]', '-map', '[ao]',
                        '-f', 'null', '-', '-map', '[g]', '-f', 'rawvideo', 'pipe:1'], capture_output=True, timeout=3600)
    log = r.stderr.decode(errors='replace')
    g5 = np.frombuffer(r.stdout, np.uint8).reshape(-1, 36, 64).astype(np.float32)
    # Fail closed (review 05 #18): an ffmpeg that stopped part-way gives short or empty arrays, no findings, and a false PASS.
    if r.returncode != 0 or len(g5) / 5 < 0.9 * dur:
        raise SystemExit(f'FINAL CHECK: ffmpeg could not read all of {video} (exit {r.returncode}, {len(g5) / 5:.0f} s of picture decoded of {dur:.0f} s): the file is damaged or incomplete; render it again. Last lines: ' + ' | '.join(log.strip().splitlines()[-2:])[:300])
    ch = np.abs(g5[5:] - g5[:-5]).mean((1, 2))                         # change over the last 1 s, 5 samples a second
    ch = np.array([np.median(ch[max(0, i - 2):i + 3]) for i in range(len(ch))])   # word pulses (0.6 s) smoothed out
    ct = np.arange(len(ch)) / 5 + 1.0
    num = lambda pat: [float(x) for x in re.findall(pat, log)]
    fs, fe = num(r'freeze_start: ([\d.]+)'), num(r'freeze_end: ([\d.]+)')
    freezes = list(zip(fs, fe + [dur] * (len(fs) - len(fe))))
    blacks = [(float(x), float(y)) for x, y in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', log)]
    ss, se = num(r'silence_start: (-?[\d.]+)'), num(r'silence_end: ([\d.]+)')
    sil = list(zip(ss, se + [dur] * (len(ss) - len(se))))
    summ = log[log.rfind('Summary:'):]
    g = lambda pat, txt=summ: (float(m.group(1)) if (m := re.search(pat, txt)) else None)
    lufs, tp, lra = g(r'I:\s+(-?[\d.]+) LUFS'), g(r'Peak:\s+(-?[\d.]+) dBFS'), g(r'LRA:\s+([\d.]+) LU')
    clipped = sum(int(float(x)) for x in re.findall(r'Number of clipped samples: ([\d.]+)', log)) if 'clipped samples' in log else None
    peak_db = max((float(x) for x in re.findall(r'Peak level dB: (-?[\d.inf]+)', log) if x not in ('-inf', 'inf')), default=None)

    items = []
    def add(level, kind, t0, t1, what, fix):
        items.append(dict(level=level, kind=kind, t0=round(t0, 2), t1=round(t1, 2), at=f'{mmss(t0)}-{mmss(t1)}', what=what, fix=fix))

    quiet = [(max(0.0, x0), x1) for x0, x1 in sil]
    holds, s0 = [], None
    for i, low in enumerate(list(ch < HOLD_CHANGE) + [False]):
        if low and s0 is None: s0 = i
        elif not low and s0 is not None:
            x0, x1 = ct[s0] - 1.0, ct[i - 1]                              # the hold began a second before the first low reading
            if x1 - x0 >= HOLD_MIN and x1 < dur - END_SKIP: holds.append((float(x0), float(x1)))
            s0 = None
    for x0, x1 in holds:
        span = x1 - x0; talk = span - overlap(x0, x1, quiet)
        if talk / span < VOICE_SHARE: continue
        seam = next((c for c in chapters if -1.0 <= c - x1 <= HOLD_SEAM), None)
        frz = overlap(x0, x1, freezes) >= 3.0
        if seam is not None and seam in advice:      # a scene film's chapter break (scene_seams.py): told, never blocking
            add('MEDIUM', 'HELD PICTURE INTO CHAPTER', x0, x1, f'nothing new on screen for {span:.1f} s, then the chapter at {mmss(seam)} starts (advice on a scene film: it blocks nothing)',
                'add a picture, or a part that arrives on a later word, in visuals/SCENES.yaml')
        elif seam is not None:
            add('HIGH', 'HELD PICTURE INTO CHAPTER', x0, x1, f'nothing new on screen for {span:.1f} s, then the chapter at {mmss(seam)} starts',
                'end the chapter on a new picture or a closing card that lands on the last words, then a clean cut (P20, P21, M19)')
        else:
            add('MEDIUM' if span >= 8 else 'LOW', 'HELD PICTURE', x0, x1,
                f"nothing new on screen for {span:.1f} s ({'the camera stops too' if frz else 'camera drift only'}) while the voice talks",
                'add an overlay or picture change on that sentence, or confirm the hold is meant (P20)')
    for x0, x1 in freezes:
        if any(overlap(x0, x1, [h]) >= 0.8 * (x1 - x0) for h in holds): continue   # already reported as a held picture
        span = x1 - x0; talk = span - overlap(x0, x1, quiet)
        if talk / span >= VOICE_SHARE:
            add('HIGH' if span >= 6 else 'MEDIUM', 'FROZEN PICTURE', x0, x1,
                f'picture does not move for {span:.1f} s while the voice talks {talk:.1f} s of it',
                'give the sentence a new overlay, camera move or picture change (rule P20); check the map from stills_prep.py')
        elif x0 > 1 and x1 < dur - 1:
            add('LOW', 'STILL AND SILENT', x0, x1, f'picture and sound both stop for {span:.1f} s', 'check it is a deliberate pause')
    for x0, x1 in blacks:
        if x0 > 1.0 and x1 < dur - 1.0:
            add('CRITICAL', 'BLACK', x0, x1, f'{x1 - x0:.1f} s of black picture', 'a missing scene or a gap between parts: re-render that part')
    for x0, x1 in sil:
        if x1 - x0 >= SILENCE_MIN and x0 > 1.0 and x1 < dur - 1.0:
            add('MEDIUM', 'DEAD AIR', x0, x1, f'{x1 - x0:.1f} s of silence', 'shorten the gap in voice/hook_gaps.json or the assembly')
    fps = eval(v.get('avg_frame_rate', '0/1')) if v.get('avg_frame_rate', '0/0') != '0/0' else 0
    size = f"{v['width']}x{v['height']}"
    vdur = float(v.get('duration', dur)); adur = float(a.get('duration', dur)) if a else 0.0
    if abs(fps - expect_fps) > 0.05: add('CRITICAL', 'FORMAT', 0, 0, f'frame rate {fps:.3f}, expected {expect_fps}', 'check the encode settings')
    if expect_size and size != expect_size: add('LOW', 'FORMAT', 0, 0, f'size {size}, expected {expect_size}', 'right file? (the phone copy is 1280x720)')
    if not a: add('CRITICAL', 'FORMAT', 0, 0, 'no audio track', 're-mux the narration')
    elif abs(vdur - adur) > AV_MISMATCH: add('CRITICAL', 'SYNC', 0, 0, f'video {vdur:.2f} s but audio {adur:.2f} s', 'the narration and pictures were built from different timings')
    if lufs is not None and not (LUFS_RANGE[0] <= lufs <= LUFS_RANGE[1]):
        add('MEDIUM', 'LOUDNESS', 0, 0, f'integrated loudness {lufs} LUFS (aim {LUFS_RANGE[0]} to {LUFS_RANGE[1]})', 'loudnorm the narration before the mux')
    if tp is not None and tp > TRUE_PEAK_MAX: add('LOW', 'PEAK', 0, 0, f'true peak {tp} dBTP (max {TRUE_PEAK_MAX})', 'limit the narration')
    if clipped: add('HIGH' if clipped > 100 else 'LOW', 'CLIPPING', 0, 0, f'{clipped} clipped samples', 'lower the gain or limit')
    items.sort(key=lambda x: (SEV.index(x['level']), x['t0']))
    return dict(file=str(video), duration=round(dur, 2), size=size, fps=round(fps, 3), audio_rate=a and a.get('sample_rate'),
                video_s=round(vdur, 2), audio_s=round(adur, 2), lufs=lufs, true_peak=tp, lra=lra, peak_db=peak_db, clipped=clipped,
                freezes=[(round(x, 2), round(y, 2)) for x, y in freezes], silences_over_2s=[(round(x, 2), round(y, 2)) for x, y in sil if y - x >= SILENCE_MIN],
                holds=[(round(x, 1), round(y, 1)) for x, y in holds], items=items, counts={k: sum(i['level'] == k for i in items) for k in SEV})


def markdown(res):
    L = [f"# Final-file check: {pathlib.Path(res['file']).name}", '',
         f"{res['duration']} s, {res['size']}, {res['fps']} fps, audio {res['audio_rate']} Hz; loudness {res['lufs']} LUFS, true peak "
         f"{res['true_peak']} dBTP, clipped samples {res['clipped']}.", '',
         '**' + ', '.join(f"{n} {k}" for k, n in res['counts'].items()) + '**', '']
    if res['items']:
        L += ['| Level | Time | Check | What | Fix |', '|---|---|---|---|---|']
        L += [f"| {i['level']} | {i['at'] if i['t1'] else '-'} | {i['kind']} | {i['what']} | {i['fix']} |" for i in res['items']]
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    args = sys.argv[1:]
    opt = lambda k, d: args[args.index(k) + 1] if k in args else d
    pos = [x for i, x in enumerate(args) if not x.startswith('--') and (i == 0 or not args[i - 1].startswith('--'))]
    video = pathlib.Path(pos[0]); out = pathlib.Path(pos[1]) if len(pos) > 1 else video.with_suffix('')
    to_s = lambda m: sum(float(x) * 60 ** i for i, x in enumerate(reversed(m.split(':'))))
    chapters = [to_s(c['time']) for c in json.load(open(opt('--meta', '')))['chapters']][1:] if '--meta' in args else []
    if '--chapters' in args: chapters = json.load(open(opt('--chapters', '')))   # seconds, from the render itself (preferred)
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render/engine')); import heavylock; heavylock.acquire('final_check')      # Q12
    res = run(str(video), float(opt('--expect-fps', 30)), opt('--expect-size', '1920x1080'), chapters, advice=chapters[1:] if '--advice-after-first' in args else ())
    out.with_suffix('.json').write_text(json.dumps(res, indent=1)); out.with_suffix('.md').write_text(markdown(res))
    print(markdown(res)); sys.exit(1 if res['counts']['CRITICAL'] + res['counts']['HIGH'] else 0)
