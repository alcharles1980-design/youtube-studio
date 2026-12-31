#!/usr/bin/env python3
"""Does the narration file agree with its timing file? (review 05 #3 and #4, 14 Dec 2026)

The renderer pads the audio (apad), so a narration that is shorter or longer than the sentences it was timed from drifts
the pictures against the voice without any error. This check compares each narration wav with the last end time
(t0 + dur) of its sentences file, and the hook's picture durations (hook_durs.json) with the hook wav. Difference over
0.5 s = FAIL. It also chooses THE narration file for a video, so the opening test and the full render play the same one:
  hook: voice/hook_mix.wav if it exists, else voice/hook.wav (video folder), else WORK/voice/hook.wav, else Hugging Face
  body: voice/body.wav (video folder), else WORK/voice/body.wav, else Hugging Face

  python3 pipeline/qa/voice_check.py content/<video> [--work WORK] [--stage opening|render]
Stage opening (default) checks the hook, and the body too when body.wav and body_sentences.json are both there; render needs both.
Exit 1 on a mismatch, a missing file, or ffprobe failing. Prints the sha256 of every file it chose."""
import difflib, hashlib, json, pathlib, re, subprocess, sys

TOL = 0.5          # seconds
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import legacy_exceptions


def wav_seconds(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True, timeout=120)
    try: return float(r.stdout.strip())
    except ValueError: raise SystemExit(f'VOICE CHECK: ffprobe could not read the length of {path} ({r.stderr.strip()[:120]}): is the file complete?')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def sentences_end(path):
    rows = json.load(open(path))
    if not rows: raise SystemExit(f'VOICE CHECK: {path} has no sentences')
    return max(r['t0'] + r['dur'] for r in rows)


def compare(label, wav_s, end_s, tol=TOL):
    """-> (ok, line)"""
    d = wav_s - end_s
    ok = abs(d) <= tol
    return ok, f"{'PASS' if ok else 'FAIL'} {label}: narration {wav_s:.2f} s, timings end {end_s:.2f} s, difference {d:+.2f} s (limit {tol} s)" + ('' if ok else ': the voice and the timing file are from different runs; voice the part again (assemble.py) or restore the right wav')


def compare_hook(label, wav_s, end_s, video, out):
    """compare() for the hook, with the video's declared 'voice_length' exception (legacy_exceptions.py; the pilot's hook is 0.51 s long): the exception
    allows exactly the declared difference (+/- 0.005 s) and prints a NOTE; any other difference still fails. -> (ok, line)"""
    ok, line = compare(label, wav_s, end_s)
    if ok: return ok, line
    ex = legacy_exceptions.match(video, 'voice_length', part='hook')
    if ex and abs((wav_s - end_s) - ex['allow_diff_s']) <= 0.005:
        out.append(legacy_exceptions.note(ex)); return True, line.replace('FAIL', 'PASS', 1).split(': the voice')[0] + ' (declared exception)'
    return ok, line


def media_folder(media_json):
    """The folder on Hugging Face that media.json names, or a stop when it is still the template's placeholder (review 05 #12): every tool that reads it uses this."""
    mj = pathlib.Path(media_json)
    if not mj.exists(): raise SystemExit(f'MEDIA: {mj} is missing: copy content/_template/media.json and fill in the folder')
    m = json.load(open(mj)); f = m.get('folder', '')
    if not f or '<' in f or '>' in f: raise SystemExit(f'MEDIA: {mj} still has the placeholder folder {f!r}: set it to "videos/<the video folder name>/" (python3 scripts/engine.py start does this), then upload the media to it')
    return f if f.endswith('/') else f + '/'


