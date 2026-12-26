#!/usr/bin/env python3
"""Preview pack for Albert BEFORE any full render (20 Dec 2026, Albert's speed-up plan item 1; PILOT_LESSONS 116).

usage: python3 scripts/preview.py content/<folder> [--from SEC --to SEC] [--span 120] [--work WORK/preview_<name>] [--pack WORK/pictures_<round>] [--no-sample] [--plan]

Makes, in WORK/preview_<name>/ (nothing tracked is written):
  contact_NN.jpg      a contact sheet of every scene still of the newest pictures pack of this video (WORK/pictures_*_work/stills; the stills already exist, nothing is re-drawn)
  sample_720p.mp4     ONE sample of about 2 minutes at 1280x720 with the narration, filmed with the engine's range option (shoot.py --range, draft mode):
                      the busiest stretch (most picture changes, starting at a paragraph start), or --from / --to in seconds of the body
  PREVIEW_NOTE.md     what is in it, the numbers, and the dated line the showrunner writes into status.md section 6 after sending it to Albert
A FULL render of a video dated 2026-12-17 or later is refused (contract_check.render_gate, PREVIEW-SENT) until status.md holds a dated line saying the preview was sent to Albert;
`--for-albert-review "<reason>"` still works there and is logged as an open check. This tool never sends anything: the main chat sends it, then writes the line.
Exit 0 = made; 1 = something missing (no pictures pack stills, no body voice); 2 = bad input."""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
for sub in ('scripts', 'pipeline/qa', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / sub))
FPS = 30
COLS, ROWS, TW, TH = 5, 6, 384, 216


def die(msg, code=2):
    print('preview: ' + msg, file=sys.stderr); sys.exit(code)


def busiest_window(beats, paras, total, span=120.0):
    """-> (start, end) seconds of the body: the window of `span` s, starting at a paragraph start, holding the most beats (picture changes); the earliest wins a tie.
    A body shorter than span gives the whole body."""
    if total <= span: return 0.0, float(total)
    starts = [float(p['t0']) for p in paras if float(p['t0']) + span <= total + 1e-6] or [0.0]
    ts = [float(b['t0']) for b in beats]
    best = max(starts, key=lambda s0: (sum(s0 <= t < s0 + span for t in ts), -s0))
    return best, min(best + span, float(total))


def pack_stills(video, pack=None):
    """-> (pack name or '', [(seconds, kind, path)]) the body and hook stills of the newest pictures pack of this video (or of `pack`), in time order."""
    import contract_check
    if pack: p = pathlib.Path(pack).resolve()
    else:
        p = contract_check.newest_pack(pathlib.Path(video).resolve())
        if p is None: return '', []
    w = p.parent / (p.name + '_work') / 'stills'
    out = []
    for kind in ('hook', 'body'):
        for f in (w / kind).glob('still_*.jpg') if (w / kind).is_dir() else []:
            try: out.append((float(f.stem[6:]), kind, f))
            except ValueError: pass
    out.sort(key=lambda r: (r[1] != 'hook', r[0]))
    return p.name, out


def contact_sheets(stills, outdir):
    """Write contact_NN.jpg (COLS x ROWS thumbnails, each labelled with its kind and time); -> the list of files."""
    from PIL import Image, ImageDraw, ImageFont
    outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob('contact_*.jpg'): old.unlink()
    font = ImageFont.load_default(size=26); files = []; per = COLS * ROWS
    for n in range(0, len(stills), per):
        img = Image.new('RGB', (COLS * TW, ROWS * TH), 'white')
        for k, (t, kind, f) in enumerate(stills[n:n + per]):
            x, y = (k % COLS) * TW, (k // COLS) * TH
            with Image.open(f) as im: img.paste(im.convert('RGB').resize((TW - 4, TH - 4)), (x + 2, y + 2))
            ImageDraw.Draw(img).text((x + 8, y + 6), f'{kind} {t:g} s', fill='red', font=font, stroke_width=3, stroke_fill='white')
        fn = outdir / f'contact_{n // per:02d}.jpg'; img.save(fn, quality=85); files.append(fn)
    return files


def film_sample(video, work, a_s, z_s, out):
    """Build the body page (build.py) and film frames a..z at 720p (shoot.py --range --draft dsf), then add the matching slice of the body narration. -> (ok, note)."""
    work = pathlib.Path(work); work.mkdir(parents=True, exist_ok=True)
    if not (pathlib.Path(video) / 'voice/sentences.json').exists(): return False, 'no voice/sentences.json: the body is not voiced yet, so there is no page to film'
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/engine/build.py'), str(video), str(work)], capture_output=True, text=True)
    if r.returncode or not (work / 'page.html').exists(): return False, 'build.py failed: ' + (r.stdout + r.stderr)[-300:]
    import chunks
    beats, paras, total, _ = chunks.page_data(work / 'page.html')
    if a_s is None: a_s, z_s = busiest_window(beats, paras, total)
    a, z = int(a_s * FPS), min(int(z_s * FPS), int(total * FPS))
    if z <= a: return False, f'empty range {a_s}-{z_s} s (the body is {total:.0f} s)'
    silent = out.with_name('sample_silent.mp4')
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/engine/shoot.py'), str(work / 'page.html'), str(silent), '--range', str(a), str(z), '--draft', 'dsf'])
    if r.returncode or not silent.exists(): return False, f'shoot.py failed (exit {r.returncode})'
    import voice_check
    wav = voice_check.pick_narration(pathlib.Path(video), work, 'body', download=False)
    if wav:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(silent), '-ss', f'{a / FPS:.3f}', '-t', f'{(z - a) / FPS:.3f}', '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', str(out)], check=True)
        silent.unlink()
    else: silent.replace(out)
    other = voice_check.not_the_listed(video, wav) if wav else None
    if other: print(f'WARN body: {other}', flush=True)
    return True, f'{a / FPS:.1f}-{z / FPS:.1f} s of the body ({(z - a) / FPS:.0f} s)' + ('' if wav else '; NO body narration on disk: the sample is silent') + (f'; WARN body: {other}' if other else '')


