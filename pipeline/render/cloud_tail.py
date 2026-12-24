#!/usr/bin/env python3
"""cloud_tail.py: the tail of a cloud render on THREE Hugging Face CPU jobs at once (stage 4 of the cloud plan, 23 Dec 2026): join the hook and the body chunks, mux the master, encode the phone copy,
final_check, the P27 number holds and the pace of the finished file, then the upload copy.
THREE PARTS: a = master + final_check + number holds; b = the upload copy; c = the phone copy + pace. Each is its own paid job with its own record and log under tail/<key>/<part>/, so a part that fails
or is slow takes nothing from the others: their results stay, and the next run launches only what is missing. The three masters must be the same bytes, or nothing is taken.
FIRST VERSION: as soon as parts a and c are in the dataset they are fetched and "FIRST VERSION READY" is printed; the client then waits for the upload copy.
While it waits it prints one status line a minute; the job prints a line at least every 30 s.

  render_video.py --path cloud calls it after the chunks are filmed (render_step).
  python3 pipeline/render/cloud_tail.py master WORK     fetch the master of WORK's last cloud render (it stays in the cloud otherwise)
  python3 pipeline/render/cloud_tail.py narration content/<folder> [WORK]     put the narration wavs on the dataset and list them in media.json (run after voice assembly; a render does it too)
  python3 pipeline/render/cloud_tail.py job DIR         INSIDE the job only (pipeline/cloudjobs/run_tail.py)

SAME CODE, SAME VERDICT: the job runs render_tail.finish (the function the local render runs) from the PUSHED commit, on the same chunk bytes (checked by sha256), the same hook film and the
same narration samples (FLAC, lossless). Its exit code and check lines come back unchanged.
WHAT MOVES: chunks are read where the film jobs left them in the dataset (only this work folder's film runs and the inputs' own cas/ names are looked up); only files the hub does not hold (by sha256) are uploaded, under cas/, and are listed. Each output is uploaded to
tail/<key>/ as it is made, so a timeout never loses a finished one and a second run does not make it again. The upload and phone copies and the reports come back with their sha256; the master
stays in tail/<key>/ (keep it until the video is published).
MONEY: the worst case of all missing parts is checked before the first launch; each job goes through paidjob.start (ESTIMATE before the launch, one ACTUAL, $0 on a refusal, launched once per key, adopted after a crash) under cloud_render's money rules. <key> is made
from every input, so the same inputs never pay twice: a finished result on the hub is fetched again for $0. A failure STOPS with the cloud retry command; nothing runs on this machine instead."""
import concurrent.futures as cf, datetime, hashlib, json, os, pathlib, re, shutil, subprocess, sys, threading, time, zoneinfo
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _d in ('..', 'engine', '../qa', '../../scripts', '.'): sys.path.insert(0, str((HERE / _d).resolve()))
import paidjob, heavylock, media_safe, chunks, voice_check
import cloud_render as C

FLAVOR = 'cpu-upgrade'
TAIL_VERSION = 'tail-2'      # part of the key: change it when what the job makes changes without a change under pipeline/
LOCAL = ('upload-1080p.mp4', 'phone-720p.mp4', 'final_check.json', 'final_check.md', 'chapters.json')      # what comes back; the master stays in the cloud
FILMS = ('master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4')
FIRST = ('phone-720p.mp4', 'final_check.json', 'final_check.md', 'chapters.json')      # the first version: fetched before the upload copy exists
BEAT_S = 25      # the job prints at least this often
DATA_FILES = ('visuals/hook_page.py', 'voice/sentences.json', 'voice/lines.json', 'voice/hook_sentences.json', 'legacy_exceptions.json')      # everything the checks read from the video folder
FLAC_OK = ('pcm_u8', 'pcm_s16le', 'pcm_s24le')      # FLAC holds these samples exactly; anything else is sent as it is
PARTS = ('a', 'c', 'b')      # the order of the verdict and the logs (final_check or the holds first, then the pace)
LAUNCH = ('c', 'a', 'b')      # a launch takes about 30 s: the longest job the first version needs (phone copy and pace) goes first
PART_NAMES = dict(a='master and checks', c='phone copy and pace', b='upload copy')
# minutes of a job = setup + seconds of video x this / 60 (cpu-upgrade; from the measured steps of job d1ecda71, 1009 s of video: join 39 s, master 200 s, upload copy 851 s, phone copy 366 s, final_check 137 s, holds and pace 141 s)
EST_SETUP_MIN, EST_PER_VIDEO_S = 3.0, dict(a=0.45, b=0.95, c=0.6)


