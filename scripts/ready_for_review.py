#!/usr/bin/env python3
"""Ready for a code review? Run it BEFORE asking for one (30 Dec 2026, INBOX i647: a missing line in a list cost a full review round, twice).

  python3 scripts/ready_for_review.py [--checks-changed "<why>"]     the tree is clean, this commit is on origin, and  ship.sh --preflight-fast  passes on it
  python3 scripts/ready_for_review.py --was <commit>                 was it said of that commit? (reads only; exit 0 yes, 1 no)

Last line "READY FOR REVIEW <branch> <commit>" (exit 0): put it in the review request. Otherwise "NOT READY" and what to fix (exit 1).
The retro is not asked for here: it is written after the review passes (scripts/after_pass.sh). Commit again and the line is stale: run it again.
It stops nothing by itself: after_pass.sh only notes a review that was made without it. The record is <git common dir>/ready_for_review, never committed."""
import datetime, os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def git(*a, root=ROOT):
    return subprocess.run(['git', '-C', str(root), *a], capture_output=True, text=True, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})


def record(root=ROOT):
    d = pathlib.Path(git('rev-parse', '--git-common-dir', root=root).stdout.strip())
    return (d if d.is_absolute() else pathlib.Path(root) / d) / 'ready_for_review'


def was_ready(commit, root=ROOT):
    """True when this script said READY of this very commit. A record that cannot be read is a no, never an error."""
    try: return bool(commit) and any(l.split()[1:2] == [commit] for l in record(root).read_text(errors='replace').splitlines())
    except OSError: return False


def no(why):
    print(f'NOT READY: {why}', file=sys.stderr); return 1


def main(a):
    if a[:1] == ['--was'] and len(a) == 2:
        c = git('rev-parse', '-q', '--verify', a[1] + '^{commit}').stdout.strip()
        yes = was_ready(c); print(('READY FOR REVIEW was said of ' if yes else 'NOT on record as ready: ') + (c or a[1])); return 0 if yes else 1
    if a and not (a[0] == '--checks-changed' and len(a) == 2 and a[1].strip()): print(__doc__); return 0 if a[0] in ('-h', '--help') else 2
    branch, head = git('branch', '--show-current').stdout.strip(), git('rev-parse', 'HEAD').stdout.strip()
    if not branch or branch in ('main', 'master'): return no(f'you are on {branch or "no branch"}')
    st = git('status', '--porcelain')
    if st.returncode: return no('git status failed: ' + st.stderr.strip()[:200])
    left = [l[3:] for l in st.stdout.splitlines() if not l[3:].startswith(('sessions/ledger/', 'sessions/logs/'))]
    if left: return no('not committed: ' + ', '.join(left[:8]))
    there = git('ls-remote', 'origin', f'refs/heads/{branch}')
    if there.returncode: return no('origin could not be asked: ' + there.stderr.strip()[:200])
    if there.stdout.split()[:1] != [head]: return no(f'{head[:8]} is not pushed (git push origin HEAD:refs/heads/{branch})')
    r = subprocess.run(['bash', 'scripts/ship.sh', '--preflight-fast', *a], cwd=ROOT, env={**os.environ, 'SHIP_NO_RETRO_CHECK': '1'})      # its own lines are shown as they come
    if r.returncode: return no('the quick checks failed (above). Fix them all, commit, push, run this again.')
    if git('rev-parse', 'HEAD').stdout.strip() != head or git('status', '--porcelain', '--untracked-files=no').stdout.strip(): return no('the commit or a file changed while the checks ran: run it again')
    with open(record(), 'a') as fh: fh.write(f'{branch} {head} {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%MZ}\n')
    print(f'READY FOR REVIEW {branch} {head}'); return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
