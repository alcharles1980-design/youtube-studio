#!/usr/bin/env python3
"""mem_check.py: the measured peak memory of filming one chunk (PILOT_LESSONS 206; R20i, 21 Dec 2026).

  python3 pipeline/qa/mem_check.py WORK [--para N] [--frames 90] [--shoot PATH]    film frames of one paragraph (default: the one with the most pictures) while sampling the
                                                                                  whole process tree's RSS every 1 s from /proc (the cgroup memory files are not readable here)
Prints peak RSS of the tree, the biggest single process, and MemAvailable before. Writes sessions/ledger/mem_check.json (untracked): chunks.py reads it to size its
film workers (min(2, MemAvailable // peak)). Pass marks (R20i): at most 2.0 GB per film process, at most 5.0 GB for a whole render on the 8 GB machine.
--shoot PATH films with another copy of shoot.py (the old load-all one, to record the figure it replaces)."""
import json, os, pathlib, re, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import watchdog
OUT = ROOT / 'sessions/ledger/mem_check.json'


def heaviest(page):
    h = pathlib.Path(page).read_text()
    beats = json.loads(re.search(r'const BEATS=(\[.*?\]), PARAS=', h, re.S).group(1)); paras = json.loads(re.search(r', PARAS=(\[.*?\]), FACE=', h, re.S).group(1))
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import fingerprint
    n = [len(fingerprint.beat_images(beats, paras, i)) + (len(fingerprint.beat_images(beats, paras, i - 1)) if i else 0) for i in range(len(paras))]
    return max(range(len(paras)), key=lambda i: n[i]), paras, h


def measure(work, para=None, frames=90, shoot=None):
    work = pathlib.Path(work); page = work / 'page.html'; i, paras, h = heaviest(page)
    i = para if para is not None else i; t0 = paras[i]['t0']; a = int(t0 * 30) + 1; tmp = pathlib.Path(tempfile.mkdtemp()) / 'm.mp4'
    avail = watchdog.mem_available_mb()
    p = subprocess.Popen([sys.executable, str(shoot or ROOT / 'pipeline/render/engine/shoot.py'), str(page), str(tmp), '--range', str(a), str(a + frames)], cwd=work)
    peak = big = 0; t = time.time()
    while p.poll() is None:
        tot = 0
        for q in watchdog.children(p.pid):
            try: r = next(int(l.split()[1]) for l in open(f'/proc/{q}/status') if l.startswith('VmRSS:')) // 1024
            except (OSError, StopIteration): r = 0
            tot += r; big = max(big, r)
        peak = max(peak, tot); time.sleep(1)
    res = dict(paragraph=i, frames=frames, seconds=round(time.time() - t, 1), peak_tree_rss_mb=peak, biggest_process_mb=big, mem_available_before_mb=avail, exit=p.returncode,
               shoot=str(shoot or 'engine shoot.py'))
    return res


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    r = measure(a[0], int(flag('--para')) if flag('--para') else None, int(flag('--frames', 90)), flag('--shoot'))
    print(json.dumps(r))
    if r['exit'] == 0 and not flag('--shoot'): OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text(json.dumps(r))
    sys.exit(r['exit'])
