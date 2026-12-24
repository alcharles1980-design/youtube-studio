"""Failed fix rounds are counted per change, not per area (docs/QUALITY_SYSTEM.md Q4, note of 23 Dec 2026): runs the real scripts in a scratch repo.
Albert, 23 Dec 2026 22:09 ET: "failed review rounds should be per change instead, and take that up to 4 or 5 ... keep fixing them until they're done."
A change is the id stated when its review is saved (--change, required), never guessed from content, trailers or other branches. Every refusal is asked of `check` AND `status`.
The cases named "early attack" are the ones an unlogged attack pass broke on the first version. Mutation check: each rule line broken in a copy must make a scenario fail.
Run: python3 tests/test_fix_rounds_changes.py"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from test_fix_rounds import HEAD, ROOT, SCRIPT, Repo, report

CODE = ''.join(f'def step_{n}(value):\n    return value + {n}\n' for n in range(5))      # ten changed lines
OTHER = 'def another_thing(value):\n    return value - 1  # unrelated work\n'


def start(r, branch, at=None): r.g('switch', '-q', '-c', branch, at or r.base)


def patch(r, path='a/x.py', text=CODE, msg='patch'):
    p = r.d / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); r.g('add', '-A'); r.g('commit', '-qm', msg)


def commit(r, msg='records'): r.g('add', '-A'); r.g('commit', '-qm', msg, '--allow-empty')


def number(r, change):
    return 1 + max([0] + [int(m) for m in re.findall(rf'docs/reviews/{change}_review(\d+)\.md', (r.d / 'ops/fix_rounds.csv').read_text())])


def save(r, change, n=None, real=True, area='alpha', extra='', ids=None):
    n = n or number(r, change); tag = ids or f'{change[:3].upper()}{n}'
    text = report((tag, 'REAL'), area=area, extra=extra) if real else report(area=area, extra=f'\nREAL findings: 0\n{change} {n} {extra}\n')
    return r.save(text, '--area', area, '--change', change, name=f'{change}_review{n}.md')


def reviews(r, change, count, **k):
    out = ''
    for _ in range(count):
        rc, out = save(r, change, **k); assert rc == 0, out
    commit(r, f'{change}: reviews')
    return out


def status(r):
    rc, out = r.fr('status'); assert rc == 0, out
    return out


def refused(r, why, base=None, says='FROZEN'):
    rc, out = r.check(base); assert rc == 1 and says in out, f'{why}: {out}'
    if base is None: assert says in status(r), f'{why}: status must say what check says: {status(r)}'
    return out


def passes(r, why, base=None):
    rc, out = r.check(base); assert rc == 0, f'{why}: {out}'
    if base is None: assert 'refused by check' not in status(r), f'{why}: status must agree with check: {status(r)}'


def frozen_on_work(r, n=6, text=CODE, area='alpha'):
    patch(r, text=text); first = r.g('rev-parse', 'HEAD'); reviews(r, 'aaa', n, area=area)
    return first


def approve(r, area, note=''):
    red = r.d / 'docs/redesign'; red.mkdir(parents=True, exist_ok=True)
    (red / f'{area}.md').write_text(f'new design {note}'); sha = r.fr('spec-sha', area)[1].strip()
    (red / f'{area}.review.md').write_text(f'REAL findings: 0\nReviewer: fresh\nSpec sha256: {sha}\nRedesign verdict: APPROVE\n')
    (r.d / f'docs/reviews/{area}.review.md').unlink(missing_ok=True)
    rc, out = r.run('review.py', 'save', 'code', str(red / f'{area}.review.md'), '--area', area); assert rc == 0, out


def two_changes_one_area(script):
    r = Repo(script)
    try:
        start(r, 'one'); patch(r); reviews(r, 'aaa', 4)
        start(r, 'two'); patch(r, 'a/y.py', OTHER); out = reviews(r, 'bbb', 4)
        out = status(r); assert 'bbb (alpha): 3 of 5' in out and 'FROZEN' not in out, out
        passes(r, 'six failed rounds in one area, three each: nothing is refused')
        start(r, 'train', 'two'); r.g('merge', '-q', '--no-commit', '-s', 'ours', 'one'); r.g('checkout', 'one', '--', 'a/x.py', 'docs/reviews')
        log = r.d / 'ops/fix_rounds.csv'; log.write_text(log.read_text() + ''.join(l + '\n' for l in r.g('show', 'one:ops/fix_rounds.csv').splitlines()[1:])); commit(r, 'train')
        out = status(r); assert 'aaa (alpha): 3 of 5' in out and 'bbb (alpha): 3 of 5' in out, 'both changes on one branch keep their own counts: ' + out
        passes(r, 'a train of two changes in one area')
    finally: r.close()


def the_limit(script):
    r = Repo(script)
    try:
        patch(r); out = reviews(r, 'aaa', 5); assert '4 of 5' in out and 'FROZEN' not in out, out
        patch(r, text=CODE + 'x = 1  # fifth patch round\n'); passes(r, 'four failed rounds are not frozen')
        out = reviews(r, 'aaa', 1); assert '5 of 5' in out and 'FROZEN' in out and 'redesign' in out, out
        out = refused(r, 'five failed rounds freeze the change')
        assert 'docs/redesign/<area>.md' in out and 'fix_rounds.py redesign alpha --change aaa' in out and 'review.py save code docs/redesign/alpha.review.md' in out, 'the message says how to go on: ' + out
        patch(r, text=CODE + 'y = 2  # sixth patch round\n'); refused(r, 'a sixth patch round')
        out = reviews(r, 'aaa', 1, real=False); assert 'FROZEN' in out, out; refused(r, 'a clean report of a later commit does not thaw a frozen change')
        start(r, 'else'); patch(r, 'a/y.py', OTHER); passes(r, 'another change may still patch the area')
    finally: r.close()


def renamed_and_copied_branches(script):
    r = Repo(script)
    try:
        first = frozen_on_work(r)
        r.g('branch', '-m', 'work', 'innocent'); refused(r, 'a renamed branch', says='change aaa is FROZEN after 5')
        start(r, 'child', 'innocent'); patch(r, 'c/z.py', OTHER); refused(r, 'a branch cut from the frozen one', says='change aaa is FROZEN after 5')
        start(r, 'fresh'); r.g('cherry-pick', first); refused(r, 'the same patch cherry-picked onto a fresh branch', says='continues frozen change aaa')
        start(r, 'again'); patch(r, msg='a new message, and no trailer'); refused(r, 'the same patch committed anew', says='continues frozen change aaa')
        start(r, 'moved'); patch(r, 'docs/other.md', 'something else entirely\n'); patch(r); refused(r, 'the patch behind another commit', says='continues frozen change aaa')
    finally: r.close()


def mostly_the_frozen_lines(script):
    """Half or more of a frozen change's reviewed lines (and at least four) is that change continued; less is other work. Padding it with new lines does not help."""
    r = Repo(script)
    try:
        frozen_on_work(r); lines = CODE.splitlines(True); new = ''.join(f'fresh_{n} = {n}\n' for n in range(40))
        start(r, 'half'); patch(r, text=''.join(lines[:5]) + new); refused(r, 'five of ten lines, padded', says='continues frozen change aaa')
        rc, out = save(r, 'zzz'); assert rc != 0 and 'continues frozen change aaa' in out, 'and its review cannot be saved under a new name: ' + out
        start(r, 'less'); patch(r, text=''.join(lines[:4]) + new); passes(r, 'four of ten lines is other work')
        out = reviews(r, 'bbb', 2); assert 'change bbb: failed fix rounds 1 of 5' in out, out
        start(r, 'indented'); patch(r, text='if True:\n' + ''.join('    ' + l for l in lines[:6])); refused(r, 'indentation does not hide them', says='continues')
    finally: r.close()


