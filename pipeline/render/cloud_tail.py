#!/usr/bin/env python3
"""cloud_tail.py: the tail of a cloud render on ONE Hugging Face CPU job (stage 4 of the cloud plan, 23 Dec 2026): join the hook and the body chunks, mux the master, encode the phone copy,
final_check, the P27 number holds and the pace of the finished file, then the upload copy.
FIRST VERSION: as soon as the phone copy and every check are in the dataset (tail/<key>/first.json) they are fetched and "FIRST VERSION READY" is printed; the client then waits for the upload copy.
While it waits it prints one status line a minute; the job prints a line at least every 30 s.

  render_video.py --path cloud calls it after the chunks are filmed (render_step).
  python3 pipeline/render/cloud_tail.py master WORK     fetch the master of WORK's last cloud render (it stays in the cloud otherwise)
  python3 pipeline/render/cloud_tail.py narration content/<folder> [WORK | FILE.wav ...]     put the narration wavs on the dataset and list them in media.json: run after voice assembly and commit media.json (a full render stops on a narration not listed with its bytes)
  python3 pipeline/render/cloud_tail.py job DIR         INSIDE the job only (pipeline/cloudjobs/run_tail.py)

SAME CODE, SAME VERDICT: the job runs render_tail.finish (the function the local render runs) from the PUSHED commit, on the same chunk bytes (checked by sha256), the same hook film and the
same narration samples (FLAC, lossless). Its exit code and check lines come back unchanged.
WHAT MOVES: chunks are read where the film jobs left them in the dataset (only this work folder's film runs and the inputs' own cas/ names are looked up); only files the hub does not hold (by sha256) are uploaded, under cas/, and are listed. Each output is uploaded to
tail/<key>/: the master and the upload copy as soon as they are made; the phone copy and the reports in one commit after the checks, with first.json (a job killed before that commit makes them
again; a step that raises still uploads what it had). A second run does not make again what is there. The upload and phone copies and the reports come back with their sha256; the master
stays in tail/<key>/ (keep it until the video is published).
MONEY: one job through paidjob.start (ESTIMATE before the launch, one ACTUAL, $0 on a refusal, launched once per key, adopted after a crash) under cloud_render's money rules. <key> is made
from every input, so the same inputs never pay twice: a finished result on the hub is fetched again for $0. A failure STOPS with the cloud retry command; nothing runs on this machine instead."""
import concurrent.futures as cf, contextlib, datetime, hashlib, json, os, pathlib, re, shutil, subprocess, sys, threading, time, zoneinfo
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _d in ('..', 'engine', '../qa', '../../scripts', '.'): sys.path.insert(0, str((HERE / _d).resolve()))
import paidjob, heavylock, media_safe, chunks, voice_check
import cloud_render as C

FLAVOR = 'cpu-upgrade'
TAIL_VERSION = 'tail-1'      # part of the key: change it when what the job makes changes without a change under pipeline/
LOCAL = ('upload-1080p.mp4', 'phone-720p.mp4', 'final_check.json', 'final_check.md', 'chapters.json')      # what comes back; the master stays in the cloud
FILMS = ('master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4')
FIRST = ('phone-720p.mp4', 'final_check.json', 'final_check.md', 'chapters.json')      # the first version: fetched before the upload copy exists
BEAT_S = 25      # the job prints at least this often
# a commit the hub refuses with 429 (its hourly limit): wait and try again. The job has JOB_LIMIT_TRIES waits in all, run_tail.py 2 more for the log and result; LIMIT_ROOM_S of timeout holds all 8.
LIMIT_WAIT_S, JOB_LIMIT_TRIES, CLIENT_LIMIT_TRIES, LIMIT_ROOM_S = 240, 6, 8, 1920
DATA_FILES = ('visuals/hook_page.py', 'voice/sentences.json', 'voice/lines.json', 'voice/hook_sentences.json', 'legacy_exceptions.json')      # everything the checks read from the video folder
FLAC_OK = ('pcm_u8', 'pcm_s16le', 'pcm_s24le')      # FLAC holds these samples exactly; anything else is sent as it is
RESULT_LOOKS = 4      # looks for the result of a job that ended COMPLETED before this run stops and leaves it open
SETTLE_S = 600      # how long a run that HAS its result waits for a record still out before it goes on with a note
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


QUIET_S = 60      # the client says something at least this often (the stall monitor calls 15 silent minutes a stall)


@contextlib.contextmanager
def said(what):
    """print a line every QUIET_S while `what` goes on: a wait for this machine's heavy lock printed nothing for 20 minutes (first parity run, 23 Dec 2026)"""
    done = threading.Event(); t0 = time.time()

    def tick():
        while not done.wait(QUIET_S): print(f'cloud tail: {now_et()}, still {what} ({(time.time() - t0) / 60:.0f} min)', flush=True)
    th = threading.Thread(target=tick, daemon=True); th.start()
    try: yield
    finally: done.set(); th.join()


def limited(e):
    """is this the hub's rate limit? The status code; with no response, its words (never the digits: a request id or a sha may hold '429')"""
    status = getattr(getattr(e, 'response', None), 'status_code', None)
    return status == 429 if status is not None else 'Too Many Requests' in str(e)


def hub_error(e):
    """a hub failure in a few words for a stop line: the kind of error, its HTTP status when it has one, the start of its message"""
    status = getattr(getattr(e, 'response', None), 'status_code', None)
    return f"{type(e).__name__}{f', HTTP {status}' if status else ''}: {' '.join(str(e).split())[:140]}"


def hub_api():
    """the hub client of a command a person runs: a missing library is a stop in words"""
    try: from huggingface_hub import HfApi
    except ImportError: sys.exit('cloud_tail.py: huggingface_hub is not installed, so the dataset cannot be reached: pip install huggingface_hub. Nothing was changed.')
    return HfApi()


