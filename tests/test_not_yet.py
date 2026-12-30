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


SPEND = 'approves spend up to $9'
MONEY = 'import spend_guard as g; print(json.dumps(g.approval_problem("x", "approves spend", 5, approve.ledger_rows(), clock.today())))'


def test_a_later_no_takes_the_yes_back_and_a_yes_after_it_counts_again():
    r = repo(); assert rec(r, SPEND, 'Yes spend it').returncode == 0 and ask(r, MONEY) is None
    p = rec(r, SPEND, 'No stop do not spend it', '--no'); assert p.returncode == 0 and '(box unticked)' in p.stdout, p.stdout + p.stderr
    assert 'marked no' in (ask(r, MONEY) or ''), ('money may not go on a yes he took back', ask(r, MONEY))
    assert ask(r, f'print(json.dumps(engine.albert_word({line(r, SPEND)!r}, "x")))') is None
    p = rec(r, SPEND, 'Yes spend it'); assert p.returncode == 0 and line(r, SPEND).startswith('- [x]'), ('the same words after his no are a new yes', p.stdout + p.stderr)
    assert ask(r, MONEY) is None and check(r).returncode == 0, (ask(r, MONEY), check(r).stdout)
    assert rec(r, SPEND, 'No stop do not spend it').returncode != 0, 'a refusal is still never a yes'
    p = rec(r, SPEND, 'No stop do not spend it', '--no'); assert p.returncode == 0 and 'marked no' in (ask(r, MONEY) or ''), (p.stdout + p.stderr, ask(r, MONEY))


def test_the_last_answer_on_the_ledger_is_told_apart_and_labels_need_not_be_letter_equal():
    rows = lambda *x: [dict(date='29 Dec 2026', video='x', box=b, words=w, yn=y, source='s') for b, w, y in x]
    q = lambda data: f'print(json.dumps([r["words"] for r in approve.in_force({data!r}) if r["yn"] == "yes"]))'
    r = repo(); base = '**Albert** approves the opening'.replace('*', '')
    for y, n in ((base, base + '  (his topic message; standing decisions of 23 Dec 2026)'), (base + ' (asked 20 Dec 2026)', base), (base, base + ' Albert (28 Dec 2026): "x"')):
        assert ask(r, q(rows((y, 'a', 'yes'), (n, 'b', 'no')))) == [], (y, n)
        assert ask(r, q(rows((n, 'b', 'no'), (y, 'a', 'yes')))) == ['a'], ('order is by row: a yes after the no counts', y, n)
    assert ask(r, q(rows((base, 'a', 'yes'), ('Albert picks the thumbnail', 'b', 'no')))) == ['a'], 'a no on another box takes back nothing'
    assert ask(r, q([dict(x, video=v) for x, v in zip(rows((base, 'a', 'yes'), (base, 'b', 'no')), ('x', 'y'))])) == ['a'], 'nor a no on another video'
    two = rows(('Albert approves spend up to $9', 'a', 'yes'), ('Albert approves spend up to $9 (his topic message; x)', 'b', 'no'))
    assert 'marked no' in ask(r, f'import spend_guard as g; print(json.dumps(g.approval_problem("x", "up to $9", 5, {two!r}, clock.today(), lambda r: None)))')
    cut = rows(('Albert approves spend up to $9 on this video', 'a', 'yes'), ('Albert approves spend up to $9', 'b', 'no'))      # the two labels were cut at different places
    assert 'marked no' in (ask(r, f'import spend_guard as g; print(json.dumps(g.approval_problem("x", "on this video", 5, {cut!r}, clock.today(), lambda r: None)))') or 'MONEY MAY GO'), 'the no is found though its label lacks the phrase'
    later = rows(('Albert approves spend up to $9', 'a', 'yes'), ('Albert approves spend up to $9', 'b', 'not-yet'), ('Albert approves spend up to $9', 'c', 'yes'), ('Albert approves spend up to $9', 'd', 'no'))
    assert 'marked no' in ask(r, f'import spend_guard as g; print(json.dumps(g.approval_problem("x", "up to $9", 5, {later!r}, clock.today(), lambda r: None)))'), 'the message names the LAST answer'