def a_tiny_overlap_is_not_a_continuation(script):
    r = Repo(script)
    try:
        frozen_on_work(r, text='def tiny(value):\n    return value\n\n\nLIMITED = 3\n')      # three reviewed lines
        start(r, 'other'); patch(r, 'a/x.py', 'def tiny(value):\n    return value\n\n\nLIMITED = 3\n'); passes(r, 'three matching lines are under the floor of four: a known limit')
    finally: r.close()


def follow_up_after_the_records_are_on_main(script):
    """Early attack: the rows of a frozen change reach main; a new branch rewrites one half of it under another name."""
    r = Repo(script)
    try:
        frozen_on_work(r)
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work'); r.g('reset', '-q', '--hard', 'main')
        r.g('rm', '-q', 'a/x.py'); r.g('commit', '-qm', 'main never took the code'); base = r.g('rev-parse', 'HEAD')
        start(r, 'fresh', base); patch(r, text=CODE.replace('value + 0', '0 + value').replace('value + 1', '1 + value'))
        refused(r, 'the rewritten patch', base, says='continues frozen change aaa')
        rc, out = save(r, 'zzz'); assert rc != 0 and 'continues frozen change aaa' in out, out
        rc, out = save(r, 'aaa', 7); assert rc == 0 and 'FROZEN' in out, 'saved under its own name: ' + out
    finally: r.close()


def another_name_on_the_same_branch(script):
    r = Repo(script)
    try:
        first = frozen_on_work(r)
        f = r.d / 'work_review1.md'; f.write_text(report(('Z1', 'REAL'))); rc, out = r.run('review.py', 'save', 'code', str(f), '--area', 'alpha')
        assert rc != 0 and '--change <id>' in out and 'are of: aaa' in out, 'no change stated: ' + out
        rc, out = save(r, 'zzz'); assert rc != 0 and 'continues frozen change aaa' in out, 'a name stated: ' + out
        start(r, 'fresh'); r.g('cherry-pick', first); rc, out = save(r, 'zzz'); assert rc != 0 and 'continues frozen change aaa' in out, out
        rc, out = save(r, 'aaa', 1); assert rc == 0 and 'FROZEN by the record on another branch' in out, 'under its own name the other record still counts: ' + out
        commit(r); refused(r, 'the longest record of the name says frozen', says='change aaa is FROZEN after 5')
    finally: r.close()