def fetch_master(work, api):
    """the `master WORK` command: the master of WORK's last cloud render, fetched and compared with the sum the render recorded. Every failure is a stop in words."""
    work = pathlib.Path(work)
    try: res = json.loads((work / 'cloud_tail.json').read_text()); key = res['key']; want = res['outputs']['master-1080p.mp4']['sha256']
    except (OSError, ValueError, KeyError, TypeError) as e: sys.exit(f"MASTER: {work / 'cloud_tail.json'} does not name a finished cloud render with its master ({type(e).__name__}): give the work folder of a finished cloud render. Nothing was fetched.")
    try: f = _get(api, f'tail/{key}/master-1080p.mp4', work / '_tail/dl')
    except Exception as e: sys.exit(f"MASTER: tail/{key}/master-1080p.mp4 could not be fetched from the dataset ({hub_error(e)}). Nothing in {work} was changed: run the same command again when the hub answers.")
    if sha256(f) != want: sys.exit('the master on the hub has other bytes than the render recorded')
    os.replace(f, work / 'master-1080p.mp4'); media_safe.stamp(work / 'master-1080p.mp4'); shutil.rmtree(work / '_tail/dl', ignore_errors=True); return work / 'master-1080p.mp4'


def committed(what, fn):
    """one of the client's own commits: a 429 is waited out (CLIENT_LIMIT_TRIES waits of LIMIT_WAIT_S), a line a minute; anything else is raised at once"""
    for a in range(CLIENT_LIMIT_TRIES + 1):
        try: return fn()
        except Exception as e:
            if not limited(e) or a == CLIENT_LIMIT_TRIES: raise
            for m in range(LIMIT_WAIT_S // 60):
                print(f'cloud tail: {now_et()}, the hub refuses commits for now (429): {what} waits, {LIMIT_WAIT_S // 60 - m} min to the next try ({a + 1} of {CLIENT_LIMIT_TRIES})', flush=True); _sleep(60)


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
    voice = []
    for w in (hook_wav, body_wav):      # ONE read of each wav: a private copy, and both the sum and the file that is sent come from that copy
        own = work / '_tail' / f'given-{pathlib.Path(w).name}'; shutil.copyfile(w, own); voice.append(add(pack_voice(own, work / '_tail'), wav_sha=sha256(own)))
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
        tags |= {r['tag'] for r in (d if isinstance(d, list) else [d]) if isinstance(r, dict) and isinstance(r.get('tag'), str) and r['tag']}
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
        with said('uploading the inputs'):
            committed('the inputs', lambda: api.create_repo(C.REPO, repo_type='dataset', private=True, exist_ok=True))
            committed('the inputs', lambda: api.create_commit(repo_id=C.REPO, repo_type='dataset', commit_message=f"tail inputs {spec['key']}", operations=[CommitOperationAdd(path_in_repo=p, path_or_fileobj=str(f)) for p, f in missing.values()]))
    else: print(f'cloud tail: all {len(items)} inputs are on the hub already; nothing uploaded', flush=True)
    return sorted(f.name for _, f in missing.values())


def _get(api, path, folder):
    return pathlib.Path(api.hf_hub_download(C.REPO, path, repo_type='dataset', local_dir=str(folder)))


def complete(r):
    """may a stored result answer a later render? Only a verdict (0 or 1) with its reports: after a check that did not run (3), or one that crashed, the job runs again (finished films are kept)."""
    return r['rc'] in (0, 1) and all(n in r['outputs'] for n in ('final_check.json', 'final_check.md'))


def verdict(doc):
    """the exit code of a result or first.json: a pass with no final_check report is a check that did not run"""
    return 3 if doc['rc'] == 0 and not complete(doc) else doc['rc']


def hub_result(api, key, work):
    """THE one reading of what the hub says of this key's result -> (heard, doc, why).
      'result'  result.json was read and holds a verdict: the run is finished
      'half'    result.json was read and holds none (a check that did not run or crashed): the job may run again
      'none'    NO ANSWER: a 404, an empty listing, a listing without the file, a failed call, a cut or misshapen reply. It is never read as 'the job ended', 'there is no result' or
                'nothing is running' (decide() says what may be done then)."""
    name = f'tail/{key}/result.json'
    try:
        if name not in {f.path for f in _tree(api, f'tail/{key}')}: return 'none', None, f'{name} is not listed'
        doc = json.loads(_get(api, name, pathlib.Path(work) / '_tail').read_text())
    except Exception as e: return 'none', None, hub_error(e)
    if not _is_result(doc, key): return 'none', None, f'{name} came back in another shape than a result of this key'
    return ('result' if complete(doc) else 'half'), doc, ''


def _is_result(doc, key):
    return (isinstance(doc, dict) and doc.get('key') == key and isinstance(doc.get('rc'), int) and isinstance(doc.get('outputs'), dict)
            and all(isinstance(v, dict) and isinstance(v.get('sha256'), str) for v in doc['outputs'].values()))


def finished_here(work, key):
    """does this work folder name a FINISHED result of this key? Only what was written from result.json counts, never the first version's record (no upload copy yet, the job still out or dead)"""
    try:
        d = json.loads((pathlib.Path(work) / 'cloud_tail.json').read_text())
        return bool(_is_result(d, key) and complete(d) and not d.get('first_version') and 'upload-1080p.mp4' in d['outputs'])
    except (OSError, ValueError): return False


def decide(heard, recs, here, again):
    """THE rule of what a run may do, from what was heard from the hub (hub_result), this key's run records as they are now, finished_here() and YS_TAIL_AGAIN=1.
      'fetch'   the finished result is there
      'adopt'   a job of these inputs is out (or ended and unfetched): paidjob.start takes it up; nothing is launched
      'stop'    a result was made and the hub gave no answer about it: nothing is launched; the same command again
      'launch'  nothing is out, and nothing was made (or it is paid again on purpose, or the made one holds no verdict)"""
    if heard == 'result': return 'fetch'
    out = [r for r in recs if r['state'] == 'open']
    if out: return 'launch' if again and all(r.get('stage') == 'COMPLETED' for r in out) else 'adopt'
    if again or heard == 'half': return 'launch'
    if here or any(r.get('stage') == 'COMPLETED' for r in recs): return 'stop'      # fetched or not: a job that completed made something that was paid for (one given up on purpose says NO_OUTPUT)
    return 'launch'


def _own_log(api, key, work, tag):
    """the dataset's tail.log, only when it is the log of run `tag` (every job of one key writes the same path); else None"""
    try: text = _get(api, f'tail/{key}/tail.log', pathlib.Path(work) / '_tail').read_text()
    except Exception: return None
    return text if f'TAIL: run {tag}' in text.split('\n') else None


def log_tail(api, key, work, rec, n=30):
    """the last lines of THIS job's log: the job's own, else the dataset's tail.log when it names this run, else that there is none. Never another job's lines."""
    why = 'the job log is empty'
    try: text = '\n'.join(str(x) for x in api.fetch_job_logs(job_id=rec['job_id']))
    except Exception as e: text, why = '', f'the job log could not be fetched: {type(e).__name__}'
    if not text.strip(): text = _own_log(api, key, work, rec['tag'])
    if text is None: return f"(no log of this job: {why}, and the dataset holds no tail.log of run {rec['tag']}. Look at job {rec['job_id']} on Hugging Face.)"
    return '\n'.join(text.rstrip().split('\n')[-n:])


# ---------- the run ----------
def money(video_dir, est):
    def check(worst):
        ok, lines = C.guard(est, worst, 1, video=video_dir)
        if not ok: raise paidjob.Stop('\n'.join(lines) + '\nNothing was launched.')
        return '; '.join(lines)
    return check


def mb_written(work):
    """MB in the .part files of the encode that is running; one renamed while it is counted is left out"""
    n = 0
    for f in work.glob('*.part.*'):
        try: n += f.stat().st_size
        except OSError: pass
    return n / 1e6


def now_et():
    return datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).strftime('%H:%M:%S ET')


