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
import contextlib, difflib, hashlib, json, os, pathlib, re, shlex, shutil, subprocess, sys

TOL = 0.5          # seconds
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import legacy_exceptions


def wav_seconds(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.abspath(path)], capture_output=True, text=True, timeout=120)      # absolute: a relative path that begins with a dash is not an option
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
    f = read_media(mj).get('folder', '')
    if not isinstance(f, str): raise SystemExit(f'MEDIA: the "folder" of {mj} is not text ({f!r}): set it to "videos/<the video folder name>/" (python3 scripts/engine.py start does this)')
    if not f or '<' in f or '>' in f: raise SystemExit(f'MEDIA: {mj} still has the placeholder folder {f!r}: set it to "videos/<the video folder name>/" (python3 scripts/engine.py start does this), then upload the media to it')
    if not re.fullmatch(r'[\w.-]+(/[\w.-]+)*/?', f) or '..' in f.split('/'):
        raise SystemExit(f'MEDIA: the "folder" of {mj} is not a folder path on the dataset ({f!r}): letters, digits, dot, dash and underscore, parts joined by single slashes, no slash in front, no "..", no spaces. '
                         'Set it to "videos/<the video folder name>/", then run this again')
    return f if f.endswith('/') else f + '/'


def read_media(mj):
    """media.json as the JSON object it must be, or a stop in words: an empty file, text that is not JSON, a list or a number where the object should be are all 'cannot be read'"""
    def once(pairs):
        seen = set()
        for k, _ in pairs:
            if k in seen: raise SystemExit(f'MEDIA: {mj} names "{k}" twice in one object, so one of the two would be dropped without a word: keep one (a merge by hand?), then run this again')
            seen.add(k)
        return dict(pairs)
    try: m = json.loads(pathlib.Path(mj).read_text(), object_pairs_hook=once)
    except (OSError, ValueError) as e: m = e
    if not isinstance(m, dict): raise SystemExit(f'MEDIA: {mj} cannot be read as a JSON object ({type(m).__name__}), so it is not known which narration this video should have: repair it (git checkout -- brings back the committed file), then run this again')
    return m


DEFAULT_REPO = 'Greattests/youtube-studio-media'


def media_repo(media_json, default=None):
    """the dataset that media.json names ("repo_id"); DEFAULT_REPO when it names none, the same for every caller (the command, the fetch, the delivery check, deliver.py); a stop in words when it is not a dataset name"""
    r = read_media(media_json).get('repo_id', DEFAULT_REPO)
    if not isinstance(r, str) or not re.fullmatch(r'[\w.-]+/[\w.-]+', r): raise SystemExit(f'MEDIA: the "repo_id" of {media_json} is not a dataset name ({r!r}): set it to "<owner>/<dataset>" as in content/_template/media.json, then run this again')
    return r


def listing(video):
    """the "files" of the video's media.json ({} when there is none). One that cannot be read is a stop: it is not known what the narration should be"""
    mj = pathlib.Path(video) / 'media.json'
    if not mj.exists(): return {}
    files = read_media(mj).get('files', {})
    if not isinstance(files, dict): raise SystemExit(f'MEDIA: the "files" of {mj} cannot be read as a JSON object ({type(files).__name__}), so it is not known which narration this video should have: repair it (git checkout -- brings back the committed file), then run this again')
    return dict(files)


@contextlib.contextmanager
def list_lock(mj, who='narration'):
    """ONE writer at a time reads, changes and writes this media.json: every tool that writes the list takes this lock around its read-change-write (an upload of minutes is never under it).
    The lock is on the folder that holds the list (flock on the directory): no lock file is made, and it does not depend on TMPDIR, so two tools started in different environments exclude each other.
    Where the folder cannot be locked the tool goes on without the lock and says so."""
    import fcntl
    try: fd = os.open(pathlib.Path(mj).resolve().parent, os.O_RDONLY)
    except OSError as e: fd = None; why = type(e).__name__
    if fd is not None:
        try: fcntl.flock(fd, fcntl.LOCK_EX)
        except OSError as e: os.close(fd); fd = None; why = type(e).__name__
    if fd is None: print(f'{who}: no lock for {mj} could be made ({why}); do not run another command that writes this media.json (narration, deliver) until this one has ended', flush=True); yield; return
    try: yield
    finally: os.close(fd)


