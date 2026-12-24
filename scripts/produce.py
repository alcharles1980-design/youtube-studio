#!/usr/bin/env python3
"""produce.py: the driver. It starts every compute stage of one video the moment its inputs exist, and says which agent is needed next (docs/PRODUCE.md).

  python3 scripts/produce.py plan   content/<folder>                 done / ready now / waiting (and for what); starts and writes nothing
  python3 scripts/produce.py status content/<folder>                 the same, with what is running and the last log line of each
  python3 scripts/produce.py run    content/<folder> [--once] [--poll S] [--retry STAGE ...] [--only STAGE ...]
        starts what is ready (in parallel; one heavy job on this machine at a time), waits, starts what that unblocks. --once: start and return.
        Exit 0 nothing failed, 1 a stage failed or needs --retry, 3 the video is held by a brake, 4 another driver runs this video.
        _exec, _voice, _heavy are its insides, not commands: _exec and _voice ask the brakes themselves.

WHAT IT WILL NOT DO: tick a box, write anyone's words, upload or publish, do an agent's work, or pass --again to a launcher.
Every paid stage is the repo's own launcher, so the money guard and launch-once are the launcher's (pipeline/paidjob.py; the film chunks of a
render: pipeline/render/cloud_render.py's own run record in the work folder).
A RESTART IS THE NORMAL PATH (the worker restarts every few hours and takes every process with it): run the same `run` command again. It adopts
what still runs, closes the timing row of what was cut off (result "interrupted", ended at the stage's last log line) and takes it up again.
THIS 2-CPU BOX: a stage that computes here goes through the shared queue /home/claude/slot.sh (YS_SLOT names another; skipped where there is
none), one at a time. A stage that only waits for Hugging Face takes no slot. Do not start the driver itself through slot.sh.
NEVER TWICE, four layers: (1) a stage runs in its own process that holds <stage>.lock for as long as it or the launcher lives, so a killed and
restarted driver adopts it; (2) if that process died too, the same command runs again and the launcher adopts its job by key; (3) a paid job that
FAILED is never sent again without --retry; (4) paid work that was done once is not redone by itself (changed inputs: STALE, ask with --retry).
Records: <common git dir>/ys_produce/<video>/ (shared by every worktree, never tracked). Timing rows: scripts/stagetime.py."""
import argparse, contextlib, fcntl, glob, hashlib, json, os, pathlib, re, signal, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import stagetime

AGAIN = 3            # a launcher's "still running: run the same command again"
TAKES = ('', '2000', '3000', '4000')      # R13: four takes a line, one job each


def py(*a): return [sys.executable, *a]


def git(*a):
    r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


def state_dir(video):
    d = git('rev-parse', '--git-common-dir')
    d = ((ROOT / d).resolve() / 'ys_produce' if d else ROOT / 'WORK/produce_state') / video
    d.mkdir(parents=True, exist_ok=True); return d


def vdir(video): return ROOT / 'content' / video
def work(video): return ROOT / 'WORK' / f'produce-{video}'


# ------------------------------------------------------------------ the stage list
# kind: agent (someone must be started), albert (his box), compute (the driver runs `cmds`). after: stages that must be done.
# section / has / lacks: the boxes of status.md that are this stage (a box counts when its text holds one of `has` and none of `lacks`).
# inputs: files of the video, by content (the stage's key). redo: 'auto' = changed inputs run it again (the launcher only makes what is missing
# or it is free); 'ask' = paid work already done once is never redone without --retry.
def S(id, kind, after=(), section='', has=(), lacks=(), **kw):
    d = dict(id=id, kind=kind, after=list(after), section=section, has=list(has), lacks=list(lacks), inputs=[], need=[], cmds=None, check='', authoritative=False,
             redo='auto', paid=False, heavy=False, limit=3 * 3600, lock=False, slot=0, jobs=[], owner='', outputs=[], ready='')
    d.update(kw); return d


