"""scripts/fix_rounds.py, review.py save code, approve.py record --thaw (rule Q4, PILOT_LESSONS 220): runs the real scripts in a scratch repo. After 5 failed fix rounds of one change a patch to that area is refused
until Albert's recorded word or a reviewed redesign; reviews are logged only by review.py; other areas go on. Mutation check: each guard removed from a copy must make a scenario fail.
Run: python3 tests/test_fix_rounds.py"""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ('scripts/fix_rounds.py', 'scripts/review.py', 'scripts/approve.py', 'scripts/clock.py', 'scripts/engine.py', 'pipeline/qa/versions.py')
SCRIPT = (ROOT / 'scripts/fix_rounds.py').read_text()
LIMIT = 5
HEAD = 'date,area,event,real,findings,source,sha\n'


def report(*rows, area='alpha', extra=''):
    return f'Area: {area}\n\n| # | REAL | REAL / cosmetic / safe-but-noted |\n|---|---|---|\n' + ''.join(f'| {i} | x | {l} |\n' for i, l in rows) + extra


class Repo:
    def __init__(s, script):
        s.d = d = pathlib.Path(tempfile.mkdtemp()); s.n = 0
        for f in FILES: (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, d / f)
        (d / 'scripts/fix_rounds.py').write_text(script); (d / 'ops').mkdir(); (d / 'ops/fix_areas.yaml').write_text('alpha: [a/*, c/*]\nbeta: [b/*]\n'); (d / 'ops/fix_rounds.csv').write_text(HEAD)
        (d / '.gitignore').write_text('__pycache__/\n/*.tmp.md\n')
        s.g('init', '-q', '-b', 'main'); s.g('add', '-A'); s.g('commit', '-qm', 'base'); s.base = s.g('rev-parse', 'HEAD'); s.g('switch', '-q', '-c', 'work')
    def g(s, *a): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=s.d, capture_output=True, text=True, check=True).stdout.strip()
    def run(s, script, *a):
        r = subprocess.run([sys.executable, str(s.d / 'scripts' / script), *a], cwd=s.d, capture_output=True, text=True, timeout=60); return r.returncode, r.stdout + r.stderr
    def fr(s, *a): return s.run('fix_rounds.py', *a)
    def save(s, text, *a):
        s.n += 1; f = s.d / f'r{s.n}.tmp.md'; f.write_text(text); return s.run('review.py', 'save', 'code', str(f), *a)
    def commit(s, path, msg):
        p = s.d / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(msg); s.g('add', '-A'); s.g('commit', '-qm', msg)
    def check(s, base=None): return s.fr('check', '--base', base or s.base)
    def freeze(s):
        for k in range(1, LIMIT + 2): rc, out = s.save(report((k, 'REAL'))); assert rc == 0, out
        s.g('add', '-A'); s.g('commit', '-qm', 'reviews'); s.base2 = s.g('rev-parse', 'HEAD')
    def close(s): shutil.rmtree(s.d, ignore_errors=True)


def rounds(script):
    r = Repo(script)
    try:
        rc, out = r.save(report((1, 'REAL'), (2, 'cosmetic'), (3, 'REAL-looking but safe'))); assert rc == 0 and '1 REAL' in out, out
        first = (r.d / 'ops/fix_rounds.csv').read_text().splitlines()[1]; fid = first.split(',')[4]
        assert first.split(',')[3] == '1' and fid.endswith('#1'), 'a header cell that starts with REAL is not a finding: ' + first
        r.commit('a/x', f'fix one\n\nFixes: {fid}'); rc, out = r.check(); assert rc == 0, 'the first fix passes: ' + out
        assert r.save(report((2, '**REAL**')))[0] == 0; rc, out = r.check(); assert rc == 0, 'one failed fix round does not freeze: ' + out
        for k in range(3, LIMIT + 1): assert r.save(report((k, 'REAL')))[0] == 0; rc, out = r.check(); assert rc == 0, f'{k - 1} failed rounds do not freeze: ' + out
        assert r.save(report((LIMIT + 1, 'REAL (merge step)')))[0] == 0; r.commit('a/x', 'fix two'); rc, out = r.check(); assert rc == 1 and 'FROZEN' in out, 'five failed fix rounds freeze: ' + out
        r.save(report(extra='\nREAL findings: 0\n')); rc, out = r.check(); assert rc == 1, 'a clean review never thaws a frozen area: ' + out
        r.commit('b/y', 'x\n\nFixes: NEVER-LOGGED'); assert 'NEVER-LOGGED' in r.check()[1], 'an unlogged finding is refused'
        assert r.save(report(area='nope', extra='REAL findings: 1\n'))[0] != 0 and r.save('Area: beta\nall fine\n')[0] != 0, 'unknown area and uncountable report refused'
    finally: r.close()


