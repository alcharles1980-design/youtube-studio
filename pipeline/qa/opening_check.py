#!/usr/bin/env python3
"""The three measurements every opening test must pass BEFORE Albert sees it (process audit rows 2 and 14, 14 Dec 2026):
pace (pipeline/qa/pace_check.py --opening: 25+ visible changes a minute, no 4 s stretch), loudness (-16 LUFS +/- 1,
ffmpeg ebur128) and a contact sheet of stills, one every second, to look at. render_video.py --opening calls this on
the opening it just made; scripts/pre_albert.py uses the same loudness function.

  python3 pipeline/qa/opening_check.py VIDEO [--sheet OUT.jpg] [--video-dir content/<folder>] [--holds-only]
Prints the results; exit 1 if pace fails, the loudness is outside -16 +/- 1 (or cannot be measured), or a NUMBER HOLD fails.

NUMBER HOLDS (flaw P27, Albert on opening v3, 14 Dec 2026: "At 7 to 11 seconds the animation is too fast it doesnt let the view process it"):
a picture that carries a number or a comparison must hold about 2.5 s. The hook page (VIDEO_DIR/visuals/hook_page.py) declares every such stretch,
in the hook's own seconds:  NUMBER_HOLDS = [(t0, t1, 'what is shown'), ...]
With --video-dir the check FAILS when (a) a declared hold is shorter than 2.5 s, (b) a full scene change (ffmpeg scene score >= 0.30, pace_check.py
--scenes; the cut-off was tuned on two files only) falls inside a hold unless the hold is declared (t0, t1, 'what', {'same_figure': 'reason'}) (then a NOTE) (more than 0.25 s from both ends), or (c) the hook page shows digits (the hook's words or the page's own text) and
declares no NUMBER_HOLDS (an empty list counts as none). --holds-only runs just this check (the full render calls it on the master)."""
import ast, json, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); import legacy_exceptions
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


EDGE = 0.25
MIN_HOLD = json.load(open(HERE / 'pace_targets.json'))['number_hold_min_s']   # 2.5 s, the one file with the pace numbers
DIGITS_IN_PAGE = re.compile(r'\b\d{1,3}(?:[.,]\d+)?\s*(?:%|x\b|X\b|times\b|billion|million|trillion|thousand)')


def read_holds(hook_page):
    """NUMBER_HOLDS from a hook page without running it (ast): a list of (t0, t1, what) or (t0, t1, what, {'same_figure': 'why'}), or None when it is not declared."""
    p = pathlib.Path(hook_page)
    if not p.exists(): return None
    try: tree = ast.parse(p.read_text())
    except SyntaxError as e: raise SystemExit(f'NUMBER HOLDS: {p} does not parse ({e}): fix the hook page')
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'NUMBER_HOLDS' for t in node.targets):
            try: return [tuple(x) for x in ast.literal_eval(node.value)]
            except (ValueError, TypeError): raise SystemExit(f'NUMBER HOLDS: {p} NUMBER_HOLDS must be a plain list of (t0, t1, "what") with numbers, no calculations')
    return None


def page_shows_digits(video_dir):
    """True when the hook says or shows a digit: a digit in the Hook lines of voice/lines.json (or hook_sentences.json), or number-like text in hook_page.py."""
    v = pathlib.Path(video_dir)
    if (v / 'voice/lines.json').exists(): texts = [r.get('text', '') for r in json.load(open(v / 'voice/lines.json')) if r.get('sec') == 'Hook']
    elif (v / 'voice/hook_sentences.json').exists(): texts = [r.get('text', '') for r in json.load(open(v / 'voice/hook_sentences.json'))]
    else: texts = []
    if any(re.search(r'\d', t) for t in texts): return True
    hp = v / 'visuals/hook_page.py'
    return bool(hp.exists() and DIGITS_IN_PAGE.search(hp.read_text()))


def hold_problems(holds, events, min_hold=MIN_HOLD, edge=EDGE, notes=None):
    """holds = [(t0, t1, what)] or [(t0, t1, what, {'same_figure': 'why'})], events = [(t, score)] of full scene changes. -> list of problem lines.
    A hold with {'same_figure': reason} may be cut inside when both views show the SAME figure (review C 9: Albert passed such a stretch): that cut is added to
    `notes` (a list) with the reason, not to the problems. The 2.5 s length rule still applies to it. A hold without the option fails on any full cut."""
    out = []
    for h in holds:
        t0, t1, what = h[:3]; opt = h[3] if len(h) > 3 else {}
        if not isinstance(opt, dict) or set(opt) - {'same_figure'} or ('same_figure' in opt and not str(opt['same_figure']).strip()):
            out.append(f'{what}: the 4th field of a hold must be {{"same_figure": "<the written reason>"}} and nothing else'); continue
        if t1 - t0 < min_hold - 1e-9: out.append(f'{what}: held {t1 - t0:.2f} s ({t0:g}-{t1:g} s), under {min_hold:g} s: hold it longer or do not cut away')
        for t, sc in events:
            if t0 + edge < t < t1 - edge:
                if opt.get('same_figure') and notes is not None: notes.append(f"{what}: a cut at {t:.2f} s (score {sc:.2f}) inside the hold {t0:g}-{t1:g} s, declared the same figure: {opt['same_figure']}")
                elif opt.get('same_figure'): continue
                else: out.append(f'{what}: a full scene change at {t:.2f} s (score {sc:.2f}) inside the hold {t0:g}-{t1:g} s: the number is cut away before it can be read')
    return out