def wait(api, rec, limit, watch=None):
    """until the job has ended (paidjob.resolve writes its one ACTUAL row then). Never launches. watch(rec, seconds waited) is called while it runs. -> the record"""
    gap, waited, fails, t0 = 10, 0, 0, time.monotonic()
    while True:
        try: rec = paidjob.resolve(api, rec); fails = 0
        except Exception as e:
            if not C._hub_error(e) or fails >= 5: raise
            fails += 1; print(f'a call to the hub failed ({type(e).__name__}); trying again', flush=True)
        if rec['state'] != 'open' or rec.get('stage') in paidjob.TERMINAL: return rec
        if watch: watch(rec, waited)
        if waited > limit: raise TailFailed(f"job {rec['job_id']} of run {rec['tag']} is still {rec.get('stage')} after {waited // 60} min. It stays open; run the same command again to go on waiting, or: python3 pipeline/paidjob.py abandon {rec['tag']} (it books a job that has ended or is gone, and cancels nothing that is running)")
        _sleep(gap); waited = max(waited + gap, int(time.monotonic() - t0)); gap = min(30 if watch else 60, gap * 2)      # the naps and the time the hub calls took: whichever is more


def _proc_started(pid):
    """when the process with this id was started (the kernel's own count, /proc), or None when there is no such process (or no /proc): with the id it names ONE process, never a later one that got the same id"""
    try: return pathlib.Path(f'/proc/{int(pid)}/stat').read_text().rsplit(')', 1)[1].split()[19]
    except (OSError, ValueError, IndexError, TypeError): return None


def close_open(tag, **k):
    """close run `tag` as paidjob.done does, from the record as it is NOW (under the lock): one another process closed meanwhile is left as it is, and nothing it wrote is lost -> the record"""
    with paidjob.locked():
        r = paidjob.find(tag=tag)
        if r and r['state'] == 'open': paidjob.done(r, **k)
        return paidjob.find(tag=tag)


def waiter(work):
    """this render, as a run record names who waits for its job: process (id and start) and work folder"""
    return dict(pid=os.getpid(), started=_proc_started(os.getpid()), work=str(work))


def client_mark(tag, work):
    """this render now waits for an open record it did not launch: written beside whoever else waits"""
    with paidjob.locked():
        r = paidjob.find(tag=tag)
        if r and r['state'] == 'open': paidjob.add_waiter(r, waiter(work)); paidjob.save(r)


def client_alive(rec):
    """-> one render that waits for this record's job and is running now as ANOTHER process of this machine, or None. Only what the record itself names counts; anything that cannot be shown is 'no'."""
    for c in (rec.get('waiters') if isinstance(rec.get('waiters'), list) else []):
        if isinstance(c, dict) and c.get('pid') != os.getpid() and c.get('started') and _proc_started(c.get('pid')) == c['started']: return c
    return None


def watcher(api, video, work, key, narration, given=None, inputs=None):
    """-> (watch, state) for wait(): fetches the first version as soon as the job has put it on the dataset, and prints one status line a minute.
    given, inputs: the narration sums the job was given and the input sums from before the filming: the first version's record is written from them, not from the disk as it is by then."""
    state = dict(first=False, minute=0)

    def watch(rec, waited):
        ended = rec['state'] != 'open' or rec.get('stage') in paidjob.TERMINAL      # the last look at a job that has ended: nothing is waited for or tried again
        try:
            if not state['first'] and f'tail/{key}/first.json' in {f.path for f in _tree(api, f'tail/{key}')}:
                doc = json.loads(_get(api, f'tail/{key}/first.json', work / '_tail').read_text())
                if doc.get('run') == rec['tag']:      # not the file an earlier, failed job of the same inputs left
                    doc['rc'] = verdict(doc); fetch(api, work, doc, FIRST)
                    voice_check.write_record(work / 'phone-720p.mp4', video, 'render', narration, work, film_sha256=doc['outputs']['phone-720p.mp4']['sha256'], sums=given, inputs=inputs)
                    state['first'] = True
                    print('\n'.join(l for l in doc.get('log', '').splitlines() if not l.startswith('TAIL: still')), flush=True)
                    checks = {0: 'every check passed', 1: 'a check FAILED (above): do not send'}.get(doc['rc'], 'a check DID NOT RUN (above): do not send')
                    print(f"FIRST VERSION READY at {now_et()} (job second {doc.get('seconds', 0):.0f}): {work / 'phone-720p.mp4'} | {checks} | {work / 'final_check.md'}. {'The job has ended: the upload copy was not fetched.' if ended else 'Still waiting for the upload copy.'}", flush=True)
        except Exception as e: print(f'cloud tail: the first version could not be fetched yet ({type(e).__name__}: {str(e)[:120]}); {"the job has ended" if ended else "trying again"}', flush=True)
        if waited // 60 > state['minute']:
            state['minute'] = waited // 60
            try: last = str(list(api.fetch_job_logs(job_id=rec['job_id'], tail=1))[-1]).strip()[:160]
            except Exception: last = '(no job log yet)'
            what = 'the first version is in the work folder; waiting for the upload copy' if state['first'] else 'waiting for the first version'
            print(f"cloud tail: {now_et()}, {waited // 60} min, job {rec.get('stage')}: {what}. Job log: {last}", flush=True)
    return watch, state


