#!/usr/bin/env python3
"""Directed narration (v5, 28 Dec 2026): settings per section, several takes a passage, picked for variety, pauses by meaning, light mastering.

  python3 pipeline/voice/directed.py prepare content/<video> --version A|B [--takes 6] [--jobs 8]
       reads voice/lines.json, voice/v5_direction.json, voice/v5_settings.json; writes voice/v5_joined_lines.json (every passage in order,
       the file contract_check reads) and voice/directed_<V>_job1..N.json (each passage with full_row and its takes). Prints the worst case.
  python3 pipeline/voice/directed.py launch content/<video> --version A|B [--timeout 1500] [--go]      all jobs at once (dry run without --go)
  New passages added to a voiced narration: prepare ... --new-only --takes-dir DIR, then launch / fetch with --from-job N (the number prepare printed),
  then assemble on the same DIR: old and new takes are matched to passages by their words.
  --name v6 reads v6_direction.json (and v6_settings.json if present) and writes v6_joined_lines.json; a passage with a quote is voiced a little calmer.
  python3 pipeline/voice/directed.py fetch content/<video> --version A|B --into DIR                  (after the jobs: takes, cost, the job's words.json)
  python3 pipeline/voice/directed.py assemble content/<video> --version A|B --takes-dir DIR [--out DIR] [--force passage=take,...]
       with --first-chapter: only the hook to chapter 1, checked by pipeline/qa/first_chapter.py (flatter / more distant / breathier).
       For a new voice: prepare gives chapter 1 jobs of its own; launch --first-only and fetch --first-only take just those, to check and hear
       before the rest. Advice only: without --first-only every job is launched.
       analyses the takes (DIR/j*/wav/PPP_TT.wav; cached in DIR/analysis.json), picks, and writes hook.wav, body.wav, the sentence files,
       sentences.json, body_joins.json, body_passages.json, takes_directed.json into OUT (default DIR/out).
A passage is a paragraph, or a run of its sentences (at most 3 / 330 characters: a longer text is cut short by the engine). One passage is one
generation (R13, V13). Mastering: breaths muted, light compression, no echo, no added noise, no time stretch, ONE fixed gain a part (never a moving loudnorm)."""
import argparse, difflib, json, math, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MAX_CHARS, MAX_SENT = 330, 3
PRICE_H = 0.40
words = lambda s: re.findall(r"[a-z0-9']+", s.lower())


def vdir(video): return pathlib.Path(video).resolve() / 'voice'
def load(p): return json.load(open(p))


def passages(lines):
    """-> rows of the joined file: each a run of one paragraph's sentences."""
    out = []
    for i, r in enumerate(lines):
        last = out[-1] if out else None
        if last and last['para'] == r['p'] and len(last['idx']) < MAX_SENT and len(last['say']) + 1 + len(r['say']) <= MAX_CHARS:
            last['idx'].append(i); last['say'] += ' ' + r['say']; last['text'] += ' ' + r['text']
        else: out.append(dict(p=len(out), say=r['say'], idx=[i], text=r['text'], sec=r['sec'], para=r['p']))
    return out


QUOTE = (-0.08, -0.04)      # a passage holding someone's quoted words: a little calmer and more deliberate; the voice never imitates anyone


def settings(v, name):
    f = v / f'{name}_settings.json'
    return load(f if f.exists() else v / 'v5_settings.json')


def quoted(v, name, lines):
    """The lines.json rows the direction marks as a quote."""
    f = v / f'{name}_direction.json'
    if not f.exists(): return set()
    flat = {p['p']: p['sentences'] for p in load(f)['paragraphs']}
    return {i for i, r in enumerate(lines) if flat[r['p']][r['s']].get('tone', '').startswith('the quote')}


def takes_for(row, st, version, n, quote=False):
    cat = st['categories'][st['paragraphs'][str(row['para'])]]
    ex, cfg = cat[version]
    if quote: ex, cfg = round(ex + QUOTE[0], 2), round(cfg + QUOTE[1], 2)
    var = st.get('variants', {}).get(str(row['para']))
    out = []
    for k in range(n):
        say = row['say'].replace(*var) if var and k % 3 == 2 else row['say']
        assert words(say) == words(row['say'])
        out.append(dict(ver=version, exag=ex, cfg=cfg, say=say))
    return out


def by_words(res, J):
    """Takes are found by their WORDS: a new paragraph renumbers every passage after it. Takes whose passage is gone are dropped."""
    at = {tuple(words(r['say'])): k for k, r in enumerate(J)}; rows = {}; out = {}
    for key, t in res.items():
        f = pathlib.Path(t['path']); jd = f.parents[1]
        if jd not in rows: rows[jd] = load(jd / 'rows.json')
        k = at.get(tuple(words(rows[jd][int(f.stem.split('_')[0])]['say'])))
        if k is not None: out[key] = dict(t, row=k)
    return out


def number(f): return int(f.stem.rsplit('job', 1)[1])


