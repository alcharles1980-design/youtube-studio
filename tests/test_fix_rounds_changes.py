"""Failed fix rounds are counted per change, not per area (docs/QUALITY_SYSTEM.md Q4, note of 23 Dec 2026): runs the real scripts in a scratch repo.
Albert, 23 Dec 2026 22:09 ET: "failed review rounds should be per change instead, and take that up to 4 or 5 ... keep fixing them until they're done."
A change is the id stated when its review is saved; one branch has one; nothing is read from other branches and no code is compared. The cases named F1.. and E.. are the ones two
unlogged attack passes broke on earlier versions. Mutation check: each rule line broken in a copy must make a scenario fail.
Run: python3 tests/test_fix_rounds_changes.py"""
import hashlib, pathlib, re, sys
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


def save_as(r, change, name, text=None, area='alpha', *more):
    return r.save(text or report((name, 'REAL'), area=area), '--area', area, '--change', change, *more, name=name)


def frozen_on_work(r, n=6, area='alpha'):
    patch(r); reviews(r, 'aaa', n, area=area)


def approve(r, area, change, note=''):
    """A spec and its approval, a new file each time; saved, never overwritten."""
    red = r.d / 'docs/redesign'; red.mkdir(parents=True, exist_ok=True)
    (red / f'{area}.md').write_text(f'new design for {change} {note}'); sha = r.fr('spec-sha', area)[1].strip()
    n = 1
    while (r.d / f'docs/reviews/{change}-{n}.review.md').exists(): n += 1
    f = red / f'{change}-{n}.review.md'; f.write_text(f'REAL findings: 0\nReviewer: fresh\nSpec sha256: {sha}\nRedesign verdict: APPROVE\n')
    rc, out = r.run('review.py', 'save', 'code', str(f), '--area', area); assert rc == 0 and 'the approval of the redesign' in out, out


def redo(r, area, change, note=''):
    approve(r, area, change, note); rc, out = r.fr('redesign', area, '--change', change); assert rc == 0, out


def two_changes_one_area(script):
    r = Repo(script)
    try:
        start(r, 'one'); patch(r); reviews(r, 'aaa', 4)
        start(r, 'two'); patch(r, 'a/y.py', OTHER); reviews(r, 'bbb', 4)
        out = status(r); assert 'bbb (alpha): 3 of 5' in out and 'FROZEN' not in out, out
        start(r, 'train', 'two'); r.g('merge', '-q', '--no-commit', '-s', 'ours', 'one'); r.g('checkout', 'one', '--', 'a/x.py', 'docs/reviews')
        log = r.d / 'ops/fix_rounds.csv'; log.write_text(log.read_text() + ''.join(l + '\n' for l in r.g('show', 'one:ops/fix_rounds.csv').splitlines()[1:])); commit(r, 'train')
        out = status(r); assert 'aaa (alpha): 3 of 5' in out and 'bbb (alpha): 3 of 5' in out, 'six failed rounds in one area, three each: ' + out
        passes(r, 'a train of two changes in one area')
    finally: r.close()


def the_limit(script):
    r = Repo(script)
    try:
        patch(r); out = reviews(r, 'aaa', 5); assert '4 of 5' in out and 'FROZEN' not in out, out
        patch(r, text=CODE + 'x = 1  # fifth patch round\n'); passes(r, 'four failed rounds are not frozen')
        out = reviews(r, 'aaa', 1); assert '5 of 5' in out and 'FROZEN' in out, out
        out = refused(r, 'five failed rounds freeze the change')
        assert 'fix_rounds.py redesign alpha --change aaa' in out and 'review.py save code docs/redesign/aaa-1.review.md' in out, 'the message says how to go on: ' + out
        patch(r, text=CODE + 'y = 2  # sixth patch round\n'); refused(r, 'a sixth patch round')
        out = reviews(r, 'aaa', 1, real=False); assert 'FROZEN' in out, out; refused(r, 'a clean report does not thaw a frozen change')
        start(r, 'else'); patch(r, 'a/y.py', OTHER); passes(r, 'another change may still patch the area')
    finally: r.close()


def renamed_and_child_branches(script):
    """The rows travel with the branch, so a new branch name changes nothing."""
    r = Repo(script)
    try:
        frozen_on_work(r)
        r.g('branch', '-m', 'work', 'innocent'); refused(r, 'a renamed branch', says='change aaa is FROZEN after 5')
        start(r, 'child', 'innocent'); patch(r, 'c/z.py', OTHER); refused(r, 'a branch cut from the frozen one', says='change aaa is FROZEN after 5')
    finally: r.close()