def part_timeout(part, total): return max(1800, int(total * EST_PER_VIDEO_S[part] * 3) + 900)      # three times the measured step times and a setup margin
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
    rows = []
    for c in plan:
        f = work / 'chunks' / f"{c['key']}.mp4"
        if not f.exists(): raise NotReady(f"chunk {c['i']} ({f.name}) is not in {work / 'chunks'}: film it first (run the render again).")
        rows.append(add(f, **c, checked=bool(media_safe.stamped(f))))
    hook = add(work / 'hook_v.mp4')
    voice = [add(pack_voice(w, work / '_tail'), wav_sha=sha256(w)) for w in (hook_wav, body_wav)]
    text = {n: (video / n).read_text() for n in DATA_FILES if (video / n).exists()}
    tree = _git('rev-parse', f'{commit}:pipeline').stdout.strip()
    if not tree: raise NotReady(f'commit {commit[:12]} has no pipeline/ here.')
    key = paidjob.key_of(TAIL_VERSION, tree, video.name, [(c['key'], c['n'], c['sha']) for c in rows], hook['sha'], [v['wav_sha'] for v in voice], (work / 'page.html').read_bytes(), text)
    spec = dict(key=key, video=video.name, commit=commit, chunks=rows, hook=hook, voice=voice, files=text, page=(work / 'page.html').read_text(), pins=C.job_pins(), apt_preferences=C.apt_preferences())
    frames = sum(c['n'] for c in plan)
    return spec, files, frames / chunks.FPS


# ---------- the hub ----------
def _tree(api, folder):
    try: return [f for f in api.list_repo_tree(C.REPO, path_in_repo=folder, repo_type='dataset', recursive=True)]
    except Exception as e:
        if 'EntryNotFound' in type(e).__name__ or 'RepositoryNotFound' in type(e).__name__: return []
        raise


def work_tags(work):
    """the film runs of this work folder (where its chunks can be in the dataset)"""
    work = pathlib.Path(work); tags = {p.name for p in (work / '_cloud/cloud').glob('*') if p.is_dir()}
    for name in (C.STATE, C.HISTORY):
        try: d = json.loads((work / name).read_text())
        except (OSError, ValueError): continue
        tags |= {r['tag'] for r in (d if isinstance(d, list) else [d]) if r.get('tag')}
    return sorted(tags, reverse=True)


def _paths(api, paths):
    """the files of these paths that are on the dataset"""
    try: return list(api.get_paths_info(C.REPO, paths, repo_type='dataset'))
    except Exception as e:
        if 'RepositoryNotFound' in type(e).__name__: return []
        raise


def place(api, spec, files, work):
    """give every input of the spec its path on the hub: the file of the same sha256 that is there already (the film jobs' chunks), else upload it to cas/ (one commit) and list it.
    Only what this run needs is looked up: the inputs' own cas/ names, and the folders of this work folder's film runs while a chunk is still not found."""
    have = {}

    def seen(fs):
        for f in fs:
            s = getattr(getattr(f, 'lfs', None), 'sha256', None)
            if s: have.setdefault(s, f.path)
    seen(_paths(api, sorted({f"cas/{it['sha']}{it['ext']}" for it in [*spec['chunks'], spec['hook'], *spec['voice']]})))
    for tag in work_tags(work):
        if all(c['sha'] in have for c in spec['chunks']): break
        seen(_tree(api, f'cloud/{tag}'))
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


def part_of(api, key, part, work):
    """the result of one part on the hub, or None (key/part is the part's folder)"""
    return result_of(api, f'{key}/{part}', work)


