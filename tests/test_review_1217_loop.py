#!/usr/bin/env python3
"""The learning loop after the fresh review of 17 Dec 2026 (coach). Runs in scratch copies; nothing real is written. Each block fails with its fix
removed (shown by scratch revert on 17 Dec 2026, see the coach's handoff):
  1 evals.similar no longer merges a short lesson into a long unrelated row (agent names, a leading '<agent>:' and words like never / check / test /
    lesson / video are not content; the overlap must be a quarter of the LONGER text too). Five INBOX pairs stay apart; true duplicates still match.
    A match on wording only files a new row 'near iNNN' and marks the near row 'seen +1' (never dropped silently).
  2 flaw ids: only ids that exist (SCRIPT_FLAWS' ID column, PILOT_LESSONS rows as PL<n>); R13, H100, H264, Q3, C6 are not ids. They are read in the
    order mentioned (review.py files the FIRST one named). A flaw id held only by a CLOSED row files a new row 'recurrence of iNNN'.
  3 lesson cards: own failures, Albert's findings, open rows, then caught-by-check rows; checked rows are cut first; a long open row keeps what is
    still missing ('but no test ...').
  4 the retro's fingerprint survives learn.py and state.py write (every generated file is left out of scripts/fingerprint.sh).
  5 learn.py rebuilds the cards when it adds a row (cards --check stays green) and ticks a guardrail idea whose INBOX row is closed.
  6 .github/workflows/learn.yml commits nothing and opens no PR: contents read, issues write, a dry run, an issue."""
import datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import clock
bad = []
def ok(c, m):
    if not c: bad.append(m)

