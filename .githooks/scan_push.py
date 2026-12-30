#!/usr/bin/env python3
"""The push hook's secret scan: EVERY line added by EVERY commit being sent, in every file, not only the tip (P45, 29 Dec 2026).
  python3 .githooks/scan_push.py --remote <name> --tip <sha> [--tip <sha>] [--have <sha>]     exit 0 clean, 1 found, 2 could not run (refuse)
Commits read: what the tips reach, less what the remote already has (the --have ids it sent, and refs/remotes/<name>/*). A push to a bare URL
has no such refs, so everything not named by --have is read. A merge adds only the lines in NONE of its parents (each parent is either read here
or already on the remote). Binary files are read as text (a merge's binary file is read whole
from the object store, because git's merge diff shows none of it). Commit and tag messages and file names are read too.
It NEVER prints a value: file, commit and the kind of key only. Matching is grep -E over .githooks/secret-patterns.txt, the list the pre-commit
hook reads; grep stays quick on a huge one-line file, where a backtracking engine does not."""
import argparse, bisect, os, pathlib, subprocess, sys, threading

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import secret_patterns as sp

# The same files the other two scans leave out: they must name key shapes.
NAMES_KEYS = {b'tests/test_hooks.sh', b'tests/test_machinery_secrets.py', b'.githooks/secret-patterns.txt', b'.gitleaks.toml'}
SHOWN = 20
KINDS = (('PRIVATE KEY', 'private key block'), ('AKIA', 'AWS or Alpaca key id'), ('sk-ant', 'Anthropic key'), ('sk-proj', 'OpenAI project key'),
         ('sk_live', 'Stripe live key'), ('sk-[', 'OpenAI-style key'), ('xai-', 'xAI key'), ('hf_', 'Hugging Face token'),
         ('github_pat', 'GitHub fine-grained token'), ('gh[opusr]', 'GitHub token'), ('eyJ', 'JWT'), ('AIza', 'Google API key'),
         ('ya29', 'Google OAuth token'), ('sb_secret', 'Supabase secret key'), ('sbp_', 'Supabase access token'), ('xox', 'Slack token'),
         ('gsk_', 'Groq key'), ('glpat', 'GitLab token'), ('npm_', 'npm token'), ('[0-9]{8,10}:', 'Telegram bot token'),
         ('earer', 'Bearer token'))
GIT = ['git', '--no-replace-objects', '-c', 'core.quotepath=false', '-c', 'log.showroot=true', '-c', 'diff.noprefix=false',
       '-c', 'diff.mnemonicprefix=false']


class CannotRun(Exception):
    pass


def git(*args, stdin=None):
    r = subprocess.run(GIT + list(args), input=stdin, capture_output=True)
    if r.returncode: raise CannotRun(f'git {args[0]} failed (exit {r.returncode})')
    return r.stdout


def messages(tips, commits):
    """-> (label, sha, text) for every new commit's message and every annotated tag's on the way to a tip."""
    for tip in tips:
        sha = tip
        while git('cat-file', '-t', sha).strip() == b'tag':
            body = git('cat-file', 'tag', sha)
            yield b'(tag message)', sha, body.partition(b'\n\n')[2]
            sha = body.split(b'\n', 1)[0].split()[1].decode()
    if commits:      # one git call for them all
        out = git('log', '--stdin', '--no-walk=unsorted', '--no-show-signature', '--format=%x01%H%n%B%x00', stdin=''.join(c + '\n' for c in commits).encode())
        for entry in out.split(b'\0'):
            head, _, body = entry.lstrip(b'\n').partition(b'\n')
            if head.startswith(b'\x01'): yield b'(commit message)', head[1:].decode(), body