def part_complete(part, r):
    """may this stored part answer a later render? a: a verdict with its reports. c: the phone copy and a pace verdict. b: the upload copy."""
    if not r: return False
    if part == 'a': return complete(r)
    if part == 'c': return r['rc'] in (0, 1) and 'phone-720p.mp4' in r['outputs']
    return 'upload-1080p.mp4' in r['outputs']


def merge(key, got):
    """the parts' results -> one result like a single job's. The exit code is the one the single run would give: final_check or the holds first, then the pace. -> the dict"""
    masters = {p: r['outputs']['master-1080p.mp4']['sha256'] for p, r in got.items()}
    if len(set(masters.values())) > 1: raise TailFailed('the parts did not make the same master (' + ', '.join(f'{p} {s[:12]}' for p, s in sorted(masters.items())) + '): nothing is taken from them')
    base = got.get('a') or next(iter(got.values()))
    outputs = {}
    for p in ('b', 'c', 'a'):
        if p in got: outputs.update(got[p]['outputs'])
    rc = next((got[p]['rc'] for p in PARTS if p in got and got[p]['rc']), 0)
    return dict(key=key, video=base['video'], commit=base['commit'], rc=rc, outputs=outputs, ffmpeg=base.get('ffmpeg'),
                steps={p: r.get('steps') for p, r in got.items()}, seconds=max(r.get('seconds', 0) for r in got.values()))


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


def now_et():
    return datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).strftime('%H:%M:%S ET')


def wait(api, recs, limit, watch=None):
    """until every one of these jobs has ended (paidjob.resolve writes each one ACTUAL row then). A job that failed does not stop the wait for the others. Never launches.
    watch(records, seconds waited) is called while it runs. -> the records"""
    gap, waited, fails = 10, 0, 0
    ended = lambda r: r['state'] != 'open' or r.get('stage') in paidjob.TERMINAL
    while True:
        for i, r in enumerate(recs):
            if ended(r): continue
            try: recs[i] = paidjob.resolve(api, r); fails = 0
            except Exception as e:
                if not C._hub_error(e) or fails >= 5: raise
                fails += 1; print(f'a call to the hub failed ({type(e).__name__}); trying again', flush=True)
        if watch: watch(recs, waited)
        if all(ended(r) for r in recs): return recs
        if waited > limit:
            r = next(r for r in recs if not ended(r))
            raise TailFailed(f"job {r['job_id']} of run {r['tag']} is still {r.get('stage')} after {waited // 60} min. It stays open; run the same command again to go on waiting, or: python3 pipeline/paidjob.py abandon {r['tag']}")
        _sleep(gap); waited += gap; gap = min(30 if watch else 60, gap * 2)


def watcher(api, video, work, key, narration, have, mine):
    """-> (watch, state) for wait(): fetches the first version as soon as parts a and c are on the dataset, and prints one status line a minute. have = parts finished by earlier runs, mine = {part: the tag of its job}"""
    state = dict(first=False, minute=0, got=dict(have))

    def watch(recs, waited):
        try:
            if not state['first']:
                there = {f.path for f in _tree(api, f'tail/{key}')}
                for p in ('a', 'c'):
                    if p in state['got'] or f'tail/{key}/{p}/result.json' not in there: continue
                    r = part_of(api, key, p, work)
                    if part_complete(p, r) or r.get('run') == mine.get(p): state['got'][p] = r      # not a half answer an earlier, failed job left
                if 'a' in state['got'] and 'c' in state['got']:
                    first = merge(key, {p: state['got'][p] for p in ('a', 'c')})
                    fetch(api, work, first, FIRST)
                    voice_check.write_record(work / 'phone-720p.mp4', video, 'render', narration, work)
                    state['first'] = True
                    for p in ('a', 'c'): show_log(api, key, p, work)
                    checks = {0: 'every check passed', 1: 'a check FAILED (above): do not send'}.get(first['rc'], 'a check DID NOT RUN (above): do not send')
                    print(f"FIRST VERSION READY at {now_et()} (job second {first['seconds']:.0f}): {work / 'phone-720p.mp4'} | {checks} | {work / 'final_check.md'}. Still waiting for the upload copy.", flush=True)
        except TailFailed: raise
        except Exception as e: print(f'cloud tail: the first version could not be fetched yet ({type(e).__name__}: {str(e)[:120]}); trying again', flush=True)
        if waited // 60 > state['minute']:
            state['minute'] = waited // 60; bits = []
            for r in recs:
                part = r['items'][0][-1]
                try: last = str(list(api.fetch_job_logs(job_id=r['job_id'], tail=1))[-1]).strip()[:110]
                except Exception: last = '(no job log yet)'
                bits.append(f"{PART_NAMES[part]}: {r.get('stage')}" + ('' if r.get('stage') in paidjob.TERMINAL else f' [{last}]'))
            what = 'the first version is in the work folder' if state['first'] else 'waiting for the first version'
            print(f"cloud tail: {now_et()}, {waited // 60} min, {what} | " + ' | '.join(bits), flush=True)
    return watch, state


