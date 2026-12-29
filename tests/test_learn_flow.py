#!/usr/bin/env python3
"""learn.py / retro.py (14-15 Dec 2026, setup review, round 2). Runs in a scratch copy of the repo; nothing is written to the real evals/, learning/ or memory/.

Each block says what it proves. Every assertion fails when its feature is removed (the mutations are listed in /tmp/setup_review/fix2_Bb.md):
  repeat detection off, the due date ignored, a correction with no source filed as Albert's, a stale card accepted, a duplicate row re-collected."""
import csv, datetime, hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'scripts')); import clock
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    for d in ('scripts', 'learning', 'memory', 'evals', '.claude', 'channel', 'ops'):
        shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__'))
    (S / 'content').mkdir(); (S / 'tests').mkdir()
    shutil.copy(ROOT / 'tests/test_learn_flow.py', S / 'tests/test_learn_flow.py')           # a real file for `check: test:tests/...`
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
    (S / 'learning/processed.txt').write_text('')
    (S / 'learning/RESOLVED.md').write_text('# Resolved\n')
    (S / 'memory/CORRECTIONS.md').write_text('# Corrections\n')
    # no real inbox rows or gate-log rows: learn.py puts an overdue row's words in Urgent (22 Dec 2026: row i003 names P27), so the date decided the result
    (S / 'evals/INBOX.md').write_text('# Inbox\n\n| id | date | source | agent | suggestion | flaw ID | seen | status/decision | due |\n|---|---|---|---|---|---|---|---|---|\n')
    (S / 'evals/gate_log.csv').write_text('date,video,section,agent,rounds,first_pass,escaped,found_by,note\n')
    # a witness file that quotes Albert (a status page); the words wrap over two lines, as they do in the real pages
    (S / 'content/x').mkdir(); (S / 'content/x/status.md').write_text('# status\nAlbert, his words: "The labels are far too small on a phone\n  and the chart is hard to read." more text\n')
    def run(*a, cwd=S, inp=None): return subprocess.run([sys.executable, *a], cwd=cwd, capture_output=True, text=True, timeout=300, input=inp)
    def snap(): return {str(p.relative_to(S)): p.read_bytes() for p in S.rglob('*') if p.is_file() and '__pycache__' not in str(p)}
    def queue_urgent():
        q = (S / 'learning/QUEUE.md').read_text(); return q.split('## Urgent')[1].split('## Batched')[0]
    def corr(): return (S / 'memory/CORRECTIONS.md').read_text()
    def part(name):
        t = corr(); i = t.find('## ' + name)
        if i == -1: return ''
        j = t.find('\n## ', i + 4); return t[i:] if j == -1 else t[i:j]
    EX, OURS, NOT = "Albert's exact words", 'What Albert said, in our words', 'Not from Albert'
    def retro_json(day, corrections, flaws=None, sources=None, refs=None, task='t', **extra):
        d = dict(task=task, outcome='partial', day=day, corrections=corrections, **extra)
        if flaws: d['correction_flaws'] = flaws
        if sources: d['correction_sources'] = sources
        if refs: d['correction_refs'] = refs
        return run('scripts/retro.py', '--json-file', '-', inp=json.dumps(d))
    def jl(r):
        try: return json.loads(r.stdout)
        except ValueError: return None
    def one(day, text, fid, task): return retro_json(day, [text], flaws={text: fid}, sources={text: 'albert'}, task=task)

    # ---- 1. --help and unknown options
    before = snap(); r = run('scripts/learn.py', '--help'); ok(r.returncode == 0 and r.stdout.strip(), 'learn --help prints usage'); ok(snap() == before, 'learn --help changes nothing')
    r = run('scripts/learn.py', '--nonsense'); ok(r.returncode == 2 and len((r.stderr + r.stdout).strip().splitlines()) == 1, 'learn unknown option: one line, rc 2')

    # ---- 2. retro.py: one plain line and a non-zero exit, never a traceback
    for args, what in ((('--task', 't', '--outcome', 'great'), 'bad --outcome'), ((), 'no arguments'), (('--task',), 'a flag with no value'), (('--json', '{bad'), 'bad JSON'),
                       (('--task', 't', '--outcome', 'success', '--correction', 'too slow'), 'a correction with no --correction-from and no flaw id'),
                       (('--task', 't', '--outcome', 'success', '--correction', 'P26: too slow'), 'a correction with no --correction-from'),
                       (('--task', 't', '--outcome', 'success', '--correction', 'too slow', '--correction-from', 'x'), 'a correction with no flaw id'),
                       (('--task', 't', '--outcome', 'success', '--correction', 'ZZ9: too slow', '--correction-from', 'x'), 'an unknown flaw id'),
                       (('--task', 't', '--outcome', 'success', '--correction', 'P26: too slow', '--correction-from', 'albert'), 'albert with no --source'),
                       (('--task', 't', '--outcome', 'success', '--correction', 'P26: too slow', '--correction-from', 'albert', '--source', 'nocolon'), 'albert with a bad --source')):
        r = run('scripts/retro.py', *args); err = (r.stderr + r.stdout).strip()
        ok(r.returncode == 2 and 'Traceback' not in err and len(err.splitlines()) == 1, f'retro {what}: one plain line, rc 2 (got rc {r.returncode}: {err[:120]})')
    # i463-i470 (28 Dec 2026): six bare answers of 23 Dec were filed as corrections and waited in the coach's inbox with nothing to check
    say = lambda words: run('scripts/retro.py', '--task', 't', '--outcome', 'success', '--correction', 'NEW: ' + words, '--correction-from', 'x')
    for words in ('Yes (Recommended)', 'Build it now', 'Not now (Recommended)', 'yes, you can work on that provision for the first version.', 'Yes...', 'YES is the answer'):
        r = say(words); ok(r.returncode == 2 and 'not a correction' in r.stderr + r.stdout, f'an answer is refused as a correction: {words}: {r.stdout}{r.stderr}')
    ok(not list((S / 'learning/retros').glob('*.jsonl')), 'a refused retro writes nothing')
    for words in ('too slow', 'No, the chart is wrong', 'Yes but the labels are too small', 'yes, you can keep it but not the red border'):
        r = say(words); ok(r.returncode == 0, f'a short correction is still taken: {words}: {r.stderr[-150:]}')
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()

    # ---- 3. Albert's exact words: only with a source that quotes them (R16)
    r = run('scripts/retro.py', '--task', 'a', '--outcome', 'partial', '--correction', 'NEW: The labels are far too small on a phone and the chart is hard to read.',
            '--correction-from', 'albert', '--source', 'content/x/status.md:2'); ok(r.returncode == 0, 'retro with a real source: ' + r.stderr[-150:])
    T1, T2, T3, T4, T5 = ('TEST ONLY not Albert: make the intro louder', 'TEST ONLY not Albert: add a red border', 'TEST ONLY not Albert: use blue buttons',
                          'TEST ONLY not Albert: make it red', 'TEST ONLY not Albert: use green headers')
    (S / 'learning/witness.md').write_text(T3 + '\n')                                                                               # the words ARE in the file, but it is a barred witness
    retro_json('2026-12-11', [T1], sources={T1: 'albert'}, flaws={T1: 'NEW'}, task='nosource')                                       # says albert, gives no source
    retro_json('2026-12-12', [T2], sources={T2: 'albert'}, flaws={T2: 'NEW'}, refs={T2: 'content/x/status.md:2'}, task='wrongsource')  # a source that does not hold the words
    retro_json('2026-12-12', [T3], sources={T3: 'albert'}, flaws={T3: 'NEW'}, refs={T3: 'learning/witness.md:1'}, task='barred')        # a retro cannot witness itself
    r = run('scripts/retro.py', '--task', 'o', '--outcome', 'success', '--correction', 'NEW: ' + T5, '--correction-from', 'an outside AI'); ok(r.returncode == 0, 'outside AI correction accepted: ' + r.stderr[-150:])
    run('scripts/retro.py', '--json', json.dumps({'task': 'z', 'outcome': 'success', 'model': 'other', 'branch': 'x', 'utc': '2030-01-02T00:00:00+00:00', 'corrections': [T4],
                                                  'correction_flaws': {T4: 'NEW'}, 'correction_sources': {T4: 'albert'}, 'correction_refs': {T4: 'content/x/status.md:2'}}))   # an imported retro
    T6 = 'TEST ONLY not Albert: shorten the title'
    (S / 'pipeline/qa').mkdir(parents=True); (S / 'pipeline/qa/reviewer_prompt.md').write_text('You are a reviewer. Quote: "' + T6 + '"\n')      # a reviewer prompt that merely contains the words
    r = run('scripts/retro.py', '--task', 'p', '--outcome', 'partial', '--correction', 'NEW: ' + T6, '--correction-from', 'albert', '--source', 'pipeline/qa/reviewer_prompt.md:1')
    ok(r.returncode == 0 and 'not a place where his words are recorded' in r.stderr, 'retro says in one plain line why a prompt is not a witness: ' + r.stderr[-200:])
    r = run('scripts/learn.py'); ok(r.returncode == 0, 'learn runs: ' + r.stderr[-200:])
    p1, p2, p3 = part(EX), part(OURS), part(NOT)
    ok('far too small on a phone' in p1 and 'source: content/x/status.md line 2' in p1, "a correction with a source that quotes it is filed under Albert's exact words: " + corr()[-400:])
    ok('make the intro louder' not in p1 and 'make the intro louder' in p2, "a correction with no source is NOT filed as Albert's exact words (part 2)")
    ok('add a red border' not in p1 and 'add a red border' in p2, "a source that does not hold the words does not make them his exact words")
    ok('use blue buttons' not in p1 and 'use blue buttons' in p2, 'a retro cannot witness itself (learning/ is barred as a source)')
    ok('shorten the title' not in p1 and 'shorten the title' in p2 and 'not a place where his words are recorded' in p2, 'a reviewer prompt as the source is filed in our words, never as his exact words (G5): ' + p2[-300:])
    ok('use green headers' in p3 and 'use green headers' not in p1 + p2, 'a correction from an outside AI is filed Not from Albert')
    # i505: the same retro digested twice (processed.txt set back after a merge) files its line once
    before = corr(); pro = S / 'learning/processed.txt'; ids = pro.read_text(); inbox = (S / 'evals/INBOX.md').read_text(); pro.write_text(''); run('scripts/learn.py')
    ok(ids and corr() == before, f'a second digest wrote {len(corr().splitlines()) - len(before.splitlines())} correction line(s) again'); pro.write_text(ids); (S / 'evals/INBOX.md').write_text(inbox)
    ok('make it red' in p3 and 'make it red' not in p1 + p2, 'an imported retro is filed Not from Albert even if it says albert')
    r = run('scripts/learn.py', '--verify-corrections'); ok(r.returncode == 0 and '0 problem' in r.stdout, 'verify-corrections passes on honest lines: ' + r.stdout[-150:])
    t = corr(); (S / 'memory/CORRECTIONS.md').write_text(t.replace('far too small on a phone', 'much too small on a phone'))
    r = run('scripts/learn.py', '--verify-corrections'); ok(r.returncode == 1 and 'not in content/x/status.md' in r.stdout, 'verify-corrections fails when his words were changed')
    (S / 'memory/CORRECTIONS.md').write_text(t)

    # ---- 4. repeats (R17): by flaw id, exactly; and by word overlap
    def reset():
        for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
        (S / 'learning/processed.txt').write_text('')
    reset()
    one('2026-12-13', 'the opening is too slow', 'P26', 'open1'); one('2026-12-14', 'pace drags at the start', 'P26', 'open2'); one('2026-12-14', 'numbers flash by too fast', 'P27', 'fast')
    run('scripts/learn.py'); u = queue_urgent()
    ok('- repeated correction x2: P26' in u, 'the same flaw id on two days is Urgent as "repeated correction x2: P26": ' + u[:300])
    ok('P27' not in u, 'a flaw id seen once is not a repeat')
    one('2026-12-14', 'again numbers go by too fast', 'P27', 'fast2')
    run('scripts/learn.py'); ok('repeated correction x2: P27' not in queue_urgent(), 'two notes in one task (same day, same branch) are not a repeat')
    (S / 'learning/RESOLVED.md').write_text('# Resolved\n- P26 :: pace_check floor :: 2026-12-14\n')
    run('scripts/learn.py'); ok('repeated correction x2: P26' not in queue_urgent(), 'a flaw with a recorded fix is not Urgent for what happened before the fix')
    one('2026-12-15', 'opening slow again', 'P26', 'open3')
    run('scripts/learn.py'); ok('repeated correction x1: P26' in queue_urgent(), 'the same flaw again after its fix is Urgent')
    (S / 'learning/RESOLVED.md').write_text('# Resolved\n- P26 :: pace_check floor :: 2026-12-14\n- P26 :: fixed again :: 2026-12-15\n')
    run('scripts/learn.py'); ok('repeated correction x1: P26' not in queue_urgent(), 'a second, later fix line counts (the latest date; 17 Dec 2026, PL69 fixed twice)')
    (S / 'learning/RESOLVED.md').write_text('# Resolved\n'); reset()
    a, b, c = 'the chart labels are too small to read on a phone', 'on a phone the chart labels are far too small', 'add a gold border around every thumbnail'
    one('2026-12-13', a, 'NEW', 'n1'); one('2026-12-14', b, 'NEW', 'n2'); one('2026-12-14', c, 'NEW', 'n3')
    run('scripts/learn.py'); u = queue_urgent()
    ok('repeated correction x2: NEW (similar wording' in u and 'chart labels' in u, 'two NEW corrections with strongly overlapping words are flagged: ' + u[:300])
    ok('gold border' not in u, 'an unrelated NEW correction is not flagged')

    # a repeat the gate log records ("repeat-of:"): Urgent while no check or golden case names the flaw id
    reset(); (S / 'scripts/zz_check.py').write_text('# Q77 is held by this check\n')
    with open(S / 'channel/SCRIPT_FLAWS.md', 'a') as fh: fh.write('\n| Z98 | made-up flaw for this test | x | y | z |\n| Q77 | made-up flaw for this test | x | y | z |\n')   # since 17 Dec 2026 only ids that exist count
    (S / 'evals/gate_log.csv').write_text('date,video,section,agent,rounds,first_pass,escaped,found_by,note\n'
        '2026-12-14,v,s,voice-producer,,,1,Albert,"opening v1: not joined up (Z98); repeat-of: PL 24"\n2026-12-14,v,s,voice-producer,,,1,Albert,"opening: bad intro (Q77); repeat-of: PL 3"\n')
    run('scripts/learn.py'); u = queue_urgent()
    ok('repeated correction x2: Z98' in u, 'a repeat-of row in the gate log whose flaw id no check names is Urgent: ' + u[:300])   # Z98 is made up: a real id (V13 until 15 Dec 2026) gets a check and stops being an example
    ok('Q77' not in u, 'a repeat-of row whose flaw id a check names is not Urgent')
    (S / 'evals/gate_log.csv').write_text('date,video,section,agent,rounds,first_pass,escaped,found_by,note\n')

    # ---- 5. the inbox: due dates, OVERDUE, duplicates, handled only by a real check (R18, R19)
    inbox = S / 'evals/INBOX.md'
    inbox.write_text('# Inbox\n\n| id | date | source | agent | suggestion | flaw ID | seen | status/decision |\n|---|---|---|---|---|---|---|---|\n'
                     '| i001 | 2026-01-01 | s | fact-checker | check every first-time claim at quarter and year level | N20 |  | open |\n'
                     '| i002 | 2026-01-01 | s | scout | something already handled | NEW |  | check: test:tests/test_learn_flow.py (failed without the fix: removed the feature, test went red) |\n')
    r = run('scripts/evals.py', 'inbox', '--count'); ok(r.stdout.strip() == 'inbox: 1 open, 1 overdue, 0 due in 3 days', 'inbox --count is ONE line; an old open row (no due column yet) is overdue: ' + r.stdout.strip())
    r = run('scripts/evals.py', 'inbox'); ok('OVERDUE' in r.stdout and 'i001' in r.stdout, 'inbox lists the overdue row')
    run('scripts/learn.py'); ok('i001' in queue_urgent() and 'OVERDUE' in queue_urgent(), 'an overdue inbox row is Urgent in the queue: ' + queue_urgent()[:200])
    (S / 'content/y/handoff').mkdir(parents=True)
    (S / 'content/y/handoff/1-fact-checker-to-x.md').write_text('a\nSuggestion: N20 flag every first claim by its unit\n')
    (S / 'content/y/handoff/2-fact-checker-to-x.md').write_text('a\nSuggestion: please check each first-time claim at quarter level and year level\n')
    (S / 'content/y/handoff/3-fact-checker-to-x.md').write_text('a\nSuggestion: caption font should be bigger on phones\n')
    r = run('scripts/learn.py'); t = inbox.read_text()
    ok('flag every first claim' not in t, 'a suggestion with an existing flaw id is not collected again')
    ok(re.search(r'\| i003 \|[^\n]*each first-time claim at quarter level[^\n]*\| near i001 \|', t) and re.search(r'\| i001 \|[^\n]*\| seen \+1, near i003 \|', t),
       'a reworded suggestion (word overlap only) is filed, marked near i001, and i001 is marked seen +1 (17 Dec 2026: never dropped on wording alone): ' + t[-700:])
    ok('caption font should be bigger' in t, 'a different suggestion is collected')
    new_row = [l for l in t.splitlines() if 'caption font' in l][0]
    due = new_row.strip().strip('|').split(' | ')[-1].strip()
    ok(re.fullmatch(r'\d{4}-\d\d-\d\d', due) and 6 <= (datetime.date.fromisoformat(due) - clock.today()).days <= 8, f'a new row gets a due date of filed + 7 days (got {due})')
    r = run('scripts/evals.py', 'inbox', '--count'); ok(r.stdout.strip() == 'inbox: 3 open, 1 overdue, 0 due in 3 days', 'the new rows are open and not overdue: ' + r.stdout.strip())
    r = run('scripts/evals.py', 'inbox', 'close', 'i001', '--check', 'test:tests/nope.py', '--failed-without', 'removed it and the test failed'); ok(r.returncode != 0, 'close refuses a test file that does not exist')
    r = run('scripts/evals.py', 'inbox', 'close', 'i001', '--check', 'golden:ai_tells/zzz99', '--failed-without', 'removed it and the case failed'); ok(r.returncode != 0, 'close refuses a golden case that does not exist')
    r = run('scripts/evals.py', 'inbox', 'close', 'i001', '--check', 'test:tests/test_learn_flow.py'); ok(r.returncode != 0, 'close refuses a check with no "failed without the fix" line')
    r = run('scripts/evals.py', 'inbox', 'close', 'i001', '--check', 'test:tests/test_learn_flow.py', '--failed-without', 'removed the feature, the test went red'); ok(r.returncode == 0, 'close accepts a real test with the proof line: ' + r.stderr[-120:])
    r = run('scripts/evals.py', 'inbox', 'drop', 'i001', '--reason', 'x'); ok(r.returncode != 0, 'drop needs the reason and who decided')
    r = run('scripts/evals.py', 'inbox', '--count'); ok(r.stdout.strip() == 'inbox: 2 open, 0 overdue, 0 due in 3 days', 'a closed row is no longer open or overdue: ' + r.stdout.strip())
    # lessons_review L3: two rows closed as duplicates of a row that did not hold their lesson had no way back but a hand edit
    keep = inbox.read_text(); later = (clock.today() + datetime.timedelta(days=9)).isoformat(); row = lambda: next(l for l in inbox.read_text().splitlines() if l.startswith('| i001 '))
    run('scripts/evals.py', 'inbox', 'dup', 'i001', '--of', 'i002'); ok('| duplicate: i002 |' in row(), 'i001 is a duplicate first')
    for bad_args in (('--due', later, '--by', 'coach'), ('--due', clock.today().isoformat(), '--why', 'a real reason', '--by', 'coach'), ('--due', 'soon', '--why', 'a real reason', '--by', 'coach'), ('--due', later, '--why', 'a real reason')):
        r = run('scripts/evals.py', 'inbox', 'move', 'i001', *bad_args); ok(r.returncode == 1 and '| duplicate: i002 |' in row(), f'move refuses {bad_args}: {r.returncode}')
    r = run('scripts/evals.py', 'inbox', 'move', 'i001', '--due', later, '--why', 'its lesson is not in that row', '--by', 'coach')
    ok(r.returncode == 0 and f'| open | {later} |' in row() and 'coach: its lesson is not in that row (due was ' in row() and 'reopened, it was duplicate: i002)' in row(), 'move opens it again and says what it was: ' + row() + r.stderr[-200:])
    r = run('scripts/evals.py', 'inbox', '--count'); ok(r.stdout.startswith('inbox: 3 open, 0 overdue'), 'and it counts as open: ' + r.stdout); inbox.write_text(keep)
    inbox.write_text(inbox.read_text().replace('test:tests/test_learn_flow.py (failed', 'test:tests/gone.py (failed'))
    r = run('scripts/evals.py', 'inbox'); ok('PROBLEM' in r.stdout and 'i001' in r.stdout, 'a check row whose id does not exist is reported as a problem')
    run('scripts/learn.py'); ok('inbox: i001' in queue_urgent(), 'and it is Urgent in the queue')

    # ---- 6. the lesson cards are generated, idempotent, free of clock time, at most 12 lines (R20)
    (S / 'evals/gate_log.csv').write_text('date,video,section,agent,rounds,first_pass,escaped,found_by,note\n2026-12-14,v,s,showrunner,,,1,Albert,NEW process: a lot of mistakes\n')   # an OLD file, no report_sha256
    r = run('scripts/evals.py', 'cards', '--write'); ok(r.returncode == 0, 'cards --write runs: ' + r.stderr[-150:])
    cards = {p.name: p.read_bytes() for p in (S / 'learning/agents').glob('*.md')}
    ok(len(cards) >= 14, f'a card per agent ({len(cards)})')
    r = run('scripts/evals.py', 'cards', '--write'); ok('wrote 0 of' in r.stdout and {p.name: p.read_bytes() for p in (S / 'learning/agents').glob('*.md')} == cards, 'cards --write twice changes no file: ' + r.stdout.strip())
    ok(all(len(b.decode().splitlines()) <= 12 for b in cards.values()), 'every card is at most 12 lines')
    ok(not any(re.search(r'\b\d{1,2}:\d\d\b', b.decode()) for b in cards.values()), 'no card carries a clock time')
    sr = cards['showrunner.md'].decode()
    for needle in ('review.py launch', 'approve.py', 'ship.sh', 'engine.py', 'review.py save'):
        ok(needle in sr, f'the showrunner card names the command {needle} that prevents its own failures')
    ok(sr.count('now prevented by') == 6, 'the showrunner card carries its six own failures of 14 Dec: ' + str(sr.count('now prevented by')))
    ok(run('scripts/evals.py', 'cards', '--check').returncode == 0, 'cards --check passes on fresh cards')
    (S / 'learning/agents/scout.md').write_text((S / 'learning/agents/scout.md').read_text() + '- a stale hand edit\n')
    r = run('scripts/evals.py', 'cards', '--check'); ok(r.returncode == 1 and 'scout.md' in r.stdout, 'cards --check FAILS when a committed card differs from a fresh build: ' + r.stdout.strip())
    run('scripts/evals.py', 'cards', '--write'); ok(run('scripts/evals.py', 'cards', '--check').returncode == 0, 'cards --write repairs it')
    r = run('scripts/evals.py', 'lessons', '--write'); ok(r.returncode == 0, 'lessons --write runs: ' + r.stderr[-150:])
    idx = (S / 'evals/LESSONS_INDEX.md').read_bytes(); run('scripts/evals.py', 'lessons', '--write'); ok((S / 'evals/LESSONS_INDEX.md').read_bytes() == idx, 'lessons --write twice changes nothing')
    ok(run('scripts/evals.py', 'lessons', '--check').returncode == 0, 'lessons --check passes when current')
    (S / 'evals/LESSONS_INDEX.md').write_text(idx.decode() + 'x\n'); ok(run('scripts/evals.py', 'lessons', '--check').returncode == 1, 'lessons --check fails when the index is stale')

    # ---- 7. gate_log: read by column NAME, with or without report_sha256 (C5)
    code = ("import sys; sys.path.insert(0, 'scripts'); import evals, json; print(json.dumps([(r['agent'], r['report_sha256'], r['escaped']) for r in evals._rows()]))")
    r = run('-c', code); ok(jl(r) == [['showrunner', '', '1']], 'an old gate_log without report_sha256 reads with the column empty: ' + (r.stdout + r.stderr)[-150:])
    (S / 'evals/gate_log.csv').write_text('date,video,section,agent,rounds,first_pass,escaped,found_by,note,kind,draft,round,score,verdict,real,who,report,report_sha256\n'
                                          '2026-12-14,v,s,showrunner,,,1,Albert,n,,,,,,,,,' + 'ab' * 32 + '\n')
    r = run('-c', code); ok(jl(r) == [['showrunner', 'ab' * 32, '1']], 'a gate_log with report_sha256 reads it by name: ' + (r.stdout + r.stderr)[-150:])
    (S / 'evals/gate_log.csv').write_text('report_sha256,agent,escaped,found_by,note,date,video,section,rounds,first_pass\n' + 'cd' * 32 + ',scout,2,Albert,n,2026-12-14,v,s,,\n')            # another column order
    r = run('-c', code); ok(jl(r) == [['scout', 'cd' * 32, '2']], 'the column order does not matter: ' + (r.stdout + r.stderr)[-150:])
    r = run('scripts/evals.py', 'scorecard'); ok(r.returncode == 0 and 'scout' in r.stdout, 'the scorecard reads either shape: ' + r.stderr[-150:])
    code2 = ("import sys; sys.path.insert(0, 'scripts'); import evals; (evals.ROOT/'content/v').mkdir(parents=True, exist_ok=True); (evals.ROOT/'content/v/rep.md').write_text('saved review text\\n');"
             "evals.log_review('v','4. Script cold review','cold-reviewer','cold','draft1',1,'90','PASS',0,'t','rep.md'); evals.log_review('v','s','cold-reviewer','fact','draft1',2,'','PASS',0,'t','')")
    run('-c', code2); rows = list(csv.DictReader(open(S / 'evals/gate_log.csv')))
    ok(len(rows) >= 3 and rows[-2].get('report_sha256') == hashlib.sha256(b'saved review text\n').hexdigest() and rows[-1].get('report_sha256') == '', 'log_review fills report_sha256 from the saved file, empty when there is none')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('learn flow test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('learn flow test: all good')
