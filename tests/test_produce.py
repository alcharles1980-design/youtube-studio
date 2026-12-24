"""produce.py, the driver (the driver of the production cloud plan): it starts what is ready, never launches a paid job twice (killed and restarted), obeys the
brakes, and writes a timing row for every stage. No paid job and no network: the launchers are fakes that go through the REAL pipeline/paidjob.py
against a hub that is a file. Each test builds its own scratch repo."""
import json, os, pathlib, shutil, signal, subprocess, sys, tempfile, textwrap, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIDEO = '2026-12-20-fake'

HUB = '''
import fcntl, json, os, pathlib, time, types
F = pathlib.Path(os.environ['FAKE_HUB'])
def _io(change=None):
    with open(str(F) + '.lock', 'a') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        d = json.loads(F.read_text()) if F.exists() else []
        if change: change(d); F.write_text(json.dumps(d))
        return d
def job(r):
    over = time.time() - r['t'] >= float(os.environ.get('FAKE_JOB_S', '1.5'))
    stage = ('ERROR' if r['fail'] else 'COMPLETED') if over else 'RUNNING'
    return types.SimpleNamespace(id=r['id'], labels=r['labels'], status=types.SimpleNamespace(stage=stage), durations=types.SimpleNamespace(running_secs=60), started_at=None, finished_at=None)
class HfApi:
    def list_jobs(self, labels=None): return [job(r) for r in _io() if all(r['labels'].get(k) == v for k, v in (labels or {}).items())]
    def inspect_job(self, job_id): return job(next(r for r in _io() if r['id'] == job_id))
    def cancel_job(self, job_id): pass
    def run(self, labels, what):
        flag = F.parent / ('fail_' + what)
        fail = flag.exists()
        if fail: flag.unlink()
        out = {}
        def add(d): out['id'] = 'job%02d' % len(d); d.append(dict(id=out['id'], labels=labels, t=time.time(), fail=fail, what=what))
        _io(add)
        hang = F.parent / 'hang_after_ask'      # the job exists and the caller never hears its id
        if hang.exists(): hang.unlink(); (F.parent / 'asked').write_text(''); time.sleep(60)
        return job(dict(id=out['id'], labels=labels, t=time.time(), fail=False))
'''

LAUNCH = '''
import pathlib, sys, time
ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'pipeline'))
import paidjob, huggingface_hub as H
name, video, inp = sys.argv[1], sys.argv[2], sys.argv[3]
api = H.HfApi(); v = ROOT / 'content' / video; text = (v / inp).read_text(); out = v / (name + '.out')
if out.exists() and out.read_text() == name + ':' + text: sys.exit(0)
rec = paidjob.start(api, kind='image', video=video, key=paidjob.key_of(name, video, text), items=[name], flavor='cpu-basic', price_h=0.01, timeout=600, est=0.001, what=name,
                    create=lambda tag, labels: api.run(labels, name))
while True:
    with paidjob.locked():
        rec = paidjob.refresh(api, paidjob.find(tag=rec['tag']))
    if rec['stage'] in paidjob.TERMINAL: break
    time.sleep(0.2)
if rec['stage'] != 'COMPLETED': sys.exit(1)
out.write_text(name + ':' + text)
with paidjob.locked():
    r = paidjob.find(tag=rec['tag'])
    if r['state'] == 'open': paidjob.done(r)
'''

VOICE = '''
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import paidjob, huggingface_hub as H
a = sys.argv[1:]; api = H.HfApi(); flag = lambda k: a[a.index(k) + 1]
if a[0] == '--fetch':
    into = pathlib.Path(flag('--into')) / 'wav'; into.mkdir(parents=True, exist_ok=True); (into / '000.wav').write_text(a[2])
    with paidjob.locked():
        r = paidjob.find(job_id=a[1])
        if r['state'] == 'open': paidjob.done(r)
else:
    prefix = a[0]; video = pathlib.Path(a[1]).parts[1]
    paidjob.start(api, kind='voice', video=video, key=paidjob.key_of(prefix, (ROOT / a[1]).read_text()), items=[prefix], flavor='cpu-basic', price_h=0.01, timeout=600, est=0.001,
                  what=prefix, block_done=True, create=lambda tag, labels: api.run(labels, prefix))
'''