def unrelated_work_is_never_joined(script):
    """Early attack: a merged unshipped branch, one identical small hunk, a "Fixes:" trailer of an old change: none of them moves a count from one change to another."""
    r = Repo(script)
    try:
        shared = 'import sys, os, pathlib  # shared one-line fix\n'
        start(r, 'one'); patch(r); patch(r, 'a/shared.py', shared); reviews(r, 'aaa', 4)
        start(r, 'two'); patch(r, 'a/y.py', OTHER); patch(r, 'a/shared.py', shared)
        out = reviews(r, 'bbb', 1); assert 'change bbb: failed fix rounds 0 of 5' in out, 'one shared hunk: ' + out
        start(r, 'stacked', 'one'); patch(r, 'c/z.py', OTHER)
        out = reviews(r, 'ccc', 3); assert 'change ccc: failed fix rounds 2 of 5' in out and 'aaa (alpha): 3 of 5' in status(r), 'stacked on unshipped work: ' + out
        passes(r, 'neither is frozen')
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'one'); base = r.g('rev-parse', 'HEAD')
        start(r, 'later', base); patch(r, 'c/new.py', 'def whole_new_feature(value):\n    return value * 9\n', 'feature\n\nFixes: aaa_review1:AAA1')
        out = reviews(r, 'ddd', 1); assert 'change ddd: failed fix rounds 0 of 5' in out, 'fixing an old finding does not make new work the old change: ' + out
    finally: r.close()


def trailers_of_a_frozen_change(script):
    r = Repo(script)
    try:
        frozen_on_work(r)
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work'); base = r.g('rev-parse', 'HEAD'); start(r, 'other', base)
        patch(r, 'c/z.py', OTHER, 'fix\n\nFixes: aaa_review6:AAA6'); refused(r, 'a commit naming the frozen change\'s finding', base, says='change aaa is FROZEN after 5')
        r.g('reset', '-q', '--hard', base)
        patch(r, 'docs/note.md', 'outside every area\n', 'fix\n\nFixes: aaa_review6:AAA6'); refused(r, 'wherever the file is', base, says='change aaa is FROZEN after 5')
    finally: r.close()


def clean_reports(script):
    """Early attack: a clean report starts the count again only for a later commit, covering every area the open rounds named."""
    r = Repo(script)
    try:
        patch(r)
        for k in range(3): reviews(r, 'aaa', 1); reviews(r, 'aaa', 1, real=False, area='beta')
        assert 'aaa (alpha, beta): 2 of 5' in status(r), 'one reviewer per area, one of them clean: ' + status(r)
        rc, out = save(r, 'bbb', area='alpha'); assert rc == 0, out
        rc, out = save(r, 'bbb', area='alpha'); assert rc == 0 and 'bbb: failed fix rounds 1 of 5' in out, out
        rc, out = save(r, 'bbb', real=False); assert rc == 0, out; assert 'bbb (alpha): 1 of 5' in status(r), 'clean, but of the same commit: ' + status(r)
        commit(r); patch(r, text=CODE + 'z = 1\n'); reviews(r, 'bbb', 1, real=False); assert 'bbb (alpha): 0 of 5' in status(r), 'clean, later, same area: ' + status(r)
        reviews(r, 'ccc', 1); reviews(r, 'ccc', 1, area='beta'); patch(r, text=CODE + 'z = 2\n')
        rc, out = r.save(report(area='alpha', extra='\nREAL findings: 0\nboth\n'), '--area', 'alpha', '--change', 'ccc', name='ccc_review3.md'); assert rc == 0, out
        assert 'ccc (alpha, beta): 1 of 5' in status(r), 'clean in one of two open areas: ' + status(r)
        rc, out = r.save(report(area='alpha', extra='\nREAL findings: 0\nboth\n'), '--area', 'beta', '--change', 'ccc', name='ccc_review3.md'); assert rc == 0, out
        assert 'ccc (alpha, beta): 0 of 5' in status(r), 'the same clean report covers both: ' + status(r)
    finally: r.close()


def one_report_one_round(script):
    r = Repo(script)
    try:
        patch(r)
        for k in (1, 2, 3):
            text = report((f'A{k}', 'REAL'), extra=f'\n{k}\n')
            for area in ('alpha', 'beta'): rc, out = r.save(text, '--area', area, '--change', 'aaa', name=f'aaa_review{k}.md'); assert rc == 0, out
        assert 'aaa (alpha, beta): 2 of 5' in status(r), 'three reports for two areas each are two failed rounds: ' + status(r)
        text = report(('A4', 'REAL'), extra='\n4\n'); rc, out = r.save(text, '--area', 'alpha', '--change', 'aaa', name='aaa_review4.md'); assert rc == 0, out
        rc, out = r.save(text, '--area', 'beta', '--change', 'bbb', name='bbb_review1.md'); assert rc != 0 and 'one report is one round' in out, 'the same report under another change: ' + out
        rc, out = r.save(text, '--area', 'beta', '--change', 'aaa', name='aaa_review5.md'); assert rc != 0 and 'one report is one round' in out, 'the same report under the next number: ' + out
    finally: r.close()