V = '{video}'
STAGES = [
    S('research', 'agent', section='1', lacks=('yes to the topic',), owner='scout / source-researcher'),
    S('topic_word', 'agent', ['research'], '1', ('yes to the topic',), owner="showrunner: his topic message was recorded at the start (approve.py topic-message); now approve.py record-topic --box topic (his 23 Dec 21:30 ET rule); do not ask him"),
    S('outline', 'agent', ['topic_word'], '2', owner='story-editor'),
    S('script', 'agent', ['outline'], '3', owner='scriptwriter'),
    S('script_review', 'agent', ['script'], '4', owner='cold-reviewer, fact-checker and viewer test, at once'),
    S('lines', 'compute', ['script_review'], '5', ('prep_lines.py content',), inputs=['script.md', 'voice/pronounce.json'], need=['script.md'], check='lines', authoritative=True, slot=600,
      cmds=[py('pipeline/voice/prep_lines.py', f'content/{V}/script.md', f'content/{V}/voice/lines.json')]),
    S('hook_voice', 'agent', ['lines'], '4b', ('Hook voiced', 'Hook lines prepared'), owner='voice-producer'),
    S('hook_page', 'agent', ['lines'], '4b', ('hook_page.py',), owner='art-director'),
    S('opening_film', 'compute', ['hook_voice', 'hook_page'], '4b', ('--opening` made',), inputs=['visuals/hook_page.py', 'voice/hook_durs.json', 'voice/hook_sentences.json', 'voice/hook_punch.json'],
      need=['visuals/hook_page.py', 'voice/hook_durs.json'], heavy=True, slot=3600, check='outputs', outputs=['{work}/opening-test.mp4'],
      cmds=[py('pipeline/render/engine/render_video.py', f'content/{V}', '{work}', '--opening')]),
    S('opening_review', 'agent', ['opening_film'], '4b', ('Fresh opening review', 'pre_albert.py', 'Contact sheet'), owner='render-engineer and a fresh reviewer'),
    S('opening_yes', 'albert', ['opening_review'], '4b', ('approved the opening',)),
    S('picture_plan', 'agent', ['opening_yes'], '6', ('Backgrounds drawn',), owner='art-director (visuals/image_notes.yaml)', check='plan'),
    S('pictures_gen', 'compute', ['picture_plan'], '6', ('Backgrounds drawn',), inputs=['visuals/image_notes.yaml'], need=['visuals/image_notes.yaml'], check='pictures', authoritative=True, paid=True, jobs=['image'],
      cmds=[py('pipeline/imagery/media_sync.py', 'fetch', f'content/{V}'), py('pipeline/imagery/gpu_images.py', 'run', f'content/{V}', '--jobs', '6', '--timeout', '700')]),
    S('depth_archive', 'compute', ['picture_plan'], '6', ('Backgrounds drawn',), inputs=['visuals/archive/*.jpg'], need=['visuals/archive/*.jpg'], check='depth', authoritative=True, paid=True, jobs=['depth'],
      cmds=[py('pipeline/imagery/depth_motion.py', 'depth', f'content/{V}')]),
    S('spec', 'agent', ['pictures_gen', 'depth_archive'], '6', ('spec.py and hook_page.py written',), owner='art-director'),
    S('media_push', 'compute', ['spec'], '6', ('Pictures cold review',), inputs=['visuals/image_notes.yaml', 'visuals/spec.py', 'visuals/backgrounds/*.jpg', 'visuals/depth/*.png', 'visuals/archive/*.jpg'],
      need=['visuals/spec.py'], cmds=[py('pipeline/imagery/media_sync.py', 'push', f'content/{V}')]),
    S('pictures_check', 'compute', ['media_push'], '6', ('Pictures cold review',), inputs=['visuals/media_manifest.json', 'visuals/spec.py', 'visuals/image_notes.yaml', 'voice/lines.json', 'script.md'],
      need=['visuals/media_manifest.json'], ready='pushed', paid=True, jobs=['check'], cmds=[py('pipeline/cloud_checks.py', 'pictures', f'content/{V}')]),
    S('pictures_review', 'agent', ['pictures_check'], '6', ('Pictures cold review', 'Seam and hold check'), owner='a fresh pictures reviewer'),
    S('body_passages', 'agent', ['opening_yes', 'lines'], '7', ('Four takes a line',), owner='voice-producer (voice/body_joined_lines.json)', check='passages'),
    S('body_voice', 'compute', ['body_passages'], '7', ('Four takes a line',), inputs=['voice/body_joined_lines.json', 'voice/pronounce.json'], need=['voice/body_joined_lines.json'], paid=True, redo='ask', jobs=['voice'],
      check='takes', cmds=[py('scripts/produce.py', '_voice', V, '{key8}')]),
    S('body_pick', 'compute', ['body_voice'], '7', ('Takes picked together',), inputs=['voice/body_joined_lines.json'], need=['voice/body_joined_lines.json'], heavy=True, lock=True, slot=4 * 3600, check='outputs',
      outputs=['{work}/pick/takes.json'], ready='takes',
      cmds=[py('pipeline/voice/pick_takes.py', f'content/{V}/voice/body_joined_lines.json', '{work}/pick', *['{work}/takes/{prefix%s}' % t for t in TAKES])]),
    S('body_assemble', 'compute', ['body_pick'], '7', ('joined body assembled',), inputs=['voice/body_joined_lines.json', 'voice/lines.json'], need=['voice/lines.json'], heavy=True, slot=1800, check='outputs',
      outputs=['{work}/voice_out/body.wav', '{work}/voice_out/body_sentences.json'], ready='pick',
      cmds=[py('pipeline/voice/assemble_joined.py', 'body', f'content/{V}/voice/body_joined_lines.json', f'content/{V}/voice/lines.json', '{work}/pick/wav', '{work}/voice_out')]),
    S('voice_check', 'agent', ['body_assemble'], '7', ('joined body assembled', 'Listen-back', 'Hook punches', 'Seam and hold'),
      owner="voice-producer (copy {work}/voice_out/body.wav, body_sentences.json, sentences.json into voice/, listen-back, contract_check)"),
    S('render', 'compute', ['pictures_review', 'voice_check'], '9', ('Full render',), inputs=['visuals/spec.py', 'visuals/hook_page.py', 'visuals/media_manifest.json', 'voice/sentences.json', 'voice/hook_durs.json', 'voice/body_sentences.json'],
      need=['visuals/spec.py', 'voice/sentences.json'], ready='pushed', paid=True, redo='ask', heavy=True, slot=4 * 3600, jobs=['tail'], check='outputs',
      outputs=['{work}/upload-1080p.mp4', '{work}/phone-720p.mp4', '{work}/final_check.md'], cmds=[py('pipeline/render/engine/render_video.py', f'content/{V}', '{work}')]),
    S('qa_deliver', 'agent', ['render'], '9', ('Frames spot-checked', 'Final-file check', 'QA report', 'pre_albert.py'), owner='qc-inspector, then the showrunner delivers'),
    S('package', 'agent', ['script_review'], '10', owner='packager and compliance-officer (beside voice and render)'),
]


