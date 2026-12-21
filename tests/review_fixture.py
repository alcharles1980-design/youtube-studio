"""Shared helpers for tests/test_review_*.py and tests/test_approve_*.py (round 2, 15 Dec 2026): a scratch git repo copied from this one, with its OWN small
evals/gate_log.csv (the header of the real file plus report_sha256) so no test reads live data another change can alter."""
import csv, json, os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'content/2026-12-14-nvidia-jensen-huang'
HEADER = ['date', 'video', 'section', 'agent', 'rounds', 'first_pass', 'escaped', 'found_by', 'note', 'kind', 'draft', 'round', 'score', 'verdict', 'real', 'who', 'report', 'report_sha256']


def sh(args, cwd, **k): return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=600, **k)
def git(cwd, *a): return sh(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd)


class Scratch:
    def __init__(self, status_from=None):
        self.tmp = pathlib.Path(tempfile.mkdtemp()); self.S = self.tmp / 'r'; S = self.S; S.mkdir()
        for d in ('scripts', 'pipeline', 'ops', 'channel', 'evals', 'memory', 'learning', '.claude'):
            shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__', '*.mp4', '*.wav', 'audits'))
        (S / 'evals/gate_log.csv').write_text(','.join(HEADER) + '\n')          # our own fixture log: no live rows
        (S / 'ops/engine.json').write_text(json.dumps(dict(max_fix_rounds=3)))
        self.c = S / 'content/x'; c = self.c; (c / 'visuals').mkdir(parents=True); (c / 'audits').mkdir()
        for f in ('script.md', 'claims.yaml', 'brief.md'): shutil.copy(SRC / f, c / f)
        for f in ('spec.py', 'hook_page.py'): shutil.copy(SRC / 'visuals' / f, c / 'visuals' / f)
        (c / 'status.md').write_text(status_from or STATUS)
        (c / 'metadata.json').write_text('{}'); (c / 'UPLOAD.md').write_text('x\n')
        (S / '.gitignore').write_text('content/x/ignored/\n')
        git(S, 'init', '-q'); git(S, 'add', '-A'); git(S, 'commit', '-qm', 's')
    def rv(self, *a, precheck=False):
        env = dict(os.environ); env.pop('YS_TEST_NO_PRECHECK', None) if precheck else env.update(YS_TEST_NO_PRECHECK='1')     # 20 Dec 2026: review.py launch needs a precheck stamp; fixtures skip it unless a test asks (precheck=True)
        return sh([sys.executable, 'scripts/review.py', *a], self.S, env=env)
    def ap(self, *a): return sh([sys.executable, 'scripts/approve.py', *a], self.S)
    def commit(self, msg='c'): git(self.S, 'add', '-A'); return git(self.S, 'commit', '-qm', msg)
    def rec(self, kind):
        recs = [json.loads(f.read_text()) for f in (self.c / 'audits/_launch').glob('*.json')]
        return sorted([r for r in recs if r.get('kind') == kind], key=lambda r: (r.get('state') == 'launched', r['round'], r['launched']))[-1]
    def rows(self): return list(csv.DictReader(open(self.S / 'evals/gate_log.csv')))
    def add_rows(self, kind, n, verdict='FIX FIRST', date=None, report=''):
        sys.path.insert(0, str(ROOT / 'scripts')); import clock
        with open(self.S / 'evals/gate_log.csv', 'a', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=HEADER, lineterminator='\n')
            for i in range(n): w.writerow(dict(date=date or clock.today().isoformat(), video='x', kind=kind, round=i + 1, verdict=verdict, report=report))
    def stamp_lines(self, brief_text):
        out, on = [], False
        for l in brief_text.splitlines():
            if l.startswith('2. Copy the stamp block'): on = True; continue
            if on:
                if not l.strip():
                    if out: break
                    continue
                out.append(l.strip())
        return out
    def good_fact_report(self, brief_text, verdict='Fact integrity: PASS', extra=''):
        return '\n'.join(self.stamp_lines(brief_text)) + f'\n\n## Findings\n1. L3 cosmetic: x.\nFindings: 1\n\n## Items\n| a | SOURCED |\n\n## Tool runs\nread both\n\n{verdict}\n{extra}Suggestion: none\n'
    def cleanup(self): shutil.rmtree(self.tmp, ignore_errors=True)


STATUS = """# Status

## 4. Script cold review (gate 4)
- [ ] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+**; at most 3 scored rounds, then Albert decides (any departure written here)
- [ ] Viewer test (`pipeline/qa/value_review_prompt.md`, a fresh agent): saved in audits/
- [ ] Fresh fact-integrity review of the FINAL draft

## 4b. Opening (hook only)
- [ ] Fresh opening review (`python3 scripts/review.py launch opening content/<folder>`)
- [ ] **Albert approved the opening** (date; his own words only tick this box)

## 6. Pictures
- [ ] Pictures cold review by a fresh agent saved in audits/
"""
