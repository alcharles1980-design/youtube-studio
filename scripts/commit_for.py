#!/usr/bin/env python3
"""Commit what an agent WITHOUT A SHELL wrote, under that agent's name (30 Dec 2026, P127: the main chat committed the story-editor's text as itself).

  python3 scripts/commit_for.py <agent> <path> [<path> ...] -m "<message>"

Adds the trailers  "Agent: <agent>"  and  "Committed-by: <AGENT_ID, or the main chat>". Only the paths given are committed, only files that
ops/file_owners.tsv gives that agent, and only for an agent whose card lists no Bash. Every hook still runs."""
import argparse, json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TABLE = 'ops/file_owners.tsv'


def owns(agent, branch):
    """-> the path patterns (whole path) the table gives this agent here."""
    out = []
    for line in (ROOT / TABLE).read_text().splitlines():
        if line.startswith('#') or '\t' not in line: continue
        rx, who = line.split('\t', 1)
        if agent not in who.split(): continue
        if '{reports}' in rx:      # the names review.py gives this agent's own reports, never another reviewer's
            sys.dont_write_bytecode = True; sys.path.insert(0, str(ROOT / 'scripts')); import review
            names = sorted(k['name'] for k in review.KINDS.values() if k['agent'] == agent)
            if not names: continue
            rx = rx.replace('{reports}', '(' + '|'.join(map(re.escape, names)) + ')')
        out.append(rx.replace('{branch}', re.escape(re.sub(r'[/ ]', '-', branch))))
    return out


def only_structure(rel):
    """True when the story-editor's change of a metadata.json touches its `structure` key alone."""
    was = git('show', f'HEAD:{rel}')
    try:
        old, new = json.loads(was.stdout), json.loads((ROOT / rel).read_text())
        return {k: v for k, v in old.items() if k != 'structure'} == {k: v for k, v in new.items() if k != 'structure'}
    except (ValueError, OSError, AttributeError): return False


def die(msg): print(f'commit_for: REFUSED: {msg}', file=sys.stderr); sys.exit(1)


def git(*a): return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)


def has_shell(card):
    tools = re.search(r'(?m)^tools:(.*)$', card.read_text().split('\n---', 1)[0])
    return tools is None or re.search(r'\bBash\b', tools.group(1)) is not None      # no list = every tool


def main(argv):
    ap = argparse.ArgumentParser(prog='commit_for.py', description=__doc__.split('\n')[0])
    ap.add_argument('agent'); ap.add_argument('paths', nargs='+'); ap.add_argument('-m', '--message', required=True); 
    a = ap.parse_args(argv)
    by = os.environ.get('AGENT_ID') or 'the main chat'      # who commits is never taken from an argument
    card = ROOT / '.claude/agents' / f'{a.agent}.md'
    if not re.fullmatch(r'[a-z0-9-]+', a.agent) or not card.is_file(): die(f'no agent card .claude/agents/{a.agent}.md')
    if has_shell(card): die(f'{a.agent} has a shell: it commits its own work, under its own name')
    branch = git('branch', '--show-current').stdout.strip()
    try: mine = owns(a.agent, branch)
    except OSError as e: die(f'{TABLE} cannot be read: {e}')
    if not mine: die(f'{a.agent} has no files in {TABLE}, so nothing can be committed for it')
    if not a.message.strip() or re.search(r'(?im)^(agent|committed-by)\s*:', a.message) or not re.fullmatch(r'[A-Za-z0-9._ -]+', by): die('give a message without its own Agent: or Committed-by: lines (AGENT_ID is one plain word)')
    paths = []
    for p in a.paths:
        f = (pathlib.Path.cwd() / p).resolve()
        rel = f.relative_to(ROOT).as_posix() if f.is_relative_to(ROOT) else p
        if not any(re.fullmatch(rx, rel) for rx in mine): die(f'{rel} is not a file {a.agent} owns here. Its patterns ({TABLE}): {"  ".join(mine)}')
        if not (ROOT / rel).is_file(): die(f'{rel} is not a file on disk: an agent without a shell cannot delete one')
        st = git('status', '--porcelain', '--untracked-files=all', '--', rel).stdout
        if not st.strip(): die(f'{rel} has no change to commit')
        if '/audits/' in rel and git('cat-file', '-e', f'HEAD:{rel}').returncode == 0: die(f'{rel} is a report already committed: a reviewer writes a new one, never over an old one')
        if a.agent == 'story-editor' and rel.endswith('/metadata.json') and not only_structure(rel): die(f'{rel}: the story-editor fills only "structure" there; other keys changed (the packager owns the file)')
        paths.append(rel)
    if git('add', '--', *paths).returncode: die('git add failed')
    r = git('commit', '-q', '-m', f'{a.message.strip()}\n\nAgent: {a.agent}\nCommitted-by: {by}', '--', *paths)
    print((r.stdout + r.stderr).strip())
    if r.returncode:
        git('reset', '-q', '--', *paths)
        die('git commit failed (above); nothing was committed')
    print(f'committed {len(paths)} file(s) for {a.agent}: {git("rev-parse", "--short", "HEAD").stdout.strip()}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
