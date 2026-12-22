#!/usr/bin/env python3
"""Run one command in its own temp folder with a size cap, then remove the folder (docs/QUALITY_SYSTEM.md Q12; a test once held 2.9 GB, and a run filled the disk).
run(cmd, limit_s, cap_mb, cwd) -> (returncode | None on a hang | 'cap' when over the cap | 'left' when processes outlived it, output, peak MB). TMPDIR is what is capped: writes to a literal /tmp path are not seen."""
import os, pathlib, shutil, signal, subprocess, tempfile, threading, time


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


def alive_in_group(pgrp):
    """-> a process of this group still runs (a zombie does not count)."""
    for d in os.listdir('/proc'):
        if not d.isdigit(): continue
        try: f = open(f'/proc/{d}/stat').read().rsplit(')', 1)[1].split()
        except (OSError, IndexError): continue
        if int(f[2]) == pgrp and f[0] != 'Z': return True
    return False


def run(cmd, limit_s, cap_mb, cwd=None, poll=1.0, env=None, grace=10.0):
    """'left' = the command ended but something it started was still running (in its group, or holding its output) after `grace` seconds; it was killed."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='yst-')); peak = 0.0; rc = None; out = bytearray()
    try:
        pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=cwd, start_new_session=True, env={**os.environ, **(env or {}), 'TMPDIR': str(tmp)})
        def drain():
            for chunk in iter(lambda: pr.stdout.read1(65536), b''): out.extend(chunk); del out[:-20000]
        reader = threading.Thread(target=drain, daemon=True); reader.start()
        end = time.time() + limit_s; ended = None
        while True:
            try: pr.wait(timeout=poll); ended = ended or time.time()
            except subprocess.TimeoutExpired: pass
            peak = max(peak, size_mb(tmp))
            if peak > cap_mb: rc = 'cap'; break
            if ended:
                if not reader.is_alive() and not alive_in_group(pr.pid): rc = pr.returncode; break
                if time.time() - ended > grace or time.time() >= end: rc = 'left'; break
                time.sleep(min(poll, 0.2))
            elif time.time() >= end: break
        if rc in (None, 'cap', 'left'): kill(pr); pr.wait()
        reader.join(5)      # a grandchild that left the group may still hold the pipe: the thread is a daemon and is left behind
        return rc, bytes(out).decode(errors='replace'), peak
    finally: shutil.rmtree(tmp, ignore_errors=True)
