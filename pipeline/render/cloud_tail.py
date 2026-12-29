#!/usr/bin/env python3
"""cloud_tail.py: the tail of a cloud render on ONE Hugging Face CPU job (stage 4 of the cloud plan, 23 Dec 2026): join the hook and the body chunks, mux the master, encode the upload and phone
copies, final_check, the P27 number holds and the pace of the finished file.
FIRST LOOK: once the phone copy and the checks are on the hub (tail/<key>/first.json, the upload copy still to be made) they are fetched into WORK/first_look/, compared (sha256, frames) and named in one
line. It is a look only: no record is written for it, nothing in WORK changes, the final result and verdict do not depend on it, and a failure to make or fetch it is only said.

  render_video.py --path cloud calls it after the chunks are filmed (render_step).
  python3 pipeline/render/cloud_tail.py master WORK     fetch the master of WORK's last cloud render (it stays in the cloud otherwise)
  python3 pipeline/render/cloud_tail.py job DIR         INSIDE the job only (pipeline/cloudjobs/run_tail.py)

SAME CODE, SAME VERDICT: the job runs render_tail.finish (the function the local render runs) from the PUSHED commit, on the same chunk bytes (checked by sha256), the same hook film and the
same narration samples (FLAC, lossless). Its exit code and check lines come back unchanged.
WHAT MOVES: chunks are read where the film jobs left them in the dataset; only files the hub does not hold (by sha256) are uploaded, under cas/, and are listed. Each output is uploaded to
tail/<key>/ as it is made, so a timeout never loses a finished one and a second run does not make it again. The upload and phone copies and the reports come back with their sha256; the master
stays in tail/<key>/ (keep it until the video is published).
MONEY: one job through paidjob.start (ESTIMATE before the launch, one ACTUAL, $0 on a refusal, launched once per key, adopted after a crash) under cloud_render's money rules. <key> is made
from every input, so the same inputs never pay twice: a finished result on the hub is fetched again for $0. A failure STOPS with the cloud retry command; nothing runs on this machine instead."""
import concurrent.futures as cf, hashlib, json, os, pathlib, shutil, subprocess, sys, time
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _d in ('..', 'engine', '../qa', '../../scripts', '.'): sys.path.insert(0, str((HERE / _d).resolve()))
import paidjob, heavylock, media_safe, chunks
import cloud_render as C

FLAVOR = 'cpu-upgrade'
TAIL_VERSION = 'tail-1'      # part of the key: change it when what the job makes changes without a change under pipeline/
LOCAL = ('upload-1080p.mp4', 'phone-720p.mp4', 'final_check.json', 'final_check.md', 'chapters.json')      # what comes back; the master stays in the cloud
FILMS = ('master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4')
FIRST = ('phone-720p.mp4', 'final_check.json', 'final_check.md')      # the first look (WORK/first_look/)
DATA_FILES = ('visuals/hook_page.py', 'voice/sentences.json', 'voice/lines.json', 'voice/hook_sentences.json', 'legacy_exceptions.json')      # everything the checks read from the video folder
FLAC_OK = ('pcm_u8', 'pcm_s16le', 'pcm_s24le')      # FLAC holds these samples exactly; anything else is sent as it is
EST_SETUP_MIN, EST_PER_VIDEO_S = 3.0, 1.2      # minutes of job = setup + seconds of video x this / 60 (cpu-upgrade)
_sleep = lambda s: time.sleep(s)


class NotReady(RuntimeError): pass


class TailFailed(RuntimeError): pass


def _git(*a): return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)


def _clean_code(commit):
    """NotReady unless pipeline/ here is exactly pipeline/ of `commit` (no change, staged or not, and no untracked file)"""
    diff = _git('diff', '--name-only', commit, '--', 'pipeline'); new = _git('ls-files', '--others', '--exclude-standard', '--', 'pipeline')
    if diff.returncode or new.returncode: raise NotReady(f'git could not compare pipeline/ with {commit[:12]} ({(diff.stderr or new.stderr).strip()[:120]}).')
    changed = (diff.stdout + new.stdout).split()
    if changed: raise NotReady(f"uncommitted changes under pipeline/ ({', '.join(changed[:4])}{' ...' if len(changed) > 4 else ''}): the tail job runs the pushed commit, so its checks would not be these. Commit and push them first.")


