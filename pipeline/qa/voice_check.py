#!/usr/bin/env python3
"""Does the narration file agree with its timing file? (review 05 #3 and #4, 14 Dec 2026)

The renderer pads the audio (apad), so a narration that is shorter or longer than the sentences it was timed from drifts
the pictures against the voice without any error. This check compares each narration wav with the last end time
(t0 + dur) of its sentences file, and the hook's picture durations (hook_durs.json) with the hook wav. Difference over
0.5 s = FAIL. It also chooses THE narration file for a video, so the opening test and the full render play the same one:
  hook: in the video folder, then WORK/voice: voice/hook_mix.wav, else voice/hook.wav; else Hugging Face. A plain hook.wav of a voice whose mix media.json lists does not stand in for it.
  body: voice/body.wav (video folder), else WORK/voice/body.wav, else Hugging Face
A full render (and the delivery check) uses a narration file only when media.json lists it with the sha256 of exactly its bytes; an opening test warns instead.

  python3 pipeline/qa/voice_check.py content/<video> [--work WORK] [--stage opening|render]
Stage opening (default) checks the hook, and the body too when body.wav and body_sentences.json are both there; render needs both.
Exit 1 on a mismatch, a missing file, or ffprobe failing. Prints the sha256 of every file it chose."""
import difflib, hashlib, json, os, pathlib, re, shlex, subprocess, sys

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


def listing(video):
    """the "files" of the video's media.json ({} when there is none). One that cannot be read is a stop: it is not known what the narration should be"""
    mj = pathlib.Path(video) / 'media.json'
    if not mj.exists(): return {}
    try: return dict(json.loads(mj.read_text()).get('files', {}))
    except (OSError, ValueError, TypeError, AttributeError): raise SystemExit(f'VOICE CHECK: {mj} cannot be read, so it is not known which narration this video should have')


def listed_sha(video, name):
    """the sha256 media.json lists for voice/<name>, or None: not listed, a plain string, or a sum that is not 64 hex characters. An empty or broken sum never counts as a match, nor as a difference."""
    e = listing(video).get('voice/' + name)
    s = e.get('sha256') if isinstance(e, dict) else None
    return s if isinstance(s, str) and re.fullmatch(r'[0-9a-f]{64}', s) else None


# ---------- THE remedies. Every command that lists narration is printed from here, with the real paths of the case; where no command can help, none is printed ----------
NARRATION_CMD = 'python3 pipeline/render/cloud_tail.py narration'


def list_command(video, files):
    """-> the command that lists exactly these files (and no other) for this video"""
    return ' '.join([NARRATION_CMD] + [shlex.quote(os.path.abspath(p)) for p in (video, *files)])


def remedy(video, files, lead='List it first', then=''):
    """files: the narration files whose bytes are in use. -> '<lead>: <command naming them>  <then>', or one sentence of what to do by hand when the command could not do it"""
    video = pathlib.Path(video); need = [pathlib.Path(f) for f in files]
    if not (video / 'media.json').exists(): return f'{video}/media.json is missing, so nothing can be listed: copy content/_template/media.json there, fill in the folder, and run this again.'
    try: media_folder(video / 'media.json')
    except SystemExit as e: return f'{e}.'
    listed = listing(video)
    for f in [f for f in need if f.name == 'hook_mix.wav']:      # the plain hook of a mix is listed with it: it is what tells this voice from another
        plain = f.with_name('hook.wav')
        if any(x.name == 'hook.wav' for x in need): continue
        if plain.is_file():
            if listed_sha(video, 'hook.wav') != sha256(plain): need.append(plain)
        elif 'voice/hook.wav' in listed and not listed_sha(video, 'hook.wav'):
            return f'No command can list it while media.json names voice/hook.wav without a usable sha256 and no hook.wav lies beside {f}: put the plain hook.wav of this voice there, or delete the voice/hook.wav entry from media.json, then run this again.'
    names = {f.name for f in need}
    if 'hook.wav' in names and 'hook_mix.wav' not in names and 'voice/hook_mix.wav' in listed and not listed_sha(video, 'hook.wav'):
        return 'No command can list it while media.json lists hook_mix.wav and nothing shows that this hook.wav is another voice: if this voice has no effects mix, delete the voice/hook_mix.wav entry from media.json; else put the mix beside it. Then run this again.'
    return f'{lead}: {list_command(video, need)}  {then}'.rstrip()