def write_list(mj, text):
    """media.json written whole or not at all (a temp file beside it, flushed, then renamed): a reader never meets half a list"""
    mj = pathlib.Path(mj).resolve(); tmp = mj.with_name(f'.{mj.name}.{os.getpid()}.tmp')      # resolved: a media.json that is a link stays a link, and the file it points to is the one written
    try:
        with open(tmp, 'w') as fh: fh.write(text); fh.flush(); os.fsync(fh.fileno())
        os.replace(tmp, mj)
    finally: tmp.unlink(missing_ok=True)


def listed_sha(video, name):
    """the sha256 media.json lists for voice/<name>, or None: not listed, a plain string, or a sum that is not 64 hex characters. An empty or broken sum never counts as a match, nor as a difference."""
    e = listing(video).get('voice/' + name)
    s = e.get('sha256') if isinstance(e, dict) else None
    return s if isinstance(s, str) and re.fullmatch(r'[0-9a-f]{64}', s) else None


# ---------- THE remedies. Every command that lists narration is printed from here, with the real paths of the case; where no command can help, none is printed ----------
NARRATION_CMD = 'python3 pipeline/render/cloud_tail.py narration'
VOICE_NAMES = ('hook_mix.wav', 'hook.wav', 'body.wav')


def list_command(video, files):
    """-> the command that lists exactly these files (and no other) for this video"""
    return ' '.join([NARRATION_CMD] + [shlex.quote(os.path.abspath(p)) for p in (video, *files)])


def list_plan(video, files):
    """THE rule of the narration command, asked of the list as it is now: what would `cloud_tail.py narration <video> <files>` do to media.json?
    -> {'code', 'refuse', 'lists', 'replaces', 'removes', 'seen'}. refuse: None, or the sentence it stops with (code: 'media' the list cannot be used, 'names' the files are not what it takes,
    'mix' it would have to take a listed mix off the list with nothing showing another voice). lists: the names it lists for the first time or gives their bytes; replaces: the names whose
    listed sha256 it replaces; removes: the entries it takes off the list; seen: the entries the plan was made from, as they were (the command asks the plan again after its upload and
    carries it out only when it is still the same plan of the same entries). The command runs on this plan and every remedy is worded from it, so no line names a command that would
    refuse, and each line says everything its command does to the list."""
    video = pathlib.Path(video); files = [pathlib.Path(f) for f in files]; mj = video / 'media.json'
    plan = dict(code=None, refuse=None, lists=[], replaces=[], removes=[], seen={})

    def no(code, why): plan.update(code=code, refuse=why); return plan
    if not mj.exists(): return no('media', f'{mj} is missing, so nothing can be listed: copy content/_template/media.json there, fill in the folder, and run this again.')
    try: folder = media_folder(mj); media_repo(mj, 'owner/dataset'); listed = listing(video)
    except SystemExit as e: return no('media', f'{e}.')
    if folder != f'videos/{video.resolve().name}/':      # a media.json copied from another video would send this narration over THAT video's files
        return no('media', f'{mj} names the dataset folder {folder!r}, which is not this video\'s (videos/{video.resolve().name}/): a list copied from another video? Narration listed now would overwrite that folder\'s files. Set "folder" to "videos/{video.resolve().name}/" and run this again.')
    wrong = [str(f) for f in files if f.name not in VOICE_NAMES or not f.is_file()]
    if wrong or not files or len({f.name for f in files}) != len(files):
        return no('names', f"name each of {', '.join(VOICE_NAMES)} once, as a file that is here ({', '.join(wrong) or ('a name is given twice' if files else 'no file is named')}).")
    sums = {f.name: sha256(f) for f in files}
    plan['seen'] = {k: listed.get(k) for k in ['voice/' + n for n in sums] + (['voice/hook_mix.wav'] if 'hook.wav' in sums else [])}
    if 'hook.wav' in sums and 'hook_mix.wav' not in sums and 'voice/hook_mix.wav' in listed:      # the same voice on a machine that lacks its mix is not a voice without one
        if listed_sha(video, 'hook.wav') in (None, sums['hook.wav']):      # the mix leaves the list only when the list SHOWS another voice: an empty or broken sum shows nothing
            return no('mix', f'{mj} lists hook_mix.wav, no mix is named, and nothing shows that this hook.wav is another voice. If this voice has no effects mix, delete the voice/hook_mix.wav entry from media.json; else name the mix with it (put it beside this hook.wav). Then run this again.')
        plan['removes'].append('voice/hook_mix.wav')
    for n, s in sums.items():
        was = listed_sha(video, n)
        if was is None: plan['lists'].append(n)
        elif was != s: plan['replaces'].append(n)
    return plan


