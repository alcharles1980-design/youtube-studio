"""Pre-render seam and hold check (gate 7b in channel/QUALITY_STANDARD.md): catch on the built page, before the
full render, what final_check.py would only find in the finished file. Run it after
`render_video.py VIDEO WORK --stills` (which builds WORK/hook.html and WORK/page.html from the real voice timings).
  1. HOLD MAP: the page filmed at 5 frames a second (about 7 minutes) and measured exactly as final_check.py measures
     the file: 5 s+ with nothing new on screen. HIGH when it runs into a chapter start (v5's 10:15 and 13:07 holds:
     P20, M19), MEDIUM at 8 s+, else LOW. (Counting overlay steps instead was tried and flagged 70 holds on v5: the
     overlays' own animations are change too, so the frames have to be measured.)
  2. SEAM STILLS: the real frames at every chapter break (1.0 s and 0.3 s before, 0.15 / 0.5 / 1.5 s after) and the
     last second of every chapter, on one contact sheet per break, so overlaps, muddy cross-fades (P21), cards hidden
     under the headline strip (P5, P19) and late-arriving titles are seen before 80 minutes of render.
usage: python pipeline/qa/seam_stills.py WORK [OUT_DIR] [--no-stills] [--reuse-probe] [--video=VIDEO_DIR]
Writes OUT_DIR/seams.md (hold map + list of sheets) and OUT_DIR/seam_<n>.jpg; default OUT_DIR = WORK/seams.
A SCENE film (30 Dec 2026): its page marks no paragraph as a chapter, so the breaks are read from the page (scene_seams.py); what is found there
is ADVICE and the exit code stays 0. No break found on such a page = the breaks are NOT JUDGED, never "0 HIGH". The hook page is not read here.
Look at every sheet (Read the jpg); fix the spec; rebuild with --stills; run again until the hold map has no HIGH.
Tested 13 Dec 2026: on the v5 page it flags 10:15 and 13:07 as HIGH (the two holds Albert and final_check found)
plus 14:52 (5.0 s, at the threshold); on the v6 page 0 HIGH and the same 4 MEDIUM holds final_check found in the v6
file. About 9 minutes on 2 CPUs."""
import sys, json, pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent
ENGINE = HERE.parent / 'render' / 'engine'
sys.path.insert(0, str(ENGINE))
import chunks  # noqa: E402
sys.path.insert(0, str(HERE))
import scene_seams  # noqa: E402

HOLD, MEDIUM_AT, FPS = 5.0, 8.0, 30   # the same thresholds as final_check.py
mmss = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'


def hook_seconds(work):
    v = work / 'hook_v.mp4'
    if v.exists():
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True, timeout=120)
        if r.returncode != 0: raise SystemExit(f'SEAM STILLS: ffprobe could not read {v}: {r.stderr.strip()[:150]}')
        return float(r.stdout)
    for d in (work / 'voice' / 'hook_durs.json', *(pathlib.Path(a) / 'voice' / 'hook_durs.json' for a in sys.argv if a.startswith('--video=') for a in [a[8:]])):
        if d.exists(): return sum(json.load(open(d))['durs'])
    raise SystemExit('need WORK/hook_v.mp4 or WORK/voice/hook_durs.json (render_video.py --stills copies it) or --video=VIDEO_DIR')


def holds(work, paras, total, H, reuse=False, breaks=None):
    """The same measure as final_check.py, on the page instead of the file: film every 6th frame (5 a second, 320 px),
    take the change over 1 s on a 64x36 grey copy, smooth out word pulses, and report 5 s+ with nothing new."""
    import numpy as np
    probe = work / 'probe_5fps.mp4'
    if not (reuse and probe.exists()):
        subprocess.run([sys.executable, ENGINE / 'shoot.py', work / 'page.html', probe, '--probe', '6'], check=True, capture_output=True)
    rr = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', probe, '-vf', 'scale=64:36,format=gray', '-f', 'rawvideo', '-'], capture_output=True, timeout=1800)
    if rr.returncode != 0 or not rr.stdout: raise SystemExit(f'SEAM STILLS: ffmpeg could not read {probe} ({rr.stderr.decode(errors="replace").strip()[:200]}): film the probe again')
    raw = rr.stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 36, 64).astype(np.float32)
    ch = np.abs(g[5:] - g[:-5]).mean((1, 2))
    ch = np.array([np.median(ch[max(0, i - 2):i + 3]) for i in range(len(ch))])
    ct = np.arange(len(ch)) / 5 + 1.0
    chap = [p['t0'] for p in paras if p.get('chapter')] if breaks is None else breaks
    out, s0 = [], None
    for i, low in enumerate(list(ch < 1.5) + [False]):
        if low and s0 is None: s0 = i
        elif not low and s0 is not None:
            a, b = float(ct[s0] - 1.0), float(ct[i - 1]); s0 = None
            if b - a < HOLD or b > total - 30: continue
            seam = next((c for c in chap if -1.0 <= c - b <= 1.5), None)
            sev = 'HIGH' if seam is not None else 'MEDIUM' if b - a >= MEDIUM_AT else 'LOW'
            para = max(k for k, p in enumerate(paras) if p['t0'] <= a + 0.5)
            out.append(dict(sev=sev, t0=round(H + a, 1), t1=round(H + b, 1), span=round(b - a, 1), para=para, into_chapter=seam is not None))
    out.sort(key=lambda h: (['HIGH', 'MEDIUM', 'LOW'].index(h['sev']), h['t0']))
    return out