# whose turn a box of his is comes from the engine's pages, not from a rule here (Albert, 23 Dec 2026 23:21 ET: a topic message runs through the opening)
HIS_BOX = (' | the driver never ticks it. If his topic message was recorded for this video at its start (scripts/approve.py topic-message), the showrunner runs '
           '`approve.py record-topic content/<folder> --box opening` (it takes no words; on main once ops/topic-yes lands); otherwise he is asked')


def stages():
    f = os.environ.get('YS_PRODUCE_STAGES')      # tests only: fake launchers
    if not f: return STAGES
    return [S(d.pop('id'), d.pop('kind'), d.pop('after', ()), d.pop('section', ''), d.pop('has', ()), d.pop('lacks', ()), **d) for d in json.loads(pathlib.Path(f).read_text())]


# ------------------------------------------------------------------ what is true now
def read_boxes(video):
    st = vdir(video) / 'status.md'
    if not st.is_file(): return []
    import engine
    return engine.parse_status(st)[1]


def stage_boxes(s, boxes):
    """the boxes of this stage; Albert's boxes only for his own stages and the topic word"""
    plain = lambda t: t.lower().replace('*', '').replace('`', '')      # "**Albert said yes** to the topic" holds "yes to the topic"
    out = [b for b in boxes if b['label'] == s['section'] and (not s['has'] or any(plain(h) in plain(b['text']) for h in s['has'])) and not any(plain(n) in plain(b['text']) for n in s['lacks'])]
    if not s['has']: out = [b for b in out if not b['albert']]
    return out


def ticked(s, boxes):
    mine = stage_boxes(s, boxes)
    return bool(mine) and all(b['state'] != 'open' for b in mine)


def files(video, patterns):
    out = []
    for p in patterns: out += [pathlib.Path(x) for x in glob.glob(str(vdir(video) / p)) if os.path.isfile(x)]
    return sorted(set(out))


def sha(f): return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()


def key_of(video, s):
    """the stage's inputs by content, and the command it runs"""
    h = hashlib.sha256(json.dumps([s['id'], [c[1:] for c in (s['cmds'] or [])]]).encode())
    for f in files(video, s['inputs']): h.update(f'{f.relative_to(vdir(video))}\0{sha(f)}\0'.encode())
    return h.hexdigest()[:16]


def notes(video):
    """{picture id: fingerprint of what its note asks for}"""
    import yaml
    d = (yaml.safe_load((vdir(video) / 'visuals/image_notes.yaml').read_text()) or {}).get('images', {})
    return {i: hashlib.sha256(json.dumps([v.get('note'), v.get('w'), v.get('h')], sort_keys=True).encode()).hexdigest()[:12] for i, v in d.items()}


def check(video, s, rec):
    """-> (outputs are there and current, why not)"""
    v = vdir(video); c = s['check']
    if c == 'lines':
        f = v / 'voice/lines.json'
        if not f.is_file(): return False, 'voice/lines.json is missing'
        with tempfile.TemporaryDirectory() as t:
            r = subprocess.run(py('pipeline/voice/prep_lines.py', str(v / 'script.md'), t + '/l.json', '--pronounce', str(v / 'voice/pronounce.json')), cwd=ROOT, capture_output=True, text=True)
            if r.returncode: return False, 'prep_lines.py cannot read the script: ' + (r.stderr or r.stdout).strip()[-150:]
            want = [x['text'] for x in json.load(open(t + '/l.json'))]
        return ([x.get('text') for x in json.loads(f.read_text())] == want), 'voice/lines.json is stale against script.md'
    if c in ('pictures', 'plan'):
        if not (v / 'visuals/image_notes.yaml').is_file(): return False, 'visuals/image_notes.yaml is missing'
        want = notes(video)
        if c == 'plan': return bool(want), 'no pictures named yet'
        have = set()
        mf = v / 'visuals/media_manifest.json'
        if mf.is_file(): have = {pathlib.Path(p).stem for p in re.findall(r'[\w./-]+\.jpg', mf.read_text())}
        miss = [i for i in want if not (v / 'visuals/backgrounds' / f'{i}.jpg').is_file() and i not in have]
        return not miss, f'{len(miss)} of {len(want)} pictures are not made'
    if c == 'depth':
        miss = [f.name for f in files(video, ['visuals/archive/*.jpg']) if not (v / 'visuals/depth' / (f.stem + '.png')).is_file()]
        return not miss, f'{len(miss)} archive picture(s) have no depth map'
    if c == 'passages': return (v / 'voice/body_joined_lines.json').is_file(), 'voice/body_joined_lines.json is missing'
    if c == 'takes':
        got = [d for d in glob.glob(str(work(video) / 'takes/*')) if glob.glob(d + '/wav/*.wav')]
        return len(got) >= len(TAKES), f'{len(got)} of {len(TAKES)} take folders are here'
    if c == 'outputs':
        miss = [o for o in s['outputs'] if not pathlib.Path(o.replace('{work}', str(work(video))).replace('{root}', str(ROOT)).replace('{video}', video)).is_file()]
        return not miss, 'missing: ' + ', '.join(pathlib.Path(m).name for m in miss)
    return True, ''


