#!/usr/bin/env python3
"""gpu_images.py: unique pictures for a video, batch-made on a Hugging Face GPU (R18a, R18g; Albert, 20 Dec 2026).

  python3 pipeline/imagery/gpu_images.py plan  content/<folder> [--paras 45-53] [--jobs N]       prompts, counts, jobs, worst and expected cost; launches nothing
  python3 pipeline/imagery/gpu_images.py run   content/<folder> [--paras 45-53] [--jobs 2] [--flavor a100-large] [--timeout 1200] [--wait 2400] [--approval "box words"] [--again]
        run again after a crash, or while a job is still running (exit 3): it adopts the jobs that are out and never sends their pictures twice.
  python3 pipeline/imagery/gpu_images.py fetch content/<folder> TAG[,TAG...]                    (when a run was interrupted)

VERSIONS (29 Dec 2026; the default is ONE since 30 Dec: of 737 SpaceX v5/v6 images not used, about 60 were re-made for a visible fault). `--versions 2` or `3` orders that many seeds of each
HARD picture (people, hands, machines, crowds: HARD_WORDS; the art-director overrides with `hard: true|false` and `hard_why: "..."` on the note) into visuals/versions/<id>__vN.jpg,
never into backgrounds/: pipeline/imagery/picks.py makes the sheets and places the confirmed one. An id in visuals/picks.yaml is never ordered again.
BEFORE THE MONEY (30 Dec 2026; advice, never a block): pictures no scene of visuals/SCENES.yaml shows under spoken words are named, and a video with no picture yet is told to
order `--sample 16` first (the real command, spread over the plan) and look. With no --jobs/--timeout the split is chosen here (split()).
Input: visuals/image_notes.yaml: `images: {id: {p: paragraph, note: "what the picture shows", w, h, kind?}}` = the script's picture notes, one per unique picture.
The prompt of each is the HOUSE STYLE (the same words as visuals/background_prompts.py STYLE: storybook editorial illustration, ink outlines, flat warm watercolour, no lettering) + the note.
From v5 a video sets its own (style_of): visuals/imagery.json "version": "v5" with "style" (and "portrait_style" for notes marked portrait: true); `people: true` on a note allows people in it.
Pictures are made with Z-Image-Turbo (Apache-2.0) on a100-large in N parallel jobs (never L4: long waits) and land in visuals/backgrounds/<id>.jpg (id = the file name = the name the spec uses),
with their depth maps (Depth Anything V2 Small, Apache-2.0) in visuals/depth/<id>.png (same job; see depth_motion.py). It appends the model, licence and cost to visuals/jobs.yaml and sessions/costs.csv
(an ESTIMATE row before each job, the ACTUAL row after). Refuses above the run limit ($3, imagery_targets.json spend.max_run_usd) by worst case.
Launch, run record, money guard and off switch: pipeline/paidjob.py."""
import contextlib, hashlib, json, pathlib, re, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(ROOT / 'pipeline'))
import imagery_plan as ip
import _hfjob as hj
import paidjob

STYLE = ("Storybook editorial illustration, ink outlines with flat warm watercolour, newspaper-cartoon style, full-bleed "
         "16:9 frame. No text, no letters, no words, no signs, no logos. ")
GUARD = " No people. Nothing drawn with lettering or numbers. Rockets, if any: smooth plain cylinders, no windows, no fins unless stated."


# A video from v5 on brings its own style (Albert, 27 Dec 2026: realistic, not cartoony): visuals/imagery.json {"version": "v5", "style": "...", "portrait_style": "..."}.
LETTERING = " No text, no letters, no words, no signs, no logos."      # asked for in every own-style prompt, whatever the style string says
NOBODY = " No people."
ROCKETS = " Rockets, if any: smooth plain cylinders, no windows, no fins unless stated."      # own style: only for a note that asks for a rocket (PROBLEMS P82, INBOX i606: naming rockets drew them)