def pick_narration(video, work=None, part='hook', download=True):
    """The one narration file for `part` ('hook' or 'body'). Hook prefers voice/hook_mix.wav (effects and punches). Returns a Path or None."""
    video = pathlib.Path(video); work = pathlib.Path(work) if work else None
    names = ['hook_mix.wav', 'hook.wav'] if part == 'hook' else ['body.wav']
    for n in names:
        if (video / 'voice' / n).exists(): return video / 'voice' / n
    if work:
        for n in names:
            if (work / 'voice' / n).exists(): return work / 'voice' / n
    if not download: return None
    mj = video / 'media.json'
    if not mj.exists(): return None
    m = json.load(open(mj)); folder = media_folder(mj)
    try: from huggingface_hub import hf_hub_download     # needed only to fetch a narration that is not on disk
    except ImportError: raise SystemExit('VOICE CHECK: the narration is not on disk and huggingface_hub is not installed (pip install huggingface_hub) to fetch it')
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'imagery'))
    import media_sync
    files = m.get('files') or {}
    for n in names:      # the newest RECORDED cut (voice/v<N>/final/<n>, checked by its sha256): the hub's plain voice/<n> may be an older one (29 Dec 2026, v6)
        key = media_sync.newest_voice(files, n); want = (files.get(key) or {}).get('sha256') if isinstance(files.get(key), dict) else None
        try:
            got = pathlib.Path(hf_hub_download(m['repo_id'], folder + key, repo_type='dataset', local_dir=(work or video) / 'hf'))
            if want and sha256(got) != want: raise SystemExit(f'VOICE CHECK: {key} on the hub is not the file media.json records')
            return got
        except Exception as e:
            last = e
    raise SystemExit(f'VOICE CHECK: no {part} narration on disk or on Hugging Face ({type(last).__name__}): run the voice step or fetch it')


RECORD_FILES = {'opening': ['voice/hook_durs.json', 'voice/hook_words.json', 'voice/hook_sentences.json', 'voice/hook_punch.json', 'voice/hook_sfx.json', 'visuals/hook_page.py', 'script.md'],
                'render': ['voice/lines.json', 'voice/sentences.json', 'voice/hook_sentences.json', 'voice/body_sentences.json', 'visuals/spec.py', 'visuals/hook_page.py', 'script.md']}


def narration_source(path, video, work=None):
    """Where a chosen narration file came from, in words: the video folder, the WORK folder, or a Hugging Face download."""
    p = pathlib.Path(path).resolve(); v = pathlib.Path(video).resolve()
    if v in p.parents and 'hf' not in p.relative_to(v).parts[:1]: return 'the video folder (voice/)'
    if work and pathlib.Path(work).resolve() in p.parents:
        return 'Hugging Face (downloaded into WORK/hf)' if 'hf' in p.relative_to(pathlib.Path(work).resolve()).parts[:1] else 'the WORK folder (voice/)'
    return 'Hugging Face (downloaded copy)' if 'hf' in p.parts else str(p.parent)


def input_record(video_dir, mode, narration=None):
    """sha256 of every input file a rendered video is made from (the ones that exist), and of the narration files actually chosen when they live in the
    video folder (hook_mix.wav or hook.wav, body.wav). A fresh clone has new modification times, so freshness is judged on content: render_video.py writes
    this record beside the video; scripts/pre_albert.py compares it with the files as they are now."""
    v = pathlib.Path(video_dir)
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import versions
    out = {n: sha256(v / n) for n in RECORD_FILES[mode] + versions.scene_screen_files(v) if (v / n).exists()}
    for part in ('hook', 'body') if mode == 'render' else ('hook',):
        p = (narration or {}).get(part) or pick_narration(v, None, part, download=False)
        if p and pathlib.Path(p).is_file() and v.resolve() in pathlib.Path(p).resolve().parents: out[str(pathlib.Path(p).resolve().relative_to(v.resolve()))] = sha256(p)
    return out


def opening_inputs(video_dir):
    """What the opening is made of, by content: input_record(opening) and every voice/hook* file (gaps and sentences too). pre_albert.py keeps it and status_sync.py compares."""
    v = pathlib.Path(video_dir)
    return {**input_record(v, 'opening'), **hook_files(v)}


PICTURES = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg', '.mp4', '.mov', '.webm')