def pushed_head():
    """-> the full sha of HEAD, only when origin has it and pipeline/ is unchanged from it (asked before any filming)"""
    import cloud_checks
    try: sha = cloud_checks.pushed_commit('HEAD')[0]
    except cloud_checks.NoVerdict as e: raise NotReady(str(e))
    _clean_code(sha); return sha


def origin_url():
    import re
    url = re.sub(r'^git@github\.com:', 'https://github.com/', _git('remote', 'get-url', 'origin').stdout.strip())
    return re.sub(r'^https://[^/@]*@', 'https://', url)      # never send a token that sits in the remote URL


def sha256(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def _pcm_md5(f):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(f), '-map', '0:a', '-f', 'md5', '-'], capture_output=True, text=True, check=True); return r.stdout.strip()


def pack_voice(wav, folder):
    """-> the file to send for one narration wav: a FLAC of the same samples (checked), or the wav itself"""
    wav = pathlib.Path(wav)
    codec = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=codec_name', '-of', 'csv=p=0', str(wav)], capture_output=True, text=True).stdout.strip()
    if codec not in FLAC_OK: return wav
    out = pathlib.Path(folder) / f'{sha256(wav)[:20]}.flac'
    if not out.exists():
        tmp = out.with_name(f'.{out.stem}.{os.getpid()}.flac')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(wav), '-c:a', 'flac', str(tmp)], check=True); os.replace(tmp, out)
    # ffmpeg's md5 of the decoded audio: the same samples, or the wav is sent as it is
    return out if _pcm_md5(out) == _pcm_md5(wav) else wav


def gather(video, work, hook_wav, body_wav, commit):
    """-> (spec, {sha256: local path} of the files the job reads, total seconds of film). Reads and hashes only, plus one FLAC of each narration (under the heavy lock the caller holds)."""
    video, work = pathlib.Path(video), pathlib.Path(work); (work / '_tail').mkdir(exist_ok=True)
    plan = chunks.chunk_plan(work / 'page.html'); files = {}

    def add(f, **kv):
        f = pathlib.Path(f); s = sha256(f); files[s] = f; return dict(kv, sha=s, ext=f.suffix)
    import pace_probe
    try: scene_files, built_files = pace_probe.scene_inputs(video, work)      # a scene video's limits are read from these: the job gets them or nothing is launched
    except pace_probe.NotJudged as e: raise NotReady(f'the job could not judge this scene video: {e}')
    rows = []
    for c in plan:
        f = work / 'chunks' / f"{c['key']}.mp4"
        if not f.exists(): raise NotReady(f"chunk {c['i']} ({f.name}) is not in {work / 'chunks'}: film it first (run the render again).")
        rows.append(add(f, **c, checked=bool(media_safe.stamped(f))))
    hook = add(work / 'hook_v.mp4')
    voice = [add(pack_voice(w, work / '_tail'), wav_sha=sha256(w)) for w in (hook_wav, body_wav)]
    text = {n: (video / n).read_text() for n in (*DATA_FILES, *scene_files) if (video / n).exists()}
    built = {n: (work / n).read_text() for n in built_files if n != 'page.html'}      # page.html travels as spec['page']
    limits = [built, _git('rev-parse', f'{commit}:channel/imagery_targets.json').stdout.strip()] if scene_files else []      # in the key: a new limit or page is a new job
    tree = _git('rev-parse', f'{commit}:pipeline').stdout.strip()
    if not tree: raise NotReady(f'commit {commit[:12]} has no pipeline/ here.')
    key = paidjob.key_of(TAIL_VERSION, tree, video.name, [(c['key'], c['n'], c['sha']) for c in rows], hook['sha'], [v['wav_sha'] for v in voice], (work / 'page.html').read_bytes(), text, *limits)
    spec = dict(key=key, video=video.name, commit=commit, chunks=rows, hook=hook, voice=voice, files=text, work=built, page=(work / 'page.html').read_text(), pins=C.job_pins(), apt_preferences=C.apt_preferences())
    frames = sum(c['n'] for c in plan)
    return spec, files, frames / chunks.FPS