def a_second_area_keeps_the_commit(script):
    """A clean report of the failed commit, saved for a second area after a new commit, did not look at the new commit."""
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 1); rc, out = save(r, 'aaa'); assert rc == 0, out      # the second failed round and the clean report look at the same commit
        text = report(area='alpha', extra='\nREAL findings: 0\nsame commit\n')
        rc, out = r.save(text, '--area', 'beta', '--change', 'aaa', name='aaa_review3.md'); assert rc == 0, out
        patch(r, text=CODE + 'z = 1\n'); rc, out = r.save(text, '--area', 'alpha', '--change', 'aaa', name='aaa_review3.md'); assert rc == 0, out
        assert 'aaa (alpha, beta): 1 of 5' in status(r), status(r)
    finally: r.close()


def redesign_thaws_what_it_names(script):
    """Early attack: a redesign of an area the change merely was reviewed in, or another change's redesign, must not thaw it."""
    r = Repo(script)
    try:
        start(r, 'first'); patch(r, 'a/y.py', CODE.replace('step_', 'other_step_').replace('value +', 'value -')); reviews(r, 'bbb', 6)
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'first'); start(r, 'second', 'main')      # bbb's record is in the log; its code is no longer this branch's work
        patch(r); reviews(r, 'aaa', 1, area='beta'); reviews(r, 'aaa', 1, area='beta', real=False); reviews(r, 'aaa', 6)
        approve(r, 'beta'); rc, out = r.fr('redesign', 'beta'); assert rc != 0 and 'no frozen change' in out, 'beta froze nothing: ' + out
        approve(r, 'alpha'); rc, out = r.fr('redesign', 'alpha', '--change', 'aaa'); assert rc == 0 and 'thawed for aaa' in out, out
        commit(r); out = status(r); assert 'aaa (alpha, beta): 0 of 5' in out and 'bbb (alpha): 5 of 5 failed fix rounds  FROZEN' in out, out
        reviews(r, 'ccc', 1, area='beta'); reviews(r, 'ccc', 5)
        approve(r, 'alpha', 'for ccc'); rc, out = r.fr('redesign', 'alpha', '--change', 'ccc'); assert rc == 0, out
        assert 'ccc (alpha, beta): 5 of 5 failed fix rounds  FROZEN' in status(r), 'it froze with two areas open: one redesign is not enough: ' + status(r)
        approve(r, 'beta', 'for ccc'); rc, out = r.fr('redesign', 'beta', '--change', 'ccc'); assert rc == 0, out
        assert 'ccc (alpha, beta): 0 of 5' in status(r), status(r)
    finally: r.close()


def hand_edits(script):
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 6); log = r.d / 'ops/fix_rounds.csv'; good = log.read_text(); L = good.splitlines()
        def with_rows(rows): log.write_text('\n'.join([L[0]] + rows) + '\n')
        def cell(k, i, v): c = L[k].split(','); c[i] = v; return ','.join(c)
        with_rows([cell(k, 7, 'old') if k % 2 else L[k] for k in range(1, 7)]); refused(r, 'rows relabelled', says='which its report does not')
        with_rows(L[1:6]); commit(r, 'drop a row'); refused(r, 'a committed row deleted', says='gone or changed')
        r.g('reset', '-q', '--hard', 'HEAD~1'); with_rows([','.join(l.split(',')[:7]) for l in L[1:]]); refused(r, 'the two new fields blanked', says='gone or changed')
        with_rows([','.join(L[1].split(',')[:8])] + L[2:]); rc, out = r.check(); assert rc == 1 and 'cannot be read' in out, 'a row is 7 or 9 wide: ' + out
        log.write_text(good); start(r, 'q', r.base); patch(r, 'a/y.py', OTHER); text = report(('Q1', 'REAL'), extra='\nnew\n'); rc, out = r.save(text, '--area', 'alpha', '--change', 'qqq', name='qqq_review1.md'); assert rc == 0, out
        log.write_text(log.read_text().replace(log.read_text().splitlines()[-1].split(',')[8], '0' * 40 + '..' + '1' * 40)); refused(r, 'an unpushed row\'s commit edited', says='is not on this branch')
    finally: r.close()


def only_committed_work(script):
    r = Repo(script)
    try:
        (r.d / 'a').mkdir(); (r.d / 'a/x.py').write_text(CODE); log = (r.d / 'ops/fix_rounds.csv').read_text()
        rc, out = save(r, 'aaa'); assert rc != 0 and 'commit the work' in out and 'a/x.py' in out, 'a review before its commit: ' + out
        assert (r.d / 'ops/fix_rounds.csv').read_text() == log
        commit(r, 'the work'); reviews(r, 'aaa', 1)
        start(r, 'records'); r.g('checkout', 'work', '--', 'docs/reviews', 'ops/fix_rounds.csv'); commit(r)
        refused(r, 'rows without the commit they reviewed', says='is not on this branch')
    finally: r.close()


