"""Failed fix rounds are counted per change, not per area (docs/QUALITY_SYSTEM.md Q4, note of 23 Dec 2026): runs the real scripts in a scratch repo.
Albert, 23 Dec 2026 22:09 ET: "failed review rounds should be per change instead, and take that up to 4 or 5 ... keep fixing them until they're done."
A change is one piece of work; the scenarios below are the ways one could try to shed its count: another branch name, a branch cut from it, a cherry-pick onto a fresh branch, another name on
the report, no name, the same finding ids, a hand edit of the change column. Mutation check: each link removed from a copy must make a scenario fail.
Run: python3 tests/test_fix_rounds_changes.py"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from test_fix_rounds import HEAD, ROOT, SCRIPT, Repo, report

CODE = 'def handle_the_thing(value):\n    return value + 1  # the patch under review\n'


def start(r, branch, at=None):
    r.g('switch', '-q', '-c', branch, at or r.base)


def patch(r, path='a/x.py', text=CODE, msg='patch'):
    p = r.d / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); r.g('add', '-A'); r.g('commit', '-qm', msg)


def reviews(r, change, n, first=1, real=True, area='alpha'):
    """n saved reviews of `change`, committed."""
    out = ''
    for k in range(first, first + n):
        text = report((f'{change[:3].upper()}{k}', 'REAL'), area=area) if real else report(area=area, extra=f'\nREAL findings: 0\n{change} {k}\n')
        rc, out = r.save(text, name=f'{change}_review{k}.md'); assert rc == 0, out
    r.g('add', '-A'); r.g('commit', '-qm', f'{change}: reviews')
    return out


def status(r):
    rc, out = r.fr('status'); assert rc == 0, out
    return out


def refused(r, why, base=None):
    rc, out = r.check(base); assert rc == 1 and 'FROZEN' in out, f'{why}: {out}'
    assert 'docs/redesign/alpha.md' in out and 'fix_rounds.py redesign alpha' in out and 'review.py save code docs/redesign/alpha.review.md' in out, 'the message says how to go on: ' + out


def passes(r, why, base=None):
    rc, out = r.check(base); assert rc == 0, f'{why}: {out}'


def two_changes_one_area(script):
    r = Repo(script)
    try:
        start(r, 'one'); patch(r); reviews(r, 'aaa', 4)
        start(r, 'two'); patch(r, 'a/y.py', 'def another_thing(value):\n    return value - 1  # unrelated work\n'); reviews(r, 'bbb', 4)
        out = status(r); assert 'bbb (alpha): 3 of 5' in out and 'FROZEN' not in out, out
        passes(r, 'six failed rounds in one area, three each: nothing is refused')
        start(r, 'train'); r.g('merge', '-q', '-m', 'm', '-X', 'theirs', 'two')
        r.g('merge', '-q', '--no-commit', '-s', 'ours', 'one'); r.g('checkout', 'one', '--', 'a/x.py', 'docs/reviews')
        rows = r.g('show', 'one:ops/fix_rounds.csv').splitlines()[1:]; log = r.d / 'ops/fix_rounds.csv'
        log.write_text(log.read_text() + '\n'.join(rows) + '\n'); r.g('add', '-A'); r.g('commit', '-qm', 'train')
        out = status(r); assert 'aaa (alpha): 3 of 5' in out and 'bbb (alpha): 3 of 5' in out and 'FROZEN' not in out, 'both changes on one branch keep their own counts: ' + out
        passes(r, 'a train of two changes in one area')
    finally: r.close()


def the_limit(script):
    r = Repo(script)
    try:
        patch(r); out = reviews(r, 'aaa', 5); assert '4 of 5' in out and 'FROZEN' not in out, out
        patch(r, text=CODE + 'x = 1  # fifth patch round\n'); passes(r, 'four failed rounds are not frozen')
        out = reviews(r, 'aaa', 1, first=6); assert '5 of 5' in out and 'FROZEN' in out and 'redesign' in out, out
        refused(r, 'five failed rounds freeze the change')
        patch(r, text=CODE + 'y = 2  # sixth patch round\n'); refused(r, 'a sixth patch round')
        start(r, 'else'); patch(r, 'a/y.py', 'def another_thing(value):\n    return value - 1  # unrelated work\n'); passes(r, 'another change may still patch the area')
    finally: r.close()


def frozen_on_work(r, n=6):
    patch(r); first = r.g('rev-parse', 'HEAD'); reviews(r, 'aaa', n)
    return first


def renamed_and_copied_branches(script):
    r = Repo(script)
    try:
        first = frozen_on_work(r)
        r.g('branch', '-m', 'work', 'innocent'); refused(r, 'a renamed branch')
        start(r, 'child', 'innocent'); patch(r, 'c/z.py', 'def more_of_the_same(value):\n    return value * 2  # next round\n'); refused(r, 'a branch cut from the frozen one')
        start(r, 'fresh'); r.g('cherry-pick', first); refused(r, 'the same patch cherry-picked onto a fresh branch')
        start(r, 'squash'); patch(r, msg='a new message, and no trailer'); refused(r, 'the same patch committed anew')
        start(r, 'moved'); patch(r, 'docs/other.md', 'something else entirely, in no area at all\n'); r.g('cherry-pick', first); refused(r, 'the patch behind another commit')
    finally: r.close()


def report_under_another_name(script):
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 5)
        rc, out = r.save(report(('Z1', 'REAL')), name='zzz_review1.md'); assert rc == 0 and 'change aaa: failed fix rounds 5 of 5' in out, 'the branch carries aaa: ' + out
        r.g('add', '-A'); r.g('commit', '-qm', 'r'); refused(r, 'a sixth review under another name')
        assert 'zzz' not in status(r)
    finally: r.close()


def partial_copy_then_new_name(script):
    """3 failed rounds on the old branch; a fresh branch takes the patch, brings no report, and saves its own reviews under a new name: they add to the same count."""
    r = Repo(script)
    try:
        first = frozen_on_work(r, 4)
        start(r, 'fresh'); r.g('cherry-pick', first)
        out = reviews(r, 'zzz', 2); assert 'change aaa: failed fix rounds 5 of 5' in out, out
        refused(r, 'three rounds there and two here are five')
    finally: r.close()


def same_report_saved_again(script):
    """The reports are copied to a fresh branch with a different patch and new file names: the report's own hash is the link."""
    r = Repo(script)
    try:
        frozen_on_work(r)
        text = r.g('show', 'work:docs/reviews/aaa_review1.md') + '\n'
        start(r, 'fresh'); patch(r, 'a/y.py', 'def rewritten_slightly(value):\n    return 1 + value  # same idea\n')
        rc, out = r.save(text, name='zzz_review1.md'); assert rc == 0 and 'change aaa' in out, out
        r.g('add', '-A'); r.g('commit', '-qm', 'r'); refused(r, 'a copied report under a new name')
    finally: r.close()


