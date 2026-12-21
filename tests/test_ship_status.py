"""ship.sh reads the run state through scripts/ship_state.jq (PILOT_LESSONS 211): the newest run of each event counts; "pending" never shows for a superseded run or after the work is
merged and green; a cancelled run is called cancelled, not red or pending. Run: python3 tests/test_ship_status.py"""
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
N = 'validate-agent-team'

def run(i, event, status, conclusion=None, name=N): return dict(id=i, name=name, event=event, status=status, conclusion=conclusion)

def verdict(runs, ev='pull_request'):
    r = subprocess.run(['jq', '-r', '--arg', 'n', N, '--arg', 'ev', ev, '-f', str(ROOT / 'scripts/ship_state.jq')], input=json.dumps(dict(workflow_runs=runs)), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr; return r.stdout.strip()

def test_no_run_is_missing():
    assert verdict([]).startswith('missing') and verdict([run(1, 'push', 'completed', 'success', name='other')]).startswith('missing')

def test_queued_and_in_progress_are_pending_with_the_run_id():
    assert verdict([run(5, 'pull_request', 'queued')]) == 'pending 5 queued/none'
    assert verdict([run(5, 'pull_request', 'in_progress')]) == 'pending 5 in_progress/none'

def test_success_is_green():
    assert verdict([run(5, 'pull_request', 'completed', 'success')]) == 'green 5 completed/success'

def test_failure_is_red():
    assert verdict([run(5, 'pull_request', 'completed', 'failure')]).startswith('red 5')

def test_cancelled_older_run_superseded_by_a_green_one_is_green_not_pending_or_red():
    rs = [run(4, 'pull_request', 'completed', 'cancelled'), run(7, 'pull_request', 'completed', 'success')]; assert verdict(rs) == 'green 7 completed/success'
    rs = [run(4, 'pull_request', 'in_progress'), run(7, 'pull_request', 'completed', 'success')]; assert verdict(rs) == 'green 7 completed/success', 'an old unfinished run of the same event is superseded'

def test_only_a_cancelled_run_reads_cancelled():
    assert verdict([run(4, 'pull_request', 'completed', 'cancelled')]) == 'cancelled 4 completed/cancelled'

def test_merged_main_push_run_green_after_pr_run_green():
    rs = [run(7, 'pull_request', 'completed', 'success'), run(9, 'push', 'completed', 'success')]
    assert verdict(rs, 'push') == 'green 9 completed/success' and verdict(rs, 'pull_request') == 'green 7 completed/success'

def test_merged_but_main_run_not_started_is_missing_not_pending():
    assert verdict([run(7, 'pull_request', 'completed', 'success')], 'push').startswith('missing'), 'waiting for main\'s own run: missing until it exists'

def test_red_main_after_green_pr():
    rs = [run(7, 'pull_request', 'completed', 'success'), run(9, 'push', 'completed', 'failure')]; assert verdict(rs, 'push').startswith('red 9')

def test_only_success_is_green():
    for c in ('startup_failure', 'stale', 'skipped', 'neutral', 'timed_out', 'action_required', None, 'weird'):
        assert verdict([run(5, 'pull_request', 'completed', c)]).startswith('red 5'), c

def test_ship_uses_the_filter():
    t = (ROOT / 'scripts/ship.sh').read_text(); assert 'ship_state.jq' in t and 'workflow_runs[]? | select(.name == $n)] as $r' not in t

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'ship status test: all good'); sys.exit(1 if fails else 0)
