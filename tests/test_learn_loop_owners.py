#!/usr/bin/env python3
"""The learning loop's ownership and one-ledger fixes (coach, 17 Dec 2026; Albert, 17 Dec 03:47 ET: every agent keeps learning and updating its files as it goes).
Runs in a scratch copy; nothing real is written. Each block names what it proves; each fails with its fix removed (shown by scratch revert on 17 Dec 2026):
  1 PL ids: flaw_set reads PL69 and 'PILOT_LESSONS 76'; a second row for PL69 is not filed; catchers('PL76') finds the tests that name the row.
  2 owners: learn.py takes the agent from '<agent>:'; retro.py --agent files gotchas as INBOX rows for that agent; an unknown --agent is refused.
  3 cards --check fails on an open row with agent '-' or a non-specialist.
  4 an open row whose flaw id has a newer RESOLVED fix is reported as a CANDIDATE (and stays open); --count carries 'K due in 3 days'.
  5 guardrail ideas: one ledger (a closed INBOX twin = done, not listed; an open twin is one summary line; a new idea line names its row); the batched count
    is printed with the oldest date.
  6 BACKLOG: a procedure in other words counts on the existing row (evals.similar); a 2x candidate last seen 8+ days ago is flagged STALE.
  7 MEMORY: a near-duplicate gotcha is not appended, and learn.py says so.
  8 cards cut a long line at a word boundary.
  9 a gate-log repeat whose flaw id OR PILOT_LESSONS row a check names is not Urgent."""
