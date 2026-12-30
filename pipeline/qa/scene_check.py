#!/usr/bin/env python3
"""scene_check.py: the checks of a video built from a scene plan (visuals/SCENES.yaml; Albert, 28 Dec 2026: relevant pictures, text on screen, smooth documentary flow;
learning/PROBLEMS.md P83 and P84). Two commands, neither wired into another check: a video without a SCENES.yaml is not touched.

  python3 pipeline/qa/scene_check.py plan SCENES.yaml --video content/<folder> [--words narration_words.json]     exit 1 on a FAIL
  python3 pipeline/qa/scene_check.py film VIDEO.mp4                                                              report only: hard cuts and flashes per minute, WARN

plan FAILs on: a picture file that is missing, used twice (same file or same bytes) or a placeholder; a scene with no headline; a picture with no text or no credit;
`arrives_on` words that are not in the scene's `spoken`; picture seconds that do not add up to the scene's `dur`; scenes that overlap, leave a gap or run out of order;
an archive picture not credited "Photo: ...", or a made one not credited ILLUSTRATION or PAINTED PORTRAIT.
plan WARNs when the last picture holds under 5 s after the last word (YouTube's end screen).
--words WARNs when `at_about_s` is over 0.5 s from the start of the spoken word. Both clocks are video time (the hook first, 0 s): NO offset is applied."""
import collections, hashlib, json, pathlib, re, subprocess, sys

GAP_S = 0.15        # t0 and dur are written to 0.1 s: two rounded figures may differ by 0.1
SUM_S = 0.25        # picture seconds are each rounded too
END_S = 5.0         # YouTube's end screen lasts at least 5 s: plan WARNs when the last picture holds less (INBOX i621)
LATE_S = 0.5        # at_about_s against the spoken word (--words)
MADE = ('ILLUSTRATION', 'PAINTED PORTRAIT')
PLACEHOLDER = re.compile(r'place[ _-]?holder|picture[ _-]?to[ _-]?come|to[ _-]come\.|archive_pending|(^|[/_-])(tbd|todo|dummy|pending)([/_.-]|$)', re.I)
BLANK_WORDS = re.compile(r'picture to come|place ?holder|^\W*(tbd|todo)\W*$', re.I)      # the same in words put on screen ("Decision pending" is a real caption)
FLAT_STD = 4.0      # a picture whose grey levels hardly vary is a blank card, not a picture
CUT_SCORE = 0.3     # ffmpeg scene score of a hard cut
CUTS_A_MINUTE = 6.0      # accepted sample 0, rejected sample 34; NVIDIA: 22 in its first minute (the opening), about 1 a minute after
FLASH_JUMP = 30     # mean brightness (0-255) that rises this much in one frame and falls back half of it within FLASH_S
FLASH_S = 0.5
FLASHES_A_MINUTE = 1.0


def tokens(text): return re.findall(r'[a-z0-9$%]+(?:\.[0-9]+)*', str(text).lower())


def squash(phrase):
    """a phrase as the narration's transcript may write it: no spaces or punctuation, "14th of March" as "14 March", "percent" as "%", American spellings."""
    out = ''
    for w in str(phrase).lower().split():
        w = re.sub(r'(?<=\d)(st|nd|rd|th)\b', '', re.sub(r'[^a-z0-9%]', '', w))
        if w not in ('the', 'of'): out += w.replace('percent', '%').replace('centre', 'center').replace('metre', 'meter').replace('litre', 'liter').replace('fuelled', 'fueled')
    return out


def text_of(x): return x.strip() if isinstance(x, str) else ''


def number(x): return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and -1e7 < x < 1e7 else None


def picture_problem(path):
    """None, or why the file is not a real picture (a blank card, unreadable)."""
    try:
        from PIL import Image, ImageStat
        with Image.open(path) as im: std = ImageStat.Stat(im.convert('L').resize((64, 36))).stddev[0]
    except Exception as e: return f'cannot be read as a picture ({type(e).__name__})'
    return f'is a blank card (grey levels vary by {std:.1f})' if std < FLAT_STD else None