def style_of(video):
    """-> None (the house style, as always: no visuals/imagery.json, or one that is neither v5 nor names a style), or {'style':, 'portrait_style':}. A file that cannot be read,
    a style on a video that is not v5 or later, or a v5 video with no style is a named refusal before anything is launched: a guess would buy pictures in the wrong style."""
    f = pathlib.Path(video) / 'visuals/imagery.json'
    if not f.exists(): return None
    no = lambda why: SystemExit(f'REFUSED: {f} {why}. Nothing was launched.')
    try: d = json.loads(f.read_text())
    except (OSError, ValueError, RecursionError) as e: raise no(f'cannot be read ({type(e).__name__})')
    if not isinstance(d, dict): raise no('is not an object')
    kind = ip.version_kind(d.get('version'))
    if kind == 'unknown': raise no(f'has version {str(d.get("version"))[:30]!r}, not a known form (write v5 or v5.1)')
    if kind != 'v5':
        if 'style' in d or 'portrait_style' in d: raise no(f'sets a style but its version is {d.get("version")!r}, not v5 or later')
        return None
    out = {}
    for k in ('style', 'portrait_style'):
        if k not in d and k == 'portrait_style': continue
        if not isinstance(d.get(k), str) or not d[k].strip(): raise no(f'says version {d["version"]} and its "{k}" is missing or not a text')
        out[k] = d[k].strip()
    return out


def prompt(it, own=None):
    """the house style, or the video's own (`own` = style_of()). Own style: a picture shows people only when its image_notes.yaml entry says `people: true` or `portrait: true`
    (a portrait takes portrait_style); the lettering ban stays in every case."""
    if own is None: return STYLE + it['note'].strip() + GUARD
    portrait = it.get('portrait') is True
    if portrait and 'portrait_style' not in own: raise SystemExit('REFUSED: a picture note says portrait: true and visuals/imagery.json has no portrait_style. Nothing was launched.')
    people = portrait or it.get('people') is True
    guard = GUARD.replace(NOBODY, '') if re.search(r'\b(rocket|booster|launcher|falcon|starship)', it['note'], re.I) else GUARD.replace(NOBODY, '').replace(ROCKETS, '')
    return f"{own['portrait_style' if portrait else 'style']} {it['note'].strip()}{LETTERING}{'' if people else NOBODY}{guard}"


def seed(i): return int(hashlib.md5(i.encode()).hexdigest()[:6], 16)


VERSIONS = 3      # the most of a hard picture
DEFAULT_VERSIONS = 1
HARD_WORDS = re.compile(r'\b(people|person|man|men|woman|women|child|children|family|worker|engineer|technician|crew|team|founder|staff|astronaut|pilot|driver|investor|customer|crowd|audience|queue|'
                        r'hand|finger|face|portrait|machine|machinery|engine|robot|crane|excavator|vehicle|car|truck|van|tractor|turbine|gears?|assembly line|production line)s?\b', re.I)
NOT_THERE = re.compile(r'\b(no|without) (any )?(people|persons?|hands?|crowds?|faces?|machines?|vehicles?|cars?)\b', re.I)      # "no people" is not a picture of people


def hard_of(i, it):
    """-> (True|False, why). The rule reads the note; `hard:` on the note overrides it, and only with a reason (hard_why)"""
    if 'hard' in it:
        why = str(it.get('hard_why') or '').strip()
        if not isinstance(it['hard'], bool) or len(why) < 10: raise SystemExit(f'REFUSED: visuals/image_notes.yaml {i}: `hard:` must be true or false with `hard_why:` saying why (10 characters or more). Nothing was launched.')
        return it['hard'], f'art-director: {why}'
    if it.get('people') is True or it.get('portrait') is True: return True, 'the note allows people'
    m = HARD_WORDS.search(NOT_THERE.sub(' ', it['note']))
    return (True, f'the note names "{m[0].lower()}"') if m else (False, 'no person, hand, machine or crowd named')


def version_of(item):
    """'<id>__v2' -> ('<id>', 2); any other name -> (name, 0)"""
    m = re.fullmatch(r'(.+)__v([1-9])', item)
    return (m[1], int(m[2])) if m else (item, 0)


def picks(video):
    """-> {id: the confirmed pick} of visuals/picks.yaml"""
    return (ip.load_yaml(pathlib.Path(video) / 'visuals/picks.yaml') or {}).get('picks') or {}


def file_of(video, item):
    """where the picture made for `item` lands: a version is a candidate, kept out of the folder the film reads"""
    return pathlib.Path(video) / ('visuals/versions' if version_of(item)[1] else 'visuals/backgrounds') / f'{item}.jpg'


