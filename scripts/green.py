#!/usr/bin/env python3
"""Did the tests pass on a commit? The two proofs a review may start on (main chat, 24 Dec 2026; the logic of /home/claude/reviewable.sh):
  (a) the Hugging Face suite passed on a commit with exactly the same tree: WORK/cloud_checks/checks/<sha>/suite/result.json says ok, no faults;
  (b) GitHub's validate-agent-team run on exactly that commit finished green (the newest such run).

  python3 scripts/green.py [commit]      exit 0 = green (says which proof), 1 = no proof, 2 = cannot tell (GitHub could not be read)

The suite result is an untracked file in this work copy: it proves what the last suite here wrote, not that nobody edited it."""
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKFLOW = 'validate-agent-team'


def _run(root, cmd, timeout=60):
    try: r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e: return 127, str(e)
    return r.returncode, r.stdout.strip() if r.returncode == 0 else (r.stderr or r.stdout).strip()


def _tree(root, rev):
    rc, out = _run(root, ['git', 'rev-parse', '-q', '--verify', rev + '^{tree}'])
    return out if rc == 0 else None


def suite_proof(root, sha):
    """-> the commit whose passed Hugging Face suite covers SHA's tree, or None. A result that cannot be read is no proof."""
    tree = _tree(root, sha)
    for f in sorted(pathlib.Path(root).glob('WORK/cloud_checks/checks/*/suite/result.json')):
        c = f.parent.parent.name
        if not tree or _tree(root, c) != tree: continue
        try: r = json.loads(f.read_text())
        except (OSError, ValueError): continue
        if isinstance(r, dict) and r.get('ok') is True and not r.get('faults') and r.get('check') == 'suite': return c
    return None


def github_proof(root, sha):
    """-> (True, run id) | (False, what GitHub says) | (None, why it cannot be told)."""
    repo = os.environ.get('SHIP_REPO', '')
    if not repo:
        rc, url = _run(root, ['git', 'remote', 'get-url', 'origin'])
        repo = re.sub(r'^(git@github\.com:|https://([^@/]*@)?github\.com/)', '', url).removesuffix('.git') if rc == 0 else ''
    rc, out = _run(root, [os.environ.get('GH', 'gh'), 'api', f'repos/{repo}/actions/runs?head_sha={sha}&per_page=100'])
    if rc: return None, f'GitHub could not be read: {out[-200:]}'
    try: runs = [r for r in json.loads(out)['workflow_runs'] if r['name'] == WORKFLOW]
    except (ValueError, KeyError, TypeError): return None, 'GitHub answered with something that cannot be read'
    if not runs: return False, 'no GitHub run'
    last = max(runs, key=lambda r: r.get('created_at') or '')
    if last.get('status') == 'completed' and last.get('conclusion') == 'success': return True, str(last.get('id'))
    return False, f'GitHub run {last.get("id")} is {last.get("status")} {last.get("conclusion")}'


def proof(sha, root=ROOT):
    """-> (True | False | None, words)."""
    c = suite_proof(root, sha)
    if c: return True, f'Hugging Face suite PASS on {c[:8]} (same tree as {sha[:8]})'
    ok, why = github_proof(root, sha)
    if ok: return True, f'GitHub green on {sha[:8]} (run {why})'
    return ok, f'no Hugging Face suite PASS for the tree of {sha[:8]}, and {why}'


if __name__ == '__main__':
    args = sys.argv[1:]
    if len(args) > 1 or (args and args[0].startswith('-')): print(__doc__); sys.exit(2)
    rc, sha = _run(ROOT, ['git', 'rev-parse', '-q', '--verify', (args[0] if args else 'HEAD') + '^{commit}'])
    if rc: print('green: no such commit', file=sys.stderr); sys.exit(2)
    ok, why = proof(sha)
    print(f'green: {why}')
    sys.exit(0 if ok else 2 if ok is None else 1)