def fc():
    """pipeline/qa/first_chapter.py: the first-chapter voice check."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import first_chapter
    return first_chapter


def prepare(a):
    v = vdir(a.video); lines = load(v / 'lines.json'); st = settings(v, a.name); Q = quoted(v, a.name, lines) if a.quotes else set()
    J = passages(lines)
    (v / f'{a.name}_joined_lines.json').write_text(json.dumps(J, indent=1, ensure_ascii=False))
    todo, first = list(enumerate(J)), 1
    if a.new_only:                       # only what no take in --takes-dir says; new job numbers, so nothing already voiced is touched
        if not a.takes_dir: raise SystemExit('DIRECTED: --new-only needs --takes-dir (where the takes already voiced are)')
        td = pathlib.Path(a.takes_dir); known = list(td.glob('j*/rows.json'))
        if not known and not list(td.glob('j*/wav/*.wav')): raise SystemExit(f'DIRECTED: {td} holds no take; check --takes-dir')
        have = {tuple(words(r['say'])) for f in known + jobfiles(v, a.version) for r in load(f)}      # fetch may not have written rows.json yet: the job files count too
        todo = [(k, r) for k, r in todo if tuple(words(r['say'])) not in have]
        if not todo: raise SystemExit('DIRECTED: every passage already has takes; nothing to voice')
        first = max([number(f) for f in jobfiles(v, a.version)] or [0]) + 1
        a.jobs = min(a.jobs, len(todo))
    # a full narration: the hook, promise and chapter 1 get jobs of their own, numbered first, so they can be voiced and checked before the rest
    cut = len(todo) if a.new_only else fc().through_chapter_1([r['sec'] for _, r in todo])
    groups = [todo] if cut >= len(todo) else [todo[:cut], todo[cut:]]
    if len(groups) == 2:
        a.jobs = max(a.jobs, 2)
        size = [sum(len(r['say']) for _, r in g) for g in groups]
        n1 = min(a.jobs - 1, max(1, round(a.jobs * size[0] / sum(size)))); counts = [n1, a.jobs - n1]
    else: counts = [a.jobs]
    jobs, load_ = [], []
    for g, n in zip(groups, counts):
        base = len(jobs); jobs += [[] for _ in range(n)]; load_ += [0] * n
        for k, r in sorted(g, key=lambda x: -len(x[1]['say'])):     # longest first onto the least loaded job
            j = load_.index(min(load_[base:]), base); jobs[j].append(k); load_[j] += len(r['say'])
    for j, ks in enumerate(jobs):
        rows = [dict(J[k], full_row=k, name=a.name, new_only=a.new_only, takes=takes_for(J[k], st, a.version, a.takes, bool(Q & set(J[k]['idx'])))) for k in sorted(ks)]
        if a.new_only:                  # a seed in the take: its key gets the job number and cannot hide an earlier take
            for r in rows:
                for n, t in enumerate(r['takes']): t['seed'] = 2000 + 1000 * n
        jobfile(v, a.version, first + j).write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    total = sum(load_) * a.takes
    print(f'{len(lines)} sentences, {len(J)} passages, {len(todo)} to voice, {len(todo) * a.takes} takes, jobs {first}-{first + a.jobs - 1}; characters a job {min(load_) * a.takes}-{max(load_) * a.takes} of {total}')


def jobfile(v, ver, j): return v / f'directed_{ver}_job{j}.json'     # beside lines.json: launch_job reads the video from the file's folder
def jobfiles(v, ver): return sorted(v.glob(f'directed_{ver}_job*.json'), key=lambda f: int(f.stem.rsplit('job', 1)[1]))


def prefix(a, j): return f'spx{a.name}{a.version.lower()}{j}'


def chosen_jobs(a, v):
    """The job files to launch or fetch. A file is sent only under the --name it was prepared with."""
    files = [f for f in jobfiles(v, a.version) if number(f) >= a.from_job]
    if not files: raise SystemExit(f'DIRECTED: no job file {a.version} numbered {a.from_job} or higher')
    for f in files:
        made = {r.get('name') for r in load(f)} - {None}
        if made and made != {a.name}: raise SystemExit(f'DIRECTED: {f.name} was prepared as {", ".join(sorted(made))}, not {a.name}: start at your own jobs with --from-job')
        if not made and a.name != 'v5' and a.from_job <= 1: raise SystemExit(f'DIRECTED: {f.name} records no name: say which jobs are {a.name} with --from-job')
    return files


def launch(a):
    v = vdir(a.video); files = chosen_jobs(a, v)
    n = len(files)                                    # the whole round: the money is counted for all of it, in one wave or two
    F = fc()
    if a.first_only:                                   # voluntary: the hook-to-chapter-1 jobs alone, to check and hear before the rest
        files = [f for f in files if not F.beyond(load(f))]
        if not files: raise SystemExit('DIRECTED: --first-only: no job holds only the hook to chapter 1 (run prepare again)')
        print(f'chapter 1 only: job(s) {[number(f) for f in files]}. Then: fetch --first-only, assemble --first-chapter, listen, and launch again.')
    held = [f for f in files if F.hold(load(f), v.parent)]
    if held:
        files = [f for f in files if f not in held]
        if not files: raise SystemExit(F.hold(load(held[0]), v.parent))
        print(f'STOPS AFTER CHAPTER 1: launching job(s) {[number(f) for f in files]}; job(s) {[number(f) for f in held]} wait. Then: fetch, '
              f'assemble --first-chapter (it checks the voice), and this launch command again.')
    else:
        note = None if a.first_only else next(filter(None, (F.concern(load(f), v.parent) for f in files)), None)
        if note: print(note)
        import launch_job as L                         # flat_review1:F1: left out only when this very job was voiced and fetched under this name
        done = [f for f in files if not F.beyond(load(f)) and L.voiced_already(v.parent.name, prefix(a, number(f)), f)]
        if done and len(done) < len(files):
            files = [f for f in files if f not in done]
            print(f'chapter 1 job(s) {[number(f) for f in done]} are voiced and fetched already (run record of the same job file): not launched again')
    print(f'{len(files)} of {n} jobs x timeout {a.timeout} s x ${PRICE_H}/h: worst case ${len(files) * a.timeout / 3600 * PRICE_H:.2f}')
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/contract_check.py'), a.video, '--stage', 'voice', '--lines', str(v / f'{a.name}_joined_lines.json')], capture_output=True, text=True, cwd=ROOT)
    print(f'contract_check on {a.name}_joined_lines.json:', p.stdout.strip().splitlines()[-1])
    if p.returncode: raise SystemExit(p.stdout)
    for f in files:
        j = number(f)
        cmd = [sys.executable, str(HERE / 'launch_job.py'), prefix(a, j), str(f), '--timeout', str(a.timeout), '--round-jobs', str(n),
               '--what', f'{pathlib.Path(a.video).name} {a.name} narration {a.version} job {j}/{n}'] + (['--go'] if a.go else [])
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
        tail = [l for l in (r.stdout + r.stderr).splitlines() if re.match(r'(job |MONEY|REFUSED|STAGE|WILL|CONTRACT|dry run|\d+ lines)', l)]
        print(f'job {j}:', ' | '.join(tail) if a.go else ' | '.join(tail[:4]))
        if r.returncode: raise SystemExit(f'LAUNCH stopped at job {j}: {(r.stdout + r.stderr)[-900:]}')


def fetch(a):
    import shutil
    sys.path.insert(0, str(HERE)); import launch_job as L, paidjob
    H = L.hf(); api = H.HfApi(); v = vdir(a.video)
    files = chosen_jobs(a, v)
    if a.first_only: files = [f for f in files if not fc().beyond(load(f))]      # the others were not launched: nothing of theirs is fetched
    held = [number(f) for f in files if fc().hold(load(f), v.parent)]      # not launched: an older video's takes may sit under the same prefix
    if held: print(f'job(s) {held} are held until the first-chapter check: not fetched')
    numbers = [number(f) for f in files if number(f) not in held]
    ids = {}                                   # job number -> the newest job id with this prefix (read from the hub's own job list)
    for job in sorted(api.list_jobs(), key=lambda x: x.created_at):
        m = re.fullmatch(rf'{prefix(a, "")}(\d+)', (job.environment or {}).get('VOICE_PREFIX', ''))
        if m: ids[int(m.group(1))] = job.id
    for j in numbers:
        d = pathlib.Path(a.into) / f'j{j}'
        if j in ids: L.fetch(ids[j], prefix(a, j), into=d)
        else:
            tar = H.hf_hub_download(L.REPO, f'{prefix(a, j)}/wav.tar', repo_type='dataset'); L.unpack(tar, d)
            print(f'job {j}: takes fetched; no job id found in costs.csv: run launch_job.py --fetch for its cost')
        d.mkdir(parents=True, exist_ok=True)
        if (d / 'rows.json').exists() and (d / 'rows.json').read_bytes() != jobfile(v, a.version, j).read_bytes():
            (d / 'analysis.json').unlink(missing_ok=True)      # another job under this number: the cached measures are of the old takes
        shutil.copy(jobfile(v, a.version, j), d / 'rows.json')      # what these takes say
        try: shutil.copy(H.hf_hub_download(L.REPO, f'{prefix(a, j)}/words.json', repo_type='dataset'), d / 'words.json')
        except Exception: print(f'job {j}: no words.json (the takes will be transcribed here)')


# ---------------- analysis ----------------
def toks(s):
    from num2words import num2words
    s = s.lower().replace(',', '')
    s = re.sub(r'\bu\.? ?s\b\.?', 'us', s)
    s = re.sub(r'\$\s?([\d.]+)\s*(million|billion)?', r'\1 \2 dollars', s)
    s = re.sub(r'\bthe (\w+(?:st|nd|rd|th)) of (january|february|march|april|may|june|july|august|september|october|november|december)', r'\1 \2', s)
    s = re.sub(r'\b(20\d\d)\b', lambda m: num2words(int(m.group(1))).replace(',', ''), s)
    s = re.sub(r'(\d+)(st|nd|rd|th)\b', lambda m: num2words(int(m.group(1)), to='ordinal'), s)
    s = re.sub(r'\d+(\.\d+)?', lambda m: num2words(float(m.group(0)) if m.group(1) else int(m.group(0))), s)
    s = s.replace('%', ' percent').replace('$', ' ')
    s = re.sub(r'\b(\w+)teenth\b', r'\1teen', s).replace("musks", "musk's").replace("market's", 'markets')
    s = re.sub(r'dollars( dollars)+', 'dollars', s)
    s = s.replace('-', ' ')
    # what a transcript writes differently for the SAME sound: years said in pairs, American spellings, closed compounds
    s = re.sub(r'\btwo thousand (and )?(?=(ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty)\b)', 'twenty ', s)
    months = 'january|february|march|april|may|june|july|august|september|october|november|december'
    ords = dict(first='one', second='two', third='three', fourth='four', fifth='five', sixth='six', seventh='seven', eighth='eight', ninth='nine', tenth='ten',
                eleventh='eleven', twelfth='twelve', twentieth='twenty', thirtieth='thirty')
    s = re.sub(rf'\b(?:the )?(?:(twenty|thirty) )?(\w+?) (?:of )?(?=({months})\b)', lambda m: ((m.group(1) + ' ') if m.group(1) else '') + ords.get(m.group(2), re.sub(r'teenth$', 'teen', m.group(2))) + ' ' if (m.group(2) in ords or re.search(r'(teen|teenth|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty)$', m.group(2))) else m.group(0), s)
    s = re.sub(r'\ba (hundred|thousand|million|billion)\b', r'one \1', s)
    for us, uk in (('centers', 'centres'), ('center', 'centre'), ('programs', 'programmes'), ('program', 'programme'), ('meters', 'metres'), ('fueled', 'fuelled'),
                   ('lift off', 'liftoff'), ('stop gap', 'stopgap'), ('star shield', 'starshield')):
        s = re.sub(rf'\b(kilo)?{us}\b', lambda m: (m.group(1) or '') + uk, s)
    return [w for w in re.findall(r"[a-z']+", s) if w != 'and']


def analyse(takes_dir, J, lines, only=None):
    """-> {key: measures} for every take (of job folder `only`, else all); cached per job folder."""
    sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / '.claude/skills'), str(HERE)]
    import numpy as np, soundfile as sf, monotony_gate as G, listen_check as L
    d = pathlib.Path(takes_dir); res = {}; model = None
    at = {tuple(words(r['say'])): k for k, r in enumerate(J)}      # an old take keeps its old number; it is measured by its WORDS
    for jd in sorted(d.glob(only or 'j*')):
        cache = jd / 'analysis.json'
        if cache.exists(): res.update(load(cache))
    for f in sorted(d.glob(f'{only or "j*"}/wav/*.wav')):
        job, stem = f.parts[-3], f.stem
        k, t = map(int, stem.split('_'))
        jf = d / job / 'rows.json'
        rows = load(jf)
        row = rows[k]; full = row['full_row']; key = f'{full:03d}_{t:02d}' + (f'r{job[1:]}' if 'seed' in row['takes'][t] else '')   # a retake never hides an original take
        if key in res and 'scraps' in res[key]: continue      # a measure from before the scrap check is made again
        now = at.get(tuple(words(row['say'])))
        if now is None: continue      # its passage is gone
        wj = d / job / 'words.json'
        W = (load(wj).get(stem) if wj.exists() else None)
        y = G.read_audio(f)
        if W is None:
            if model is None:
                from faster_whisper import WhisperModel
                model = WhisperModel('small.en', device='cpu', compute_type='int8')
            segs, _ = model.transcribe(y, language='en', word_timestamps=True, beam_size=3, condition_on_previous_text=False)
            W = [[w.word, w.start, w.end, w.probability] for s in segs for w in s.words]
        r = one(f, y, W, [lines[i]['say'] for i in J[now]['idx']], np, sf, G, L)
        import scrap_check as C
        a_, sr_ = sf.read(f, dtype='float32')
        try: r['scraps'] = [x['kind'] for x in C.find(a_, sr_, *C.align(a_, sr_, ' '.join(lines[i]['say'] for i in J[now]['idx'])))]
        except C.WrongWords: r['scraps'] = ['wrong-words']
        r.setdefault('path', str(f)); r.update(row=now, take=t, ver=row['takes'][t]['ver'], path=str(f))
        res[key] = r
        cache = d / job / 'analysis.json'
        mine = {k_: v_ for k_, v_ in res.items() if pathlib.Path(v_.get('path', '')).parts[-3:-2] == (job,)}
        if len(mine) % 10 == 0 or len(res) % 25 == 0: cache.write_text(json.dumps(mine))
        if len(res) % 25 == 0: print('analysed', len(res), flush=True)
    for jd in sorted(d.glob(only or 'j*')):
        (jd / 'analysis.json').write_text(json.dumps({k_: v_ for k_, v_ in res.items() if pathlib.Path(v_.get('path', '')).parts[-3:-2] == (jd.name,)}))
    return res


def one(path, y, W, sents, np, sf, G, L):
    a, sr = sf.read(path, dtype='float32')
    f0, db = G.frames(y); top = np.percentile(db, 95); sp = db > top - 30
    e_, _n = envelope(a, sr)
    want, owner = [], []
    for k, s in enumerate(sents):
        t = toks(s); want += t; owner += [k] * len(t)
    got, gw = [], []
    for j, w in enumerate(W):
        t = toks(w[0]); got += t; gw += [j] * len(t)
    sm = difflib.SequenceMatcher(None, want, got, autojunk=False); m = {}
    for bl in sm.get_matching_blocks():
        for q in range(bl.size): m[bl.a + q] = gw[bl.b + q]
    bounds = []
    for k in range(len(sents)):
        ids = [i for i, o in enumerate(owner) if o == k and i in m]
        if not ids: return dict(acc=0)
        bounds.append((m[ids[0]], m[ids[-1]]))
    cuts = []
    for k in range(len(sents) - 1):
        a0 = int((W[bounds[k][1]][2] - 0.12) * 50); b0 = max(int((W[bounds[k + 1][0]][1] + 0.08) * 50), a0 + 2)
        cuts.append((a0 + int(np.argmin(db[a0:b0]))) * 0.02)
    edges = [0.0] + cuts + [len(a) / sr]; S = []
    v = (f0 > 0) & sp
    if not v.any(): return dict(acc=0)
    med0 = np.median(f0[v])
    for k in range(len(sents)):
        i0, i1 = int(edges[k] * 50), min(int(edges[k + 1] * 50), len(db))
        on = np.flatnonzero(sp[i0:i1])
        if not len(on): return dict(acc=0)
        first, last = i0 + int(on[0]), i0 + int(on[-1]) + 1
        hz = f0[first:last][v[first:last]]
        if len(hz) < 8: return dict(acc=0)
        med = float(np.median(hz))
        sil, run = 0, 0
        for q in sp[first:last]:
            run = 0 if q else run + 1; sil = max(sil, run)
        lw = [w for w in W if first * .02 - .1 <= w[1] < last * .02]
        S.append(dict(hz=med, rate=G.spoken_letters({'say': sents[k]}) / ((last - first) * 0.02), sd=float((12 * np.log2(hz / med)).std()),
                      fall=L.end_fall(y, last * 0.02 + 0.05), sil=sil * 0.02,
                      squeezed=bool(lw and lw[-1][2] - lw[-1][1] < 0.28 and len(lw[-1][0].strip(' .,?!')) > 4)))
    # how close it sounds, how loud and bright it is (joins), and breaths loud enough to stand out before a word
    n_ = 1024; fr = np.array([a[i:i + n_] for i in range(0, len(a) - n_, n_ // 2)]); lv = np.mean(fr ** 2, 1); fr = fr[lv > np.percentile(lv, 95) * .01]
    P = (np.abs(np.fft.rfft(fr * np.hanning(n_), axis=1)) ** 2).mean(0); f = np.fft.rfftfreq(n_, 1 / sr)
    from sound_check import clarity, breaths
    extra_ = dict(clarity=clarity(a.astype(np.float64), sr), level=round(float(10 * np.log10(lv[lv > np.percentile(lv, 95) * .01].mean())), 2),
                  tilt=round(float(10 * np.log10(P[(f >= 2000) & (f < 8000)].sum() / P[(f >= 200) & (f < 2000)].sum())), 2),
                  loud_breaths=[b for b in breaths(a.astype(np.float64), sr) if b[1] > -30],
                  lead=round(float(np.argmax(e_ > -42) * .005), 3), tail=round(float(np.argmax(e_[::-1] > -42) * .005), 3))
    probs = [w[3] for w in W[1:] if len(w) > 3 and w[3] is not None and len(w[0].strip(" .,!?'")) > 3]
    return dict(**extra_, acc=round(sm.ratio(), 3), sents=S, cuts=cuts, words=W, minp=round(min(probs or [1.0]), 2),
                spk=int(((f0 > med0 * 1.68) & v).sum()), extra=round(len(a) / sr - W[-1][2], 2), dur=len(a) / sr)


# ---------------- picking ----------------
class Direction:
    def __init__(self, v, name='v5'):
        self.lines = load(v / 'lines.json'); self.st = settings(v, name)
        self.raw = self.st.get('chain', 'raw') == 'raw'; self.level = 0.0
        from hookcount import hook_count
        self.hook = hook_count(v.parent, rows=self.lines)      # the video's own hook (spec.py, the Hook rows), never the SpaceX film's 4
        D = load(v / f'{name}_direction.json')
        self.s = {}
        flat = {p['p']: p['sentences'] for p in D['paragraphs']}
        for i, r in enumerate(self.lines): self.s[i] = flat[r['p']][r['s']]
        for i, r in enumerate(self.lines):
            if words(self.s[i]['text']) != words(r['text']): raise SystemExit(f'DIRECTED: {name}_direction.json and lines.json differ at row {i}')

    def cat(self, i): return self.st['categories'][self.st['paragraphs'][str(self.lines[i]['p'])]]

    def pause(self, i, ver):
        """Silence after sentence i: by meaning, 0.25 to 0.7 s; longer (0.8 / 0.9) only where the direction marks a real reveal or turn."""
        p = self.s[i]['pause_after_s']
        if p >= 0.8: return 0.8 if ver == 'A' else 0.9
        return min(0.7, max(0.25, p + (0 if ver == 'A' or p == 0 else 0.05)))


def cost(t, J, D, ver, ref):
    c = 40 * (1 - t['acc']) + 3 * max(0, 0.55 - t['minp']) + 0.35 * max(0, t['spk'] - 2) + 2 * max(0, t['extra'] - 0.6)
    if t['ver'] != ver: c += 0.8 if ver == 'A' else 3.0
    k_ = t.get('scraps', [])      # a take with no scrap is preferred (a scrap is cut off before joining); a CUT word cannot be repaired
    c += 1.0 * sum(x in ('head', 'tail') for x in k_) + 8.0 * sum(x.startswith('clipped') or x == 'wrong-words' for x in k_)
    if D.raw:        # nothing can be repaired afterwards: distant takes (V16) and loud breaths (V17) are refused by choice
        c += 4.0 * max(0, 8.4 - t['clarity']) + sum(max(0, b[1] + 30) / 3 for b in t['loud_breaths']) + 0.15 * max(0, abs(t['level'] - D.level) - 1.5)
    k = 1.0 if ver == 'A' else 1.7
    for s, i in zip(t['sents'], J[t['row']]['idx']):
        c += 0.45 * abs(12 * math.log2(s['hz'] / ref) - (D.cat(i)['level'] * k - 0.8))
        fl = s['fall']; q = D.lines[i]['text'].rstrip().endswith('?')
        if not q and fl is not None and fl > 0.03: c += 2.0 + 4 * fl
        elif not q and fl is not None and fl > -0.01: c += 0.4
        c += 0.15 * max(0, 4.0 - s['sd']) + 1.5 * s['squeezed'] + 1.5 * max(0, s['sil'] - 0.9)
        c += 0.35 * abs(s['rate'] - 13.8 * D.s[i]['pace'])                     # the pace is chosen here: nothing is stretched
    return c


def pick(res, J, D, ver, force):
    import numpy as np
    ref = float(np.median([s['hz'] for t in res.values() if 'sents' in t for s in t['sents']]))
    for t in res.values():        # the words are checked again on every pick, so a better reading of a transcript needs no new measurement
        if 'sents' in t:
            want = toks(' '.join(D.lines[i]['say'] for i in J[t['row']]['idx'])); got = toks(''.join(w[0] for w in t['words']))
            t['acc'] = round(difflib.SequenceMatcher(None, want, got, autojunk=False).ratio(), 3)
    D.level = float(np.median([t['level'] for t in res.values() if 'level' in t]))
    pools = []
    for k in range(len(J)):
        pool = [(key, t) for key, t in res.items() if t.get('row') == k and 'sents' in t]
        if k in force: pool = [x for x in pool if x[0] == force[k]]
        if not pool: raise SystemExit(f'DIRECTED: passage {k} has no usable take: retake it ({J[k]["say"][:60]})')
        best = max(t['acc'] for _, t in pool)
        pools.append([x for x in pool if x[1]['acc'] >= min(0.99, best)])
    st = lambda h: 12 * math.log2(h / ref)
    best = [[cost(t, J, D, ver, ref) for _, t in pools[0]]]; back = []
    K = 1.0 if ver == 'A' else 1.7
    for n in range(1, len(J)):
        row, bk = [], []
        want = (D.cat(J[n]['idx'][0])['level'] - D.cat(J[n - 1]['idx'][-1])['level']) * K
        for _, t in pools[n]:
            opts = []
            for m, (_, p) in enumerate(pools[n - 1]):
                step = st(t['sents'][0]['hz']) - st(p['sents'][-1]['hz'])
                c_ = best[-1][m] + 0.35 * abs(step - want) + 1.0 * max(0, abs(step) - 4)
                if D.raw: c_ += 0.6 * max(0, abs(t['level'] - p['level']) - 1.5) + 0.4 * max(0, abs(t['tilt'] - p['tilt']) - 2.5)   # no jump in level or tone
                opts.append(c_)
            m = int(np.argmin(opts)); row.append(opts[m] + cost(t, J, D, ver, ref)); bk.append(m)
        best.append(row); back.append(bk)
    m = int(np.argmin(best[-1])); path = [m]
    for bk in back[::-1]: m = bk[m]; path.append(m)
    return [pools[n][m] for n, m in enumerate(path[::-1])]


# ---------------- assembly ----------------
# The sound (28 Dec 2026, Albert: "some kind of distant sounding voice", "like someone's taking a breath before speaking"): nothing is time
# stretched or pitch shifted (the phase vocoder cut the voice's harmonics-to-noise by 0.7 dB and made it diffuse), no echo, no added noise,
# and what stands alone in a pause (a breath, a mouth noise) is muted. Pace and pitch come from choosing takes.
CHAIN = ('highpass=f=70,equalizer=f=150:t=q:w=1:g=1.0,equalizer=f=3500:t=q:w=1:g=1.5,acompressor=threshold=-18dB:ratio=1.6:attack=12:release=90,'
         'deesser=i=0.35:m=0.5:f=0.5,treble=g=2:f=5500')   # presence; s stays 4 dB or more under v4's


def ff(a, sr, flt):
    import numpy as np
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', flt, '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-'],
                       input=a.astype('<f4').tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, '<f4').copy()


def envelope(a, sr):
    """Level every 5 ms, in dB against the take's loud level."""
    import numpy as np
    n = int(.005 * sr); m = len(a) // n
    e = 20 * np.log10(np.sqrt(np.mean(a[:m * n].reshape(m, n) ** 2, 1)) + 1e-9)
    return e - np.percentile(e, 95), n