def unpack(spec, video, work):
    """the text inputs of a spec into the job's video folder and WORK"""
    for name, text in spec['files'].items():
        (video / name).parent.mkdir(parents=True, exist_ok=True); (video / name).write_text(text)
    work.mkdir(parents=True, exist_ok=True)
    for name, text in spec.get('work', {}).items(): (work / name).write_text(text)
    (work / 'page.html').write_text(spec['page'])


# ---------- the hub ----------
def _tree(api, folder):
    try: return [f for f in api.list_repo_tree(C.REPO, path_in_repo=folder, repo_type='dataset', recursive=True)]
    except Exception as e:
        if 'EntryNotFound' in type(e).__name__ or 'RepositoryNotFound' in type(e).__name__: return []
        raise


def place(api, spec, files):
    """give every input of the spec its path on the hub: the file of the same sha256 that is there already (the film jobs' chunks), else upload it to cas/ (one commit) and list it"""
    have = {}
    for folder in ('cloud', 'cas'):
        for f in _tree(api, folder):
            s = getattr(getattr(f, 'lfs', None), 'sha256', None)
            if s: have.setdefault(s, f.path)
    items = [*spec['chunks'], spec['hook'], *spec['voice']]; missing = {}
    for it in items:
        it['path'] = have.get(it['sha']) or f"cas/{it['sha']}{it['ext']}"
        if it['sha'] not in have: missing[it['sha']] = (it['path'], files[it['sha']])
    if missing:
        from huggingface_hub import CommitOperationAdd
        from huggingface_hub.utils import disable_progress_bars; disable_progress_bars()      # 61 moving bars put 200 KB of noise into the render log (rehearsal, 23 Dec 2026)
        mb = sum(f.stat().st_size for _, f in missing.values()) / 1e6
        print(f"cloud tail: {len(items) - len(missing)} input(s) are on the hub already; uploading {len(missing)} that are not ({mb:.0f} MB): " + ', '.join(f.name for _, f in missing.values()), flush=True)
        api.create_repo(C.REPO, repo_type='dataset', private=True, exist_ok=True)
        api.create_commit(repo_id=C.REPO, repo_type='dataset', commit_message=f"tail inputs {spec['key']}", operations=[CommitOperationAdd(path_in_repo=p, path_or_fileobj=str(f)) for p, f in missing.values()])
    else: print(f'cloud tail: all {len(items)} inputs are on the hub already; nothing uploaded', flush=True)
    return sorted(f.name for _, f in missing.values())


def _get(api, path, folder):
    return pathlib.Path(api.hf_hub_download(C.REPO, path, repo_type='dataset', local_dir=str(folder)))


def complete(r):
    """may a stored result answer a later render? Only a verdict (0 or 1) with its reports: after a check that did not run (3), or one that crashed, the job runs again (finished films are kept)."""
    return r['rc'] in (0, 1) and all(n in r['outputs'] for n in ('final_check.json', 'final_check.md'))


def result_of(api, key, work):
    """the result of this key on the hub, or None"""
    if f'tail/{key}/result.json' not in {f.path for f in _tree(api, f'tail/{key}')}: return None
    return json.loads(_get(api, f'tail/{key}/result.json', pathlib.Path(work) / '_tail').read_text())


def log_tail(api, key, work, job_id=None, n=30):
    try: text = _get(api, f'tail/{key}/tail.log', pathlib.Path(work) / '_tail').read_text()
    except Exception:
        try: text = '\n'.join(str(x) for x in api.fetch_job_logs(job_id=job_id))
        except Exception as e: return f'(no log: {type(e).__name__})'
    return '\n'.join(text.rstrip().split('\n')[-n:])


# ---------- the run ----------
def money(video_dir, est):
    def check(worst):
        ok, lines = C.guard(est, worst, 1, video=video_dir)
        if not ok: raise paidjob.Stop('\n'.join(lines) + '\nNothing was launched.')
        return '; '.join(lines)
    return check


