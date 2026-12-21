#!/usr/bin/env python3
"""watchdog.py: restart log and memory samples for every heavy step (PILOT_LESSONS 200; R20h, 21 Dec 2026).

  python3 scripts/watchdog.py run STEP -- COMMAND...   run COMMAND as a named step; sample every 5 s into sessions/ledger/restarts.csv
  python3 scripts/watchdog.py check                    compare the boot id and the open steps with the log; print each restart and stopped step
  python3 scripts/watchdog.py sample [STEP]            one line of boot id, uptime and memory now
  python3 scripts/watchdog.py report                   every restart seen, with its last memory reading

Why: the machine restarted four times in one night (21 Dec 2026) and nobody could say what was running or how much memory it held. A restart
is proved by /proc/sys/kernel/random/boot_id changing; the cgroup memory files are not readable here, so memory comes from /proc (MemAvailable,
and the RSS / VmHWM of the step's process tree). The log (sessions/ledger/restarts.csv) is untracked (contract C9): a check never writes a tracked file.
Columns: time_utc, boot_id, uptime_s, step, event (start|sample|end|restart|stopped), pid, mem_available_mb, rss_mb, hwm_mb, note."""
import csv, os, pathlib, subprocess, sys, time, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG = pathlib.Path(os.environ.get('YS_WATCHDOG_LOG') or ROOT / 'sessions/ledger/restarts.csv')
BOOT = pathlib.Path(os.environ.get('YS_BOOT_ID_FILE') or '/proc/sys/kernel/random/boot_id')
COLS = ['time_utc', 'boot_id', 'uptime_s', 'step', 'event', 'pid', 'mem_available_mb', 'rss_mb', 'hwm_mb', 'note']


def boot_id(): return BOOT.read_text().strip() if BOOT.exists() else 'unknown'


def uptime():
    try: return int(float(open('/proc/uptime').read().split()[0]))
    except OSError: return 0


def mem_available_mb():
    try:
        for l in open('/proc/meminfo'):
            if l.startswith('MemAvailable:'): return int(l.split()[1]) // 1024
    except OSError: pass
    return -1


def children(pid):
    """pid and every descendant (from /proc/*/stat parent ids)."""
    kids = {}
    for d in os.listdir('/proc'):
        if d.isdigit():
            try: kids.setdefault(int(open(f'/proc/{d}/stat').read().rsplit(')', 1)[1].split()[1]), []).append(int(d))
            except (OSError, IndexError, ValueError): pass
    out, todo = [], [pid]
    while todo:
        p = todo.pop(); out.append(p); todo += kids.get(p, [])
    return out


def tree_mem_mb(pid):
    """-> (total RSS MB, summed VmHWM MB) of the process tree."""
    rss = hwm = 0
    for p in children(pid):
        try:
            for l in open(f'/proc/{p}/status'):
                if l.startswith('VmRSS:'): rss += int(l.split()[1])
                elif l.startswith('VmHWM:'): hwm += int(l.split()[1])
        except OSError: pass
    return rss // 1024, hwm // 1024


def alive(pid):
    try:
        os.kill(int(pid), 0)
        return not open(f'/proc/{int(pid)}/stat').read().rsplit(')', 1)[1].split()[0] == 'Z'
    except (OSError, ValueError): return False


