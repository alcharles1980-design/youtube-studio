#!/usr/bin/env python3
"""Commit what an agent WITHOUT A SHELL wrote, under that agent's name (30 Dec 2026, P127: the main chat committed the story-editor's text as itself).

  python3 scripts/commit_for.py <agent> <path> [<path> ...] -m "<message>" [--by "<who commits>"]

Adds the trailers  "Agent: <agent>"  and  "Committed-by: <who>"  (default: the main chat). Only the paths given are committed, only files that
agent owns (OWNS below, from its card), and only for an agent whose card lists no Bash. Every hook still runs."""
import argparse, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = r'content/[^/]+/'
OWNS = {      # what each no-shell card says it writes (.claude/agents/<name>.md); a new no-shell agent gets a line here
    'story-editor': [V + r'outline\.md', V + r'metadata\.json', V + r'handoff/[^/]*-story-editor-to-[^/]+\.md'],
    'cold-reviewer': [V + r'audits/[^/]+\.md'],
    'planner': [r'sessions/active/[^/]+\.md'],
}


def die(msg): print(f'commit_for: REFUSED: {msg}', file=sys.stderr); sys.exit(1)


def git(*a): return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)


def has_shell(card):
    tools = re.search(r'(?m)^tools:(.*)$', card.read_text().split('\n---', 1)[0])
    return tools is None or re.search(r'\bBash\b', tools.group(1)) is not None      # no list = every tool


def main(argv):
    ap = argparse.ArgumentParser(prog='commit_for.py', description=__doc__.split('\n')[0])
    ap.add_argument('agent'); ap.add_argument('paths', nargs='+'); ap.add_argument('-m', '--message', required=True); ap.add_argument('--by', default='the main chat')
    a = ap.parse_args(argv)
    card = ROOT / '.claude/agents' / f'{a.agent}.md'
    if not re.fullmatch(r'[a-z0-9-]+', a.agent) or not card.is_file(): die(f'no agent card .claude/agents/{a.agent}.md')
    if has_shell(card): die(f'{a.agent} has a shell: it commits its own work, under its own name')
    if a.agent not in OWNS: die(f'{a.agent} has no files listed in scripts/commit_for.py (OWNS), so nothing can be committed for it')
    if not a.message.strip() or re.search(r'(?im)^(agent|committed-by)\s*:', a.message) or not a.by.strip() or '\n' in a.by: die('give a message without its own Agent: or Committed-by: lines, and --by as one line')
    paths = []
    for p in a.paths:
        f = (pathlib.Path.cwd() / p).resolve()
        rel = f.relative_to(ROOT).as_posix() if f.is_relative_to(ROOT) else p
        if not any(re.fullmatch(rx, rel) for rx in OWNS[a.agent]): die(f'{rel} is not a file {a.agent} owns. Its files: {"  ".join(x.replace("[^/]+", "*").replace("[^/]*", "*").replace(chr(92), "") for x in OWNS[a.agent])}')
        st = git('status', '--porcelain', '--untracked-files=all', '--', rel)
        if st.returncode or not st.stdout.strip(): die(f'{rel} has no change to commit')
        paths.append(rel)
    if git('add', '--', *paths).returncode: die('git add failed')
    r = git('commit', '-q', '-m', f'{a.message.strip()}\n\nAgent: {a.agent}\nCommitted-by: {a.by.strip()}', '--', *paths)
    print((r.stdout + r.stderr).strip())
    if r.returncode:
        git('reset', '-q', '--', *paths)
        die('git commit failed (above); nothing was committed')
    print(f'committed {len(paths)} file(s) for {a.agent}: {git("rev-parse", "--short", "HEAD").stdout.strip()}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