def load_scenes(path):
    """-> (scenes, None) or (None, why)."""
    import yaml
    try: d = yaml.safe_load(pathlib.Path(path).read_text())
    except (OSError, ValueError, yaml.YAMLError) as e: return None, f'{path} cannot be read ({type(e).__name__}: {str(e)[:100]})'
    s = d.get('scenes') if isinstance(d, dict) else None
    if not isinstance(s, list) or not s or not all(isinstance(x, dict) for x in s): return None, f'{path} holds no list of scenes'
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render/graphics')); import graphics      # a ledger graphic reaches every check as its finished words
    try: return graphics.expand(s, pathlib.Path(path).resolve().parents[1]), None
    except graphics.Refused as e: return None, f'{path}: {e}' 


def check_plan(scenes, video):
    """-> [FAIL lines]."""
    video = pathlib.Path(video); fails = []; names = collections.defaultdict(list); bytes_of = collections.defaultdict(set); end = 0.0; last_t0 = None
    for n, s in enumerate(scenes, 1):
        at = str(s.get('scene') or f'scene number {n}'); say = lambda m: fails.append(f'{at}: {m}')
        if not text_of(s.get('headline')): say('no headline')
        elif BLANK_WORDS.search(s['headline']): say(f'the headline is a placeholder ({s["headline"]!r})')
        t0, dur = number(s.get('t0')), number(s.get('dur'))
        if t0 is None or dur is None or dur <= 0: say(f't0 {s.get("t0")!r} or dur {s.get("dur")!r} is not a time')
        else:
            if last_t0 is not None and t0 < last_t0: say(f'out of order: starts at {t0:g} s, before the scene above ({last_t0:g} s)')
            elif t0 > end + GAP_S: say(f'gap: {t0 - end:.2f} s with no scene before {t0:g} s')
            elif t0 < end - GAP_S: say(f'overlap: starts at {t0:g} s, {end - t0:.2f} s before the scene above ends')
            last_t0, end = t0, t0 + dur
        pics = s.get('pictures')
        if not isinstance(pics, list) or not pics or not all(isinstance(p, dict) for p in pics): say('no pictures'); continue
        secs = [number(p.get('seconds')) for p in pics]
        if any(x is None or x <= 0 for x in secs): say(f'a picture has no seconds ({[p.get("seconds") for p in pics]})')
        elif dur is not None and abs(sum(secs) - dur) > SUM_S + 1e-9: say(f'picture seconds add up to {sum(secs):.2f}, the scene lasts {dur:g}')
        spoken = tokens(s.get('spoken'))
        for p in pics:
            f = text_of(p.get('file')); name = pathlib.PurePosixPath(f).name or '(no file)'
            if not f: say('a picture names no file')
            elif f.startswith('visuals/versions/'): say(f'{name}: a candidate version that was not picked ({f}): python3 pipeline/imagery/picks.py confirm places it in visuals/backgrounds')
            elif PLACEHOLDER.search(f): say(f'{name}: a placeholder or not-yet-cleared picture ({f})')
            elif not (video / f).is_file(): say(f'{name}: picture file is missing ({f})')
            else:
                bad = picture_problem(video / f)
                if bad: say(f'{name}: {bad}')
                real = str((video / f).resolve()); names[real].append(at); bytes_of[hashlib.sha256((video / f).read_bytes()).hexdigest()].add(real)
            t = p.get('text') if isinstance(p.get('text'), dict) else {}
            if not text_of(t.get('words')): say(f'{name}: no text')
            else:
                want = tokens(t.get('arrives_on'))
                if not want or not any(spoken[i:i + len(want)] == want for i in range(len(spoken))): say(f'{name}: arrives_on {t.get("arrives_on")!r} is not in what the scene says')
                if BLANK_WORDS.search(t['words']): say(f'{name}: the text is a placeholder ({t["words"]!r})')
            credit = text_of(p.get('credit'))
            if not credit: say(f'{name}: no credit')
            elif f.startswith('visuals/archive/') and not credit.startswith('Photo:'): say(f'{name}: an archive picture credited {credit!r}, not "Photo: ..."')
            elif f and not f.startswith('visuals/archive') and not credit.startswith(MADE): say(f'{name}: a made picture credited {credit!r}, not {" or ".join(MADE)}')
    for real, at in names.items():
        if len(at) > 1: fails.append(f'{pathlib.Path(real).name}: used {len(at)} times ({", ".join(at[:4])})')
    for same in bytes_of.values():
        if len(same) > 1: fails.append(f'the same picture under {len(same)} names: {", ".join(sorted(pathlib.Path(x).name for x in same)[:4])}')
    return fails