def any_finding_row_may_be_fixed(script):
    r = Repo(script)
    try:
        rc, out = r.save(report(('R1', 'REAL'), ('C1', 'cosmetic'), ('S3', 'safe-but-noted'), ('T1', 'Fixed'))); assert rc == 0 and '1 REAL' in out and 'r1.tmp:C1 (cosmetic)' in out, out
        r.commit('a/x', 'small fixes\n\nFixes: r1.tmp:C1, r1.tmp:S3'); rc, out = r.check(); assert rc == 0, 'a cosmetic or safe-but-noted row of a saved review may be fixed, named with its report: ' + out
        base = r.g('rev-parse', 'HEAD')
        r.commit('c/z', 'x\n\nFixes: C1'); rc, out = r.check(base); assert rc == 1 and 'Fixes: C1' in out, 'a bare id of a non-REAL row is refused (R6-1: short ids repeat across reports): ' + out
        r.g('reset', '-q', '--hard', base)
        r.commit('b/y', 'x\n\nFixes: r1.tmp:T1'); assert 'r1.tmp:T1' in r.check()[1], 'a row with no finding label is not a finding'
        assert r.save(report(('C2', 'cosmetic'), extra='\nREAL findings: 0\n'))[0] == 0 and r.save(report(('C3', 'cosmetic'), extra='\nREAL findings: 0\n\n'))[0] == 0
        rc, out = r.fr('status'); assert 'frozen' not in out.lower(), 'cosmetic rows never count towards a freeze: ' + out
    finally: r.close()


def only_review_writes(script):
    r = Repo(script)
    try:
        rc, out = r.fr('log', '--area', 'alpha', '--real', '0', '--source', 'me'); assert rc != 0 and 'no hand logging' in out, 'hand logging is refused: ' + out
        assert (r.d / 'ops/fix_rounds.csv').read_text() == HEAD
        r.save(report((1, 'REAL'))); r.commit('a/x', 'w')
        good = (r.d / 'ops/fix_rounds.csv').read_text()
        (r.d / 'ops/fix_rounds.csv').write_text(good + '2026-12-21,alpha,review,0,,me,abc\n'); rc, out = r.check(); assert rc == 1 and 'saved report' in out, 'a hand-appended clean row is refused: ' + out
        (r.d / 'ops/fix_rounds.csv').write_text(good.replace(',review,1,', ',review,0,')); rc, out = r.check(); assert rc == 1, 'an edited count is refused: ' + out
    finally: r.close()


def frozen_rules(script):
    r = Repo(script)
    try:
        r.freeze()
        r.commit('b/y', 'beta'); rc, out = r.check(r.base2); assert rc == 0, 'only the frozen area is frozen: ' + out
        r.commit('c/z', 'patch\n'); assert r.check(r.base2)[0] == 1
        r.g('reset', '-q', '--hard', 'HEAD~1'); r.commit('ops/fix_areas.yaml', 'alpha: [a/*]\nbeta: [b/*]\n'); r.commit('c/z', 'sneak'); rc, out = r.check(r.base2); assert rc == 1 and 'narrowed' in out, 'narrowing a frozen area is refused: ' + out
        r.g('reset', '-q', '--hard', 'HEAD~2'); (r.d / 'ops/fix_rounds.csv').write_text(HEAD); r.g('commit', '-qam', 'wipe'); rc, out = r.check(r.base2); assert rc == 1 and 'append-only' in out, out
    finally: r.close()