def run(video, work, hook_wav, body_wav, commit, api=None, prog=lambda note, n: None, proven=None, inputs=None):
    """-> the job's result (dict: rc, outputs {name: sha256, size, frames}, key, narration {'hook': sha256, 'body': sha256} as the job was given it). Raises when there is none.
    proven: [hook sha256, body sha256] as the render checked them before filming; a wav that is no longer those bytes reaches no job. inputs: the render's files_record() from before filming.
    Both go into the first version's record; the result's 'narration' is for the records the render writes."""
    video, work = pathlib.Path(video).resolve(), pathlib.Path(work).resolve()
    if api is None:
        from huggingface_hub import HfApi
        api = HfApi()
    api = C.throttled(api)
    with C.locked(work) as got:
        if not got: raise TailFailed(f'another cloud call is using {work}: wait for it')
        _clean_code(commit)      # filming can take an hour: still the code of the pushed commit?
        with said('waiting for the heavy lock of this machine (another heavy job holds it)'): mine = C.acquire_waiting('cloud tail: read the inputs', C.REGAIN_WAIT, release_at_exit=False)
        try: spec, files, total = gather(video, work, hook_wav, body_wav, commit)
        finally: heavylock.release(mine)
        given = dict(zip(('hook', 'body'), (x['wav_sha'] for x in spec['voice'])))      # what the job is given: the one source of every record of this film
        if proven and list(given.values()) != list(proven):      # the filming took an hour: these must still be the bytes the render checked
            raise TailFailed('a narration wav changed after the render checked it (sha256), so no tail job is launched: run the render again')
        def still_the_same():
            """asked before anything is uploaded and AGAIN inside paidjob.start, right before a launch: would the render and the delivery check still take what the job is given? Stops (TailFailed) if not."""
            if not proven: return
            if [sha256(hook_wav), sha256(body_wav)] != list(proven): raise TailFailed('a narration wav changed after the render checked it (sha256), so no tail job is launched: run the render again')
            for part, wav in (('hook', hook_wav), ('body', body_wav)):
                try:      # which file the render would take now; then its rule for that file; then the delivery check's own question about a film that holds exactly these bytes (which hook the list means)
                    now = voice_check.pick_narration(video, work, part, download=False)
                    if now and pathlib.Path(now).resolve() != pathlib.Path(wav).resolve(): raise TailFailed(f'another narration file is here since the render checked the narration (a render would take {now} as the {part} now, not {wav}), so no tail job is launched: run the render again')
                    other = voice_check.not_the_listed(video, wav, given[part])
                    other = other or voice_check.film_narration(video, work / 'upload-1080p.mp4', part, {'file': pathlib.Path(wav).name, 'sha256': given[part], 'from': 'this render'})
                except SystemExit as e: other = str(e)
                if other: raise TailFailed(f'media.json changed after the render checked the narration, so no tail job is launched: {other}')
            if inputs is not None:      # the other files a film's record names: as they were before the pages were built?
                now = voice_check.files_record(video, 'render'); moved = sorted(n for n in set(now) | set(inputs) if now.get(n) != inputs.get(n))
                if moved: raise TailFailed(f"{', '.join(moved)} changed after the render took its sums (before the pages were built), so the film would be refused at delivery and no tail job is launched: run the render again")
        still_the_same()
        key = spec['key']; again = os.environ.get('YS_TAIL_AGAIN') == '1'
        heard, doc, why = hub_result(api, key, work); res = doc if heard == 'result' else None
        price_h = C.price_of(FLAVOR, api) * 60; timeout = max(2400, int(total * 4) + 900) + LIMIT_ROOM_S; est = round((EST_SETUP_MIN + total * EST_PER_VIDEO_S / 60) / 60 * price_h, 4)
        if res is None:
            with paidjob.locked():      # a launch of this machine holds this lock from the job's creation to its record, so none is taken for unrecorded here
                mine_tags = {r['tag'] for r in paidjob.records()}
                for j in paidjob.unrecorded(api, 'tail', video.name):      # a fresh clone or a replaced machine: a job of this video for OTHER inputs that is still out gets a record, so the loop below names and books it
                    lab = j.labels or {}; k2 = lab.get('ys_key')
                    if not k2 or k2 == key or lab.get('ys_run') in mine_tags or paidjob.stage_of(j) in paidjob.TERMINAL: continue
                    paidjob.adopt(api, j, kind='tail', video=video.name, key=k2, items=[k2], flavor=FLAVOR, price_h=price_h, timeout=timeout, est=est, what='cloud render tail for other inputs, found on the hub')
        for tag in [r['tag'] for r in paidjob.records('tail', video.name) if r['key'] != key and r['state'] == 'open']:      # a tail job of this video for OTHER inputs (the client was stopped, then a wav or a page changed)
            with paidjob.locked():      # who waits for it is read from the record as it is NOW, and nothing can join or launch between that and what is done with it
                r = paidjob.find(tag=tag)
                if not r or r['state'] != 'open': continue
                other = client_alive(r)
                if other:      # two renders of one video in two work folders, a chunk filmed again in one: each has its own key and its own job, and each settles its own
                    print(f"cloud tail: run {r['tag']} (job {r.get('job_id')}, {r.get('stage')}) is the tail job of another render of this video that is running now (process {other['pid']}, work folder {other.get('work')}), for other inputs: it is left to that render", flush=True); continue
                try: r = paidjob.resolve(api, r)      # an ended job gets its ACTUAL row here
                except paidjob.Stop as e:
                    if res is None: raise
                    print(f'cloud tail: NOTE {e}', flush=True); continue
                if r['state'] == 'open' and r.get('stage') in paidjob.TERMINAL and r.get('actual_written'): r = close_open(r['tag'], ok=False, keep=True, why='its inputs were changed before its result was fetched')
            if r['state'] == 'open' and r.get('stage') in paidjob.TERMINAL and res is None:
                raise TailFailed(f"the tail job of run {r['tag']} (job {r.get('job_id')}) for OTHER inputs has ended, but its cost could not be read from the hub yet: run the same command again. Nothing was launched.")
            if r['state'] != 'open': print(f"cloud tail: run {r['tag']} (job {r.get('job_id')}) was a tail job of this video for OTHER inputs (they were changed since); it ended, cost {paidjob.cost_text(r)}, and is closed now", flush=True)
            elif res is None:
                raise TailFailed(f"another tail job of this video is still out for OTHER inputs: run {r['tag']}, job {r.get('job_id')}, {r.get('stage')}. The inputs here are no longer the ones it was given, so its film is not this one, "
                                 f"and it is being paid for. It ends by itself (within {int(r.get('timeout') or timeout) // 60} min of its launch): run the same command again after that; it is booked then and this film is made. Nothing was launched.")
            else: print(f"cloud tail: NOTE run {r['tag']} (job {r.get('job_id')}, {r.get('stage')}) is a tail job of this video for OTHER inputs and is still out: once it has ended, python3 pipeline/paidjob.py reconcile books it", flush=True)
        made = lambda: {r['tag'] for r in paidjob.records('tail', video.name) if r['key'] == key and r.get('stage') == 'COMPLETED' and r['state'] != 'open'}
        before = made()      # jobs of these inputs that had completed and were closed already when the decision is made
        mine = [r for r in paidjob.records('tail', video.name) if r['key'] == key]
        action = decide(heard, mine, finished_here(work, key), again)
        if action == 'stop':
            had = [r for r in mine if r.get('stage') == 'COMPLETED']
            raise TailFailed(f"the hub does not show the result that {('run ' + had[-1]['tag'] + ' (job ' + str(had[-1]['job_id']) + ')') if had else 'an earlier run'} made for exactly these inputs "
                             f"(no answer: {why}). One such answer is not proof that it is gone, so no tail job is launched: run the same command again. "
                             "If the result was really deleted, pay for it again on purpose with YS_TAIL_AGAIN=1 in front.")
        # on purpose: an ended job whose result was never shown is not adopted; paidjob.start gives it up only once the new job exists, so a refused or failed launch leaves it as it is
        give_up = tuple(r['tag'] for r in mine if action == 'launch' and r['state'] == 'open' and r.get('stage') == 'COMPLETED')
        records = lambda: [r for r in paidjob.records('tail', video.name) if r['key'] == key and r['state'] == 'open']
        fresh = lambda: [r for r in records() if r['tag'] not in give_up]
        if res is None:
            if not fresh():
                paidjob.require_on()      # before any upload
                prog('tail: sending the inputs the hub does not hold', 1); place(api, spec, files, work)
            else: place(api, spec, files, work)
            from huggingface_hub import get_token
            source = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); url = origin_url()

            # before paidjob.start, not inside it: a wait for the commit limit must hold no lock, and a failure here has no paid record and no job
            if not fresh(): committed('the job spec', lambda: api.upload_file(path_or_fileobj=json.dumps(spec).encode(), path_in_repo=f'tail/{key}/spec.json', repo_id=C.REPO, repo_type='dataset'))

            def create(tag, labels):
                return api.run_job(image=C.IMAGE, command=['python', '-c', source], flavor=FLAVOR, env={'REPO': C.REPO, 'KEY': key, 'COMMIT': commit, 'URL': url, 'RUN': tag}, secrets={'HF_TOKEN': get_token()},
                                   timeout=timeout, scheduling_timeout=C.SCHED_TIMEOUT, labels=labels)
            def guarded(check):      # the money rule is the last thing paidjob.start asks before it launches (the uploads above took minutes): what the job is given is asked again there
                def ask(worst):
                    still_the_same()      # asked under paidjob's lock: what another render has done since the decision (during the uploads) is seen here
                    if made() - before: raise TailFailed('another render of these inputs made and fetched the result while this one was getting ready, so no second job is launched: run the same command again (it is fetched for $0)')
                    return check(worst)
                return ask
            with said('waiting for the heavy lock of this machine before the launch'): mine = C.acquire_waiting('cloud tail launch', C.REGAIN_WAIT, release_at_exit=False)
            try: rec = paidjob.start(api, kind='tail', video=video.name, key=key, items=[key], flavor=FLAVOR, price_h=price_h, timeout=timeout, est=est, what=f"cloud render tail, {total:.0f} s of film, commit {commit[:12]}",
                                     create=create, again=again, branch=paidjob.branch_of(video), money=guarded(money(video, est)), waiter=waiter(work), supersede=give_up)
            except paidjob.Stop as e:      # paidjob speaks of its --again flag; a render is retried with YS_TAIL_AGAIN=1 (render_video.py has no --again) (cloudtail_review1 T1)
                msg = str(e.code if isinstance(e.code, str) else e)
                raise paidjob.Stop(msg.replace('add --again', 'run the same cloud render command again with YS_TAIL_AGAIN=1 in front (render_video.py has no --again flag)')) from None
            finally: heavylock.release(mine)
            print(f"cloud tail: job {rec['job_id']} (run {rec['tag']}), estimate ${rec['est']:.4f}, worst ${rec['worst']:.4f}", flush=True)
            prog('tail: the cloud job is joining, encoding and checking', 2)
            narration = {'hook': pathlib.Path(hook_wav), 'body': pathlib.Path(body_wav)}
            watch, state = watcher(api, video, work, key, narration, given, inputs)
            rec = wait(api, rec, timeout + C.SCHED_TIMEOUT + 600, watch)
            heard, res, why = hub_result(api, key, work)
            for _ in range(RESULT_LOOKS - 1):      # the job COMPLETED, and a result is the last thing it uploads: ask again before giving up for this run
                if heard != 'none' or rec.get('stage') != 'COMPLETED': break
                _sleep(10); heard, res, why = hub_result(api, key, work)
            done_ok = rec.get('stage') == 'COMPLETED'
            if res is None or (not done_ok and heard != 'result'):      # the last: an older run's half answer is not this failed job's
                if not state['first']: watch(rec, 0)      # the job may have died between two polls, after its first version was on the dataset
                first = "The first version (phone copy and checks) is in the work folder; the upload copy was not fetched. " if state['first'] else ''
                if done_ok:      # a COMPLETED job uploaded its result: not seeing it is no answer, so the run stays open and nothing is closed or launched
                    raise TailFailed(f"job {rec['job_id']} ended COMPLETED, but the hub shows it without a result (no answer: {why}). {first}Its run {rec['tag']} stays open and nothing else is launched: run the same command again. "
                                     "If it keeps saying this, the job made none: read its log, fix the cause, and pay for a new one with YS_TAIL_AGAIN=1 in front.")
                if rec['state'] == 'open' and rec.get('stage') in paidjob.TERMINAL: close_open(rec['tag'], ok=False, why='the job ended without a result')
                raise TailFailed(f"job {rec['job_id']} ended {rec.get('stage')} without a result. Its last lines:\n{log_tail(api, key, work, rec)}\n{first}"
                                 "Fix the cause, commit and push, and run the render again (after two failed jobs of the same inputs add YS_TAIL_AGAIN=1). Finished outputs are kept on the hub and not made again.")
        res['rc'] = verdict(res); fetch(api, work, res)      # the finished films first: nothing about a record below can keep them from this machine
        for r in records():      # close what is still open (a run killed between the job's end and the download)
            try:
                client_mark(r['tag'], work); close_open(wait(api, r, SETTLE_S)['tag'])
            except (TailFailed, paidjob.Stop) as e: print(f'cloud tail: NOTE {e} (the result is fetched; python3 pipeline/paidjob.py reconcile books the run later)', flush=True)
            except Exception as e:
                if not C._hub_error(e): raise
                print(f"cloud tail: NOTE run {r['tag']} could not be settled ({hub_error(e)}); the result is fetched; python3 pipeline/paidjob.py reconcile books it later", flush=True)
        for r in paidjob.records('tail', video.name):
            if r['key'] == key and r.get('actual_written'): print(f"cloud tail: run {r['tag']} cost {paidjob.cost_text(r)} ({r.get('minutes') or '?'} min)", flush=True)
        log = _own_log(api, key, work, res.get('run'))
        print(log.rstrip() if log else "(the dataset's tail.log is not the log of the job that made this result, or could not be fetched: not shown)", flush=True)
        narration_note(video, [hook_wav, body_wav], given)
        C.path_log(work, path='cloud', result='tail', key=key, rc=res['rc'])
        return dict(res, narration=given)