def split(n, flavor, cap):
    """-> (jobs, timeout seconds) for n images: about 60 a job (at most 6 side by side) with a timeout 1.4 x the expected time (the slowest job seen was 1.25 x; a job that
    times out keeps nothing); fewer jobs while the worst case of all is over the run limit"""
    for jobs in range(max(1, min(6, -(-n // 60))), 0, -1):
        timeout = max(900, int(-(-minutes(n / jobs) * 60 * 1.4 // 60)) * 60)
        if hj.worst_cost(flavor, timeout) * jobs <= cap: break
    return jobs, timeout


def minutes(k): return 1.7 + 0.1 * k      # one job of k pictures with depth: fitted to the 64 a100-large jobs of SpaceX (1,547 pictures, visuals/jobs.yaml, 29 Dec 2026)


def advice(video, items):
    """-> lines said before the money is spent; none blocks. Both come from where SpaceX v5/v6's unused images went: plans rebuilt before a picture was ever shown under its
    words, and a fault of the prompt itself (every prompt named rockets) that a first look at a few would have caught."""
    if not items: return []
    video = pathlib.Path(video); out = []; f = video / 'visuals/SCENES.yaml'
    ids = sorted({version_of(it['id'])[0] for it in items})
    if not f.exists(): out.append(f'ADVICE plan: no visuals/SCENES.yaml yet, so none of these {len(ids)} pictures has been placed under its spoken words. Write the scene plan first, then order.')
    else:
        placed = {re.sub(r'__v\d+$', '', x) for x in re.findall(r'visuals/(?:backgrounds|versions)/([A-Za-z0-9_.-]+?)\.(?:jpg|png)', f.read_text())}
        lone = [i for i in ids if i not in placed]
        if lone: out.append(f'ADVICE plan: {len(lone)} of {len(ids)} pictures are in no scene of visuals/SCENES.yaml ({", ".join(lone[:6])}{" ..." if len(lone) > 6 else ""}): place each under its words, or drop its note, before ordering.')
    notes = (ip.load_yaml(video / 'visuals/image_notes.yaml') or {}).get('images', {})
    if len(ids) > 16 and not picks(video) and not any(file_of(video, x).exists() for i in notes for x in [i, *(f'{i}__v{k}' for k in range(1, VERSIONS + 1))]):
        out.append('ADVICE first order: no picture of this video exists yet. Order `run content/<folder> --sample 16` first, look at all of them, then run without --sample for the rest.')
    return out


def paras(a):
    s = a.split('-') if a else None
    return (int(s[0]), int(s[-1])) if s else (0, 10 ** 6)


def todo(video, rng, made=False, versions=DEFAULT_VERSIONS):
    """the pictures to order: one entry per image, a hard picture `versions` of them (made=True: every entry that could ever have been asked, whether or not its file is there)"""
    d = ip.load_yaml(pathlib.Path(video) / 'visuals/image_notes.yaml') or {}
    own = style_of(video); picked = picks(video); out = []
    for i, v in d.get('images', {}).items():
        if not rng[0] <= v.get('p', 0) <= rng[1]: continue
        if not made and (i in picked or file_of(video, i).exists()): continue
        one = dict(id=i, prompt=prompt(v, own), w=v.get('w', 1344), h=v.get('h', 768), seed=seed(i))
        many = [dict(one, id=f'{i}__v{k}', seed=seed(i if k == 1 else f'{i}__v{k}')) for k in range(1, (VERSIONS if made else versions) + 1)]
        if made: out += [one, *many]; continue
        have = any(file_of(video, f'{i}__v{k}').exists() for k in range(1, VERSIONS + 1))      # candidates of ANY number wait for a pick (a sample may hold only v3): never the plain picture beside them
        if versions > 1 and hard_of(i, v)[0]: out += [x for x in many[:versions] if not file_of(video, x['id']).exists()]
        elif not have: out.append(one)
    return out


def jobs_yaml_add(video, row):
    import yaml
    f = pathlib.Path(video) / 'visuals/jobs.yaml'; d = ip.load_yaml(f) or {}; d.setdefault('jobs', []).append(row); f.write_text(yaml.safe_dump(d, sort_keys=False))


def price_h(flavor): return hj.PRICE_PER_MIN[flavor] * 60


def run_cap():
    """the pictures launcher's own run limit (channel/imagery_targets.json spend.max_run_usd, the file imagery_plan.targets() reads) by the one rule for a limit, or a named refusal: a NaN there never refused, a missing key was a raw KeyError"""
    sys.path.insert(0, str(ROOT / 'pipeline')); import spend_guard
    name = str(ip.TARGETS_FILE.relative_to(ip.ROOT)) if ip.TARGETS_FILE.is_relative_to(ip.ROOT) else str(ip.TARGETS_FILE)      # the file's own name, as imagery_plan holds it: a refusal must send the reader to the file that is read
    try: t = ip.targets()
    except (OSError, ValueError, RecursionError) as e: raise SystemExit(f'REFUSED: {name} cannot be read ({type(e).__name__}): the pictures launcher needs its run limit. Nothing was launched.')
    spend = t.get('spend') if isinstance(t, dict) else None
    return spend_guard.limit_value(spend.get('max_run_usd') if isinstance(spend, dict) else None, f'{name} spend.max_run_usd')


def sigs_now(video, kind, items):
    """{item: fingerprint of what would be asked for TODAY}: a picture = its whole spec entry (prompt, size, seed); a depth map = the content of the picture it is made from, as the launch key does"""
    if kind == 'image':
        now = {it['id']: paidjob.key_of(it) for it in todo(video, (0, 10 ** 6), made=True)}; return {i: now.get(i) for i in items}
    return {i: hashlib.sha256((video / i).read_bytes()).hexdigest() if (video / i).exists() else None for i in items}


def own(rec):
    """launched from this worktree by a record made here (not found on the hub)"""
    return rec.get('root') == str(ROOT) and not rec.get('from_hub')


def usable(video, kind, rec):
    """the items of a job that are still what this worktree asks for"""
    if rec.get('sigs') is None: return list(rec['items']) if own(rec) else []
    now = sigs_now(video, kind, rec['items'])
    return [i for i in rec['items'] if now[i] is not None and rec['sigs'].get(i) == now[i]]


def take(video, tag, only=None, overwrite=True):
    """download one job's results into the video's folders (only: these names; overwrite=False: a file that is there is kept) -> number of files the job made"""
    out = hj.fetch(tag, ROOT / 'WORK' / f'gpu_{tag}'); n = 0
    for sub, ext, home in (('img', 'jpg', 'backgrounds'), ('depth', 'png', 'depth')):
        for f in (out / sub).glob(f'*.{ext}'):
            n += 1
            dest = video / 'visuals' / (('versions' if sub == 'img' else 'versions/depth') if version_of(f.stem)[1] else home); dest.mkdir(parents=True, exist_ok=True)
            if only is not None and f.stem not in only: print(f'not taken: {f.name} of {tag} was made for an older note or picture'); continue
            if not overwrite and (dest / f.name).exists(): print(f'kept the existing {dest.name}/{f.name} (delete it to take the one made by {tag})'); continue
            shutil.copy(f, dest / f.name)
    shutil.rmtree(ROOT / 'WORK' / f'gpu_{tag}', ignore_errors=True); return n


def take_run(video, kind, rec):
    return take(video, rec['tag'], {pathlib.Path(i).stem for i in usable(video, kind, rec)}, overwrite=own(rec) and rec['state'] == 'open')


def collect(video, rec, kind, model, limit):
    """wait for one job (outside the lock), then, inside it, log its ACTUAL, fetch and close. -> True done, False it failed, None still running"""
    if rec['state'] == 'open' and rec['stage'] not in paidjob.TERMINAL: hj.wait(rec['job_id'], limit=limit)
    with paidjob.locked():
        rec = paidjob.find(tag=rec['tag']) or rec      # another process may have finished it while this one waited
        closed = rec['state'] != 'open'
        if not closed: rec = paidjob.refresh(hj.api, rec)
        if rec['stage'] not in paidjob.TERMINAL: print(f"{rec['tag']}: job {rec['job_id']} is {rec['stage']}: run the same command again (it adopts this job)"); return None
        if rec['stage'] != 'COMPLETED': print(f"{rec['tag']}: job {rec['job_id']} ended {rec['stage']}"); ok = False
        else:
            try: ok = take_run(video, kind, rec) > 0
            except Exception as e: print(f"{rec['tag']}: the download failed ({type(e).__name__}): run the same command again"); return None
            if not closed: paidjob.done(rec, ok, '' if ok else 'the job completed but made no file')
            print('fetched' if ok else 'NOTHING FETCHED', rec['tag'])
        if not closed: jobs_yaml_add(video, dict(id=rec['tag'], kind=kind, model=model, hardware=rec['flavor'], est_usd=rec['est'], actual_usd=rec['actual_usd'], note=f"{len(rec['items'])} pictures, job {rec['job_id']}, {rec['stage']}"))
    return ok


def missing(video, kind, item):
    if kind == 'image': return version_of(item)[0] not in picks(video) and not file_of(video, item).exists()
    return not (video / 'visuals/depth' / f'{pathlib.Path(item).stem}.png').exists()


def pending(video, kind, again=False):
    """the runs still to deal with: the open ones, made true (adopted, or closed with $0 when never launched), and finished ones whose results went into ANOTHER worktree and are missing here (fetched again, free); only what is still asked for in the same words; --again skips this)."""
    with paidjob.locked():
        out = []
        for r in paidjob.records(kind, video.name):
            r = paidjob.resolve(hj.api, r)
            elsewhere = not again and r['state'] == 'closed' and r['stage'] == 'COMPLETED' and r.get('fetched') and r.get('fetched_in') != str(ROOT) and any(missing(video, kind, i) for i in usable(video, kind, r))
            if r['state'] == 'open' or elsewhere: out.append(r)
        return out


def adopt_unrecorded(video, kind, match, flavor, price, timeout, est):
    """a lost record or a fresh clone: a job on the hub that no record knows is matched by what it was asked to make (its spec file), so pictures already paid for are fetched, not sent again, however the batch is split now.
    match(spec) -> the items wanted here that this job makes."""
    found = []
    for job in paidjob.unrecorded(hj.api, kind, video.name):
        if paidjob.stage_of(job) not in paidjob.LIVE + ('COMPLETED',): continue
        tag = (job.labels or {}).get('ys_run')
        try:
            spec = json.loads(pathlib.Path(hj.hf_hub_download(hj.REPO, f'jobs/{tag}/in/{tag}.json', repo_type='dataset', local_dir=str(ROOT / 'WORK' / f'spec_{tag}'))).read_text())
            items = match(spec)
        except Exception as e:
            raise paidjob.Stop(f"REFUSED: job {job.id} ({paidjob.stage_of(job)}) of this video has no record here and what it makes cannot be read ({type(e).__name__}): try again (--again skips this and pays anew); nothing was launched.")
        shutil.rmtree(ROOT / 'WORK' / f'spec_{tag}', ignore_errors=True)
        if not items: continue
        rec = paidjob.adopt(hj.api, job, kind=kind, video=video.name, key=(job.labels or {}).get('ys_key', ''), items=items, flavor=flavor, price_h=price, timeout=timeout, est=est,
                            what=f'{len(items)} pictures', branch=paidjob.branch_of(video), approved_by='agent within the $3 run limit (Albert 19 Dec 2026)', sigs=sigs_now(video, kind, items))
        found.append(rec)
    return found


def main(a):
    if len(a) < 2 or a[0] not in ('plan', 'run', 'fetch'): sys.exit(__doc__)
    flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    video = pathlib.Path(a[1]).resolve(); rng = paras(flag('--paras')); n = int(flag('--jobs', 2)); flavor = flag('--flavor', 'a100-large'); timeout = int(flag('--timeout', 1200))
    versions = int(flag('--versions', DEFAULT_VERSIONS))
    if not 1 <= versions <= VERSIONS: sys.exit(f'REFUSED: --versions is 1 to {VERSIONS}. Nothing was launched.')
    model = 'Z-Image-Turbo'
    if a[0] == 'fetch':
        for tag in filter(None, a[2].split(',')):
            rec = paidjob.find(tag=tag)
            if rec and rec['state'] == 'open': collect(video, rec, 'image', model, 0)
            else: print('fetched' if take(video, tag) else 'NOTHING FETCHED', tag)      # a run from before the run records, or a second fetch of a closed one
        return 0
    results = []; out_now = []
    with paidjob.locked() if a[0] == 'run' else contextlib.nullcontext():      # from "what is already out" to the last launch: no other process moves a run in between
        if a[0] == 'run':
            runs = pending(video, 'image', '--again' in a)
            if '--again' not in a:
                # what is already bought is known by the request itself (words, seed, size), never by this run's --versions: `h1` and `h1__v1` are one picture
                asked = lambda s: (s.get('prompt'), s.get('seed'), s.get('w'), s.get('h'))
                wanted = {asked(it) for v in (1, VERSIONS) for it in todo(video, rng, versions=v) if not any(it['id'] in usable(video, 'image', r) for r in runs)}
                if wanted: runs += adopt_unrecorded(video, 'image', lambda spec: [s['id'] for s in spec.get('images', []) if asked(s) in wanted], flavor, price_h(flavor), timeout, 0.0)
            for r in runs:
                if r['state'] != 'open' or r['stage'] in paidjob.TERMINAL: results.append(collect(video, r, 'image', model, 0))      # finished while nobody waited: take it before deciding what is missing
                else: out_now.append(r); print(f"adopted: run {r['tag']} is already out with {len(r['items'])} pictures (job {r['job_id']}, {r['stage']})")
        covered = {i for r in paidjob.records('image', video.name) if r['state'] == 'open' for i in r['items']}      # includes a finished run whose download failed: never sent again
        out_already = {version_of(i)[0] for i in covered}      # a run that holds any version of a picture, or the picture itself, holds the picture
        items = [it for it in todo(video, rng, versions=versions) if version_of(it['id'])[0] not in out_already]
        said = advice(video, items)
        if '--sample' in a and items:
            k = int(flag('--sample', 16))
            if k < 1: sys.exit('REFUSED: --sample takes a number of images, 1 or more. Nothing was launched.')
            items = items[::max(1, -(-len(items) // k))]
        hard = {version_of(it['id'])[0] for it in items if version_of(it['id'])[1]}
        if items and '--jobs' not in a and '--timeout' not in a: n, timeout = split(len(items), flavor, run_cap())
        cap = run_cap(); n = max(1, min(n, len(items)))
        worst = hj.worst_cost(flavor, timeout) * n if items else 0.0; est = round(n * minutes(len(items) / n) * hj.PRICE_PER_MIN[flavor], 2) if items else 0.0
        pictures = len({version_of(it['id'])[0] for it in items})
        for line in said: print(line)
        print(f'{pictures} pictures ({len(hard)} hard{f", {versions} versions each" if versions > 1 else ", one version each"}): {len(items)} images to make, {n} job(s) on {flavor}: expected about ${est}, worst case ${worst} (timeout {timeout}s each; run limit ${cap:g})')
        if a[0] == 'plan':
            notes = (ip.load_yaml(video / 'visuals/image_notes.yaml') or {}).get('images', {})
            for i in sorted(hard): print(f'  hard: {i} ({hard_of(i, notes[i])[1]})')
            for it in items[:3]: print(' ', it['id'], '|', it['prompt'][:140])
            return 0
        if worst > cap: sys.exit(f'REFUSED: worst case ${worst} is over the ${cap:g} run limit; lower --jobs or --timeout' + ('; with hard pictures also: --versions 2, or ask Albert before ordering more than the limit' if hard else ''))
        if not items and not out_now and not results: print('nothing to make'); return 0
        if items:
            with hj.launch_lock(f'pictures {video.name}'):      # Q12: taken before any record or money row
                paidjob.require_on(); paidjob.guard(worst, video.name, flag('--approval', ''))      # the whole batch, before the first job
                for k in range(n):
                    ch = items[k::n]; spec = {'images': ch, 'depth': [c['id'] for c in ch if c['id'] not in ('p48map',)]}
                    rec = paidjob.start(hj.api, kind='image', video=video.name, key=paidjob.key_of('image', video.name, flavor, spec), items=[c['id'] for c in ch], flavor=flavor, price_h=price_h(flavor), timeout=timeout,
                                        est=est / n, what=f'image + depth batch, {len(ch)} pictures, Z-Image-Turbo + Depth Anything V2 Small', branch=paidjob.branch_of(video), approval=flag('--approval', ''), again='--again' in a,
                                        approved_by='agent within the $3 run limit (Albert 19 Dec 2026)', prepare=lambda tag: hj.upload(tag, spec), create=lambda tag, labels: hj.create(tag, labels, flavor, timeout), sigs={c['id']: paidjob.key_of(c) for c in ch})
                    out_now.append(rec); print('job out', rec['tag'], rec['job_id'])
    results += [collect(video, r, 'image', model, int(flag('--wait', 2400))) for r in out_now]
    if any(version_of(f.stem)[0] not in picks(video) for f in (video / 'visuals/versions').glob('*.jpg')): print(f'next: python3 pipeline/imagery/picks.py sheet content/{video.name}')
    return 3 if None in results else 1 if False in results else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
