"""scripts/pre_albert.py (process audit row 13, 14 Dec 2026). Run: python3 tests/test_pre_albert.py
Builds a tiny video folder in a temp directory and runs the gate from another working directory with RELATIVE paths:
it must not crash or fail open (the old one ran ai_tells.py by a path relative to the current directory); in --opening mode it
must ask for the hook files and not for spec.py / sentences.json; an unstamped or stale fact review must FAIL; a repeated date (F29)
must FAIL; a hook voice that no longer says the hook lines must FAIL; a loud opening must FAIL and say how far from -16."""
import json, os, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
sys.path.insert(0, str(ROOT / 'tests')); import ci_part
CI_PARTS = 3      # CI runs this file in three parts (tests/ci_part.py, scripts/ci_shards.py)
PART = ci_part.Part()
def gate(folder, video, mode, cwd):
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/pre_albert.py'), folder, mode, video], capture_output=True, text=True, cwd=cwd, timeout=300)
    return p.returncode, p.stdout + p.stderr
def expect(cond, msg):
    if not cond: fails.append(msg)

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); v = d / 'content' / '2026-01-01-case'; (v / 'voice').mkdir(parents=True); (v / 'visuals').mkdir(); (v / 'audits').mkdir()
    (v / 'script.md').write_text('# t\n\n## Hook\n[note] In the year to January 2026, it sold 5 dollars.\n\n## Sources\n- none\n')
    lines = [dict(p=0, s=0, sec='Hook', text='In the year to January 2026, it sold 5 dollars.', say='x')]
    (v / 'voice/lines.json').write_text(json.dumps(lines)); (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(p=0, text=lines[0]['text'])]))
    (v / 'voice/hook_durs.json').write_text('{}'); (v / 'voice/hook_words.json').write_text('[]'); (v / 'voice/hook_mix.wav').write_bytes(b'x'); (v / 'visuals/hook_page.py').write_text('x=1\n')
    vid = d / 'loud.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=160x90:r=15:d=5', '-f', 'lavfi', '-i', 'sine=f=300:d=5', '-shortest', '-c:a', 'aac', str(vid)], check=True, timeout=120)
    if PART.takes():
        rc, out = gate(os.path.relpath(v, '/tmp'), os.path.relpath(vid, '/tmp'), '--opening', '/tmp')
        expect('Traceback' not in out and 'PRE-ALBERT:' in out, f'crashed from another working directory:\n{out[-400:]}')
        expect('FRESH: voice/sentences.json' not in out and 'FRESH: visuals/spec.py' not in out, 'opening mode asked for spec.py / sentences.json')
        expect('REVIEWED:' in out and 'no fact review' in out, f'no fact review did not fail:\n{out[-600:]}')
        expect('from -16' in out and 'LOUDNESS' in out, 'a loud opening did not fail on loudness with the distance from -16')
        expect('SAME FACT TWICE' not in out, 'a single date was flagged as said twice')
        expect('join_check' in out and 'V13' in out and 'FAIL join_check' not in out, 'the opening packet does not print the join_check (V13) line, or made it a FAIL')   # coach, 15 Dec 2026
    (v / 'audits/2026-01-01_fact_review_draft1.md').write_text('# review\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('no "Script sha:" line' in out, 'an unstamped fact review did not fail')
    import hashlib
    (v / 'audits/2026-01-01_fact_review_draft1.md').write_text('Script sha: 000000000000\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('REVIEWED:' in out and 'the script now is' in out, 'a fact review of another script did not fail')
    ss = hashlib.sha256((v / 'script.md').read_bytes()).hexdigest()[:12]
    (v / 'audits/2026-01-01_fact_review_draft1.md').write_text(f'Script sha: {ss}\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('carries no verdict' in out, 'a stamped fact review with no verdict did not fail')
    (v / 'audits/2026-01-01_fact_review_draft1.md').write_text(f'Fact integrity: FAIL\nScript sha: {ss}\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('verdict is not a pass' in out, 'a fact review that says FAIL did not fail')
    (v / 'audits/2026-01-01_fact_review_draft1.md').write_text(f'Fact integrity: PASS\nScript sha: {ss}\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('REVIEWED:' not in out, f'a current fact review still failed REVIEWED:\n{out[-500:]}')
        expect('SCORECARD: no cold review' in out and 'VIEWER-TEST: no viewer test' in out, 'no scorecard / viewer test did not fail')
    (v / 'audits/2026-01-01_scorecard.md').write_text('# Score: 90/100, fact integrity PASS\n')
    (v / 'audits/2026-01-01_value_review.md').write_text(f'Script sha: {ss}\nViewer test: PASS\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('SCORECARD: ' in out and 'no "Script sha:" line' in out, 'an unstamped scorecard did not fail')
        expect('VIEWER-TEST' not in out, 'a stamped viewer test PASS still failed')
    (v / 'audits/2026-01-01_scorecard.md').write_text(f'# Score: 84/100, fact integrity PASS\nScript sha: {ss}\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('SCORECARD: ' in out and 'is not a pass' in out, 'a scorecard of 84 did not fail')
    (v / 'audits/2026-01-01_scorecard.md').write_text(f'# Score: 86/100, fact integrity PASS\nScript sha: {ss}\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('SCORECARD' not in out, 'a stamped 86 scorecard still failed')
    # 15 Dec 2026: a notes-only edit (Sources) after a scorecard and viewer test stamped with a Spoken sha: they stay current and the gate says which sha applied
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import versions
    sp = versions.spoken_sha(v / 'script.md')
    (v / 'audits/2026-01-01_scorecard.md').write_text(f'# Score: 86/100, fact integrity PASS\nScript sha: {ss}\nSpoken sha: {sp}\n')
    (v / 'audits/2026-01-01_value_review.md').write_text(f'Script sha: {ss}\nSpoken sha: {sp}\nViewer test: PASS\n')
    (v / 'script.md').write_text((v / 'script.md').read_text().replace('- none', '- none (re-read, notes only)'))
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('SCORECARD:' not in out, 'a notes-only edit failed the scorecard')
        expect('Scorecard review file 2026-01-01_scorecard.md accepted on the SPOKEN sha' in out, f'the gate did not say the Spoken sha applied:\n{out[-700:]}')
        expect('VIEWER-TEST: 2026-01-01_value_review.md read script' in out and 'Viewer-test review file' not in out, f'review #3: the viewer test reads picture notes, so a notes-only edit must make it stale:\n{out[-700:]}')
    (v / 'audits/2026-01-01_value_review.md').write_text(f'Spoken sha: {sp}\nViewer test: PASS\n')       # review #8: an UNSTAMPED review is never rescued by a Spoken sha
    (v / 'audits/2026-01-01_scorecard.md').write_text(f'# Score: 86/100, fact integrity PASS\nSpoken sha: {sp}\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('VIEWER-TEST: 2026-01-01_value_review.md has no "Script sha:" line' in out and 'SCORECARD: 2026-01-01_scorecard.md has no "Script sha:" line' in out, f'review #8: an unstamped review was accepted on the Spoken sha:\n{out[-700:]}')
        expect('REVIEWED:' in out and 'the script now is' in out, 'the fact review was not made stale by the Sources edit')
    (v / 'audits/2026-01-01_scorecard.md').write_text(f'# Score: 86/100, fact integrity PASS\nScript sha: {ss}\nSpoken sha: {sp}\n')
    (v / 'script.md').write_text((v / 'script.md').read_text().replace('it sold 5', 'it sold 6'))
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('SCORECARD: 2026-01-01_scorecard.md read script' in out, 'a spoken edit did not fail the scorecard')
    (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(p=0, text='Something else entirely.')]))
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('no longer says what the hook lines' in out, 'a hook voice of other words did not fail')
    (v / 'script.md').write_text('# t\n\n## Hook\n[note] NVIDIA sold 5 dollars for its fiscal 2026, the year to January 2026.\n\n## Sources\n- none\n')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('SAME FACT TWICE (F29) list is not empty' in out, 'a repeated date did not fail')
    # the hook check covers EVERY hook line and the spoken form
    lines2 = lines + [dict(p=0, s=1, sec='Hook', text='A second hook line.', say='A second hook line.')]
    (v / 'voice/lines.json').write_text(json.dumps(lines2)); (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(p=0, text=lines[0]['text'])]))
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('voiced hook sentences' in out, 'a hook voiced with fewer sentences than the hook has lines did not fail')
    (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(p=0, text=lines[0]['text'], say='y'), dict(p=0, text='A second hook line.', say='A second hook line.')]))
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')
        expect('FAIL FRESH: the spoken form' in out, 'a hook voiced from another spoken form did not fail (INBOX i005; the bare words "spoken form" also appear in voice_check\'s PASS line, so the test names the FAIL line)')
    # N2: a voiced hook with no "say" cannot be compared on the spoken form: a WARN before 15 Dec 2026, a FAIL from then on
    import time, datetime
    (v / 'voice/lines.json').write_text(json.dumps(lines)); hsj = v / 'voice/hook_sentences.json'; hsj.write_text(json.dumps([dict(p=0, text=lines[0]['text'])]))
    ts = lambda y, m, dd: datetime.datetime(y, m, dd, 12).timestamp()
    os.utime(hsj, (ts(2026, 12, 10), ts(2026, 12, 10)))
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--opening', '/')     # an old file time must NOT make it old: freshness is by content, the date is unknown
        expect('FRESH: voice/hook_sentences.json records no "say"' in out and 'date unknown' in out, f'an untracked no-say file with an old file time was not a FAIL with "date unknown":\n{out[-500:]}')
    # review #6: the date a file was made is its last commit's date when git tracks it unchanged (a checkout gives every file today's mtime); unknown (None) otherwise
    import importlib.util, shutil
    sp_ = importlib.util.spec_from_file_location('pre_albert', ROOT / 'scripts/pre_albert.py'); pa = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(pa)
    g = pathlib.Path(tempfile.mkdtemp()); newt = ts(2026, 12, 20)
    try:
        run = lambda *c, **e: subprocess.run(list(c), cwd=g, capture_output=True, text=True, check=True, env={**{k: x for k, x in os.environ.items() if not k.startswith('GIT_')}, **e})
        run('git', 'init', '-q'); (g / 'tracked.json').write_text('[]'); run('git', 'add', '.')
        run('git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'a', GIT_COMMITTER_DATE='2026-12-10T12:00:00', GIT_AUTHOR_DATE='2026-12-10T12:00:00')
        (g / 'untracked.json').write_text('[]'); os.utime(g / 'tracked.json', (newt, newt)); os.utime(g / 'untracked.json', (newt, newt))
        expect(pa.made_date(g / 'tracked.json') == datetime.date(2026, 12, 10), f'a tracked, unchanged file did not take its commit date: {pa.made_date(g / "tracked.json")}')
        expect(pa.made_date(g / 'untracked.json') is None, 'an untracked file must have an unknown date, not its modification time')
        (g / 'tracked.json').write_text('[1]'); os.utime(g / 'tracked.json', (newt, newt))
        expect(pa.made_date(g / 'tracked.json') is None, 'a tracked file changed since its commit must have an unknown date')
    finally: shutil.rmtree(g, ignore_errors=True)
    # usage errors are clean, and --render runs (missing files are FRESH failures, not crashes)
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/pre_albert.py'), str(v), '--opening'], capture_output=True, text=True, timeout=60)
    expect('Traceback' not in p.stdout + p.stderr and p.returncode != 0 and 'needs a video file' in p.stdout + p.stderr, 'a missing video argument crashed or was not explained')
    if PART.takes():
        rc, out = gate(str(v), str(vid), '--render', '/')
        expect('Traceback' not in out and 'PRE-ALBERT: FAIL' in out and 'FRESH: voice/sentences.json is missing' in out, f'--render did not run cleanly:\n{out[-500:]}')
PART.report()
print('\n'.join(fails) if fails else 'pre_albert tests: all good'); sys.exit(1 if fails else 0)