def check_words(scenes, path):
    """-> ([WARN lines], summary). narration_words.json: {"words": [[word, start s, end s, passage], ...]}."""
    try:
        rows = json.loads(pathlib.Path(path).read_text())['words']; stream, start = '', []
        for w in rows:
            c = squash(w[0]); stream += c; start += [float(w[1])] * len(c)
        finish = float(rows[-1][2])
    except (OSError, ValueError, KeyError, IndexError, TypeError) as e: return [f'the narration words {path} cannot be read ({type(e).__name__}): NO time was checked'], 'WORDS: nothing checked'
    warns = []; cursor = 0; deltas = []; lost = 0
    for s in scenes:
        said = squash(s.get('spoken')); i = stream.find(said, cursor) if said else -1
        if i < 0: i = stream.find(squash(' '.join(str(s.get('spoken', '')).split()[:3])), cursor)
        lo = i if i >= 0 else cursor
        if i >= 0: cursor = i      # the next scene is looked for from here on
        for p in s.get('pictures') or []:
            t = p.get('text') or {}; want = squash(t.get('arrives_on')); at = number(t.get('at_about_s')); name = f'{s.get("scene")} {pathlib.PurePosixPath(str(p.get("file"))).name}'
            j = stream.find(want, lo) if want else -1
            if j < 0 or at is None or j > lo + len(said) + 200: lost += 1; warns.append(f'{name}: {t.get("arrives_on")!r} not found in the narration near this scene (or no at_about_s): time not checked'); continue
            d = at - start[j]; deltas.append(d)
            if abs(d) > LATE_S: warns.append(f'{name}: {t.get("arrives_on")!r} is spoken at {start[j]:.1f} s, at_about_s says {at:g} ({d:+.1f} s)')
    ends = [number(s.get('t0')) + number(s.get('dur')) for s in scenes if number(s.get('t0')) is not None and number(s.get('dur')) is not None]
    if ends and abs(max(ends) - finish) > 1.0: warns.append(f'the plan ends at {max(ends):.1f} s, the last spoken word at {finish:.1f} s')
    off = sum(abs(d) > LATE_S for d in deltas)
    return warns, f'WORDS: offset 0.00 s (both are video time); {len(deltas)} texts timed, {off} more than {LATE_S} s off (worst {max(map(abs, deltas), default=0):.1f} s), {lost} not found'


def flashes(luma):
    """[(time s, mean brightness)] -> the times of sudden bright frames that fall back again."""
    out = []; i = 1
    while i < len(luma):
        t, y = luma[i]; before = luma[i - 1][1]
        if y - before >= FLASH_JUMP:
            back = next((k for k in range(i + 1, len(luma)) if luma[k][0] - t <= FLASH_S and y - luma[k][1] >= (y - before) / 2), None)
            if back is not None: out.append(t); i = back
        i += 1
    return out