def nothing_is_joined_by_content(script):
    """F3, F5: the same lines, the same generated page, the same file: under another id on another branch it is another change (a stated known limit)."""
    r = Repo(script)
    try:
        patch(r); patch(r, 'docs/INDEX.md', ''.join(f'line {n}\n' for n in range(40))); reviews(r, 'aaa', 6)
        start(r, 'fresh'); patch(r); patch(r, 'docs/INDEX.md', ''.join(f'line {n}\n' for n in range(40)))
        out = reviews(r, 'zzz', 2); assert 'change zzz: failed fix rounds 1 of 5' in out, out
        passes(r, 'identical work under another id')
    finally: r.close()


def other_branches_are_not_read(script):
    """F1: a longer clean record under the same id on a side branch does not unfreeze; a frozen change on a branch that has not landed freezes nothing elsewhere."""
    r = Repo(script)
    try:
        frozen_on_work(r)
        start(r, 'side'); patch(r, 'a/y.py', OTHER)
        for k in range(1, 8): reviews(r, 'aaa', 1, real=False, extra=str(k))
        passes(r, 'the side branch has its own clean log'); assert 'aaa (alpha): 0 of 5' in status(r), status(r)
        r.g('switch', '-q', 'work'); refused(r, 'still frozen on its own branch', says='change aaa is FROZEN after 5')
    finally: r.close()


def one_branch_one_change(script):
    """F2, E9: a second id on a branch is refused; --continues carries the count; the old and the new name share it."""
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 4)
        rc, out = save(r, 'zzz'); assert rc != 0 and 'one branch has one change' in out and 'aaa (3 of 5' in out and '--continues aaa' in out, out
        text = report(('Z', 'REAL'))
        rc, out = save_as(r, 'zzz', 'zzz_review1.md', text, 'alpha', '--continues', 'nothing'); assert rc != 0 and 'no review of that change' in out, out
        rc, out = save_as(r, 'zzz', 'zzz_review1.md', text, 'alpha', '--continues', 'aaa'); assert rc == 0 and 'change zzz: failed fix rounds 4 of 5' in out, 'the count goes with it: ' + out
        commit(r); assert 'aaa = zzz (alpha): 4 of 5' in status(r), status(r)
        out = reviews(r, 'aaa', 1); assert 'change aaa: failed fix rounds 5 of 5' in out, 'the old name counts in the same place: ' + out
        refused(r, 'frozen under either name', says='change aaa is FROZEN after 5')
    finally: r.close()


def a_second_id_before_the_commit(script):
    r = Repo(script)
    try:
        patch(r); rc, out = save(r, 'aaa'); assert rc == 0, out
        rc, out = save(r, 'zzz'); assert rc != 0 and 'one branch has one change' in out, 'the row is not committed yet: ' + out
    finally: r.close()


def continues_is_not_a_way_out(script):
    r = Repo(script)
    try:
        start(r, 'old'); patch(r, 'a/y.py', OTHER); reviews(r, 'ooo', 1, real=False)
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'old'); start(r, 'mine', 'main'); patch(r); reviews(r, 'aaa', 5)
        rc, out = save_as(r, 'zzz', 'zzz_review1.md', None, 'alpha', '--continues', 'ooo'); assert rc != 0 and 'names a change of this branch' in out, 'a clean old change cannot be borrowed: ' + out
        rc, out = save_as(r, 'ooo', 'ooo_review2.md', None, 'alpha', '--continues', 'aaa'); assert rc != 0 and 'already has reviews of its own' in out, out
        log = r.d / 'ops/fix_rounds.csv'; log.write_text(log.read_text() + '2026-12-24,alpha,continue,,,ooo,x,aaa,\n'); commit(r, 'a hand row')
        assert 'aaa (alpha): 4 of 5' in status(r), 'a hand row cannot swap a count for a clean one: ' + status(r)
    finally: r.close()


