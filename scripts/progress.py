#!/usr/bin/env python3
"""progress.py: PROGRESS.json in a work folder, written by the step that is doing the work (PILOT_LESSONS 212; 21 Dec 2026).

  python3 scripts/progress.py write WORK STEP DONE TOTAL [NOTE] [--pid N]     (render_fg.sh and the pictures pack call this; chunks.py writes it after every film)
  python3 scripts/progress.py show WORK                                       what the file says, read back with its age and whether the writer is alive
Python: progress.write(work, step, done, total, note); progress.read(work) -> dict with state running|stopped|finished.
status_now.py is the only thing that turns these files into a status line: a state is "running" only when the writer's pid is alive AND the boot id is this boot's."""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import watchdog
REGISTRY = pathlib.Path(os.environ.get('YS_WORK_REGISTRY') or pathlib.Path(__file__).resolve().parent.parent / 'sessions/ledger/work_folders.txt')


def write(work, step, done, total, note='', pid=None):
    f = pathlib.Path(work) / 'PROGRESS.json'; f.parent.mkdir(parents=True, exist_ok=True)
    d = dict(step=step, done=done, total=total, note=note, pid=pid or os.getpid(), boot_id=watchdog.boot_id(), time=time.time(), finished=bool(total and done >= total))
    tmp = f.with_name(f'.PROGRESS.{os.getpid()}.tmp'); tmp.write_text(json.dumps(d)); os.replace(tmp, f)
    reg = REGISTRY; reg.parent.mkdir(parents=True, exist_ok=True)      # the registry of work folders: status_now reads every folder that ever wrote progress
    known = reg.read_text().splitlines() if reg.exists() else []
    if str(pathlib.Path(work).resolve()) not in known: reg.open('a').write(str(pathlib.Path(work).resolve()) + '\n')
    return d


def read(work):
    f = pathlib.Path(work) / 'PROGRESS.json'
    if not f.exists(): return None
    try: d = json.loads(f.read_text())
    except ValueError: return None
    d['age_s'] = round(time.time() - d['time'])
    d['state'] = 'finished' if d.get('finished') else 'running' if d['boot_id'] == watchdog.boot_id() and watchdog.alive(d['pid']) else 'stopped'
    return d


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['write'] and len(a) >= 5:
        pid = int(a[a.index('--pid') + 1]) if '--pid' in a else None; rest = [x for x in a[5:] if x != '--pid' and (pid is None or x != str(pid))]
        write(a[1], a[2], float(a[3]), float(a[4]), ' '.join(rest), pid)
    elif a[:1] == ['show'] and len(a) >= 2: print(read(a[1]) or 'no PROGRESS.json')
    else: sys.exit(__doc__)