STATUS = '''# Status: fake
**Now:** testing.
## 1. Research
- [x] research done
## 7. Voice (gate 8)
- [ ] Four takes a line
## 9. Render
- [ ] **Albert watched it in full** (date)
'''


def fake(name, **kw):
    d = dict(id=name, kind='compute', paid=True, jobs=['image'], inputs=[f'{name}.in'], need=[f'{name}.in'], check='outputs', outputs=['{root}/content/{video}/' + name + '.out'],
             cmds=[[sys.executable, 'fake_launch.py', name, '{video}', f'{name}.in']])
    d.update(kw); return d


FAKES = [fake('a'), fake('b'), fake('c', after=['a', 'b'])]


class Repo:
    def __init__(self, stages=FAKES, status=STATUS):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix='produce_')); self.d = d = self.tmp / 'repo'; d.mkdir()
        keep = ('scripts/', 'pipeline/', 'ops/', 'channel/', 'content/_template/', 'content/topics/', 'memory/', '.gitignore')
        ls = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True, check=True).stdout.split('\n')
        for f in ls:
            if f.startswith(keep) and (ROOT / f).is_file(): (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / f, d / f)
        (d / 'sessions').mkdir(); (d / 'evals').mkdir()
        v = d / 'content' / VIDEO; v.mkdir(parents=True); (v / 'status.md').write_text(status)
        for n in ('a', 'b', 'c'): (v / f'{n}.in').write_text(f'input {n}\n')
        (d / 'fake_launch.py').write_text(LAUNCH); (d / 'fakelib').mkdir(); (d / 'fakelib/huggingface_hub.py').write_text(HUB)
        (self.tmp / 'stages.json').write_text(json.dumps(stages))
        self.env = dict(os.environ, PYTHONPATH=str(d / 'fakelib'), FAKE_HUB=str(self.tmp / 'hub.json'), YS_PRODUCE_STAGES=str(self.tmp / 'stages.json'), YS_PRODUCE_AGAIN_S='0.2',
                        YS_STAGETIME_LOG=str(self.tmp / 'times.csv'), YS_STAGETIME_PUSH='off', YS_PAID_JOBS='on', YS_HEAVY_LOCK=str(self.tmp / 'heavy.lock'), FAKE_JOB_S='1.5')
        for args in (['init', '-q'], ['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'fixture']):
            subprocess.run(['git', '-C', str(d), *args], check=True, capture_output=True)

    def cmd(self, *a): return [sys.executable, str(self.d / 'scripts/produce.py'), *a]
    def go(self, *a, **kw):
        try: return subprocess.run(self.cmd(*a), cwd=self.d, env=dict(self.env, **kw), capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired as e:      # say what the driver and its stages were doing
            out = (e.stdout or b'').decode(errors='replace')[-600:]
            logs = ''.join(f'\n--- {f.name}: {f.read_text(errors="replace")[-700:]}' for f in (self.d / '.git/ys_produce' / VIDEO).glob('*.log'))
            raise AssertionError(f'the driver did not end in 120 s:\n{out}{logs}')
    def run(self, *a, **kw): return self.go('run', VIDEO, '--poll', '0.2', *a, **kw)
    def jobs(self): f = self.tmp / 'hub.json'; return json.loads(f.read_text()) if f.exists() else []
    def whats(self): return sorted(j['what'] for j in self.jobs())
    def out(self, n): f = self.d / 'content' / VIDEO / f'{n}.out'; return f.read_text() if f.exists() else None
    def state(self, n):
        f = self.d / '.git/ys_produce' / VIDEO / f'{n}.json'; return json.loads(f.read_text()) if f.exists() else {}
    def times(self):
        import csv
        f = self.tmp / 'times.csv'; return list(csv.DictReader(open(f))) if f.exists() else []
    def drop(self): kill_all(self.d); shutil.rmtree(self.tmp, ignore_errors=True)


def kill_all(d):
    for pid in procs_of(d):
        try: os.kill(pid, signal.SIGKILL)
        except ProcessLookupError: pass


def wait(what, seconds=60):
    end = time.time() + seconds
    while time.time() < end:
        if what(): return True
        time.sleep(0.05)
    return False


def procs_of(d):
    """pids of every process started for this scratch repo (driver, stages, launchers)"""
    out = []
    for p in pathlib.Path('/proc').iterdir():
        if not p.name.isdigit() or int(p.name) == os.getpid(): continue
        try:
            if str(d).encode() in (p / 'cmdline').read_bytes() or os.readlink(p / 'cwd').startswith(str(d)): out.append(int(p.name))
        except OSError: continue
    return out


def kill_three_times(whole_tree):
    r = Repo()
    try:
        for k in range(3):
            p = subprocess.Popen(r.cmd('run', VIDEO, '--poll', '0.2'), cwd=r.d, env=dict(r.env, FAKE_JOB_S='6'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            assert wait(lambda: len(r.jobs()) >= 2), 'the two first jobs were never launched'
            time.sleep(0.4 + k * 0.3)
            if whole_tree:      # the machine's processes all die, as in a restart
                kill_all(r.d)
            else: p.kill()
            p.wait()
        q = r.run(FAKE_JOB_S='6'); assert q.returncode == 0, q.stdout + q.stderr
        assert r.whats() == ['a', 'b', 'c'], f'a job was launched twice: {r.whats()}\n{q.stdout}'
        assert [r.out(n) for n in 'abc'] == [f'{n}:input {n}\n' for n in 'abc']
        rows = [x for x in r.times() if x['kind'] == 'run']
        assert not [x for x in rows if not x['end_utc']], f'a timing row was left open: {rows}'
        if whole_tree: assert 'interrupted' in {x['result'] for x in rows}, rows
    finally: r.drop()


def test_every_process_killed_three_times_launches_nothing_twice(): kill_three_times(True)      # a worker restart: the normal path


def test_driver_killed_three_times_launches_nothing_twice(): kill_three_times(False)


def test_plan_reads_only_and_run_goes_in_order():
    r = Repo()
    try:
        p = r.go('plan', VIDEO)
        assert p.returncode == 0 and 'READY TO START NOW' in p.stdout and 'for a, b' in p.stdout, p.stdout + p.stderr
        assert not r.jobs() and not r.times()
        q = r.run(); assert q.returncode == 0, q.stdout + q.stderr
        assert r.whats() == ['a', 'b', 'c'] and r.out('c') == 'c:input c\n', q.stdout
        assert q.stdout.index('STARTED: b') < q.stdout.index('ENDED: a'), 'a and b did not run side by side:\n' + q.stdout
        rows = [x for x in r.times() if x['kind'] == 'run']
        assert sorted(x['stage'] for x in rows) == ['a', 'b', 'c'] and all(x['result'] == 'done' and x['end_utc'] and x['who'] == 'produce.py' for x in rows), rows
        assert all(float(x['job_min']) >= 1 and float(x['cost_usd']) > 0 for x in rows), rows      # a and b share a job kind here; no two real stages do
        assert r.run().returncode == 0 and len(r.jobs()) == 3, 'a second run launched again'
        s = subprocess.run(['git', '-C', str(r.d), 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True).stdout
        assert not s.strip(), 'the driver changed tracked files: ' + s
    finally: r.drop()


def test_a_failed_job_is_not_sent_again_without_retry():
    r = Repo()
    try:
        (r.tmp / 'fail_a').write_text('')
        q = r.run(); assert q.returncode == 1 and r.whats() == ['a', 'b'] and r.out('c') is None, q.stdout
        q = r.run(); assert q.returncode == 1 and r.whats() == ['a', 'b'] and '--retry a' in q.stdout, q.stdout
        row = [x for x in r.times() if x['stage'] == 'a'][0]; assert row['result'] == 'failed', row
        q = r.run('--retry', 'a'); assert q.returncode == 0 and r.whats() == ['a', 'a', 'b', 'c'], q.stdout + q.stderr
    finally: r.drop()


def test_a_job_that_failed_while_everything_was_dead_is_not_sent_again():
    r = Repo()
    try:
        (r.tmp / 'fail_a').write_text('')
        p = subprocess.Popen(r.cmd('run', VIDEO, '--poll', '0.2'), cwd=r.d, env=dict(r.env, FAKE_JOB_S='4'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert wait(lambda: len(r.jobs()) >= 2); time.sleep(0.5)
        kill_all(r.d)
        p.wait(); time.sleep(4)
        # someone books the ended job (the stall monitor, a reconcile): it is closed as ERROR
        subprocess.run([sys.executable, 'pipeline/paidjob.py', 'reconcile'], cwd=r.d, env=r.env, check=True, capture_output=True)
        q = r.run(FAKE_JOB_S='4'); assert q.returncode == 1 and r.whats().count('a') == 1 and 'ended ERROR' in q.stdout, q.stdout + q.stderr
    finally: r.drop()


def test_a_held_video_is_not_driven():
    r = Repo(status=STATUS.replace('- [ ] **Albert watched', '- [x] **Albert watched'))      # ticked without his words: the engine's STOP
    try:
        q = r.run(); assert q.returncode == 3 and not r.jobs() and 'HELD' in q.stdout, q.stdout + q.stderr
    finally: r.drop()


def test_paid_work_is_not_redone_by_itself():
    r = Repo(stages=[fake('a', redo='ask')])
    try:
        assert r.run().returncode == 0
        (r.d / 'content' / VIDEO / 'a.in').write_text('changed\n')
        q = r.run(); assert q.returncode == 1 and len(r.jobs()) == 1 and 'STALE' not in q.stderr and '--retry a' in q.stdout, q.stdout
        q = r.run('--retry', 'a'); assert q.returncode == 0 and len(r.jobs()) == 2 and r.out('a') == 'a:changed\n', q.stdout
    finally: r.drop()


def test_agent_stages_are_announced_and_timed_and_his_box_is_never_done_for_him():
    r = Repo(stages=[dict(id='body_passages', kind='agent', section='7', has=['Four takes'], owner='voice-producer'), dict(id='his', kind='albert', after=['body_passages'], section='9', has=['watched it'])])
    try:
        before = (r.d / 'content' / VIDEO / 'status.md').read_text()
        q = r.run(); assert f'READY FOR AGENT: body_passages {VIDEO}' in q.stdout and 'HIS BOX' not in q.stdout.split('READY FOR AGENT')[0], q.stdout + q.stderr
        assert (r.d / 'content' / VIDEO / 'status.md').read_text() == before
        assert [x for x in r.times() if x['kind'] == 'ready' and x['stage'] == 'sec:7' and not x['end_utc']], r.times()
        (r.d / 'content' / VIDEO / 'status.md').write_text(before.replace('- [ ] Four', '- [x] Four'))      # the box before his is done: it is said once, and who records it
        q = r.run(); assert f'RECORD OR ASK: his {VIDEO}' in q.stdout and 'record-topic content/<folder> --box opening' in q.stdout and q.stdout.count('RECORD OR ASK') == 1, q.stdout + q.stderr
    finally: r.drop()


def test_body_voice_four_jobs_once_even_when_killed():
    voice = dict(id='body_voice', kind='compute', paid=True, redo='ask', jobs=['voice'], inputs=['voice/body_joined_lines.json'], need=['voice/body_joined_lines.json'], check='takes',
                 cmds=[[sys.executable, 'scripts/produce.py', '_voice', '{video}', '{key8}']])
    r = Repo(stages=[voice])
    try:
        (r.d / 'pipeline/voice/launch_job.py').write_text(VOICE)
        (r.d / 'content' / VIDEO / 'voice').mkdir(); (r.d / 'content' / VIDEO / 'voice/body_joined_lines.json').write_text('[{"text":"x"}]')
        for k in range(3):
            p = subprocess.Popen(r.cmd('run', VIDEO, '--poll', '0.2'), cwd=r.d, env=dict(r.env, FAKE_JOB_S='8'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            assert wait(lambda: len(r.jobs()) >= 1 + k), 'no launch'
            kill_all(r.d)
            p.wait()
        q = r.run(FAKE_JOB_S='2'); assert q.returncode == 0, q.stdout + q.stderr
        assert len(r.jobs()) == 4 and len(set(r.whats())) == 4, r.whats()
        takes = sorted((r.d / 'WORK' / f'produce-{VIDEO}' / 'takes').iterdir()); assert len(takes) == 4, takes
    finally: r.drop()


def test_a_voice_job_whose_id_was_never_heard_is_adopted_not_waited_for():
    voice = dict(id='body_voice', kind='compute', paid=True, redo='ask', jobs=['voice'], inputs=['voice/body_joined_lines.json'], need=['voice/body_joined_lines.json'], check='takes',
                 cmds=[[sys.executable, 'scripts/produce.py', '_voice', '{video}', '{key8}']])
    r = Repo(stages=[voice])
    try:
        (r.d / 'pipeline/voice/launch_job.py').write_text(VOICE)
        (r.d / 'content' / VIDEO / 'voice').mkdir(); (r.d / 'content' / VIDEO / 'voice/body_joined_lines.json').write_text('[{"text":"x"}]')
        (r.tmp / 'hang_after_ask').write_text('')
        p = subprocess.Popen(r.cmd('run', VIDEO, '--poll', '0.2'), cwd=r.d, env=r.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert wait(lambda: (r.tmp / 'asked').exists()), 'no job was asked for'
        kill_all(r.d); p.wait()
        q = r.run(); assert q.returncode == 0 and len(r.jobs()) == 4 and len(set(r.whats())) == 4, q.stdout + q.stderr + str(r.whats())
    finally: r.drop()


def test_local_stages_go_through_the_slot_queue_one_at_a_time():
    stages = [fake('a', paid=False, slot=60), fake('b', paid=False, slot=60), fake('c', paid=False)]
    r = Repo(stages=stages)
    try:
        slot = r.tmp / 'slot.sh'; log = r.tmp / 'slot.log'
        slot.write_text(f'echo "start $SLOT_TIMEOUT $3" >> {log}; "$@"; rc=$?; echo "end $3" >> {log}; exit $rc\n')
        q = r.run(YS_SLOT=str(slot)); assert q.returncode == 0, q.stdout + q.stderr
        lines = log.read_text().split('\n')[:-1]
        assert lines == ['start 60 a', 'end a', 'start 60 b', 'end b'], f'two local stages at once, or the wrong ones queued: {lines}'
    finally: r.drop()


def test_a_stage_whose_process_dies_is_not_restarted_for_ever():
    die = fake('a', paid=False, cmds=[[sys.executable, '-c', 'import os, signal; os.kill(os.getppid(), signal.SIGKILL)']])
    r = Repo(stages=[die])
    try:
        q = r.run(); assert q.returncode == 1 and q.stdout.count('STARTED: a') == 1 and 'without a result' in q.stdout, q.stdout + q.stderr
        assert [x['result'] for x in r.times() if x['stage'] == 'a'] == ['failed'], r.times()
    finally: r.drop()


def test_a_stage_that_ends_while_it_is_being_looked_at_is_done_not_started_again():
    sys.path.insert(0, str(ROOT / 'scripts')); import produce
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='produce_race_')); keep = produce.stages, produce.state_dir, produce.vdir, produce.running
    stage = produce.S('x', 'compute', cmds=[['true']])
    def ends_now(video, sid):      # the stage saves its result and lets go of the lock at the moment the driver asks
        produce.save(video, sid, dict(status='done', key=produce.key_of(video, stage))); return False
    try:
        produce.stages, produce.state_dir, produce.vdir, produce.running = (lambda: [stage]), (lambda v: tmp), (lambda v: tmp), ends_now
        produce.save('v', 'x', dict(status='running', key=produce.key_of('v', stage)))
        got = produce.evaluate('v')['x']; assert got[0] == 'done', got
    finally: produce.stages, produce.state_dir, produce.vdir, produce.running = keep; shutil.rmtree(tmp)


def test_a_damaged_file_fails_its_stage_and_starts_nothing_for_it():
    bad = fake('a', check='plan')
    r = Repo(stages=[bad, fake('b')])
    try:
        (r.d / 'content' / VIDEO / 'visuals').mkdir(); (r.d / 'content' / VIDEO / 'visuals/image_notes.yaml').write_text('images: [unclosed\n')
        q = r.run(); assert q.returncode == 1 and r.whats() == ['b'] and 'cannot be read' in q.stdout and 'Traceback' not in q.stderr, q.stdout + q.stderr
    finally: r.drop()


def test_no_brakes_no_drive_also_for_the_voice_step_called_by_hand():
    r = Repo(status=STATUS.replace('- [ ] **Albert watched', '- [x] **Albert watched'))
    try:
        (r.d / 'pipeline/voice/launch_job.py').write_text(VOICE)
        (r.d / 'content' / VIDEO / 'voice').mkdir(); (r.d / 'content' / VIDEO / 'voice/body_joined_lines.json').write_text('[{"text":"x"}]')
        q = r.go('_voice', VIDEO, 'abcdef12'); assert q.returncode == 1 and not r.jobs() and 'HELD' in q.stdout, q.stdout + q.stderr
        (r.d / 'scripts/engine.py').unlink()      # the check itself cannot run
        q = r.run(); assert q.returncode != 0 and not r.jobs(), q.stdout + q.stderr
    finally: r.drop()


def test_a_paid_stage_whose_record_cannot_be_read_is_never_sent():
    for junk in ('{"status": "fail', '[]', '{}', ''):
        r = Repo(stages=[fake('a')])
        try:
            d = r.d / '.git/ys_produce' / VIDEO; d.mkdir(parents=True); (d / 'a.json').write_text(junk)
            for extra in ((), ('--retry', 'a')):
                q = r.run(*extra); assert q.returncode == 1 and not r.jobs() and 'cannot be read' in q.stdout and 'paidjob.py status' in q.stdout, (junk, extra, q.stdout, q.stderr)
            assert (d / 'a.json').read_text() == junk, 'the damaged record was written over'
            (d / 'a.json').unlink(); q = r.run(); assert q.returncode == 0 and r.whats() == ['a'], q.stdout + q.stderr
        finally: r.drop()


def test_a_paid_stage_that_gives_no_end_is_stopped_with_what_to_do():
    hang = fake('a', cmds=[[sys.executable, '-c', 'import time; time.sleep(100)']])
    r = Repo(stages=[hang])
    try:
        t = time.time(); q = r.run(YS_STAGE_LIMIT_S='3')
        assert q.returncode == 1 and time.time() - t < 40 and 'gave no end' in q.stdout and 'paidjob.py status' in q.stdout, q.stdout + q.stderr
        assert not [p for p in procs_of(r.d)], 'the hung command is still alive'
    finally: r.drop()


def test_a_second_driver_refuses():
    r = Repo(stages=[fake('a')])
    try:
        p = subprocess.Popen(r.cmd('run', VIDEO, '--poll', '0.2'), cwd=r.d, env=dict(r.env, FAKE_JOB_S='8'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert wait(lambda: len(r.jobs()) >= 1)
        q = r.run(); assert q.returncode == 4 and 'another driver' in q.stdout and len(r.jobs()) == 1, (q.returncode, q.stdout + q.stderr)
        assert p.wait(60) == 0 and r.whats() == ['a']
    finally: r.drop()


def test_only_and_retry_do_not_open_a_held_video():
    r = Repo(status=STATUS.replace('- [ ] **Albert watched', '- [x] **Albert watched'))
    try:
        for extra in (('--only', 'a'), ('--retry', 'a'), ('--only', 'a', '--retry', 'a', '--once')):
            q = r.run(*extra); assert q.returncode == 3 and not r.jobs() and 'STARTED' not in q.stdout, (extra, q.stdout + q.stderr)
    finally: r.drop()


def test_a_voice_round_launched_by_hand_is_not_paid_again():
    voice = dict(id='body_voice', kind='compute', paid=True, redo='ask', jobs=['voice'], inputs=['voice/body_joined_lines.json'], need=['voice/body_joined_lines.json'], check='takes',
                 cmds=[[sys.executable, 'scripts/produce.py', '_voice', '{video}', '{key8}']])
    r = Repo(stages=[voice])
    try:
        (r.d / 'pipeline/voice/launch_job.py').write_text(VOICE)
        (r.d / 'content' / VIDEO / 'voice').mkdir(); (r.d / 'content' / VIDEO / 'voice/body_joined_lines.json').write_text('[{"text":"x"}]')
        subprocess.run([sys.executable, 'pipeline/voice/launch_job.py', 'fake-body-hand', f'content/{VIDEO}/voice/body_joined_lines.json', '--go'], cwd=r.d, env=r.env, check=True)
        q = r.run(); assert q.returncode == 1 and len(r.jobs()) == 1 and 'outside the driver' in q.stdout, q.stdout + q.stderr
        q = r.run('--retry', 'body_voice'); assert q.returncode == 0 and len(r.jobs()) == 5, q.stdout + q.stderr
    finally: r.drop()


def test_the_stage_step_called_by_hand_launches_nothing():
    import fcntl
    for held in (True, False):
        r = Repo(stages=[fake('a')], status=STATUS.replace('- [ ] **Albert watched', '- [x] **Albert watched') if held else STATUS)
        try:
            d = r.d / '.git/ys_produce' / VIDEO; d.mkdir(parents=True)
            (d / 'a.json').write_text(json.dumps(dict(status='running', key='k', started='2026-12-20T00:00:00Z', rid='', cmds=[[sys.executable, 'fake_launch.py', 'a', VIDEO, 'a.in']])))
            owner = os.open(d / 'a.lock', os.O_RDWR | os.O_CREAT); other = os.open(d / 'a.lock', os.O_RDWR)
            if not held: fcntl.flock(owner, fcntl.LOCK_EX)      # the real stage is running; a hand call brings its own descriptor
            q = subprocess.run(r.cmd('_exec', VIDEO, 'a', str(other)), cwd=r.d, env=r.env, pass_fds=[other], capture_output=True, text=True, timeout=60)
            os.close(owner); os.close(other)
            assert q.returncode != 0 and not r.jobs(), (held, q.stdout + q.stderr)
        finally: r.drop()


def test_the_real_stage_list():
    sys.path.insert(0, str(ROOT / 'scripts')); import produce
    ids = [s['id'] for s in produce.STAGES]
    for s in produce.STAGES:
        assert all(a in ids[:ids.index(s['id'])] for a in s['after']), f"{s['id']} waits for a later or unknown stage"
        for c in s['cmds'] or []:
            assert (ROOT / c[1]).is_file(), f'{c[1]} is not in the repo'
            assert not any(w in ' '.join(c[1:]) for w in ('approve.py', 'deliver.py', 'ship.sh', 'publish', '--again', '--approval')), c
        if s['kind'] != 'compute': assert not s['cmds'] and not s['paid'], s['id']
        if s['heavy']: assert s['slot'], f"{s['id']} computes here without a slot"
    tpl = produce.read_boxes('_template')
    for s in produce.STAGES:
        if s['section']: assert produce.stage_boxes(s, tpl), f"{s['id']}: no box of the template's section {s['section']} matches {s['has']}"


if __name__ == '__main__':
    fails = []
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f):
            t = time.time()
            try: f(); print(f'ok {n} ({time.time() - t:.0f} s)', flush=True)
            except AssertionError as e: fails.append(f'{n}: {str(e)[-1500:]}'); print('FAIL', n, flush=True)
    print('\n'.join(fails) if fails else 'produce test: all good'); sys.exit(1 if fails else 0)