# real INBOX texts (17 Dec 2026), fixed here so the test does not move when the inbox does
T = {
 'i006': "Flag spec.py text matching phrases deleted from script.md since the last reviewed draft; stamp should cover spec.py; screen 'first' cards carry attribution (N20)",
 'i007': "Add spec.py's sha to the stamp and REVIEWED-VERSION",
 'i012': "NEW. Add spec.py's sha to `versions.py stamp` and to REVIEWED-VERSION so a screen-card edit after a fact review shows up like a script edit.",
 'i002': "Refuse to launch a cold review unless ai_tells.py and fact_diff.py outputs are attached with the stamp (the showrunner launched one without them, 14 Dec)",
 'i013': "make the launch step refuse to start a reviewer unless ai_tells.py and fact_diff.py outputs are attached with the stamp (NEW; evidence: this brief had neither).",
 'i025': "showrunner: launch each reviewer as its own card, never with a wider tool list (register S-055)",
 'i036': "listen_check flagged 40 of 114 body sentences \"to listen to\" (rushed or flat endings) and no rule says what happens next (PILOT_LESSONS 75). Proposal, ours, not in force: re-voice or re-pick before the render every UNCLEAR? on a name or number and every rushed or flat ending on the last sentence of a paragraph or chapter; the rest go to Albert's watch as a list with times. QUESTION for Albert: which flags must be re-voiced before a render, and which may wait for your watch? Not a check until he answers (a new rule needs his yes).",
 'i040': "An incomplete word near 10:00 reached Albert (our reading: passage 57, \"CUDA\" heard as \"Cootie\"); listen_check lists such words only as to-listen and the 16 Dec body listen-back was not saved in audits/ (PILOT_LESSONS 77). Idea to test: listen_check FAILs (or the voice producer must re-pick) a flagged line whose mismatched word is a known name or product (pipeline/voice/known_names.txt); tie to i036",
 'i049': "listen_check flags NUMBER? mismatches",
 'i055': "card conflicts to settle (register S-177): story-editor and metadata.json, the scriptwriter's lists, hook boxes owned twice, the analyst's missing tool; builder F's unfiled proposals i-F3, i-F4, i-F5, i-F7",
 'i058': "The repo check never ran in CI and nothing named the next step across videos",
 'i059': "Old versions piled up on Hugging Face and no step cleared them (Albert, 13 Dec): media_prune.py plan / apply exists, but nothing checks the box is done before the next video",
 'i033': "Estimate held pictures from the plan and the voice timings before filming: 8 s+ into a chapter break FAILs, 5 s+ WARNs (PILOT_LESSONS 71: the 7:37 hold, 9.4 s into Chapter 4, was found only after a 40-minute render). Built: pipeline/qa/plan_holds.py, run by contract_check --stage render (HOLDS) and render_video.py.",
}
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    for d in ('scripts', 'learning', 'memory', 'evals', '.claude', 'channel', 'ops', 'pipeline', 'tests'):
        shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__', '*.wav', '*.mp4', '*.mp3', '*.png', '*.jpg', '*.npy'))
    (S / 'content').mkdir()
    for f in (S / 'learning/retros').glob('*.jsonl'): f.unlink()
    (S / 'learning/processed.txt').write_text('')
    def run(*a): return subprocess.run([sys.executable, *a], cwd=S, capture_output=True, text=True, timeout=300)
    def py(code): r = run('-c', "import sys, json; sys.path.insert(0, 'scripts'); import evals\n" + code); return r.stdout.strip() + r.stderr[-400:]
    HEAD = '# Inbox\n\n| id | date | source | agent | suggestion | flaw ID | seen | status/decision | due |\n|---|---|---|---|---|---|---|---|---|\n'
    inbox = S / 'evals/INBOX.md'
    today = clock.today(); D = today.isoformat(); due7 = (today + datetime.timedelta(days=7)).isoformat()
    (S / 'tests/_t.json').write_text(json.dumps(T))

    # ---- 1. similar: short lessons no longer merge into long unrelated rows
    out = py("T = json.load(open('tests/_t.json'))\n"
             "for a, b in [('i007','i006'),('i049','i036'),('i049','i040'),('i055','i025'),('i059','i058'),('i012','i007'),('i013','i002')]: print(a, b, evals.similar(T[a], T[b]))")
    for pair in ('i007 i006', 'i049 i036', 'i049 i040', 'i055 i025', 'i059 i058'):
        ok(f'{pair} False' in out, f'{pair} must stay distinct (similar() is False): ' + out)
    for pair in ('i012 i007', 'i013 i002'):
        ok(f'{pair} True' in out, f'{pair} are the same lesson and must still match: ' + out)
    out = py("print(sorted(evals.content_words('voice-producer: never check the lesson in the video after the test')))")
    ok(out == '[]', "agent names, '<agent>:' and never/check/lesson/video/after/test are not content words: " + out)
    inbox.write_text(HEAD + f"| i001 | {D} | s | render-engineer | {T['i033']} | PL71 |  | open | {due7} |\n"
                            f"| i002 | {D} | s | voice-producer | listen_check flags NUMBER? mismatches on spoken numbers | NEW | seen | open | {due7} |\n")
    out = py("print(evals.inbox_add('x', 'voice-producer', 'voice-producer: the hook voice must be re-made with the new dates before the render'))")
    ok(out == 'i003', 'a short voice-producer lesson is not swallowed by the long render row: ' + out)
    out = py("print(evals.inbox_add('x', 'voice-producer', 'listen_check flags NUMBER? mismatches'))")
    t = inbox.read_text()
    ok('i004' in out and 'near i002' in out, 'a lesson matched only by wording is filed and the match is printed: ' + out)
    ok(re.search(r'\| i002 \|[^\n]*seen; seen \+1, near i004 \|', t) and re.search(r'\| i004 \|[^\n]*\| near i002 \| open \|', t), "near row marked 'seen +1, near i004'; the new row 'near i002': " + t[-600:])

    # ---- 2. flaw ids: only real ones, in mention order; a closed row's id -> recurrence
    out = py("print(evals.flaw_list('R13 at H100 with H264, Q3 and C6')); print(evals.flaw_list('see V14, then F29 and PILOT_LESSONS 76, V14 again'))")
    ok(out.splitlines()[:2] == ['[]', "['V14', 'F29', 'PL76']"], 'only ids in SCRIPT_FLAWS / PILOT_LESSONS, in the order mentioned: ' + out)
    rv = (S / 'scripts/review.py').read_text()
    ok('ids = evals.flaw_list(s)' in rv and 'sorted(evals.flaw_set(s))' not in rv, 'review.py files a Suggestion under the first id MENTIONED (evals.flaw_list), not the first alphabetically')
    inbox.write_text(HEAD + f"| i001 | {D} | s | voice-producer | dates said as a bare number | PL76 | seen | check: test:tests/test_lessons_inbox.py (failed without the fix: x) | {due7} |\n")
    out = py("print(evals.inbox_add('x', 'voice-producer', 'a date was rushed again in the new body', flaw='PL76'))")
    ok(out.endswith('i002') and 'recurrence of i001' in inbox.read_text(), 'a flaw id held only by a CLOSED row files a new row marked recurrence: ' + out + inbox.read_text()[-300:])
    out = py("print(evals.inbox_add('x', 'voice-producer', 'yet another wording of the rushed dates', flaw='PL76'))")
    ok(out == 'None', 'with an OPEN row for the id nothing new is filed: ' + out)
    out = py("print(evals.inbox_add('x', 'voice-producer', 'hook re-voiced at R13 pace', flaw='R13'))")
    ok(out.endswith('i003'), "'R13' is not a flaw id, so it matches no row: " + out)

    # ---- 3. lesson cards: Albert's findings and open rows before checked rows; what is missing stays on the line
    rows = ''.join(f"| i{n:03d} | {D} | s | voice-producer | checked lesson number {n} about takes | NEW | seen | check: test:tests/test_lessons_inbox.py (failed without the fix: x) | {due7} |\n" for n in range(1, 10))
    i057 = "The channel's voice clip (fenrir_ref.wav) lived in one workspace: it is in git and brand/voice/ on Hugging Face and launch_job.py fetches it and records where it came from in the job spec, but no test names the lesson: a test that a fresh copy without the clip fetches it or stops"
    inbox.write_text(HEAD + rows + f"| i010 | {D} | s | voice-producer | {i057} | PL56 | seen | open | {due7} |\n")
    (S / 'evals/gate_log.csv').write_text('date,video,section,agent,rounds,first_pass,escaped,found_by,note\n'
        + ''.join(f'2026-12-1{k},v,7. Voice,voice-producer,,,1,Albert,"finding {k} from Albert about the voice"\n' for k in (5, 6)))
    run('scripts/evals.py', 'cards', '--write'); card = (S / 'learning/agents/voice-producer.md').read_text(); L = card.splitlines()
    ok(len(L) <= 12, 'a card is at most 12 lines: ' + str(len(L)))
    ia = [i for i, l in enumerate(L) if l.startswith('- Albert')]; io = [i for i, l in enumerate(L) if l.startswith('- i010')]; ic = [i for i, l in enumerate(L) if '-> check:' in l]
    ok(len(ia) == 2 and io and ic and max(ia) < io[0] < min(ic), "Albert's findings, then open rows, then checked rows, all kept, checked rows cut: " + card)
    ok(io and 'but no test names the lesson' in L[io[0]] and len(L[io[0]]) < 220, 'a clipped open row keeps what is still missing: ' + (L[io[0]] if io else card))

    # ---- 5. learn.py: cards rebuilt after an added row; a guardrail idea ticked when its row closes
    inbox.write_text(HEAD + f"| i001 | {D} | s | coach | idea one closed | NEW |  | dropped: built; decided by coach | {due7} |\n")
    (S / 'learning/GUARDRAIL_IDEAS.md').write_text('## Ideas\n- [ ] 2026-12-10 · idea one closed -> evals/INBOX.md i001 _(b, m)_\n')
    run('scripts/evals.py', 'cards', '--write')
    r = run('scripts/retro.py', '--task', 't', '--outcome', 'partial', '--agent', 'qc-inspector', '--gotcha', 'Quokka frames drift when the zebra palette swaps mid scene')
    ok(r.returncode == 0, 'retro written: ' + r.stderr[-200:])
    run('scripts/learn.py')
    ok('Quokka frames drift' in inbox.read_text(), 'learn.py filed the gotcha as an INBOX row')
    r = run('scripts/evals.py', 'cards', '--check')
    ok(r.returncode == 0, 'after learn.py adds a row the lesson cards are current (learn.py rebuilt them): ' + r.stdout[-200:])
    gi = (S / 'learning/GUARDRAIL_IDEAS.md').read_text()
    ok('- [x] 2026-12-10 · idea one closed' in gi and 'done: i001 dropped' in gi, 'an idea whose INBOX row is closed is ticked: ' + gi)