def film(page, t, out, label, at='x=10:y=10'):
    f = round(t * FPS)
    tmp = out.with_suffix('.mp4')
    subprocess.run([sys.executable, ENGINE / 'shoot.py', page, tmp, '--range', str(f), str(f + 1)], check=True, capture_output=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-frames:v', '1', '-vf',
                    f"scale=640:-2,drawtext=text='{label.replace(':', chr(92) + ':')}':{at}:fontsize=26:fontcolor=white:box=1:boxcolor=black", out], check=True)
    tmp.unlink()


def main(work, out, stills=True):
    work, out = pathlib.Path(work), pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    beats, paras, total, _ = chunks.page_data(work / 'page.html')
    scene = scene_seams.is_scene_page(beats)
    meta = work / 'meta.json'      # a scene page's builder records where its clock starts in the film
    H = float(json.loads(meta.read_text())['T0']) if scene and meta.is_file() else hook_seconds(work)
    if scene:
        breaks = scene_seams.chapters(beats)
    else:      # (time, the time of what was on screen before, name, "spec index N")
        breaks = [dict(t0=p['t0'], prev_t0=paras[i - 1]['t0'], name=p['chapter'][1], id=f'spec index {i}') for i, p in enumerate(paras) if p.get('chapter') and i > 0]
    hm = holds(work, paras, total, H, reuse='--reuse-probe' in sys.argv, breaks=[c['t0'] for c in breaks] if scene else None)
    unjudged = scene and not breaks
    high = 'chapter breaks NOT JUDGED' if unjudged else f"{sum(h['sev'] == 'HIGH' for h in hm)} HIGH"
    L = ['# Pre-render seam and hold check', '', f'Body page {total:.1f} s after a {H:.1f} s hook; {len(paras)} paragraphs, '
         f'{"an unknown number of" if unjudged else len(breaks)} chapter breaks.', '',
         f"**Hold map: {high}, {sum(h['sev'] == 'MEDIUM' for h in hm)} MEDIUM, {sum(h['sev'] == 'LOW' for h in hm)} LOW**"
         ' (nothing new on screen for 5 s+, the same measure as final_check.py; HIGH = runs into a chapter start)', '']
    if unjudged:
        L += ['**NOT JUDGED:** this scene page shows no chapter opening (no fade, no chapter name), so no hold into a chapter and no seam can be judged. Not a pass.', '']
    elif scene:
        L += ['Scene film: the chapter breaks are read from the page (fade and chapter name). A HIGH here is ADVICE and blocks nothing.', '']
    if hm:
        L += [f"| Sev. | Time | Span | {'Picture (SCENES.yaml scene.n)' if scene else 'Paragraph (spec index)'} | Fix |", '|---|---|---|---|---|']
        for h in hm:
            if scene:
                at = next((b['id'] for b in reversed(beats) if H + b['t0'] <= h['t0'] + 0.5), beats[0]['id'])
                L.append(f"| {h['sev']} | {mmss(h['t0'])}-{mmss(h['t1'])} | {h['span']} s | {at} | add a picture, or a part that arrives on a later word, in visuals/SCENES.yaml |")
                continue
            fix = ('add a step on the chapter\'s last line with `frac` ~0.6 so it lands on the last words (P20)' if h['into_chapter']
                   else 'add an overlay step or a `frac` reveal in that sentence (R1, P20)')
            L.append(f"| {h['sev']} | {mmss(h['t0'])}-{mmss(h['t1'])} | {h['span']} s | {h['para']} | {fix} |")
    if stills:
        from PIL import Image
        L += ['', '## Seam sheets (look at every one)', '']
        for n, c in enumerate(breaks, 1):
            t = c['t0']; prev_t0 = c['prev_t0']
            moments = [('last 1.0s', max(prev_t0, t - 1.0)), ('cut -0.3s', t - 0.3), ('cut +0.15s', t + 0.15), ('cut +0.5s', t + 0.5), ('cut +1.5s', t + 1.5), ('cut +3.0s', t + 3.0)]
            ims = []
            for k, (lab, tt) in enumerate(moments):
                f = out / f'_s{n}_{k}.jpg'; film(work / 'page.html', tt, f, f'{lab}  {mmss(H + tt)}', *(['x=(w-tw)/2:y=h-th-8'] if scene else [])); ims.append(f)      # a scene film's chapter name is top left
            sheet = Image.new('RGB', (1280, 360 * 3), 'white')
            for k, f in enumerate(ims): sheet.paste(Image.open(f), ((k % 2) * 640, (k // 2) * 360)); f.unlink()
            name = f'seam_{n}.jpg'; sheet.save(out / name, quality=85)
            L.append(f"- {name}: chapter break at {mmss(H + t)} ('{c['name']}'); {c['id']}")
        L += ['', 'At each break: the last second ends on something new; the cut is clean (no old card, new card and chapter',
              'label fading together, P21); the chapter title shows alone first; nothing overlaps (P5, P19).']
    (out / 'seams.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L[:12]))
    return hm


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    hm = main(a[0], a[1] if len(a) > 1 else pathlib.Path(a[0]) / 'seams', '--no-stills' not in sys.argv)
    scene = scene_seams.is_scene_page(chunks.page_data(pathlib.Path(a[0]) / 'page.html')[0])
    sys.exit(1 if not scene and any(h['sev'] == 'HIGH' for h in hm) else 0)