def islands(a, sr, thr=-40):
    """Stretches louder than thr, each with its peak, how periodic (voiced) it is and where its spectrum sits."""
    import numpy as np
    e, n = envelope(a, sr); e = np.convolve(e, np.ones(3) / 3, 'same'); out, i, m = [], 0, len(e)
    while i < m:
        if e[i] <= thr: i += 1; continue
        j = i
        while j < m and e[j] > thr: j += 1
        seg = a[i * n:j * n]; W = int(.03 * sr); per, cen = [], []
        for k in range(0, max(1, len(seg) - W), W // 2):
            x = seg[k:k + W]
            if len(x) < W: continue
            x = x - x.mean(); r = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * W)) ** 2)[:W]
            per.append(float(r[int(sr / 300):int(sr / 70)].max() / (r[0] + 1e-12)))
            P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(W, 1 / sr); cen.append(float((P * f).sum() / (P.sum() + 1e-12)))
        out.append(dict(i0=i * n, i1=j * n, pk=float(e[i:j].max()), per=float(np.median(per)) if per else 0.0, cen=float(np.median(cen)) if cen else 0.0))
        i = j
    return out


def is_breath(x, sr):
    """Quiet, unvoiced, mid-pitched noise standing alone: a breath or a mouth noise. A released t / k / s sits higher (above 3.5 kHz)."""
    d = (x['i1'] - x['i0']) / sr
    return x['pk'] < -22 and x['per'] < 0.30 and x['cen'] < 3500 and 0.02 <= d <= 0.45