def show_log(api, key, part, work):
    try: text = _get(api, f'tail/{key}/{part}/tail.log', pathlib.Path(work) / '_tail').read_text()
    except Exception as e: print(f'(the log of the {PART_NAMES[part]} job could not be fetched: {type(e).__name__})'); return
    print(f'--- {PART_NAMES[part]} job ---\n' + '\n'.join(l for l in text.splitlines() if not l.startswith('TAIL: still')), flush=True)


def run(video, work, hook_wav, body_wav, commit, api=None, prog=lambda note, n: None):
    """-> the job's result (dict: rc, outputs {name: sha256, size, frames}, key). Raises when there is none."""
    video, work = pathlib.Path(video).resolve(), pathlib.Path(work).resolve()
    if api is None:
        from huggingface_hub import HfApi
        api = HfApi()
    api = C.throttled(api)
    with C.locked(work) as got:
        if not got: raise TailFailed(f'another cloud call is using {work}: wait for it')
        _clean_code(commit)      # filming can take an hour: still the code of the pushed commit?
        mine = C.acquire_waiting('cloud tail: read the inputs', C.REGAIN_WAIT, release_at_exit=False)
        try: spec, files, total = gather(video, work, hook_wav, body_wav, commit)
        finally: heavylock.release(mine)
        key = spec['key']; res = result_of(api, key, work)
        if res and not complete(res): res = None
        pkey = {p: paidjob.key_of(key, p) for p in PARTS}
        records = lambda: [r for r in paidjob.records('tail', video.name) if r['key'] in pkey.values() and r['state'] == 'open']
        state = dict(first=False)
        if res is None:
            have = {p: r for p, r in ((p, part_of(api, key, p, work)) for p in PARTS) if part_complete(p, r)}
            if len({r['outputs']['master-1080p.mp4']['sha256'] for r in have.values()}) > 1:
                print('cloud tail: the stored parts did not make the same master: none of them is kept, all are made again'); have = {}
            need = [p for p in LAUNCH if p not in have]
            price_h = C.price_of(FLAVOR, api) * 60
            timeouts = {p: part_timeout(p, total) for p in need}
            ests = {p: round((EST_SETUP_MIN + total * EST_PER_VIDEO_S[p] / 60) / 60 * price_h, 4) for p in need}
            got = {}
            if need:
                if not records():
                    paidjob.require_on()      # before any upload
                    ok, lines = C.guard(sum(ests.values()), sum(t_ / 3600 * price_h for t_ in timeouts.values()), len(need), video=video)      # all parts together, before the first one starts
                    if not ok: raise paidjob.Stop('\n'.join(lines) + '\nNothing was launched.')
                    prog('tail: sending the inputs the hub does not hold', 1)
                place(api, spec, files, work)
                from huggingface_hub import get_token
                source = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); url = origin_url(); recs = []
                mine = C.acquire_waiting('cloud tail launch', C.REGAIN_WAIT, release_at_exit=False)
                try:
                    for p in need:
                        def prepare(tag, p=p): api.upload_file(path_or_fileobj=json.dumps(dict(spec, part=p)).encode(), path_in_repo=f'tail/{key}/{p}/spec.json', repo_id=C.REPO, repo_type='dataset')

                        def create(tag, labels, p=p):
                            return api.run_job(image=C.IMAGE, command=['python', '-c', source], flavor=FLAVOR, env={'REPO': C.REPO, 'KEY': f'{key}/{p}', 'COMMIT': commit, 'URL': url, 'RUN': tag},
                                               secrets={'HF_TOKEN': get_token()}, timeout=timeouts[p], scheduling_timeout=C.SCHED_TIMEOUT, labels=labels)
                        try: recs.append(paidjob.start(api, kind='tail', video=video.name, key=pkey[p], items=[f'{key}-{p}'], flavor=FLAVOR, price_h=price_h, timeout=timeouts[p], est=ests[p],
                                                       what=f"cloud render tail, {PART_NAMES[p]}, {total:.0f} s of film, commit {commit[:12]}",
                                                       create=create, prepare=prepare, again=os.environ.get('YS_TAIL_AGAIN') == '1', branch=paidjob.branch_of(video), money=money(video, ests[p])))
                        except paidjob.Stop as e:      # paidjob speaks of its --again flag; a render is retried with YS_TAIL_AGAIN=1 (render_video.py has no --again) (cloudtail_review1 T1)
                            msg = str(e.code if isinstance(e.code, str) else e)
                            if recs: msg += f' ({len(recs)} other part(s) are running and are adopted by the next run.)'
                            raise paidjob.Stop(msg.replace('add --again', 'run the same cloud render command again with YS_TAIL_AGAIN=1 in front (render_video.py has no --again flag)')) from None
                        print(f"cloud tail: {PART_NAMES[p]}: job {recs[-1]['job_id']} (run {recs[-1]['tag']}), estimate ${recs[-1]['est']:.4f}, worst ${recs[-1]['worst']:.4f}", flush=True)
                finally: heavylock.release(mine)
                prog('tail: the cloud jobs are joining, encoding and checking', 2)
                narration = {'hook': pathlib.Path(hook_wav), 'body': pathlib.Path(body_wav)}
                try_publish(api, video, [hook_wav, body_wav])
                tags = {p: r['tag'] for p, r in zip(need, recs)}
                watch, state = watcher(api, video, work, key, narration, have, tags)
                recs = wait(api, recs, max(timeouts.values()) + C.SCHED_TIMEOUT + 600, watch)
                failed = []
                for p, rec in zip(need, recs):
                    r = part_of(api, key, p, work)
                    if r is None or (rec.get('stage') != 'COMPLETED' and not part_complete(p, r)):      # an older run's half answer is not this failed job's
                        if rec['state'] == 'open': paidjob.done(rec, ok=False, why='the job ended without a result')
                        failed.append(f"the {PART_NAMES[p]} job {rec['job_id']} ended {rec.get('stage')} without a result. Its last lines:\n{log_tail(api, f'{key}/{p}', work, rec['job_id'])}")
                    else: got[p] = r
                if failed:
                    raise TailFailed('\n'.join(failed) + '\n' + (("The first version (phone copy and checks) is in the work folder. " if state['first'] else '')) +
                                     "The other parts' results are kept: the next run launches only what is missing. Fix the cause, commit and push, and run the render again (after two failed jobs of the same inputs add YS_TAIL_AGAIN=1).")
            else: try_publish(api, video, [hook_wav, body_wav])
            res = merge(key, dict(have, **got))
            if all(part_complete(p, r) for p, r in dict(have, **got).items()):      # so a later run fetches it for $0
                api.upload_file(path_or_fileobj=json.dumps(res, indent=1).encode(), path_in_repo=f'tail/{key}/result.json', repo_id=C.REPO, repo_type='dataset')
        else: try_publish(api, video, [hook_wav, body_wav])
        for r in records():      # a result is there: close what is still open (a run killed between the job's end and the download)
            for r in wait(api, [r], 3600):
                if r['state'] == 'open': paidjob.done(r)
        for r in paidjob.records('tail', video.name):
            if r['key'] in pkey.values() and r.get('actual_written'): print(f"cloud tail: run {r['tag']} cost ${r['actual_usd']:.4f} ({r.get('minutes')} min)", flush=True)
        for p in PARTS: show_log(api, key, p, work)
        fetch(api, work, res)
        C.path_log(work, path='cloud', result='tail', key=key, rc=res['rc'])
        return res