def first_look(api, work, key, tag, frames):
    """-> (folder, checks word) when the first look of run `tag` of `key` is in WORK/first_look/, whole and compared with the job's sums; None when that job has not made one yet. Raises when it cannot be fetched or is not what the job made."""
    if f'tail/{key}/first.json' not in {f.path for f in _tree(api, f'tail/{key}')}: return None
    look = pathlib.Path(work) / 'first_look'; dl = look / '.dl'; shutil.rmtree(dl, ignore_errors=True)      # a fresh folder each time: the hub library hands back an old local copy when it cannot ask
    try:
        doc = json.loads(_get(api, f'tail/{key}/first.json', dl).read_text())
        if doc.get('key') != key or doc.get('run') != tag: return None      # left by an earlier job of the same inputs
        outputs = doc['outputs']; got = []
        for name in FIRST:
            if name != 'phone-720p.mp4' and name not in outputs: continue      # a check that did not run made no report
            f = _get(api, f'tail/{key}/{name}', dl)
            if sha256(f) != outputs[name]['sha256']: raise TailFailed(f'{name} has other bytes than the job made')
            if name == 'phone-720p.mp4' and media_safe.nframes(f) != frames: raise TailFailed(f'{name} has {media_safe.nframes(f)} frames, not {frames}')
            got.append((f, name))
        for f, name in got: os.replace(f, look / name)      # only when every file is right
    finally: shutil.rmtree(dl, ignore_errors=True)      # a half-fetched file is not left to fill the disk
    reports = all(n in outputs for n in ('final_check.json', 'final_check.md'))
    return look, {0: 'PASS', 1: 'FAIL'}.get(doc['rc'], 'NOT RUN') if reports else 'NOT RUN'


def watcher(api, work, key, frames):
    """-> watch(rec, seconds waited, ended) for wait(): the first look as soon as it is there (said once), and a status line a minute. It never raises: nothing here may change the render's result."""
    state = dict(shown=False, failed=False, minute=0)

    def watch(rec, waited, ended=False):
        try:
            got = None if state['shown'] else first_look(api, work, key, rec['tag'], frames)
            if got:
                state['shown'] = True
                print(f"FIRST LOOK ready: {got[0] / 'phone-720p.mp4'}, checks {got[1]}; " + ('the job has ended without the upload copy' if ended else 'the upload copy is still being made'), flush=True)
        except Exception as e:
            if not state['failed']: print(f"cloud tail: the first look could not be fetched ({type(e).__name__}: {str(e)[:120]}){'' if ended else '; trying again'}. The render goes on.", flush=True)
            state['failed'] = True
        if not ended and waited // 60 > state['minute']:
            state['minute'] = waited // 60
            try: last = str(list(api.fetch_job_logs(job_id=rec['job_id'], tail=1))[-1]).strip()[:160]
            except Exception: last = '(no job log)'
            print(f"cloud tail: {waited // 60} min, job {rec.get('stage')}: {last}", flush=True)
    return watch


def wait(api, rec, limit, watch=None):
    """until the job has ended (paidjob.resolve writes its one ACTUAL row then). Never launches. watch(rec, seconds waited) is called while it runs. -> the record"""
    gap, waited, fails = 10, 0, 0
    while True:
        try: rec = paidjob.resolve(api, rec); fails = 0
        except Exception as e:
            if not C._hub_error(e) or fails >= 5: raise
            fails += 1; print(f'a call to the hub failed ({type(e).__name__}); trying again', flush=True)
        if rec['state'] != 'open' or rec.get('stage') in paidjob.TERMINAL: return rec
        if watch: watch(rec, waited)
        if waited > limit: raise TailFailed(f"job {rec['job_id']} of run {rec['tag']} is still {rec.get('stage')} after {waited // 60} min. It stays open; run the same command again to go on waiting, or: python3 pipeline/paidjob.py abandon {rec['tag']}")
        if watch and fails: gap = 60      # a failing hub is asked at the old pace: five tries last five minutes, not two and a half
        _sleep(gap); waited += gap; gap = min(30 if watch else 60, gap * 2)