def the_names_join(script):
    """A review saved before the patch arrives is under its own name; once a review of that name has seen the same patch, the two are one change."""
    r = Repo(script)
    try:
        first = frozen_on_work(r, 3)
        start(r, 'fresh'); reviews(r, 'zzz', 2); r.g('cherry-pick', first); out = reviews(r, 'zzz', 1, first=3)
        assert 'failed fix rounds 5 of 5' in out, out
        refused(r, 'two names, one patch, one count')
    finally: r.close()


def trailers_tie_the_commit(script):
    """A "Fixes: <report>:<id>" trailer ties a commit to the change that report was saved for, whatever the branch or the next report is called."""
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 6)
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work')      # the records are on main (as after a ship of the reports)
        base = r.g('rev-parse', 'HEAD'); start(r, 'other', base)
        patch(r, 'c/z.py', 'def a_quite_different_patch(value):\n    return value ** 2\n', 'fix\n\nFixes: aaa_review6:AAA6'); refused(r, 'a commit naming the frozen change\'s finding', base)
        r.g('reset', '-q', '--hard', base)
        patch(r, 'docs/note.md', 'a commit outside every area, naming the finding\n', 'fix\n\nFixes: aaa_review6:AAA6'); refused(r, 'a trailer counts even outside the areas', base)
    finally: r.close()


def two_changes_same_ids(script):
    r = Repo(script)
    try:
        for change in ('aaa', 'bbb'):
            start(r, change); patch(r, f'a/{change}.py', f'def the_{change}_thing(value):\n    return "{change}" + value\n')
            for k in (1, 2):
                rc, out = r.save(report(('N1', 'REAL'), extra=f'\n{change} {k}\n'), name=f'{change}_review{k}.md'); assert rc == 0, out
            assert f'change {change}: failed fix rounds 1 of 5' in out, 'the same ids in two changes count apart: ' + out
            patch(r, f'a/{change}.py', f'def the_{change}_thing(value):\n    return value + "{change}"\n', f'fix\n\nFixes: {change}_review2:N1'); passes(r, change)
    finally: r.close()