def redesign_needs_review(script):
    r = Repo(script)
    try:
        r.freeze(); red = r.d / 'docs/redesign'; red.mkdir(parents=True)
        assert r.fr('redesign', 'alpha')[0] != 0, 'no spec'
        (red / 'alpha.md').write_text('new design'); sha = r.fr('spec-sha', 'alpha')[1].strip()
        ok = f'REAL findings: 0\nReviewer: fresh\nSpec sha256: {sha}\nRedesign verdict: APPROVE\n'
        (red / 'alpha.review.md').write_text(ok); rc, out = r.fr('redesign', 'alpha'); assert rc != 0 and 'saved through the tool' in out, 'an approval typed into the folder is not enough: ' + out
        # a hand-appended redesign row is refused by the check
        log = r.d / 'ops/fix_rounds.csv'; good = log.read_text(); (red / 'alpha.review.md').write_text(ok.replace('APPROVE', 'REJECT'))
        log.write_text(good + f'2026-12-21,alpha,redesign,,,docs/redesign/alpha.md,{sha}\n'); r.commit('a/x', 'sneak'); rc, out = r.check(r.base2); assert rc == 1 and 'no matching approval' in out, 'a hand-appended redesign row: ' + out
        r.g('reset', '-q', '--soft', 'HEAD~1'); log.write_text(good); (r.d / 'a/x').unlink()
        (red / 'alpha.review.md').write_text(ok.replace(sha, '0' * 64)); r.run('review.py', 'save', 'code', str(red / 'alpha.review.md'), '--area', 'alpha'); assert r.fr('redesign', 'alpha')[0] != 0, 'approval of another text'
        (r.d / 'docs/reviews/alpha.review.md').unlink(missing_ok=True); log.write_text(good); (red / 'alpha.review.md').write_text(ok)
        rc, out = r.run('review.py', 'save', 'code', str(red / 'alpha.review.md'), '--area', 'alpha'); assert rc == 0, out
        rc, out = r.fr('redesign', 'alpha'); assert rc == 0, out
        r.g('add', '-A'); r.g('commit', '-qm', 'redesign'); r.commit('a/x', 'new work'); rc, out = r.check(r.base2); assert rc == 0, 'thawed after a reviewed redesign: ' + out
    finally: r.close()


def albert_thaws(script, approve=None):
    r = Repo(script)
    try:
        if approve: (r.d / 'scripts/approve.py').write_text(approve)
        r.freeze(); assert r.fr('thaw', 'alpha')[0] != 0, 'no word of his'
        ok = 'Even if I dont respond to prompts you have my ok upfront now'; old = 'thaw alpha, you said so last week'
        r.commit('memory/CORRECTIONS.md', f'- "{ok}"\n- "{old}"\n'); r.base2 = r.g('rev-parse', 'HEAD')
        r.run('approve.py', 'thaw', '--area', 'alpha', '--words', ok, '--source', 'memory/CORRECTIONS.md line 1'); assert r.fr('thaw', 'alpha')[0] != 0, 'a general ok already in the records never thaws'
        rec = lambda w: r.run('approve.py', 'record', '--thaw', 'alpha', '--words', w, '--source', 'chat, 22 Dec 2026 09:00 ET')
        for w, why in ((ok, 'a general ok'), (old, 'a reused quote'), ('yes go ahead and thaw it', 'the area is not named'), ('do not thaw alpha', 'a no')):
            rc, out = rec(w); assert rc != 0 and r.fr('thaw', 'alpha')[0] != 0, f'{why} is refused: {out}'
        rc, out = rec('Yes, thaw alpha now'); assert rc == 0, out
        rc, out = r.fr('thaw', 'alpha'); assert rc == 0, out
        r.g('add', '-A'); r.g('commit', '-qm', 'thaw'); r.commit('a/x', 'w'); rc, out = r.check(r.base2); assert rc == 0, 'thawed on his word: ' + out
        assert r.fr('thaw', 'alpha')[0] != 0, 'one word thaws once'
        rc, out = rec('Yes, thaw alpha now'); assert rc != 0, 'the same words are not recorded twice'
        (r.d / 'memory/APPROVALS.md').write_text('# empty\n'); rc, out = r.check(r.base2); assert rc == 1 and 'no recorded word' in out, 'a thaw row without the ledger row is refused: ' + out
    finally: r.close()