def film_narration(video, film, part, nr):
    """the pre-delivery check, on the narration a film's record names: -> None when media.json lists those bytes, else one line with what to do"""
    video, work = pathlib.Path(video), pathlib.Path(film).parent; name = pathlib.Path(str(nr['file'])).name; want = nr['sha256']
    head = f"VOICE-FILM: the film's {part} narration ({name} sha256 {want[:12]}) is not what media.json lists under that name"
    try:
        if listed_sha(video, name) == want: return None
        own = video / 'voice' / name
        places = [own, work / 'voice' / name, *sorted(work.glob(f'hf/**/voice/{name}')), *sorted(video.glob(f'hf/**/voice/{name}'))]
        held = next((f for f in places if f.is_file() and sha256(f) == want), None)
        if held is None: return f'{head}: no file with those bytes is on this machine, so nothing can list them: film again with the listed narration'
        if own.is_file() and sha256(own) != want: return f"{head}: film again ({own} is another file than the one in the film; if the film's file is the right one, move that one away and run this check again: the line then names the command)"
        return f"{head}: film again with the listed narration, or, if the film's file is the right one: " + remedy(video, [held], 'list it')
    except SystemExit as e: return f'{head}: {e}'


def refuse_unnamed_mix(video, work=None):
    """a listed effects mix (and the plain hook listed beside it) must name its bytes, or nothing can tell the right file from another"""
    files = listing(video)
    if 'voice/hook_mix.wav' not in files: return
    both = [n for n in ('hook_mix.wav', 'hook.wav') if 'voice/' + n in files]
    unnamed = [n for n in both if not listed_sha(video, n)]
    if not unnamed: return
    folders = [pathlib.Path(video)] + ([pathlib.Path(work)] if work else [])
    here = [next((d / 'voice' / n for d in folders if (d / 'voice' / n).is_file()), None) for n in both]
    head = f"VOICE CHECK: {video}/media.json lists {' and '.join('voice/' + n for n in unnamed)} without a sha256 (a plain string?) and an effects mix is listed"
    if here[0] and len(here) == 2 and here[0].with_name('hook.wav').is_file(): here[1] = here[0].with_name('hook.wav')      # the plain hook of a mix is the one beside it
    if all(here): raise SystemExit(f"{head}. {remedy(video, here, 'List the narration first')}")
    absent = ' or '.join('voice/' + n for n, f in zip(both, here) if not f)
    raise SystemExit(f"{head}, and no {absent} is in {' or '.join(map(str, folders))}, so no command can name its bytes: put it into {video}/voice/ and run this again, or delete its entry from media.json if this voice has none.")


def mix_is_listed_for(video, hook):
    """does media.json list an effects mix for the voice of this plain hook.wav? (no listed hook.wav: yes; a listed hook.wav with other bytes: no, this is a new voice)"""
    if not listed_sha(video, 'hook_mix.wav'): return False
    return listed_sha(video, 'hook.wav') in (None, sha256(hook))


def not_the_listed(video, path):
    """THE RULE (docs/CLOUD_TAIL.md): this narration file is used by a full render and by the delivery check only when media.json lists voice/<its name> with the sha256 of exactly
    these bytes. -> None when that is proven, else one line: why not, and what to do. Anything that cannot be proven is refused, never guessed from names."""
    path = pathlib.Path(path); name = path.name; files = listing(video); want = listed_sha(video, name)
    if want and sha256(path) == want: return None
    if want:
        return (f'{path} (sha256 {sha256(path)[:12]}) is NOT the {name} media.json lists (sha256 {want[:12]}). If it is an old file, move it away: the listed one is then used. '
                + remedy(video, [path], 'If this is the new voice, list it first', '(it REPLACES the listed file)'))
    if 'voice/' + name in files:
        return f'{path}: media.json lists voice/{name} without a sha256, so nothing can tell this file from another. ' + remedy(video, [path], 'List its bytes first', '(it says so when it replaces the file on the dataset)')
    other = [n for n in ('hook_mix.wav', 'hook.wav') if n != name and 'voice/' + n in files] if name.startswith('hook') else []
    if other:
        return f'{path} is listed nowhere, but media.json lists {other[0]} for this part. If it is an old file, move it away. ' + remedy(video, [path], 'If this is the new file, list it first')
    return f'{path} is listed nowhere in media.json, so nothing proves it is the narration of this video. ' + remedy(video, [path])