def merged_and_reverted_branches(script):
    """F7: rows that arrive by merging another branch are not this branch's own id, and reverting that merge is not an edit of the log."""
    r = Repo(script)
    try:
        start(r, 'one'); patch(r); reviews(r, 'aaa', 1)
        start(r, 'train'); patch(r, 'a/y.py', OTHER); r.g('merge', '-q', '--no-ff', '-m', 'take one', 'one')
        rc, out = save(r, 'ttt'); assert rc == 0, 'a merged branch does not hand over its id: ' + out
        r.g('checkout', '-q', '--', '.'); r.g('clean', '-qfd')
        passes(r, 'a train')
        log = r.d / 'ops/fix_rounds.csv'; good = log.read_text(); log.write_text(HEAD); commit(r, 'drop the merged rows, keep the merged work')
        refused(r, 'a row that arrived by a merge removed by hand', says='its work is still here')
        r.g('reset', '-q', '--hard', 'HEAD~1'); r.g('revert', '--no-edit', '-m', '1', 'HEAD'); passes(r, 'the change taken out of the train again')
        start(r, 'two-train', 'one'); patch(r, 'c/z.py', OTHER); r.g('switch', '-q', '-c', 'dropper', r.base); patch(r, 'a/y.py', OTHER)
        r.g('merge', '-q', '--no-ff', '--no-commit', 'two-train'); log.write_text(HEAD); commit(r, 'rows dropped while merging')
        refused(r, 'rows dropped inside the merge commit', says='its work is still here')
        start(r, 'papers', r.base); r.g('checkout', 'one', '--', 'ops/fix_rounds.csv', 'docs/reviews'); commit(r, 'records only')
        start(r, 'taker', r.base); patch(r, 'a/y.py', OTHER); r.g('merge', '-q', '--no-ff', '-m', 'take records', 'papers'); log.write_text(HEAD); r.g('rm', '-qr', 'docs/reviews'); commit(r, 'drop them, reports and all')
        refused(r, 'a merge of records only has no work to take out', says='its work is still here')
    finally: r.close()


def unrelated_work_is_never_joined(script):
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 4)
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work'); base = r.g('rev-parse', 'HEAD')
        start(r, 'later', base); patch(r, 'c/new.py', 'def whole_new_feature(value):\n    return value * 9\n', 'feature\n\nFixes: aaa_review1:AAA1')
        out = reviews(r, 'ddd', 1); assert 'change ddd: failed fix rounds 0 of 5' in out, 'main\'s ids are not this branch\'s, and fixing an old finding joins nothing: ' + out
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
    """A clean report of the same change covering every open area starts the count again."""
    r = Repo(script)
    try:
        patch(r)
        for k in range(3): reviews(r, 'aaa', 1); reviews(r, 'aaa', 1, real=False, area='beta')
        assert 'aaa (alpha, beta): 2 of 5' in status(r), 'one reviewer per area, one of them clean: ' + status(r)
        reviews(r, 'aaa', 1, real=False); assert 'aaa (alpha, beta): 0 of 5' in status(r), status(r)
        reviews(r, 'aaa', 1); reviews(r, 'aaa', 1, area='beta')
        text = report(area='alpha', extra='\nREAL findings: 0\nboth\n'); n = number(r, 'aaa')
        rc, out = save_as(r, 'aaa', f'aaa_review{n}.md', text); assert rc == 0, out
        assert 'aaa (alpha, beta): 1 of 5' in status(r), 'clean in one of two open areas: ' + status(r)
        rc, out = save_as(r, 'aaa', f'aaa_review{n}.md', text, 'beta'); assert rc == 0, out
        assert 'aaa (alpha, beta): 0 of 5' in status(r), 'the same clean report covers both: ' + status(r)
    finally: r.close()


def one_report_one_round(script):
    r = Repo(script)
    try:
        patch(r)
        for k in (1, 2, 3):
            text = report((f'A{k}', 'REAL'), extra=f'\n{k}\n')
            for area in ('alpha', 'beta'): rc, out = save_as(r, 'aaa', f'aaa_review{k}.md', text, area); assert rc == 0, out
        assert 'aaa (alpha, beta): 2 of 5' in status(r), 'three reports for two areas each are two failed rounds: ' + status(r)
        rc, out = save_as(r, 'aaa', 'aaa_review3.md', text); assert rc != 0 and 'already logged for this area' in out, out
        text = report(('A4', 'REAL'), extra='\n4\n'); rc, out = save_as(r, 'aaa', 'aaa_review4.md', text); assert rc == 0, out
        rc, out = save_as(r, 'bbb', 'bbb_review1.md', text, 'beta'); assert rc != 0 and 'one report is one round' in out, 'the same report under another change: ' + out
        rc, out = save_as(r, 'aaa', 'aaa_review5.md', text, 'beta'); assert rc != 0 and 'one report is one round' in out, 'the same report under the next number: ' + out
    finally: r.close()