APPROVE = (ROOT / 'scripts/approve.py').read_text()
APPROVE_MUTATIONS = {'old quote accepted': ('if f.is_file() and f\' {said(words)} \'', 'if False and f\' {said(words)} \''), 'area need not be named': ("or f' {said(area)} ' not in w:", ':')}


def test_approve_thaw_mutations_are_caught():
    for name, (old, new) in APPROVE_MUTATIONS.items():
        assert APPROVE.count(old) == 1, f'mutation "{name}" no longer matches the script'
        try: albert_thaws(SCRIPT, APPROVE.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'mutation survived: {name}')


def second_report_thaws(script):
    r = Repo(script)
    try:
        r.freeze(); red = r.d / 'docs/redesign'; red.mkdir(parents=True)
        (red / 'alpha.md').write_text('second design'); sha = r.fr('spec-sha', 'alpha')[1].strip()
        for name, s, v in (('alpha.review.md', '0' * 64, 'REJECT'), ('alpha.review2.md', sha, 'APPROVE')):
            (red / name).write_text(f'REAL findings: 0\nReviewer: fresh\nSpec sha256: {s}\nRedesign verdict: {v}\n'); rc, out = r.run('review.py', 'save', 'code', str(red / name), '--area', 'alpha'); assert rc == 0, out
        rc, out = r.fr('redesign', 'alpha'); assert rc == 0, 'an approval in the second report thaws: ' + out
    finally: r.close()


def test_second_design_report_thaws(): second_report_thaws(SCRIPT)


def saved_reject_and_real_count(script):
    """review 1 thaw-1 and thaw-2: a saved later REJECT stands after its docs/redesign file is gone; an APPROVE that counts REAL findings thaws nothing"""
    r = Repo(script)
    try:
        r.freeze(); red = r.d / 'docs/redesign'; red.mkdir(parents=True)
        (red / 'alpha.md').write_text('design'); sha = r.fr('spec-sha', 'alpha')[1].strip()
        def write(name, v, real=0):
            (red / name).write_text(f'REAL findings: {real}\nReviewer: fresh\nSpec sha256: {sha}\nRedesign verdict: {v}\n'); rc, out = r.run('review.py', 'save', 'code', str(red / name), '--area', 'alpha'); assert rc == 0, out
        write('alpha.review.md', 'APPROVE', 2); rc, out = r.fr('redesign', 'alpha'); assert rc != 0 and 'REAL' in out, 'an approval with REAL findings: ' + out
        write('alpha.review2.md', 'APPROVE'); write('alpha.review3.md', 'REJECT'); (red / 'alpha.review3.md').unlink()
        rc, out = r.fr('redesign', 'alpha'); assert rc != 0 and 'alpha.review3.md' in out and 'alpha.review4.md' in out, 'a saved REJECT whose file is gone: ' + out
        write('alpha.review4.md', 'APPROVE', '0\nagain'); rc, out = r.fr('redesign', 'alpha'); assert rc == 0, out
    finally: r.close()


def test_saved_reject_stands_and_real_findings_block(): saved_reject_and_real_count(SCRIPT)