def fetch(api, work, res, names=LOCAL):
    """the copies and reports of a finished tail (or of its first version: names=FIRST), each checked against the sha256 the job gave, into WORK; a master of an earlier render that is not this one is removed"""
    work = pathlib.Path(work); key = res['key']
    if 'upload-1080p.mp4' not in names:      # until the new upload copy is here, one of an earlier render does not stay beside the new phone copy
        try: old = json.loads((work / 'cloud_tail.json').read_text()).get('key')
        except (OSError, ValueError): old = None
        if old != key:
            up = work / 'upload-1080p.mp4'
            for f in (up, media_safe.stamp_path(up), pathlib.Path(f'{up}.inputs.json')): f.unlink(missing_ok=True)
    for name in names:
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


# ---------- the narration on the dataset (a machine with no run folder fetches it from there: voice_check.pick_narration) ----------
def publish_narration(api, video, wavs):
    """each narration wav (and voice/hook.wav beside a chosen hook_mix.wav) is at <media.json folder>voice/<name> on the dataset and listed in media.json with its sha256 and size.
    Uploads only what is not there with the same bytes. -> the names that changed"""
    import voice_check
    video = pathlib.Path(video); mj = video / 'media.json'; folder = voice_check.media_folder(mj); m = json.loads(mj.read_text()); repo = m.get('repo_id', C.REPO)
    wavs = [pathlib.Path(w) for w in wavs]
    wavs += [w.with_name('hook.wav') for w in wavs if w.name == 'hook_mix.wav' and w.with_name('hook.wav').exists()]
    names = {w.name for w in wavs}; entries = m.setdefault('files', {}); changed = []; upload = []
    info = {f.path: getattr(getattr(f, 'lfs', None), 'sha256', None) for f in api.get_paths_info(repo, [folder + 'voice/' + n for n in sorted(names)], repo_type='dataset')}
    for w in wavs:
        s = sha256(w); key = f'voice/{w.name}'; entry = dict(what=f'narration ({w.name}), what the renders and the cloud tail read', sha256=s, size=w.stat().st_size)
        if info.get(folder + key) != s: upload.append((folder + key, w))
        old = entries.get(key)
        if not (isinstance(old, dict) and old.get('sha256') == s and old.get('size') == entry['size']): entries[key] = entry; changed.append(w.name)
    if 'hook.wav' in names and 'hook_mix.wav' not in names and entries.pop('voice/hook_mix.wav', None): changed.append('hook_mix.wav (removed: this voice has no effects mix)')
    if upload:
        from huggingface_hub import CommitOperationAdd
        from huggingface_hub.utils import disable_progress_bars; disable_progress_bars()
        api.create_commit(repo_id=repo, repo_type='dataset', commit_message=f'narration of {video.name}', operations=[CommitOperationAdd(path_in_repo=p, path_or_fileobj=str(w)) for p, w in upload])
        print('narration uploaded to the dataset: ' + ', '.join(w.name for _, w in upload), flush=True)
    if changed:
        indent = len((re.search(r'\n( +)"', mj.read_text()) or [0, ' '])[1])      # the file keeps its own indent
        paidjob.atomic(mj, json.dumps(m, indent=indent, ensure_ascii=False) + '\n')
        print(f"narration listed in {mj} ({', '.join(changed)}): commit that file", flush=True)
    return changed