def debreath(a, sr):
    """-> (the take with breaths and everything under -40 dB for 40 ms or more muted, the muted breaths as (start s, end s, peak dB))."""
    import numpy as np
    keep = np.ones(len(a), np.float32); found = []
    for x in islands(a, sr):
        if is_breath(x, sr):
            pad = int(.015 * sr); keep[max(0, x['i0'] - pad):min(len(a), x['i1'] + pad)] = 0
            found.append((round(x['i0'] / sr, 2), round(x['i1'] / sr, 2), round(x['pk'])))
    e, n = envelope(a, sr); run = 0
    for k, q in enumerate(list(e < -40) + [False]):
        if q: run += 1; continue
        if run >= 8: keep[(k - run + 1) * n:(k - 1) * n] = 0
        run = 0
    f = int(.008 * sr); keep = np.convolve(keep, np.ones(f) / f, 'same').astype(np.float32)
    return a * keep, found


def segments(chosen, J, D, ver):
    """-> (sr, one dict a sentence: the audio, its pause, its passage)."""
    import numpy as np, soundfile as sf
    out, sr = [], None
    for key, t in chosen:
        a, sr = sf.read(t['path'], dtype='float32')
        a, breaths = debreath(a, sr)
        a = ff(a, sr, CHAIN)
        e, h = envelope(a, sr)
        edges = [0.0] + t['cuts'] + [len(a) / sr]
        for q, i in enumerate(J[t['row']]['idx']):
            on = np.flatnonzero(e[int(edges[q] * 200):int(edges[q + 1] * 200)] > -42)
            s0 = max(edges[q], edges[q] + on[0] * .005 - .02); s1 = min(edges[q + 1], edges[q] + on[-1] * .005 + .05)
            # inside the sentence: a silence longer than 0.35 s is shortened to 0.3; a reveal gets a short pause of its own
            a0, b0 = int(s0 * 200), int(s1 * 200); quiet = e[a0:b0] < -38
            cuts, run = [], 0
            for x, qq in enumerate(quiet):
                if qq: run += 1
                else:
                    if run > 70: cuts.append(((x - run + 30) * .005, (x - 30) * .005))
                    run = 0
            W = [w for w in t['words'] if s0 - .05 <= w[1] < s1]
            ins, reveals = [], []
            for word, nxt in D.st.get('reveal_within', {}).get(str(D.lines[i]['p']), []):
                for x in range(len(W) - 1):
                    ww = W[x][0].strip(' .,!?').lower(); nx = W[x + 1][0].strip(' .,!?').lower()
                    hit = nx == word if word == 'with' else (ww == word and (nxt is None or nx.startswith(nxt)))
                    if not hit: continue
                    lo, hi = int(max(s0, W[x][2] - .15) * 200), int((W[x + 1][1] + .12) * 200)
                    z = lo + int(np.argmin(e[lo:hi]))
                    if e[z] < -32: ins.append((z * .005 + .0025 - s0, .14)); reveals.append(word)
                    break
            parts, last = [], 0.0
            seg = a[int(s0 * sr):int(s1 * sr)]; f = int(.008 * sr)
            for c0, c1, add in sorted([(c0, c1, 0.0) for c0, c1 in cuts] + [(p, p, d) for p, d in ins]):
                left = seg[int(last * sr):int(c0 * sr)].copy()
                if len(left) > f: left[-f:] *= np.linspace(1, 0, f)
                parts += [left, np.zeros(int(add * sr), np.float32)]; last = max(last, c1)
            seg = np.concatenate(parts + [seg[int(last * sr):].copy()])
            out.append(dict(i=i, key=key, passage=t['row'], audio=seg, pause=D.pause(i, ver), reveals=reveals,
                            breaths=[b for b in breaths if edges[q] <= b[0] < edges[q + 1]]))
    return sr, out