def test_the_page_readers_drop_a_yes_a_no_took_back():
    r = repo(); (r / 'pipeline/qa').mkdir()
    for f in ('spend_check.py', 'imagery_plan.py', 'clips_check.py', 'spend.py'): shutil.copy(ROOT / 'pipeline/qa' / f, r / 'pipeline/qa' / f)
    cap = lambda l: ask(r, f'sys.path.insert(0, "pipeline/qa"); import spend_check; print(json.dumps(spend_check.albert_spend_cap({l!r})))')
    head = '- [ ] **Albert** approves spend up to $9 on this video '
    yes, no, nyet = '**Albert (29 Dec 2026):** "yes spend up to $9"', '**Albert (29 Dec 2026, no):** "no"', '**Albert (29 Dec 2026, not yet):** "later"'
    assert cap(head + yes) == 9
    assert cap(head + yes + ' ' + no) is None and cap(head + yes + ' ' + nyet) is None
    assert cap(head + yes + ' ' + no + ' ' + yes) == 9


def test_topic_ticks_taken_back_are_not_listed_and_the_rounds_box_is_not_accepted():
    r = repo(); ask(r, 'approve.ledger_add("29 Dec 2026", "x", "Albert approves the opening", "make one on Nvidia", approve.TOPIC_SOURCE + "chat; standing decisions of 23 Dec 2026", again=True); print(1)')
    q = 'print(json.dumps(len(approve.topic_boxes_recorded())))'
    assert ask(r, q) == 1
    ask(r, 'approve.ledger_add("29 Dec 2026", "x", "Albert approves the opening  (his topic message; standing decisions of 23 Dec 2026)", "redo it", "chat", "no"); print(1)')
    assert ask(r, q) == 0
    r = repo(); assert rec(r, BOX, 'Yes accept').returncode == 0 and rec(r, BOX, 'no, one more round', '--no').returncode == 0
    accepted, allowed, ok, word = gate(r); assert (accepted, allowed, ok, word) == (False, 16, True, 'no, one more round'), (accepted, allowed, ok, word)
    assert rec(r, BOX, 'Yes accept').returncode == 0 and gate(r)[0] is True, ('a yes after the no counts again', gate(r))


def test_the_same_refusal_on_two_boxes_of_one_day_is_two_refusals():
    """review 4, D1: "1. No 2. No". The second no was taken for a repeat of the first, so the spend yes stayed in force in the ledger."""
    for x in (('--no',), ('--not-yet',), ('--no', '--again'), ('--not-yet', '--again')):
        r = repo(); assert rec(r, SPEND, 'Yes spend it').returncode == 0 and ask(r, MONEY) is None
        for b in ('picks the thumbnail', SPEND): p = rec(r, b, 'No not that', *x); assert p.returncode == 0 and 'added to memory' in p.stdout, (x, b, p.stdout + p.stderr)
        assert ('answered not yet' if x[0] == '--not-yet' else 'marked no') in (ask(r, MONEY) or 'MONEY MAY GO'), (x, ask(r, MONEY))
        rows = (r / 'memory/APPROVALS.md').read_text().count('"No not that"'); assert rows == 2, (x, rows)
        p = rec(r, SPEND, 'No not that', *x); assert (r / 'memory/APPROVALS.md').read_text().count('"No not that"') == 2, ('the same answer on the same box is still one row', x, p.stdout + p.stderr)


def test_a_no_that_did_not_reach_the_ledger_is_never_reported_as_done():
    r = repo(); assert rec(r, SPEND, 'Yes spend it').returncode == 0
    code = f'import sys; sys.path[:0] = ["scripts", "pipeline"]; import approve; approve.ledger_add = lambda *a, **k: False; approve.record(["content/x", "--box", {SPEND!r}, "--words", "No not that", "--source", "TEST ONLY scratch, not Albert", "--no"])'
    p = subprocess.run([sys.executable, '-c', code], cwd=r, capture_output=True, text=True, timeout=60)
    assert p.returncode == 2 and 'did not reach the ledger' in p.stderr and 'recorded on' not in p.stdout, (p.returncode, p.stdout, p.stderr[-300:])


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