def precondition(video, s):
    """-> '' or what else the stage waits for"""
    if s['ready'] == 'pushed':
        if git('status', '--porcelain', '--', f'content/{video}', 'pipeline'): return 'a commit: content/' + video + ' or pipeline/ has uncommitted changes'
        if not git('branch', '-r', '--contains', 'HEAD'): return 'a push: this commit is not on GitHub yet'
    if s['ready'] == 'takes' and not check(video, dict(s, check='takes'), None)[0]: return f'the takes in {work(video)}/takes (voiced by hand: pick them by hand too)'
    if s['ready'] == 'pick' and not (work(video) / 'pick/wav').is_dir(): return f'{work(video)}/pick/wav (picked by hand: assemble by hand too)'
    return ''


def rec_file(video, sid): return state_dir(video) / f'{sid}.json'


def load(video, sid):
    """-> the stage's record; {} when there is none; {'damaged': why} when there is one that cannot be read. NOT the same thing: see evaluate()"""
    try: d = json.loads(rec_file(video, sid).read_text())
    except FileNotFoundError: return {}
    except (OSError, ValueError) as e: return {'damaged': type(e).__name__}
    return d if isinstance(d, dict) and d.get('status') else {'damaged': 'it has no status'}


def save(video, sid, rec):
    f = rec_file(video, sid); tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp')
    with open(tmp, 'w') as fh: json.dump(rec, fh, indent=1); fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, f)


def take_lock(video, name):
    """-> an open, locked file descriptor, or None when someone holds it"""
    fd = os.open(state_dir(video) / f'{name}.lock', os.O_RDWR | os.O_CREAT, 0o644)
    try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); return fd
    except BlockingIOError: os.close(fd); return None


def running(video, sid):
    fd = take_lock(video, sid)
    if fd is None: return True
    os.close(fd); return False


def paid_records(video, kinds):
    sys.path.insert(0, str(ROOT / 'pipeline')); import paidjob
    return [r for k in kinds for r in paidjob.records(k, video)]


def failed_job_since(video, s, t):
    """a paid job of this stage that ended badly after time t: (run tag, stage) or None"""
    for r in paid_records(video, s['jobs']):
        if r['created'] >= t and r.get('stage') not in (None, 'COMPLETED', 'RUNNING', 'SCHEDULING', 'NEVER_LAUNCHED', 'UNKNOWN') and not r.get('abandoned'): return r['tag'], r['stage']
    return None


def hand_round(video, key):
    """a voice round of these passages under other names than this driver gives them (by hand, or before the driver existed): open or completed, newer than the passages"""
    f = vdir(video) / 'voice/body_joined_lines.json'
    if not f.is_file(): return None
    t = stagetime.stamp(stagetime.datetime.datetime.fromtimestamp(f.stat().st_mtime, stagetime.datetime.timezone.utc))
    ours = {f'{video[11:]}-body-{key[:8]}' + (f's{t}' if t else '') for t in TAKES}
    for r in paid_records(video, ['voice']):
        if r['created'] >= t and str(r['items'][0]) not in ours and (r['state'] == 'open' or r.get('stage') == 'COMPLETED'): return r['tag']
    return None


def limit_of(s):
    """seconds a stage's commands may take in all, the waits for "still running" included, before the driver gives up on them"""
    return float(os.environ.get('YS_STAGE_LIMIT_S') or s['limit'])


def run_bounded(cmd, seconds, **kw):
    """-> exit code, or None when it gave no end in `seconds`: the command and everything it started is killed (the paid job itself runs on, under its own timeout)"""
    p = subprocess.Popen(cmd, start_new_session=True, **kw)
    try: return p.wait(timeout=max(1.0, seconds))
    except subprocess.TimeoutExpired:
        with contextlib.suppress(ProcessLookupError): os.killpg(p.pid, signal.SIGKILL)
        p.wait(); return None