def redesign_thaws_what_it_names(script):
    """E5: only the named change, only an area with an open round, only with its own approval, and all open areas."""
    r = Repo(script)
    try:
        start(r, 'first'); patch(r, 'a/y.py', OTHER); reviews(r, 'bbb', 6)
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'first'); start(r, 'second', 'main')
        patch(r); reviews(r, 'aaa', 1, area='beta'); reviews(r, 'aaa', 1, area='beta', real=False); reviews(r, 'aaa', 6)
        approve(r, 'beta', 'aaa'); rc, out = r.fr('redesign', 'beta', '--change', 'aaa'); assert rc != 0 and 'no open failed round' in out, 'beta froze nothing: ' + out
        approve(r, 'alpha', 'aaa'); rc, out = r.fr('redesign', 'alpha', '--change', 'bbb'); assert rc != 0 and 'bbb-<n>.review.md' in out, 'another change\'s approval: ' + out
        rc, out = r.fr('redesign', 'alpha', '--change', 'aaa'); assert rc == 0 and 'thawed for aaa' in out, out
        rc, out = r.fr('redesign', 'alpha'); assert rc == 2, 'the change must be named: ' + out
        commit(r); out = status(r); assert 'aaa (alpha, beta): 0 of 5' in out and 'bbb (alpha): 5 of 5 failed fix rounds  FROZEN' in out and 'redesign:' not in out, out
        passes(r, 'an approval is no round, and the branch may still save its own id', 'main')
        rc, out = save(r, 'aaa'); assert rc == 0, out
        r.g('checkout', '-q', '--', '.'); r.g('clean', '-qfd')
        start(r, 'both', 'main'); patch(r, 'c/z.py', OTHER); reviews(r, 'ccc', 1, area='beta'); reviews(r, 'ccc', 5)
        redo(r, 'alpha', 'ccc'); assert 'ccc (alpha, beta): 5 of 5 failed fix rounds  FROZEN' in status(r), 'two areas open: one redesign is not enough: ' + status(r)
        redo(r, 'beta', 'ccc'); assert 'ccc (alpha, beta): 0 of 5' in status(r), status(r)
        commit(r, 'ccc redesigned'); start(r, 'spec-only', 'main'); redo(r, 'alpha', 'bbb'); commit(r, 'the redesign of bbb on its own branch')
        rc, out = save(r, 'bbb'); assert rc == 0, 'an approval does not give the branch an id: ' + out
    finally: r.close()


def redesign_again_and_again(script):
    """F4: at the limit the change goes the redesign way and carries on, as often as it takes; no kept approval is overwritten or removed."""
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 6)
        redo(r, 'alpha', 'aaa', 'one'); rc, out = r.fr('redesign', 'alpha', '--change', 'aaa'); assert rc != 0, 'nothing open to thaw: ' + out
        commit(r, 'redesign'); patch(r, text=CODE + 'z = 3  # built to the new design\n'); passes(r, 'thawed')
        out = reviews(r, 'aaa', 1); assert 'change aaa: failed fix rounds 0 of 5' in out, 'the count starts again, under the same change: ' + out
        reviews(r, 'aaa', 5); refused(r, 'frozen a second time')
        rc, out = r.fr('redesign', 'alpha', '--change', 'aaa'); assert rc != 0 and 'already thawed this change once' in out, 'the old spec again: ' + out
        redo(r, 'alpha', 'aaa', 'two'); commit(r, 'redesign two'); passes(r, 'thawed again, both approvals kept')
        assert (r.d / 'docs/reviews/aaa-1.review.md').is_file() and (r.d / 'docs/reviews/aaa-2.review.md').is_file()
        f = r.d / 'docs/redesign/aaa-2.review.md'; f.write_text(f.read_text() + 'edited\n'); rc, out = r.run('review.py', 'save', 'code', str(f), '--area', 'alpha')
        assert rc != 0 and 'already holds another report' in out, 'an approval is never overwritten: ' + out
        start(r, 'next', 'work'); f = r.d / 'docs/reviews/aaa-1.review.md'; f.write_text(f.read_text() + 'edited after saving\n'); commit(r, 'an approval edited'); refused(r, 'the kept approval must stay as saved', says='no matching approval')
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
        log.write_text(good)
        red = r.d / 'docs/redesign'; red.mkdir(parents=True, exist_ok=True); f = red / 'zzz.review.md'; f.write_text('REAL findings: 0\n'); rc, out = r.run('review.py', 'save', 'code', str(f), '--area', 'alpha')
        assert rc != 0 and '--change <id>' in out, 'only <change>-<n>.review.md is an approval: ' + out
        start(r, 'q', r.base); f = r.d / 'aaa-1.review.md'; f.write_text('REAL findings: 0\n'); rc, out = r.run('review.py', 'save', 'code', str(f), '--area', 'alpha')
        assert rc != 0 and '--change <id>' in out, 'and only under docs/redesign/: ' + out
    finally: r.close()