def try_publish(api, video, wavs):
    """a render is not stopped by this: the tail has its own copy of the narration. A failure is said, with the command to run."""
    try: publish_narration(api, video, wavs)
    except (Exception, SystemExit) as e: print(f'WARNING: the narration is NOT listed on the dataset ({type(e).__name__}: {str(e)[:160]}). Run: python3 pipeline/render/cloud_tail.py narration {video}', flush=True)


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
    part = spec.get('part') or 'abc'; folder_ = f'tail/{key}'
    now = ['the inputs', time.time()]; beat_s = float(os.environ.get('YS_TAIL_BEAT') or BEAT_S)

    def step(name): now[:] = [name, time.time()]

    def beat():      # P2: no step is silent, the long encodes and uploads included
        while True:
            time.sleep(beat_s)
            mb = sum(f.stat().st_size for f in work.glob('*.part.*') if f.exists()) / 1e6
            print(f'TAIL: still on {now[0]} ({time.time() - now[1]:.0f} s in this part, {time.time() - t0:.0f} s in all' + (f', {mb:.0f} MB written' if mb else '') + ')\n', end='', flush=True)

    def quiet_beat():
        try: beat()
        except OSError: pass      # a file renamed under the size count, or the log closed
    threading.Thread(target=quiet_beat, daemon=True).start()
    for name, text in spec['files'].items():
        (video / name).parent.mkdir(parents=True, exist_ok=True); (video / name).write_text(text)
    (work / 'page.html').write_text(spec['page'])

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
        if name == 'master-1080p.mp4' and 'a' not in part: return None      # parts b and c mux their own (the same bytes, faster than fetching them)
        if f'tail/{key}/{name}' not in on_hub: return None
        dst = work / name; shutil.copy(get(f'tail/{key}/{name}'), dst); media_safe.stamp(dst); note(name, dst); return dst

    def made(name, path):
        if name == 'master-1080p.mp4' and 'a' not in part: note(name, path); return      # part a puts the master on the dataset
        if name == 'chapters.json' and 'a' not in part: return
        retry(name, lambda: api.upload_file(path_or_fileobj=str(path), path_in_repo=f'tail/{key}/{name}', repo_id=repo, repo_type='dataset'))
        note(name, path); print(f'TAIL: uploaded {name} ({pathlib.Path(path).stat().st_size / 1e6:.0f} MB) at {time.time() - t0:.0f} s')
    rc = render_tail.finish(video, work, hook_a, body_a, have=have, made=made, step=step, parts=part)
    step('the result')
    ffmpeg = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout.split('\n')[0]
    print(f'TAIL frames ({part}): ' + ', '.join(f"{n} {outputs[n]['frames']}" for n in FILMS if n in outputs) + f' | verdict exit {rc} | {time.time() - t0:.0f} s')
    (W / 'result.json').write_text(json.dumps(dict(key=key, part=part, run=os.environ.get('RUN'), video=spec['video'], commit=spec['commit'], rc=rc, outputs=outputs, ffmpeg=ffmpeg, steps=steps, seconds=round(time.time() - t0, 1)), indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'job': job(a[1])
    elif len(a) in (2, 3) and a[0] == 'narration':
        from huggingface_hub import HfApi
        v = pathlib.Path(a[1]).resolve(); w = a[2] if len(a) == 3 else None
        wavs = [voice_check.pick_narration(v, w, part, download=False) for part in ('hook', 'body')]
        if not all(wavs): sys.exit(f'NARRATION: no hook or body wav in {v}/voice' + (f' or {w}/voice' if w else ''))
        if not publish_narration(C.throttled(HfApi()), v, wavs): print('narration already listed')
    elif len(a) == 2 and a[0] == 'master':
        from huggingface_hub import HfApi
        work = pathlib.Path(a[1]); res = json.loads((work / 'cloud_tail.json').read_text()); want = res['outputs']['master-1080p.mp4']['sha256']
        f = _get(HfApi(), f"tail/{res['key']}/master-1080p.mp4", work / '_tail/dl')
        if sha256(f) != want: sys.exit('the master on the hub has other bytes than the render recorded')
        os.replace(f, work / 'master-1080p.mp4'); media_safe.stamp(work / 'master-1080p.mp4'); shutil.rmtree(work / '_tail/dl', ignore_errors=True); print(work / 'master-1080p.mp4')
    else: sys.exit(__doc__)