def names_and_numbers(script):
    r = Repo(script)
    try:
        patch(r); text = report((1, 'REAL'))
        for name in ('r.md', 'notes.md', 'work.md', 'other_review1.md', 'work_review.md'):
            rc, out = r.save(text, name=name); assert rc != 0 and 'is named work_review<N>.md' in out, f'{name}: {out}'
            (r.d / name).unlink()
        rc, out = r.save(text, name='work_review2.md'); assert rc != 0 and 'next report of change "work" is work_review1.md' in out, out
        for bad in ('no/slash', 'two words', ''):
            rc, out = r.save(text, '--change', bad, name='work_review1.md'); assert rc != 0 and 'say which change' in out, f'{bad!r}: {out}'
        f = r.d / 'work_review1.md'; f.write_text(text); rc, out = r.run('review.py', 'save', 'code', str(f)); assert rc != 0 and '--change <id>' in out, 'no default, not even the branch: ' + out
        rc, out = r.save(text, name='work_review1.md'); assert rc == 0 and 'change work' in out, out
        commit(r); rc, out = r.save(report((2, 'REAL')), name='work_review3.md'); assert rc != 0 and 'work_review2.md' in out, out
        r.g('switch', '-q', '--detach'); rc, out = r.save(report((2, 'REAL')), '--change', '157', name='157_review1.md'); assert rc == 0 and 'change 157' in out, 'an id that is no branch: ' + out
    finally: r.close()


def old_rows_and_append_only(script):
    """Rows of 7 fields (before 23 Dec 2026) are read by their report's name; the file only ever grows at its end."""
    r = Repo(script)
    try:
        patch(r); log = r.d / 'ops/fix_rounds.csv'; reviews(r, 'aaa', 2)
        log.write_text(HEAD + ''.join(','.join(l.split(',')[:7]) + '\n' for l in log.read_text().splitlines()[1:])); r.g('commit', '-qam', 'as the old tool wrote them')
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work'); base = r.g('rev-parse', 'HEAD'); old = log.read_bytes()
        start(r, 'next', base); assert 'aaa (alpha): 1 of 5' in status(r), status(r)
        patch(r, 'a/y.py', OTHER); out = reviews(r, 'aaa', 1); assert 'change aaa: failed fix rounds 2 of 5' in out, out
        assert log.read_bytes().startswith(old) and len(log.read_bytes()) > len(old), 'only the end grows'
        assert len(log.read_text().splitlines()[-1].split(',')) == 9
        passes(r, 'both widths in one log', base)
    finally: r.close()


def the_longest_record_wins(script):
    """One name, several logs: the log that knows most about the change decides whether it is frozen (a stale copy does not keep a redesigned change frozen; a child that went on does freeze its parent)."""
    r = Repo(script)
    try:
        first = frozen_on_work(r); r.g('branch', 'stale')
        approve(r, 'alpha'); rc, out = r.fr('redesign', 'alpha'); assert rc == 0, out
        commit(r); patch(r, text=CODE + 'z = 3  # the new design\n'); passes(r, 'redesigned here; an older copy of the branch still says frozen')
        start(r, 'parent'); patch(r, 'a/y.py', OTHER); reviews(r, 'ppp', 3); start(r, 'child', 'parent'); reviews(r, 'ppp', 3)
        r.g('switch', '-q', 'parent'); refused(r, 'the child\'s longer record', says='change ppp is FROZEN after 5')
    finally: r.close()


def redesign_keeps_it_going(script):
    """At the limit the change goes the redesign way and then carries on: nobody has to wait for Albert."""
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 6)
        approve(r, 'alpha'); rc, out = r.fr('redesign', 'alpha'); assert rc == 0, out
        commit(r, 'redesign'); patch(r, text=CODE + 'z = 3  # built to the new design\n'); passes(r, 'thawed')
        out = reviews(r, 'aaa', 1); assert 'change aaa: failed fix rounds 0 of 5' in out, 'the count starts again, under the same change: ' + out
    finally: r.close()


def cannot_look_refuses(script):
    """Killed half-way, a damaged log, a damaged log elsewhere: the tool refuses or carries on correctly, never reads "no rounds"."""
    r = Repo(script)
    try:
        frozen_on_work(r)
        log = r.d / 'ops/fix_rounds.csv'; good = log.read_text()
        start(r, 'broken'); log.write_text(good + 'half a row'); r.g('commit', '-qam', 'damaged log that holds the frozen reviews')
        start(r, 'fresh'); patch(r, 'a/y.py', OTHER); r.g('branch', '-D', 'work')
        rc, out = save(r, 'aaa', 1); assert rc != 0 and 'cannot be read' in out, 'the only record of this name is damaged: refuse: ' + out
        rc, out = r.fr('check', '--base', 'no-such-ref'); assert rc == 1 and 'fix rounds: ok' not in out and 'Traceback' not in out, out
        r.g('branch', '-D', 'broken'); start(r, 'again')
        text = report((1, 'REAL')); (r.d / 'docs/reviews').mkdir(parents=True, exist_ok=True); (r.d / 'docs/reviews/again_review1.md').write_text(text)      # killed after the copy, before the row
        rc, out = r.save(text, name='again_review1.md'); assert rc == 0 and 'logged' in out, 'run again after a kill: ' + out
        log.write_bytes(b'\xff\xfe'); rc, out = r.check(); assert rc == 1 and 'Traceback' not in out, out
    finally: r.close()