def shape(items, sr, D, ver):
    """Level only: each sentence to its section's level. No stretching, no pitch change."""
    import numpy as np
    for x in items:
        i = x['i']
        level = {'grave': -1.6, 'warm': 0.0, 'curious': 0.0, 'energy': 1.2, 'brisk': -0.3}[D.st['paragraphs'][str(D.lines[i]['p'])]] * (1.0 if ver == 'A' else 1.6)
        a = x['audio']; n = int(.02 * sr); m = len(a) // n; e = np.mean(a[:m * n].reshape(m, n) ** 2, 1)
        rms = 10 * np.log10(np.mean(e[e > np.percentile(e, 95) * 1e-3]))
        a = a * 10 ** ((-20 + level - rms) / 20); f = int(.008 * sr); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
        x.update(audio=a.astype(np.float32), level=level)


def lufs(f):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[1]
    return float(re.search(r'I:\s+(-[\d.]+)', o).group(1))


def master(items, sr, D, out, name):
    """Concatenate with the pauses (digital silence: the engine's own floor), one fixed gain to -16 LUFS with a peak limiter. -> the sentence rows."""
    import numpy as np, soundfile as sf
    t, chunks, recs = 0.15, [np.zeros(int(.15 * sr), np.float32)], []
    for n, x in enumerate(items):
        pause = x['pause']
        gap = np.zeros(int(pause * sr), np.float32)
        r = D.lines[x['i']]; d = len(x['audio']) / sr
        recs.append(dict(p=r['p'], s=r['s'], sec=r['sec'], vis=r['vis'], text=r['text'], say=r['say'], t0=round(t if n else 0.0, 3),
                         dur=round(d + len(gap) / sr + (0 if n else .15), 3), speech=round(d, 3), take=x['key'], passage=x['passage'], pause=pause,
                         breaths_muted=len(x['breaths']), reveals=x['reveals']))
        chunks += [x['audio'], gap]; t += d + len(gap) / sr
    raw, wav = out / f'{name}_raw.wav', out / f'{name}.wav'
    sf.write(raw, np.concatenate(chunks), sr, subtype='FLOAT')
    mix = raw
    g = -16 - lufs(mix)
    for _ in range(3):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mix), '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=48000',
                        '-ar', '48000', '-c:a', 'pcm_s16le', str(wav)], check=True)
        L = lufs(wav)
        if abs(-16 - L) < .2: break
        g += -16 - L
    (out / f'{name}_sentences.json').write_text(json.dumps(recs, indent=0, ensure_ascii=False))
    return recs