def a_rewritten_history_is_a_note(script):
    """F6: after a rebase or amend the named commit is gone; the count does not depend on it."""
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 2)
        rc, out = r.check(); assert rc == 0 and 'note' not in out, out
        rows = (r.d / 'ops/fix_rounds.csv').read_text(); head = rows.splitlines()[-1].split(',')[8]; assert len(head) == 40, rows
        start(r, 'picked', r.base); patch(r, msg='the same work, a new commit'); r.g('checkout', 'work', '--', 'docs/reviews', 'ops/fix_rounds.csv'); commit(r)
        rc, out = r.check(); assert rc == 0 and 'note: the reviewed commit of 2 review row(s) is no longer on this branch' in out, out
        assert 'aaa (alpha): 1 of 5' in status(r), status(r)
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
        f = r.d / 'work_review1.md'; f.write_text(text); rc, out = r.run('review.py', 'save', 'code', str(f), '--area', 'alpha'); assert rc != 0 and '--change <id>' in out, 'no default, not even the branch: ' + out
        rc, out = r.save(text, name='work_review1.md'); assert rc == 0 and 'change work' in out, out
        commit(r); rc, out = r.save(report((2, 'REAL')), name='work_review3.md'); assert rc != 0 and 'work_review2.md' in out, out
        rc, out = save_as(r, 'WORK', 'WORK_review2.md', report((2, 'REAL'))); assert rc == 0 and 'failed fix rounds 1 of 5' in out, 'F11: case does not make a new change: ' + out
        commit(r); assert 'work (alpha): 1 of 5' in status(r), status(r); passes(r, 'mixed case')
    finally: r.close()


def old_rows_and_append_only(script):
    """Rows of 7 fields (before 23 Dec 2026) are read by their report's name; the file only ever grows at its end."""
    r = Repo(script)
    try:
        patch(r); log = r.d / 'ops/fix_rounds.csv'; reviews(r, 'aaa', 2)
        log.write_text(HEAD + ''.join(','.join(l.split(',')[:7]) + '\n' for l in log.read_text().splitlines()[1:])); r.g('commit', '-qam', 'as the old tool wrote them')
        rc, out = save(r, 'ops-work'); assert rc != 0 and 'reviews are of aaa' in out, 'old rows fix the branch\'s id too: ' + out
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work'); base = r.g('rev-parse', 'HEAD'); old = log.read_bytes()
        start(r, 'next', base); assert 'aaa (alpha): 1 of 5' in status(r), status(r)
        patch(r, 'a/y.py', OTHER); out = reviews(r, 'aaa', 1); assert 'change aaa: failed fix rounds 2 of 5' in out, out
        assert log.read_bytes().startswith(old) and len(log.read_bytes()) > len(old), 'only the end grows'
        assert len(log.read_text().splitlines()[-1].split(',')) == 9
        passes(r, 'both widths in one log', base)
        log.write_text(log.read_text() + '2026-12-22,alpha,thaw,,,memory/APPROVALS.md,abc\n'); assert 'aaa (alpha): 0 of 5' in r.fr('status')[1], 'the old thaw row names no change and frees the area\'s: ' + r.fr('status')[1]
        r.g('checkout', '-q', '--', '.'); start(r, 'old-redesign', base); red = r.d / 'docs/redesign'; red.mkdir(parents=True, exist_ok=True); (red / 'alpha.md').write_text('a spec'); sha = r.fr('spec-sha', 'alpha')[1].strip()
        text = f'REAL findings: 0\nReviewer: fresh\nSpec sha256: {sha}\nRedesign verdict: APPROVE\n'; (r.d / 'docs/reviews/alpha.review.md').write_text(text)
        log.write_text(old.decode() + f'2026-12-23,alpha,review,0,,docs/reviews/alpha.review.md,{hashlib.sha256(text.encode()).hexdigest()}\n2026-12-23,alpha,redesign,,,docs/redesign/alpha.md,{sha}\n'); commit(r, 'a redesign as the old tool logged it')
        passes(r, 'the old approval and redesign rows hold', base); out = status(r); assert 'aaa (alpha): 0 of 5' in out and '\nalpha (' not in '\n' + out, 'and the approval is not a change: ' + out
    finally: r.close()