def fetch(api, work, res, names=LOCAL):
    """the copies and reports of a finished tail (or of its first version: names=FIRST), each checked against the sha256 the job gave, into WORK; a master of an earlier render that is not this one is removed"""
    work = pathlib.Path(work); key = res['key']
    if 'upload-1080p.mp4' not in names:      # until the new upload copy is here, one of an earlier render does not stay beside the new phone copy
        try: old = json.loads((work / 'cloud_tail.json').read_text()); old = old.get('key') if isinstance(old, dict) else None      # a file that is not the object fetch() writes names no render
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
    paidjob.atomic(work / 'cloud_tail.json', json.dumps(dict(res, first_version='upload-1080p.mp4' not in names), indent=1))      # finished_here() counts only a record written from result.json
    shutil.rmtree(work / '_tail/dl', ignore_errors=True)


# ---------- the narration on the dataset (a machine with no run folder fetches it from there: voice_check.pick_narration) ----------
def list_lock(mj):
    """the one lock of every tool that reads, changes and writes this media.json (voice_check.list_lock: the narration command, scripts/deliver.py)"""
    import voice_check
    return voice_check.list_lock(mj, 'narration')


def publish_narration(api, video, wavs, beside=True):
    """beside=False: exactly the files named (the command a refusal prints names each one).
    each narration wav (and voice/hook.wav beside a chosen hook_mix.wav) is at <media.json folder>voice/<name> on the dataset and listed in media.json with its sha256 and size.
    What it does to the list is voice_check.list_plan (the same plan every remedy is worded from): it lists, it REPLACES, it REMOVES the mix of a voice that the list shows is another, or it
    refuses and changes nothing. Uploads only what is not there with the same bytes. -> the names that changed"""
    import voice_check
    video = pathlib.Path(video); mj = video / 'media.json'; wavs = [pathlib.Path(w) for w in wavs]
    if beside: wavs += [w.with_name('hook.wav') for w in wavs if w.name == 'hook_mix.wav' and w.with_name('hook.wav').exists()]
    plan = voice_check.list_plan(video, wavs)
    if plan['refuse']: sys.exit(f"NARRATION: {plan['refuse']} Nothing was changed.")
    folder = voice_check.media_folder(mj); repo = voice_check.media_repo(mj, C.REPO); entries = voice_check.listing(video); changed = []; upload = []
    try: info = {f.path: getattr(getattr(f, 'lfs', None), 'sha256', None) for f in api.get_paths_info(repo, [folder + 'voice/' + w.name for w in sorted(wavs)], repo_type='dataset')}
    except Exception as e:      # the hub is down, slow or refuses: a stop in words, never the hub library's traceback
        sys.exit(f"NARRATION: the dataset {repo} could not be asked which narration files it holds ({hub_error(e)}). media.json is unchanged and nothing was uploaded: run the same command again when the hub answers.")
    for w in wavs:
        s = sha256(w); key = f'voice/{w.name}'; entry = dict(what=f'narration ({w.name}), what the renders and the cloud tail read', sha256=s, size=w.stat().st_size)
        there, held = folder + key in info, info.get(folder + key)
        if held != s: upload.append((folder + key, w))
        was = voice_check.listed_sha(video, w.name)      # through the one reader: a sum typed as a number, a broken or an empty one is no sum
        over = f"; the file on the dataset (sha256 {held[:12] if held else 'unknown'}) is overwritten" if there and held != s else ''
        if was not in (None, s): print(f"narration: {w.name} REPLACES the listed one (sha256 {was[:12]} -> {s[:12]}){over or '; the dataset showed no other file at that path'}", flush=True)
        elif over: print(f"narration: {w.name} (sha256 {s[:12]}) REPLACES the file on the dataset, which media.json did not name by its sha256{over}", flush=True)
        old = entries.get(key)
        if not (isinstance(old, dict) and old.get('sha256') == s and old.get('size') == entry['size']):
            entries[key] = entry; changed.append(key)
    if 'hook.wav' in plan['replaces'] and not plan['removes'] and voice_check.listed_sha(video, 'hook_mix.wav') and not any(w.name == 'hook_mix.wav' and voice_check.listed_sha(video, 'hook_mix.wav') != sha256(w) for w in wavs):
        print('narration: WARNING hook.wav is replaced and the listed hook_mix.wav is not: that mix was made from the old hook.wav, and the film plays the mix. Make the mix again from the new hook and list both.', flush=True)
    for key in plan['removes']:
        del entries[key]; changed.append(key)
        print(f"narration: {key} is REMOVED from the list (the list showed another voice's hook.wav, and no mix was named): that mix was made from the old hook.wav; make and list a new one if this voice has one", flush=True)
    if upload:
        from huggingface_hub import CommitOperationAdd
        from huggingface_hub.utils import disable_progress_bars; disable_progress_bars()
        try:
            with said('uploading the narration'): committed('the narration', lambda: api.create_commit(repo_id=repo, repo_type='dataset', commit_message=f'narration of {video.name}', operations=[CommitOperationAdd(path_in_repo=p, path_or_fileobj=str(w)) for p, w in upload]))
        except Exception as e:      # after the lines above: what they announce has NOT happened
            sys.exit(f"NARRATION: the upload to the dataset {repo} did not go through ({hub_error(e)}). media.json is unchanged, so nothing the lines above announce has happened; the hub did not confirm the upload "
                     f"(if it did arrive, the same command finds those bytes there and sends nothing twice): run the same command again when the hub answers.")
        print('narration uploaded to the dataset: ' + ', '.join(w.name for _, w in upload), flush=True)
    if changed:
        with list_lock(mj):
            try: text = mj.read_text(); fresh = voice_check.read_media(mj); voice_check.listing(video); listed = fresh.setdefault('files', {})      # read again: the upload took minutes and another tool may have added entries
            except (OSError, SystemExit) as e: sys.exit(f"NARRATION: the wavs are on the dataset, but {mj} changed while they were uploaded and cannot be read now ({e}). Nothing was listed: repair media.json and run the same command again (nothing is uploaded twice).")
            if voice_check.list_plan(video, wavs) != plan:      # decided before an upload of minutes, written after it: the plan is asked again of the list as it is NOW, and a plan that no longer holds is not carried out
                sys.exit(f"NARRATION: the wavs are on the dataset, but the list in {mj} changed while they were uploaded (another narration command?), so what this command was going to do to it no longer holds. Nothing was listed: run the same command again (nothing is uploaded twice); it decides from the list as it is now.")
            for k in changed:
                if k in entries: listed[k] = entries[k]
                else: listed.pop(k, None)
            indent = len((re.search(r'\n( +)"', text) or [0, ' '])[1])      # the file keeps its own indent
            try: voice_check.write_list(mj, json.dumps(fresh, indent=indent, ensure_ascii=False) + '\n')
            except OSError as e: sys.exit(f"NARRATION: the wavs are on the dataset, but {mj} could not be written ({type(e).__name__}: {e.strerror or e}). Nothing was listed: make the video folder writable and run the same command again (nothing is uploaded twice).")
        print(f"narration listed in {mj} ({', '.join(k.split('/')[-1] + (' (removed)' if k not in entries else '') for k in changed)}): commit that file", flush=True)
    return [k.split('/')[-1] for k in changed]


