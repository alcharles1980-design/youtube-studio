#!/usr/bin/env python3
"""Run one command in its own temp folder with a size cap, then remove the folder (docs/QUALITY_SYSTEM.md Q12; a test once held 2.9 GB, and a run filled the disk).
run(cmd, limit_s, cap_mb, cwd) -> (returncode | None on a hang | 'cap' when over the cap, output, peak MB). TMPDIR is what is capped: writes to a literal /tmp path are not seen."""
import os, pathlib, shutil, signal, subprocess, tempfile, time


def size_mb(root):
    total = 0; seen = set(); todo = [str(root)]
    while todo:
        try:
            with os.scandir(todo.pop()) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False): todo.append(e.path); continue
                        s = e.stat(follow_symlinks=False)
                    except OSError: continue
                    if (s.st_dev, s.st_ino) not in seen: seen.add((s.st_dev, s.st_ino)); total += s.st_blocks * 512
        except OSError: continue
    return total / 1e6


def kill(pr):
    try: os.killpg(pr.pid, signal.SIGKILL)
    except ProcessLookupError: pass


def run(cmd, limit_s, cap_mb, cwd=None, poll=1.0):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='yst-')); peak = 0.0; rc = None
    try:
        with tempfile.TemporaryFile() as log:      # a file, not a pipe: a grandchild cannot keep the run open
            pr = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=cwd, start_new_session=True, env={**os.environ, 'TMPDIR': str(tmp)})
            end = time.time() + limit_s
            while True:
                try: pr.wait(timeout=poll); done = True
                except subprocess.TimeoutExpired: done = False
                peak = max(peak, size_mb(tmp))
                if peak > cap_mb: kill(pr); pr.wait(); rc = 'cap'; break
                if done: rc = pr.returncode; break
                if time.time() >= end: kill(pr); pr.wait(); break
            log.seek(0); out = log.read()[-20000:].decode(errors='replace')
        return rc, out, peak
    finally: shutil.rmtree(tmp, ignore_errors=True)
