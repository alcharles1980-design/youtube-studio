"""Build the whole pictures-review pack in one command, and print the exact launch line (19 Dec 2026).
Before this, the pack was assembled by hand for each round (SpaceX rounds 1 and 2), and round 2's pack was built on
word-count estimates although the body voice was recorded (a 924 s body against the real 834.7 s), so every hold read
~10% long. This tool picks the timings itself and says which it used.

usage:
  python3 pipeline/qa/pictures_pack.py content/<folder> OUT_DIR [--work WORK_DIR] [--keep-copy] [--plan]
    OUT_DIR   e.g. WORK/pictures_review_r3: map.md, seams/seams.md, hook.jpg, hook_every_0.5s_NN.jpg, break_N.jpg,
              early_NN.jpg, late_NN.jpg (the names pipeline/qa/visual_review_prompt.md and scripts/review.py expect)
    --work    the render work folder for the stills (default OUT_DIR + '_work')
    --plan    print what it would do (copy, timings choice, steps) and stop: no copy, no render
Steps (each an existing tool):
  1. a check copy content/zz-<folder>-pics (git-ignored; text files, voice/*.json, visuals/*.py, backgrounds linked;
     never status.md, approvals or media)
  2. timings: the recorded voice's when the body is voiced (stills_prep.recorded), with any sentence changed since the recording
     estimated at its paragraph's pace (prefilm.hybrid; listed at the top of map.md); otherwise stills_prep.py timings
     (estimates), keeping the recorded hook timings when the hook is voiced
  3. render_video.py COPY WORK --stills     4. stills_prep.py sheets COPY WORK OUT (map.md says which timings)
  5. the hook every 0.5 s (shoot.py) on sheets of 12     6. seam_stills.py WORK OUT/seams; break_N.jpg copies
  7. the check copy is removed (--keep-copy keeps it), and the launch line is printed"""
import json, pathlib, shutil, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
from stills_prep import recorded
from hookcount import hook_count
import diskcheck, heavylock, pace_check

COPY_FILES = ('script.md', 'claims.yaml', 'metadata.json')

def lines_stale(video, rows):
    """'' when voice/lines.json holds exactly the sentences script.md gives today, else a short reason (19 Dec 2026, SpaceX: a stale file failed deep in build.py)."""
    import prep_lines
    prep_lines.load_pron(video / 'voice/pronounce.json')
    want = [r['text'] for r in prep_lines.prep((video / 'script.md').read_text())]
    have = [r.get('text') for r in rows]
    if len(want) != len(have): return f'{len(have)} sentences in lines.json, {len(want)} in the script'
    diff = [i for i, (a, b) in enumerate(zip(want, have)) if a != b]
    return f'{len(diff)} sentence(s) differ, first at row {diff[0]}' if diff else ''

def plan(video):
    """-> dict: the check copy's path, the timings choice and why, the hook count."""
    video = pathlib.Path(video).resolve(); voice = video / 'voice'
    rows = json.load(open(voice / 'lines.json'))
    stale = lines_stale(video, rows)
    if stale: sys.exit(f'PICTURES PACK: voice/lines.json is stale against script.md ({stale}). Rebuild it first: python3 pipeline/voice/prep_lines.py {video}/script.md {voice}/lines.json (PILOT_LESSONS 99)')
    H = hook_count(video, rows=rows)
    why = recorded(voice, H)
    hook_real = (voice / 'hook_durs.json').exists() and any((voice / n).exists() for n in ('hook.wav', 'hook_mix.wav'))
    copy = video.parent / f'zz-{video.name}-pics'
    return dict(video=video, copy=copy, hook=H, timings='recorded' if why else 'estimates', why=why, hook_real=hook_real)

def attach_list(out):
    """The files a pictures review attaches, in a fixed order; every one must exist."""
    out = pathlib.Path(out)
    names = ['map.md', 'seams/seams.md', 'hook.jpg'] + sorted(p.name for p in out.glob('hook_every_0.5s_*.jpg'))
    names += sorted((p.name for p in out.glob('break_*.jpg')), key=lambda n: int(n[6:-4]))
    names += sorted(p.name for p in out.glob('early_*.jpg')) + sorted(p.name for p in out.glob('late_*.jpg'))
    return [out / n for n in names]