def now(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def append(row):
    LOG.parent.mkdir(parents=True, exist_ok=True); new = not LOG.exists()
    with open(LOG, 'a', newline='') as f:
        w = csv.DictWriter(f, COLS); new and w.writeheader(); w.writerow({c: row.get(c, '') for c in COLS})


def rows():
    if not LOG.exists(): return []
    with open(LOG, newline='') as f: return list(csv.DictReader(f))


def log(step, event, pid='', rss='', hwm='', note=''):
    append(dict(time_utc=now(), boot_id=boot_id(), uptime_s=uptime(), step=step, event=event, pid=pid, mem_available_mb=mem_available_mb(), rss_mb=rss, hwm_mb=hwm, note=note))


def open_steps(rs):
    """steps with a start and no end/stopped/restart-closing row after it -> {step: last row}."""
    live = {}
    for r in rs:
        if r['event'] == 'start': live[r['step']] = r
        elif r['event'] in ('end', 'stopped') and r['step'] in live: del live[r['step']]
        elif r['event'] == 'sample' and r['step'] in live: live[r['step']] = dict(live[r['step']], **{k: r[k] for k in ('time_utc', 'boot_id', 'mem_available_mb', 'rss_mb', 'hwm_mb')})
    return live


def check(write=True):
    """-> list of printed lines. A new boot id since the last row = a machine restart; an open step whose pid is gone = a stopped step."""
    rs = rows(); out = []; cur = boot_id()
    last_boot = rs[-1]['boot_id'] if rs else None      # the last row of any kind: a 'restart' row carries the new boot id, so one boot change is logged once (review 7 row 4)
    if rs and last_boot and last_boot != cur:
        last = rs[-1]
        out.append(f"RESTART: boot id changed ({last_boot[:8]} -> {cur[:8]}); last reading {last['time_utc']} step '{last['step']}' MemAvailable {last['mem_available_mb']} MB, step RSS {last['rss_mb'] or '?'} MB")
        write and log(last['step'] or '-', 'restart', note=f"new boot {cur[:8]}; last reading {last['time_utc']} avail {last['mem_available_mb']} MB rss {last['rss_mb'] or '?'}")
        for step, r in open_steps(rs).items():
            out.append(f"STOPPED by the restart: step '{step}' (started {r['time_utc']}); resume with its saved state: python3 scripts/stepstate.py status")
            write and log(step, 'stopped', pid=r['pid'], note='machine restart')
    else:
        for step, r in open_steps(rs).items():
            if r['boot_id'] != cur:      # a step opened on an earlier boot and never closed: a restart stopped it, even when a later row already carries this boot (review 8 row C)
                out.append(f"RESTART: step '{step}' (started {r['time_utc']}, boot {r['boot_id'][:8]}) was stopped by a restart; this boot is {cur[:8]}; last reading avail {r['mem_available_mb']} MB rss {r['rss_mb'] or '?'} MB")
                write and log(step, 'restart', pid=r['pid'], note=f"new boot {cur[:8]}; step started {r['time_utc']} on boot {r['boot_id'][:8]}; avail {r['mem_available_mb']} MB rss {r['rss_mb'] or '?'}")
                write and log(step, 'stopped', pid=r['pid'], note='machine restart')
            elif r['boot_id'] == cur and not alive(r['pid']):
                out.append(f"STOPPED: step '{step}' (pid {r['pid']}) is not running and never logged an end; resume with: python3 scripts/stepstate.py status")
                write and log(step, 'stopped', pid=r['pid'], note='process gone, no end row')
            elif r['boot_id'] == cur: out.append(f"RUNNING: step '{step}' pid {r['pid']} (last reading {r['time_utc']})")
    if not rs: write and log('-', 'sample', note='first log row')
    out.append(f'boot id {cur[:8]} uptime {uptime() // 60} min MemAvailable {mem_available_mb()} MB')
    return out


def run(step, cmd, interval=5.0):
    check()      # first compare with the last row, so a restart since the previous step is recorded before this start row hides it (review 8 row C)
    p = subprocess.Popen(cmd); log(step, 'start', pid=p.pid, note=' '.join(cmd)[:120]); peak = 0
    while p.poll() is None:
        try: p.wait(timeout=interval)
        except subprocess.TimeoutExpired: pass
        rss, hwm = tree_mem_mb(p.pid) if p.poll() is None else (0, 0); peak = max(peak, hwm, rss)
        p.poll() is None and log(step, 'sample', pid=p.pid, rss=rss, hwm=hwm)
    log(step, 'end', pid=p.pid, hwm=peak, note=f'exit {p.returncode}; peak tree RSS {peak} MB')
    return p.returncode


def report():
    rs = [r for r in rows() if r['event'] == 'restart']
    if not rs: print('no restart recorded yet'); return
    for r in rs: print(r['time_utc'], r['note'])


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(0 if a else 2)
    if a[0] == 'run' and '--' in a: sys.exit(run(a[1], a[a.index('--') + 1:]))
    elif a[0] == 'check': print('\n'.join(check()))
    elif a[0] == 'sample': log(a[1] if len(a) > 1 else '-', 'sample'); print(f'boot {boot_id()[:8]} up {uptime()}s avail {mem_available_mb()} MB')
    elif a[0] == 'report': report()
    else: sys.exit(__doc__)