def cannot_look_refuses(script):
    """Killed half-way, a damaged log, a bad base: the tool refuses or carries on correctly, never reads "no rounds"."""
    r = Repo(script)
    try:
        patch(r); log = r.d / 'ops/fix_rounds.csv'
        rc, out = r.fr('check', '--base', 'no-such-ref'); assert rc == 1 and 'fix rounds: ok' not in out and 'Traceback' not in out, out
        text = report((1, 'REAL')); (r.d / 'docs/reviews').mkdir(parents=True, exist_ok=True); (r.d / 'docs/reviews/work_review1.md').write_text(text)      # killed after the copy, before the row
        rc, out = r.save(text, name='work_review1.md'); assert rc == 0 and 'logged' in out, 'run again after a kill: ' + out
        commit(r); good = log.read_text(); log.write_text(good + 'half a row'); commit(r, 'damaged'); rc, out = r.check(); assert rc == 1 and 'cannot be read' in out, out
        log.write_text(good); commit(r, 'repaired'); passes(r, 'a damaged commit in between, repaired')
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
        start(r, 'said', 'work'); patch(r, 'memory/MEMORY.md', 'x\n', 'note\n\nArea: alpha'); rc, out = r.check(); assert '(Area: alpha)' in out, out
        start(r, 'odd', 'work'); patch(r, 'memory/MEMORY.md', 'y\n', 'note\n\nArea: nowhere'); rc, out = r.check(); assert 'which is not in ops/fix_areas.yaml' in out, out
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
        redo(r, 'alpha', 'bbb'); commit(r, 'redesign of bbb')
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'theirs'); r.g('switch', '-q', 'mine'); r.g('merge', '-q', '-m', 'merge main', 'main')
        rows = (r.d / 'ops/fix_rounds.csv').read_text().splitlines()
        assert ',aaa,' in rows[1] and ',redesign,' in rows[-1], 'union order: ours first, main\'s redesign last: ' + str(rows)
        out = status(r); assert 'aaa (alpha): 5 of 5 failed fix rounds  FROZEN' in out and 'bbb (alpha): 0 of 5' in out, out
        rc, out = r.check('main'); assert rc == 1 and 'change aaa is FROZEN' in out and 'append-only' in out, 'and the reordered log itself is refused: ' + out
    finally: r.close()


SCENARIOS = [two_changes_one_area, the_limit, renamed_and_child_branches, nothing_is_joined_by_content, other_branches_are_not_read, one_branch_one_change, a_second_id_before_the_commit,
             continues_is_not_a_way_out, merged_and_reverted_branches, unrelated_work_is_never_joined, trailers_of_a_frozen_change, clean_reports, one_report_one_round, redesign_thaws_what_it_names,
             redesign_again_and_again, hand_edits, a_rewritten_history_is_a_note, names_and_numbers, old_rows_and_append_only, cannot_look_refuses, frozen_change_anywhere, union_merge_order]