def run(video, work, hook_wav, body_wav, commit, api=None, prog=lambda note, n: None):
    """-> the job's result (dict: rc, outputs {name: sha256, size, frames}, key). Raises when there is none."""
    video, work = pathlib.Path(video).resolve(), pathlib.Path(work).resolve()
    if api is None:
        from huggingface_hub import HfApi
        api = HfApi()
    api = C.throttled(api)
    with C.locked(work) as got:
        if not got: raise TailFailed(f'another cloud call is using {work}: wait for it')
        shutil.rmtree(work / 'first_look', ignore_errors=True)      # an earlier render's first look never lies beside this one's
        _clean_code(commit)      # filming can take an hour: still the code of the pushed commit?
        mine = C.acquire_waiting('cloud tail: read the inputs', C.REGAIN_WAIT, release_at_exit=False)
        try: spec, files, total = gather(video, work, hook_wav, body_wav, commit)
        finally: heavylock.release(mine)
        key = spec['key']; res = result_of(api, key, work)
        if res and not complete(res): res = None
        records = lambda: [r for r in paidjob.records('tail', video.name) if r['key'] == key and r['state'] == 'open']
        price_h = C.price_of(FLAVOR, api) * 60; timeout = max(2400, int(total * 4) + 900); est = round((EST_SETUP_MIN + total * EST_PER_VIDEO_S / 60) / 60 * price_h, 4)
        if res is None:
            if not records():
                paidjob.require_on()      # before any upload
                prog('tail: sending the inputs the hub does not hold', 1); place(api, spec, files)
            else: place(api, spec, files)
            from huggingface_hub import get_token
            source = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); url = origin_url()

            def prepare(tag): api.upload_file(path_or_fileobj=json.dumps(spec).encode(), path_in_repo=f'tail/{key}/spec.json', repo_id=C.REPO, repo_type='dataset')

            def create(tag, labels):
                return api.run_job(image=C.IMAGE, command=['python', '-c', source], flavor=FLAVOR, env={'REPO': C.REPO, 'KEY': key, 'COMMIT': commit, 'URL': url, 'RUN': tag}, secrets={'HF_TOKEN': get_token()},
                                   timeout=timeout, scheduling_timeout=C.SCHED_TIMEOUT, labels=labels)
            mine = C.acquire_waiting('cloud tail launch', C.REGAIN_WAIT, release_at_exit=False)
            try: rec = paidjob.start(api, kind='tail', video=video.name, key=key, items=[key], flavor=FLAVOR, price_h=price_h, timeout=timeout, est=est, what=f"cloud render tail, {total:.0f} s of film, commit {commit[:12]}",
                                     create=create, prepare=prepare, again=os.environ.get('YS_TAIL_AGAIN') == '1', branch=paidjob.branch_of(video), money=money(video, est))
            except paidjob.Stop as e:      # paidjob speaks of its --again flag; a render is retried with YS_TAIL_AGAIN=1 (render_video.py has no --again) (cloudtail_review1 T1)
                msg = str(e.code if isinstance(e.code, str) else e)
                raise paidjob.Stop(msg.replace('add --again', 'run the same cloud render command again with YS_TAIL_AGAIN=1 in front (render_video.py has no --again flag)')) from None
            finally: heavylock.release(mine)
            print(f"cloud tail: job {rec['job_id']} (run {rec['tag']}), estimate ${rec['est']:.4f}, worst ${rec['worst']:.4f}", flush=True)
            prog('tail: the cloud job is joining, encoding and checking', 2)
            watch = watcher(api, work, key, sum(c['n'] for c in spec['chunks']) + media_safe.nframes(work / 'hook_v.mp4'))
            rec = wait(api, rec, timeout + C.SCHED_TIMEOUT + 600, watch)
            res = result_of(api, key, work)
            if res is None or (rec.get('stage') != 'COMPLETED' and not complete(res)):      # the last: an older run's half answer is not this failed job's
                if rec['state'] == 'open': paidjob.done(rec, ok=False, why='the job ended without a result')
                watch(rec, 0, ended=True)      # it may have died between two polls, after its first look was stored
                raise TailFailed(f"job {rec['job_id']} ended {rec.get('stage')} without a result. Its last lines:\n{log_tail(api, key, work, rec['job_id'])}\n"
                                 "Fix the cause, commit and push, and run the render again (after two failed jobs of the same inputs add YS_TAIL_AGAIN=1). Finished outputs are kept on the hub and not made again.")
        for r in records():      # a result is there: close what is still open (a run killed between the job's end and the download)
            r = wait(api, r, timeout)
            if r['state'] == 'open': paidjob.done(r)
        for r in paidjob.records('tail', video.name):
            if r['key'] == key and r.get('actual_written'): print(f"cloud tail: run {r['tag']} cost ${r['actual_usd']:.4f} ({r.get('minutes')} min)", flush=True)
        try: print(_get(api, f'tail/{key}/tail.log', work / '_tail').read_text().rstrip(), flush=True)
        except Exception as e: print(f'(the job log could not be fetched: {type(e).__name__})')
        fetch(api, work, res)
        C.path_log(work, path='cloud', result='tail', key=key, rc=res['rc'])
        return res