def frozen_change_anywhere(script):
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 6)
        start(r, 'side', 'work'); patch(r, 'pipeline/elsewhere.py', 'def outside_every_area(value):\n    return value\n'); out = refused(r, 'a file outside every area')
        assert 'pipeline/elsewhere.py' in out, 'the outside file itself is named: ' + out
        start(r, 'notes', 'work'); patch(r, 'memory/MEMORY.md', 'a lesson written down while the change is frozen\n')
        rc, out = r.check(); assert 'memory/MEMORY.md' not in out, 'record keeping is not a patch: ' + out
        r.g('switch', '-q', 'work'); (r.d / 'ops/fix_areas.yaml').write_text('beta: [b/*]\n'); commit(r, 'area dropped')
        out = refused(r, 'the frozen area removed', says='gone from ops/fix_areas.yaml'); assert 'narrowed' in out, out
    finally: r.close()


def union_merge_order(script):
    """The fast-merge branch makes the log merge=union: merging main into a branch then puts the branch's rows BEFORE main's. Another change's redesign must not reset ours."""
    r = Repo(script)
    try:
        (r.d / '.gitattributes').write_text('ops/fix_rounds.csv merge=union\n'); r.g('add', '-A'); r.g('commit', '-qm', 'attrs'); base = r.g('rev-parse', 'HEAD')
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work')
        start(r, 'mine', base); patch(r); reviews(r, 'aaa', 6)
        start(r, 'theirs', base); patch(r, 'a/y.py', OTHER); reviews(r, 'bbb', 6)
        approve(r, 'alpha'); rc, out = r.fr('redesign', 'alpha'); assert rc == 0 and 'thawed for bbb' in out, out
        commit(r, 'redesign of bbb')
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'theirs'); r.g('switch', '-q', 'mine'); r.g('merge', '-q', '-m', 'merge main', 'main')
        rows = (r.d / 'ops/fix_rounds.csv').read_text().splitlines()
        assert ',aaa,' in rows[1] and ',redesign,' in rows[-1], 'union order: ours first, main\'s redesign last: ' + str(rows)
        out = status(r); assert 'aaa (alpha): 5 of 5 failed fix rounds  FROZEN' in out and 'bbb (alpha): 0 of 5' in out, out
        rc, out = r.check('main'); assert rc == 1 and 'change aaa is FROZEN' in out and 'append-only' in out, 'and the reordered log itself is refused: ' + out
    finally: r.close()


SCENARIOS = [two_changes_one_area, the_limit, renamed_and_copied_branches, mostly_the_frozen_lines, a_tiny_overlap_is_not_a_continuation, follow_up_after_the_records_are_on_main,
             another_name_on_the_same_branch, unrelated_work_is_never_joined, trailers_of_a_frozen_change, clean_reports, one_report_one_round, a_second_area_keeps_the_commit, redesign_thaws_what_it_names, hand_edits,
             only_committed_work, names_and_numbers, old_rows_and_append_only, the_longest_record_wins, redesign_keeps_it_going, cannot_look_refuses, frozen_change_anywhere, union_merge_order]