# name -> (the text of a rule line in the script, what breaks it, the scenario that must then fail)
MUTATIONS = {
    'counted per area': ("return (r.get('change') or key_of(r['source'])).lower()", "return r['area']", two_changes_one_area),
    'case makes a new change': ("return (r.get('change') or key_of(r['source'])).lower()", "return r.get('change') or key_of(r['source'])", names_and_numbers),
    'limit one higher': ('LIMIT = 5 ', 'LIMIT = 6 ', the_limit),
    'limit one lower': ('LIMIT = 5 ', 'LIMIT = 4 ', the_limit),
    'an approval is a round': ('elif approval(r): continue', 'elif False: continue', redesign_thaws_what_it_names),
    'a second area is a second round': ("if first: t['rounds']", "if True: t['rounds']", one_report_one_round),
    'clean covers nothing': ("t['open'] <= covered: fresh(t)", "True: fresh(t)", clean_reports),
    'clean never resets': ("t['open'] <= covered: fresh(t)", "False: fresh(t)", clean_reports),
    'clean thaws a frozen change': ("elif t['rounds'] < LIMIT and", 'elif True and', the_limit),
    'continue carries nothing': ('out[new] = out[old]; out[old]', 'pass; out[old]', one_branch_one_change),
    'continue row swaps a count': ('if old in out and new not in out:', 'if old in out:', continues_is_not_a_way_out),
    'redesign thaws every change': ("if (not named or named & set(t['names'])) and", 'if', redesign_thaws_what_it_names),
    'an old unnamed thaw row lost': ("if (not named or named & set(t['names'])) and", "if (named & set(t['names'])) and", old_rows_and_append_only),
    'redesign ignores the open areas': ("if not t['open']: fresh(t)", 'fresh(t)', redesign_thaws_what_it_names),
    'merged rows are own rows': ("'rev-list', '--first-parent', '--no-merges',", "'rev-list',", merged_and_reverted_branches),
    'merged rows may vanish': ("if lost and not taken_out(sha, first):", "if False:", merged_and_reverted_branches),
    'a revert is refused': ("if lost and not taken_out(sha, first):", "if lost:", merged_and_reverted_branches),
    'rows dropped in the resolution': ("for side in [sha, *sides] for r", "for side in [sha] for r", merged_and_reverted_branches),
    'a records-only merge counts as taken out': ("return bool(files) and not", "return not", merged_and_reverted_branches),
    'uncommitted rows are not own': ("own = added(rs, log_at('HEAD') or [])", 'own = []', a_second_id_before_the_commit),
    'the old approval is a change': ("or (not r.get('change') and r['real']", "or (False and r['real']", old_rows_and_append_only),
    'the old redesign row refused': ("(change_of(r) in names if change else approval(r)):", "change_of(r) in names:", old_rows_and_append_only),
    'an approval names the branch': ("('review', 'continue') and not approval(r)", "('review', 'continue')", redesign_thaws_what_it_names),
    'one branch, many ids': ("elif have and c not in have:", "elif False:", one_branch_one_change),
    'continues anything': ("if old not in t: raise Bad(", "if False: raise Bad(", one_branch_one_change),
    'continues over own reviews': ("if c in t and t[c] is not t[old]: raise", "if False: raise", continues_is_not_a_way_out),
    'continues another branch': ("if have and not any(t.get(h) is t[old] for h in have): raise", "if False: raise", continues_is_not_a_way_out),
    'any id accepted': ("if not re.fullmatch(r'[A-Za-z0-9._-]+', change): raise", "if False: raise", names_and_numbers),
    'a default is guessed': ("        if not re.fullmatch(r'[A-Za-z0-9._-]+', change)", "        change = change or 'work'\n        if not re.fullmatch(r'[A-Za-z0-9._-]+', change)", names_and_numbers),
    'any report name': ("if not m: raise Bad(f'the report of change", "if not m: m = re.match('(1)', '1')\n        if False: raise Bad(f'the report of change", names_and_numbers),
    'any number': ("and int(m.group(1)) != max(used, default=0) + 1: raise", "and False: raise", names_and_numbers),
    'same report twice in one area': ("raise Bad('this report is already logged for this area')", "print('this report is already logged for this area')", one_report_one_round),
    'same report under another change': ("raise Bad('this report is already logged under another change", "print('this report is already logged under another change", one_report_one_round),
    'any file is an approval': ("yes = re.fullmatch(r'(.+)-\\d+\\.review\\.md', src.name)", "yes = re.fullmatch(r'(.+?)(-\\d+)?\\.review\\.md', src.name)", hand_edits),
    'an approval from anywhere': ("and src.resolve().parent == (ROOT / REDESIGN).resolve()", "", hand_edits),
    'approval overwritten': ("raise Bad(f'{REVIEWS}/{src.name} already holds", "print(f'{REVIEWS}/{src.name} already holds", redesign_again_and_again),
    'any change\'s approval': ("(change_of(r) in names if change else approval(r)):", "approval(r):", redesign_thaws_what_it_names),
    'edited approval accepted': ("if f.is_file() and file_sha(f) == r['sha'] and approved", "if f.is_file() and approved", redesign_again_and_again),
    'thaw with nothing open': ("if not t or area not in t['open']: raise", "if not t: raise", redesign_thaws_what_it_names),
    'one spec thaws twice': ("raise Bad('this spec already thawed", "print('this spec already thawed", redesign_again_and_again),
    'history not compared': ("if any(tuple(r.values()) not in now for r in held_rows):", "if False:", hand_edits),
    'a damaged commit stops the branch': ("except (Bad, csv.Error): return []      # a log", "except ZeroDivisionError: return []      # a log", cannot_look_refuses),
    'change column not checked': ("elif not re.fullmatch(re.escape(c) + r'_review", "elif False and not re.fullmatch(re.escape(c) + r'_review", hand_edits),
    'no note for a gone commit': ("if gone: print(", "if False: print(", a_rewritten_history_is_a_note),
    'merged branches not carried': ("carried = {change_of(r) for r in new if", "carried = {change_of(r) for r in [] if", renamed_and_child_branches),
    'trailers of a frozen change ignored': ("if not why and ch in named:", "if False:", trailers_of_a_frozen_change),
    'only the areas are frozen': ("why = ', '.join([f for f in files if f and not f.startswith(RECORDS)][:3]) if ch in cold else ''",
                                  "why = ', '.join([f for f in files if f.startswith(('a/', 'c/'))][:3]) if ch in cold else ''", frozen_change_anywhere),
    'records count as patches': ("if f and not f.startswith(RECORDS)][:3]", "if f][:3]", frozen_change_anywhere),
    'area trailer ignored': ("if not why and set(said) & areas_:", "if False:", frozen_change_anywhere),
    'unknown area trailer': ("if a not in ar: bad.append", "if False: bad.append", frozen_change_anywhere),
    'gone area silent': ("for a in areas_ - set(ar): bad.append", "for a in []: bad.append", frozen_change_anywhere),
    'traceback instead of a refusal': ('except (Bad, OSError, UnicodeError, csv.Error) as e: print(', 'except Bad as e: print(', cannot_look_refuses),
}