def narration_note(video, wavs, given=None):
    """after the tail job (a render writes no tracked file): it says when media.json does not list the narration that is IN the film (given: the sums the job got; the list or a
    file may have changed while it ran), with the command that lists it where the file still holds those bytes (whoever runs that commits media.json).
    It NEVER raises: the paid job's result is fetched by now, and a media.json that cannot be read any more must not cost the records of its films, which are written next."""
    try:
        given = given or {}; unlisted, gone = [], []
        for part, w in zip(('hook', 'body'), wavs):
            w = pathlib.Path(w); now = sha256(w) if w.is_file() else None; got = given.get(part) or now
            if got is None or voice_check.listed_sha(video, w.name) == got: continue
            (unlisted if now == got else gone).append((w, got))
        if unlisted:
            print(f"WARNING: media.json names no sha256 of this narration ({', '.join(w.name for w, _ in unlisted)}), so another machine cannot be sure to get the same file. "
                  f"{voice_check.remedy(video, [w for w, _ in unlisted], 'Run', 'and commit media.json.')}", flush=True)
        for w, got in gone:
            print(f"WARNING: {w} changed while the tail job ran. The film holds {w.name} sha256 {got[:12]}, which media.json does not list, and no command can list bytes that are no longer here: "
                  f"the delivery check will ask for the film again (render again with the narration that is listed).", flush=True)
    except (Exception, SystemExit) as e:
        print(f"WARNING: after the tail job, media.json could not be compared with the narration in the film ({type(e).__name__}: {str(e)[:300]}). The films are in the work folder and their records are written next; "
              f"repair media.json, then run the delivery check (scripts/pre_albert.py), which compares them again.", flush=True)