def says(plan):
    """one clause with EVERYTHING the command does to the list: the table test compares it with the list before and after (added, changed, removed)"""
    out = []
    if plan['lists']: out.append('it lists ' + ' and '.join(plan['lists']))
    if plan['replaces']: out.append('it REPLACES the listed ' + ' and '.join(plan['replaces']))
    for e in plan['removes']: out.append(f'it REMOVES {e} from the list: that mix was made from the old hook.wav, so the film plays the plain hook until a new mix is made and listed (if the new voice has its mix already, add that hook_mix.wav to this command instead: nothing is removed then)')
    return '(' + '; '.join(out) + ')' if out else '(media.json lists these bytes already: it changes nothing)'


def remedy(video, files, lead='List it first', then='', film=False):
    """files: the narration files whose bytes are in use. -> '<lead>: <command naming them>  <then> (<everything the command does to the list>)', or one sentence of what to do by hand
    where the command would refuse (list_plan) or would leave the same stop. film: the files are what a finished film holds, so nothing can be put beside them any more."""
    video = pathlib.Path(video); need = [pathlib.Path(f) for f in files]
    plan = list_plan(video, need)
    if plan['code'] == 'media': return plan['refuse']
    listed = listing(video)
    for f in [f for f in need if f.name == 'hook_mix.wav']:      # the plain hook of a mix is listed with it: it is what tells this voice from another
        plain = f.with_name('hook.wav')
        if any(x.name == 'hook.wav' for x in need): continue
        if plain.is_file():
            if listed_sha(video, 'hook.wav') != sha256(plain): need.append(plain)
        elif 'voice/hook.wav' in listed and not listed_sha(video, 'hook.wav'):
            return (f'No command is printed for it: with the mix listed alone a full render would still stop, because media.json names voice/hook.wav without a usable sha256 and no hook.wav lies beside {f} '
                    f'(a mix is listed with the plain hook beside it; nothing shows that a hook.wav in another folder is this voice). Put the plain hook.wav of this voice there, or delete the voice/hook.wav entry from media.json, then run this again.')
    plan = list_plan(video, need)
    if plan['code'] == 'mix':
        return ('No command can list it while media.json lists hook_mix.wav and nothing shows that this hook.wav is another voice: if this voice has no effects mix, delete the voice/hook_mix.wav entry from media.json'
                + ('.' if film else '; else put the mix beside it.') + ' Then run this again.')
    if plan['refuse']: return f"No command can list it: {plan['refuse']}"
    return f'{lead}: {list_command(video, need)}  ' + ' '.join(x for x in (then, says(plan)) if x)


def film_narration(video, film, part, nr):
    """the pre-delivery check, on the narration a film's record names: -> None when media.json lists those bytes, else one line with what to do. A record that names no narration for
    the part, or names it without a file or a sha256, is a line too: nothing then shows which narration is in the film."""
    video, work = pathlib.Path(video), pathlib.Path(film).parent
    name = pathlib.Path(str(nr.get('file') or '')).name if isinstance(nr, dict) else ''; want = nr.get('sha256') if isinstance(nr, dict) else None
    if not name or not isinstance(want, str) or not re.fullmatch(r'[0-9a-f]{64}', want):
        return f"VOICE-FILM: the film's record names no {part} narration with a file name and a sha256, so nothing shows which narration is in the film: film again"
    head = f"VOICE-FILM: the film's {part} narration ({name} sha256 {want[:12]}) is not what media.json lists under that name"
    try:
        if part == 'hook' and name == 'hook.wav' and mix_is_listed_for_sum(video, want):      # the same rule as the render: a plain hook of the listed voice never stands in for its listed mix
            return (f"VOICE-FILM: the film's hook narration is the plain hook.wav (sha256 {want[:12]}), but media.json lists hook_mix.wav for this voice and a full render plays the listed mix: "
                    "film again (if this voice has no effects mix, delete the voice/hook_mix.wav entry from media.json and run this check again)")
        if listed_sha(video, name) == want: return None
        own = video / 'voice' / name
        places = [own, work / 'voice' / name, *sorted(work.glob(f'hf/**/voice/{name}')), *sorted(video.glob(f'hf/**/voice/{name}'))]
        held = next((f for f in places if f.is_file() and sha256(f) == want), None)
        if held is None:
            return (f"{head}: no file with those bytes is in {own.parent} or {work / 'voice'}, nor a fetched copy under hf/ in {video} or {work} (the film's record says it came from "
                    f"{nr.get('from') or 'a place it does not name'}), so nothing can list them: film again with the listed narration")
        if own.is_file() and sha256(own) != want: return f"{head}: film again ({own} is another file than the one in the film; if the film's file is the right one, move that one away and run this check again: the line then names the command)"
        return f"{head}: film again with the listed narration, or, if the film's file is the right one: " + remedy(video, [held], 'list it', film=True)
    except SystemExit as e: return f'{head}: {e}'


