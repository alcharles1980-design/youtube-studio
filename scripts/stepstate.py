#!/usr/bin/env python3
"""stepstate.py: saved state for long steps, so a restart resumes instead of starting again (PILOT_LESSONS 202; R20d / R20g, 21 Dec 2026).

  python3 scripts/stepstate.py begin WORK STEP [--inputs FINGERPRINT]      create or reopen WORK/.step.json (same step + same inputs keeps its finished parts)
  python3 scripts/stepstate.py done WORK PART                              record one finished sub-part (a chapter, a chunk, a job)
  python3 scripts/stepstate.py resume WORK                                 print the sub-parts already finished (one per line)
  python3 scripts/stepstate.py finish WORK                                 mark the whole step finished
  python3 scripts/stepstate.py status [WORK ...]                           read the state back from the machine: running / stopped / finished

"running" is printed only when the saved pid is alive AND the saved boot id is this boot's. A pid left over from before a restart reads "stopped",
with the resume command: a state is never reported from the file alone (PILOT_LESSONS 200; the master checklist, section G). Python: `from stepstate import State`."""
import json, os, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import watchdog


class State:
    def __init__(self, work, step=None, inputs=''):
        self.f = pathlib.Path(work) / '.step.json'; self.d = {}
        if self.f.exists():
            try: self.d = json.loads(self.f.read_text())
            except ValueError: self.d = {}
        if step is not None:
            if self.d.get('step') != step or self.d.get('inputs') != inputs: self.d = dict(step=step, inputs=inputs, parts=[], finished=False)
            self.d.update(pid=os.getpid(), boot_id=watchdog.boot_id(), updated=time.time(), finished=False); self.save()

    def save(self):
        self.f.parent.mkdir(parents=True, exist_ok=True); tmp = self.f.with_name(f'.step.{os.getpid()}.tmp'); tmp.write_text(json.dumps(self.d, indent=1)); os.replace(tmp, self.f)

    def done(self, part): 
        if str(part) not in self.d['parts']: self.d['parts'].append(str(part)); self.d['updated'] = time.time(); self.save()

    def finished_parts(self): return list(self.d.get('parts', []))
    def finish(self): self.d['finished'] = True; self.save()

    def status(self):
        d = self.d
        if not d: return 'none', 'no saved state'
        if d.get('finished'): return 'finished', f"{d['step']}: finished, {len(d['parts'])} parts"
        if d.get('boot_id') == watchdog.boot_id() and watchdog.alive(d.get('pid', 0)): return 'running', f"{d['step']}: running (pid {d['pid']}), {len(d['parts'])} parts done"
        why = 'the machine restarted since' if d.get('boot_id') != watchdog.boot_id() else f"its process {d.get('pid')} is gone"
        return 'stopped', f"{d['step']}: stopped ({why}); {len(d['parts'])} parts done kept; run the step again, it skips them"


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k, d='': a[a.index(k) + 1] if k in a else d
    if not a: sys.exit(__doc__)
    if a[0] == 'begin' and len(a) >= 3: State(a[1], a[2], flag('--inputs')); print('begun')
    elif a[0] == 'done' and len(a) >= 3: State(a[1]).done(a[2])
    elif a[0] == 'resume' and len(a) >= 2: print('\n'.join(State(a[1]).finished_parts()))
    elif a[0] == 'finish' and len(a) >= 2: State(a[1]).finish()
    elif a[0] == 'status':
        for w in (a[1:] or sorted(str(p.parent) for p in pathlib.Path('/home/claude').glob('*/.step.json'))): print(w, '|', State(w).status()[1])
    else: sys.exit(__doc__)