# name -> (the text of a rule line in the script, what breaks it, the scenario that must then fail)
MUTATIONS = {
    'counted per area': ("return r.get('change') or key_of(r['source'])", "return r['area']", two_changes_one_area),
    'limit one higher': ('LIMIT = 5 ', 'LIMIT = 6 ', the_limit),
    'limit one lower': ('LIMIT = 5 ', 'LIMIT = 4 ', the_limit),
    'a second area is a second round': ("if first:\n                    t['rounds']", "if True:\n                    t['rounds']", one_report_one_round),
    'clean covers nothing': ("t['open'] <= covered and", "True and", clean_reports),
    'clean of the same commit': ("all(later(f, head) for f in t['failed'])", 'True', clean_reports),
    'clean never resets': ("t['open'] <= covered and", "False and", clean_reports),
    'clean thaws a frozen change': ("elif t['rounds'] < LIMIT and", 'elif True and', the_limit),
    'redesign thaws every change': ('if (not named or c in named) and', 'if', redesign_thaws_what_it_names),
    'redesign ignores the open areas': ("if not t['open']: fresh(t)", 'fresh(t)', redesign_thaws_what_it_names),
    'other logs not read': ('logs.append((False, parse(text)))', 'pass', renamed_and_copied_branches),
    'own log never preferred': ("k = (len(known[c]), here)", 'k = (0, not here)', the_longest_record_wins),
    'shortest record trusted': ('if c not in size or k > size[c]', 'if c not in size', the_longest_record_wins),
    'no continuation check': ("if both >= ENOUGH and both >= MOSTLY * len(seen): out.append(c)", 'pass', renamed_and_copied_branches),
    'any overlap continues': ('MOSTLY, ENOUGH = 0.5, 4 ', 'MOSTLY, ENOUGH = 0.1, 4 ', mostly_the_frozen_lines),
    'the whole change needed': ('MOSTLY, ENOUGH = 0.5, 4 ', 'MOSTLY, ENOUGH = 1.0, 4 ', mostly_the_frozen_lines),
    'no floor of lines': ('MOSTLY, ENOUGH = 0.5, 4 ', 'MOSTLY, ENOUGH = 0.5, 1 ', a_tiny_overlap_is_not_a_continuation),
    'indentation kept': ('out.add((path, l[0] + l[1:].strip()))', 'out.add((path, l))', mostly_the_frozen_lines),
    'save does not check continuation': ("if other: raise Bad(f'this continues", "if False: raise Bad(f'this continues", another_name_on_the_same_branch),
    'a default is guessed': ("    base = my_base(); commit", "    change = change or 'work'\n    base = my_base(); commit", names_and_numbers),
    'any id accepted': ("if not re.fullmatch(r'[A-Za-z0-9._-]+', change): raise", "if False: raise", names_and_numbers),
    'a second save claims the new commit': ("if same: commit = same[0]['commit'] or commit", 'pass', a_second_area_keeps_the_commit),
    'any report name': ("if not m: raise Bad(f'the report of change", "if not m: m = re.match('(1)', '1')\n        if False: raise Bad(f'the report of change", names_and_numbers),
    'any number': ("if not same and int(m.group(1)) != max(used, default=0) + 1: raise", "if False: raise", names_and_numbers),
    'same report twice': ("raise Bad('this report is already logged under another name", "print('this report is already logged under another name", one_report_one_round),
    'uncommitted work accepted': ("if dirty: raise Bad(", "if False: raise Bad(", only_committed_work),
    'commit need not be on the branch': ("or not is_ancestor(head, 'HEAD'): bad.append", "or False: bad.append", only_committed_work),
    'change column not checked': ("elif not re.fullmatch(re.escape(r['change'])", "elif False and not re.fullmatch(re.escape(r['change'])", hand_edits),
    'history not compared': ("if any(tuple(r.values()) not in now for r in held):", "if False:", hand_edits),
    'branch rows not carried': ("carried = {change_of(r) for r in new if", "carried = {change_of(r) for r in [] if", renamed_and_copied_branches),
    'trailers of a frozen change ignored': ("if not why and ch in named:", "if False:", trailers_of_a_frozen_change),
    'only the areas are frozen': ("why = ', '.join([f for f in files if f and not f.startswith(RECORDS)][:3]) if ch in cold else ''",
                                  "why = ', '.join([f for f in files if f.startswith(('a/', 'c/'))][:3]) if ch in cold else ''", frozen_change_anywhere),
    'records count as patches': ("if f and not f.startswith(RECORDS)][:3]", "if f][:3]", frozen_change_anywhere),
    'gone area silent': ("for a in areas_ - set(ar): bad.append", "for a in []: bad.append", frozen_change_anywhere),
    'damaged record elsewhere skipped': ('if any(k in text for k in keys): raise', 'if False: raise', cannot_look_refuses),
    'traceback instead of a refusal': ('except (Bad, OSError, UnicodeError, csv.Error) as e: print(', 'except Bad as e: print(', cannot_look_refuses),
}


def test_two_unrelated_changes_in_one_area(): two_changes_one_area(SCRIPT)
def test_five_failed_rounds_freeze_the_change(): the_limit(SCRIPT)
def test_renaming_or_copying_the_branch(): renamed_and_copied_branches(SCRIPT)
def test_mostly_the_frozen_lines(): mostly_the_frozen_lines(SCRIPT)
def test_a_tiny_overlap(): a_tiny_overlap_is_not_a_continuation(SCRIPT)
def test_follow_up_after_the_records_are_on_main(): follow_up_after_the_records_are_on_main(SCRIPT)
def test_another_name_on_the_same_branch(): another_name_on_the_same_branch(SCRIPT)
def test_unrelated_work_is_never_joined(): unrelated_work_is_never_joined(SCRIPT)
def test_trailers_of_a_frozen_change(): trailers_of_a_frozen_change(SCRIPT)
def test_clean_reports(): clean_reports(SCRIPT)
def test_one_report_one_round(): one_report_one_round(SCRIPT)
def test_a_second_area_keeps_the_commit(): a_second_area_keeps_the_commit(SCRIPT)
def test_redesign_thaws_what_it_names(): redesign_thaws_what_it_names(SCRIPT)
def test_hand_edits(): hand_edits(SCRIPT)
def test_only_committed_work(): only_committed_work(SCRIPT)
def test_names_and_numbers(): names_and_numbers(SCRIPT)
def test_old_rows_and_append_only(): old_rows_and_append_only(SCRIPT)
def test_the_longest_record_wins(): the_longest_record_wins(SCRIPT)
def test_redesign_then_carry_on(): redesign_keeps_it_going(SCRIPT)
def test_cannot_look_refuses(): cannot_look_refuses(SCRIPT)
def test_a_frozen_change_takes_no_patch_anywhere(): frozen_change_anywhere(SCRIPT)
def test_union_merge_order(): union_merge_order(SCRIPT)