def refuse_unnamed_mix(video, work=None):
    """a listed effects mix (and the plain hook listed beside it) must name its bytes, or nothing can tell the right file from another"""
    files = listing(video)
    if 'voice/hook_mix.wav' not in files: return
    both = [n for n in ('hook_mix.wav', 'hook.wav') if 'voice/' + n in files]
    unnamed = [n for n in both if not listed_sha(video, n)]
    if not unnamed: return
    video = pathlib.Path(video); folders = [video] + ([pathlib.Path(work)] if work else [])
    here = {n: next((d / 'voice' / n for d in folders if (d / 'voice' / n).is_file()), None) for n in both}
    mix = here['hook_mix.wav']
    if mix and 'hook.wav' in here and mix.with_name('hook.wav').is_file(): here['hook.wav'] = mix.with_name('hook.wav')      # the plain hook of a mix is the one beside it
    head = f"VOICE CHECK: {video}/media.json lists {' and '.join('voice/' + n for n in unnamed)} without a sha256 (a plain string?) and an effects mix is listed"
    absent = [n for n in unnamed if not here[n]]      # only a name WITHOUT a sum needs its file here: an entry that names its bytes is fetched by them
    if absent:
        raise SystemExit(f"{head}, and no {' or '.join('voice/' + n for n in absent)} is in {' or '.join(map(str, folders))}, so no command can name its bytes: put it into {video}/voice/ and run this again, or delete its entry from media.json if this voice has none.")
    if not mix:      # the mix names its bytes and is not on this machine; only the plain hook lacks a sum, and it cannot be listed without the mix it belongs to
        raise SystemExit(f"{head}. The listed mix is not on this machine, and no command can list {here['hook.wav']} without it: put the listed hook_mix.wav beside it and run this again (the line then names the command); "
                         f"or delete the voice/hook.wav entry from media.json if it is a leftover (the listed mix is then fetched and used); or, if this voice has no effects mix, delete the voice/hook_mix.wav entry.")
    named = [f for f in here.values() if f]
    first = next((d for d in folders if any((d / 'voice' / n).is_file() for n in ('hook_mix.wav', 'hook.wav'))), None)      # the folder whose hook files are looked at first
    if mix.parent.parent == first and all(f.parent == mix.parent for f in named): raise SystemExit(f"{head}. {remedy(video, named, 'List the narration first')}")
    # the mix lies behind another hook file, or its plain hook lies in another folder: nothing shows they are this voice, so the line is a condition and gives the other way out
    pair = ''.join(f' and {f} its plain hook' for f in named[1:] if f.parent != mix.parent)
    how = remedy(video, named, f"If {mix} is this voice's mix{pair}, list the narration first")
    raise SystemExit(f"{head}. {how}" + (' If this voice has no effects mix, delete the voice/hook_mix.wav entry from media.json instead, and run this again.' if NARRATION_CMD in how else ''))


def stale_mix(video, mix):
    """a line, not a stop: the plain hook beside the chosen mix is not the hook.wav the list pairs that mix with, so the hook was voiced again and the mix was not made again"""
    plain = pathlib.Path(mix).with_name('hook.wav'); want = listed_sha(video, 'hook.wav')
    if listed_sha(video, 'hook_mix.wav') and want and plain.is_file() and sha256(plain) != want:
        print(f'VOICE CHECK: WARNING {plain} has other bytes than the hook.wav media.json lists beside the mix: if the hook was voiced again, {mix} is the mix of the OLD hook and the film plays it. Make the mix again from the new hook and list both.', flush=True)


def mix_is_listed_for(video, hook):
    """does media.json list an effects mix for the voice of this plain hook.wav? (no listed hook.wav: yes; a listed hook.wav with other bytes: no, this is a new voice)"""
    return bool(listed_sha(video, 'hook_mix.wav')) and mix_is_listed_for_sum(video, sha256(hook))      # no mix listed: the wav is not read here


