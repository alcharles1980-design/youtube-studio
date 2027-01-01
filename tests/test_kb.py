#!/usr/bin/env python3
"""scripts/kb.py: one search over every page and branch, lessons found at once, never an outdated rule; and the places that use it (agents.py, handoff_check.py, review.py).
A throwaway repo with real git; words-only search (the meaning model is not needed). Run: python3 tests/test_kb.py"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'      # the real repo ignores __pycache__; the throwaway one has no such list
T = pathlib.Path(tempfile.mkdtemp()); bad = []
def ok(c, m):
    if not c: bad.append(m)
ENV = {k: v for k, v in os.environ.items() if k not in ('AGENT_ID',) and not k.startswith('GIT_')}
ENV.update(GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=str(T / 'nomodel'))
(T / 'nomodel').mkdir(); (T / 'nomodel/model2vec.py').write_text('raise ImportError("not in the test")\n')
def run(*c, cwd, **env): return subprocess.run([str(x) for x in c], cwd=cwd, env={**ENV, **env}, capture_output=True, text=True)
def git(*c, cwd): r = run('git', *c, cwd=cwd); assert r.returncode == 0, (c, r.stderr); return r.stdout.strip()
def put(root, rel, text): p = root / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
def kb(cwd, *a, **env): return run(sys.executable, cwd / 'scripts/kb.py', *a, cwd=cwd, **env)

try:
    up = T / 'up'; git('init', '-q', '-b', 'main', str(up), cwd=T)
    for f in ('scripts/kb.py', 'scripts/agents.py', 'scripts/clock.py', '.githooks/secret_patterns.py', '.githooks/secret-patterns.txt'):
        (up / f).parent.mkdir(exist_ok=True, parents=True); shutil.copy(ROOT / f, up / f)
    put(up, 'channel/RULES.md', '# Rules\n\n## R1 Pictures\n- Pictures are realistic photographs, never a cartoon drawing in the film.\n- The zebra margin on every chart is forty pixels wide.\n\n| Id | What | Fix |\n|---|---|---|\n| P9 | A walrus label hid what the figure measured | name the noun the source uses |\n')
    put(up, 'notes/other.md', '# x\n- A cartoon page nobody listed for the search at all.\n')
    git('add', '-A', cwd=up); git('commit', '-qm', 'one', cwd=up)
    git('branch', 'old/one', cwd=up)                                        # an old branch that still has the forty-pixel rule, and a page of its own
    git('checkout', '-q', 'old/one', cwd=up); put(up, 'channel/RULES.md', (up / 'channel/RULES.md').read_text() + '- A quokka rule written only on the old branch today.\n')
    git('commit', '-qam', 'old', cwd=up); git('checkout', '-q', 'main', cwd=up)
    put(up, 'channel/RULES.md', (up / 'channel/RULES.md').read_text().replace('forty pixels', 'sixty pixels')); git('commit', '-qam', 'two', cwd=up)
    a = T / 'a'; git('clone', '-q', str(up), str(a), cwd=T); b = T / 'b'; git('worktree', 'add', '-q', '-b', 'work/b', str(b), cwd=a)

    r = kb(a, 'find', 'cartoon drawing'); ok(r.returncode == 0 and 'never a cartoon' in r.stdout and 'channel/RULES.md:4' in r.stdout, f'finds a rule with its page and line: {r.stdout}{r.stderr}')
    ok('nobody listed' not in r.stdout, 'an unlisted page is not read'); ok('words only' in r.stderr, 'without the model it says so')
    r = kb(a, 'find', 'walrus'); ok('P9' in r.stdout, f'finds a table row: {r.stdout}'); ok('Id · What' not in kb(a, 'find', 'Id What Fix').stdout, 'the head row of a table is no content')
    r = kb(a, 'find', 'zebra margin chart'); ok('sixty' in r.stdout and 'forty' not in r.stdout, f'an old branch never serves a rule main has changed: {r.stdout}')
    r = kb(a, 'find', 'forty'); ok('forty' not in r.stdout, f'asked for by its own word, the outdated rule is still not served: {r.stdout}')
    r = kb(a, 'find', 'quokka'); ok('[only on branch old/one]' in r.stdout, f"a branch's own new line is found and says where it is: {r.stdout}")

    # a lesson in one work copy is found in the other at once, uncommitted
    r = kb(b, 'learn', 'The pangolin chart was filmed upside down', '--fix', 'look at a still first', '--agent', 'art-director'); i = r.stdout.split()[0]
    ok((b / 'learning/live/work-b.jsonl').is_file(), f'saved on its own branch file: {r.stdout}{r.stderr}')
    r = kb(a, 'find', 'pangolin upside'); ok('DO INSTEAD: look at a still first' in r.stdout and 'OPEN' in r.stdout, f'found from the other copy before any commit: {r.stdout}')
    r = kb(b, 'learn', 'The pangolin chart was filmed upside down'); ok('seen 2 times' in r.stdout, f'the same again is a recurrence: {r.stdout}')
    ok(kb(b, 'open', '--here').returncode == 1 and kb(a, 'open', '--here').returncode == 0, 'open only on the branch that filed it')
    ok(kb(b, 'lock', i, '--by', 'tests/none.py').returncode == 2, 'a lock needs a file that exists'); ok(kb(b, 'lock', i, '--by', 'be careful').returncode == 2, 'good intentions hold nothing')
    ok(kb(b, 'lock', i, '--once', 'no').returncode == 2, 'a one-off needs its reason')
    r = kb(b, 'lock', i, '--by', 'channel/RULES.md'); ok(r.returncode == 0 and kb(b, 'open', '--here').returncode == 0, f'held: {r.stdout}{r.stderr}')
    ok('held by: channel/RULES.md' in kb(a, 'find', 'pangolin upside').stdout, 'the lock is seen at once')
    n = (b / 'learning/live/work-b.jsonl').read_text()
    r = kb(b, 'learn', 'the key is ' + 'hf' + '_' + 'AbCdEfGhIjKlMnOpQrStUvWxYz01234567 in the page'); ok(r.returncode == 2 and (b / 'learning/live/work-b.jsonl').read_text() == n, f'a key is never saved: {r.stdout}{r.stderr}')

    # reviews: only REAL findings, both report forms
    put(b, 'rep1.md', '# R\n\n## Findings\n\n1. **REAL. Screen four shows the price of a gnu.** It is sales. Rewrite: "sales of a gnu".\n2. Safe-but-noted. This one is not REAL at all but soft.\n3. Cosmetic. A comma.\n\nFindings: 3\nREAL: 1\n\n## Items\n- A REAL thing said in the method part.\n')
    put(b, 'rep2.md', '# R\nREAL findings: 1\n\n## Findings\n| Name | Label | Where | What | Exact fix |\n|---|---|---|---|---|\n| finding-1 | REAL | x.py:3 | Accepts an okapi too many | refuse it |\n| finding-2 | cosmetic | y | A REAL word in a cosmetic row | none |\n')
    for f, w in (('rep1.md', 'gnu'), ('rep2.md', 'okapi')):
        r = kb(b, 'from-review', f); ok('1 lesson(s) filed' in r.stdout, f'{f}: one REAL finding, one lesson: {r.stdout}{r.stderr}'); ok('DO INSTEAD' in kb(a, 'find', w).stdout, f'{f}: found')

    # the card, and the first commit of a writer
    r = kb(a, 'before', 'art-director', 'pictures', 'draw the cartoon-free pictures'); ok('never a cartoon' in r.stdout and 'kb.py learn' in r.stdout, f'the card: {r.stdout}{r.stderr}')
    ag = lambda *x, cwd=a, **e: run(sys.executable, cwd / 'scripts/agents.py', *x, cwd=cwd, **e)
    r = ag('lead'); ok(r.returncode == 0, r.stderr); me = r.stdout.split()[-1]
    r = ag('register', 'w1', '--role', 'art-director', '--parent', me, '--worktree', str(b), '--area', 'channel'); ok(r.returncode == 0 and 'kb.py before art-director' in r.stdout, f'register prints the command: {r.stdout}{r.stderr}')
    put(b, 'channel/NEW.md', '# n\n'); git('add', 'channel/NEW.md', cwd=b)
    r = ag('hook-commit', cwd=b, AGENT_ID='w1'); ok(r.returncode != 0 and 'has not looked up' in r.stderr, f'no look, no commit: {r.stdout}{r.stderr}')
    kb(b, 'before', 'art-director', 'pictures', 'someone else looks', AGENT_ID='w2'); ok(ag('hook-commit', cwd=b, AGENT_ID='w1').returncode != 0, "another agent's look does not count")
    kb(b, 'before', 'art-director', 'pictures', 'draw the page', AGENT_ID='w1'); r = ag('hook-commit', cwd=b, AGENT_ID='w1'); ok(r.returncode == 0, f'after looking it commits: {r.stderr}')

    # the hand-off check
    sys.path.insert(0, str(ROOT / 'scripts')); import handoff_check as h
    ok(h.check_lessons(b)[0] is False, 'open lessons fail the hand-off'); ok(h.check_lessons(a)[0] is True, 'none open passes'); ok(h.check_lessons(T)[0] is None, 'a copy without the tool is not judged')
    # a page edited and not committed is read at the next call
    put(b, 'channel/RULES.md', (b / 'channel/RULES.md').read_text() + '- An axolotl rule typed a second ago and not committed.\n'); ok('axolotl' in kb(a, 'find', 'axolotl').stdout, 'an uncommitted edit is found at once')
    ok('learning' not in git('status', '--porcelain', cwd=a) and not git('status', '--porcelain', cwd=a), 'searching writes nothing in the work copy: ' + git('status', '--porcelain', cwd=a))
finally: shutil.rmtree(T, ignore_errors=True)
if bad: print('kb test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('kb test: all good')
