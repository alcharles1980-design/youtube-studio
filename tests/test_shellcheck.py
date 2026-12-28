"""INBOX i046 (28 Dec 2026): every tracked shell script parses (bash -n) and has no shellcheck finding of severity error. Shellcheck is preinstalled on GitHub's ubuntu
runners; where it is not installed the test says so on one line and holds the bash -n half only. Run: python3 tests/test_shellcheck.py"""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent


def scripts():
    out = subprocess.run(['git', 'ls-files', '*.sh', '.githooks'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    return [f for f in out if f.endswith('.sh') or (ROOT / f).read_bytes().startswith((b'#!/bin/bash', b'#!/usr/bin/env bash', b'#!/bin/sh'))]


def problems(paths, sc):
    bad = []
    for f in paths:
        r = subprocess.run(['bash', '-n', str(f)], capture_output=True, text=True)
        if r.returncode: bad.append(f'{f}: {r.stderr.strip()[:200]}')
    if sc:
        r = subprocess.run([sc, '-S', 'error', '-f', 'gcc', *map(str, paths)], capture_output=True, text=True)
        if r.returncode: bad.append((r.stdout + r.stderr).strip()[:1500])
    return bad


if __name__ == '__main__':
    sc = shutil.which('shellcheck'); files = [ROOT / f for f in scripts()]
    assert len(files) >= 20, f'only {len(files)} shell scripts found'
    with tempfile.TemporaryDirectory() as d:      # planted faults: each half must catch its own
        a = pathlib.Path(d, 'a.sh'); a.write_text('#!/bin/bash\nif true; then echo x\n'); assert problems([a], None), 'bash -n missed an open if'
        b = pathlib.Path(d, 'b.sh'); b.write_text('#!/bin/bash\nx=(1 2)\nif [ $x == 1 -a ]; then :; fi\nif [[ 1 -eq 1]]; then :; fi\n')
        if sc: assert problems([b], sc), 'shellcheck missed a planted error'
    bad = problems(files, sc)
    if not sc: print('NOT RUN: shellcheck is not installed here; bash -n only')
    print('\n'.join(bad) if bad else f'shellcheck test: {len(files)} scripts clean'); sys.exit(1 if bad else 0)
