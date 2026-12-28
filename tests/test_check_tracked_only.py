"""The repo check judges what git holds (15 Dec 2026): tracked files plus new files that are NOT ignored. A git-ignored scratch folder or
local script must never fail tests/check_repo.py or tests/test_machinery_deps.py; the same fault in an unignored new folder must.
Builds a scratch clone (tracked files only), puts the work copy's two check files in it, and runs them there. The fast check is run
with --no-tests (the lints, not the test files), so this file stays well under 3 minutes and does not call itself.
Run: python3 tests/test_check_tracked_only.py"""
import pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BAD_NOTE = '# Handoff 3 (15 Dec 2026)\n1. **Done**\n2. **Checks run**\n3. **Open doubts**\n'
fails = []


def run(cwd, *cmd):
    r = subprocess.run([sys.executable, *cmd], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)


with tempfile.TemporaryDirectory() as tmp:
    clone = pathlib.Path(tmp) / 'repo'
    subprocess.run(['git', 'clone', '-q', str(ROOT), str(clone)], check=True, capture_output=True)
    for f in ('tests/check_repo.py', 'tests/test_machinery_deps.py'):       # the work copy's version, not the last commit's
        shutil.copy(ROOT / f, clone / f)
    vids = sorted(p for p in (clone / 'content').glob('2*/') if (p / 'status.md').exists())
    # 1. IGNORED faults: scratch folder (bad handoff, placeholder media.json, status.md) and a local script with an unlisted import
    ign = clone / 'content/zz-scratch'
    write(ign / 'handoff/06-scratch.md', BAD_NOTE)
    write(ign / 'media.json', '{"storage": "hf", "repo_id": "x/y", "folder": "<folder>", "files": {}}')
    write(ign / 'status.md', '# scratch\n')
    write(vids[0] / 'voice/trial_x/assemble_joined.py', 'import notarealmodule_xyz\n')
    for pth in ('content/zz-scratch/media.json', str(vids[0].relative_to(clone) / 'voice/trial_x/assemble_joined.py')):      # -q takes ONE path
        if subprocess.run(['git', 'check-ignore', '-q', pth], cwd=clone).returncode != 0: fails.append(f'setup: {pth} is not git-ignored here (.gitignore changed?)')
    rc, out = run(clone, 'tests/check_repo.py', '--fast', '--no-tests')
    if 'tests run (0): none (--no-tests)' not in out: fails.append('with --no-tests the check must not say tests were run:\n' + out[-300:])
    if rc != 0 or 'zz-scratch' in out: fails.append(f'ignored scratch folder / script failed or was named by the repo check (exit {rc}):\n' + out[-800:])
    rc, out = run(clone, 'tests/test_machinery_deps.py')
    if rc != 0: fails.append(f'test_machinery_deps.py failed on an ignored script (exit {rc}):\n' + out[-500:])
    shutil.rmtree(ign)
    # 2. The same faults in an untracked, NOT ignored folder: must fail and name it
    case = clone / 'content/2099-01-01-case'
    write(case / 'handoff/06-case.md', BAD_NOTE)
    write(case / 'media.json', '{"storage": "hf", "repo_id": "x/y", "folder": "<folder>", "files": {}}')
    write(case / 'status.md', '# case\n')
    # NOT under voice/ (content/*/voice/* is ignored, and an ignored script is never judged). The name matters: the guard judges what the tests
    # reach, and it reaches a script by its module name; tests import assemble_joined (the real fault of 15 Dec was a local copy of it).
    write(case / 'tools/assemble_joined.py', 'import notarealmodule_xyz\n')
    rc, out = run(clone, 'tests/check_repo.py', '--fast', '--no-tests')
    if rc == 0 or '2099-01-01-case' not in out: fails.append(f'an untracked, unignored folder with a bad handoff and placeholder was NOT caught (exit {rc}):\n' + out[-500:])
    if 'handoff/06-case.md' not in out or 'placeholder' not in out: fails.append('the repo check did not name both the handoff note and the placeholder in the new folder:\n' + out[-500:])
    # the secret scan reads every held file, whatever its name (25 Dec 2026: a space or a non-ASCII letter in the name hid a key from it)
    key = 'AIza' + 'x' * 35      # made at run time: the shape of a key, and not one
    for nm in ('zz my notes.md', 'zz-caf\u00e9.md'): write(case / nm, key + '\n')
    subprocess.run(['git', 'add', '--', str(case / 'zz my notes.md'), str(case / 'zz-caf\u00e9.md')], cwd=clone, check=True)      # the scan reads TRACKED files
    # a NEW folder whose name holds a space and a non-ASCII letter is held by git like any other (25 Dec 2026: split or quoted, it was never judged)
    odd = clone / 'content/2099-01-02 caf\u00e9'
    write(odd / 'media.json', '{"storage": "hf", "repo_id": "x/y", "folder": "<folder>", "files": {}}')
    rc, out = run(clone, 'tests/check_repo.py', '--fast', '--no-tests')
    if '2099-01-02 caf\u00e9/media.json still has' not in out: fails.append(f'a new folder with a space and a non-ASCII letter in its name was not judged (exit {rc}):\n' + out[-500:])
    shutil.rmtree(odd)
    for nm in ('zz my notes.md', 'zz-caf\u00e9.md'):
        if f'key-shaped string in content/2099-01-01-case/{nm}' not in out: fails.append(f'the secret scan did not read the file {nm!r} (exit {rc}):\n' + out[-500:])
        subprocess.run(['git', 'rm', '-qf', '--', str(case / nm)], cwd=clone, check=True)
        case.mkdir(exist_ok=True)
    rc, out = run(clone, 'tests/test_machinery_deps.py')
    if rc == 0 or 'notarealmodule_xyz' not in out: fails.append(f'test_machinery_deps.py did not catch an unlisted import in an unignored new script (exit {rc}):\n' + out[-500:])

print('\n'.join('FAIL test_check_tracked_only: ' + f for f in fails) if fails else 'tracked-only check: ignored scratch is never read; an unignored new folder is still checked')
sys.exit(1 if fails else 0)