def later_design_review(script):
    """A first design review (REJECT) is saved as <area>.review.md; a later one goes in <area>.review<N>.md. The newest on the current spec decides."""
    r = Repo(script)
    try:
        r.freeze(); red = r.d / 'docs/redesign'; red.mkdir(parents=True); log = r.d / 'ops/fix_rounds.csv'
        (red / 'alpha.md').write_text('first design'); old = r.fr('spec-sha', 'alpha')[1].strip()
        text = lambda sha, v, note='': f'REAL findings: 0\nReviewer: fresh {note}\nSpec sha256: {sha}\nRedesign verdict: {v}\n'
        def write(name, body, save=True):
            (red / name).write_text(body)
            if save: rc, out = r.run('review.py', 'save', 'code', str(red / name), '--area', 'alpha'); assert rc == 0, out
        def refused(why, *words):
            before = log.read_text(); rc, out = r.fr('redesign', 'alpha')
            assert rc != 0 and all(w in out for w in words) and log.read_text() == before, f'{why}: {rc} {out}'
        write('alpha.review.md', text(old, 'REJECT'))
        (red / 'alpha.md').write_text('second design'); sha = r.fr('spec-sha', 'alpha')[1].strip()
        write('alpha.review2.md', text(old, 'APPROVE', 'old')); refused('an APPROVE of an old spec', 'alpha.review3.md')
        write('alpha.review3.md', text(sha, 'APPROVE'), save=False); refused('typed, not saved', 'alpha.review3.md was not saved', 'review.py save code')
        write('alpha.review3.md', text(sha, 'APPROVE'))
        write('alpha.review4.md', text(sha, 'REJECT'), save=False); refused('an unsaved later REJECT', 'alpha.review4.md')
        write('alpha.review4.md', text(sha, 'REJECT')); refused('a saved later REJECT', 'alpha.review4.md', 'alpha.review5.md')
        write('alpha.review10.md', text(sha, 'APPROVE\nRedesign verdict: REJECT')); refused('two verdicts in one report; 10 is after 4', 'alpha.review10.md')
        (red / 'alpha.review10.md').unlink()
        write('alpha.review5.md', text(sha, 'APPROVE', 'again'))
        for odd in ('alpha.review2b.md', 'alpha.review06.md', 'alpha.review1.md'):
            write(odd, text(sha, 'REJECT'), save=False); refused('a name that is not read', odd, 'rename'); (red / odd).unlink()
        write('alpha.review6.md', 'Reviewer: x\nRedesign verdict: REJECT\n', save=False); refused('a later verdict that names no spec', 'alpha.review6.md'); (red / 'alpha.review6.md').unlink()
        # reports split over two files never add up; another area's files are not read
        write('alpha.review6.md', f'REAL findings: 0\nReviewer: x\nSpec sha256: {sha}\n', save=False); refused('verdict and sha in different files', 'alpha.review6.md'); (red / 'alpha.review6.md').unlink()
        write('alpha-x.review9.md', text(sha, 'REJECT'), save=False)
        rc, out = r.fr('redesign', 'alpha'); assert rc == 0, 'a second report thaws: ' + out
        r.g('add', '-A'); r.g('commit', '-qm', 'redesign'); r.commit('a/x', 'new work'); rc, out = r.check(r.base2); assert rc == 0, 'thawed: ' + out
        write('alpha.review7.md', text(sha, 'REJECT', 'after the thaw')); r.g('add', '-A'); r.g('commit', '-qm', 'later'); rc, out = r.check(r.base2); assert 'no matching approval' not in out, 'a report saved after the thaw does not break the log: ' + out
        good = log.read_text(); log.write_text(good + f'2026-12-21,alpha,redesign,,,docs/redesign/alpha.md,{sha}\n'); rc, out = r.check(r.base2); assert rc == 1 and 'no matching approval' in out, 'a hand row after a saved REJECT: ' + out
    finally: r.close()