def diff_lines(commits):
    """-> (path, sha, added line). Streamed, so a very large file is not held whole. -c shows a merge's own lines only."""
    p = subprocess.Popen(GIT + ['log', '--stdin', '--no-walk=unsorted', '--format=%x01%H', '-p', '-c', '-U0', '--text', '--no-renames',
                                '--no-ext-diff', '--no-textconv', '--no-color', '--no-show-signature', '--full-index', '--root',
                                '--ignore-submodules=none', '--submodule=short', '--src-prefix=a/', '--dst-prefix=b/'],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(''.join(c + '\n' for c in commits).encode()); p.stdin.close()
    sha = ''; path = b''; cols = 0; blobs = []
    for line in p.stdout:
        line = line.rstrip(b'\n')
        if line.startswith(b'\x01'): sha = line[1:].decode(); cols = 0
        elif line.startswith(b'diff '):      # a content line always starts with +, -, a space or a backslash
            cols = 0
            head, _, rest = line.partition(b' --')[2].partition(b' ')
            if head == b'git':      # "diff --git a/P b/P": with no renames both halves are the same path
                path = rest[len(rest) // 2 + 1:]; path = path[2:] if path.startswith(b'b/') else path.strip(b'"')[2:]
            else: path = rest.strip(b'"')      # "diff --combined P"
            blobs = []
            yield path, sha, path      # the name itself; it is masked when printed
        elif not cols and line.startswith(b'index ') and b',' in line:      # a merge's file: "index <parent>,<parent>..<result>"
            before, _, after = line[6:].partition(b'..'); blobs = before.split(b',') + after.split()[:1]
        elif not cols and line == b'Binary files differ':      # git shows no lines of a merge's binary file, even with --text
            if path not in NAMES_KEYS: yield from ((path, sha, l) for l in own_lines(blobs))
        elif line.startswith(b'@@'): cols = len(line) - len(line.lstrip(b'@')) - 1
        elif cols and line[:cols] == b'+' * cols and path not in NAMES_KEYS: yield path, sha, line[cols:]
    if p.wait(): raise CannotRun(f'git log failed (exit {p.returncode})')


def own_lines(blobs):
    """blobs = parent ids.., result id -> the lines of the result that are in no parent."""
    if len(blobs) < 3: raise CannotRun('a merge holds a binary file whose versions git did not name')
    old = set()
    for b in blobs[:-1]:
        if b.strip(b'0'): old.update(git('cat-file', 'blob', b.decode()).split(b'\n'))
    if not blobs[-1].strip(b'0'): return []
    return [l for l in git('cat-file', 'blob', blobs[-1].decode()).split(b'\n') if l not in old]


def grep_hits(records, listfile):
    """Feed every record to one grep -> ([(path, sha, matched line)], total). Nothing is written to disk."""
    g = subprocess.Popen(['grep', '-a', '-n', '-E', '-f', str(listfile)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, env={'LC_ALL': 'C', 'PATH': os.environ.get('PATH', '/usr/bin:/bin')})
    found = []; seen = [0]
    def read():
        for out in g.stdout:
            no, _, text = out.partition(b':')
            seen[0] += 1
            if len(found) < 500: found.append((int(no), text.rstrip(b'\n')))
    t = threading.Thread(target=read); t.start()
    starts = []; owners = []; n = 0
    try:
        for path, sha, text in records:
            for part in text.split(b'\n'):
                n += 1
                if not owners or owners[-1] != (path, sha): starts.append(n); owners.append((path, sha))
                g.stdin.write(part + b'\n')
        g.stdin.close()
    except BrokenPipeError:
        raise CannotRun('grep stopped before all the lines were read')
    finally:
        if not g.stdin.closed:
            try: g.stdin.close()
            except OSError: pass
        t.join(); g.wait()
    if g.returncode not in (0, 1): raise CannotRun(f'grep failed (exit {g.returncode})')
    return [(*owners[bisect.bisect_right(starts, no) - 1], text) for no, text in found], seen[0]


def kind(text, pats):
    for n, p in enumerate(pats, 1):
        r = subprocess.run(['grep', '-a', '-q', '-E', '-e', p], input=text + b'\n', capture_output=True, env={'LC_ALL': 'C', 'PATH': os.environ.get('PATH', '/usr/bin:/bin')})
        if r.returncode == 0:
            name = next((k for mark, k in KINDS if mark in p), 'key or token assignment')
            return f'{name} (line {n} of secret-patterns.txt)'
    return 'secret-shaped string'


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--remote', default=''); ap.add_argument('--tip', action='append', default=[]); ap.add_argument('--have', action='append', default=[])
    a = ap.parse_args(argv)
    if not a.tip: return 0
    pats = sp.patterns()
    # an id the remote sent that this clone does not hold cannot be left out (the range only gets bigger)
    have = [h for h in a.have if subprocess.run(GIT + ['cat-file', '-e', h + '^{commit}'], capture_output=True).returncode == 0]
    spec = list(a.tip) + ['--not'] + have
    if a.remote and git('for-each-ref', '--count=1', f'refs/remotes/{a.remote}/'): spec.append(f'--remotes={a.remote}')
    commits = git('rev-list', *spec, '--').decode().split()
    def records():
        yield from messages(a.tip, commits)
        if commits: yield from diff_lines(commits)
    hits, total = grep_hits(records(), sp.LIST)
    if not total: return 0
    seen = []
    for path, sha, text in hits[:60]:      # naming the kind costs one grep a pattern
        name = sp.mask(path.decode(errors='replace'), sp.LIST)
        row = f'  {name} in commit {sha[:12]}: {kind(text, pats)}'
        if row not in seen: seen.append(row)
        if len(seen) >= SHOWN: break
    print(f'pre-push: secret-shaped strings in {total} line(s) of the {len(commits)} commit(s) being sent (values are never shown):', file=sys.stderr)
    print('\n'.join(seen), file=sys.stderr)
    return 1


if __name__ == '__main__':
    try: sys.exit(main())
    except (CannotRun, sp.SecretListError, OSError, ValueError, IndexError) as e:
        # OSError and SecretListError texts name files or list lines, never pushed content
        print(f'pre-push: the secret scan of the pushed commits could not run: {e}', file=sys.stderr); sys.exit(2)