def fetch(api, work, res):
    """the copies and reports of a finished tail, each checked against the sha256 the job gave, into WORK; a master of an earlier render that is not this one is removed"""
    work = pathlib.Path(work); key = res['key']
    for name in LOCAL:
        want = (res['outputs'].get(name) or {}).get('sha256')
        final = work / name
        if not want:
            if name.startswith('final_check'): final.unlink(missing_ok=True); continue      # the check crashed or did not run (its exit code says so): no older report stays beside this film
            raise TailFailed(f'the job made no {name} (see the lines above)')
        if not (final.exists() and sha256(final) == want):
            f = _get(api, f'tail/{key}/{name}', work / '_tail/dl')
            if sha256(f) != want: f.unlink(); raise TailFailed(f'{name} came back with other bytes than the job made: run the same command again')
            os.replace(f, final)
        if name.endswith('.mp4'): media_safe.stamp(final)
    master = work / 'master-1080p.mp4'
    if master.exists() and sha256(master) != res['outputs']['master-1080p.mp4']['sha256']:
        for f in (master, media_safe.stamp_path(master), pathlib.Path(f'{master}.inputs.json')): f.unlink(missing_ok=True)
        print('removed the master of an earlier render from the work folder (this render\'s master is in the cloud)')
    paidjob.atomic(work / 'cloud_tail.json', json.dumps(res, indent=1))
    shutil.rmtree(work / '_tail/dl', ignore_errors=True)


def master_path(key): return f'hf://datasets/{C.REPO}/tail/{key}/master-1080p.mp4'


def render_step(video, work, hook_wav, body_wav, commit, retry_cmd, prog=lambda note, n: None):
    """render_video.py --path cloud, after the chunks: -> {rc, master, records}. Anything else STOPS the render with the command that retries IN THE CLOUD; nothing is encoded or checked here."""
    try:
        res = run(video, work, hook_wav, body_wav, commit, prog=prog)
        return dict(rc=res['rc'], master=master_path(res['key']), records={'master-1080p.mp4': res['outputs']['master-1080p.mp4']['sha256'], 'upload-1080p.mp4': None, 'phone-720p.mp4': None})
    except (Exception, SystemExit) as e:
        sys.exit(f'RENDER: the cloud tail stopped ({type(e).__name__}: {e}). The filmed chunks are kept. Fix the cause, then retry in the cloud: {retry_cmd}')