def no_change_named(script):
    r = Repo(script)
    try:
        patch(r); log = (r.d / 'ops/fix_rounds.csv').read_text()
        for name in ('r.md', 'notes.md', 'review.md', '_review1.md'):
            rc, out = r.save(report((1, 'REAL')), name=name); assert rc != 0 and 'names no change' in out, f'{name}: {out}'
        assert (r.d / 'ops/fix_rounds.csv').read_text() == log
    finally: r.close()


def change_column_edited(script):
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 2); log = r.d / 'ops/fix_rounds.csv'; good = log.read_text()
        head, one, two = good.splitlines()
        v = two.split(','); v[7] = 'zzz'; log.write_text('\n'.join([head, one, ','.join(v)]) + '\n'); rc, out = r.check(); assert rc == 1 and 'names the change "zzz"' in out, out
        log.write_text('\n'.join([head, one, ','.join(v[:8])]) + '\n'); rc, out = r.check(); assert rc == 1 and 'cannot be read' in out, 'a row is 7 or 9 wide: ' + out
    finally: r.close()


def old_rows_and_append_only(script):
    """Rows of 7 fields (before 23 Dec 2026) are read by their report's name; the file only ever grows at its end."""
    r = Repo(script)
    try:
        patch(r); log = r.d / 'ops/fix_rounds.csv'
        reviews(r, 'aaa', 2)
        log.write_text(HEAD + ''.join(','.join(l.split(',')[:7]) + '\n' for l in log.read_text().splitlines()[1:])); r.g('commit', '-qam', 'as the old tool wrote them')
        base = r.g('rev-parse', 'HEAD'); old = log.read_bytes()
        assert 'aaa (alpha): 1 of 5' in status(r), status(r)
        start(r, 'next', base); patch(r, 'a/y.py', 'def the_follow_up(value):\n    return value or 1\n'); out = reviews(r, 'aaa', 1, first=3)
        assert 'change aaa: failed fix rounds 2 of 5' in out, out
        assert log.read_bytes().startswith(old) and len(log.read_bytes()) > len(old), 'only the end grows'
        assert len(log.read_text().splitlines()[-1].split(',')) == 9
        passes(r, 'both widths in one log', base)
    finally: r.close()


def redesign_keeps_it_going(script):
    """At the limit the change goes the redesign way and then carries on: nobody has to wait for Albert."""
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 6); red = r.d / 'docs/redesign'; red.mkdir(parents=True)
        (red / 'alpha.md').write_text('new design'); sha = r.fr('spec-sha', 'alpha')[1].strip()
        (red / 'alpha.review.md').write_text(f'REAL findings: 0\nReviewer: fresh\nSpec sha256: {sha}\nRedesign verdict: APPROVE\n')
        rc, out = r.run('review.py', 'save', 'code', str(red / 'alpha.review.md'), '--area', 'alpha'); assert rc == 0, out
        rc, out = r.fr('redesign', 'alpha'); assert rc == 0, out
        r.g('add', '-A'); r.g('commit', '-qm', 'redesign'); patch(r, text=CODE + 'z = 3  # built to the new design\n'); passes(r, 'thawed')
        out = reviews(r, 'aaa', 1, first=7); assert 'change aaa: failed fix rounds 0 of 5' in out, 'the count starts again, under the same change: ' + out
    finally: r.close()


def cannot_look_refuses(script):
    """Killed half-way, a damaged log, a damaged log elsewhere: the tool refuses or carries on correctly, never reads "no rounds"."""
    r = Repo(script)
    try:
        frozen_on_work(r)
        log = r.d / 'ops/fix_rounds.csv'; good = log.read_text()
        start(r, 'broken'); log.write_text(good + 'half a row'); r.g('commit', '-qam', 'damaged log that holds the frozen reviews')
        start(r, 'fresh'); r.g('cherry-pick', 'work~1'); r.g('branch', '-D', 'work')
        rc, out = r.check(); assert rc == 1 and 'cannot be read' in out, 'the only record of this work is damaged: refuse: ' + out
        rc, out = r.fr('check', '--base', 'no-such-ref'); assert rc == 1 and 'fix rounds: ok' not in out, out
        r.g('branch', '-D', 'broken'); start(r, 'again')
        text = report((1, 'REAL'))
        (r.d / 'docs/reviews').mkdir(parents=True, exist_ok=True); (r.d / 'docs/reviews/bbb_review1.md').write_text(text)      # killed after the copy, before the row
        rc, out = r.save(text, name='bbb_review1.md'); assert rc == 0 and 'logged' in out, 'run again after a kill: ' + out
    finally: r.close()