# Where a stated limit must equal LIMIT: everything a tool prints or an agent is handed as the rule NOW. Deliberately not scanned, because they are append-only history
# that keeps the old words with a dated note after them: channel/RULES.md (the old R21a line, then the 23 Dec line), channel/PILOT_LESSONS.md, memory/DECISIONS.md,
# evals/INBOX.md, docs/QUALITY_SYSTEM.md (I1 and the table row, then the 23 Dec note), docs/reviews/, learning/, sessions/.
NOW = ('scripts/*.sh', 'scripts/*.py', '.githooks/*', 'channel/CURRENT_RULES.md', '.claude/agents/*.md', 'AGENTS.md')
NUMBERS = dict(one=1, two=2, three=3, four=4, five=5, six=6, seven=7)
STATED = re.compile(r'\b(\d+|' + '|'.join(NUMBERS) + r')[- ](?:failed[- ](?:fix[- ])?rounds?|fix[- ]rounds?|round[- ]rule|rounds?, then (?:a )?redesign)', re.I)


def other_limits(text, limit=5):
    return [m.group(0) for m in STATED.finditer(text) if NUMBERS.get(m.group(1).lower(), int(m.group(1)) if m.group(1).isdigit() else 0) != limit]


def test_no_message_states_another_limit():
    for stale in ('the two-round rule', 'two failed fix rounds freeze', 'the two-failed-fix-rounds rule', 'after 2 failed rounds', '4 fix rounds', 'Three rounds, then redesign'):
        assert other_limits(stale), 'the sweep misses: ' + stale
    assert not other_limits('5 failed fix rounds; five failed fix rounds; 3 of 5 failed fix rounds')
    sys.path.insert(0, str(ROOT / 'scripts'))
    import fix_rounds as fr
    files = [f for g in NOW for f in ROOT.glob(g) if f.is_file()]
    assert len(files) > 50, len(files)
    bad = [f'{f.relative_to(ROOT)}: "{m}"' for f in files for m in other_limits(f.read_text(errors='replace'), fr.LIMIT)]
    assert not bad, f'states a fix-round limit other than {fr.LIMIT}: {bad}'
    assert f'R21a now: {fr.LIMIT} failed fix rounds' in (ROOT / 'channel/CURRENT_RULES.md').read_text(), 'the current rules view shows the rule as it is now'


def test_the_real_log_reads_by_change():
    """The 37 rows written before the change column (the log is append-only, so they never move)."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    import fix_rounds as fr
    old = fr.parse((ROOT / 'ops/fix_rounds.csv').read_text())[:37]      # main at fc2f32ee
    t = fr.tally(old)
    assert sorted(t) == ['aptcache', 'ciapt', 'citimeouts', 'cloudtail', 'memunion', 'quality_phase1', 'r21g', 'ruleskb'], sorted(t)
    assert not [c for c, v in t.items() if v['frozen']], t
    assert (t['aptcache']['rounds'], t['aptcache']['areas'], t['aptcache']['frozen']) == (0, {'ship-checks'}, False), 'three reviews of the apt cache are one change: ' + str(t['aptcache'])


def test_the_picture_cache_reads_as_three_of_five():
    """The real case of 23 Dec: four reviews of one change, each with a REAL finding, frozen under the old rule."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    import fix_rounds as fr
    shas = ('876eae021173be80abec6ecbaeca10caf407846d3368dee57ba93a4c88857666', '2e7d691e4a19dfe63c76e191dce0871dde4012757d8cfdb343e28837c26ca042',
            'e4882b883be2d9f839c13e3053c42071b20e99eb4560ab75522a5a8821c10d72', '18790a5ccf886ccea7632f577f6be486878624ae2905abeef8ef2673606a2726')
    text = HEAD + ''.join(f'2026-12-23,picture-cache,review,1,{i},docs/reviews/pcache_review{n}.md,{h}\n' for n, (i, h) in enumerate(zip(('P1', 'Q1', 'S1', 'V1'), shas), 1))
    t = fr.tally(fr.parse(text)); assert list(t) == ['pcache'] and (t['pcache']['rounds'], t['pcache']['frozen']) == (3, False), t
    t = fr.tally(fr.parse(text + f'2026-12-23,picture-cache,review,0,,docs/reviews/pcache_review5.md,{"0" * 64}\n')); assert t['pcache']['rounds'] == 0, 'its clean fifth report: ' + str(t)



def test_mutations_are_caught():
    alive = []
    for name, (old, new, scenario) in MUTATIONS.items():
        assert SCRIPT.count(old) == 1, f'mutation "{name}" no longer matches the script'
        try: scenario(SCRIPT.replace(old, new)); alive.append(name)
        except AssertionError: pass
    assert not alive, f'mutations survived: {alive}'


if __name__ == '__main__':
    fails = []
    for n, f in list(sorted(globals().items())):
        if n.startswith('test_') and callable(f) and f.__module__ == __name__:
            try: f()
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}'[:700])
    print('\n'.join(fails) if fails else 'fix rounds per change test: all good'); sys.exit(1 if fails else 0)
