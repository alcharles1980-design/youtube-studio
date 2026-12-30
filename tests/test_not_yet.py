#!/usr/bin/env python3
"""Albert's third answer, "not yet" (29 Dec 2026: "2. No I will shortly and then give you feedback" was recorded as a no, and a no on the rounds box is leave for one more
picture round). `approve.py record --not-yet` withdraws an earlier yes on the box, unticks it, is written on the page and in the ledger in its own form, grants NO round,
and a not-yet with the date and words of a no corrects that no. A no or a not-yet always unticks. Scratch folder with its own ledger: nothing reads the live one.
Run: python3 tests/test_not_yet.py"""
import atexit, csv, json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOX = 'visual_review_prompt.md'
FIELDS = None


def repo(rounds=15):
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_notyet_')); atexit.register(shutil.rmtree, d, True); r = d / 'r'
    shutil.copytree(ROOT / 'scripts', r / 'scripts', ignore=shutil.ignore_patterns('__pycache__')); (r / 'pipeline').mkdir()
    shutil.copy(ROOT / 'pipeline/spend_guard.py', r / 'pipeline/spend_guard.py')
    for n in ('memory', 'ops', 'evals', 'content/x/audits'): (r / n).mkdir(parents=True)
    shutil.copy(ROOT / 'ops/engine.json', r / 'ops/engine.json'); (r / 'ops/asks.yaml').write_text('')
    (r / 'content/x/status.md').write_text('# s\n\n## 6. Pictures\n- [ ] Pictures cold review by a fresh agent (`pipeline/qa/visual_review_prompt.md`); at most 3 rounds, then Albert decides\n'
                                           '- [ ] **Albert** picks the thumbnail\n- [ ] **Albert** approves spend up to $9 on this video\n')
    with open(r / 'evals/gate_log.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['date', 'video', 'kind', 'round', 'verdict'])
        for i in range(1, rounds + 1): w.writerow(['2026-12-20', 'x', 'pictures', i, 'FIX FIRST'])
    return r


def rec(r, box, words, *x):
    return subprocess.run([sys.executable, 'scripts/approve.py', 'record', 'content/x', '--box', box, '--words', words, '--source', 'TEST ONLY scratch, not Albert', *x], cwd=r, capture_output=True, text=True, timeout=60)


def ask(r, code):
    """run `code` with the scratch engine; it prints one JSON value"""
    p = subprocess.run([sys.executable, '-c', 'import sys, json, pathlib; sys.path[:0] = ["scripts", "pipeline"]; import engine, approve, clock; V = pathlib.Path("content/x").resolve(); ' + code], cwd=r, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr[-800:]
    return json.loads(p.stdout.strip().split('\n')[-1])


def check(r): return subprocess.run([sys.executable, 'scripts/approve.py', 'check', 'content/x'], cwd=r, capture_output=True, text=True, timeout=60)
def line(r, key): return next(l for l in (r / 'content/x/status.md').read_text().split('\n') if key in l)
def gate(r): return ask(r, 'd = engine.gate_decision(V, "6"); c = engine.round_check(V, "pictures", new_round=True); print(json.dumps([d["accepted"], d["allowed"]["pictures"], c["ok"], c["word"] and c["word"][1]]))')


def test_not_yet_takes_back_a_yes_and_grants_no_round():
    r = repo(); assert rec(r, BOX, 'Yes accept').returncode == 0 and gate(r)[0] is True
    p = rec(r, BOX, 'I will watch it shortly', '--not-yet'); assert p.returncode == 0 and '(box unticked)' in p.stdout, p.stdout + p.stderr
    l = line(r, BOX); assert l.startswith('- [ ]') and ', not yet):** "I will watch it shortly"' in l, l
    accepted, allowed, ok, word = gate(r); assert accepted is False and allowed == 7 and ok is False and word is None, ('a yes that was taken back is no longer the word that allows a round', accepted, allowed, ok, word)
    assert '| not-yet |' in (r / 'memory/APPROVALS.md').read_text() and check(r).returncode == 0, check(r).stdout
    assert ask(r, f'print(json.dumps([engine.albert_word({l!r}), engine.albert_word({l!r}, "x"), engine.hand_words(V)]))') == [None, None, []], 'the earlier yes no longer closes the box'
    (r / 'content/x/status.md').write_text((r / 'content/x/status.md').read_text().replace('I will watch it shortly', 'typed by hand'))
    assert check(r).returncode == 1, 'a not-yet typed by hand is caught like any other word'


def test_a_not_yet_with_the_words_of_a_no_corrects_that_no():
    r = repo(); assert rec(r, BOX, 'one more round please', '--no').returncode == 0
    assert gate(r)[1] == 16 and gate(r)[2] is True, gate(r)
    assert rec(r, BOX, 'one more round please', '--not-yet').returncode == 0
    accepted, allowed, ok, _ = gate(r); assert (accepted, allowed, ok) == (False, 7, False) and check(r).returncode == 0, (accepted, allowed, ok, check(r).stdout)
    r = repo(14); assert rec(r, BOX, 'a real no', '--no').returncode == 0 and rec(r, BOX, 'other words', '--not-yet').returncode == 0
    accepted, allowed, ok, word = gate(r); assert allowed == 15 and ok is True and word == 'a real no', ('a not-yet takes back no real no, and is never the word that allows a round', allowed, ok, word)


def test_a_no_or_a_not_yet_on_a_ticked_box_unticks_it():
    for flag in ('--no', '--not-yet'):
        r = repo(); assert rec(r, 'picks the thumbnail', 'The second one').returncode == 0 and line(r, 'thumbnail').startswith('- [x]')
        p = rec(r, 'picks the thumbnail', 'actually hold that', flag)
        assert p.returncode == 0 and '(box unticked)' in p.stdout and '(box ticked)' not in p.stdout and line(r, 'thumbnail').startswith('- [ ]'), (flag, p.stdout + p.stderr)
        assert ask(r, f'print(json.dumps(engine.albert_word({line(r, "thumbnail")!r}, "x")))') is None, flag
        assert rec(r, 'picks the thumbnail', 'Yes the second one').returncode == 0 and ask(r, f'print(json.dumps(engine.albert_word({line(r, "thumbnail")!r}, "x")[1]))') == 'Yes the second one'


def test_a_spend_yes_taken_back_approves_nothing():
    r = repo(); box = 'approves spend up to $9'
    q = 'import spend_guard as g; print(json.dumps(g.approval_problem("x", "approves spend", 5, approve.ledger_rows(), clock.today())))'
    assert rec(r, box, 'Yes spend it').returncode == 0 and ask(r, q) is None, ask(r, q)
    assert rec(r, box, 'wait with that', '--not-yet').returncode == 0 and 'not yet' in ask(r, q), ask(r, q)


def test_not_yet_is_no_answer_to_an_ask_and_not_also_a_no():
    r = repo()
    for x in (('--not-yet', '--no'), ('--not-yet', '--ask', 'some-ask')):
        p = rec(r, BOX, 'later today', *x); assert p.returncode != 0 and 'Albert (' not in line(r, BOX), (x, p.stdout + p.stderr)


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    print('\n'.join(fails) if fails else 'not-yet test: all good'); sys.exit(1 if fails else 0)