# ---------------- the raw chain (the default) ----------------
# Albert, 28 Dec 2026: "Much better i prefer 5 voice A raw take.mp3". The takes are joined whole, as the engine made them.
# A scrap of voice or a breath standing apart at a take's head or tail is cut off before joining (scrap_check.py, 8 ms fade): Albert heard it as
# speech cut off. LEFT OUT on purpose: equaliser, compressor, de-esser, treble, time stretch, pitch shift, echo, added noise, breath muting, per-section level.
# (1 Jan 2027: the film's sharper sound, "Voice 3 definitely", is laid on at the render, pipeline/render/engine/voice_sound.py; these files stay raw.)
# The only other change to the sound: one constant gain for the whole narration (and a limiter that touches single peaks only).
def room(takes, sr, sec):
    """`sec` seconds of the engine's own quiet (its quietest 0.1 s, forwards and backwards), never digital zeros."""
    import numpy as np
    n = int(.1 * sr); best = None
    for a in takes:
        for i in range(0, len(a) - n, n):
            x = a[i:i + n]; r = float(np.mean(x * x))
            if r > 0 and (best is None or r < best[0]): best = (r, x)
    if best is None: return np.zeros(int(sec * sr), np.float32)
    loop = np.concatenate([best[1], best[1][::-1]])
    return np.resize(loop, int(sec * sr)).astype(np.float32)


