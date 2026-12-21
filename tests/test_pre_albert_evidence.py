"""The evidence rule through scripts/pre_albert.py (integration join 3, 15 Dec 2026; contract C5). Run: python3 tests/test_pre_albert_evidence.py
A review counts only when its file's sha256 is the report_sha256 of a row of evals/gate_log.csv (versions.tool_saved, read by contract_check, which pre_albert runs).
Builds a scratch copy of the repo (tracked files under 300 KB) with a video folder holding a fact review, a cold review and a viewer test, each stamped for the script
as it is, and runs the REAL pre_albert from the scratch copy: reviews saved with a row -> no CONTRACT line about the tool; a review TYPED BY HAND (no row) or EDITED
AFTER SAVING (row holds the old hash) -> pre_albert FAILs and names the file. Fake text only, nothing of Albert's."""
import csv, hashlib, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def expect(c, m):
    if not c: fails.append(m)
d = pathlib.Path(tempfile.mkdtemp())
try:
    for f in subprocess.run(['git', '-C', str(ROOT), 'ls-files'], capture_output=True, text=True).stdout.split('\n'):
        if f and (ROOT / f).is_file() and (ROOT / f).stat().st_size < 300000:
            (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / f, d / f)
    v = d / 'content/2026-01-01-case'; (v / 'audits').mkdir(parents=True); (v / 'voice').mkdir()
    (v / 'script.md').write_text('# t\n\n## Hook\n[note] A line.\n\n## Sources\n- none\n'); (v / 'claims.yaml').write_text('[]\n')
    stamp = lambda kind: subprocess.run([sys.executable, str(d / 'pipeline/qa/versions.py'), 'block', kind, str(v)], capture_output=True, text=True).stdout
    files = {'fact': ('2026-01-01_fact_review_draft1.md', 'Fact integrity: PASS\n'), 'cold': ('2026-01-01_scorecard-round1.md', '# Score: 90/100, fact integrity PASS\n'), 'viewer': ('2026-01-01_value_review.md', 'Viewer test: PASS\n')}
    for kind, (name, body) in files.items(): (v / 'audits' / name).write_text(stamp(kind) + body)
    vid = d / 'op.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=160x90:r=15:d=5', '-f', 'lavfi', '-i', 'sine=f=300:d=5', '-shortest', '-c:a', 'aac', str(vid)], check=True, timeout=120)
    log = d / 'evals/gate_log.csv'
    def write_log(skip=(), stale=()):
        head = log.read_text().splitlines()[0].split(','); rows = []
        for kind, (name, body) in files.items():
            if kind in skip: continue
            h = hashlib.sha256((v / 'audits' / name).read_bytes()).hexdigest()
            if kind in stale: h = hashlib.sha256(b'the text as first saved').hexdigest()
            r = dict.fromkeys(head, ''); r.update(video=v.name, kind=kind, verdict='PASS', report=name, report_sha256=h, round='1', draft='1'); rows.append(r)
        with open(log, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=head); w.writeheader(); w.writerows(rows)
    def gate():
        p = subprocess.run([sys.executable, str(d / 'scripts/pre_albert.py'), str(v), '--opening', str(vid), '--offline'], capture_output=True, text=True, cwd='/', timeout=300)
        return p.stdout + p.stderr
    tool = lambda out: [l for l in out.splitlines() if l.startswith('FAIL CONTRACT') and 'not saved through the tool' in l]
    write_log(); out = gate()
    expect('Traceback' not in out and 'PRE-ALBERT:' in out, f'pre_albert crashed in the scratch copy:\n{out[-500:]}')
    expect(not tool(out), f'reviews saved with a matching row were refused as not saved through the tool:\n{out[-900:]}')
    write_log(skip=('fact',)); out = gate()
    expect(any('fact_review' in l for l in tool(out)) and 'PRE-ALBERT: FAIL' in out, f'a fact review TYPED BY HAND (no gate_log row) did not fail pre_albert:\n{out[-900:]}')
    write_log(skip=('cold',)); out = gate()
    expect(any('scorecard' in l for l in tool(out)), f'a cold review with no row did not fail pre_albert:\n{out[-900:]}')
    write_log(skip=('viewer',)); out = gate()
    expect(any('value_review' in l for l in tool(out)), f'a viewer test with no row did not fail pre_albert:\n{out[-900:]}')
    write_log(stale=('fact', 'cold', 'viewer')); out = gate()          # rows exist, but the files were edited after they were saved
    expect(len(tool(out)) == 3 and 'PRE-ALBERT: FAIL' in out, f'reviews EDITED AFTER SAVING (row holds another hash) did not fail pre_albert, three lines wanted:\n{out[-900:]}')
    write_log(); (v / 'audits' / files['fact'][0]).write_text((v / 'audits' / files['fact'][0]).read_text() + '\nAn edit made by hand after the save.\n'); out = gate()
    expect(any('fact_review' in l for l in tool(out)), f'a saved fact review changed by one line did not fail pre_albert:\n{out[-900:]}')
finally: shutil.rmtree(d, ignore_errors=True)
print('\n'.join(fails) if fails else 'pre_albert evidence tests: all good'); sys.exit(1 if fails else 0)
