"""The command lines of the money paths (pipeline/spend_guard.py, scripts/tooling_spend.py) against a grid of wrong words, in a scratch copy of the repo's money files:
an exit code and a named line, never a traceback, and the ledger only ever given a row the guard can read. Part of the type grid (tests/test_money_type_grid.py); kept in
its own file because it starts about a hundred processes. Run: python3 tests/test_money_cli_grid.py"""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import test_money_type_grid as GRID_FILE
from test_money_type_grid import COUNT, FULL
from test_test_budget import HEAD, LINE, VIDEO
import spend_guard

CLI_FILES = ('scripts/tooling_spend.py', 'scripts/engine.py', 'scripts/clock.py', 'scripts/approve.py', 'pipeline/spend_guard.py', 'pipeline/paidjob.py', 'pipeline/qa/spend.py')
WORDS = (('empty', ''), ('a word', 'word'), ('nan', 'nan'), ('inf', 'inf'), ('-1', '-1'), ('a 400-digit number', '9' * 400))


def test_the_command_lines_end_in_an_exit_code_and_a_named_line():
    """pipeline/spend_guard.py and scripts/tooling_spend.py as commands, in a scratch copy of the repo's money files: every argument position with every wrong word, an
    argument missing, one too many. Exit 0, 1 or 2, a line that says why when it is not 0, never a traceback, and the ledger is only ever given a row the guard can read."""
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_cli_grid_'))
    try:
        for f in CLI_FILES: (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, d / f)
        for sub in ('ops', 'sessions', 'memory'): (d / sub).mkdir()
        (d / 'ops/engine.json').write_text(json.dumps(FULL)); ledger = d / 'sessions/costs.csv'; ledger.write_text(HEAD)

        def run(entry, case, *argv, want=None):
            COUNT['cases'] += 1; COUNT['entries'].add(entry)
            r = subprocess.run([sys.executable, '-B', *argv], cwd=d, capture_output=True, text=True, timeout=60); out = r.stdout + r.stderr
            assert 'Traceback' not in out and r.returncode in (0, 1, 2), f'{entry}, {case}: exit {r.returncode}: {out[-300:]}'
            assert r.returncode == 0 or any(w in out for w in ('REFUSED', 'error:', 'usage:', 'tooling $')), f'{entry}, {case}: exit {r.returncode} with no line that says why: {out[-300:]}'
            assert want is None or r.returncode == want, f'{entry}, {case}: exit {r.returncode}, not {want}: {out[-300:]}'
            assert spend_guard.ledger(ledger) is not None      # whatever was written, the guard can read it
            return r.returncode, out
        sg, ts = 'pipeline/spend_guard.py', 'scripts/tooling_spend.py'
        assert run(sg, 'the sound case', sg, 't4-small', '600', '--jobs', '1', '--video', VIDEO, want=0)[1].count('ok: within the limits') == 1
        good = ['t4-small', '600', '--jobs', '1', '--video', VIDEO, '--approval', 'the spend']
        for pos, what in ((0, 'the flavor'), (1, 'the timeout'), (3, '--jobs'), (5, '--video'), (7, '--approval')):
            for name, w in WORDS:
                argv = list(good); argv[pos] = w
                rc, out = run(sg, f'{what} = {name}', sg, *argv); assert rc != 0 or pos in (5, 7), f'{sg}: {what} = {name} was accepted: {out[-200:]}'
        run(sg, 'no arguments', sg, want=2); run(sg, 'the timeout missing', sg, 't4-small', want=2); run(sg, 'an argument too many', sg, 't4-small', '600', 'more', want=2)
        run(sg, '--jobs with no value', sg, 't4-small', '600', '--jobs', want=2); run(sg, 'a flag it does not know', sg, 't4-small', '600', '--kind', 'check', want=2)
        rc, out = run(sg, 'the test line named on the command line', sg, 't4-small', '600', '--video', LINE, want=1); assert 'repo-checks is the test line' in out, out
        assert run(ts, 'the sound case', ts, want=0)[1].startswith('tooling $0.00 of $10.00')
        for name, w in WORDS:
            rc, out = run(ts, f'room {name}', ts, 'room', w); assert rc == 1 and 'REFUSED' in out, (name, rc, out[-200:])
            rc, out = run(ts, f'add x {name}', ts, 'add', 'x', w); assert rc == 1 and 'REFUSED' in out and ledger.read_text() == HEAD, (name, rc, out[-200:])
            rc, out = run(ts, f'add {name} 0.01', ts, 'add', w, '0.01'); assert (rc == 1 and ledger.read_text() == HEAD) or (name != 'empty' and rc == 0), (name, rc, out[-200:])
            ledger.write_text(HEAD)
            rc, out = run(ts, f'a first word of {name}', ts, w); assert rc == 1 and 'REFUSED: tooling_spend.py takes' in out, (name, rc, out[-200:])
        for case, argv in (('room with no amount', ['room']), ('add with no amount', ['add', 'x']), ('add with nothing', ['add']), ('room with a word too many', ['room', '0.01', 'more']), ('add with a word too many', ['add', 'x', '0.01', 'more'])):
            rc, out = run(ts, case, ts, *argv); assert rc == 1 and 'REFUSED: tooling_spend.py takes' in out and ledger.read_text() == HEAD, (case, rc, out[-200:])
        assert run(ts, 'room 0.01', ts, 'room', '0.01', want=0) and run(ts, 'room 10.01', ts, 'room', '10.01', want=1)[1].count('past the $10 cap') == 1
        assert run(ts, 'add x 0.25', ts, 'add', 'x', '0.25', want=0) and len(spend_guard.ledger(ledger)) == 1 and run(ts, 'the total after it', ts, want=0)[1].startswith('tooling $0.25 of $10.00')
        ledger.write_text(HEAD + '2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,tooling: build ACTUAL,,10.50,x\n')
        rc, out = run(ts, 'the total past the cap', ts); assert rc == 1 and out.startswith('tooling $10.50 of $10.00'), f'past the cap the plain command exits 1: {rc} {out[-200:]}'
        ledger.write_text(HEAD + '2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,tooling: build ACTUAL,,10.00,x\n'); run(ts, 'the total at the cap', ts, want=0)
        for text in ('[1, 2]', 'null', '{', '{"run_limit_usd": 3, "run_limit_usd": 30}'):
            (d / 'ops/engine.json').write_text(text)
            for entry, argv in ((sg, [sg, 't4-small', '600']), (ts, [ts]), (ts, [ts, 'room', '0.01'])):
                rc, out = run(entry, f'the settings file holding {text}', *argv); assert rc == 1 and 'REFUSED: ops/engine.json cannot be read' in out, (text, argv, rc, out[-200:])
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    real_ledger = (ROOT / 'sessions/costs.csv').read_bytes(); fails = []
    try: test_the_command_lines_end_in_an_exit_code_and_a_named_line(); print('ok   test_the_command_lines_end_in_an_exit_code_and_a_named_line')
    except BaseException as e: fails.append(1); print(f'FAIL test_the_command_lines_end_in_an_exit_code_and_a_named_line: {type(e).__name__}: {e}')
    if (ROOT / 'sessions/costs.csv').read_bytes() != real_ledger: fails.append(1); print("FAIL the repo's own sessions/costs.csv was written to")
    print(f"command-line grid: {len(COUNT['entries'])} commands, {COUNT['cases']} cases; " + ('FAILED' if fails else 'all good')); sys.exit(1 if fails else 0)
