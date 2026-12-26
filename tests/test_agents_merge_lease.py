"""A merge of main needs leases only on the files whose merged version is not main's own (scripts/agents.py hook-commit; docs/AGENTS_PARALLEL.md, "Merging main").
Run: python3 tests/test_agents_merge_lease.py

Before 25 Dec 2026 the commit of such a merge needed a lease on EVERY file main had changed, so one builder holding one of them blocked every other
builder's merge for hours. The table below is the whole rule: each row builds real history in a scratch repo with linked worktrees, asks the hook
(`agents.py hook-commit`) and then runs the real `git commit`, and holds the two to the same answer.

History of every row: base2 has a, b, conf, both, gone. Builder b1 (worktree wa) has its own commit (own.txt, and conf / both when the row says so).
Main then takes in the branch `shipped` (a merge commit, as ship.sh makes them), makes a first commit (edits b, adds new) and a second (edits conf
and the far end of both, deletes gone, adds a record page). `side` is a branch that is NOT on main and edits b. origin/main is main's second commit.
b1 holds only code/own.txt; b2 (worktree wb) holds b, new and gone: files main changed, the case that used to block."""
import os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from test_agents_leases import Box, sh, clean_env, ok_, no_

BOTH = [f'line {i}\n' for i in range(1, 10)]


def g(wt, *cmd, agent=None):
    return sh(wt, 'git', *cmd, env=clean_env(**({'AGENT_ID': agent} if agent else {})))


def put(wt, path, text):
    p = wt / path
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)


def save(wt, msg):
    ok_(g(wt, 'add', '-A')); ok_(g(wt, 'commit', '-qm', msg, '--no-verify'), msg)


def scene(b, clash=False, both=False, ahead=False, spaces=False, odd=False, moved=False):
    put(b.main, 'code/conf.txt', 'base\n'); put(b.main, 'code/both.txt', ''.join(BOTH)); put(b.main, 'code/gone.txt', '1\n'); save(b.main, 'base2'); ok_(g(b.main, 'tag', 'base2'))
    b.side, b.wc = b.wt('side'), b.wt('wc')
    for w in (b.wa, b.wb): ok_(g(w, 'merge', '-q', '--ff-only', 'main'))
    put(b.side, 'code/b.txt', 'side\n'); save(b.side, 'side edits b')
    put(b.wc, 'code/own2.txt', 'own\n'); save(b.wc, 'the chat folder own work')
    b.shipped = b.wt('shipped'); put(b.shipped, 'code/ship.txt', 'shipped\n'); save(b.shipped, 'a branch that main then takes in')
    put(b.wa, 'code/own.txt', 'own\n')
    if odd: (b.wa / 'code').joinpath(os.fsdecode(b'\xff own.txt')).write_text('own\n')
    if clash: put(b.wa, 'code/conf.txt', 'branch\n')
    if both: put(b.wa, 'code/both.txt', ''.join(['line 1 branch\n'] + BOTH[1:]))
    save(b.wa, 'the branch own work')
    ok_(g(b.main, 'merge', '-q', '--no-ff', '--no-verify', '-m', 'the shipped branch, merged as ship.sh does', 'shipped'))
    put(b.main, 'code/b.txt', '1\nmain\n'); put(b.main, 'code/new.txt', 'new\n')
    if spaces: put(b.main, ' a.txt', 'main\n')      # at the top of the repo: the first name git lists
    save(b.main, 'main, first')
    put(b.main, 'code/conf.txt', 'main\n'); put(b.main, 'code/both.txt', ''.join(BOTH[:-1] + ['line 9 main\n']))
    put(b.main, 'code/new.txt', 'new\nsecond\n')      # the same file in both commits of main: an older main is not the newest main
    if moved: ok_(g(b.main, 'mv', 'code/a.txt', 'code/a2.txt'))
    (b.main / 'code/gone.txt').unlink(); put(b.main, 'sessions/s.md', 's\n'); save(b.main, 'main, second')
    ok_(g(b.main, 'update-ref', 'refs/remotes/origin/main', 'main'))
    if ahead: put(b.main, 'code/b.txt', '1\nmain\nnot pushed\n'); save(b.main, 'main, third, only on the local main')
    ok_(b.agents('register', 'b1', '--role', 'builder', '--worktree', str(b.wa), '--area', 'code/own.txt'))
    ok_(b.agents('register', 'b2', '--role', 'builder', '--worktree', str(b.wb), '--area', 'code/b.txt', 'code/new.txt', 'code/gone.txt'))


def merge(wt, *refs, conflict=False):
    r = g(wt, 'merge', '--no-ff', '--no-commit', *refs)
    assert (r.returncode != 0) == conflict, f'merge of {refs}: exit {r.returncode}, conflict expected: {conflict}: {r.stdout}{r.stderr}'