def brakes(video):
    """-> why this video may not be driven ('' when it may): the engine's own check (scripts/engine.py check, the STOPs engine.moves() holds a video on)"""
    try: r = subprocess.run(py('scripts/engine.py', 'check', '--json'), cwd=ROOT, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as e: return f'engine.py check did not run ({type(e).__name__}): nothing is driven without the brakes'
    try: d = json.loads(r.stdout); assert d['exit_code'] != 2
    except (ValueError, KeyError, AssertionError): return f'engine.py check gave no answer (exit {r.returncode}): nothing is driven without the brakes'
    stops = [i for i in d['items'] if i['level'] == 'STOP' and i['video'] in ('', video) and i['code'] != 'wip-limit']      # wip-limit holds new videos, not this one
    return '; '.join(i['message'] for i in stops)


def readable(video, s, f):
    """f(), or None with the reason when a file it reads is damaged: that stage fails, the others go on"""
    try: return f(), ''
    except Exception as e: return None, f'a file of this stage cannot be read ({type(e).__name__}: {" ".join(str(e).split())[:160]}): fix it, then run again'


def evaluate(video, retry=()):
    """-> {stage id: (state, why)}. state: done | running | ready | waiting | agent | albert | failed | stale"""
    boxes = read_boxes(video); out = {}
    for s in stages():
        _, bad = readable(video, s, lambda: (key_of(video, s), s['check'] and check(video, s, load(video, s['id']))))
        if bad and not (s['kind'] == 'compute' and running(video, s['id'])): out[s['id']] = ('failed', bad); continue
        sid = s['id']; box = ticked(s, boxes); key = key_of(video, s) if s['kind'] == 'compute' else ''
        live = s['kind'] == 'compute' and running(video, sid)
        rec = load(video, sid)      # AFTER the lock is looked at: a stage saves its result before it lets go, so a free lock means the record is final
        if s['kind'] == 'compute':
            if live: out[sid] = ('running', f"since {rec.get('started', '?')}"); continue
            ok, why_not = check(video, s, rec) if s['check'] else (False, '')
            if s['check'] == 'pictures' and ok and rec.get('notes'):
                moved = [i for i, h in notes(video).items() if rec['notes'].get(i, h) != h]
                if moved: out[sid] = ('failed', f"the notes of {len(moved)} made picture(s) changed ({', '.join(moved[:3])}): delete their jpg to remake them, then --retry {sid}"); continue
            if ok and s['authoritative']: out[sid] = ('done', ''); continue
            same = rec.get('key') == key
            if rec.get('status') == 'done' and same and (ok or not s['check'] or box): out[sid] = ('done', ''); continue
            if box and not (s['authoritative']) and sid not in retry and not (rec.get('status') in ('running', 'failed') and same):
                out[sid] = ('done', 'status.md' + ('; its inputs changed since the driver ran it' if rec and not same else '')); continue
        else:
            if box or (s['check'] in ('plan', 'passages') and check(video, s, rec)[0]): out[sid] = ('done', ''); continue
        waits = [a for a in s['after'] if out.get(a, ('?',))[0] != 'done']
        if s['check'] == 'depth' and not files(video, ['visuals/archive/*.jpg']) and not waits: out[sid] = ('done', 'no archive pictures'); continue
        if waits: out[sid] = ('waiting', 'for ' + ', '.join(waits)); continue
        if s['kind'] == 'agent': out[sid] = ('agent', s['owner'].replace('{work}', str(work(video)))); continue
        if s['kind'] == 'albert': out[sid] = ('albert', '; '.join(b['text'][:80] for b in stage_boxes(s, boxes) if b['state'] == 'open') + HIS_BOX); continue
        miss = [p for p in s['need'] if not files(video, [p])]
        if miss: out[sid] = ('waiting', 'for ' + ', '.join(miss)); continue
        if s['paid'] and rec.get('damaged'):      # fail closed: it may name a job that was paid for. --retry does not open this
            out[sid] = ('failed', f"the record {rec_file(video, sid)} of this paid stage cannot be read ({rec['damaged']}): nothing is sent. Look: python3 pipeline/paidjob.py status (and the Hugging Face jobs); then delete the file"); continue
        if sid not in retry:
            if rec.get('status') == 'failed' and rec.get('key') == key: out[sid] = ('failed', f"{rec.get('why', '')}; fix the cause, then: run content/{video} --retry {sid}"); continue
            if rec.get('status') == 'running' and s['paid']:      # its process died (a restart of the machine): a job that failed meanwhile is not sent again by itself
                bad = failed_job_since(video, s, rec.get('started', ''))
                if bad: out[sid] = ('failed', f'run {bad[0]} ended {bad[1]} while nobody waited; read its log, then --retry {sid}'); continue
            if s['redo'] == 'ask' and rec.get('status') == 'done' and rec.get('key') != key:
                out[sid] = ('stale', f'paid work was done for older inputs; a few lines changed: retake those by hand; all of it again: --retry {sid}'); continue
            if sid == 'body_voice' and rec.get('key') != key and hand_round(video, key): out[sid] = ('failed', f'run {hand_round(video, key)} of this video was voiced outside the driver: fetch and pick it by hand, or --retry {sid} to pay for a new round'); continue
        w = precondition(video, s)
        if w: out[sid] = ('waiting', 'for ' + w); continue
        out[sid] = ('ready', '')
    return out


# ------------------------------------------------------------------ running a stage
def resolve(video, s, key):
    """the stage's commands with the placeholders filled"""
    slug = video[11:]; fill = {'{video}': video, '{work}': str(work(video)), '{root}': str(ROOT), '{key8}': key[:8]}
    kv = load(video, 'body_voice').get('key', key)[:8]
    for t in TAKES: fill['{prefix%s}' % t] = f'{slug}-body-{kv}' + (f's{t}' if t else '')
    def one(a):
        for k, v in fill.items(): a = a.replace(k, v)
        return a
    return [[one(a) for a in c] for c in s['cmds']]


def start_stage(video, s, retry=False):
    """-> the Popen of the stage's own process, or None when it is running already. The lock is taken here and inherited: it is never free while the stage lives."""
    sid = s['id']; fd = take_lock(video, sid)
    if fd is None: return None
    try:
        rec = load(video, sid); key = key_of(video, s)
        rec = dict(key=key, status='running', started=stagetime.stamp(stagetime.now()), cmds=resolve(video, s, key), retry=retry, notes=rec.get('notes'))
        rec['rid'] = stagetime.start(sid, video, path='cloud' if s['paid'] else 'local', who='produce.py')
        save(video, sid, rec)
        log = state_dir(video) / f'{sid}.log'
        with open(log, 'ab') as fh:
            fh.write(f"\n=== {rec['started']} {sid} key {key}{' (retry)' if retry else ''}\n".encode()); fh.flush()
            return subprocess.Popen(py(str(pathlib.Path(__file__).resolve()), '_exec', video, sid, str(fd)), cwd=ROOT, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
                                    start_new_session=True, pass_fds=[fd])
    finally: os.close(fd)


def money_of(video, s, since):
    """-> (job minutes, dollars) of this stage's paid work since `since`, when the records know them"""
    if not s['paid']: return None, None
    if s['id'] == 'render':      # the film chunks are not paidjob records: the ledger holds both (one counting rule: pipeline/qa/spend.py)
        sys.path.insert(0, str(ROOT / 'pipeline/qa')); import csv, spend
        f = ROOT / 'sessions/costs.csv'
        rs = [r for r in csv.DictReader(open(f)) if r['utc'] >= since] if f.exists() else []
        mins = [float(m.group(1)) for r in rs if video in r['what'] and r['actual_usd'] for m in [re.search(r'([\d.]+) min', r['what'])] if m]
        return (round(sum(mins), 2) if mins else None), (spend.spend(video=video, rows=rs) or None)
    rs = [r for r in paid_records(video, s['jobs']) if r['created'] >= since and r.get('actual_written')]
    if not rs: return None, None
    return round(sum(r.get('minutes') or 0 for r in rs), 2), round(sum(r.get('actual_usd') or 0 for r in rs), 4)


def not_the_driver(video, sid, rec, fd):
    """'' only for the process `run` started: it has the record of a running stage and the very descriptor that holds the stage's lock"""
    no = '`_exec` is the inside of `run`, not a command: use python3 scripts/produce.py run'
    try:
        if os.fstat(fd).st_ino != (state_dir(video) / f'{sid}.lock').stat().st_ino: return no
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)      # fails when another descriptor holds it
    except OSError: return no
    return '' if rec.get('status') == 'running' and rec.get('cmds') else no