def gap_after(n, chosen, J, D):
    """Silence added after passage n so that the whole pause (the take's own tail + this + the next take's lead) follows the meaning."""
    if n + 1 == len(chosen): return 0.3
    cur, nxt = chosen[n][1], chosen[n + 1][1]
    i, j = J[cur['row']]['idx'][-1], J[nxt['row']]['idx'][0]
    want = D.pause(i, 'A')
    if D.lines[i]['p'] == D.lines[j]['p']: want = min(want, 0.45)       # a long paragraph cut in two generations
    if D.lines[i]['sec'] != D.lines[j]['sec']: want += 0.3
    return round(max(0.0, want - cur['tail'] - nxt['lead']), 3)


def clean_takes(chosen, J, D, align=None):
    """Every take without the engine's scraps of voice at its head or tail (scrap_check.py); lead, tail, cuts and word times move with it.
    Nothing else in the sound changes. -> (chosen, audio, sr, [(passage, s cut at the head, s cut at the tail)])."""
    import numpy as np, soundfile as sf
    sys.path.insert(0, str(HERE)); import scrap_check as C
    out, audio, cuts, sr = [], [], [], None
    for key, tk in chosen:
        a, sr = sf.read(tk['path'], dtype='float32')
        first, last = (align or C.align)(a, sr, ' '.join(D.lines[i]['say'] for i in J[tk['row']]['idx']))
        a, h, t = C.trim(a, sr, first, last)
        if h or t:
            e, _ = envelope(a, sr); dh = h / sr; on = max(0.0, first - dh)
            tk = dict(tk, cuts=[round(c - dh, 3) for c in tk['cuts']],
                      lead=round(float(np.argmax(e > -42) * .005), 3), tail=round(float(np.argmax(e[::-1] > -42) * .005), 3),
                      words=[[w[0], min(max(w[1] - dh, on), len(a) / sr), min(max(w[2] - dh, on), len(a) / sr), *w[3:]] for w in tk['words']])
            cuts.append((tk['row'], round(dh, 3), round(t / sr, 3)))
        out.append((key, tk)); audio.append(a)
    return out, audio, sr, cuts


def join_raw(chosen, J, D, gaps=None, words=None, align=None, cut=None):
    """-> (audio, sr, one row a sentence: t0, dur, take), in the engine's own level. Scraps of voice are cut before joining (listed in `cut`)."""
    import numpy as np
    chosen, takes, sr, cuts = clean_takes(chosen, J, D, align)
    if cut is not None: cut.extend(cuts)
    parts, rows, t = [], [], 0.0
    if cuts and cuts[0][0] == chosen[0][1]['row'] and cuts[0][1] and chosen[0][1]['lead'] < .2:     # the film does not open on the first sample of a word
        parts.append(room(takes, sr, .2 - chosen[0][1]['lead'])); t = len(parts[0]) / sr
    for n, ((key, tk), a) in enumerate(zip(chosen, takes)):
        g = gaps[n] if gaps is not None else gap_after(n, chosen, J, D)
        parts += [a, room(takes, sr, g)]
        idx = J[tk['row']]['idx']; edges = [0.0] + tk['cuts'] + [len(a) / sr + g]
        for q, i in enumerate(idx):
            r = D.lines[i]
            t0, t1 = 0.0 if n == 0 and q == 0 else t + edges[q], t + edges[q + 1]
            rows.append(dict(p=r['p'], s=r['s'], sec=r['sec'], vis=r['vis'], text=r['text'], say=r['say'], t0=round(t0, 3),
                             dur=round(t1 - t0, 3), take=key, passage=tk['row']))
        for w in tk['words']:
            if words is not None and w[1] is not None: words.append([w[0].strip(), round(t + w[1], 3), round(t + w[2], 3), tk['row']])
        t += len(a) / sr + len(parts[-1]) / sr
    return np.concatenate(parts), sr, rows


def one_gain(raw, sr, wav, gain=None):
    """Write wav at 48 kHz with ONE constant gain (-16 LUFS when gain is None). -> (gain dB, samples the limiter touched, share)."""
    import numpy as np, soundfile as sf
    tmp = pathlib.Path(str(wav) + '.raw.wav'); sf.write(tmp, raw, sr, subtype='FLOAT')
    g = -16 - lufs(tmp) if gain is None else gain
    over = float(np.mean(np.abs(raw) * 10 ** (g / 20) > 0.84))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=30:level=false,aresample=48000',
                    '-ar', '48000', '-c:a', 'pcm_s16le', str(wav)], check=True)
    tmp.unlink()
    return g, over