import datetime, json, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import clock
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    for d in ('scripts', 'learning', 'memory', 'evals', '.claude', 'channel', 'ops', 'pipeline'):
        shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__', '*.wav', '*.mp4', '*.mp3', '*.png', '*.jpg'))
    shutil.copytree(ROOT / 'tests', S / 'tests', ignore=shutil.ignore_patterns('__pycache__'))
    (S / 'content').mkdir()
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
    (S / 'learning/processed.txt').write_text('')
    def run(*a, inp=None): return subprocess.run([sys.executable, *a], cwd=S, capture_output=True, text=True, timeout=300, input=inp)
    def py(code): r = run('-c', "import sys, json; sys.path.insert(0, 'scripts'); import evals\n" + code); return r.stdout.strip() + r.stderr[-300:]
    HEAD = '# Inbox\n\n| id | date | source | agent | suggestion | flaw ID | seen | status/decision | due |\n|---|---|---|---|---|---|---|---|---|\n'
    inbox = S / 'evals/INBOX.md'
    today = clock.today(); T = today.isoformat(); due7 = (today + datetime.timedelta(days=7)).isoformat()

    # ---- 1. PL ids
    out = py("print(sorted(evals.flaw_set('PL69')), sorted(evals.flaw_set('see PILOT_LESSONS 76 and PILOT_LESSONS.md row 12; F29')))")
    ok("['PL69']" in out and "['F29', 'PL12', 'PL76']" in out, 'flaw_set reads PL69 and PILOT_LESSONS N as PL<n>: ' + out)
    inbox.write_text(HEAD + f'| i001 | {T} | s | coach | Are you self learning and updating our rules | PL69 |  | open | {due7} |\n')
    out = py("print(evals.inbox_add('x', 'coach', 'a wholly different sentence about thumbnails and fonts', flaw='PL69'))")
    ok(out == 'None', 'a second inbox_add with flaw PL69 is not filed (same flaw id): ' + out)
    out = py("print(evals.catchers('PL76'))")
    ok(out not in ('[]', 'None') and 'test_pipeline_spoken_dates.py' in out, "catchers('PL76') finds the files that name PILOT_LESSONS 76: " + out)

    # ---- 2. owners from '<agent>:' and from retro.py --agent
    inbox.write_text(HEAD)
    r = run('scripts/retro.py', '--task', 't', '--outcome', 'partial', '--agent', 'nobody-at-all', '--gotcha', 'g')
    ok(r.returncode == 2 and 'not a specialist' in r.stderr, 'retro.py refuses an --agent that is not in evals/levels.yaml: ' + r.stderr[-150:])
    r = run('scripts/retro.py', '--task', 't', '--outcome', 'partial', '--agent', 'voice-producer', '--agent', 'qc-inspector',
            '--gotcha', 'Whisper small turns a spoken ordinal date into digits so its text proves nothing about the form',
            '--guardrail', 'art-director: every chart bar stays inside the frame at its true scale',
            '--guardrail', 'a guardrail idea that names no agent in front of it about tempo of captions')
    ok(r.returncode == 0, 'retro.py --agent accepted: ' + r.stderr[-200:])
    rec = json.loads((list((S / 'learning/retros').glob('*.jsonl'))[0]).read_text().splitlines()[-1])
    ok(rec.get('agents') == ['voice-producer', 'qc-inspector'], 'the retro records its agents: ' + str(rec.get('agents')))
    run('scripts/learn.py'); t = inbox.read_text()
    row = lambda needle: next((l for l in t.splitlines() if needle in l), '')
    ok('| voice-producer |' in row('Whisper small turns') and 'also: qc-inspector' in row('Whisper small turns'), 'a gotcha of a retro with --agent is an INBOX row for that agent: ' + row('Whisper small')[:200])
    ok('| art-director |' in row('every chart bar stays'), "a guardrail idea's leading 'art-director:' sets the owner: " + row('every chart bar')[:160])
    ok('| voice-producer |' in row('names no agent in front'), "an idea with no '<agent>:' goes to the retro's first --agent: " + row('names no agent')[:160])
    gi = (S / 'learning/GUARDRAIL_IDEAS.md').read_text()
    rid = re.search(r'\| (i\d+) \|[^\n]*every chart bar stays', t).group(1)
    ok(re.search(rf'every chart bar stays[^\n]*INBOX\.md {rid}\b', gi), 'the new idea line in GUARDRAIL_IDEAS.md names its INBOX row: ' + gi[-300:])

    # ---- 3. cards --check: every open row has a specialist
    inbox.write_text(HEAD + f'| i001 | {T} | s | - | an unowned lesson about captions | NEW |  | open | {due7} |\n'
                            f'| i002 | {T} | s | builder | a lesson owned by a template agent | NEW |  | open | {due7} |\n')
    run('scripts/evals.py', 'cards', '--write'); r = run('scripts/evals.py', 'cards', '--check')
    ok(r.returncode == 1 and 'i001' in r.stdout and 'i002' in r.stdout, "cards --check fails on open rows with agent '-' or a non-specialist: " + r.stdout[-300:])
    inbox.write_text(inbox.read_text().replace('| - |', '| scout |').replace('| builder |', '| coach |'))
    run('scripts/evals.py', 'cards', '--write'); r = run('scripts/evals.py', 'cards', '--check')
    ok(r.returncode == 0, 'cards --check passes once every open row has a specialist: ' + r.stdout[-200:])

    # ---- 4. duplicate candidates and the due-soon count
    (S / 'learning/RESOLVED.md').write_text(f'# Resolved\n- PL69 :: tests/test_lessons_inbox.py :: {T}\n')
    soon = (today + datetime.timedelta(days=2)).isoformat()
    inbox.write_text(HEAD + f'| i001 | {T} | s | coach | an older note on the same flaw | PL69 |  | open | {soon} |\n'
                            f'| i002 | {(today + datetime.timedelta(days=1)).isoformat()} | s | coach | a newer note filed after the fix | PL69 |  | open | {due7} |\n')
    r = run('scripts/evals.py', 'inbox')
    ok('CANDIDATE i001' in r.stdout and 'CANDIDATE i002' not in r.stdout, 'an open row with a RESOLVED fix dated on/after it is a CANDIDATE; a row filed after the fix is not: ' + r.stdout[-300:])
    r = run('scripts/evals.py', 'inbox', '--count')
    ok(r.stdout.strip() == 'inbox: 2 open, 0 overdue, 1 due in 3 days', 'inbox --count carries the due-in-3-days count: ' + r.stdout.strip())
    run('scripts/learn.py'); q = (S / 'learning/QUEUE.md').read_text()
    ok('inbox row i001 may already be handled' in q and '| open |' in inbox.read_text().splitlines()[4], 'the candidate is in the queue and the row stays open (not closed by itself)')

    # ---- 5. guardrail ideas: one ledger
    (S / 'learning/RESOLVED.md').write_text('# Resolved\n')
    inbox.write_text(HEAD + f'| i001 | {T} | s | coach | idea one closed | NEW |  | dropped: built; decided by coach | {due7} |\n'
                            f'| i002 | {T} | s | coach | idea two open | NEW |  | open | {due7} |\n')
    (S / 'learning/GUARDRAIL_IDEAS.md').write_text('## Ideas\n- [ ] 2026-12-10 · idea one closed -> evals/INBOX.md i001 _(b, m)_\n- [ ] 2026-12-11 · idea two open -> evals/INBOX.md i002 _(b, m)_\n'
                                                   '- [ ] 2026-12-12 · idea three never filed _(b, m)_\n- [x] 2026-12-09 · idea zero ticked _(b, m)_\n')
    r = run('scripts/learn.py'); q = (S / 'learning/QUEUE.md').read_text()
    ok('idea one closed' not in q, 'an idea whose INBOX twin is closed counts as done and is not listed')
    ok('guardrail ideas: 1 open in evals/INBOX.md (oldest 2026-12-11)' in q and 'idea two open' not in q, 'an idea with an open twin is one summary line, not a batched item: ' + q[-500:])
    ok('not yet in evals/INBOX.md' in q and 'idea three never filed' in q, 'an idea with no twin is listed to be filed')
    ok(re.search(r'batched \(oldest \d{4}-\d\d-\d\d\)', r.stdout), 'learn.py prints the batched count with the oldest date: ' + r.stdout[:200])
    ok('nothing works this queue unattended' in q, 'the queue says plainly that nothing works it unattended')

    # ---- 6. BACKLOG: matched in other words; stale 2x candidates flagged
    old = (today - datetime.timedelta(days=9)).isoformat()
    (S / '.claude/skills/BACKLOG.md').write_text('# Backlog\n\n| Candidate | Seen | Steps | Why | Status |\n|---|---|---|---|---|\n'
        f'| rebuild the review pack timeline | 1× (last {old}) | ? | from retro | candidate |\n| read ci results | 2× (last {old}) | ? | from retro | candidate |\n\n## Done\n')
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
    (S / 'learning/processed.txt').write_text('')
    run('scripts/retro.py', '--task', 't', '--outcome', 'success', '--procedure', 'review pack timeline rebuild')
    run('scripts/learn.py'); b = (S / '.claude/skills/BACKLOG.md').read_text(); q = (S / 'learning/QUEUE.md').read_text()
    ok('| rebuild the review pack timeline | 2×' in b and 'review pack timeline rebuild |' not in b, 'a procedure named in other words counts on the existing row: ' + b[-400:])
    ok(re.search(r'promote `read ci results`.*STALE: last seen ' + old, q), 'a 2x candidate last seen more than 7 days ago is flagged STALE: ' + q[-400:])

    # ---- 7. MEMORY: near-duplicates are not appended, and are reported
    m0 = (S / 'memory/MEMORY.md').read_text()
    run('scripts/retro.py', '--task', 't2', '--outcome', 'success', '--gotcha', 'Google Trends scores are relative inside one call; anchor each group on one name',
        '--gotcha', 'Quokka renders need a zebra crossing palette swap first')
    r = run('scripts/learn.py'); m1 = (S / 'memory/MEMORY.md').read_text()
    ok('Google Trends scores are relative inside one call' not in m1, 'a gotcha that repeats a MEMORY line in other words is not appended')
    ok('near-duplicate' in r.stdout and 'Google Trends' in r.stdout, 'learn.py says which line it left out and why: ' + r.stdout[-300:])
    ok('Quokka renders need a zebra crossing palette swap first' in m1, 'a new gotcha is appended')

    # ---- 8. cards cut at a word boundary
    out = py("print(evals.clip('alpha beta gamma delta epsilon', 16)); print(evals.clip('short', 16))")
    ok(out.splitlines()[:2] == ['alpha beta...', 'short'], 'clip cuts at a word boundary and adds ...: ' + out)
    long = 'word ' * 30 + 'supercalifragilistic tail'
    inbox.write_text(HEAD + f'| i001 | {T} | s | scout | {long} | NEW |  | open | {due7} |\n')
    run('scripts/evals.py', 'cards', '--write'); card = (S / 'learning/agents/scout.md').read_text()
    line = next(l for l in card.splitlines() if l.startswith('- i001'))
    ok(re.search(r'\bword\.\.\. -> no check yet', line), 'a card line ends on a whole word: ' + line)

    # ---- 9. gate-log repeats: a lesson held by either of its ids is not Urgent
    vid, row = 'V' + '77', '9' + '91'                 # built, so this file does not name them itself (catchers reads tests/)
    (S / 'scripts/zz_held.py').write_text(f'# {vid} is held here\n')
    with open(S / 'channel/SCRIPT_FLAWS.md', 'a') as fh: fh.write(f'\n| {vid} | made-up flaw for this test | x | y | z |\n')      # only ids that exist count (17 Dec 2026)
    with open(S / 'channel/PILOT_LESSONS.md', 'a') as fh: fh.write(f'\n| {row} | made-up lesson for this test | x | y |\n')
    (S / 'evals/gate_log.csv').write_text('date,video,section,agent,rounds,first_pass,escaped,found_by,note\n'
        f'2026-12-14,v,s,voice-producer,,,1,Albert,"opening: not joined ({vid}; PILOT_' f'LESSONS {row}); repeat-of: PL 24"\n')
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
    run('scripts/learn.py'); u = (S / 'learning/QUEUE.md').read_text().split('## Urgent')[1].split('## Batched')[0]
    ok('PL' + row not in u, 'a gate-log repeat whose flaw id a check names is not Urgent because its PILOT_LESSONS row is unnamed: ' + u[:300])
    (S / 'scripts/zz_held.py').unlink(); run('scripts/learn.py'); u = (S / 'learning/QUEUE.md').read_text().split('## Urgent')[1].split('## Batched')[0]
    ok('repeated correction x2: PL' + row + '/' + vid in u, 'and when no check names either id it IS Urgent: ' + u[:300])
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('learn loop owners test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('learn loop owners test: all good')

# (17 Dec 2026 audit) review.py files a reviewer's Suggestion line with the loop's own id reader, so PL ids are read
_rv = (ROOT / 'scripts/review.py').read_text() if 'ROOT' in dir() else open('scripts/review.py').read()
assert 'evals.flaw_list(s)' in _rv and "re.search(r'\\b([A-Z]\\d{1,3})\\b', s)" not in _rv, 'review.py must use evals.flaw_list for Suggestion ids (PL ids; the first id mentioned, 17 Dec 2026)'
print('review.py Suggestion ids use evals.flaw_list: ok')