def frozen_change_anywhere(script):
    r = Repo(script)
    try:
        patch(r); reviews(r, 'aaa', 6)
        start(r, 'side', 'work'); patch(r, 'pipeline/elsewhere.py', 'def outside_every_area(value):\n    return value\n'); refused(r, 'a file outside every area'); assert 'pipeline/elsewhere.py' in r.check()[1], 'the outside file itself is named: ' + r.check()[1]
        start(r, 'notes', 'work'); patch(r, 'memory/MEMORY.md', 'a lesson written down while the change is frozen\n')
        rc, out = r.check(); assert 'memory/MEMORY.md' not in out, 'record keeping is not a patch: ' + out
    finally: r.close()


def union_merge_order(script):
    """The fast-merge branch makes the log merge=union: merging main into a branch then puts the branch's rows BEFORE main's. Another change's redesign must not reset ours."""
    r = Repo(script)
    try:
        (r.d / '.gitattributes').write_text('ops/fix_rounds.csv merge=union\n'); r.g('add', '-A'); r.g('commit', '-qm', 'attrs'); base = r.g('rev-parse', 'HEAD')
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'work')
        start(r, 'mine', base); patch(r); reviews(r, 'aaa', 6)
        start(r, 'theirs', base); patch(r, 'a/y.py', 'def another_thing(value):\n    return value - 1  # unrelated work\n'); reviews(r, 'bbb', 6)
        red = r.d / 'docs/redesign'; red.mkdir(parents=True); (red / 'alpha.md').write_text('new design'); sha = r.fr('spec-sha', 'alpha')[1].strip()
        (red / 'alpha.review.md').write_text(f'REAL findings: 0\nReviewer: fresh\nSpec sha256: {sha}\nRedesign verdict: APPROVE\n')
        rc, out = r.run('review.py', 'save', 'code', str(red / 'alpha.review.md'), '--area', 'alpha'); assert rc == 0, out
        rc, out = r.fr('redesign', 'alpha'); assert rc == 0 and 'thawed for bbb' in out, out
        r.g('add', '-A'); r.g('commit', '-qm', 'redesign of bbb')
        r.g('switch', '-q', 'main'); r.g('merge', '-q', '--ff-only', 'theirs'); r.g('switch', '-q', 'mine'); r.g('merge', '-q', '-m', 'merge main', 'main')
        rows = (r.d / 'ops/fix_rounds.csv').read_text().splitlines()
        assert ',aaa,' in rows[1] and ',redesign,' in rows[-1], 'union order: ours first, main\'s redesign last: ' + str(rows)
        out = status(r); assert 'aaa (alpha): 5 of 5 failed fix rounds  FROZEN' in out and 'bbb (alpha): 0 of 5' in out, out
        rc, out = r.check('main'); assert rc == 1 and 'change aaa is FROZEN' in out and 'append-only' in out, 'and the reordered log itself is refused: ' + out
    finally: r.close()


SCENARIOS = [two_changes_one_area, the_limit, renamed_and_copied_branches, report_under_another_name, partial_copy_then_new_name, same_report_saved_again, the_names_join,
             trailers_tie_the_commit, two_changes_same_ids, no_change_named, change_column_edited, old_rows_and_append_only, redesign_keeps_it_going, cannot_look_refuses, frozen_change_anywhere, union_merge_order]