def make_copy(p):
    video, copy = p['video'], p['copy']
    if copy.exists(): shutil.rmtree(copy)
    (copy / 'voice').mkdir(parents=True); (copy / 'visuals').mkdir()
    for f in COPY_FILES:
        if (video / f).exists(): shutil.copy(video / f, copy / f)
    for f in (video / 'voice').glob('*.json'): shutil.copy(f, copy / 'voice' / f.name)
    # (20 Dec 2026) every data file of visuals/ too (scene_plan.json etc.): a copy with only the .py files drew other scenes than the video (PILOT_LESSONS 115)
    for f in (video / 'visuals').iterdir():
        if f.is_file() and f.suffix.lower() in ('.py', '.json', '.yaml', '.yml', '.txt', '.csv'): shutil.copy(f, copy / 'visuals' / f.name)
    (copy / 'visuals/backgrounds').symlink_to(video / 'visuals/backgrounds')
    if (video / 'visuals/archive').exists(): (copy / 'visuals/archive').symlink_to(video / 'visuals/archive')      # PILOT_LESSONS 207: archive pictures are real pictures too; the copy used to miss them
    import scene_plan; scene_plan.copy_film(video, copy)      # a scene video's builder and narration: without them the copy is judged as another film and builds no page
    for f in ('status.md', 'media.json'): assert not (copy / f).exists(), f'{f} in a check copy'

_STEPS = {'work': None, 'n': 0, 'times': []}

def took(name, t0):
    """each step's seconds, printed; written to OUT/timings.txt as the LAST thing the pack does (cloud_checks.place_pack reads it as 'the pack finished')"""
    _STEPS['times'].append(f'{time.time() - t0:8.1f} s  {name}'); print('  took', _STEPS['times'][-1].strip(), flush=True)

def timed(fn, *a, **k):
    t0 = time.time(); r = fn(*a, **k); took(fn.__name__, t0); return r

def run(args, log=None):
    print('>', ' '.join(map(str, args))[:200], flush=True)
    if _STEPS['work']:      # PROGRESS.json for every pack step (PILOT_LESSONS 212): status_now.py reads it, never the process list alone
        sys.path.insert(0, str(ROOT / 'scripts')); import progress; _STEPS['n'] += 1; progress.write(_STEPS['work'], 'pack', _STEPS['n'] - 1, 9, f"step {_STEPS['n']} (of about 9, an estimate): " + ' '.join(map(str, args))[-70:])
    t0 = time.time()
    if log:
        with open(log, 'w') as fh: r = subprocess.run(list(map(str, args)), stdout=fh, stderr=subprocess.STDOUT)
    else: r = subprocess.run(list(map(str, args)))
    took(pathlib.Path(str(args[1])).name, t0)
    if r.returncode: sys.exit(f'PICTURES PACK: step failed (exit {r.returncode}): {" ".join(map(str, args))[:200]}' + (f'; log {log}' if log else ''))