def mix_is_listed_for_sum(video, hook_sha):
    """THE rule of which hook a list means, asked by the sum of a plain hook.wav: the render, the draft, the opening test (pick_narration) and the delivery check (film_narration)
    all ask it here. A list that names a mix by its sum means the mix for the voice whose plain hook it lists (or for any plain hook when it lists none)."""
    if not listed_sha(video, 'hook_mix.wav'): return False
    return listed_sha(video, 'hook.wav') in (None, hook_sha)


def not_the_listed(video, path, have=None):
    """THE RULE (docs/CLOUD_TAIL.md): this narration file is used by a full render and by the delivery check only when media.json lists voice/<its name> with the sha256 of exactly
    these bytes. -> None when that is proven, else one line: why not, and what to do. Anything that cannot be proven is refused, never guessed from names.
    have: the sha256 of the file when the caller has read it already (check() reads each narration ONCE and hands the same sum on to the render)."""
    path = pathlib.Path(path); name = path.name; files = listing(video); want = listed_sha(video, name); have = have or sha256(path)
    if want and have == want: return None
    if want:
        return (f'{path} (sha256 {have[:12]}) is NOT the {name} media.json lists (sha256 {want[:12]}). If it is an old file, move it away: the listed one is then used. '
                + remedy(video, [path], 'If this is the new voice, list it first'))
    if 'voice/' + name in files:
        return f'{path}: media.json lists voice/{name} without a usable sha256 (64 lower-case hex characters), so nothing can tell this file from another. ' + remedy(video, [path], 'List its bytes first (the command says so when it replaces a file on the dataset)')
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
            if not f.is_file(): continue      # a folder of that name is not a narration file
            if n == 'hook.wav' and mix_is_listed_for(video, f):
                stood_in = True; print(f'VOICE CHECK: {f} is not used: media.json lists hook_mix.wav for this voice', flush=True); continue
            if n == 'hook_mix.wav' and stood_in and listed_sha(video, n) != sha256(f):      # an old run folder: not this voice's mix
                print(f"VOICE CHECK: {f} is not used: it is not the listed hook_mix.wav. {remedy(video, [f], 'If it is the new mix, list it')}", flush=True); continue
            if n == 'hook_mix.wav': stale_mix(video, f)
            return f
    if not download: return None
    mj = video / 'media.json'
    if not mj.exists(): return None
    files = listing(video); folder = media_folder(mj); repo = media_repo(mj)
    try: from huggingface_hub import hf_hub_download     # needed only to fetch a narration that is not on disk
    except ImportError: raise SystemExit('VOICE CHECK: the narration is not on disk and huggingface_hub is not installed (pip install huggingface_hub) to fetch it')
    listed = [n for n in names if isinstance(files.get('voice/' + n), dict)]      # what media.json lists wins, by name and by sha256
    if stood_in: listed = ['hook_mix.wav']
    for n in listed or names:
        try: f = pathlib.Path(hf_hub_download(repo, folder + 'voice/' + n, repo_type='dataset', local_dir=(work or video) / 'hf'))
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


def files_record(video_dir, mode):
    """sha256 of every input file a rendered video is made from (the ones that exist), without the narration. A render takes this BEFORE its pages are built from those files."""
    v = pathlib.Path(video_dir)
    return {n: sha256(v / n) for n in RECORD_FILES[mode] if (v / n).exists()}


def input_record(video_dir, mode, narration=None, sums=None, files=None):
    """sha256 of every input file a rendered video is made from (the ones that exist), and of the narration files actually chosen when they live in the
    video folder (hook_mix.wav or hook.wav, body.wav). A fresh clone has new modification times, so freshness is judged on content: render_video.py writes
    this record beside the video; scripts/pre_albert.py compares it with the files as they are now.
    files: files_record() as the render took it before filming; sums: {'hook': sha256, 'body': sha256} of the narration the film was given. With them nothing is read from the disk now."""
    v = pathlib.Path(video_dir); sums = sums or {}
    out = dict(files) if files is not None else files_record(v, mode)
    for part in ('hook', 'body') if mode == 'render' else ('hook',):
        p = (narration or {}).get(part) or pick_narration(v, None, part, download=False)
        if p and (sums.get(part) or pathlib.Path(p).is_file()) and v.resolve() in pathlib.Path(p).resolve().parents:
            out[str(pathlib.Path(p).resolve().relative_to(v.resolve()))] = sums.get(part) or sha256(p)
    return out