def measure(video):
    """-> (duration s, [cut times], [flash times]); a RuntimeError when ffmpeg cannot measure the file."""
    import tempfile
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render/engine')); import heavylock
    heavylock.acquire('scene_check film')      # Q12: it decodes a whole video
    with tempfile.TemporaryDirectory() as d:
        # Every frame goes through one chain and out: newer ffmpeg versions fail an output that gets no frame (a film with no hard cut), so the cut limit is applied here, not in the filter.
        graph = (f"select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file={d}/c.txt,"
                 f"scale=160:90,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file={d}/y.txt")
        r = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(video), '-map', '0:v:0', '-vf', graph, '-f', 'null', '-'], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(f'ffmpeg failed on {video}: {r.stderr.strip()[-200:]}')
        y = pathlib.Path(d, 'y.txt').read_text(); c = pathlib.Path(d, 'c.txt').read_text()
    times = lambda text: [float(x) for x in re.findall(r'pts_time:([0-9.]+)', text)]
    luma = list(zip(times(y), (float(x) for x in re.findall(r'YAVG=([0-9.]+)', y))))
    if len(luma) < 2: raise RuntimeError(f'no frames were read from {video}')
    scores = [float(x) for x in re.findall(r'scene_score=([0-9.]+)', c)]
    if len(scores) != len(luma): raise RuntimeError(f'{len(scores)} cut scores for {len(luma)} frames in {video}')
    cuts = [t for t, x in zip(times(c), scores) if x > CUT_SCORE]
    return luma[-1][0] + (luma[-1][0] - luma[-2][0]), cuts, flashes(luma)


def film_report(duration, cuts, flash):
    """-> (lines). A rate is per minute of the video; every whole minute is also judged alone, so a busy opening cannot hide in a long film."""
    out = [f'FILM: {duration:.1f} s; {len(cuts)} hard cut(s), {len(cuts) * 60 / duration:.1f} a minute; {len(flash)} flash(es), {len(flash) * 60 / duration:.1f} a minute']
    for what, times, limit in (('hard cuts', cuts, CUTS_A_MINUTE), ('flashes', flash, FLASHES_A_MINUTE)):
        by = collections.Counter(int(t // 60) for t in times)
        if duration > 60: out.append(f'  {what} by minute: ' + ' '.join(str(by[m]) for m in range(int((duration - 1e-6) // 60) + 1)))
        rate = len(times) * 60 / max(duration, 30)      # a clip of a few seconds is not judged as if it were all like that
        if rate > limit: out.append(f'WARN: {what} at {rate:.1f} a minute, over {limit:g}')
        else:
            worst = max(by.items(), key=lambda x: x[1], default=(0, 0))
            if worst[1] > limit: out.append(f'WARN: {worst[1]} {what} in minute {worst[0] + 1}, over {limit:g}')
    return out


def quiet_end(path):
    """seconds the last picture holds after the last word (the scene file's `end: tail_s`), 0 without one"""
    import yaml
    d = yaml.safe_load(pathlib.Path(path).read_text()); d = d.get('end') if isinstance(d, dict) else None
    return number(d.get('tail_s')) or 0.0 if isinstance(d, dict) else 0.0


def main(a):
    flag = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    if len(a) >= 2 and a[0] == 'film':
        try: print('\n'.join(film_report(*measure(a[1])))); return 0
        except (RuntimeError, OSError) as e: print(f'FAIL: {e}'); return 1
    if len(a) < 2 or a[0] != 'plan' or not flag('--video'): sys.exit(__doc__)
    video = pathlib.Path(flag('--video'))
    if not pathlib.Path(a[1]).exists() and not (video / 'visuals/SCENES.yaml').exists(): print(f'SCENES: {video.name} has no scene plan: nothing to check'); return 0
    scenes, why = load_scenes(a[1])
    if why: print(f'FAIL: {why}\nSCENES: FAIL'); return 1
    fails = check_plan(scenes, video); warns, info = check_words(scenes, flag('--words')) if '--words' in a else ([], 'WORDS: not asked (--words): no time was checked')
    hold = quiet_end(a[1])
    if hold < END_S: warns.append(f"the last picture holds {hold:g} s after the last word: YouTube's end screen needs at least {END_S:g} (end: tail_s: 8 in the scene file; lesson 232)")
    for l in fails: print('FAIL:', l)
    for l in warns: print('WARN:', l)
    print(info)
    print(f'SCENES: {"FAIL" if fails else "PASS"} ({len(scenes)} scenes, {sum(len(s.get("pictures") or []) for s in scenes)} pictures; {len(fails)} FAIL, {len(warns)} WARN)')
    return 1 if fails else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
