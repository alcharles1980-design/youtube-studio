"""Pre-push and secret-list refusals that no other test reached (mutation table, 24 Dec 2026). Run: python3 tests/test_prepush_guards.py"""
import os, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails

b = Box(('agents.py', 'merge_main.py'))
(b.w / '.githooks').mkdir()
for f in ('pre-push', 'secret_patterns.sh', 'secret-patterns.txt', 'verify_merges.sh'): shutil.copy(ROOT / '.githooks' / f, b.w / '.githooks' / f)
b.put('.gitignore', '__pycache__/\n'); b.put('tests/test_append_only.py', 'print("append-only ok")\n'); b.save('tools'); b.g('config', 'core.hooksPath', '.githooks')
b.put('code.py', 'a = 2\n'); b.save('sound')
r = sh(b.w, 'git', 'push', '-q', 'origin', 'feat/x'); check('control: a sound push goes', r.returncode == 0, r.stdout + r.stderr)
b.put('tests/test_append_only.py', 'raise SystemExit("a record lost a line")\n'); b.save('lost')
r = sh(b.w, 'git', 'push', '-q', 'origin', 'feat/x')
check('the append-only test failing refuses the push', r.returncode != 0 and 'static checks' in r.stdout + r.stderr, r.stdout + r.stderr)

# a tool that fails inside the hook refuses the push: each call below would otherwise skip a check or check this folder instead
b.put('tests/test_append_only.py', 'print("append-only ok")\n'); b.put('scripts/engine.py', 'pass\n'); b.put('content/v/x.md', 'x\n'); b.save('pages')
for tool, when, what in (('grep', '*"^(content/|ops/)"*', 'the search that decides whether the board is checked'),
                         ('mktemp', '*" -d "*', 'the folder for the clean copy'),
                         ('tr', '*', 'the name of the auto-merge record')):
    d = b.td / f'no-{tool}'; d.mkdir()
    # mktemp: the merge check asks for a folder first (and fails closed by itself); the second request is the hook's clean copy
    fail = f'[ -e {d}/seen ] && exit 2; : > {d}/seen' if tool == 'mktemp' else 'exit 2'
    (d / tool).write_text(f'#!/bin/sh\ncase " $* " in {when}) {fail} ;; esac\nexec {shutil.which(tool)} "$@"\n'); (d / tool).chmod(0o755)
    r = sh(b.w, 'git', 'push', '-q', 'origin', 'feat/x', PATH=f'{d}:' + os.environ['PATH'])
    noted = re.search(r'a tool failed while checking \(([^)]*)\)', r.stdout + r.stderr)      # every tool that failed, one a line
    check(f'pre-push refuses when {tool} fails: {what}', r.returncode != 0 and bool(noted) and tool in noted[1].split(), f'rc={r.returncode} {(r.stdout + r.stderr)[-600:]}')

# the reader used on a folder (the bundle and backup checks): a damaged list is never "nothing found"
(b.td / 'scan').mkdir(); (b.td / 'scan/a.txt').write_text('words\n')
def scan(): return sh(b.w, 'bash', '-c', f'. .githooks/secret_patterns.sh; secret_scan_dir "{b.td}/scan"').returncode
check('control: the folder reader finds nothing in plain words', scan() == 1)
with open(b.w / '.githooks/secret-patterns.txt', 'a') as f: f.write('\n')
check('a damaged pattern list: the folder reader says it could not check', scan() == 2, str(scan()))
b.close()
print(f'\n{len(fails)} failed: {fails}' if fails else '\npre-push guards ok')
sys.exit(1 if fails else 0)
