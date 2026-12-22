#!/usr/bin/env python3
"""Run one command in its own temp folder with a size cap, then remove the folder (docs/QUALITY_SYSTEM.md Q12; a test once held 2.9 GB, and a run filled the disk).
run(cmd, limit_s, cap_mb, cwd) -> (returncode | None on a hang | 'cap' when over the cap | 'left' when processes outlived it, output, peak MB). TMPDIR is what is capped: writes to a literal /tmp path are not seen."""
import os, pathlib, shutil, signal, subprocess, tempfile, threading, time, uuid


def size_mb(root):
    total = 0; links = {}; todo = [str(root)]
    while todo:
        try:
            with os.scandir(todo.pop()) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False): todo.append(e.path); continue
                        s = e.stat(follow_symlinks=False)
                    except OSError: continue
                    if s.st_nlink == 1: total += s.st_blocks * 512; continue
                    k = (s.st_dev, s.st_ino); links[k] = links.get(k, 0) + 1
                    if links[k] == s.st_nlink: total += s.st_blocks * 512      # every name is inside: a hard link to a file that lives elsewhere (git clone --local) uses no new disk
        except OSError: continue
    return total / 1e6


def carrying(tag):
    """-> pids of live processes started with `tag` in their environment: every descendant inherits it, also one that started its own session (a zombie has no environment)."""
    needle = f'\0{tag}=1\0'.encode(); found = []
    for d in os.listdir('/proc'):
        if not d.isdigit() or int(d) == os.getpid(): continue
        try: env = open(f'/proc/{d}/environ', 'rb').read()
        except OSError: continue
        if needle in b'\0' + env: found.append(int(d))
    return found


def kill(pr, tag):
    """Stop the command's group and everything carrying its tag (looked for again, for a child forked during the first pass)."""
    try: os.killpg(pr.pid, signal.SIGKILL)
    except ProcessLookupError: pass
    for _ in range(3):
        found = carrying(tag)
        if not found: return
        for pid in found:
            try: os.kill(pid, signal.SIGKILL)
            except ProcessLookupError: pass
        time.sleep(0.05)


def alive_in_group(pgrp):
    """-> a process of this group still runs (a zombie does not count)."""
    for d in os.listdir('/proc'):
        if not d.isdigit(): continue
        try: f = open(f'/proc/{d}/stat').read().rsplit(')', 1)[1].split()
        except (OSError, IndexError): continue
        if int(f[2]) == pgrp and f[0] != 'Z': return True
    return False


def run(cmd, limit_s, cap_mb, cwd=None, poll=1.0, env=None, grace=10.0):
    """'left' = the command ended but something it started was still running (also in a session of its own) after `grace` seconds; it was killed."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='yst-')); peak = 0.0; rc = None; out = bytearray(); pr = None; tag = f'YS_RUN_{uuid.uuid4().hex}'
    try:
        pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=cwd, start_new_session=True, env={**os.environ, **(env or {}), 'TMPDIR': str(tmp), tag: '1'})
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
                if not reader.is_alive() and not alive_in_group(pr.pid) and not carrying(tag): rc = pr.returncode; break
                if time.time() - ended > grace or time.time() >= end: rc = 'left'; break
                time.sleep(min(poll, 0.2))
            elif time.time() >= end: break
        if rc in (None, 'cap', 'left'): kill(pr, tag); pr.wait()
        reader.join(5)      # a grandchild that left the group may still hold the pipe: the thread is a daemon and is left behind
        return rc, bytes(out).decode(errors='replace'), peak
    finally:
        if pr is not None and pr.poll() is None: kill(pr, tag); pr.wait()
        shutil.rmtree(tmp, ignore_errors=True)