def pictures_sha(video_dir):
    """One sha over every picture and clip under visuals/ and clips/ (candidates in versions/ left out): git ignores many, so nothing else records them."""
    v = pathlib.Path(video_dir)
    files = sorted(p for d in ('visuals', 'clips') for p in (v / d).rglob('*') if p.suffix.lower() in PICTURES and p.is_file() and not {'versions', '__pycache__'} & set(p.relative_to(v).parts))
    return hashlib.sha256('\n'.join(f'{p.relative_to(v)} {sha256(p)}' for p in files).encode()).hexdigest()[:24]


def has_narration(inputs): return any(n in (inputs or {}) for n in ('voice/hook_mix.wav', 'voice/hook.wav'))


def hook_files(video_dir):
    v = pathlib.Path(video_dir)
    return {str(p.relative_to(v)): sha256(p) for p in sorted((v / 'voice').glob('hook*')) if p.is_file()}


def film_facts(video_dir, cut):
    """What review.py keeps about the opening film it hands the reviewer: the film's OWN record (only when that record is of these bytes), and the hook
    files as they were at launch. film_inputs None = nothing shows what the film was made of."""
    rec = {}
    try:
        got = json.loads(pathlib.Path(str(cut) + '.inputs.json').read_text()) if cut else {}
        if got.get('mode') == 'opening' and got.get('film_sha256') == sha256(pathlib.Path(cut)): rec = got
    except (OSError, ValueError, AttributeError): pass
    return dict(film_inputs=rec.get('inputs'), film_sha256=rec.get('film_sha256'), film_pictures=rec.get('pictures'), hook_files=hook_files(video_dir))


def write_record(video_file, video_dir, mode, narration=None, work=None, film_sha256=None):
    """Write <video_file>.inputs.json: named for the film, carrying THAT film's sha256 (pre_albert checks both), the sha256 of every input file, and the
    narration actually used with where it came from (review C 4 and 13). `narration` = {'hook': Path, 'body': Path or None}.
    film_sha256: for a film that is not on this disk (the cloud render's master, hashed by the job that made it)."""
    vf = pathlib.Path(video_file)
    if not film_sha256 and not vf.is_file(): raise SystemExit(f'RECORD: {vf} is not there: write the inputs record after the video exists')
    nar = {part: {'file': pathlib.Path(p).name, 'sha256': sha256(p), 'from': narration_source(p, video_dir, work)} for part, p in (narration or {}).items() if p and pathlib.Path(p).is_file()}
    rec = pathlib.Path(str(vf) + '.inputs.json')
    rec.write_text(json.dumps({'mode': mode, 'film': vf.name, 'film_sha256': film_sha256 or sha256(vf), 'inputs': input_record(video_dir, mode, {k: v for k, v in (narration or {}).items() if v}), 'pictures': pictures_sha(video_dir), 'narration': nar}, indent=1)); return rec


def _key(r, with_say):
    n = lambda t: ' '.join(re.sub(r"[^a-z0-9$%.' ]", ' ', str(t).lower().replace('\u2019', "'")).split())
    return n(r.get('text', '')) + ('|' + n(r.get('say', '')) if with_say else '')


def stale_voice(video, part, voiced):
    """Compare what was voiced (the rows of hook_sentences.json / body_sentences.json) with what the CURRENT script.md says: the spoken lines are rebuilt in memory
    (pipeline/voice/prep_lines.py with the video's own pronounce.json) and set side by side with the voiced rows (text, and the spoken form when the voiced rows record it).
    -> None when script.md is not there, else (changed, total, first_three) where changed counts voiced lines that no longer match (an added or removed line counts)."""
    video = pathlib.Path(video); sp = video / 'script.md'
    if not sp.exists(): return None
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'voice'))
    import prep_lines, hookcount
    prep_lines.load_pron(video / 'voice/pronounce.json'); cur = prep_lines.prep(sp.read_text())
    h = hookcount.hook_count(video, rows=cur)
    cur = [r for r in cur if (r['p'] < h) == (part == 'hook')]
    with_say = bool(voiced) and all('say' in r for r in voiced)
    a, b = [_key(r, with_say) for r in voiced], [_key(r, with_say) for r in cur]
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != 'equal']
    changed = sum(max(i2 - i1, j2 - j1) for _, i1, i2, j1, j2 in ops)
    first = []
    for _, i1, i2, j1, j2 in ops:
        first += [('now: ' + cur[j].get('text', '')[:70]) for j in range(j1, j2)] + [('voiced, gone now: ' + voiced[i].get('text', '')[:70]) for i in range(i1 + (j2 - j1), i2)]
    return changed, max(len(a), len(b)), first[:3]