def write_note(video, work, pack, sheets, nstills, sample_ok, sample_note, window):
    import clock
    day = clock.day_text(); name = pathlib.Path(video).name
    line = (f'(Dated line, {day} ET, showrunner: preview sent to Albert: {len(sheets)} contact sheet(s) of {nstills} scene stills from {pack or "no pack"}'
            + (f' and a 720p sample ({sample_note})' if sample_ok else ' (no sample made)') + '. Write this into status.md section 6 only AFTER it was sent.)')
    txt = [f'# Preview for {name} ({clock.stamp()})', '',
           f'- Pictures pack used: {pack or "NONE (run pipeline/qa/pictures_pack.py first)"}; scene stills: {nstills}; contact sheets: ' + (', '.join(f.name for f in sheets) or 'none'),
           f'- Sample: {"sample_720p.mp4, " + sample_note if sample_ok else "NOT made: " + sample_note}',
           f'- Busiest stretch rule: the {window} window with the most picture changes, starting at a paragraph start (or --from / --to).',
           '', 'Send Albert the contact sheets and the sample (chat), ask whether to go on to the full render, then record this line:', '', line, '',
           'The full render is refused until a dated line like it is in status.md (contract_check PREVIEW-SENT; `--for-albert-review "<reason>"` bypasses it and is logged).']
    f = pathlib.Path(work) / 'PREVIEW_NOTE.md'; f.write_text('\n'.join(txt) + '\n'); return f, line


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0 if a else 2
    opt, pos, i = {}, [], 0
    while i < len(a):
        if a[i] in ('--from', '--to', '--span', '--work', '--pack'):
            if i + 1 >= len(a): die(f'{a[i]} needs a value')
            opt[a[i][2:]] = a[i + 1]; i += 2
        elif a[i] in ('--no-sample', '--plan'): opt[a[i][2:]] = True; i += 1
        elif a[i].startswith('--'): die(f'unknown option {a[i]}')
        else: pos.append(a[i]); i += 1
    if len(pos) != 1: die('usage: preview.py content/<folder> [options]  (--help)')
    video = pathlib.Path(pos[0]); video = video if video.is_absolute() else (ROOT / video if (ROOT / video).is_dir() else ROOT / 'content' / video)
    video = video.resolve()
    if not (video / 'script.md').is_file(): die(f'{pos[0]} is not a video folder (no script.md)')
    if ('from' in opt) != ('to' in opt): die('--from and --to go together (seconds of the body)')
    try:
        a_s = float(opt['from']) if 'from' in opt else None; z_s = float(opt['to']) if 'to' in opt else None
        span = float(opt.get('span', 120))
    except ValueError: die('--from / --to / --span are numbers of seconds')
    if a_s is not None and not 0 <= a_s < z_s: die('--from must be below --to')
    work = pathlib.Path(opt['work']).resolve() if 'work' in opt else ROOT / 'WORK' / f'preview_{video.name}'
    pack, stills = pack_stills(video, opt.get('pack'))
    print(f'preview for {video.name}: pack {pack or "NONE"}, {len(stills)} scene stills; work {work}')
    if opt.get('plan'): print('(--plan: nothing made)'); return 0
    import diskcheck; diskcheck.preflight(work, 'PREVIEW', min_gb=1.5)
    work.mkdir(parents=True, exist_ok=True)
    sheets = contact_sheets(stills, work) if stills else []
    if not stills: print('preview: no scene stills (no pictures pack of this video: python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>)', file=sys.stderr)
    ok, note, window = False, 'skipped (--no-sample)', f'{span:g} s'
    if not opt.get('no-sample'):
        ok, note = film_sample(video, work, a_s, z_s, work / 'sample_720p.mp4')
        print(('sample: ' if ok else 'sample NOT made: ') + note)
    f, line = write_note(video, work, pack, sheets, len(stills), ok, note, window)
    print(f'note: {f}\n' + '\n'.join(str(s) for s in sheets) + ('\n' + str(work / 'sample_720p.mp4') if ok else ''))
    print('\nAfter it was sent to Albert, the showrunner writes this into status.md section 6:\n  ' + line)
    return 0 if (stills and (ok or opt.get('no-sample'))) else 1


if __name__ == '__main__':
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pipeline', 'render', 'engine')); import heavylock
    if len(sys.argv) > 1 and not {'-h', '--help'} & set(sys.argv): heavylock.acquire('preview')      # Q12: it decodes or encodes a whole video
    sys.exit(main(sys.argv[1:]))