def test_a_later_design_review_can_approve():
    later_design_review(SCRIPT)
    for old, new in (('_, f, t = named[-1]', '_, f, t = named[0]'), ("and said and set(said) == {'APPROVE'}", "and 'APPROVE' in said"), ('for f in odd:', 'for f in []:'), ('if not past or file_sha(f) in saved]', ']')):
        assert SCRIPT.count(old) == 1, old
        try: later_design_review(SCRIPT.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'mutation survived: {old}')


SCENARIOS = [rounds, only_review_writes, frozen_rules, redesign_needs_review, later_design_review, saved_reject_and_real_count, albert_thaws]
MUTATIONS = {
    'freeze removed': ('return failed_rounds(rs, area) >= LIMIT', 'return False'),
    'append-only removed': ('if rs[:len(was)] != was:', 'if False:'),
    'unlogged finding allowed': ('if i not in logged and (sha, i) not in LEGACY_BARE:', 'if False:'),
    'approval not needed for a redesign row': ("elif r['event'] == 'redesign' and redesign_problem(r['area'], r['sha'], rs[:k], past=True):", "elif False:"),
    'saved review not needed': ("if file_sha(f) not in saved: return", "if False: return"),
    'clean review thaws': ('elif n < LIMIT: n, seen', 'else: n, seen'),
    'header counted': ('and not (n + 1 < len(L) and sep(L[n + 1]))]', ']'),
    'starts-with counted': ('LABEL.fullmatch(x)', "x.strip('*').startswith('REAL')"),
    'hand rows allowed': ("if not r['source'].startswith(REVIEWS + '/') or not f.is_file() or file_sha(f) != r['sha']:", "if r['source'] == 'me': continue\n            if False:"),
    'narrowing allowed': ('if a in cold and gone:', 'if False:'),
    'thaw without a word': ("elif r['event'] == 'thaw' and r['sha'] not in albert_words(r['area']):", "elif False:"),
}


def test_count_and_freeze(): rounds(SCRIPT)
def test_only_review_py_writes_the_log(): only_review_writes(SCRIPT)
def test_any_finding_row_may_be_fixed():
    any_finding_row_may_be_fixed(SCRIPT)
    for old, new in (('noted |= {qualified(i, f) for i in findings_of(f)}', 'noted |= set()'), ("if label and c[0].strip('* '):", "if c[0].strip('* '):"), ("return i if i.startswith(stem + '#') else f'{stem}:{i}'", 'return i')):      # without any of these lines the scenario fails
        assert SCRIPT.count(old) == 1, old
        try: any_finding_row_may_be_fixed(SCRIPT.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'mutation survived: {old}')
def unsaved_review_cannot_borrow_an_old_id(script):
    """R6-1: an older saved report has a cosmetic F1; a new review with a REAL F1 is never saved; 'Fixes: F1' must be refused."""
    r = Repo(script)
    try:
        assert r.save(report(('F1', 'cosmetic'), extra='\nREAL findings: 0\n'))[0] == 0
        r.g('add', '-A'); r.g('commit', '-qm', 'old review'); base = r.g('rev-parse', 'HEAD')
        (r.d / 'unsaved.tmp.md').write_text(report(('F1', 'REAL')))
        r.commit('a/x', 'fix\n\nFixes: F1'); rc, out = r.check(base); assert rc == 1 and 'Fixes: F1' in out, 'a bare short id cannot point at an older cosmetic row: ' + out
    finally: r.close()