def cmd_exec(video, sid, fd):
    """one stage, in its own process: the commands in order; exit 3 = run the same command again. Holds the lock (fd) and lends it to the launcher."""
    s = next(x for x in stages() if x['id'] == sid); rec = load(video, sid); os.set_inheritable(fd, True)
    why_not = not_the_driver(video, sid, rec, fd) or brakes(video)      # this launches paid work: whoever calls it, the same brakes as `run`
    if why_not:
        print(f'=== {sid}: refused: {why_not}', flush=True)
        if rec.get('status') == 'running' and not not_the_driver(video, sid, rec, fd):      # the driver's own start, held a moment later
            rec.update(status='failed', why=why_not); save(video, sid, rec); stagetime.stop(rec.get('rid'), result='failed', note=why_not[:120])
        return 3
    env = dict(os.environ, YS_HEAVY_WAIT=os.environ.get('YS_HEAVY_WAIT') or '7200', PYTHONUNBUFFERED='1')
    if rec.get('retry'): env['YS_PRODUCE_RETRY'] = '1'
    else: env.pop('YS_PRODUCE_RETRY', None)
    pause = float(os.environ.get('YS_PRODUCE_AGAIN_S') or 60); limit = limit_of(s); give_up = time.time() + limit; rc = 0; why = ''
    work(video).mkdir(parents=True, exist_ok=True)
    slot = os.environ.get('YS_SLOT') or '/home/claude/slot.sh'
    try:
        for cmd in rec['cmds']:
            if s['lock']: cmd = py(str(pathlib.Path(__file__).resolve()), '_heavy', f'produce {sid} {video}', *cmd)      # the lock is taken inside the slot
            if s['slot'] and os.path.isfile(slot): cmd = ['bash', slot, *cmd]; env['SLOT_TIMEOUT'] = str(s['slot'])
            while True:
                print('>', ' '.join(cmd), flush=True)
                rc = run_bounded(cmd, give_up - time.time(), cwd=ROOT, env=env, stdin=subprocess.DEVNULL, pass_fds=[fd])
                if rc != AGAIN or time.time() > give_up: break
                time.sleep(pause)
            if rc is None or rc == AGAIN:
                rc, why = 1, (f'the command of stage {sid} gave no end in {limit:.0f} s and was stopped. A paid job may still be running: python3 pipeline/paidjob.py status. '
                              f'--retry {sid} takes it up again; the launcher adopts a running job, it is not paid twice'); break
            if rc: why = f'the command of stage {sid} exit {rc}'; break
        if not rc and s['check']:
            ok, w = check(video, s, rec)
            if not ok: rc, why = 1, 'the command ended well but ' + w
    except (Exception, SystemExit) as e:
        rc, why = 1, f'{type(e).__name__}: {str(e)[:200]}'
    rec.update(status='failed' if rc else 'done', rc=rc, why=why, ended=stagetime.stamp(stagetime.now()), retry=False)
    if not rc and s['check'] == 'pictures': rec['notes'] = notes(video)
    save(video, sid, rec)
    try:
        mins, usd = money_of(video, s, rec['started'])
        log = state_dir(video) / f'{sid}.log'
        waited = re.findall(r'slot\.sh: waited (\d+)s', log.read_text(errors='replace').split('\n=== ')[-1]) if log.exists() else []
        note = '; '.join(x for x in (f'waited {sum(map(int, waited))} s for a slot' if waited else '', why[:120]) if x)
        stagetime.stop(rec['rid'], result=rec['status'], job_min=mins, cost_usd=usd, note=note or None)
    except (Exception, SystemExit) as e: print('timing row not closed:', e)
    print(f"=== {sid}: {rec['status']} {why}", flush=True)
    return rc