def hook_sheets(work, out):
    from PIL import Image, ImageDraw, ImageFont
    fs = sorted((work / 'hook05').glob('still_*.jpg'), key=lambda f: float(f.stem[6:]))
    font = ImageFont.load_default(size=30)
    for n in range(0, len(fs), 12):
        img = Image.new('RGB', (480 * 4, 270 * 3), 'white')
        for k, f in enumerate(fs[n:n + 12]):
            img.paste(Image.open(f).resize((480, 270)), ((k % 4) * 480, (k // 4) * 270))
            ImageDraw.Draw(img).text(((k % 4) * 480 + 8, (k // 4) * 270 + 6), f'hook {f.stem[6:]} s', fill='red', font=font, stroke_width=3, stroke_fill='white')
        img.save(out / f'hook_every_0.5s_{n // 12:02d}.jpg', quality=88)
    return len(fs)

def narration_end(folder):
    """End of the body narration in body time (max t0 + dur in voice/sentences.json), or None. After it the end card holds by design (R17 checks stop there)."""
    f = pathlib.Path(folder) / 'voice/sentences.json'
    try: rows = json.loads(f.read_text()); return max(float(r['t0']) + float(r['dur']) for r in rows if 't0' in r and 'dur' in r) + 0.3
    except (OSError, ValueError, KeyError, TypeError): return None

def pace_into_map(work, out, video=None):
    """(19 Dec 2026) run the pace check on the pack's own probe of the page and write the verdict into map.md's header, so slow stretches are found
    BEFORE the full render. The probe is the BODY only (the hook is not in it): the body numbers apply. A FAIL goes on the first line."""
    import pace_probe
    probe = pathlib.Path(work) / 'probe_5fps.mp4'; m = pathlib.Path(out) / 'map.md'
    if not m.exists(): return None
    if (pathlib.Path(work) / 'page.html').exists(): pace_probe.fresh_probe(work)      # PILOT_LESSONS 163: a probe older than the page is filmed again
    if not probe.exists(): return None
    pace_probe.keep_probe(work, out)                                                   # kept beside the pack so a later difference can be diffed
    # (20 Dec 2026) judge only up to the end of the narration: after it comes the engine's end card, which holds by design (final_check skips it too).
    end = (narration_end(pathlib.Path(video)) if video else None) or narration_end(pathlib.Path(work))
    try: excuse = pace_probe.excused(video, work) if video else []
    except pace_probe.NotJudged as e:
        t = m.read_text().split('\n'); t.insert(1, f'PACE NOT RUN: {e}; nothing was measured'); m.write_text('\n'.join(t)); print(t[1]); return dict(fail=None, slow='', head=str(e))
    r = subprocess.run([sys.executable, ROOT / 'pipeline/qa/pace_check.py', probe] + (['--dur', f'{end:.2f}'] if end else []) + excuse, capture_output=True, text=True)
    res = pace_check.summarise(r.stdout, r.returncode)
    t = m.read_text().split('\n')
    if res['fail'] is None:
        t.insert(1, 'PACE NOT RUN (heavy lock or disk floor): run the pictures pack again; nothing was measured'); m.write_text('\n'.join(t)); print(t[1]); return res
    t.insert(1, ('PACE FAIL (body, the page as filmed, ' if res['fail'] else 'PACE PASS (body, the page as filmed, ') + res['head'] + '): ' + res['slow']
                 + ('  Fix the slow stretches BEFORE the full render (art-director).' if res['fail'] else (' ' + pace_probe.margin_note(r.stdout)).rstrip()))
    m.write_text('\n'.join(t)); print(t[1]); return res

def info_into_map(video, out):
    """(19 Dec 2026, PILOT_LESSONS 89) the information check (pipeline/qa/info_check.py) on the check copy's plan and timings, written into map.md's header
    next to the pace verdict: a blank document page or a screen with nothing to read is found BEFORE the full render. FAIL on the line if any."""
    m = pathlib.Path(out) / 'map.md'
    if not m.exists(): return None
    import scene_plan
    if scene_plan.filmed(video):      # info_check.py reads spec.py, which this film is not built from: judge the scene file, as contract_check does
        import contract_check
        got = []; contract_check.check_info(pathlib.Path(video), lambda level, text: got.append((level, text)))
        fails = [t for level, t in got if level == 'FAIL']
        head = f'INFO FAIL: {fails[0][:200]}' if fails else 'INFO PASS (scene file: every picture of the scene file has words to read)'
        t = m.read_text().split('\n'); t.insert(2, head); m.write_text('\n'.join(t)); print(head); return not fails
    r = subprocess.run([sys.executable, ROOT / 'pipeline/qa/info_check.py', video, '--quiet'], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith(('FAIL', 'WARN'))]
    fails = [l for l in lines if l.startswith('FAIL')]
    head = (f'INFO FAIL ({len(fails)} screens with a blank document page, nothing to read or only a few words: python3 pipeline/qa/info_check.py content/<folder>): '
            + ' | '.join(l.split('INFO-CHECK', 1)[1].strip()[:90] for l in fails[:4]) + '  Fix BEFORE the full render (art-director).') if fails else 'INFO PASS (something to read on every screen, no blank document page)'
    t = m.read_text().split('\n'); t.insert(2, head); m.write_text('\n'.join(t)); print(head); return not fails

def frame_into_map(video, work, out):
    """(20 Dec 2026, R17, PILOT_LESSONS 109 and 110) the frame-fill check (pipeline/qa/frame_fill.py) on the pack's own body and hook stills, written into map.md's header
    as a FRAME line next to PACE and INFO; the full per-still report goes to OUT/frame_fill.txt (first line 'video: <name>', which contract_check reads).
    Skipped (None) when the tool or the stills are missing. A FAIL names how many stills are bare or half-empty."""
    m = pathlib.Path(out) / 'map.md'
    if not m.exists() or not (ROOT / 'pipeline/qa/frame_fill.py').exists(): return None
    import frame_fill
    # (21 Dec 2026) the pack keeps its own stills: precheck reads the PACK folder (frame_fill.find_stills), and with --work elsewhere it found none
    if (pathlib.Path(work) / 'stills').is_dir(): shutil.copytree(pathlib.Path(work) / 'stills', pathlib.Path(out) / 'stills', dirs_exist_ok=True)
    import scene_plan
    note = scene_plan.advisory(video, 'FRAME'); why = ''
    try: nf, nw, n, lines = frame_fill.run(video, pathlib.Path(work))
    except Exception as e:
        if not note: raise
        nf, nw, n, lines, why = 0, 0, 0, [], f'could not run: {type(e).__name__}: {str(e)[:100]}'
    if not n and not note: return None
    if not n: why = why or 'no stills to read'      # no frame_fill.txt: a pack that measured nothing is not the newest pack
    else: (pathlib.Path(out) / 'frame_fill.txt').write_text(f'video: {pathlib.Path(video).name.removeprefix("zz-").removesuffix("-pics")}\n' + '\n'.join(lines) + '\n')
    head = (f'FRAME FAIL ({nf} of {n} stills have over 45% bare background or a card over 40% empty; {nw} more WARN: python3 pipeline/qa/frame_fill.py content/<folder> <pack>; '
            f'full list {pathlib.Path(out).name}/frame_fill.txt). Fill every frame with a picture (R17; art-director).') if nf else (
            f'FRAME PASS ({n} stills, no frame over 45% bare, no card over 40% empty; {nw} WARN)')
    if note and (nf or not n): head = 'FRAME NOTE (' + scene_plan.advisory_text(nf if n else None, why or f'of {n} stills; full list {pathlib.Path(out).name}/frame_fill.txt') + ')'
    t = m.read_text().split('\n'); t.insert(3, head); m.write_text('\n'.join(t)); print(head); return note or not nf

def opening_notes_into_map(m, warns):
    """the NOTEs about a pinned, approved opening (opening_pin.py) under map.md's verdict lines, so the pictures reviewer reads them beside a PASS."""
    import opening_pin
    t = m.read_text().split('\n'); new = [w for w in dict.fromkeys(opening_pin.notes(warns)) if w not in t]
    if new: t[5:5] = new; m.write_text('\n'.join(t)); print('\n'.join(new))

def variety_into_map(video, out, work=None):
    """(20 Dec 2026, R17) the variety check (pipeline/qa/variety_check.py) on the picture plan, as a VARIETY line in map.md's header."""
    m = pathlib.Path(out) / 'map.md'
    if not m.exists() or not (ROOT / 'pipeline/qa/variety_check.py').exists() or not (pathlib.Path(video) / 'visuals/spec.py').exists(): return None
    import variety_check
    fails, lines = variety_check.run(video, work=work)
    head = (f'VARIETY FAIL ({len(fails)} problems: ' + ' | '.join(l.split('VARIETY', 2)[-1].strip()[:80] for l in lines if l.startswith('FAIL'))[:300] + '; python3 pipeline/qa/variety_check.py content/<folder>)') if fails else 'VARIETY PASS (' + lines[-1][:120] + ')'
    t = m.read_text().split('\n'); t.insert(4, head); m.write_text('\n'.join(t)); print(head)
    opening_notes_into_map(m, lines)
    return not fails

def r18_into_map(video, work, out, real=None):
    """(20 Dec 2026, R18) the imagery checks on the pack, as UNIQUE / ARCHIVE / MOTION / LAYOUT / TEXTFIT lines in map.md's header (after PACE, INFO, FRAME, VARIETY). Strict (FAIL) for R18
    videos, advisory otherwise. MOTION also reads the pack's probe film; TEXTFIT measures the built page (work/page.html) in a browser and writes OUT/textfit.json (first key 'video'),
    which contract_check and text_fit.py read."""
    m = pathlib.Path(out) / 'map.md'
    if not m.exists() or not (ROOT / 'pipeline/qa/unique_images.py').exists(): return None
    import imagery_plan, unique_images, archive_sources, motion_check, layout_variety, text_fit
    video = pathlib.Path(video); real = pathlib.Path(real or video); strict = imagery_plan.r18_video(real); name = real.name
    probe = pathlib.Path(work) / 'probe_5fps.mp4'; page = pathlib.Path(work) / 'page.html'; res = {}; skipped = {}; noted = []
    if not probe.exists(): skipped['MOTION'] = 'no probe film, so only the plan was read'
    try:
        if page.exists(): text_fit.measure(video, page, pathlib.Path(out) / 'textfit.json'); tj = json.loads((pathlib.Path(out) / 'textfit.json').read_text()); tj['video'] = name; (pathlib.Path(out) / 'textfit.json').write_text(json.dumps(tj))
        else: skipped['TEXTFIT'] = 'no built page (work/page.html) to measure'
    except Exception as e: skipped['TEXTFIT'] = f'the measurement failed: {type(e).__name__}: {str(e)[:100]}'
    def tf(v):
        f = pathlib.Path(out) / 'textfit.json'
        return text_fit.analyse(json.loads(f.read_text())['steps']) if f.exists() else (['TEXTFIT: no built page (work/page.html) to measure'], [], 'TEXTFIT: no measurement')
    for label, fn in (('UNIQUE', lambda v: unique_images.run(v, work=work)), ('ARCHIVE', lambda v: archive_sources.run(real)), ('MOTION', lambda v: motion_check.run(v, probe if probe.exists() else None, measure_video=real)), ('LAYOUT', layout_variety.run), ('TEXTFIT', tf)):
        try: f, w, i = fn(video)
        except Exception as e: f, w, i = [], [], ''; skipped[label] = f'could not run: {type(e).__name__}: {str(e)[:100]}'
        noted += w
        if label == 'MOTION' and any('could not read' in x for x in f): skipped[label] = next(x for x in f if 'could not read' in x)[:150]
        res[label] = (f, i)
    lines = []
    import scene_plan
    for label, (f, i) in res.items():
        if scene_plan.advisory(real, label) and (f or label in skipped):
            lines.append(f'{label} NOTE (' + scene_plan.advisory_text(None if label in skipped else len(f), skipped.get(label) or f[0][:150]) + ')'); continue
        if label in skipped: lines.append(f'{label} NOT RUN ({skipped[label]})'); continue
        verdict = 'FAIL' if f and strict else 'WARN' if f else 'PASS'
        lines.append(f'{label} {verdict} ({len(f)} finding(s); R18 {"strict" if strict else "advisory"}): ' + (f[0][:150] if f else i[:150]) + (f'  Fix BEFORE the full render (art-director; python3 pipeline/qa/{ {"UNIQUE": "unique_images", "ARCHIVE": "archive_sources", "MOTION": "motion_check", "LAYOUT": "layout_variety", "TEXTFIT": "text_fit"}[label] }.py content/<folder>).' if f and strict else ''))
    t = m.read_text().split('\n')
    for k, l in enumerate(lines): t.insert(5 + k, l); print(l)
    m.write_text('\n'.join(t)); opening_notes_into_map(m, noted); return not any(l.split()[1] in ('FAIL', 'NOT') for l in lines)

def r19_into_map(video, out, real=None):
    """(20 Dec 2026, R19) the picture-variety checks as COUNT / NEARCOPY / SCENES / SHOTS lines in map.md's header, right after the R18 lines (TEXTFIT). Strict (FAIL) for R19 videos, advisory otherwise
    (SpaceX v4 and older). COUNT = R19a (unique_images with the R19 numbers); SCENES reads the embedding cache (python3 pipeline/qa/scene_similarity.py content/<folder> --embed fills it)."""
    m = pathlib.Path(out) / 'map.md'
    if not m.exists() or not (ROOT / 'pipeline/qa/near_copy.py').exists(): return None
    import imagery_plan, unique_images, near_copy, scene_similarity, shot_kind
    video = pathlib.Path(video); real = pathlib.Path(real or video); strict = imagery_plan.r19_video(real); T = imagery_plan.targets()
    def count(v):
        import scene_plan
        if scene_plan.filmed(real): return [], [], 'COUNT: replaced for a scene video by UNIQUE (at least 3 pictures a paragraph on average; the limits Albert accepted, 28 Dec 2026)'
        pl = imagery_plan.plan(v); f, w, i = unique_images.analyse(pl['steps'], r19=True)
        f = [x for x in f if x.startswith('COUNT')]; n = len({p['name'] for p in imagery_plan.picture_list(pl['steps'])})
        return f, w, f'COUNT: {n} different pictures, {i.split(" distinct a paragraph")[0].split(", ")[-1]} distinct a paragraph (R19a: 8 a paragraph at least, 6 for every paragraph, target {T["r19"]["count"]["target"]:g})'
    lines, noted = [], []
    for label, mod, fn in (('COUNT', 'unique_images', count), ('NEARCOPY', 'near_copy', near_copy.run), ('SCENES', 'scene_similarity', scene_similarity.run), ('SHOTS', 'shot_kind', shot_kind.run)):
        import scene_plan
        note = scene_plan.advisory(real, label)
        try: f, w, i = fn(video)
        except Exception as e:
            why = f'could not run: {type(e).__name__}: {str(e)[:100]}'
            lines.append(f'{label} NOTE ({scene_plan.advisory_text(None, why)})' if note else f'{label} NOT RUN ({why})'); continue
        noted += w
        if note:
            must, rest = shot_kind.split(f)      # P28 blocks, said first; only the rest advises
            if must:
                lines.append(f'{label} FAIL ({len(must)} finding(s) that block, P28): {must[0][:150]}' + (f'  Also NOTE: {len(rest)} finding(s), {scene_plan.ADVISORY_WHY}.' if rest else '')
                             + f'  Fix BEFORE the full render (art-director; python3 pipeline/qa/{mod}.py content/<folder>).'); continue
            if rest or i in shot_kind.NOT_JUDGED:
                lines.append(f'{label} NOTE (' + scene_plan.advisory_text(len(rest) if rest else None, (rest or w or [i])[0][:150]) + ')'); continue
        part = next((x for x in f if 'have no embedding yet' in x or 'not on this disk' in x), None)      # pictures the check never looked at
        if part: lines.append(f'{label} NOT RUN ({part.split(": ", 1)[-1][:200]})'); continue
        verdict = 'FAIL' if f and strict else 'WARN' if f else 'PASS'
        lines.append(f'{label} {verdict} ({len(f)} finding(s); R19 {"strict" if strict else "advisory"}): ' + (f[0][:150] if f else i[:150]) + (f'  Fix BEFORE the full render (art-director; python3 pipeline/qa/{mod}.py content/<folder>).' if f and strict else ''))
    t = m.read_text().split('\n'); at = next((k + 1 for k, l in enumerate(t[:20]) if l.startswith('TEXTFIT')), 5)
    for k, l in enumerate(lines): t.insert(at + k, l); print(l)
    m.write_text('\n'.join(t)); opening_notes_into_map(m, noted); return not any(l.split()[1] in ('FAIL', 'NOT') for l in lines)


# what the three picture checks say when they did not look: the whole line then reads NOT RUN
NOT_LOOKED = ('could not run', 'never read', 'not on this machine', 'not compared', 'have no picture on this machine', 'no built page', 'holds no screens')


def picture_checks_into_map(video, work, out, real=None, real_timings=False):
    """(22 Dec 2026, MASTER_PLAN phase 3) OCR / NOTEMATCH / LEGIBILITY lines in map.md's header: the pictures are read for unasked lettering (ocr_report.md, ocr_crops/),
    compared with their notes (note_match.md and sheets, for the art-director) and the on-screen words measured (legibility.md, legibility.json, which contract_check
    reads). The first run of a video reads every picture: allow 10 to 20 minutes on 2 cores; later runs read only new pictures. OCR and NOTEMATCH FAIL for videos
    dated 2026-12-23 or later; LEGIBILITY is WARN only. real_timings: the copy was filmed on the recorded voice with no sentence estimated, so its
    measurement stands for the real video; else it is stamped with the copy's own files and reads as stale afterwards."""
    m = pathlib.Path(out) / 'map.md'
    if not m.exists() or not (pathlib.Path(video) / 'visuals/image_notes.yaml').exists(): return None
    import pic_common, ocr_check, note_match, legibility
    video = pathlib.Path(video); real = pathlib.Path(real or video); page = pathlib.Path(work) / 'page.html'
    def leg():
        if page.exists(): legibility.measure(video, page, out, source=real if real_timings else video); d = json.loads((pathlib.Path(out) / 'legibility.json').read_text()); legibility.write_report(real, d, out); return legibility.judge(real, d)[0]
        return [(pic_common.bad(real, 'legibility'), 'LEGIBILITY: no built page (work/page.html) to measure')]
    def ocr(): ocr_check.run(real, out); return ocr_check.check(real)
    def note(): note_match.run(real, out); return note_match.check(real)
    lines = []
    for label, report, fn in (('OCR', 'ocr_report.md', ocr), ('NOTEMATCH', 'note_match.md', note), ('LEGIBILITY', 'legibility.md', leg)):
        try: res = fn()
        except Exception as e: res = [(pic_common.bad(real, 'legibility' if label == 'LEGIBILITY' else ''), f'{label}: could not run ({type(e).__name__}: {str(e)[:120]})')]
        found = [t for s, t in res if s != 'PASS']
        verdict = 'FAIL' if any(s == 'FAIL' for s, _ in res) else 'WARN' if found else 'PASS'
        first = (found or [t for _, t in res] or ['nothing to check'])[0]
        unseen = next((t for t in found if any(x in t for x in NOT_LOOKED)), None)
        if unseen: lines.append(f'{label} NOT RUN ({unseen.split(": ", 1)[-1][:220]})'); continue
        lines.append(f'{label} {verdict} ({len(found)} finding(s), full list {report}): {first.split(": ", 1)[-1][:170]}')
    t = m.read_text().split('\n'); at = next((k + 1 for k, l in enumerate(t[:30]) if l.startswith('SHOTS')), 5)
    for k, l in enumerate(lines): t.insert(at + k, l); print(l)
    m.write_text('\n'.join(t)); return not any(l.split()[1] in ('FAIL', 'NOT') for l in lines)


def guard_accepted(video, allow=None):
    """(PILOT_LESSONS 97, 20 Dec 2026) refuse (exit 2) to build pictures unless gate 4 is closed for the CURRENT script: Albert's recorded yes, or a current passing cold review and
    viewer test (contract_check.script_accepted). Videos dated 2026-12-17 or later only. --allow-unaccepted "<reason of 15+ characters>" goes ahead and prints the reason: for opening tests only."""
    import contract_check
    if not contract_check.r17_video(video): return True
    ok, why = contract_check.script_accepted(video)
    if ok: print(f'script accepted: {why}'); return True
    if allow is not None:
        if len(allow.strip()) < 15: print('PICTURES PACK: --allow-unaccepted needs a reason of 15+ characters (opening tests only).', file=sys.stderr); sys.exit(2)
        print(f'PICTURES PACK: WARNING, going ahead on an unaccepted script (--allow-unaccepted, opening tests only): {allow.strip()}'); return False
    print(f'PICTURES PACK: refused. Pictures start only on a script Albert accepted (PILOT_LESSONS 97): {why}.\n'
          'Get his yes on the gate-4 rounds box (python3 scripts/approve.py ask / record) or a current passing cold review and viewer test, then run again. '
          'For an opening test only: --allow-unaccepted "<reason, 15+ characters>".', file=sys.stderr); sys.exit(2)

def main(a):
    flags = {x for x in a if x.startswith('--') and x not in ('--work', '--allow-unaccepted')}
    work = None
    allow = None
    if '--allow-unaccepted' in a: i = a.index('--allow-unaccepted'); allow = a[i + 1] if i + 1 < len(a) else ''; a = a[:i] + a[i + 2:]
    if '--work' in a: i = a.index('--work'); work = a[i + 1]; a = a[:i] + a[i + 2:]
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 2: sys.exit(__doc__)
    p = plan(pos[0]); out = pathlib.Path(pos[1]).resolve(); work = pathlib.Path(work).resolve() if work else out.parent / (out.name + '_work')
    print(f"pictures pack for {p['video'].name}: hook paragraphs {p['hook']}; timings: "
          + (f"the RECORDED voice ({', '.join(p['why'])})" if p['timings'] == 'recorded'
             else 'word-count ESTIMATES (no body voice yet)' + ('; the hook keeps its recorded timings' if p['hook_real'] else '')))
    print(f"check copy {p['copy']}; work {work}; out {out}")
    if '--plan' in flags: return p
    import voice_check      # cloudpics_review1:F2, here and in the cloud job: a narration that does not belong to the timing files films a wrong film
    wrong = voice_check.length_faults(p['video'])
    if wrong: sys.exit('PICTURES PACK: nothing was filmed: the voice on this disk does not belong to the timing files.\n' + '\n'.join(wrong))
    guard_accepted(p['video'], allow)               # PILOT_LESSONS 97: pictures start only on a script Albert accepted (exit 2)
    heavylock.acquire(f"pictures_pack {p['video'].name}")      # Q12: one heavy job on the machine at a time
    diskcheck.preflight(work, 'PICTURES PACK')      # 19 Dec 2026: under 6 GB free refuses, listing the largest folders
    make_copy(p); _STEPS['work'] = work; work.mkdir(parents=True, exist_ok=True)
    import plan_gate; _ok, _gl = plan_gate.gate(p['copy'], real=p['video'])      # PILOT_LESSONS 207: the cheap checks BEFORE the long stills film
    print('\n'.join(_gl), flush=True)
    if not _ok: sys.exit('PICTURES PACK: the plan gate failed (above); nothing was filmed. Fix the plan, then run the pack again.')
    est_notes = []
    if p['timings'] == 'recorded':
        # (19 Dec 2026) a rewrite after the voice round: unchanged sentences keep their recorded lengths, changed or new ones are estimated
        # at their paragraph's recorded pace (the same hybrid as prefilm.py), so build.py sees the new sentence counts
        from prefilm import hybrid
        lines = json.loads((p['copy'] / 'voice/lines.json').read_text()); rec = json.loads((p['copy'] / 'voice/sentences.json').read_text())
        rows, est_notes = hybrid(lines, rec, p['hook'])
        (p['copy'] / 'voice/sentences.json').write_text(json.dumps(rows, indent=0))
        if est_notes: print(f"  {len(est_notes)} sentence(s) changed since the recording, estimated: {[(list(k), w) for k, d, w in est_notes]}")
    if p['timings'] == 'estimates':
        real_hook = (p['video'] / 'voice/hook_durs.json').read_text() if p['hook_real'] else None
        run([sys.executable, ROOT / 'pipeline/qa/stills_prep.py', 'timings', p['copy']])
        if real_hook: (p['copy'] / 'voice/hook_durs.json').write_text(real_hook)
    for d in (work, out):
        if d.exists(): shutil.rmtree(d)
    out.mkdir(parents=True)
    run([sys.executable, ROOT / 'pipeline/render/engine/render_video.py', p['copy'], work, '--stills'], log=out / 'render_stills.log')
    run([sys.executable, ROOT / 'pipeline/qa/stills_prep.py', 'sheets', p['copy'], work, out])
    if est_notes:
        m = out / 'map.md'; t = m.read_text().split('\n')
        t.insert(3, 'Estimated (changed since the recording; real lengths come with the retake): ' + ', '.join(f'P{k[0]} S{k[1]} ({w})' for k, d, w in est_notes))
        m.write_text('\n'.join(t))
    hd = sum(json.load(open(p['copy'] / 'voice/hook_durs.json'))['durs'])
    ts = [str(round(x * 0.5, 2)) for x in range(1, int(hd / 0.5) + 1)]
    run([sys.executable, ROOT / 'pipeline/render/engine/shoot.py', work / 'hook.html', work / 'hook05', '--stills', *ts], log=work / 'hook05.log')
    print(hook_sheets(work, out), 'hook stills every 0.5 s')
    # the probe is filmed here, once (in YS_FILM_WORKERS processes); seam_stills and the pace check read it (before 29 Dec 2026 each filmed its own)
    import pace_probe
    if (work / 'page.html').exists(): timed(pace_probe.fresh_probe, work)
    run([sys.executable, ROOT / 'pipeline/qa/seam_stills.py', work, out / 'seams', f"--video={p['copy']}", '--reuse-probe'], log=out / 'seams.log')
    for f in sorted((out / 'seams').glob('seam_*.jpg')): shutil.copy(f, out / f"break_{f.stem[5:]}.jpg")
    timed(pace_into_map, work, out, p['copy'])
    timed(info_into_map, p['copy'], out)
    timed(frame_into_map, p['copy'], work, out)
    timed(variety_into_map, p['copy'], out, work)
    timed(r18_into_map, p['copy'], work, out, p['video'])
    timed(r19_into_map, p['copy'], out, p['video'])
    timed(picture_checks_into_map, p['copy'], work, out, p['video'], real_timings=p['timings'] == 'recorded' and not est_notes)
    (out / 'timings.txt').write_text('\n'.join(_STEPS['times']) + '\n')
    if '--keep-copy' not in flags: shutil.rmtree(p['copy'])
    att = attach_list(out); missing = [str(x) for x in att if not x.exists()]
    if missing: sys.exit(f'PICTURES PACK: missing {missing}')
    rel = p['video'].relative_to(ROOT) if p['video'].is_relative_to(ROOT) else p['video']
    print('\nlaunch (add --draft <draft>):\n  python3 scripts/review.py launch pictures ' + str(rel) + ' ' + ' '.join(f'--attach {x}' for x in att))
    return p

if __name__ == '__main__': main(sys.argv[1:])
