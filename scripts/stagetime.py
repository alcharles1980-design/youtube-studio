#!/usr/bin/env python3
"""stagetime.py: how long each stage really takes, and estimates from those measurements only (PILOT_LESSONS 201; R20e, 21 Dec 2026).

  python3 scripts/stagetime.py start STAGE VIDEO [--units N] [--path local|cloud]   -> prints a run id
  python3 scripts/stagetime.py stop RUN_ID [--units N]
  python3 scripts/stagetime.py estimate STAGE UNITS [--path local]                  -> "estimate 34 min (from 7 runs)" or "no measurements yet"
  python3 scripts/stagetime.py list [STAGE]

Log: sessions/ledger/stage_times.csv (untracked). Columns: run_id, stage, video, units, start_utc, seconds, machine, path.
estimate = median seconds per unit of the last 10 finished runs of that stage and path x the units asked for; the count of runs is always shown.
With no finished run it says "no measurements yet" and gives no number: a made-up ETA is a flaw (the master checklist, section G)."""
import csv, os, pathlib, statistics, sys, time, datetime, uuid, socket

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG = pathlib.Path(os.environ.get('YS_STAGETIME_LOG') or ROOT / 'sessions/ledger/stage_times.csv')
COLS = ['run_id', 'stage', 'video', 'units', 'start_utc', 'seconds', 'machine', 'path']


def rows():
    if not LOG.exists(): return []
    with open(LOG, newline='') as f: return list(csv.DictReader(f))


def _write(rs):
    LOG.parent.mkdir(parents=True, exist_ok=True); tmp = LOG.with_name(f'.{LOG.name}.{os.getpid()}.tmp')      # write a temp file, flush to disk, then rename (hf_rev5_N6)
    with open(tmp, 'w', newline='') as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); [w.writerow(r) for r in rs]; f.flush(); os.fsync(f.fileno())
    os.replace(tmp, LOG)


def start(stage, video, units=0, path='local'):
    rid = f"{stage}-{int(time.time())}-{uuid.uuid4().hex[:4]}"
    rs = rows(); rs.append(dict(run_id=rid, stage=stage, video=video, units=units, start_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                                seconds='', machine=socket.gethostname(), path=path)); _write(rs); return rid


def stop(rid, units=None):
    rs = rows(); r = next((x for x in rs if x['run_id'] == rid), None)
    if not r: raise SystemExit(f'stagetime: no run {rid}')
    t0 = datetime.datetime.strptime(r['start_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    r['seconds'] = round((datetime.datetime.now(datetime.timezone.utc) - t0).total_seconds(), 1)
    if units is not None: r['units'] = units
    _write(rs); return r['seconds']


def estimate(stage, units, path='local'):
    """-> (seconds or None, runs used, text)."""
    done = [r for r in rows() if r['stage'] == stage and r['path'] == path and r['seconds'] not in ('', None) and float(r['seconds']) > 0 and float(r['units'] or 0) > 0][-10:]
    if not done: return None, 0, f'no measurements yet for {stage} ({path})'
    per = statistics.median(float(r['seconds']) / float(r['units']) for r in done); s = per * float(units)
    return s, len(done), f'estimate {round(s / 60)} min (from {len(done)} run{"s" if len(done) != 1 else ""})'


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not a: sys.exit(__doc__)
    if a[0] == 'start' and len(a) >= 3: print(start(a[1], a[2], float(flag('--units', 0)), flag('--path', 'local')))
    elif a[0] == 'stop' and len(a) >= 2: print(stop(a[1], float(flag('--units')) if flag('--units') else None))
    elif a[0] == 'estimate' and len(a) >= 3: print(estimate(a[1], float(a[2]), flag('--path', 'local'))[2])
    elif a[0] == 'list': [print(r) for r in rows() if len(a) < 2 or r['stage'] == a[1]]
    else: sys.exit(__doc__)