def cmd_voice(video, key8):
    """the four voice jobs of the joined body (R13), with the repo's own launcher: launch what is not out, wait, fetch. Run again: it takes up where it stopped."""
    sys.path.insert(0, str(ROOT / 'pipeline')); import paidjob
    held = brakes(video)      # this launches paid jobs: it asks the brakes itself, whoever calls it
    if held: print(f'HELD by the engine (nothing is launched): {held}'); return 1
    lines = f'content/{video}/voice/body_joined_lines.json'; base = f'{video[11:]}-body-{key8}'; retry = os.environ.get('YS_PRODUCE_RETRY') == '1'
    jobs = [(base + (f's{t}' if t else ''), t) for t in TAKES]
    latest = lambda p: ([r for r in paidjob.records('voice', video) if r['items'] == [p]] or [None])[-1]
    into = lambda p: work(video) / 'takes' / p
    for prefix, seed in jobs:
        r = latest(prefix)
        if r and r['state'] == 'open' and not r.get('job_id'):      # killed while it was asking for the job: find it by its label, or note that it never launched
            from huggingface_hub import HfApi
            r = paidjob.resolve(HfApi(), r)      # stops the stage, with what to do, when a job may exist and none is listed
        if r and (r['state'] == 'open' or r.get('stage') == 'COMPLETED'): print(f"{prefix}: already launched (job {r.get('job_id')})"); continue
        if r and r.get('stage') not in ('NEVER_LAUNCHED',) and not retry: print(f"{prefix}: its job ended {r.get('stage')}: not sent again without --retry"); return 1
        cmd = py('pipeline/voice/launch_job.py', prefix, lines, *(['--seeds', seed] if seed else []), '--status', f'content/{video}/status.md', '--go')
        if subprocess.run(cmd, cwd=ROOT).returncode: return 1
    subprocess.run(py('pipeline/paidjob.py', 'reconcile'), cwd=ROOT)
    waiting = 0
    for prefix, _ in jobs:
        r = latest(prefix)
        if r is None: print(f'{prefix}: no run record after the launch'); return 1
        if glob.glob(str(into(prefix) / 'wav/*.wav')) and r['state'] == 'closed' and r.get('stage') == 'COMPLETED': continue
        if not r.get('job_id'): print(f'{prefix}: the launch has no job id yet'); waiting += 1; continue
        if r.get('stage') not in paidjob.TERMINAL: waiting += 1; continue
        if r.get('stage') != 'COMPLETED': print(f"{prefix}: job {r['job_id']} ended {r.get('stage')}: read its log"); return 1
        cmd = py('pipeline/voice/launch_job.py', '--fetch', r['job_id'], prefix, '--into', str(into(prefix)), '--video', f'content/{video}')
        if subprocess.run(cmd, cwd=ROOT).returncode or not glob.glob(str(into(prefix) / 'wav/*.wav')): print(f'{prefix}: the takes did not arrive'); return 1
    if waiting: print(f'{waiting} voice job(s) still running'); return AGAIN
    return 0


def cmd_heavy(name, *cmd):
    """the machine's one heavy lock around a command that does not take it itself (pick_takes.py loads a speech model)"""
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import heavylock
    heavylock.acquire(name)
    return subprocess.run(list(cmd), cwd=ROOT).returncode


def close_cut_off(video):
    """a stage that was running when its process died (a restart): close its timing row, ended at the last thing it wrote"""
    for s in stages():
        sid = s['id']; rec = load(video, sid)
        if s['kind'] != 'compute' or rec.get('status') != 'running' or not rec.get('rid') or rec.get('closed'): continue
        fd = take_lock(video, sid)
        if fd is None: continue
        try:
            rec = load(video, sid)
            if rec.get('status') != 'running': continue
            log = state_dir(video) / f'{sid}.log'
            end = stagetime.datetime.datetime.fromtimestamp(log.stat().st_mtime, stagetime.datetime.timezone.utc) if log.exists() else None
            try: stagetime.stop(rec['rid'], result='interrupted', end=end)
            except (Exception, SystemExit) as e: print('timing row not closed:', e)
            rec['closed'] = True; save(video, sid, rec); print(f'CUT OFF earlier: {sid} (taken up again below if its work is not done)', flush=True)
        finally: os.close(fd)


