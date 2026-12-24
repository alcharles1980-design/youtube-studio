"""Fault injection for the guards (a helper, not a test): "any tool failing anywhere means refuse".
Each tool a check calls gets a stand-in on PATH that counts its calls and FAILS (exit 2, nothing on stdout) on call number k. With FAULT_RC=0 in the
fixture's own environment it "succeeds" printing nothing instead. A check is run once per
(tool, k), on a fixture it must refuse and on one it passes untouched; with a fault it must exit non-zero and never print its ok line.
Safety: a guard that does not hold under a fault is weakened code, so a faulted run NEVER runs as root: as root it drops to nobody (own HOME and TMPDIR,
emptied environment, its own copy of the repo) and FAILS, never skips, when it cannot."""
import concurrent.futures, os, pathlib, shutil, subprocess, sys, tempfile
from fast_merge_box import check

TOOLS = ('git', 'grep', 'mktemp', 'sed', 'awk', 'sort', 'sha256sum', 'timeout', 'python3', 'paste', 'wc', 'tr', 'cat', 'head', 'cut', 'jq', 'dirname')
ROOTUSER = os.geteuid() == 0
DROP = ['setpriv', '--reuid=65534', '--regid=65534', '--clear-groups'] if ROOTUSER else []


def shims(d, extra=None):
    """EXTRA = {name: path}: further programs to count and fail (a stub for gh)."""
    d.mkdir()
    for tool in (*TOOLS, *(extra or {})):
        real = (extra or {}).get(tool) or shutil.which(tool)
        if not real: continue
        (d / tool).write_text(f'#!/bin/sh\nn=1; while ! /bin/mkdir "$FAULT_DIR/{tool}.$n" 2>/dev/null; do n=$((n+1)); done\nprintf "%s" "$*" > "$FAULT_DIR/{tool}.$n/argv"\n'
                              f'[ "$FAULT_AT" != "{tool}.$n" ] || {{ : > "$FAULT_DIR/fired"; exit ${{FAULT_RC:-2}}; }}\nexec {real} "$@"\n')
        (d / tool).chmod(0o755)


def give(path):
    """PATH (a case's own folder) belongs to the user the faulted run is."""
    if not ROOTUSER: return
    for p in (path, *path.rglob('*')): os.chown(p, 65534, 65534, follow_symlinks=False)


class Fixture:
    """One repository state (a Box already built) and the command run in it. stdin may be a function of the copy's work folder."""
    def __init__(self, name, box, argv, stdin='', refuse=True, env=None):
        self.name, self.box, self.argv, self.stdin, self.refuse, self.env = name, box, argv, stdin, refuse, env or {}

    def run(self, base, bin_, at):
        case = pathlib.Path(tempfile.mkdtemp(dir=base))
        try:
            shutil.copytree(self.box.td, case / 'box', symlinks=True)
            for n in ('home', 'tmp', 'fault'): (case / n).mkdir()
            (case / 'home/.gitconfig').write_text('[safe]\n\tdirectory = *\n')
            case.chmod(0o755); give(case)
            env = dict(PATH=f'{bin_}:{os.environ["PATH"]}', HOME=str(case / 'home'), TMPDIR=str(case / 'tmp'), FAULT_DIR=str(case / 'fault'), FAULT_AT=at, LANG='C.UTF-8',
                       GIT_CONFIG_GLOBAL=str(case / 'home/.gitconfig'), GIT_CONFIG_NOSYSTEM='1', PYTHONDONTWRITEBYTECODE='1',
                       GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', **self.env)
            r = subprocess.run([*DROP, *self.argv], cwd=case / 'box/w', env=env, input=self.stdin, capture_output=True, text=True, errors='replace', timeout=600)
            calls = {}
            r.fired = (case / 'fault/fired').exists()
            for p in (case / 'fault').iterdir():
                if p.name == 'fired': continue
                tool, n = p.name.rsplit('.', 1)
                calls.setdefault(tool, {})[int(n)] = (p / 'argv').read_text() if (p / 'argv').is_file() else ''
            return r, calls
        finally: shutil.rmtree(case, ignore_errors=True)


def inject(fixtures, ok_line=None, allowed=(), part=(0, 1), extra=None, only=None):
    """Every (tool, call) of every fixture. PART (i, n): every n-th pair from the i-th, so a long list is split over n files with nothing left out. ALLOWED = ((tool, words in its arguments, why a pass is right), ...): the only calls that may fail and still pass."""
    base = pathlib.Path(tempfile.mkdtemp(prefix='fault-')); base.chmod(0o755); bin_ = base / 'bin'; shims(bin_, extra); bin_.chmod(0o755)
    try:
        if ROOTUSER:
            who = subprocess.run([*DROP, 'id', '-u'], capture_output=True, text=True)
            check('the faulted runs are not root', who.returncode == 0 and who.stdout.strip() == '65534', who.stdout + who.stderr)
            if who.returncode or who.stdout.strip() != '65534': return
        used = set()
        for f in fixtures:
            r, calls = f.run(base, bin_, '')
            sound = (r.returncode != 0) == f.refuse
            check(f'{f.name}: with no fault it is {"refused" if f.refuse else "passed"}', sound, f'rc={r.returncode} {r.stdout[-700:]} {r.stderr[-700:]}')
            if not sound: continue
            pairs = [(t, k) for t in sorted(calls) for k in sorted(calls[t]) if only is None or t in only][part[0]::part[1]]
            found = []      # FAULT_FAST=1 (a mutation run): one open pair decides, so no further run is started
            def one(p, f=f, calls=calls):
                t, k = p
                if found and os.environ.get('FAULT_FAST'): return None
                for _again in range(3):      # which call gets number K can differ between runs: a run where the fault never fired proves nothing
                    got, _ = f.run(base, bin_, f'{t}.{k}')
                    if got.fired: break
                said = ok_line is not None and ok_line in got.stdout + got.stderr
                if got.returncode != 0 and not said: return None
                for tool, words, why in allowed:
                    if tool == t and words in calls[t][k] and not f.refuse: used.add((tool, words)); return None
                found.append(p)
                return f'{t} call {k} ({calls[t][k][:90]}): {"" if got.fired else "THE FAULT NEVER FIRED, "}rc={got.returncode} {(got.stdout + got.stderr).strip()[-160:]}'
            cores = len(os.sched_getaffinity(0))      # not cpu_count: a container reports the cores of its host
            with concurrent.futures.ThreadPoolExecutor(max(2, min(4, cores))) as pool: bad = [b for b in pool.map(one, pairs) if b]
            check(f'{f.name}: a failing tool refuses, at each of its {len(pairs)} calls', not bad, f'{len(bad)} fail open:\n    ' + '\n    '.join(bad))
            for b in bad: print('     open: ' + b.replace('\n', ' | '))
            if bad and os.environ.get('FAULT_FAST'): return
    finally: shutil.rmtree(base, ignore_errors=True)