def pick_narration(video, work=None, part='hook', download=True, listing_it=False):
    """The one narration file for `part` ('hook' or 'body'). Hook prefers voice/hook_mix.wav (effects and punches). Returns a Path or None.
    listing_it: the narration command, which is what writes a missing sha256, so it is not stopped for one."""
    video = pathlib.Path(video); work = pathlib.Path(work) if work else None
    names = ['hook_mix.wav', 'hook.wav'] if part == 'hook' else ['body.wav']
    stood_in = False
    if part == 'hook' and not listing_it: refuse_unnamed_mix(video, work)
    for base in [video] + ([work] if work else []):
        for n in names:
            f = base / 'voice' / n
            if not f.exists(): continue
            if n == 'hook.wav' and mix_is_listed_for(video, f):
                stood_in = True; print(f'VOICE CHECK: {f} is not used: media.json lists hook_mix.wav for this voice', flush=True); continue
            if n == 'hook_mix.wav' and stood_in and listed_sha(video, n) != sha256(f):      # an old run folder: not this voice's mix
                print(f"VOICE CHECK: {f} is not used: it is not the listed hook_mix.wav. {remedy(video, [f], 'If it is the new mix, list it')}", flush=True); continue
            return f
    if not download: return None
    mj = video / 'media.json'
    if not mj.exists(): return None
    listing(video); m = json.load(open(mj)); folder = media_folder(mj)
    try: from huggingface_hub import hf_hub_download     # needed only to fetch a narration that is not on disk
    except ImportError: raise SystemExit('VOICE CHECK: the narration is not on disk and huggingface_hub is not installed (pip install huggingface_hub) to fetch it')
    files = m.get('files', {}); listed = [n for n in names if isinstance(files.get('voice/' + n), dict)]      # what media.json lists wins, by name and by sha256
    if stood_in: listed = ['hook_mix.wav']
    for n in listed or names:
        try: f = pathlib.Path(hf_hub_download(m['repo_id'], folder + 'voice/' + n, repo_type='dataset', local_dir=(work or video) / 'hf'))
        except Exception as e:
            if n in listed: raise SystemExit(f'VOICE CHECK: voice/{n} is listed in media.json but could not be fetched ({type(e).__name__}): run the same command again')      # never swapped for another file
            last = e; continue
        want = listed_sha(video, n) if n in listed else None
        if want and sha256(f) != want: raise SystemExit(f'VOICE CHECK: voice/{n} on Hugging Face is not the narration media.json lists (sha256 {want[:12]}): put the file with that sha256 into {video}/voice/ and run this again')
        return f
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
    out = {n: sha256(v / n) for n in RECORD_FILES[mode] if (v / n).exists()}
    for part in ('hook', 'body') if mode == 'render' else ('hook',):
        p = (narration or {}).get(part) or pick_narration(v, None, part, download=False)
        if p and pathlib.Path(p).is_file() and v.resolve() in pathlib.Path(p).resolve().parents: out[str(pathlib.Path(p).resolve().relative_to(v.resolve()))] = sha256(p)
    return out


def write_record(video_file, video_dir, mode, narration=None, work=None, film_sha256=None):
    """Write <video_file>.inputs.json: named for the film, carrying THAT film's sha256 (pre_albert checks both), the sha256 of every input file, and the
    narration actually used with where it came from (review C 4 and 13). `narration` = {'hook': Path, 'body': Path or None}.
    film_sha256: for a film that is not on this disk (the cloud render's master, hashed by the job that made it)."""
    vf = pathlib.Path(video_file)
    if not film_sha256 and not vf.is_file(): raise SystemExit(f'RECORD: {vf} is not there: write the inputs record after the video exists')
    nar = {part: {'file': pathlib.Path(p).name, 'sha256': sha256(p), 'from': narration_source(p, video_dir, work)} for part, p in (narration or {}).items() if p and pathlib.Path(p).is_file()}
    rec = pathlib.Path(str(vf) + '.inputs.json')
    rec.write_text(json.dumps({'mode': mode, 'film': vf.name, 'film_sha256': film_sha256 or sha256(vf), 'inputs': input_record(video_dir, mode, {k: v for k, v in (narration or {}).items() if v}), 'narration': nar}, indent=1)); return rec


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


def check(video, work=None, stage='opening', hook=None, body=None):
    """-> (ok, lines). Never downloads (pass hook / body paths that pick_narration already fetched); a missing file is a FAIL (render) or a skipped body (opening)."""
    video = pathlib.Path(video); v = video / 'voice'; ok_all, out = True, []
    hook = hook or pick_narration(video, work, 'hook', download=False)
    if hook is None:
        plain = next((f for f in [d / 'voice/hook.wav' for d in [video] + ([pathlib.Path(work)] if work else [])] if f.exists()), None)
        out.append(f'FAIL hook: {plain} is here, but media.json lists hook_mix.wav for this voice and that file is not here: copy the listed mix into {v}/, then render again so the film\'s record names it'
                   if plain and listed_sha(video, 'hook_mix.wav') else 'FAIL hook: no hook narration (voice/hook_mix.wav or voice/hook.wav)')
        ok_all = False
    else:
        out.append(f'hook narration: {hook} sha256 {sha256(hook)[:16]}')
        other = not_the_listed(video, hook)
        if other: out.append(('FAIL hook: ' if stage == 'render' else 'WARN hook: ') + other); ok_all &= stage != 'render'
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
        other = not_the_listed(video, body)
        if other: out.append(('FAIL body: ' if stage == 'render' else 'WARN body: ') + other); ok_all &= stage != 'render'
        ok, line = stale_line(video, 'body', json.load(open(bs))); ok_all &= ok; out.append(line)
        ok, line = compare('body', wav_seconds(body), sentences_end(bs)); ok_all &= ok; out.append(line)
    return ok_all, out


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0].startswith('--'): sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    ok, lines = check(a[0], opt('--work'), opt('--stage', 'opening'))
    print('\n'.join(lines)); print('VOICE CHECK: ' + ('PASS' if ok else 'FAIL')); sys.exit(0 if ok else 1)