def stale_line(video, part, rows):
    """-> (ok, line) for one part. A FAIL says: stale voice: N of M lines changed since voicing, and names the first three."""
    try: r = stale_voice(video, part, rows)
    except SystemExit as e: return False, f'FAIL {part}: stale-voice check could not run ({e})'
    if r is None: return True, f'NOTE {part}: no script.md in the video folder, so the voice was not compared with the script'
    n, m, first = r
    if n == 0: return True, f'PASS {part} voice matches the current script ({m} lines, by text and by spoken form where the voiced rows record it)'
    return False, f'FAIL {part}: stale voice: {n} of {m} lines changed since voicing; first: ' + ' | '.join(first) + ': voice the part again (the narration and its timing file were made from an older script)'


def length_faults(video, work=None):
    """-> FAIL lines where a narration on this disk and its timing file differ in length (cloudpics_review1:F2: a voice that does not belong to the timings films a wrong
    film). No script comparison: a pack of a rewritten script over the old voice is a legitimate preview. A part with no sound or no timing file is not judged here."""
    video = pathlib.Path(video); out = []
    for part in ('hook', 'body'):
        wav = pick_narration(video, work, part, download=False); tim = video / f'voice/{part}_sentences.json'
        if wav is None or not tim.exists(): continue
        if part == 'hook': ok, line = compare_hook('hook', wav_seconds(wav), sentences_end(tim), video, out)
        else: ok, line = compare('body', wav_seconds(wav), sentences_end(tim))
        if not ok: out.append(line)
    return [l for l in out if l.startswith('FAIL')]


def check(video, work=None, stage='opening', hook=None, body=None):
    """-> (ok, lines). Never downloads (pass hook / body paths that pick_narration already fetched); a missing file is a FAIL (render) or a skipped body (opening)."""
    video = pathlib.Path(video); v = video / 'voice'; ok_all, out = True, []
    hook = hook or pick_narration(video, work, 'hook', download=False)
    if hook is None: out.append('FAIL hook: no hook narration (voice/hook_mix.wav or voice/hook.wav)'); ok_all = False
    else:
        out.append(f'hook narration: {hook} sha256 {sha256(hook)[:16]}')
        hs = v / 'hook_sentences.json'
        if not hs.exists(): out.append('FAIL hook: voice/hook_sentences.json is missing'); ok_all = False
        else:
            ok, line = stale_line(video, 'hook', json.load(open(hs))); ok_all &= ok; out.append(line)
            ok, line = compare_hook('hook', wav_seconds(hook), sentences_end(hs), video, out); ok_all &= ok; out.append(line)
        hd = v / 'hook_durs.json'
        if hd.exists():
            durs = json.load(open(hd)).get('durs') or []
            ok, line = compare_hook('hook pictures (sum of hook_durs.json)', wav_seconds(hook), sum(durs), video, out); ok_all &= ok; out.append(line)
    body = body or pick_narration(video, work, 'body', download=False); bs = v / 'body_sentences.json'
    if body is None or not bs.exists():
        if stage == 'render': out.append('FAIL body: needs voice/body.wav and voice/body_sentences.json'); ok_all = False
        else: out.append('body not voiced yet (opening stage): body check skipped')
    else:
        out.append(f'body narration: {body} sha256 {sha256(body)[:16]}')
        ok, line = stale_line(video, 'body', json.load(open(bs))); ok_all &= ok; out.append(line)
        ok, line = compare('body', wav_seconds(body), sentences_end(bs)); ok_all &= ok; out.append(line)
    return ok_all, out


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0].startswith('--'): sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    ok, lines = check(a[0], opt('--work'), opt('--stage', 'opening'))
    print('\n'.join(lines)); print('VOICE CHECK: ' + ('PASS' if ok else 'FAIL')); sys.exit(0 if ok else 1)