def test_two_changes_one_area(): two_changes_one_area(SCRIPT)
def test_the_limit(): the_limit(SCRIPT)
def test_renamed_and_child_branches(): renamed_and_child_branches(SCRIPT)
def test_nothing_is_joined_by_content(): nothing_is_joined_by_content(SCRIPT)
def test_other_branches_are_not_read(): other_branches_are_not_read(SCRIPT)
def test_one_branch_one_change(): one_branch_one_change(SCRIPT)
def test_a_second_id_before_the_commit(): a_second_id_before_the_commit(SCRIPT)
def test_continues_is_not_a_way_out(): continues_is_not_a_way_out(SCRIPT)
def test_merged_and_reverted_branches(): merged_and_reverted_branches(SCRIPT)
def test_unrelated_work_is_never_joined(): unrelated_work_is_never_joined(SCRIPT)
def test_trailers_of_a_frozen_change(): trailers_of_a_frozen_change(SCRIPT)
def test_clean_reports(): clean_reports(SCRIPT)
def test_one_report_one_round(): one_report_one_round(SCRIPT)
def test_redesign_thaws_what_it_names(): redesign_thaws_what_it_names(SCRIPT)
def test_redesign_again_and_again(): redesign_again_and_again(SCRIPT)
def test_hand_edits(): hand_edits(SCRIPT)
def test_a_rewritten_history_is_a_note(): a_rewritten_history_is_a_note(SCRIPT)
def test_names_and_numbers(): names_and_numbers(SCRIPT)
def test_old_rows_and_append_only(): old_rows_and_append_only(SCRIPT)
def test_cannot_look_refuses(): cannot_look_refuses(SCRIPT)
def test_frozen_change_anywhere(): frozen_change_anywhere(SCRIPT)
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
    whole = fr.tally(fr.parse((ROOT / 'ops/fix_rounds.csv').read_text())[:45])      # main at bffcc7a7: the picture cache's redesign, logged by the old tool
    assert 'picture-cache' not in whole and not whole['pcache']['frozen'], sorted(whole)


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