# ------------------------------------------------------------------ the commands
def show(video, ev, held, log=False):
    print(f'{video}')
    if held: print(f'  HELD by the engine (nothing is started): {held}')
    by = lambda *st: [(s, ev[s['id']]) for s in stages() if ev[s['id']][0] in st]
    print('  DONE: ' + (', '.join(s['id'] for s, _ in by('done')) or 'nothing'))
    for title, rows in (('RUNNING', by('running')), ('READY TO START NOW' + (' (held)' if held else ''), by('ready', 'agent')), ('HIS BOX (record it or ask him)', by('albert')),
                        ('FAILED OR NEEDS A DECISION', by('failed', 'stale')), ('WAITING', by('waiting'))):
        if not rows: continue
        print(f'  {title}:')
        for s, (state, why) in rows:
            tag = {'agent': 'agent  ', 'albert': 'Albert ', 'compute': 'compute'}[s['kind']]
            print(f"    {s['id']:<16}{tag}{' (paid)' if s['paid'] else ''}  {why}")
            if log and state in ('running', 'failed'):
                f = state_dir(video) / f"{s['id']}.log"
                last = f.read_text(errors='replace').strip().splitlines()[-1:] if f.exists() else []
                if last: print(f'      log: {last[0][:160]}\n      file: {f}')
    print('  The driver stops before upload and publish: those are Albert\'s.')


def beat(video, action):
    """the stall monitor's step file (scripts/step_beat.py, branch ops/stall-monitor; skipped while that is not here)"""
    try: import step_beat
    except ImportError: return
    name = re.sub(r'[^\w.-]', '-', f'produce-{video}')
    try:
        if action == 'start': step_beat.start(name, 900, unstick=f'python3 scripts/produce.py status content/{video}', work=ROOT / 'WORK')
        elif action == 'beat': step_beat.beat(name, work=ROOT / 'WORK')
        else: step_beat.done(name, work=ROOT / 'WORK')
    except (Exception, SystemExit) as e: print(f'stall beat not written: {e}')


def cmd_run(video, o):
    ids = [s['id'] for s in stages()]
    for x in (o.retry or []) + (o.only or []):
        if x not in ids: sys.exit(f'produce: no stage {x}; stages: {", ".join(ids)}')
    fd = take_lock(video, '_driver')
    if fd is None: print('produce: another driver runs this video; it starts what becomes ready. Look: produce.py status'); return 4
    retry = set(o.retry or []); procs = {}; told = set(); sent = set(); held = ''; beat(video, 'start')
    try:
        while True:
            close_cut_off(video) if not sent else None; stagetime.sync([video])
            held = brakes(video); ev = evaluate(video, retry); started = 0
            busy = {s['id'] for s in stages() if ev[s['id']][0] == 'running'}
            local = lambda s: bool(s['heavy'] or s['slot'])      # one stage computing on this machine at a time
            heavy = any(local(s) and s['id'] in busy for s in stages())
            for s in stages():
                state, why = ev[s['id']]; sid = s['id']
                if held or (o.only and sid not in o.only): continue
                if state == 'agent' and sid not in told:
                    told.add(sid); print(f'READY FOR AGENT: {sid} {video} ({why})', flush=True); stagetime.ready(video, f"sec:{s['section']}")
                if state == 'albert' and sid not in told:
                    told.add(sid); print(f'RECORD OR ASK: {sid} {video} ({why})', flush=True); stagetime.ready(video, f"sec:{s['section']}")
                if state != 'ready' or (local(s) and heavy): continue
                k = (sid, key_of(video, s))
                if k in sent:      # this driver started it and it is ready again: it ended without a result
                    rec = load(video, sid)
                    if rec.get('status') == 'running':
                        rec.update(status='failed', why='its process ended without a result (see the log)'); save(video, sid, rec)
                        try: stagetime.stop(rec['rid'], result='failed', note=rec['why'])
                        except (Exception, SystemExit) as e: print('timing row not closed:', e)
                        print(f'ENDED: {sid} failed {rec["why"]}', flush=True)
                    continue
                sent.add(k)
                p = start_stage(video, s, sid in retry); retry.discard(sid)
                if p: procs[sid] = p; started += 1; heavy = heavy or local(s); busy.add(sid); print(f'STARTED: {sid}', flush=True)
            if o.once: break
            if not started and not busy: break
            time.sleep(o.poll); beat(video, 'beat')
            for sid, p in list(procs.items()):
                if p.poll() is not None:
                    del procs[sid]; r = load(video, sid); print(f"ENDED: {sid} {r.get('status')} {r.get('why', '')}", flush=True)
    finally:
        os.close(fd); beat(video, 'done')
    ev = evaluate(video); print(); show(video, ev, held)
    return 3 if held else 1 if any(st in ('failed', 'stale') for st, _ in ev.values()) else 0


def main(argv):
    if argv[:1] == ['_exec']: return cmd_exec(argv[1], argv[2], int(argv[3]))
    if argv[:1] == ['_voice']: return cmd_voice(argv[1], argv[2])
    if argv[:1] == ['_heavy']: return cmd_heavy(*argv[1:])
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('action', choices=('plan', 'status', 'run')); a.add_argument('video'); a.add_argument('--once', action='store_true')
    a.add_argument('--poll', type=float, default=20); a.add_argument('--retry', nargs='+'); a.add_argument('--only', nargs='+')
    o = a.parse_args(argv); video = pathlib.Path(o.video.rstrip('/')).name
    if not (vdir(video) / 'status.md').is_file(): sys.exit(f'produce: no content/{video}/status.md')
    if o.action == 'run': return cmd_run(video, o)
    show(video, evaluate(video), brakes(video), log=o.action == 'status'); return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