def pinned(wav, want, folder):
    """-> a private copy of the narration `wav` in `folder`, proven to hold the bytes `want` (sha256): what a mux on THIS machine reads. The pictures take minutes to an hour to
    film; a wav replaced meanwhile then reaches neither the film nor its record: the wav is read ONCE here (into the copy), and when it no longer has those bytes the run stops.
    A copy of the same bytes left by an earlier run is kept as it is (same file, same time stamp), so outputs already made from it are not made again."""
    wav, folder = pathlib.Path(wav), pathlib.Path(folder); out = folder / f'{want[:20]}{wav.suffix}'
    try:
        folder.mkdir(parents=True, exist_ok=True); tmp = out.with_name(f'.{out.name}.{os.getpid()}')
        for old in folder.glob(f'.{out.name}.*'): old.unlink(missing_ok=True)      # half a copy left by a run that was killed while it copied (one render at a time works in a work folder: the render lock)
        try:
            shutil.copyfile(wav, tmp)
            if sha256(tmp) != want: raise SystemExit(f'RENDER: {wav} changed after the render checked it (it was sha256 {want[:12]}), so nothing is made from it: run the render again')
            if not (out.is_file() and sha256(out) == want): os.replace(tmp, out)
        finally: tmp.unlink(missing_ok=True)
    except OSError as e: raise SystemExit(f'RENDER: the narration {wav} could not be copied for the mux ({type(e).__name__}: {e}): nothing was made from it; free disk space or restore the file, then run the render again')
    return out


def write_record(video_file, video_dir, mode, narration=None, work=None, film_sha256=None, sums=None, inputs=None):
    """Write <video_file>.inputs.json: named for the film, carrying THAT film's sha256 (pre_albert checks both), the sha256 of every input file, and the
    narration actually used with where it came from (review C 4 and 13). `narration` = {'hook': Path, 'body': Path or None}.
    film_sha256: the sum the job that made the film gave (the cloud render: its master is not on this disk, and its copies are fetched).
    sums: {'hook': sha256, 'body': sha256} of the narration the film was GIVEN (what the render checked and handed to the tail); inputs: files_record() from before the pages were built.
    A render passes all three, so no value in its records is read from the disk after the film was made: a file replaced meanwhile cannot make a record say what the film does not hold.
    Without them the files are read now (a film just made by hand, a test)."""
    vf = pathlib.Path(video_file); sums = sums or {}
    if not film_sha256 and not vf.is_file(): raise SystemExit(f'RECORD: {vf} is not there: write the inputs record after the video exists')
    nar = {part: {'file': pathlib.Path(p).name, 'sha256': sums.get(part) or sha256(p), 'from': narration_source(p, video_dir, work)} for part, p in (narration or {}).items() if p and (sums.get(part) or pathlib.Path(p).is_file())}
    rec = pathlib.Path(str(vf) + '.inputs.json')
    rec.write_text(json.dumps({'mode': mode, 'film': vf.name, 'film_sha256': film_sha256 or sha256(vf),
                               'inputs': input_record(video_dir, mode, {k: v for k, v in (narration or {}).items() if v}, sums, inputs), 'narration': nar}, indent=1)); return rec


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


def check(video, work=None, stage='opening', hook=None, body=None, sums=None):
    """-> (ok, lines). Never downloads (pass hook / body paths that pick_narration already fetched); a missing file is a FAIL (render) or a skipped body (opening).
    sums: a dict that gets {'hook': sha256, 'body': sha256} of the files as this check read them (ONE read each for the rule): the render hands exactly these sums on."""
    video = pathlib.Path(video); v = video / 'voice'; ok_all, out = True, []
    hook = hook or pick_narration(video, work, 'hook', download=False)
    if hook is None:
        plain = next((f for f in [d / 'voice/hook.wav' for d in [video] + ([pathlib.Path(work)] if work else [])] if f.exists()), None)
        out.append(f'FAIL hook: {plain} is here, but media.json lists hook_mix.wav for this voice and that file is not here: copy the listed mix into {v}/, then render again so the film\'s record names it'
                   if plain and listed_sha(video, 'hook_mix.wav') else 'FAIL hook: no hook narration (voice/hook_mix.wav or voice/hook.wav)')
        ok_all = False
    else:
        have = sha256(hook)
        if sums is not None: sums['hook'] = have
        out.append(f'hook narration: {hook} sha256 {have[:16]}')
        other = not_the_listed(video, hook, have)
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
        have = sha256(body)
        if sums is not None: sums['body'] = have
        out.append(f'body narration: {body} sha256 {have[:16]}')
        other = not_the_listed(video, body, have)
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
