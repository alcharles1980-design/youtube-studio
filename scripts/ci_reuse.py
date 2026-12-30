#!/usr/bin/env python3
"""May main's run after a merge reuse the change request's green run? (30 Dec 2026, docs/SHIPPING.md)
    python3 scripts/ci_reuse.py            in validate.yml's job "reuse": writes reused=yes|no to $GITHUB_OUTPUT (and prints why)
Measured 11-30 Dec 2026: 170 of 171 merges had the very same tree on main as on the change request's head, and main's run never found
anything that run had not. "yes" needs ALL of these, anything else (an error included) is "no", which runs everything:
  1 a push to main, first attempt ("Re-run all jobs" therefore runs everything);  2 HEAD is GITHUB_SHA, a merge commit of two parents;
  3 HEAD's tree equals the tree of the merged branch head (second parent);
  4 the NEWEST pull_request run of validate.yml for that head, from this repo, completed with success;
  5 that run saved the artifact tested-tree-<HEAD's tree>: the tree its jobs really checked out (GitHub's trial merge) was this one;
  6 every change request that holds that head has base main (another base runs ITS workflow, which could save any record), one is this merge;
  7 the merge changes no workflow and not this file against main before it (HEAD^1): a change to the checks is tested on main again;
  8 main's previous commit is of the same UTC day: the first merge of a day runs everything, which renews the shared apt cache from main
    (a branch reads only its own caches and main's) and runs the date- and history-dependent tests on main."""
import json, os, subprocess, sys

WORKFLOW = '.github/workflows/validate.yml'
NAME = 'tested-tree-'
CHECKS = ('.github/workflows', 'scripts/ci_reuse.py')


class No(Exception):
    pass


def git(*a):
    r = subprocess.run(['git', *a], capture_output=True, text=True, env={**os.environ, 'TZ': 'UTC0'})
    if r.returncode:
        raise No(f'git {" ".join(a[:2])} failed: {r.stderr.strip()[-200:]}')
    return r.stdout.strip()


def gh(path):
    r = subprocess.run(['gh', 'api', path], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise No(f'GitHub could not be asked ({path.split("?")[0]}): {r.stderr.strip()[-200:]}')
    return json.loads(r.stdout)


def whole(answer, key):
    """the list of one page, only when that page is all there is (a cut list is never read as the list)"""
    rows = answer[key]
    if answer['total_count'] > len(rows):
        raise No(f'GitHub holds {answer["total_count"]} {key}, more than one page')
    return rows


def decide(env):
    """-> why the earlier run stands; raises No"""
    if (env.get('GITHUB_EVENT_NAME'), env.get('GITHUB_REF')) != ('push', 'refs/heads/main'):
        raise No('not a push to main')
    if env.get('GITHUB_RUN_ATTEMPT') != '1':
        raise No('a run started again by hand runs everything')
    repo, sha = env.get('GITHUB_REPOSITORY') or '', env.get('GITHUB_SHA') or ''
    if git('rev-parse', 'HEAD') != sha:
        raise No('the checkout is not the pushed commit')
    parents = git('rev-list', '--parents', '-n', '1', 'HEAD').split()[1:]
    if len(parents) != 2:
        raise No(f'HEAD has {len(parents)} parents, not the 2 of a merge')
    head = parents[1]
    tree = git('rev-parse', 'HEAD^{tree}')
    if git('rev-parse', head + '^{tree}') != tree:
        raise No("main's tree differs from the merged branch head")
    if git('diff', '--name-only', parents[0], 'HEAD', '--', *CHECKS):
        raise No('this merge changes the workflows or ci_reuse.py')
    if len({git('log', '-1', '--date=format-local:%Y-%m-%d', '--format=%cd', c) for c in (parents[0], 'HEAD')}) != 1:
        raise No('the first merge of a UTC day runs everything (shared cache, tests that read the date)')
    pulls = gh(f'repos/{repo}/commits/{head}/pulls?per_page=100')
    if not isinstance(pulls, list) or len(pulls) >= 100:
        raise No('the change requests of the head could not be read whole')
    odd = [p['number'] for p in pulls if p['base']['ref'] != 'main']
    if odd:
        raise No(f'change request {odd[0]} holds this head and its base is not main')
    if not any(p.get('merge_commit_sha') == sha and p['head']['sha'] == head for p in pulls):
        raise No('no change request into main was merged as this commit')
    runs = whole(gh(f'repos/{repo}/actions/runs?head_sha={head}&event=pull_request&per_page=100'), 'workflow_runs')
    runs = [r for r in runs if r.get('path') == WORKFLOW]
    if not runs:
        raise No(f'no change-request run for {head[:12]}')
    run = max(runs, key=lambda r: r['id'])
    if (run.get('status'), run.get('conclusion')) != ('completed', 'success'):
        raise No(f'the newest change-request run {run["id"]} is {run.get("status")}/{run.get("conclusion")}')
    if run.get('event') != 'pull_request' or run.get('head_sha') != head or (run.get('head_repository') or {}).get('full_name') != repo:
        raise No(f'run {run["id"]} is not a change-request run of this repo at {head[:12]}')
    saved = whole(gh(f'repos/{repo}/actions/runs/{run["id"]}/artifacts?per_page=100'), 'artifacts')
    if not any(a.get('name') == NAME + tree and a.get('expired') is False for a in saved):
        raise No(f'run {run["id"]} did not record that it tested tree {tree}')
    return f'run {run["id"]} passed on this very tree ({tree})'


def main():
    try:
        why, reused = decide(os.environ), 'yes'
    except No as e:
        why, reused = f'{e}: everything runs', 'no'
    except Exception as e:      # any surprise in an answer is "cannot tell"
        why, reused = f'could not tell ({type(e).__name__}: {str(e)[:200]}): everything runs', 'no'
    print(f'ci_reuse: reused={reused}: {why}')
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a') as f:
            f.write(f'reused={reused}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