# name -> (the line in the script, what breaks it, the scenario that must then fail)
MUTATIONS = {
    'counted per area': ("return r.get('change') or key_of(r['source'])", "return r['area']", two_changes_one_area),
    'limit one higher': ('LIMIT = 5 ', 'LIMIT = 6 ', the_limit),
    'limit one lower': ('LIMIT = 5 ', 'LIMIT = 4 ', the_limit),
    'other refs not read': ('other = elsewhere([ident(r) for r in rs], mine, shas)', 'other = []', renamed_and_copied_branches),
    'patches not matched': ("or patches_of(r) & mine or", "or", renamed_and_copied_branches),
    'report name trusted': ("change = key if key in carried or not carried else next(iter(carried))", "change = key", report_under_another_name),
    'report hash not matched': ("if patches_of(x) & mine or x['sha'] in shas}", "if patches_of(x) & mine}", same_report_saved_again),
    'names not joined by patch': ('if p in seen: up[top(n)] = top(seen[p])', 'if False: pass', the_names_join),
    'trailers not read': ("or pathlib.PurePosixPath(r['source']).stem in stems)}", ")}", trailers_tie_the_commit),
    'change column not checked': ("if r['change'] not in {change_of(x) for x in counted[:k]", "if False and r['change'] not in {change_of(x) for x in counted[:k]", change_column_edited),
    'damaged record elsewhere skipped': ('if any(k in text for k in mine | shas): raise', 'if False: raise', cannot_look_refuses),
    'only the areas are frozen': ("why = ', '.join([f for f in files if f and not f.startswith(RECORDS)][:3])", "why = ', '.join([f for f in files if f.startswith(('a/', 'c/'))][:3])", frozen_change_anywhere),
    'a redesign resets the whole area': ("if g in named if named else r['area'] in t['areas']:", "if r['area'] in t['areas']:", union_merge_order),
    'any file name accepted': ("if not m: raise Bad(", "if not m: m = re.match('(.*)', src.stem)\n        if False: raise Bad(", no_change_named),
}


def test_two_unrelated_changes_in_one_area(): two_changes_one_area(SCRIPT)
def test_five_failed_rounds_freeze_the_change(): the_limit(SCRIPT)
def test_renaming_or_copying_the_branch_keeps_the_count(): renamed_and_copied_branches(SCRIPT)
def test_a_report_under_another_name(): report_under_another_name(SCRIPT)
def test_partial_copy_then_a_new_name(): partial_copy_then_new_name(SCRIPT)
def test_the_same_report_saved_again(): same_report_saved_again(SCRIPT)
def test_two_names_one_patch(): the_names_join(SCRIPT)
def test_fixes_trailers_tie_the_commit(): trailers_tie_the_commit(SCRIPT)
def test_two_changes_with_the_same_ids(): two_changes_same_ids(SCRIPT)
def test_a_report_that_names_no_change(): no_change_named(SCRIPT)
def test_the_change_column_is_checked(): change_column_edited(SCRIPT)
def test_old_rows_and_append_only(): old_rows_and_append_only(SCRIPT)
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
    assert t['aptcache'] == {'rounds': 0, 'areas': {'ship-checks'}, 'frozen': False}, 'three reviews of the apt cache are one change: ' + str(t['aptcache'])


def test_the_picture_cache_reads_as_three_of_five():
    """The real case of 23 Dec: four reviews of one change, each with a REAL finding, frozen under the old rule."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    import fix_rounds as fr
    shas = ('876eae021173be80abec6ecbaeca10caf407846d3368dee57ba93a4c88857666', '2e7d691e4a19dfe63c76e191dce0871dde4012757d8cfdb343e28837c26ca042',
            'e4882b883be2d9f839c13e3053c42071b20e99eb4560ab75522a5a8821c10d72', '18790a5ccf886ccea7632f577f6be486878624ae2905abeef8ef2673606a2726')
    text = HEAD + ''.join(f'2026-12-23,picture-cache,review,1,{i},docs/reviews/pcache_review{n}.md,{h}\n' for n, (i, h) in enumerate(zip(('P1', 'Q1', 'S1', 'V1'), shas), 1))
    assert fr.tally(fr.parse(text)) == {'pcache': {'rounds': 3, 'areas': {'picture-cache'}, 'frozen': False}}



def test_mutations_are_caught():
    for name, (old, new, scenario) in MUTATIONS.items():
        assert SCRIPT.count(old) == 1, f'mutation "{name}" no longer matches the script'
        try: scenario(SCRIPT.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'mutation survived: {name}')


if __name__ == '__main__':
    fails = []
    for n, f in list(sorted(globals().items())):
        if n.startswith('test_') and callable(f) and f.__module__ == __name__:
            try: f()
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}'[:700])
    print('\n'.join(fails) if fails else 'fix rounds per change test: all good'); sys.exit(1 if fails else 0)