def check_holds(video, video_dir):
    """-> (ok, lines). Reads NUMBER_HOLDS from VIDEO_DIR/visuals/hook_page.py and tests them on the rendered video (hook first, so hook seconds = video seconds)."""
    holds = read_holds(pathlib.Path(video_dir) / 'visuals/hook_page.py')
    if not holds:
        ex = legacy_exceptions.match(video_dir, 'number_holds') if page_shows_digits(video_dir) else None
        if ex: return True, ['NUMBER HOLDS: none declared; ' + legacy_exceptions.note(ex)]
        if page_shows_digits(video_dir): return False, ['NUMBER HOLDS: FAIL - the hook shows numbers but visuals/hook_page.py declares no NUMBER_HOLDS = [(t0, t1, "what"), ...] (flaw P27): list every stretch that shows a number or comparison']
        return True, ['NUMBER HOLDS: none declared and the hook shows no digits: nothing to check']
    sys.path.insert(0, str(HERE)); import pace_check
    ev = pace_check.scene_events(video, 0, max(h[1] for h in holds) + 1)
    nts = []; probs = hold_problems(holds, ev, notes=nts)
    import scene_plan
    if scene_plan.filmed(video_dir):      # the times are typed by hand: nothing compares them with the pictures of the scene film
        nts.append('scene film: the hold times are typed by hand in visuals/hook_page.py, which this film is not built from. Each was tested for a cut on the film; '
                   'whether they are the stretches that show a number is NOT JUDGED (compare them with the hook graphics of visuals/SCENES.yaml).')
    return (not probs), ([f'NUMBER HOLDS: {len(holds)} declared, ' + ('all hold 2.5 s+ with no undeclared scene change inside: PASS' if not probs else f'{len(probs)} problem(s): FAIL')] + [f'  {x}' for x in probs] + [f'  NOTE {x}' for x in nts])


TAIL_S = 1.0      # what the last card needs after the last word; ours, 31 Dec 2026 (reviews of Anthropic's opening asked for 1.2 to 1.5 s, its art-director built 1 s), so it advises only


def tail_line(video, video_dir):
    """The time between the last spoken word and the end of the opening (PILOT_LESSONS 234: the last words of a quotation were cut off twice). -> one line; WARN when short, never a FAIL."""
    f = pathlib.Path(video_dir) / 'voice/hook_words.json'
    if not f.is_file(): return 'TAIL: NOT MEASURED (no voice/hook_words.json)'
    words = json.loads(f.read_text()); words = words['words'] if isinstance(words, dict) else words
    length = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)], capture_output=True, text=True, timeout=120).stdout)
    left = length - float(words[-1][2])
    return f'TAIL: {left:.2f} s after the last word "{words[-1][0]}": ' + ('PASS' if left >= TAIL_S - 1e-6 else f'WARN, under {TAIL_S:g} s: hold the last card longer')


def main(video, sheet=None, video_dir=None, holds_only=False):
    if holds_only:
        ok, lines = check_holds(video, video_dir); print('\n'.join(lines)); return 0 if ok else 1
    sheet = sheet or pathlib.Path(video).with_name(pathlib.Path(video).stem + '-contact.jpg')
    p = subprocess.run([sys.executable, str(HERE / 'pace_check.py'), str(video), '--opening'], capture_output=True, text=True, timeout=900)
    print('\n'.join(x for x in (p.stdout.strip(), p.stderr.strip()) if x))
    lufs = loudness(video)
    loud_ok = lufs is not None and abs(lufs - TARGET) <= TOL
    print(f'LOUDNESS: {lufs} LUFS (target {TARGET:g} +/- {TOL:g}): ' + ('PASS' if loud_ok else 'FAIL'))
    contact_sheet(video, sheet)
    print(f'CONTACT SHEET (a still every second; look at every one): {sheet}')
    holds_ok = True
    if video_dir:
        holds_ok, lines = check_holds(video, video_dir); print('\n'.join(lines)); print(tail_line(video, video_dir))
    if p.returncode == 3 and loud_ok and holds_ok: print('OPENING CHECK: not run (the pace check was refused: heavy lock or disk floor)'); return 3
    ok = p.returncode == 0 and loud_ok and holds_ok
    print('OPENING CHECK: ' + ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render', 'engine')); import heavylock
    if len(sys.argv) > 1 and not {'-h', '--help'} & set(sys.argv):      # help and usage check nothing: no lock
        try: heavylock.acquire('opening_check')      # Q12: it decodes or encodes a whole video
        except SystemExit as e: print(f'OPENING CHECK: not run. {e}', file=sys.stderr); sys.exit(3)      # 3 = not started: nothing was checked
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if '--holds-only' in a and not opt('--video-dir'): sys.exit('--holds-only needs --video-dir content/<folder>')
    sys.exit(main(a[0], opt('--sheet'), opt('--video-dir'), '--holds-only' in a))