def master_path(key): return f'hf://datasets/{C.REPO}/tail/{key}/master-1080p.mp4'


def render_step(video, work, hook_wav, body_wav, commit, retry_cmd, prog=lambda note, n: None, proven=None, inputs=None):
    """render_video.py --path cloud, after the chunks: -> {rc, master, records, narration}. records: {film: the sha256 the job gave for it}; narration: the two sums the job was given.
    The render writes its records from these. Anything else STOPS the render with the command that retries IN THE CLOUD; nothing is encoded or checked here."""
    try:
        res = run(video, work, hook_wav, body_wav, commit, prog=prog, proven=proven, inputs=inputs)
        return dict(rc=res['rc'], master=master_path(res['key']), records={n: res['outputs'][n]['sha256'] for n in FILMS}, narration=res['narration'])
    except (Exception, SystemExit) as e:
        sys.exit(f'RENDER: the cloud tail stopped ({type(e).__name__}: {e}). The filmed chunks are kept. Fix the cause, then retry in the cloud: {retry_cmd}')


# ---------- inside the job ----------
def job(folder):
    """spec.json -> the inputs, checked by sha256 -> join -> render_tail.finish -> result.json. The master and the upload copy are uploaded when made; the first version's files in one commit after the checks."""
    from huggingface_hub import HfApi
    import render_tail
    W = pathlib.Path(folder); spec = json.load(open(W / 'spec.json')); key = spec['key']; repo = os.environ['REPO']; api = HfApi(); t0 = time.time(); steps = []
    print(f"TAIL: run {os.environ.get('RUN')}", flush=True)      # tail.log is one path for every job of a key: this line says whose it is

    waits = [0]

    def retry(what, fn, tries=6, wait_limit=True):
        a = 0
        while True:
            try: return fn()
            except Exception as e:
                if wait_limit and limited(e) and waits[0] < JOB_LIMIT_TRIES:      # the hub's commit limit is per hour: a finished encode is not thrown away for it. One budget for the whole job.
                    waits[0] += 1; print(f'retry {what}: the hub refuses commits for now (429); waiting {LIMIT_WAIT_S / 60:.0f} min ({waits[0]} of {JOB_LIMIT_TRIES})', flush=True); time.sleep(LIMIT_WAIT_S); continue
                if a == tries - 1: raise
                a += 1; print('retry', what, a, type(e).__name__, str(e)[:160]); time.sleep(5 * 2 ** (a - 1))

    def get(path): return pathlib.Path(retry(path, lambda: api.hf_hub_download(repo, path, repo_type='dataset', local_dir=str(W / 'dl')), tries=8, wait_limit=False))
    video = W / 'video' / spec['video']; work = W / 'work'; (work / 'chunks').mkdir(parents=True, exist_ok=True)
    now = ['the inputs', time.time()]; beat_s = float(os.environ.get('YS_TAIL_BEAT') or BEAT_S)

    def step(name): now[:] = [name, time.time()]

    def beat():      # P2: no step is silent, the long encodes and uploads included
        while True:
            time.sleep(beat_s)
            mb = mb_written(work)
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
    on_hub = set(retry('the output folder', lambda: [f.path for f in _tree(api, f'tail/{key}')], tries=8, wait_limit=False)); outputs = {}

    def note(name, path):
        outputs[name] = dict(sha256=sha256(path), size=pathlib.Path(path).stat().st_size, **({'frames': media_safe.nframes(path)} if name.endswith('.mp4') else {}))
        steps.append((name, round(time.time() - t0, 1)))

    def have(name):
        if f'tail/{key}/{name}' not in on_hub: return None
        dst = work / name; shutil.copy(get(f'tail/{key}/{name}'), dst); media_safe.stamp(dst); note(name, dst); return dst

    pending = {}      # the files of the first version, held until they are all made: ONE commit (the dataset allows 128 an hour)

    def commit():
        """the held files in one commit; on failure they stay held"""
        from huggingface_hub import CommitOperationAdd
        files = {n: str(p) for n, p in pending.items()}
        if not files: return
        retry(', '.join(files), lambda: api.create_commit(repo_id=repo, repo_type='dataset', commit_message=f'tail {key}: {", ".join(files)}',
                                                          operations=[CommitOperationAdd(path_in_repo=f'tail/{key}/{n}', path_or_fileobj=f) for n, f in files.items()]))
        for n, p in pending.items(): print(f'TAIL: uploaded {n} ({pathlib.Path(p).stat().st_size / 1e6:.0f} MB) at {time.time() - t0:.0f} s')
        pending.clear()

    def made(name, path):
        note(name, path); pending[name] = path
        if name not in FIRST: commit()      # the master and the upload copy go up as soon as they are finished
    def first(rc):
        """the phone copy and the reports are uploaded: say so on the dataset, with the check lines, before the long upload encode"""
        time.sleep(2); log = W / 'tail.log'      # run_tail.py writes the log from this process's output
        doc = dict(key=key, run=os.environ.get('RUN'), video=spec['video'], commit=spec['commit'], rc=rc, outputs=outputs, seconds=round(time.time() - t0, 1),
                   log=log.read_text(errors='replace')[-60000:] if log.exists() else '')
        steps.append(('first version', doc['seconds']))
        (W / 'first.json').write_text(json.dumps(doc)); pending['first.json'] = W / 'first.json'      # held like the others: a failed commit sends it with the next one
        try: commit()
        except Exception as e: print(f'TAIL: the first version could not be uploaded ({type(e).__name__}); it goes up with the upload copy'); return
        print(f"TAIL: first version is on the dataset at {doc['seconds']:.0f} s (verdict exit {rc}); now the upload copy", flush=True)
    try: rc = render_tail.finish(video, work, hook_a, body_a, have=have, made=made, step=step, first=first)
    except BaseException:
        try: commit()      # what was finished is kept for the next run
        except Exception as e: print(f'TAIL: the finished files could not be kept ({type(e).__name__})')
        raise
    step('the result'); commit()      # nothing is claimed in result.json that is not on the dataset
    ffmpeg = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout.split('\n')[0]
    print('TAIL frames: ' + ', '.join(f"{n} {outputs[n]['frames']}" for n in FILMS) + f' | verdict exit {rc} | {time.time() - t0:.0f} s')
    (W / 'result.json').write_text(json.dumps(dict(key=key, run=os.environ.get('RUN'), video=spec['video'], commit=spec['commit'], rc=rc, outputs=outputs, ffmpeg=ffmpeg, steps=steps, seconds=round(time.time() - t0, 1)), indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'job': job(a[1])
    elif len(a) >= 3 and a[0] == 'narration' and all(x.lower().endswith('.wav') for x in a[2:]):      # the files named, as a refusal prints them: these bytes and no other
        v = pathlib.Path(a[1]).resolve(); wavs = [pathlib.Path(os.path.abspath(x)) for x in a[2:]]      # a wrong name, a name twice, a file that is not here: refused by the plan, nothing changed
        if not publish_narration(C.throttled(hub_api()), v, wavs, beside=False): print('media.json already lists these bytes')
    elif len(a) in (2, 3) and a[0] == 'narration':
        v = pathlib.Path(a[1]).resolve(); w = a[2] if len(a) == 3 else None
        if w and not pathlib.Path(w).is_dir(): sys.exit(f'NARRATION: {w} is neither a run folder nor a .wav file: give the folder that holds voice/, or name each wav in full. Nothing was changed.')      # a mistyped file name must not list the video folder's files instead
        found = {part: voice_check.pick_narration(v, w, part, download=False, listing_it=True) for part in ('hook', 'body')}
        wavs = [f for f in found.values() if f]; where = f'{v}/voice' + (f' or {w}/voice' if w else '')
        if not wavs: sys.exit(f'NARRATION: no hook or body wav in {where} (where media.json lists hook_mix.wav for this voice, a plain hook.wav does not count)')
        for part, f in found.items():
            if f: continue
            passed = part == 'hook' and any((pathlib.Path(d) / 'voice/hook.wav').is_file() for d in (v, w) if d)
            print(f'narration: hook.wav is in {where} and was passed over, because media.json lists a mix for this voice: if this hook.wav is a new voice with no mix, delete the voice/hook_mix.wav entry and run this again' if passed
                  else f'narration: no {part} wav in {where}: its entry is left as it is', flush=True)
        if not publish_narration(C.throttled(hub_api()), v, wavs): print('media.json already lists these bytes')
    elif len(a) == 2 and a[0] == 'master': print(fetch_master(a[1], hub_api()))
    elif a and a[0] == 'narration': sys.exit('NARRATION: usage: cloud_tail.py narration VIDEO_DIR [WORK]   or   cloud_tail.py narration VIDEO_DIR <hook_mix.wav | hook.wav | body.wav> ... (each wav by its path, nothing else after them). Nothing was changed.')
    else: sys.exit(__doc__)