def assemble_raw(a, v, D, J, chosen, out):
    import numpy as np, soundfile as sf
    hook_n = sum(1 for r in D.lines if r['p'] < D.hook)
    W, cut_off = [], []
    both, sr, rows = join_raw(chosen, J, D, words=W, cut=cut_off)
    (out / 'scraps_cut.json').write_text(json.dumps([dict(passage=p, head_s=h, tail_s=t) for p, h, t in cut_off]))
    (out / 'narration_words.json').write_text(json.dumps({'note': 'video time (hook first); [word as heard, start s, end s, passage]', 'words': W}, ensure_ascii=False))
    first_body = next(r for r in rows if r['p'] >= D.hook); cut = first_body['t0']
    g, over = one_gain(both, sr, out / 'narration.wav')
    one_gain(both[:int(cut * sr)], sr, out / 'hook.wav', g); one_gain(both[int(cut * sr):], sr, out / 'body.wav', g)
    hook = rows[:hook_n]; body = [dict(r, t0=round(r['t0'] - cut, 3)) for r in rows[hook_n:]]
    for name, rs in (('hook_sentences', hook), ('body_sentences', body), ('sentences', hook + body)):
        (out / f'{name}.json').write_text(json.dumps(rs, indent=0, ensure_ascii=False))
    print(f'one gain {g:+.2f} dB; share of samples at the limiter {over:.5%}')
    return hook, body


def assemble(a):
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import heavylock; heavylock.acquire('directed assemble')      # Q12: a speech model and every take
    v = vdir(a.video); D = Direction(v, a.name); J = load(v / f'{a.name}_joined_lines.json')
    td = pathlib.Path(a.takes_dir); out = pathlib.Path(a.out or td / 'out'); out.mkdir(parents=True, exist_ok=True)
    if a.first_chapter: J = J[:fc().through_chapter_1([r['sec'] for r in J])]
    for d in sorted(td.glob('j*')):
        f = jobfile(v, a.version, d.name[1:])
        if not (d / 'rows.json').exists(): (d / 'rows.json').write_text(f.read_text())
    res = by_words(analyse(td, J, D.lines), J)
    force = {int(k): t for k, t in (x.split('=') for x in a.force.split(',') if x)}
    chosen = pick(res, J, D, a.version, force)
    if a.first_chapter:                              # the sample: joined raw, one gain, then measured; nothing else is made
        audio, sr, rows = join_raw(chosen, J, D)
        one_gain(audio, sr, out / 'chapter.wav'); (out / 'chapter_sentences.json').write_text(json.dumps(rows, indent=0, ensure_ascii=False))
        code, text = fc().check(v.parent, out / 'chapter.wav', out / 'chapter_sentences.json', fc().key_of(v.parent, a.name, a.version))
        sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import voice_sound
        print(text); print(f"his sample to hear (the film's sound; chapter.wav stays raw for the checks): {voice_sound.finish(out / 'chapter.wav', out / 'chapter_film.wav')}")
        if code: raise SystemExit(code)
        return
    hook_n = sum(1 for r in D.lines if r['p'] < D.hook)
    if D.raw: hook, body = assemble_raw(a, v, D, J, chosen, out)
    else:
        sr, items = segments(chosen, J, D, a.version); shape(items, sr, D, a.version)
        hook = master(items[:hook_n], sr, D, out, 'hook'); body = master(items[hook_n:], sr, D, out, 'body')
        (out / 'sentences.json').write_text(json.dumps(hook + body, indent=0, ensure_ascii=False))
    pd = {}
    for r in hook: pd[r['p']] = pd.get(r['p'], 0) + r['dur']
    (out / 'hook_durs.json').write_text(json.dumps({'lines': [r['text'] for r in hook], 'durs': [r['dur'] for r in hook], 'pdurs': [pd[p] for p in sorted(pd)]}))
    (out / 'body_passages.json').write_text(json.dumps({'passages': [dict(passage=k, idx=j['idx'], say=j['say']) for k, j in enumerate(J) if j['idx'][0] >= hook_n]}, indent=0))
    (out / 'body_joins.json').write_text(json.dumps([dict(sentence=n + 1, boundary_t=round(r['t0'] + r['dur'], 3), how='raw takes joined' if D.raw else 'directed') for n, r in enumerate(body)], indent=1))
    (out / 'takes_directed.json').write_text(json.dumps([dict(passage=t['row'], take=k, acc=t['acc'], clarity=t['clarity'], breaths=t['loud_breaths'], level=t['level']) for k, t in chosen], indent=1))
    bad = [(t['row'], k) for k, t in chosen if t['acc'] < 0.99]
    print(f"hook {sum(r['dur'] for r in hook):.1f} s, body {sum(r['dur'] for r in body):.1f} s; passages whose best take is under 0.99 heard (listen, retake): {bad or 'none'}")


def main(argv):
    p = argparse.ArgumentParser(description='directed narration'); p.add_argument('step', choices=['prepare', 'launch', 'fetch', 'assemble']); p.add_argument('video')
    p.add_argument('--version', choices=['A', 'B'], required=True); p.add_argument('--takes', type=int, default=6); p.add_argument('--jobs', type=int, default=8)
    p.add_argument('--name', default='v5'); p.add_argument('--new-only', action='store_true'); p.add_argument('--quotes', action='store_true', help='voice passages the direction marks as a quote a little calmer'); p.add_argument('--from-job', type=int, default=1)
    p.add_argument('--timeout', type=int, default=1500); p.add_argument('--go', action='store_true'); p.add_argument('--into', default='')
    p.add_argument('--takes-dir', default=''); p.add_argument('--out', default=''); p.add_argument('--force', default='')
    p.add_argument('--first-only', action='store_true', help='launch / fetch only the hook-to-chapter-1 jobs (advised for a new voice)')
    p.add_argument('--first-chapter', action='store_true', help='assemble only hook to chapter 1 and run the first-chapter voice check on it')
    a = p.parse_args(argv)
    {'prepare': prepare, 'launch': launch, 'fetch': fetch, 'assemble': assemble}[a.step](a)


if __name__ == '__main__': main(sys.argv[1:])