# ---------- inside the job ----------
def job(folder):
    """spec.json -> the inputs, checked by sha256 -> join -> render_tail.finish -> result.json. Every output is uploaded as soon as it is finished."""
    from huggingface_hub import HfApi
    import render_tail
    W = pathlib.Path(folder); spec = json.load(open(W / 'spec.json')); key = spec['key']; repo = os.environ['REPO']; api = HfApi(); t0 = time.time(); steps = []

    def retry(what, fn, tries=6):
        for a in range(tries):
            try: return fn()
            except Exception as e:
                if a == tries - 1: raise
                print('retry', what, a + 1, type(e).__name__, str(e)[:160]); time.sleep(5 * 2 ** a)

    def get(path): return pathlib.Path(retry(path, lambda: api.hf_hub_download(repo, path, repo_type='dataset', local_dir=str(W / 'dl'))))
    video = W / 'video' / spec['video']; work = W / 'work'; (work / 'chunks').mkdir(parents=True, exist_ok=True)
    unpack(spec, video, work)

    def place_file(item, dst):
        f = get(item['path'])
        if sha256(f) != item['sha']: sys.exit(f"TAIL: {item['path']} on the hub has other bytes than the launcher sent (sha256): nothing is made from it")
        shutil.copy(f, dst); return dst
    with cf.ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda c: place_file(c, work / 'chunks' / f"{c['key']}.mp4"), spec['chunks']))
    for c in spec['chunks']:      # the launcher decoded these from end to end (its stamp): the same bytes are not decoded again
        if c['checked']: media_safe.stamp(work / 'chunks' / f"{c['key']}.mp4")
    place_file(spec['hook'], work / 'hook_v.mp4')
    hook_a, body_a = (place_file(v, work / f"{n}_voice{v['ext']}") for n, v in zip(('hook', 'body'), spec['voice']))
    print(f"TAIL: {len(spec['chunks'])} chunks, the hook film and the narration are here ({time.time() - t0:.0f} s); commit {spec['commit'][:12]}")
    heavylock.acquire('cloud tail job', min_gb=4)
    for c in spec['chunks']:
        if not chunks.usable(work / 'chunks' / f"{c['key']}.mp4", c['n']): sys.exit(f"TAIL: chunk {c['i']} is damaged or has the wrong length: film it again")
    chunks.join(work, spec['chunks'])
    (work / 'parts.txt').write_text(f"file '{work}/hook_v.mp4'\nfile '{work}/body_v.mp4'\n")
    steps.append(('inputs and join', round(time.time() - t0, 1)))
    on_hub = {f.path for f in _tree(api, f'tail/{key}')}; outputs = {}

    def note(name, path):
        outputs[name] = dict(sha256=sha256(path), size=pathlib.Path(path).stat().st_size, **({'frames': media_safe.nframes(path)} if name.endswith('.mp4') else {}))
        steps.append((name, round(time.time() - t0, 1)))

    def have(name):
        if f'tail/{key}/{name}' not in on_hub: return None
        dst = work / name; shutil.copy(get(f'tail/{key}/{name}'), dst); media_safe.stamp(dst); note(name, dst); return dst

    def made(name, path):
        retry(name, lambda: api.upload_file(path_or_fileobj=str(path), path_in_repo=f'tail/{key}/{name}', repo_id=repo, repo_type='dataset'))
        note(name, path); print(f'TAIL: uploaded {name} ({pathlib.Path(path).stat().st_size / 1e6:.0f} MB) at {time.time() - t0:.0f} s')
    def first(rc):
        """the phone copy and the reports are stored: say so on the hub (first.json), before the long upload encode. A failure here changes nothing."""
        doc = dict(key=key, run=os.environ.get('RUN'), rc=rc, outputs={n: outputs[n] for n in FIRST if n in outputs})
        try: retry('first.json', lambda: api.upload_file(path_or_fileobj=json.dumps(doc).encode(), path_in_repo=f'tail/{key}/first.json', repo_id=repo, repo_type='dataset'), tries=2)
        except Exception as e: print(f'TAIL: the first look could not be stored ({type(e).__name__}); the job goes on')
        else: print(f'TAIL: the first look is on the hub at {time.time() - t0:.0f} s (verdict exit {rc}); now the upload copy', flush=True)
    rc = render_tail.finish(video, work, hook_a, body_a, have=have, made=made, first=first)
    made('chapters.json', work / 'chapters.json')
    ffmpeg = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout.split('\n')[0]
    print('TAIL frames: ' + ', '.join(f"{n} {outputs[n]['frames']}" for n in FILMS) + f' | verdict exit {rc} | {time.time() - t0:.0f} s')
    (W / 'result.json').write_text(json.dumps(dict(key=key, video=spec['video'], commit=spec['commit'], rc=rc, outputs=outputs, ffmpeg=ffmpeg, steps=steps, seconds=round(time.time() - t0, 1)), indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'job': job(a[1])
    elif len(a) == 2 and a[0] == 'master':
        from huggingface_hub import HfApi
        work = pathlib.Path(a[1]); res = json.loads((work / 'cloud_tail.json').read_text()); want = res['outputs']['master-1080p.mp4']['sha256']
        f = _get(HfApi(), f"tail/{res['key']}/master-1080p.mp4", work / '_tail/dl')
        if sha256(f) != want: sys.exit('the master on the hub has other bytes than the render recorded')
        os.replace(f, work / 'master-1080p.mp4'); media_safe.stamp(work / 'master-1080p.mp4'); shutil.rmtree(work / '_tail/dl', ignore_errors=True); print(work / 'master-1080p.mp4')
    else: sys.exit(__doc__)
