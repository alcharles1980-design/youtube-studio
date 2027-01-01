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
    for f in ('scripts/kb.py', 'scripts/rules.py', 'scripts/rules_kb.py', 'scripts/agents.py', 'scripts/clock.py', '.githooks/secret_patterns.py', '.githooks/secret-patterns.txt'):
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

    put(b, 'rep3.md', '# R\nVerdict: PASS\nREAL findings: 0\n\nThe one REAL thing looked at is a walrus and it is fine.\n')
    r = kb(b, 'from-review', 'rep3.md'); ok('0 lesson(s) filed' in r.stdout, f'a count of zero files nothing: {r.stdout}')
    put(b, 'rep4.md', '# R\nREAL: 3\n\nREAL, worst first:\n\n1. Screen nine calls the narwhal a fish in two places.\n2. The dodo date is a year out on the chart.\n\nCosmetic:\n\n1. The quokka label could sit a little lower down.\n')
    r = kb(b, 'from-review', 'rep4.md'); ok('2 lesson(s) filed' in r.stdout and 'NOTE: the report counts 3 REAL, 2 were read and 2 filed' in r.stdout, f'items under a REAL lead-in, and the difference is said: {r.stdout}{r.stderr}')
    ok('filed from this report already' in kb(b, 'from-review', 'rep4.md').stdout, 'the same report twice is no recurrence')

    # a lesson that comes back is open again
    w = 'the tapir came back through the closed door'; i = kb(b, 'learn', w).stdout.split()[0]; kb(b, 'lock', i, '--once', 'it was a one time power cut')
    ok(i not in kb(b, 'open', '--here').stdout, 'closed'); r = kb(b, 'learn', w); ok('OPEN again' in r.stdout and i in kb(b, 'open', '--here').stdout, f'back means open: {r.stdout}')
    c = T / 'c'; git('add', '-A', 'learning/live', cwd=b); git('commit', '-qm', 'lessons', '--no-verify', cwd=b); git('worktree', 'add', '-q', '-b', 'work/c', str(c), 'work/b', cwd=a); kb(c, 'lock', i, '--once', 'it was a one time power cut'); (c / 'learning/live/work-c.jsonl').unlink()
    r = kb(c, 'learn', w); ok((c / 'learning/live/work-c.jsonl').is_file() and i in kb(c, 'open', '--here').stdout, f'back on a later branch: open there, so its ship gate sees it: {r.stdout}')
    for x in (a, c): r = kb(x, 'find', w); ls = [l for l in r.stdout.splitlines() if 'tapir' in l]; ok(len(ls) == 1 and 'OPEN' in ls[0] and 'one-off' not in ls[0], f'search shows the lesson once, as it stands now: {r.stdout}')
    # back again on a branch whose work copy is gone: main holds the newest row
    w2 = 'the heron stood in the wrong pond all day'; j = kb(b, 'learn', w2, '--fix', 'shut the gate').stdout.split()[0]; kb(b, 'lock', j, '--by', 'channel/RULES.md'); d = T / 'd'; git('worktree', 'add', '-q', '-b', 'zz/d', str(d), 'origin/main', cwd=a)
    kb(d, 'learn', w2, '--fix', 'bolt the gate twice'); git('add', '-A', 'learning/live', cwd=d); git('commit', '-qm', 'back', '--no-verify', cwd=d); git('push', '-q', '--no-verify', 'origin', 'zz/d:refs/heads/zz/d', cwd=d); git('fetch', '-q', cwd=a); git('worktree', 'remove', '--force', str(d), cwd=a); git('branch', '-D', 'zz/d', cwd=a)
    for q in (w2, 'bolt the gate twice'): r = kb(b, 'find', q); ls = [l for l in r.stdout.splitlines() if 'heron' in l]; ok(len(ls) == 1 and 'OPEN' in ls[0] and 'bolt the gate twice' in ls[0], f'the newest row wins wherever it is ({q}): {r.stdout}')
    ok(j in kb(b, 'open').stdout, 'and it is listed as open')
    os.rename(c / 'learning/live/work-c.jsonl', c / 'learning/live/a-first.jsonl'); ok(i in kb(c, 'open').stdout, 'joined by time, not by file name'); os.rename(c / 'learning/live/a-first.jsonl', c / 'learning/live/work-c.jsonl')
    key = 'hf' + '_' + 'AbCdEfGhIjKlMnOpQrStUvWxYz01234567'; n = (b / 'learning/live/work-b.jsonl').read_text()
    ok(kb(b, 'lock', i, '--once', f'the key was {key} that day').returncode == 2 and kb(b, 'learn', 'a full line of what went wrong', '--agent', key).returncode == 2 and (b / 'learning/live/work-b.jsonl').read_text() == n, 'no value may carry a key')

    # withdrawn sections, a damaged index, an empty question
    put(b, 'channel/STYLE.md', '# Style\n\n## Old look: SUPERSEDED\n\n### Palette\n- The wombat palette is dark purple with a green edge.\n\n## Look now\n- The palette is bright sunlight, with a bilby in the corner.\n')
    r = kb(b, 'find', 'wombat palette'); ok('NOT IN FORCE' in next((l for l in r.stdout.splitlines() if 'wombat' in l), ''), f'a section under a withdrawn heading is marked: {r.stdout}')
    git('add', '-A', 'channel', cwd=b); git('commit', '-qm', 'style', '--no-verify', cwd=b); put(c, 'channel/STYLE.md', '# Style\n\n## Look\n- The wombat palette is dark purple with a green edge.\n\n- The numbat line is here as well for company.\n')
    r = kb(b, 'find', 'wombat palette'); ok('NOT IN FORCE' in next((l for l in r.stdout.splitlines() if 'wombat' in l), ''), f'another branch with its own copy of the page does not lift the mark: {r.stdout}')
    r = kb(b, 'before', 'x', 'every', 'the palette of the look'); ok('bilby' in r.stdout and 'wombat' not in r.stdout, f'the card leaves it out: {r.stdout}')
    ix = next((a / '.git/kb').glob('index-v*.sqlite')); [x.unlink() for x in (a / '.git/kb').glob('index-*-*')]; ix.write_bytes(b'not a database at all ' * 400)
    r = kb(a, 'find', 'wombat palette'); ok('wombat' in r.stdout and 'building it again' in r.stderr, f'a damaged index is built again: {r.stdout}{r.stderr[-300:]}')
    ok('Traceback' not in kb(a, 'find', '?!').stderr, 'a question of signs only')

    # the card, and the first commit of a writer
    r = kb(a, 'before', 'art-director', 'pictures', 'draw the cartoon-free pictures'); ok('never a cartoon' in r.stdout and 'kb.py learn' in r.stdout, f'the card: {r.stdout}{r.stderr}')
    ag = lambda *x, cwd=a, **e: run(sys.executable, cwd / 'scripts/agents.py', *x, cwd=cwd, **e)
    r = ag('lead'); ok(r.returncode == 0, r.stderr); me = r.stdout.split()[-1]
    r = ag('register', 'w1', '--role', 'art-director', '--parent', me, '--worktree', str(b), '--area', 'channel'); ok(r.returncode == 0 and 'kb.py before art-director' in r.stdout, f'register prints the command: {r.stdout}{r.stderr}')
    put(b, 'channel/NEW.md', '# n\n'); git('add', 'channel/NEW.md', cwd=b)
    r = ag('hook-commit', cwd=b, AGENT_ID='w1'); ok(r.returncode != 0 and 'has not looked up' in r.stderr, f'no look, no commit: {r.stdout}{r.stderr}')
    kb(b, 'before', 'art-director', 'pictures', 'someone else looks', AGENT_ID='w2'); ok(ag('hook-commit', cwd=b, AGENT_ID='w1').returncode != 0, "another agent's look does not count")
    kb(b, 'before', 'art-director', 'pictures', 'draw the page', AGENT_ID='w1'); r = ag('hook-commit', cwd=b, AGENT_ID='w1'); ok(r.returncode == 0, f'after looking it commits: {r.stderr}')

    git('add', '-A', 'learning/live', cwd=b); r = ag('hook-commit', cwd=b, AGENT_ID='w1'); ok(r.returncode == 0, f'its own lessons need no lease: {r.stderr}')

    # the hand-off check
    sys.path.insert(0, str(ROOT / 'scripts')); import handoff_check as h
    ok(h.check_lessons(b)[0] is False, 'open lessons fail the hand-off'); ok(h.check_lessons(a)[0] is True, 'none open passes'); ok(h.check_lessons(T)[0] is None, 'a copy without the tool is not judged')
    # a page edited and not committed is read at the next call
    put(b, 'channel/RULES.md', (b / 'channel/RULES.md').read_text() + '- An axolotl rule typed a second ago and not committed.\n'); ok('axolotl' in kb(a, 'find', 'axolotl').stdout, 'an uncommitted edit is found at once')
    ok('learning' not in git('status', '--porcelain', cwd=a) and not git('status', '--porcelain', cwd=a), 'searching writes nothing in the work copy: ' + git('status', '--porcelain', cwd=a))
finally: shutil.rmtree(T, ignore_errors=True)
if bad: print('kb test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('kb test: all good')
