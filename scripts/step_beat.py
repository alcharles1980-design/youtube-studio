#!/usr/bin/env python3
"""step_beat.py: a long step says it is alive; scripts/stall.py reads it (docs/STALLS.md).

  python3 scripts/step_beat.py start NAME --limit S [--unstick CMD] [--log FILE] [--pid N] [--work DIR]
  python3 scripts/step_beat.py beat  NAME [--work DIR]
  python3 scripts/step_beat.py done  NAME [--work DIR]
  python3 scripts/step_beat.py run   NAME [--kind K] [--limit S] [--total S] [--retries N] [--work DIR] -- COMMAND...

run watches its OWN command: any output is a beat. Silent for the kind's silence_s (or over total_s): the command and everything it started is
stopped, the last line is quoted, exit 124; a kind with retries runs it once more. Kinds and limits: ops/stall_limits.yaml, `run:`.

One file per step: <work>/steps/<NAME>.json {pid, boot_id, started, last_progress, limit_s, unstick, log}. <work> is this checkout's WORK/.
A step is stalled when it has not beaten for limit_s seconds (a growing --log counts as a beat) or its pid is gone and `done` was never said."""
import argparse, contextlib, json, os, pathlib, re, select, signal, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import agents, watchdog


def path(name, work=None):
    if not re.fullmatch(r'[\w.-]+', name): raise SystemExit('a step name is letters, digits, . _ -')
    return pathlib.Path(work or ROOT / 'WORK') / 'steps' / f'{name}.json'


def _write(f, d):
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); tmp.write_text(json.dumps(d)); os.replace(tmp, f)


def start(name, limit_s, unstick='', log='', pid=None, work=None):
    t = time.time()
    _write(path(name, work), dict(name=name, pid=pid or os.getpid(), pstart=agents.pid_start(pid or os.getpid()), boot_id=watchdog.boot_id(), started=t, last_progress=t, limit_s=limit_s,
                                  unstick=unstick, log=str(pathlib.Path(log).resolve()) if log else ''))


def beat(name, work=None):
    f = path(name, work); d = json.loads(f.read_text()); d['last_progress'] = time.time(); _write(f, d)


def done(name, work=None): path(name, work).unlink(missing_ok=True)


def kind_limits(kind):
    import yaml
    table = yaml.safe_load((ROOT / 'ops/stall_limits.yaml').read_text())['run']
    if kind not in table: raise SystemExit(f'--kind {kind}: one of {", ".join(table)}')
    return dict(table[kind])


def _stop(p):
    """the command's whole process group: a grandchild left behind would hold the pipe (and the hang) open"""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try: os.killpg(p.pid, sig)
        except ProcessLookupError: return
        try: p.wait(timeout=5)
        except subprocess.TimeoutExpired: continue
        if sig == signal.SIGTERM: time.sleep(0.2)


def _owner(name, work):
    """-> the step file's pid when that process is still running, else None"""
    try: d = json.loads(path(name, work).read_text()); return d['pid'] if d['boot_id'] == watchdog.boot_id() and watchdog.alive(d['pid']) and d.get('pstart') in (None, '', agents.pid_start(d['pid'])) else None
    except (OSError, ValueError, KeyError, TypeError): return None


def say(data):
    """our own copy of the output must never fail the command: a full disk or a closed pipe drops it. Written past Python's buffer, so nothing is left to fail at exit."""
    try:
        sys.stdout.flush()
        out = getattr(sys.stdout.buffer, 'raw', sys.stdout.buffer)
        view = memoryview(data)
        while view:
            n = out.write(view)
            if not n: return
            view = view[n:]
    except (OSError, ValueError): pass


def book_keeping(fn, warned):
    """the step file is only a report: a full disk or a file someone removed must never stop the work it reports on. One warning."""
    try: fn()
    except Exception as e:
        if not warned: say(f'step_beat: the step file could not be written ({type(e).__name__}); the command goes on\n'.encode())
        warned.append(1)


def watch(name, cmd, silence_s, total_s=0, unstick='', work=None):
    """run cmd once -> (exit code, '' or why it was stopped)"""
    path(name, work)      # a bad name is refused before anything starts
    if _owner(name, work): name = f'{name}.{os.getpid()}'      # another running step has this name: its file is not ours to overwrite or remove
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, env=dict(os.environ, PYTHONUNBUFFERED='1'))
    old = {s: signal.signal(s, lambda n, _: sys.exit(128 + n)) for s in (signal.SIGTERM, signal.SIGHUP) if signal.getsignal(s) != signal.SIG_IGN}      # nohup stays nohup
    t0 = heard = time.time(); beaten = 0; tail = b''; why = ''; warned = []
    try:
        def report(): start(name, silence_s, unstick or f'look at it, then: kill -- -{p.pid}', pid=p.pid, work=work)
        def alive_again():
            if not path(name, work).exists(): report()      # removed by hand: it is still running
            beat(name, work)
        book_keeping(report, warned)
        while True:
            now = time.time()
            if now - heard > silence_s: why = f'SILENT for {silence_s} s'
            elif total_s and now - t0 > total_s: why = f'ran past {total_s} s in all'
            if why: break
            if select.select([p.stdout], [], [], 0.2)[0]:
                got = os.read(p.stdout.fileno(), 65536)      # any bytes count: a progress bar that never ends its line is still alive
                if not got:
                    if p.poll() is not None: break
                    time.sleep(0.1); continue
                say(got); tail = (tail + got)[-600:]; heard = time.time()
                if heard - beaten >= 1: book_keeping(alive_again, warned); beaten = heard
            elif p.poll() is not None: break      # ended; something it left behind may still hold the pipe
    finally:
        if why or p.poll() is None: _stop(p)
        for s, h in old.items(): signal.signal(s, h)
        with contextlib.suppress(OSError): done(name, work)      # ended, well or badly: not stalled
    if why:
        last = tail.decode(errors='replace').replace('\r', '\n').strip().splitlines()
        return 124, f'{why} at: {last[-1][:200] if last else "(no output at all)"}'
    return p.wait(), ''


def run(name, cmd, silence_s, total_s=0, retries=0, unstick='', work=None):
    for attempt in range(retries + 1):
        rc, why = watch(name, cmd, silence_s, total_s, unstick, work)
        if not why: return rc
        say(f'step_beat: {name} stopped: {why}{" -- running it once more" if attempt < retries else ""}\n'.encode())
    return rc


def main(argv):
    cmd = []
    if '--' in argv: i = argv.index('--'); argv, cmd = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=('start', 'beat', 'done', 'run')); ap.add_argument('name')
    ap.add_argument('--limit', type=int, default=0); ap.add_argument('--unstick', default=''); ap.add_argument('--log', default='')
    ap.add_argument('--pid', type=int); ap.add_argument('--work'); ap.add_argument('--kind', default='default')
    ap.add_argument('--total', type=int); ap.add_argument('--retries', type=int)
    o = ap.parse_args(argv)
    if o.action == 'start':
        if o.limit <= 0: ap.error('--limit SECONDS is needed')
        start(o.name, o.limit, o.unstick, o.log, o.pid or os.getppid(), o.work)      # the calling shell, not this short process
    elif o.action == 'beat': beat(o.name, o.work)
    elif o.action == 'done': done(o.name, o.work)
    else:
        if not cmd: ap.error('run needs  -- COMMAND')
        k = kind_limits(o.kind)
        return run(o.name, cmd, o.limit or k['silence_s'], k['total_s'] if o.total is None else o.total, k['retries'] if o.retries is None else o.retries, o.unstick, o.work)
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