finally: shutil.rmtree(tmp, ignore_errors=True)

# ---- 4. the fingerprint survives the digest and the state write (a clone of this repo with the working copy laid over it)
if shutil.which('git') and (ROOT / '.git').exists():
    tmp = pathlib.Path(tempfile.mkdtemp()); C = tmp / 'c'
    try:
        g = lambda *a, cwd=C: subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, timeout=300)
        g('clone', '-q', '--local', str(ROOT), str(C), cwd=tmp)   # 20 Dec 2026: --local (hardlinked objects; they never change): a --no-hardlinks copy of the 7.8 GB object store no longer fits on the workspace disk
        g('checkout', '-q', subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip())
        st = subprocess.run(['git', 'status', '--porcelain', '-uall'], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
        for l in st:                                  # the working copy as it is now (in CI: nothing)
            p = l[3:].split(' -> ')[-1].strip('"')
            src, dst = ROOT / p, C / p
            if src.is_file(): dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
            elif not src.exists() and dst.exists(): dst.unlink()
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(C))
        r = lambda *a: subprocess.run([sys.executable, *a], cwd=C, capture_output=True, text=True, timeout=600, env=env)
        fp = lambda: subprocess.run(['bash', 'scripts/fingerprint.sh', str(C)], cwd=C, capture_output=True, text=True).stdout.strip()
        x = r('scripts/retro.py', '--task', 'fingerprint test', '--outcome', 'success', '--agent', 'qc-inspector',
              '--gotcha', 'Okapi caption frames jitter when the gamma table reloads between chapters')
        ok(x.returncode == 0, 'retro in the clone: ' + x.stderr[-200:])
        rec = json.loads(sorted((C / 'learning/retros').glob('*.jsonl'), key=lambda f: f.stat().st_mtime)[-1].read_text().splitlines()[-1])
        ib0 = (C / 'evals/INBOX.md').read_text()
        y = r('scripts/learn.py'); z = r('scripts/state.py', 'write'); w = r('scripts/evals.py', 'lessons', '--write')
        ok((C / 'evals/INBOX.md').read_text() != ib0, 'learn.py changed evals/INBOX.md in the clone (the case the fingerprint must ignore): ' + y.stdout[-200:])
        ok(rec.get('fingerprint') and rec['fingerprint'] == fp(), f"the retro's fingerprint still equals the repo's after learn.py, state.py write and lessons --write ({rec.get('fingerprint')} vs {fp()}): " + z.stderr[-200:])
        (C / 'channel/zz_work.md').write_text('real work\n')
        ok(fp() != rec.get('fingerprint'), 'a real file still changes the fingerprint')
    finally: shutil.rmtree(tmp, ignore_errors=True)
else: print('fingerprint block skipped: no git checkout')

# ---- 6. learn.yml commits nothing and opens no pull request
wf = (ROOT / '.github/workflows/learn.yml').read_text(); d = yaml.safe_load(wf)
perm = d.get('permissions') or {}
ok(perm.get('contents') == 'read' and perm.get('issues') == 'write' and 'pull-requests' not in perm, 'learn.yml: permissions contents read, issues write, no pull-requests: ' + str(perm))
script = '\n'.join(st.get('run', '') for job in d['jobs'].values() for st in job['steps'])
ok(not re.search(r'\bgit +(push|commit|add)\b|gh +pr\b', script), 'learn.yml runs no git add / commit / push and no gh pr')
ok('learn.py --check-urgent --dry-run' in script and 'gh issue' in script, 'learn.yml runs the dry run and opens or updates an issue')
ok(not re.search(r'\$\{\{[^}]*\}\}', script), 'learn.yml: no ${{ }} inside a run script (text reaches the shell through env only)')

if bad: print('review 1217 loop test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('review 1217 loop test: all good')