def head(wt):
    return ok_(g(wt, 'rev-parse', 'HEAD')).stdout.strip()


def merge_head(wt):
    return wt / ok_(g(wt, 'rev-parse', '--git-path', 'MERGE_HEAD')).stdout.strip()


def resolve(b, text):
    put(b.wa, 'code/conf.txt', text); ok_(g(b.wa, 'add', 'code/conf.txt'))


# ---- the rows: each returns (worktree, agent) with the commit staged and not yet made ----
def plain_own(b):
    scene(b); put(b.wa, 'code/own.txt', 'own\nmore\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def plain_others(b):
    scene(b); put(b.wa, 'code/b.txt', 'mine\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def plain_unheld(b):
    scene(b); put(b.wa, 'code/a.txt', 'mine\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def clean_merge(b):
    scene(b); merge(b.wa, 'main'); return b.wa, 'b1'

def clean_merge_of_older_main(b):
    scene(b); merge(b.wa, 'main~1'); return b.wa, 'b1'

def clean_merge_by_the_chat(b):
    scene(b); merge(b.wc, 'main'); return b.wc, b.chat(b.wc)

def clean_merge_nameless(b):
    scene(b); merge(b.wc, 'main'); return b.wc, None

def conflict_unheld(b):
    scene(b, clash=True); merge(b.wa, 'main', conflict=True); resolve(b, 'both\n'); return b.wa, 'b1'

def conflict_held(b):
    scene(b, clash=True); merge(b.wa, 'main', conflict=True); resolve(b, 'both\n'); ok_(b.agents('lease', 'b1', 'code/conf.txt')); return b.wa, 'b1'

def conflict_lease_refused(b):
    scene(b, clash=True); ok_(b.agents('lease', 'b2', 'code/conf.txt')); merge(b.wa, 'main', conflict=True); resolve(b, 'both\n')
    no_(b.agents('lease', 'b1', 'code/conf.txt'), 'b2', msg='the lease itself'); return b.wa, 'b1'

def conflict_unresolved(b):
    scene(b, clash=True); merge(b.wa, 'main', conflict=True); return b.wa, 'b1'

def conflict_taken_from_main(b):
    scene(b, clash=True); ok_(b.agents('lease', 'b2', 'code/conf.txt')); merge(b.wa, 'main', conflict=True); resolve(b, 'main\n'); return b.wa, 'b1'

def conflict_kept_as_the_branch_had_it(b):
    scene(b, clash=True); merge(b.wa, 'main', conflict=True); resolve(b, 'branch\n'); return b.wa, 'b1'

def conflict_kept_as_the_branch_had_it_held(b):
    scene(b, clash=True); merge(b.wa, 'main', conflict=True); resolve(b, 'branch\n'); ok_(b.agents('lease', 'b1', 'code/conf.txt')); return b.wa, 'b1'

def mains_new_file_dropped(b):
    scene(b); merge(b.wa, 'main'); ok_(g(b.wa, 'rm', '-qf', 'code/new.txt')); return b.wa, 'b1'

def mains_edit_put_back(b):
    scene(b); merge(b.wa, 'main'); ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/b.txt')); return b.wa, 'b1'

def mains_delete_undone(b):
    scene(b); merge(b.wa, 'main'); ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/gone.txt')); return b.wa, 'b1'

def only_mains_change_dropped(b):      # nothing else staged: the commit differs from HEAD in no file that the old rule looked at
    scene(b); ok_(g(b.wa, 'merge', '-q', '--no-verify', 'main~1')); ok_(b.agents('lease', 'b2', 'code/conf.txt', 'code/both.txt', 'sessions/s.md'))
    merge(b.wa, 'main'); ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/gone.txt', 'code/conf.txt', 'code/both.txt')); ok_(g(b.wa, 'rm', '-qf', 'sessions/s.md'))
    return b.wa, 'b1'

def shipped_branch_inside_main(b):
    scene(b); ok_(b.agents('lease', 'b2', 'code/ship.txt')); ok_(g(b.wa, 'reset', '-q', '--hard', 'base2')); put(b.wa, 'code/own.txt', 'own\n'); save(b.wa, 'own work again')
    merge(b.wa, 'shipped'); return b.wa, 'b1'

def forged_at_a_main_commit_already_merged(b):
    scene(b); ok_(g(b.wa, 'merge', '-q', '--no-verify', 'main'))
    ok_(g(b.wa, 'checkout', 'base2', '--', 'code/b.txt')); merge_head(b.wa).write_text(ok_(g(b.main, 'rev-parse', 'base2')).stdout); return b.wa, 'b1'

def forged_bytes(b):
    scene(b); put(b.wa, 'code/b.txt', 'mine\n'); ok_(g(b.wa, 'add', '-A')); merge_head(b.wa).write_bytes(b'\xff\xfe\x00\n'); return b.wa, 'b1'

def name_with_a_leading_space_in_the_merge(b):
    scene(b, spaces=True); merge(b.wa, 'main'); put(b.wa, ' b.txt', 'mine\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def name_with_a_trailing_space_in_the_merge(b):
    scene(b, spaces=True); merge(b.wa, 'main'); put(b.wa, 'zz.txt ', 'mine\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def name_with_a_leading_space_plain(b):
    scene(b); put(b.wa, ' first.txt', 'mine\n'); put(b.wa, 'code/own.txt', 'own\nmore\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def clean_merge_with_spaced_names_on_main(b):
    scene(b, spaces=True); merge(b.wa, 'main'); return b.wa, 'b1'

def clean_merge_branch_has_a_name_that_is_not_utf8(b):
    scene(b, odd=True); merge(b.wa, 'main'); return b.wa, 'b1'

def name_that_is_not_utf8_added_in_the_merge(b):
    scene(b); merge(b.wa, 'main'); (b.wa / 'code').joinpath(os.fsdecode(b'\xff new.txt')).write_text('x\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def older_main_with_the_newest_version_of_a_file(b):
    scene(b); merge(b.wa, 'main~1'); ok_(g(b.wa, 'checkout', 'main', '--', 'code/new.txt')); return b.wa, 'b1'

def mains_file_renamed_in_the_merge(b):
    scene(b); merge(b.wa, 'main'); ok_(b.agents('lease', 'b1', 'code/renamed.txt')); ok_(g(b.wa, 'mv', 'code/new.txt', 'code/renamed.txt')); return b.wa, 'b1'

def file_main_renamed_is_kept_under_its_old_name(b):
    scene(b, moved=True); merge(b.wa, 'main'); ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/a.txt')); return b.wa, 'b1'

def plain_rename_of_a_held_file(b):
    scene(b); ok_(b.agents('lease', 'b1', 'code/moved.txt')); ok_(g(b.wa, 'mv', 'code/b.txt', 'code/moved.txt')); return b.wa, 'b1'

def tag_named_like_the_remote_main(b):
    scene(b); ok_(g(b.main, 'tag', 'origin/main', 'side')); merge(b.wa, 'side'); return b.wa, 'b1'

def accented_name_held(b):
    scene(b); merge(b.wa, 'main'); ok_(b.agents('lease', 'b1', 'code/caf\u00e9.txt')); put(b.wa, 'code/caf\u00e9.txt', 'x\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def accented_name_unheld(b):
    scene(b); merge(b.wa, 'main'); put(b.wa, 'code/caf\u00e9.txt', 'x\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def criss_cross(b):      # two merge bases: main took in the branch's older commit, the branch took in main's older commit
    scene(b); ok_(g(b.wa, 'tag', 'q')); ok_(g(b.wa, 'merge', '-q', '--no-verify', 'main'))
    ok_(g(b.main, 'merge', '-q', '--no-ff', '--no-verify', '-m', 'main takes in q', 'q')); put(b.main, 'code/b.txt', '1\nmain\nagain\n'); save(b.main, 'main, third')
    ok_(g(b.main, 'update-ref', 'refs/remotes/origin/main', 'main'))
    assert len(ok_(g(b.wa, 'merge-base', '--all', 'HEAD', 'main')).stdout.split()) == 2
    merge(b.wa, 'main'); return b.wa, 'b1'

def criss_cross_undoing_main(b):
    criss_cross(b); ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/b.txt')); return b.wa, 'b1'

def both_sides_unheld(b):
    scene(b, both=True); merge(b.wa, 'main'); return b.wa, 'b1'

def both_sides_held(b):
    scene(b, both=True); merge(b.wa, 'main'); ok_(b.agents('lease', 'b1', 'code/both.txt')); return b.wa, 'b1'

def edit_of_mains_file_in_the_merge(b):
    scene(b); merge(b.wa, 'main'); put(b.wa, 'code/new.txt', 'new\nsecond\nmine\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def edit_of_an_untouched_file_in_the_merge(b):
    scene(b); merge(b.wa, 'main'); put(b.wa, 'code/a.txt', 'mine\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def mode_change_in_the_merge(b):
    scene(b); merge(b.wa, 'main'); ok_(g(b.wa, 'update-index', '--chmod=+x', 'code/new.txt')); return b.wa, 'b1'

def delete_in_the_merge(b):
    scene(b); merge(b.wa, 'main'); ok_(g(b.wa, 'rm', '-qf', 'code/b.txt')); return b.wa, 'b1'

def new_file_in_the_merge(b):
    scene(b); merge(b.wa, 'main'); put(b.wa, 'code/extra.txt', 'x\n'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

CSV = 'ops/fix_rounds.csv'      # the append-only record: in a merge of main it is held to main's rows AND to the branch's own


def line(area, real, findings, sha):      # a whole row, shaped as ops/fix_rounds.csv has them: two rows share dates, words and fields
    return f'2026-12-25,{area},review,{real},{findings},docs/reviews/{area}.md,{sha}\n'


HEADER = 'date,area,event,real,findings,source,sha\n'
R1 = line('ship', 1, 'F1 old finding', 'e7ecefec')
M = line('main', 1, 'N1 main finding', 'e6625368')
M2 = line('later', 1, 'L1 later finding', '0a1b2c3d')
O = line('lease', 1, 'F1 alpha beta F2', '8fdc60fb')
P = line('lease', 0, '', '9df7386d')
X = line('next', 0, '', 'a6e8c814')
ROWS = HEADER + R1


def rows_scene(b, ours, main=ROWS + M):
    """both sides had ROWS; the branch then had `ours` and main has `main` ('' = main deleted the file); a merge of main is started"""
    def om(): ok_(g(b.main, 'update-ref', 'refs/remotes/origin/main', 'main'))
    scene(b); put(b.main, CSV, ROWS); save(b.main, 'the rows'); om(); ok_(g(b.wa, 'merge', '-q', '--no-verify', '--no-edit', 'main'))
    if ours != ROWS: put(b.wa, CSV, ours); save(b.wa, 'own rows')
    if main: put(b.main, CSV, main)
    else: ok_(g(b.main, 'rm', '-q', CSV))
    put(b.main, 'code/b.txt', 'third\n'); save(b.main, 'main, third'); om()


def rows(ours, result, conflict=True, held_by=None, **kw):
    def row(b):
        rows_scene(b, ours, **kw); merge(b.wa, 'main', conflict=conflict); put(b.wa, CSV, result); ok_(g(b.wa, 'add', CSV))
        if held_by: ok_(b.agents('lease', held_by, CSV))
        return b.wa, 'b1'
    return row


def plain_rows(result):
    def row(b):
        scene(b); put(b.wa, CSV, ROWS); save(b.wa, 'the rows'); put(b.wa, CSV, result); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'
    return row


def two_bases(b, main_then):      # main took in the branch's older commit, the branch took in main's older commit, main then went on
    scene(b); ok_(g(b.wa, 'tag', 'q')); ok_(g(b.wa, 'merge', '-q', '--no-verify', 'main'))
    ok_(g(b.main, 'merge', '-q', '--no-ff', '--no-verify', '-m', 'main takes in q', 'q')); main_then(); save(b.main, 'main, after')
    ok_(g(b.main, 'update-ref', 'refs/remotes/origin/main', 'main'))
    assert len(ok_(g(b.wa, 'merge-base', '--all', 'HEAD', 'main')).stdout.split()) == 2
    merge(b.wa, 'main')

def two_bases_main_back_to_one_base(b):
    two_bases(b, lambda: put(b.main, 'code/b.txt', '1\n')); ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/b.txt')); return b.wa, 'b1'

def two_bases_main_back_to_the_other_base(b):
    two_bases(b, lambda: (b.main / 'code/own.txt').unlink()); ok_(b.agents('release', 'b1', 'code/own.txt')); ok_(b.agents('lease', 'b2', 'code/own.txt'))
    ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/own.txt')); return b.wa, 'b1'

def older_main_clean_over_a_file_main_changes_later(b):
    scene(b, clash=True); merge(b.wa, 'main~1'); return b.wa, 'b1'

def older_main_change_dropped_that_the_newest_main_has_put_back(b):
    scene(b); put(b.main, 'code/b.txt', '1\n'); save(b.main, 'newest main: b back'); ok_(g(b.main, 'update-ref', 'refs/remotes/origin/main', 'main'))
    merge(b.wa, 'main~1'); ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/b.txt')); return b.wa, 'b1'

def older_main_after_a_branch_taken_in_here_was_shipped(b):      # the base is that of the main being MERGED, not of the newest main
    scene(b); q = b.wt('q'); ok_(g(q, 'reset', '-q', '--hard', 'base2')); put(q, 'code/q.txt', 'q\n'); save(q, 'a branch the builder takes in')
    ok_(g(b.wa, 'merge', '-q', '--no-verify', '--no-edit', 'q')); ok_(g(b.main, 'merge', '-q', '--no-ff', '--no-verify', '-m', 'q is shipped', 'q'))
    ok_(g(b.main, 'update-ref', 'refs/remotes/origin/main', 'main')); merge(b.wa, 'main~1'); return b.wa, 'b1'

def name_not_utf8_that_reads_as_a_held_name(b):
    scene(b); (b.wa / 'code').joinpath(os.fsdecode(b'\xffown.txt')).write_text('x'); ok_(g(b.wa, 'add', '-A')); return b.wa, 'b1'

def unrelated_history(b):
    scene(b); ok_(g(b.wa, 'checkout', '-q', '--orphan', 'orph')); ok_(g(b.wa, 'rm', '-rqf', '.'))
    put(b.wa, 'code/own.txt', 'own\n'); save(b.wa, 'no shared history')
    ok_(g(b.wa, 'merge', '-q', '--no-commit', '--allow-unrelated-histories', 'main')); return b.wa, 'b1'

def octopus(b):
    scene(b); other = b.wt('other'); ok_(g(other, 'reset', '-q', '--hard', 'base2')); put(other, 'code/z.txt', 'z\n'); save(other, 'another branch')
    merge(b.wa, 'main', 'other'); assert len(merge_head(b.wa).read_text().split()) == 2; return b.wa, 'b1'

def other_branch(b):
    scene(b); merge(b.wa, 'side'); return b.wa, 'b1'

def local_main_ahead_of_origin(b):
    scene(b, ahead=True); merge(b.wa, 'main'); return b.wa, 'b1'

def no_origin_main(b):
    scene(b); ok_(g(b.main, 'update-ref', '-d', 'refs/remotes/origin/main')); merge(b.wa, 'main'); return b.wa, 'b1'

def merge_head_removed(b):
    scene(b); merge(b.wa, 'main'); merge_head(b.wa).unlink(); return b.wa, 'b1'

def forged(text):
    def row(b):
        scene(b); put(b.wa, 'code/b.txt', 'mine\n'); ok_(g(b.wa, 'add', '-A'))
        merge_head(b.wa).write_text(text(b)); return b.wa, 'b1'
    return row

def forged_at_side_with_its_file(b):
    scene(b); put(b.wa, 'code/b.txt', 'side\n'); ok_(g(b.wa, 'add', '-A')); merge_head(b.wa).write_text(head(b.side) + '\n'); return b.wa, 'b1'

def forged_as_a_name_over_mains_own_file(b):
    scene(b); put(b.wa, 'code/b.txt', '1\nmain\n'); ok_(g(b.wa, 'add', '-A')); merge_head(b.wa).write_text('refs/heads/main\n'); return b.wa, 'b1'

def merge_head_gains_a_second_line(b):
    scene(b); merge(b.wa, 'main'); p = merge_head(b.wa); p.write_text(p.read_text() + head(b.side) + '\n'); return b.wa, 'b1'


OK = None
tree = lambda b: ok_(g(b.main, 'rev-parse', 'main^{tree}')).stdout
CASES = [   # (what is committed, the row, OK or the words of the refusal; a word after "!" must NOT be there)
    ('plain commit of a held file', plain_own, OK),
    ('plain commit of a file another builder holds', plain_others, ('code/b.txt', 'leased by b2')),
    ('plain commit of a file nobody holds', plain_unheld, ('code/a.txt', 'outside')),
    ('clean merge of main, another builder holds files main changed', clean_merge, OK),
    ('clean merge of an older commit of main', clean_merge_of_older_main, OK),
    ('clean merge of main by the chat of the folder', clean_merge_by_the_chat, OK),
    ('clean merge of main with no name given', clean_merge_nameless, ('say who is committing',)),
    ('conflict, resolved by hand, file not held', conflict_unheld, ('code/conf.txt', 'outside', '!code/b.txt', '!code/new.txt', '!code/gone.txt')),
    ('conflict, resolved by hand, file held', conflict_held, OK),
    ('conflict, resolved by hand, lease on it was REFUSED', conflict_lease_refused, ('code/conf.txt', 'leased by b2')),
    ('conflict left unresolved', conflict_unresolved, ('code/conf.txt',)),
    ('conflict, main\'s version taken as it is (another builder holds the file)', conflict_taken_from_main, OK),
    ('merge of an older main, a file set to main\'s NEWEST version in the merge', older_main_with_the_newest_version_of_a_file, ('code/new.txt', 'leased by b2')),
    ('a file of main renamed in the merge to a name the builder holds', mains_file_renamed_in_the_merge, ('code/new.txt', 'leased by b2')),
    ('a file main renamed is kept under its old name', file_main_renamed_is_kept_under_its_old_name, ('code/a.txt', 'outside')),
    ('plain commit: a file another builder holds renamed to a name the builder holds', plain_rename_of_a_held_file, ('code/b.txt', 'leased by b2')),
    ('merge of another branch while a local tag is called origin/main: the full rule', tag_named_like_the_remote_main, ('code/b.txt', 'leased by b2')),
    ('own new file with an accent in its name, added in the merge, held', accented_name_held, OK),
    ('own new file with an accent in its name, added in the merge, not held', accented_name_unheld, ('code/caf\u00e9.txt', 'outside')),
    ('clean merge of main with two merge bases (criss-cross)', criss_cross, OK),
    ('criss-cross merge that puts a file of main back', criss_cross_undoing_main, ('code/b.txt', 'leased by b2')),
    ('conflict, the branch\'s version kept (main\'s change is undone), file not held', conflict_kept_as_the_branch_had_it, ('code/conf.txt', 'outside')),
    ('conflict, the branch\'s version kept, file held', conflict_kept_as_the_branch_had_it_held, OK),
    ('a file main added is deleted in the merge', mains_new_file_dropped, ('code/new.txt', 'leased by b2')),
    ('a file main edited is put back to the branch\'s old version', mains_edit_put_back, ('code/b.txt', 'leased by b2')),
    ('a file main deleted is kept', mains_delete_undone, ('code/gone.txt', 'leased by b2')),
    ('every change of main is dropped, so nothing at all is staged', only_mains_change_dropped, ('leased by b2',)),
    ('merge of a shipped branch that is inside main but was never main: the full rule', shipped_branch_inside_main, ('code/ship.txt', 'leased by b2')),
    ('MERGE_HEAD forged at a commit of main that HEAD already has: the full rule', forged_at_a_main_commit_already_merged, ('code/b.txt', 'leased by b2')),
    ('MERGE_HEAD forged: bytes that are not text', forged_bytes, ('code/b.txt', 'leased by b2')),
    ('own new file whose name begins with a space, added in the merge', name_with_a_leading_space_in_the_merge, ('REFUSED:  b.txt', 'outside')),
    ('own new file whose name ends with a space, added in the merge', name_with_a_trailing_space_in_the_merge, ('zz.txt ', 'outside')),
    ('plain commit with a file whose name begins with a space', name_with_a_leading_space_plain, ('REFUSED:  first.txt', 'outside')),
    ('clean merge of main, main has a file whose name begins with a space', clean_merge_with_spaced_names_on_main, OK),
    ('clean merge of main, the branch has a file name that is not UTF-8', clean_merge_branch_has_a_name_that_is_not_utf8, OK),
    ('own new file with a name that is not UTF-8, added in the merge', name_that_is_not_utf8_added_in_the_merge, ('new.txt', 'outside', '!Traceback')),
    ('file changed on both sides, merged by git, not held', both_sides_unheld, ('code/both.txt', 'outside', '!code/b.txt')),
    ('file changed on both sides, merged by git, held', both_sides_held, OK),
    ('own edit of a file of main made in the merge', edit_of_mains_file_in_the_merge, ('code/new.txt', 'leased by b2')),
    ('own edit of a file neither side changed, made in the merge', edit_of_an_untouched_file_in_the_merge, ('code/a.txt', 'outside')),
    ('mode of a file of main changed in the merge', mode_change_in_the_merge, ('code/new.txt', 'leased by b2')),
    ('file of main deleted in the merge', delete_in_the_merge, ('code/b.txt', 'leased by b2')),
    ('new file added in the merge', new_file_in_the_merge, ('code/extra.txt', 'outside')),
    ('octopus merge (main and another branch): the full rule', octopus, ('leased by b2',)),
    ('merge of a branch that is not main: the full rule', other_branch, ('code/b.txt', 'leased by b2')),
    ('merge of a local main that origin/main does not have: the full rule', local_main_ahead_of_origin, ('leased by b2',)),
    ('merge of main with no origin/main to check against: the full rule', no_origin_main, ('leased by b2',)),
    ('MERGE_HEAD removed before the commit: an ordinary commit, the full rule', merge_head_removed, ('leased by b2',)),
    ('MERGE_HEAD forged at main over an ordinary change', forged(lambda b: head(b.main) + '\n'), ('code/b.txt', 'leased by b2')),
    ('MERGE_HEAD forged at a commit that is not on main and has this very file', forged_at_side_with_its_file, ('code/b.txt', 'leased by b2')),
    ('MERGE_HEAD forged: a name, not an id, over main\'s own version of a file', forged_as_a_name_over_mains_own_file, ('code/b.txt', 'leased by b2')),
    ('MERGE_HEAD forged: an id of nothing', forged(lambda b: 'ab' * 20 + '\n'), ('code/b.txt', 'leased by b2')),
    ('MERGE_HEAD forged: main\'s tree, not a commit', forged(tree), ('code/b.txt', 'leased by b2')),
    ('MERGE_HEAD forged: empty', forged(lambda b: ''), ('code/b.txt', 'leased by b2')),
    ('MERGE_HEAD of a real merge of main gains a second line', merge_head_gains_a_second_line, ('leased by b2',)),
]


CASES += [
    ('rows main added are dropped (conflict, own version kept)', rows(ROWS + O, ROWS + O), (CSV, 'outside')),
    ('rows main added are dropped (no conflict, file put back)', rows(ROWS, ROWS, conflict=False), (CSV, 'outside')),
    ('rows main added are dropped while another builder leases the file', rows(ROWS + O, ROWS + O, held_by='b2'), (CSV, 'leased by b2')),
    ('rows: main\'s first, then the branch\'s own, no lease', rows(ROWS + O, ROWS + M + O), OK),
    ('rows: the branch\'s own first, then main\'s', rows(ROWS + O, ROWS + O + M), (CSV, 'outside')),
    ('rows: the branch\'s own row is replaced by another', rows(ROWS + O, ROWS + M + P), (CSV, 'outside')),
    ('rows: one of two equal rows of the branch is lost', rows(ROWS + R1, ROWS + M), (CSV, 'outside')),
    ('rows: main\'s copy taken as it is, so the branch\'s own row is lost', rows(ROWS + O, ROWS + M), (CSV, 'outside')),
    ('rows: main\'s copy taken as it is, the branch added none', rows(ROWS, ROWS + M, conflict=False), OK),
    ('rows: main deleted the file, the branch keeps it', rows(ROWS + O, ROWS + O, main=''), (CSV, 'outside')),
    ('rows: an ordinary commit adds a row', plain_rows(ROWS + O), OK),
    ('rows: an ordinary commit removes a row', plain_rows(HEADER), (CSV, 'outside')),
    ('two merge bases: main went back to one of them, the merge undoes that', two_bases_main_back_to_one_base, ('code/b.txt', 'leased by b2')),
    ('two merge bases: main went back to the other, the merge undoes that', two_bases_main_back_to_the_other_base, ('code/own.txt', 'leased by b2')),
    ('merge of an older main over a file that only a newer main changes', older_main_clean_over_a_file_main_changes_later, OK),
    ('merge of an older main that drops a change the newest main has put back', older_main_change_dropped_that_the_newest_main_has_put_back, ('code/b.txt', 'leased by b2')),
    ('merge of an older main after a branch taken in here was shipped', older_main_after_a_branch_taken_in_here_was_shipped, OK),
    ('a name that is not UTF-8 and without its bad byte is a held name', name_not_utf8_that_reads_as_a_held_name, ('own.txt', 'outside', '!Traceback')),
    ('merge of main with no shared history: the full rule', unrelated_history, ('outside',)),
]


# ---- the log, the whole grid: {ordinary commit, merge of the newest main, merge of an older main} x every way the staged log can differ ----
KEEP = 'the newest main is the merged one / main did not touch the log'


def log_row(kind, result, base=ROWS, own=O, main=M, newest=M2, disk=KEEP, held=False, also=None):
    """kind: 'plain', 'newest' or 'older'. base: the log both sides had (None: none); own: what the branch added (None: nothing); main: what main
    added to it ('delete': main deleted it; None: main did not touch it); newest: what a still newer main did after the merged one (older only).
    result: what is staged (None: the log is removed). disk: what the folder holds after staging, when that differs."""
    def row(b):
        def om(): ok_(g(b.main, 'update-ref', 'refs/remotes/origin/main', 'main'))
        def change(add, msg):
            if add == 'delete': ok_(g(b.main, 'rm', '-q', CSV))
            elif add is not None:
                p = b.main / CSV
                put(b.main, CSV, (p.read_text() if p.exists() else HEADER) + add)
            put(b.main, 'code/b.txt', msg + '\n'); save(b.main, msg)
        scene(b)
        if base is not None:
            put(b.main, CSV, base); save(b.main, 'the log'); om(); ok_(g(b.wa, 'merge', '-q', '--no-verify', '--no-edit', 'main'))
        if own is not None:
            put(b.wa, CSV, (base or HEADER) + own); save(b.wa, 'own rows')
        change(main, 'main, third')
        if kind == 'older': change(newest, 'main, newest')
        om()
        if kind != 'plain':
            merge(b.wa, 'main' if kind == 'newest' else 'main~1', conflict=own is not None and main is not None)
        if held: ok_(b.agents('lease', 'b1', CSV))
        if also: also(b)
        if result is None: ok_(g(b.wa, 'rm', '-qf', '--ignore-unmatch', CSV))
        else: put(b.wa, CSV, result); ok_(g(b.wa, 'add', CSV))
        if disk != KEEP: put(b.wa, CSV, disk)
        return b.wa, 'b1'
    return row


def grid(kind):
    merged = kind != 'plain'
    had = ROWS + (M if merged else '')                  # the right log is `had` and then the branch's own row
    good = had + O
    mains = M if merged else ''
    ok, bad = OK, (CSV, 'outside')
    cells = [
        ('a row added at the end', good + X, ok, {}),
        *([('the right log', good, ok, {})] if merged else []),      # an ordinary commit of HEAD's own copy stages nothing
        ('a row inserted above an older one', ROWS + X + mains + O, bad, {}),
        ('the last row extended', good[:-1] + 'f\n', bad, {}),
        ('an old row edited', good.replace('F1 old', 'F9 old'), bad, {}),
        ('the own row turned from 1 REAL to 0 REAL', had + O.replace('review,1', 'review,0'), bad, {}),
        ('two words of the own row swapped', had + O.replace('alpha beta', 'beta alpha'), bad, {}),
        ('only capitals of the own row changed', had + O.replace('F1 alpha', 'f1 alpha'), bad, {}),
        ('a space added at the end of an old row', good.replace(R1, R1[:-1] + ' \n'), bad, {}),
        ('an old row removed', HEADER + mains + O, bad, {}),
        ('the own row removed', had, bad, {}),
        ('the own row removed, the builder holds the log', had, ok, {'held': True}),
        ('the order of two rows swapped', ROWS + O + M if merged else HEADER + O + R1, bad, {}),
        ('the log deleted here', None, bad, {}),
        ('staged right, the folder has a row less', good if merged else good + X, ok, {'disk': had}),
        ('staged a row short, the folder still has it', had, bad, {'disk': good}),
        ('the log created for the first time', HEADER + O, ok, {'base': None, 'own': None, 'main': None}) if not merged else
        ('the log created by main, taken as it is', HEADER + M, ok, {'base': None, 'own': None}),
        ('main deleted the log, the branch keeps it and adds a row' if merged else 'main deleted the log (not merged here), a row is added',
         ROWS + O + X, bad if merged else ok, {'main': 'delete', 'newest': None}),
    ]
    if merged:
        cells += [
            ('main\'s row extended', ROWS + M[:-1] + 'f\n' + O, bad, {}),
            ('main\'s row removed', ROWS + O, bad, {}),
            ('the log created by the branch, main never had it', HEADER + O, ok, {'base': None, 'main': None, 'newest': None}),
            ('both created the log: main\'s rows, then own', HEADER + M + O, ok, {'base': None}),
            ('both created the log: own rows first', HEADER + O + M, bad, {'base': None}),
            ('the log created in the merge itself', HEADER + O, bad, {'base': None, 'own': None, 'main': None, 'newest': None}),
            ('main deleted the log, the deletion is taken and the own row lost', None, bad, {'main': 'delete', 'newest': None}),
            ('main deleted the log, the deletion is taken, no own row', None, bad, {'own': None, 'main': 'delete', 'newest': None}),
        ]
    if kind == 'older':
        cells += [('the newest main deleted the log after the merged one', good, ok, {'newest': 'delete'})]
    title = {'plain': 'ordinary commit', 'newest': 'merge of the newest main', 'older': 'merge of an older main'}[kind]
    return [(f'log, {title}: {what}', log_row(kind, result, **kw), want) for what, result, want, kw in cells]


def loses_a_log_row_and_a_held_file(b):      # the log may be written (b1 holds it); the other file of another builder may not
    return log_row('newest', ROWS + M, held=True, also=lambda b: ok_(g(b.wa, 'checkout', 'HEAD', '--', 'code/b.txt')))(b)


CASES += grid('plain') + grid('newest') + grid('older')
CASES += [('log: the builder holds it and loses a row, and also puts back a file another builder holds', loses_a_log_row_and_a_held_file, ('code/b.txt', 'leased by b2'))]


def run_case(b, row, want):
    wt, agent = row(b)
    before = head(wt)
    merging = merge_head(wt).exists()
    hook = b.agents('hook-commit', cwd=wt, **({'AGENT_ID': agent} if agent else {}))
    r = g(wt, 'commit', '-qm', 'the commit', agent=agent)
    assert (hook.returncode == 0) == (want is OK), f'the hook said exit {hook.returncode}: {hook.stdout}{hook.stderr}'
    if want is OK:
        ok_(r, 'git commit')
        parents = ok_(g(wt, 'rev-list', '--parents', '-n1', 'HEAD')).stdout.split()[1:]
        assert parents[0] == before and len(parents) == (2 if merging else 1), f'not the commit that was asked for: {parents}'
    else:
        no_(r, msg='git commit')
        assert head(wt) == before, 'a refused commit was made all the same'
        said = hook.stdout + hook.stderr
        assert 'REFUSED' in said and 'Traceback' not in said, said
        for n in want:
            assert (n[1:] not in said) if n.startswith('!') else (n in said), f'the refusal {"names" if n.startswith("!") else "does not say"} {n.lstrip("!")!r}: {said}'


if __name__ == '__main__':
    only = sys.argv[1:]
    bad = 0
    for what, row, want in CASES:
        if only and not any(o in what for o in only): continue
        box = None
        try:
            box = Box(); run_case(box, row, want); print(f'ok   {what}')
        except Exception as e:
            bad += 1; print(f'FAIL {what}: {str(e)[:400]}')
        finally:
            if box: box.close()
    print(f'{len(CASES) - bad}/{len(CASES)} merge lease rows passed'); sys.exit(1 if bad else 0)