def real_ids_name_their_report(script):
    """R7-1, R7-2: an old saved REAL N1 cannot be borrowed by an unsaved review's REAL N1; a row id with '#' is no way round it."""
    r = Repo(script)
    try:
        assert r.save(report(('N1', 'REAL'), ('N#1', 'cosmetic')))[0] == 0
        r.g('add', '-A'); r.g('commit', '-qm', 'old review'); base = r.g('rev-parse', 'HEAD')
        (r.d / 'unsaved.tmp.md').write_text(report(('N1', 'REAL')))
        r.commit('a/x', 'fix\n\nFixes: N1'); rc, out = r.check(base); assert rc == 1 and 'Fixes: N1' in out, 'a bare REAL id is refused: ' + out
        r.g('reset', '-q', '--hard', base)
        r.commit('a/x', 'fix\n\nFixes: N#1'); rc, out = r.check(base); assert rc == 1 and 'Fixes: N#1' in out, 'a row id with # is no way round it: ' + out
        r.g('reset', '-q', '--hard', base)
        r.commit('a/x', 'fix\n\nFixes: r1.tmp:N1, r1.tmp:N#1'); rc, out = r.check(base); assert rc == 0, 'the ids named with their report pass: ' + out
    finally: r.close()


def test_unsaved_review_cannot_borrow_an_old_id():
    old = "return i if i.startswith(stem + '#') else f'{stem}:{i}'"; assert SCRIPT.count(old) == 1
    for scenario in (unsaved_review_cannot_borrow_an_old_id, real_ids_name_their_report):
        scenario(SCRIPT)
        try: scenario(SCRIPT.replace(old, 'return i'))
        except AssertionError: continue
        raise AssertionError(f'mutation survived ({scenario.__name__}): bare ids accepted')


def test_legacy_bare_list_is_closed():
    import ast
    tree = ast.parse(SCRIPT); node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'LEGACY_BARE')
    got = {(a.value, b.value) for a, b in (e.elts for e in node.value.args[0].elts)}
    assert len(got) == 9 and all(len(c) == 40 for c, _ in got), 'LEGACY_BARE is the closed list of nine full-sha commits made before rule I7: ' + repr(got)


def counts_this_change_only(script):
    """Albert, 23 Dec 2026 22:09 ET: failed rounds are counted per change. The failures of a merged change are on main; the next change starts at 0."""
    r = Repo(script)
    try:
        r.freeze(); assert 'FROZEN' in r.fr('status')[1]
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work'); r.g('switch', '-q', '-c', 'next'); base = r.g('rev-parse', 'HEAD')
        out = r.fr('status')[1]; assert 'alpha: 0 of 5' in out and 'FROZEN' not in out, 'the failures of another change count here: ' + out
        r.commit('a/x', 'new work'); rc, out = r.check(base); assert rc == 0, out
        assert r.save(report((9, 'REAL')))[0] == 0 and r.save(report((10, 'REAL')))[0] == 0; assert 'alpha: 1 of 5' in r.fr('status')[1]
        r.g('branch', '-q', '-m', 'main', 'trunk'); assert 'FROZEN' in r.fr('status')[1], 'with no main to ask, every row counts'
    finally: r.close()


def test_failed_rounds_are_counted_per_change():
    counts_this_change_only(SCRIPT)
    try: counts_this_change_only(SCRIPT.replace('            if tuple(r.values()) in left: left.remove(tuple(r.values()))\n            else: out.append(r)', '            out.append(r)'))
    except AssertionError: return
    raise AssertionError('mutation survived: rows of other changes counted')


def test_frozen_area_rules(): frozen_rules(SCRIPT)
def test_redesign_needs_a_saved_review(): redesign_needs_review(SCRIPT)
def test_albert_word_thaws(): albert_thaws(SCRIPT)


def test_mutations_are_caught():
    for name, (old, new) in MUTATIONS.items():
        assert SCRIPT.count(old) == 1, f'mutation "{name}" no longer matches the script'
        for s in SCENARIOS:
            try: s(SCRIPT.replace(old, new))
            except (AssertionError, subprocess.CalledProcessError): break
        else: raise AssertionError(f'guard removed ({name}) and every scenario still passed')


def test_ship_calls_it(): assert 'scripts/fix_rounds.py check --base "$BASE"' in (ROOT / 'scripts/ship.sh').read_text()


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'fix rounds test: all good'); sys.exit(1 if fails else 0)
